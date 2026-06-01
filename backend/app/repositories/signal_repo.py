"""Signal repository for database operations."""

from datetime import date, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.signal import Signal
from app.repositories.base import BaseRepository


class SignalRepository(BaseRepository[Signal]):
    """板块轮动信号 Repository。"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Signal, session)

    async def get_latest_signals(self, top_n: int = 10) -> list[Signal]:
        """获取最新交易日得分最高的信号。

        Args:
            top_n: 返回前 N 条（默认10）

        Returns:
            信号列表（按 composite_score 降序）
        """
        # Find the latest trade_date with signals
        latest_date_stmt = select(Signal.trade_date).order_by(Signal.trade_date.desc()).limit(1)
        date_result = await self.session.execute(latest_date_stmt)
        latest_date = date_result.scalar_one_or_none()

        if latest_date is None:
            return []

        stmt = (
            select(Signal)
            .where(Signal.trade_date == latest_date)
            .order_by(Signal.composite_score.desc())
            .limit(top_n)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_resonance_signals(self) -> list[Signal]:
        """获取所有三维共振信号（最近交易日）。

        Returns:
            共振信号列表
        """
        # Find the latest trade_date
        latest_date_stmt = select(Signal.trade_date).order_by(Signal.trade_date.desc()).limit(1)
        date_result = await self.session.execute(latest_date_stmt)
        latest_date = date_result.scalar_one_or_none()

        if latest_date is None:
            return []

        stmt = (
            select(Signal)
            .where(Signal.trade_date == latest_date, Signal.is_resonance == True)  # noqa: E712
            .order_by(Signal.composite_score.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_signals_by_sector(self, sector_id: int, days: int = 30) -> list[Signal]:
        """获取指定板块最近 N 天的信号历史。

        Args:
            sector_id: 板块 ID
            days: 回溯天数（默认30天）

        Returns:
            信号列表（按日期升序）
        """
        start_date = date.today() - timedelta(days=days)
        stmt = (
            select(Signal)
            .where(Signal.sector_id == sector_id, Signal.trade_date >= start_date)
            .order_by(Signal.trade_date.asc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def batch_upsert_signals(self, signals: list[dict[str, Any]]) -> int:
        """批量 upsert 信号数据。

        Args:
            signals: 信号数据字典列表

        Returns:
            处理的记录数
        """
        if not signals:
            return 0

        stmt = pg_insert(Signal).values(signals)
        stmt = stmt.on_conflict_do_update(
            constraint="uq_signal",
            set_={
                "policy_score": stmt.excluded.policy_score,
                "fund_score": stmt.excluded.fund_score,
                "tech_score": stmt.excluded.tech_score,
                "composite_score": stmt.excluded.composite_score,
                "signal_type": stmt.excluded.signal_type,
                "is_resonance": stmt.excluded.is_resonance,
            },
        )
        await self.session.execute(stmt)
        await self.session.flush()
        return len(signals)
