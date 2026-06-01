"""API routers package."""

from app.routers.sectors import router as sectors_router
from app.routers.signals import router as signals_router
from app.routers.policies import router as policies_router
from app.routers.positions import router as positions_router
from app.routers.config import router as config_router

__all__ = [
    "sectors_router",
    "signals_router",
    "policies_router",
    "positions_router",
    "config_router",
]
