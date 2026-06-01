"""SectorDaily repository for database operations."""

from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.sector_daily import SectorDaily
from app.repositories.base import BaseRepository


class SectorDailyRepository(BaseRepository[SectorDaily]):
    """板块日线数据 Repository。"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(SectorDaily, session)

    async def get_dailies_by_sector(
        self, sector_id: int, start_date: date, end_date: date
    ) -> list[SectorDaily]:
        """获取指定板块在日期范围内的日线数据。

        Args:
            sector_id: 板块 ID
            start_date: 起始日期
            end_date: 结束日期

        Returns:
            日线数据列表（按日期升序）
        """
        stmt = (
            select(SectorDaily)
            .where(
                SectorDaily.sector_id == sector_id,
                SectorDaily.trade_date >= start_date,
                SectorDaily.trade_date <= end_date,
            )
            .order_by(SectorDaily.trade_date.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_latest_daily(self, sector_id: int) -> SectorDaily | None:
        """获取指定板块最新的日线数据。

        Args:
            sector_id: 板块 ID

        Returns:
            最新日线数据或 None
        """
        stmt = (
            select(SectorDaily)
            .where(SectorDaily.sector_id == sector_id)
            .order_by(SectorDaily.trade_date.desc())
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def batch_insert(self, dailies: list[dict[str, Any]]) -> int:
        """批量插入日线数据（冲突时忽略）。

        Args:
            dailies: 日线数据字典列表

        Returns:
            插入的记录数
        """
        if not dailies:
            return 0

        stmt = pg_insert(SectorDaily).values(dailies)
        stmt = stmt.on_conflict_do_nothing(constraint="uq_sector_daily")
        result = await self.session.execute(stmt)
        await self.session.flush()
        return result.rowcount if result.rowcount else 0
