"""Points the whole test session at a separate Postgres database and
Elasticsearch index (created here if missing) so tests never touch real
app data - see POSTGRES_DB/PROFILES_INDEX overrides below. These env
vars must be set before `app.*` is imported anywhere, since
app.core.database builds its engine from settings at import time."""
import base64
import os
import uuid

os.environ.setdefault("POSTGRES_DB", "telugu_matrimony_test")
os.environ.setdefault("PROFILES_INDEX", "profiles_test")
os.environ.setdefault("ENVIRONMENT", "development")

import psycopg2  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import settings  # noqa: E402


def _reset_test_database() -> None:
    """Drop and recreate the test database on every session start - a
    persistent local Postgres container (unlike CI's fresh service
    container) would otherwise carry leftover rows from a previous
    manual test run into this one's search/list assertions."""
    conn = psycopg2.connect(
        host=settings.POSTGRES_HOST, port=settings.POSTGRES_PORT,
        user=settings.POSTGRES_USER, password=settings.POSTGRES_PASSWORD, dbname="postgres",
    )
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute(f'DROP DATABASE IF EXISTS "{settings.POSTGRES_DB}" WITH (FORCE)')
        cur.execute(f'CREATE DATABASE "{settings.POSTGRES_DB}"')
    conn.close()


def _reset_test_search_index() -> None:
    import urllib.request
    try:
        req = urllib.request.Request(f"{settings.ELASTICSEARCH_URL}/{settings.PROFILES_INDEX}", method="DELETE")
        urllib.request.urlopen(req, timeout=5).close()
    except Exception:
        pass  # fine if the index doesn't exist yet


_reset_test_database()
_reset_test_search_index()


def _run_migrations() -> None:
    from alembic import command
    from alembic.config import Config

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = Config(os.path.join(root, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(root, "alembic"))
    command.upgrade(cfg, "head")


_run_migrations()

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _reset_rate_limits():
    # The rate limiter's in-memory storage is shared across the whole
    # session-scoped app/client - without a reset, unrelated tests would
    # trip each other's login/OTP limits (many tests call admin_token(),
    # each a real /api/auth/login hit). Dedicated rate-limit tests exceed
    # the limit deliberately within their own, freshly-reset test.
    app.state.limiter.reset()
    yield


@pytest.fixture
def unique_email() -> str:
    return f"test-{uuid.uuid4().hex[:10]}@telugumatrimonydemo.com"


# A real, valid 1x1 transparent PNG - Pillow's Image.verify() needs actual
# decodable image bytes, not just an arbitrary blob.
TINY_PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def solve_captcha(client) -> dict:
    import re
    challenge = client.get("/api/auth/captcha").json()
    a, b = (int(n) for n in re.findall(r"\d+", challenge["question"]))
    return {"captcha_token": challenge["token"], "captcha_answer": str(a + b)}


def register_and_login(client, email: str, password: str = "Passw0rd123", phone: str | None = None) -> str:
    resp = client.post("/api/auth/register", json={
        "email": email, "password": password, "phone": phone, "accepted_terms": True, **solve_captcha(client),
    })
    assert resp.status_code == 201, resp.text
    return resp.json()["access_token"]


def create_profile(client, token: str, full_name: str, gender: str, **extra) -> dict:
    payload = {
        "full_name": full_name, "gender": gender, "date_of_birth": "1995-06-15",
        "mother_tongue": "Telugu", "religion": "Hindu", "city": "Hyderabad", "state": "Telangana",
        **extra,
    }
    resp = client.put("/api/profiles/me", json=payload, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200, resp.text
    return resp.json()


def admin_token(client) -> str:
    resp = client.post("/api/auth/login", json={
        "email": settings.DEFAULT_ADMIN_EMAIL, "password": settings.DEFAULT_ADMIN_PASSWORD,
    })
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


def approve_profile(client, profile_id: str) -> None:
    token = admin_token(client)
    resp = client.post(
        f"/api/admin/profiles/{profile_id}/moderate", json={"status": "approved"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, resp.text
