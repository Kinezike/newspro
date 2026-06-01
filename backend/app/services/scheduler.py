"""APScheduler-based task scheduler for periodic data fetching and signal computation."""

from datetime import datetime, time, timezone, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from loguru import logger

from app.services.data_fetcher import data_fetcher

# Scheduler instance
_scheduler: AsyncIOScheduler | None = None

# Trading hours (China market: 9:15 - 15:30 CST = UTC+8)
TRADING_START: time = time(9, 15)
TRADING_END: time = time(15, 30)
CHINA_TZ_OFFSET: timedelta = timedelta(hours=8)


def _is_trading_hours() -> bool:
    """判断当前是否在交易时间段内（9:15 - 15:30 北京时间）。

    Returns:
        True 如果当前在交易时间段内
    """
    now_utc = datetime.now(timezone.utc)
    now_china = now_utc + CHINA_TZ_OFFSET
    current_time = now_china.time()
    weekday = now_china.weekday()

    # Weekend check (Saturday=5, Sunday=6)
    if weekday >= 5:
        return False

    # Trading hours check
    return TRADING_START <= current_time <= TRADING_END


# ─── Data Fetching Jobs ──────────────────────────────────────────────────────


async def _job_fetch_sectors() -> None:
    """定时任务：拉取板块实时行情（仅交易时间执行）。"""
    if not _is_trading_hours():
        logger.debug("[Scheduler] 非交易时间，跳过板块行情拉取")
        return

    logger.info("[Scheduler] 执行板块行情拉取...")
    try:
        count = await data_fetcher.fetch_and_store_sectors()
        logger.info(f"[Scheduler] 板块行情拉取完成: {count} 条")
    except Exception as e:
        logger.error(f"[Scheduler] 板块行情拉取异常: {e}")


async def _job_fetch_fund_flows() -> None:
    """定时任务：拉取资金流向（仅交易时间执行）。"""
    if not _is_trading_hours():
        logger.debug("[Scheduler] 非交易时间，跳过资金流向拉取")
        return

    logger.info("[Scheduler] 执行资金流向拉取...")
    try:
        count = await data_fetcher.fetch_and_store_fund_flows()
        logger.info(f"[Scheduler] 资金流向拉取完成: {count} 条")
    except Exception as e:
        logger.error(f"[Scheduler] 资金流向拉取异常: {e}")


async def _job_fetch_policies() -> None:
    """定时任务：拉取政策资讯（全天执行）。"""
    logger.info("[Scheduler] 执行政策资讯拉取...")
    try:
        count = await data_fetcher.fetch_and_store_policies()
        logger.info(f"[Scheduler] 政策资讯拉取完成: 新增 {count} 条")
    except Exception as e:
        logger.error(f"[Scheduler] 政策资讯拉取异常: {e}")


# ─── Core Engine Jobs ────────────────────────────────────────────────────────


async def _job_calculate_signals() -> None:
    """定时任务：计算板块轮动信号（仅交易时间执行）。"""
    if not _is_trading_hours():
        logger.debug("[Scheduler] 非交易时间，跳过信号计算")
        return

    logger.info("[Scheduler] 执行信号计算...")
    try:
        from app.database import async_session_factory
        from app.services.signal_engine import signal_engine

        async with async_session_factory() as session:
            signals = await signal_engine.calculate_all_signals(session)
            await session.commit()
            logger.info(f"[Scheduler] 信号计算完成: {len(signals)} 个")
    except Exception as e:
        logger.error(f"[Scheduler] 信号计算异常: {e}")


async def _job_analyze_policies() -> None:
    """定时任务：对未分析的政策进行 LLM 结构化提取（随政策拉取之后执行）。"""
    logger.info("[Scheduler] 执行政策分析...")
    try:
        from app.database import async_session_factory
        from app.models.policy import Policy
        from app.repositories.policy_repo import PolicyRepository
        from app.repositories.sector_repo import SectorRepository
        from app.services.policy_analyzer import policy_analyzer

        from sqlalchemy import select

        async with async_session_factory() as session:
            # Find unanalyzed policies
            stmt = (
                select(Policy)
                .where(Policy.analyzed_at == None)  # noqa: E711
                .order_by(Policy.id.desc())
                .limit(10)
            )
            result = await session.execute(stmt)
            policies = list(result.scalars().all())

            if not policies:
                logger.debug("[Scheduler] 无待分析政策")
                return

            sector_repo = SectorRepository(session)
            policy_repo = PolicyRepository(session)

            for policy in policies:
                try:
                    analysis = await policy_analyzer.analyze_policy(
                        policy.title, policy.raw_content or ""
                    )

                    # Update policy with analysis results
                    policy.content_summary = analysis.summary
                    policy.source = analysis.source or policy.source
                    policy.impact_level = analysis.impact_level
                    policy.validity_period = analysis.validity_period
                    policy.analyzed_at = datetime.now(timezone.utc)

                    # Create sector mappings
                    from app.models.policy_sector_mapping import PolicySectorMapping

                    for sector_map in analysis.sectors:
                        # Try to find the sector by name
                        sectors = await sector_repo.get_all_sectors()
                        matched_sector = None
                        for s in sectors:
                            if sector_map.sector_name in s.sector_name or s.sector_name in sector_map.sector_name:
                                matched_sector = s
                                break

                        if matched_sector:
                            mapping = PolicySectorMapping(
                                policy_id=policy.id,
                                sector_id=matched_sector.id,
                                benefit_score=sector_map.benefit_score,
                                reasoning=sector_map.reasoning,
                            )
                            session.add(mapping)

                except Exception as e:
                    logger.warning(f"[Scheduler] 分析政策 '{policy.title[:30]}' 失败: {e}")

            await session.commit()
            logger.info(f"[Scheduler] 政策分析完成: {len(policies)} 条")

    except Exception as e:
        logger.error(f"[Scheduler] 政策分析任务异常: {e}")


