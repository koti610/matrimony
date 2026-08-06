import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import Base, engine, SessionLocal
from app.core.security import hash_password
from app.models.user_models import User
from app.services import search_service
from app.api import routes_auth, routes_profiles, routes_search, routes_interests, routes_messages, routes_admin

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("matrimony.main")

DEFAULT_ADMIN_EMAIL = "admin@telugumatrimony.com"
DEFAULT_ADMIN_PASSWORD = "administrator"


def _bootstrap_admin() -> None:
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == DEFAULT_ADMIN_EMAIL).first() is None:
            db.add(User(email=DEFAULT_ADMIN_EMAIL, password_hash=hash_password(DEFAULT_ADMIN_PASSWORD), is_admin=True))
            db.commit()
            logger.info("Created default admin account (%s / %s) - change this password in any real deployment.",
                        DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    _bootstrap_admin()
    try:
        search_service.ensure_index()
    except Exception:
        logger.exception("Could not reach Elasticsearch at startup - search will be unavailable until it's up.")
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS != "*" else ["*"],
    allow_credentials=True,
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


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}
