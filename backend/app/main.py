from contextlib import asynccontextmanager
import logging
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import assistant, auth, disciplines
from app.security import RateLimitMiddleware
from app.seed_data import seed_database

logger = logging.getLogger("bio_unn")


def wait_for_db(retries: int = 20, delay: float = 1.5) -> None:
    for attempt in range(retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return
        except Exception as exc:
            logger.warning("Waiting for PostgreSQL (%d/%d): %s", attempt + 1, retries, exc)
            time.sleep(delay)
    raise RuntimeError("Could not connect to PostgreSQL after retries")


@asynccontextmanager
async def lifespan(app: FastAPI):
    wait_for_db()
    Base.metadata.create_all(bind=engine)
    # Safe additive migration for existing PostgreSQL volumes
    with engine.begin() as conn:
        try:
            conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS deleted_at TIMESTAMP NULL"))
        except Exception:
            pass
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


is_prod = settings.app_env.lower() == "production"

app = FastAPI(
    title="BioUNN — Подготовка к экзаменам ИББМ ННГУ",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None if is_prod else "/docs",
    redoc_url=None if is_prod else "/redoc",
    openapi_url=None if is_prod else "/openapi.json",
)

origins = [o.strip() for o in settings.allowed_origins.split(",") if o.strip()]

app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router)
app.include_router(disciplines.router)
app.include_router(assistant.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "bio-unn-backend"}
