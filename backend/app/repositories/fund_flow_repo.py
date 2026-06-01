"""FundFlow repository for database operations."""

from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.fund_flow import FundFlow
from app.repositories.base import BaseRepository


class FundFlowRepository(BaseRepository[FundFlow]):
    """板块资金流向 Repository。"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(FundFlow, session)

    async def get_flows_by_sector(
        self, sector_id: int, start_date: date, end_date: date
    ) -> list[FundFlow]:
        """获取指定板块在日期范围内的资金流向数据。

        Args:
            sector_id: 板块 ID
            start_date: 起始日期
            end_date: 结束日期

        Returns:
            资金流向列表（按日期升序）
        """
        stmt = (
            select(FundFlow)
            .where(
                FundFlow.sector_id == sector_id,
                FundFlow.trade_date >= start_date,
                FundFlow.trade_date <= end_date,
            )
            .order_by(FundFlow.trade_date.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_latest_flow(self, sector_id: int) -> FundFlow | None:
        """获取指定板块最新的资金流向数据。

        Args:
            sector_id: 板块 ID

        Returns:
            最新资金流向数据或 None
        """
        stmt = (
            select(FundFlow)
            .where(FundFlow.sector_id == sector_id)
            .order_by(FundFlow.trade_date.desc())
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_consecutive_inflow_sectors(self, min_days: int = 3) -> list[FundFlow]:
        """获取连续净流入天数 >= min_days 的最新资金流向记录。

        Args:
            min_days: 最小连续流入天数

        Returns:
            满足条件的资金流向记录列表
        """
        # Get the latest flow record for each sector that has consecutive_inflow_days >= min_days
        subquery = (
            select(FundFlow.sector_id, FundFlow.trade_date)
            .distinct(FundFlow.sector_id)
            .where(FundFlow.consecutive_inflow_days >= min_days)
            .order_by(FundFlow.sector_id, FundFlow.trade_date.desc())
        ).subquery()

        stmt = (
            select(FundFlow)
            .join(
                subquery,
                (FundFlow.sector_id == subquery.c.sector_id)
                & (FundFlow.trade_date == subquery.c.trade_date),
            )
            .order_by(FundFlow.consecutive_inflow_days.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def batch_insert(self, flows: list[dict[str, Any]]) -> int:
        """批量插入资金流向数据（冲突时更新）。

        Args:
            flows: 资金流向数据字典列表

        Returns:
            处理的记录数
        """
        if not flows:
            return 0

        stmt = pg_insert(FundFlow).values(flows)
        stmt = stmt.on_conflict_do_update(
            constraint="uq_fund_flow",
            set_={
                "net_inflow": stmt.excluded.net_inflow,
                "main_inflow": stmt.excluded.main_inflow,
                "north_inflow": stmt.excluded.north_inflow,
                "margin_balance": stmt.excluded.margin_balance,
                "etf_share_change": stmt.excluded.etf_share_change,
                "consecutive_inflow_days": stmt.excluded.consecutive_inflow_days,
            },
        )
        await self.session.execute(stmt)
        await self.session.flush()
        return len(flows)
