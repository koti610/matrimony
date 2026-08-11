"""Pluggable content moderation.

Photo moderation: PHOTO_MODERATION_PROVIDER=none (default) approves
every photo that already passed the Pillow decode check in
profile_service.save_photo. This is deliberately NOT faked with a local
heuristic - real NSFW/inappropriate-content detection needs a trained
model, and a moderation gate that pretends to check but doesn't would be
worse than no gate (false confidence). Set PHOTO_MODERATION_PROVIDER=
rekognition once AWS credentials exist (reuses the S3_* credentials
already used for storage) to actually screen uploads.

Text moderation: a real, working keyword blocklist against about_me -
this doesn't need an ML model to be legitimate, so it's implemented for
real rather than stubbed.
"""
import logging
import re

from app.core.config import settings

logger = logging.getLogger("matrimony.moderation")

# Deliberately short/obvious list - a real deployment would use a
# maintained third-party list, not a hardcoded one.
_BLOCKED_TERMS = ["fuck", "whatsapp", "call me at", "escort service"]


class ModerationError(Exception):
    pass


def check_text(text: str) -> None:
    if not text:
        return
    lowered = text.lower()
    for term in _BLOCKED_TERMS:
        if term in lowered:
            raise ModerationError(f"Please remove inappropriate content or contact-sharing attempts (matched: \"{term}\").")


def check_photo(content: bytes) -> None:
    """Raises ModerationError if a real provider rejects the image.
    No-ops (approves) when PHOTO_MODERATION_PROVIDER=none."""
    if settings.PHOTO_MODERATION_PROVIDER != "rekognition":
        return
    try:
        import boto3
        client = boto3.client(
            "rekognition", region_name=settings.S3_REGION,
            aws_access_key_id=settings.S3_ACCESS_KEY_ID, aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        )
        resp = client.detect_moderation_labels(Image={"Bytes": content}, MinConfidence=80)
        if resp.get("ModerationLabels"):
            labels = ", ".join(l["Name"] for l in resp["ModerationLabels"])
            raise ModerationError(f"Photo rejected by content screening ({labels}).")
    except ModerationError:
        raise
    except Exception:
        logger.exception("Photo moderation check failed - allowing upload through rather than blocking on a moderation-service outage.")