async def _job_monitor_positions() -> None:
    """定时任务：持仓出场条件监控（仅交易时间执行）。"""
    if not _is_trading_hours():
        logger.debug("[Scheduler] 非交易时间，跳过持仓监控")
        return

    logger.info("[Scheduler] 执行持仓监控...")
    try:
        from app.database import async_session_factory
        from app.models.position import Position
        from app.services.position_monitor import position_monitor
        from app.services.wechat_pusher import wechat_pusher

        async with async_session_factory() as session:
            exit_signals = await position_monitor.check_all_positions(session)
            await session.commit()

            # Push exit alerts
            for exit_sig in exit_signals:
                position = await session.get(Position, exit_sig.position_id)
                if position:
                    await wechat_pusher.push_exit_alert(position, exit_sig)

            if exit_signals:
                logger.info(f"[Scheduler] 持仓监控: {len(exit_signals)} 个出场信号触发")
    except Exception as e:
        logger.error(f"[Scheduler] 持仓监控异常: {e}")


async def _job_daily_summary() -> None:
    """定时任务：每日收盘汇总推送（15:30 收盘后执行）。"""
    logger.info("[Scheduler] 执行每日汇总推送...")
    try:
        from app.database import async_session_factory
        from app.repositories.signal_repo import SignalRepository
        from app.services.wechat_pusher import wechat_pusher

        async with async_session_factory() as session:
            signal_repo = SignalRepository(session)
            top_signals = await signal_repo.get_latest_signals(top_n=5)
            await wechat_pusher.push_daily_summary(top_signals)

        logger.info("[Scheduler] 每日汇总推送完成")
    except Exception as e:
        logger.error(f"[Scheduler] 每日汇总推送异常: {e}")


# ─── Scheduler Lifecycle ─────────────────────────────────────────────────────


def start_scheduler() -> AsyncIOScheduler:
    """启动定时调度器，注册所有定时任务。

    Returns:
        启动后的调度器实例
    """
    global _scheduler

    if _scheduler is not None and _scheduler.running:
        logger.warning("[Scheduler] 调度器已在运行中")
        return _scheduler

    _scheduler = AsyncIOScheduler()

    # ── Data Fetching Jobs ──

    # Job 1: 板块行情 — 每30秒
    _scheduler.add_job(
        _job_fetch_sectors,
        trigger=IntervalTrigger(seconds=30),
        id="fetch_sectors",
        name="拉取板块实时行情",
        replace_existing=True,
    )

    # Job 2: 资金流向 — 每5分钟
    _scheduler.add_job(
        _job_fetch_fund_flows,
        trigger=IntervalTrigger(minutes=5),
        id="fetch_fund_flows",
        name="拉取板块资金流向",
        replace_existing=True,
    )

    # Job 3: 政策资讯 — 每30分钟
    _scheduler.add_job(
        _job_fetch_policies,
        trigger=IntervalTrigger(minutes=30),
        id="fetch_policies",
        name="拉取政策资讯",
        replace_existing=True,
    )

    # ── Core Engine Jobs ──

    # Job 4: 信号计算 — 每5分钟（交易时间内）
    _scheduler.add_job(
        _job_calculate_signals,
        trigger=IntervalTrigger(minutes=5),
        id="calculate_signals",
        name="计算板块轮动信号",
        replace_existing=True,
    )

    # Job 5: 政策分析 — 每30分钟（紧随政策拉取之后，延迟1分钟）
    _scheduler.add_job(
        _job_analyze_policies,
        trigger=IntervalTrigger(minutes=30, start_date=datetime.now() + timedelta(minutes=1)),
        id="analyze_policies",
        name="LLM政策分析",
        replace_existing=True,
    )

    # Job 6: 持仓监控 — 每5分钟（交易时间内）
    _scheduler.add_job(
        _job_monitor_positions,
        trigger=IntervalTrigger(minutes=5),
        id="monitor_positions",
        name="持仓出场监控",
        replace_existing=True,
    )

    # Job 7: 每日汇总 — 每天 15:35（收盘后5分钟，北京时间 = UTC 7:35）
    _scheduler.add_job(
        _job_daily_summary,
        trigger=CronTrigger(hour=7, minute=35, day_of_week="mon-fri"),
        id="daily_summary",
        name="每日汇总推送",
        replace_existing=True,
    )

    _scheduler.start()
    logger.info(
        "[Scheduler] 定时调度器已启动 "
        "(板块30s / 资金5min / 政策30min / 信号5min / 分析30min / 持仓5min / 汇总15:35)"
    )
    return _scheduler


def stop_scheduler() -> None:
    """停止定时调度器。"""
    global _scheduler

    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("[Scheduler] 定时调度器已停止")
    _scheduler = None


def get_scheduler() -> AsyncIOScheduler | None:
    """获取当前调度器实例。

    Returns:
        调度器实例或 None
    """
    return _scheduler
