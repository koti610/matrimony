"""Pluggable photo storage. STORAGE_BACKEND=local (default) writes to the
UPLOADS_DIR volume and serves via the app's own /uploads static mount -
zero external dependencies, right for local/demo use. Flip to
STORAGE_BACKEND=s3 plus the S3_* settings to write to an S3-compatible
bucket instead (no code changes needed at the call site in
profile_service.save_photo/remove_photo_file)."""
import logging
import os
import uuid
from typing import Protocol

from app.core.config import settings

logger = logging.getLogger("matrimony.storage")


class StorageProvider(Protocol):
    def save(self, profile_id, filename: str, content: bytes) -> str:
        """Persist the file, return the URL clients should use to fetch it."""
        ...

    def delete(self, url: str) -> None: ...


class LocalDiskStorageProvider:
    def save(self, profile_id, filename: str, content: bytes) -> str:
        profile_dir = os.path.join(settings.UPLOADS_DIR, str(profile_id))
        os.makedirs(profile_dir, exist_ok=True)
        stored_name = f"{uuid.uuid4().hex}{os.path.splitext(filename)[1].lower()}"
        path = os.path.join(profile_dir, stored_name)
        with open(path, "wb") as f:
            f.write(content)
        return f"/uploads/{profile_id}/{stored_name}"

    def delete(self, url: str) -> None:
        if not url.startswith("/uploads/"):
            return
        path = os.path.join(settings.UPLOADS_DIR, url.removeprefix("/uploads/"))
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


class S3StorageProvider:
    """Requires STORAGE_BACKEND=s3, S3_BUCKET, S3_ACCESS_KEY_ID and
    S3_SECRET_ACCESS_KEY (plus optionally S3_ENDPOINT_URL for
    S3-compatible services and S3_PUBLIC_BASE_URL for a CDN prefix)."""

    def __init__(self):
        import boto3
        self._client = boto3.client(
            "s3",
            region_name=settings.S3_REGION,
            endpoint_url=settings.S3_ENDPOINT_URL or None,
            aws_access_key_id=settings.S3_ACCESS_KEY_ID,
            aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        )

    def _public_url(self, key: str) -> str:
        if settings.S3_PUBLIC_BASE_URL:
            return f"{settings.S3_PUBLIC_BASE_URL.rstrip('/')}/{key}"
        if settings.S3_ENDPOINT_URL:
            return f"{settings.S3_ENDPOINT_URL.rstrip('/')}/{settings.S3_BUCKET}/{key}"
        return f"https://{settings.S3_BUCKET}.s3.{settings.S3_REGION}.amazonaws.com/{key}"

    def save(self, profile_id, filename: str, content: bytes) -> str:
        key = f"profiles/{profile_id}/{uuid.uuid4().hex}{os.path.splitext(filename)[1].lower()}"
        self._client.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=content, ACL="public-read")
        return self._public_url(key)

    def delete(self, url: str) -> None:
        prefix = self._public_url("")
        if not url.startswith(prefix):
            return
        key = url.removeprefix(prefix)
        try:
            self._client.delete_object(Bucket=settings.S3_BUCKET, Key=key)
        except Exception:
            logger.exception("Failed to delete S3 object %s", key)


_provider: StorageProvider | None = None


def get_provider() -> StorageProvider:
    global _provider
    if _provider is None:
        _provider = S3StorageProvider() if settings.STORAGE_BACKEND == "s3" else LocalDiskStorageProvider()
    return _provider
