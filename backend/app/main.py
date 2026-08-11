import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.rate_limit import limiter
from app.core.security import hash_password
from app.models.user_models import User
from app.services import search_service
from app.api import (
    routes_auth, routes_profiles, routes_search, routes_interests, routes_messages, routes_admin,
    routes_payments, routes_calls, routes_content, routes_push, routes_contact,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("matrimony.main")

if settings.SENTRY_DSN:
    import sentry_sdk
    sentry_sdk.init(dsn=settings.SENTRY_DSN, environment=settings.ENVIRONMENT, traces_sample_rate=0.1)
    logger.info("Sentry error tracking enabled.")


def _check_production_secrets() -> None:
    if settings.ENVIRONMENT != "production":
        return
    bad = settings.insecure_defaults_in_use()
    if bad:
        raise RuntimeError(
            "Refusing to start with ENVIRONMENT=production while these settings still have "
            f"their insecure default value: {', '.join(bad)}. Override them via environment "
            "variables or a .env file before deploying."
        )


def _bootstrap_admin() -> None:
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == settings.DEFAULT_ADMIN_EMAIL).first() is None:
            db.add(User(
                email=settings.DEFAULT_ADMIN_EMAIL, password_hash=hash_password(settings.DEFAULT_ADMIN_PASSWORD),
                is_admin=True, email_verified=True,
            ))
            db.commit()
            logger.info(
                "Created default admin account (%s). %s", settings.DEFAULT_ADMIN_EMAIL,
                "Set DEFAULT_ADMIN_PASSWORD in production instead of using the built-in default."
                if settings.DEFAULT_ADMIN_PASSWORD == "administrator" else "",
            )
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    _check_production_secrets()
    # Schema is owned by Alembic migrations (see docker-entrypoint.sh,
    # which runs `alembic upgrade head` before the app starts) - not
    # created here, so there's exactly one source of truth for schema.
    _bootstrap_admin()
    try:
        search_service.ensure_index()
    except Exception:
        logger.exception("Could not reach Elasticsearch at startup - search will be unavailable until it's up.")
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Auth is Bearer-token-based (Authorization header), not cookie-based, so
# allow_credentials is never needed here - and per the CORS spec a
# wildcard origin combined with allow_credentials=True is invalid anyway
# (browsers reject it). Leaving credentials off lets CORS_ORIGINS stay a
# simple wildcard for local/demo use while still being correct if it's
# later locked down to a real origin list for production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS != "*" else ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.UPLOADS_DIR), name="uploads")

app.include_router(routes_auth.router)
app.include_router(routes_profiles.router)
app.include_router(routes_search.router)
app.include_router(routes_interests.router)
app.include_router(routes_interests.shortlist_router)
app.include_router(routes_messages.router)
app.include_router(routes_admin.router)
app.include_router(routes_payments.router)
app.include_router(routes_calls.router)
app.include_router(routes_calls.ws_router)
app.include_router(routes_content.router)
app.include_router(routes_content.admin_router)
app.include_router(routes_push.router)
app.include_router(routes_contact.router)
app.include_router(routes_contact.admin_router)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}
