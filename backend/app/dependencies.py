"""FastAPI dependency injection providers."""

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session

# Type alias for database session dependency
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


async def get_current_config() -> AsyncGenerator[dict[str, str], None]:
    """Provide application configuration as a dependency.

    Yields:
        dict: Current application configuration values.
    """
    from app.config import settings

    yield {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "debug": str(settings.DEBUG),
    }
