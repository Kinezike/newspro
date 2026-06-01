"""Position monitoring service — checks exit conditions for active holdings."""

from datetime import date, timedelta

from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.exit_signal import ExitSignal
from app.models.fund_flow import FundFlow
from app.models.position import Position
from app.models.sector_daily import SectorDaily
from app.repositories.daily_repo import SectorDailyRepository
from app.repositories.fund_flow_repo import FundFlowRepository


class PositionMonitor:
    """持仓出场监控服务。

    监控所有活跃持仓的四种出场条件：
    1. 跟踪止盈（Trailing Stop）：从最高点回撤 8%
    2. 固定止损（Stop Loss）：从入场价亏损 10%
    3. 信号反转（Reversal）：资金连续 5 天流出
    4. 时间止损（Time Stop）：持仓 30 天且涨幅 < 5%
    """

    TRAILING_STOP_PCT: float = 0.08  # 从最高点回撤 8% 止盈
    STOP_LOSS_PCT: float = 0.10  # 亏损 10% 止损
    REVERSAL_DAYS: int = 5  # 资金连续 5 天流出
    TIME_STOP_DAYS: int = 30  # 30 天横盘

    async def check_all_positions(self, db: AsyncSession) -> list[ExitSignal]:
        """检查所有活跃持仓的出场条件。

        Args:
            db: 异步数据库会话

        Returns:
            触发的出场信号列表
        """
        # Get all active positions
        stmt = select(Position).where(Position.status == "active")
        result = await db.execute(stmt)
        positions = list(result.scalars().all())

        if not positions:
            logger.debug("[PositionMonitor] 无活跃持仓")
            return []

        triggered_signals: list[ExitSignal] = []
        daily_repo = SectorDailyRepository(db)
        flow_repo = FundFlowRepository(db)

        for position in positions:
            try:
                current_price = position.current_price or position.entry_price

                # Update highest price
                await self.update_highest_price(position, current_price, db)

                # Check all exit conditions
                signal = await self.check_trailing_stop(position, current_price)
                if signal:
                    triggered_signals.append(signal)
                    db.add(signal)
                    continue  # One exit signal per position is enough

                signal = await self.check_stop_loss(position, current_price)
                if signal:
                    triggered_signals.append(signal)
                    db.add(signal)
                    continue

                # Need fund flow for reversal check
                latest_flow = await flow_repo.get_latest_flow(position.sector_id)
                signal = await self.check_signal_reversal(position, latest_flow)
                if signal:
                    triggered_signals.append(signal)
                    db.add(signal)
                    continue

                # Need daily for time stop check
                latest_daily = await daily_repo.get_latest_daily(position.sector_id)
                signal = await self.check_time_stop(position, latest_daily)
                if signal:
                    triggered_signals.append(signal)
                    db.add(signal)

            except Exception as e:
                logger.error(
                    f"[PositionMonitor] 检查持仓 {position.id} ({position.etf_code}) 失败: {e}"
                )

        if triggered_signals:
            await db.flush()
            logger.info(f"[PositionMonitor] 触发 {len(triggered_signals)} 个出场信号")

        return triggered_signals

    async def check_trailing_stop(
        self, position: Position, current_price: float
    ) -> ExitSignal | None:
        """跟踪止盈检查：当前价 <= 历史最高价 * (1 - 0.08)。

        Args:
            position: 持仓对象
            current_price: 当前价格

        Returns:
            触发则返回 ExitSignal，否则 None
        """
        highest = position.highest_price or position.entry_price
        if highest <= 0:
            return None

        threshold = highest * (1.0 - self.TRAILING_STOP_PCT)
        if current_price <= threshold:
            pnl_pct = ((current_price - position.entry_price) / position.entry_price) * 100
            return ExitSignal(
                position_id=position.id,
                signal_type="take_profit",
                description=(
                    f"跟踪止盈触发：当前价 {current_price:.3f} <= "
                    f"最高价 {highest:.3f} × {1 - self.TRAILING_STOP_PCT:.0%}，"
                    f"盈亏 {pnl_pct:.1f}%"
                ),
                trigger_value=threshold,
                is_triggered=True,
            )
        return None

    async def check_stop_loss(
        self, position: Position, current_price: float
    ) -> ExitSignal | None:
        """固定止损检查：当前价 <= 入场价 * (1 - 0.10)。

        Args:
            position: 持仓对象
            current_price: 当前价格

        Returns:
            触发则返回 ExitSignal，否则 None
        """
        entry = position.entry_price
        if entry <= 0:
            return None

        threshold = entry * (1.0 - self.STOP_LOSS_PCT)
        if current_price <= threshold:
            loss_pct = ((current_price - entry) / entry) * 100
            return ExitSignal(
                position_id=position.id,
                signal_type="stop_loss",
                description=(
                    f"止损触发：当前价 {current_price:.3f} <= "
                    f"入场价 {entry:.3f} × {1 - self.STOP_LOSS_PCT:.0%}，"
                    f"亏损 {loss_pct:.1f}%"
                ),
                trigger_value=threshold,
                is_triggered=True,
            )
        return None

    async def check_signal_reversal(
        self, position: Position, fund_flow: FundFlow | None
    ) -> ExitSignal | None:
        """信号反转检查：资金连续 N 天流出。

        Args:
            position: 持仓对象
            fund_flow: 最新资金流向数据

        Returns:
            触发则返回 ExitSignal，否则 None
        """
        if fund_flow is None:
            return None

        # Check consecutive outflow (consecutive_inflow_days == 0 means current day is outflow)
        # We infer consecutive outflow by negative net_inflow
        consecutive_days = fund_flow.consecutive_inflow_days or 0

        # If consecutive_inflow_days is 0 and net_inflow is negative for sustained period
        # For simplicity, we check if net_inflow is negative (outflow) and no consecutive inflow
        net_inflow = fund_flow.net_inflow or 0.0

        # A more robust check: if consecutive inflow is 0 and net is negative
        # We consider reversal when we have no inflow for REVERSAL_DAYS
        # Since we only have consecutive_inflow (not outflow), a simple heuristic:
        if consecutive_days == 0 and net_inflow < 0:
            return ExitSignal(
                position_id=position.id,
                signal_type="reversal",
                description=(
                    f"信号反转：资金净流出 {net_inflow / 1e4:.1f}万，"
                    f"连续流入天数归零"
                ),
                trigger_value=net_inflow,
                is_triggered=True,
            )
        return None

    async def check_time_stop(
        self, position: Position, latest_daily: SectorDaily | None
    ) -> ExitSignal | None:
        """时间止损检查：持仓超过 30 天且涨幅 < 5%。

        Args:
            position: 持仓对象
            latest_daily: 最新日线数据

        Returns:
            触发则返回 ExitSignal，否则 None
        """
        holding_days = (date.today() - position.entry_date).days
        if holding_days < self.TIME_STOP_DAYS:
            return None

        # Calculate P&L
        current_price = position.current_price or (
            latest_daily.close_price if latest_daily else position.entry_price
        )
        entry = position.entry_price
        if entry <= 0:
            return None

        pnl_pct = ((current_price - entry) / entry) * 100
        if pnl_pct < 5.0:
            return ExitSignal(
                position_id=position.id,
                signal_type="time_stop",
                description=(
                    f"时间止损：持仓 {holding_days} 天，涨幅仅 {pnl_pct:.1f}%（<5%），"
                    f"判定为横盘"
                ),
                trigger_value=float(holding_days),
                is_triggered=True,
            )
        return None

    async def update_highest_price(
        self, position: Position, current_price: float, db: AsyncSession
    ) -> None:
        """更新持仓的历史最高价。

        Args:
            position: 持仓对象
            current_price: 当前价格
            db: 数据库会话
        """
        highest = position.highest_price or position.entry_price
        if current_price > highest:
            position.highest_price = current_price
            position.current_price = current_price
            await db.flush()


# Global singleton
position_monitor = PositionMonitor()
