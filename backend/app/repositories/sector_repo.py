"""Sector repository for database operations."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.sector import Sector
from app.repositories.base import BaseRepository


class SectorRepository(BaseRepository[Sector]):
    """板块数据 Repository。"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Sector, session)

    async def get_all_sectors(self) -> list[Sector]:
        """获取所有板块。

        Returns:
            所有板块列表
        """
        stmt = select(Sector).order_by(Sector.sector_code)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_sector_by_code(self, sector_code: str) -> Sector | None:
        """根据板块代码获取板块。

        Args:
            sector_code: 板块代码

        Returns:
            板块对象或 None
        """
        stmt = select(Sector).where(Sector.sector_code == sector_code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_sectors_by_type(self, sector_type: str) -> list[Sector]:
        """根据板块类型获取板块列表。

        Args:
            sector_type: "industry" 或 "concept"

        Returns:
            指定类型的板块列表
        """
        stmt = select(Sector).where(Sector.sector_type == sector_type).order_by(Sector.sector_code)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def upsert_sector(self, data: dict[str, Any]) -> Sector:
        """存在则更新，不存在则创建板块。

        Args:
            data: 板块数据字典，必须包含 sector_code

        Returns:
            创建或更新后的板块对象
        """
        stmt = pg_insert(Sector).values(**data)
        stmt = stmt.on_conflict_do_update(
            index_elements=["sector_code"],
            set_={
                "sector_name": stmt.excluded.sector_name,
                "latest_price": stmt.excluded.latest_price,
                "change_pct": stmt.excluded.change_pct,
                "volume": stmt.excluded.volume,
                "turnover": stmt.excluded.turnover,
            },
        )
        await self.session.execute(stmt)
        await self.session.flush()

        # Retrieve the upserted record
        return await self.get_sector_by_code(data["sector_code"])  # type: ignore[return-value]

    async def batch_upsert(self, sectors: list[dict[str, Any]]) -> int:
        """批量 upsert 板块数据。

        Args:
            sectors: 板块数据字典列表

        Returns:
            处理的记录数
        """
        if not sectors:
            return 0

        stmt = pg_insert(Sector).values(sectors)
        stmt = stmt.on_conflict_do_update(
            index_elements=["sector_code"],
            set_={
                "sector_name": stmt.excluded.sector_name,
                "sector_type": stmt.excluded.sector_type,
                "latest_price": stmt.excluded.latest_price,
                "change_pct": stmt.excluded.change_pct,
                "volume": stmt.excluded.volume,
                "turnover": stmt.excluded.turnover,
            },
        )
        await self.session.execute(stmt)
        await self.session.flush()
        return len(sectors)
