"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.config import settings
from app.routers import (
    config_router,
    policies_router,
    positions_router,
    sectors_router,
    signals_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup and shutdown events."""
    from app.services.scheduler import start_scheduler, stop_scheduler
    from app.services.neodata_client import neodata_client
    from app.services.policy_analyzer import policy_analyzer
    from app.services.wechat_pusher import wechat_pusher

    logger.info("SectorPulse backend starting up...")
    start_scheduler()
    yield
    logger.info("SectorPulse backend shutting down...")
    stop_scheduler()
    await neodata_client.close()
    await policy_analyzer.close()
    await wechat_pusher.close()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="板块轮动投资决策辅助系统 API",
    lifespan=lifespan,
)

# CORS middleware - parse origins from config (comma-separated string)
_cors_origins: list[str] = (
    [origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()]
    if settings.CORS_ORIGINS
    else ["*"]
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers with /api/v1 prefix
API_PREFIX = "/api/v1"
app.include_router(sectors_router, prefix=API_PREFIX)
app.include_router(signals_router, prefix=API_PREFIX)
app.include_router(policies_router, prefix=API_PREFIX)
app.include_router(positions_router, prefix=API_PREFIX)
app.include_router(config_router, prefix=API_PREFIX)


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    """Health check endpoint.

    Returns:
        dict: Application health status with name and version.
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
