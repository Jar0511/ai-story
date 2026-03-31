from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app import models  # noqa: F401
from app.api.routes.api_keys import router as api_keys_router
from app.api.routes.auth import router as auth_router
from app.api.routes.characters import router as characters_router
from app.api.routes.stories import router as stories_router
from app.core.config import get_settings
from app.db import check_database_connection, close_database_engine, ensure_upload_dir


@asynccontextmanager
async def lifespan(_: FastAPI):
    await ensure_upload_dir()
    await check_database_connection()
    yield
    await close_database_engine()


settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(auth_router)
app.include_router(api_keys_router)
app.include_router(characters_router)
app.include_router(stories_router)
app.mount("/media", StaticFiles(directory=Path(settings.upload_dir)), name="media")


@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "backend",
    }


@app.get("/health/db")
async def health_db() -> JSONResponse:
    try:
        db_status = await check_database_connection()
        return JSONResponse(status_code=200, content=db_status)
    except Exception as exc:
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "database": "postgresql",
                "detail": str(exc),
            },
        )
