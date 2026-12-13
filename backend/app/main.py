"""DataBreachShield — self-hosted data broker opt-out manager."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, brokers, jobs, profiles
from app.core.config import get_settings
from app.core.database import init_db
from app.services import broker_service
from app.core.database import SessionLocal

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # Auto-sync broker catalog on startup
    db = SessionLocal()
    try:
        count = broker_service.sync_catalog(db, settings.adapter_catalog_dir)
        if count:
            print(f"Synced {count} brokers from adapter catalog")
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profiles.router)
app.include_router(brokers.router)
app.include_router(jobs.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.app_name}