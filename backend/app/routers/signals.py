"""Signal API endpoints."""

from fastapi import APIRouter, HTTPException, Query

from app.dependencies import DbSession
from app.repositories.sector_repo import SectorRepository
from app.repositories.signal_repo import SignalRepository
from app.schemas.signal import ResonanceSignalResponse, SignalListResponse, SignalResponse

router = APIRouter(prefix="/signals", tags=["signals"])


@router.get("/top", response_model=SignalListResponse)
async def get_top_signals(
    db: DbSession,
    limit: int = Query(default=10, ge=1, le=50, description="返回条数"),
) -> SignalListResponse:
    """获取轮动强度 Top N 信号（按综合得分降序）。

    Args:
        db: 数据库会话
        limit: 返回条数（默认10，最大50）

    Returns:
        信号列表
    """
    repo = SignalRepository(db)
    signals = await repo.get_latest_signals(top_n=limit)

    items: list[SignalResponse] = []
    sector_repo = SectorRepository(db)

    for sig in signals:
        sector = await sector_repo.get_by_id(sig.sector_id)
        item = SignalResponse(
            id=sig.id,
            sector_id=sig.sector_id,
            trade_date=sig.trade_date,
            policy_score=sig.policy_score,
            fund_score=sig.fund_score,
            tech_score=sig.tech_score,
            composite_score=sig.composite_score,
            signal_type=sig.signal_type,
            is_resonance=sig.is_resonance,
            calculated_at=sig.calculated_at,
            sector_code=sector.sector_code if sector else None,
            sector_name=sector.sector_name if sector else None,
        )
        items.append(item)

    trade_date = signals[0].trade_date if signals else None
    return SignalListResponse(items=items, total=len(items), trade_date=trade_date)


@router.get("/resonance", response_model=ResonanceSignalResponse)
async def get_resonance_signals(
    db: DbSession,
) -> ResonanceSignalResponse:
    """获取当前三维共振信号列表。

    Args:
        db: 数据库会话

    Returns:
        共振信号列表
    """
    repo = SignalRepository(db)
    signals = await repo.get_resonance_signals()

    items: list[SignalResponse] = []
    sector_repo = SectorRepository(db)

    for sig in signals:
        sector = await sector_repo.get_by_id(sig.sector_id)
        item = SignalResponse(
            id=sig.id,
            sector_id=sig.sector_id,
            trade_date=sig.trade_date,
            policy_score=sig.policy_score,
            fund_score=sig.fund_score,
            tech_score=sig.tech_score,
            composite_score=sig.composite_score,
            signal_type=sig.signal_type,
            is_resonance=sig.is_resonance,
            calculated_at=sig.calculated_at,
            sector_code=sector.sector_code if sector else None,
            sector_name=sector.sector_name if sector else None,
        )
        items.append(item)

    return ResonanceSignalResponse(items=items, total=len(items))


@router.get("/{sector_code}/history", response_model=list[SignalResponse])
async def get_signal_history(
    sector_code: str,
    db: DbSession,
    days: int = Query(default=30, ge=1, le=365, description="回溯天数"),
) -> list[SignalResponse]:
    """获取指定板块的信号历史。

    Args:
        sector_code: 板块代码
        db: 数据库会话
        days: 回溯天数（默认30天）

    Returns:
        信号历史列表
    """
    sector_repo = SectorRepository(db)
    sector = await sector_repo.get_sector_by_code(sector_code)
    if sector is None:
        raise HTTPException(status_code=404, detail=f"板块 {sector_code} 不存在")

    signal_repo = SignalRepository(db)
    signals = await signal_repo.get_signals_by_sector(sector.id, days=days)

    return [
        SignalResponse(
            id=sig.id,
            sector_id=sig.sector_id,
            trade_date=sig.trade_date,
            policy_score=sig.policy_score,
            fund_score=sig.fund_score,
            tech_score=sig.tech_score,
            composite_score=sig.composite_score,
            signal_type=sig.signal_type,
            is_resonance=sig.is_resonance,
            calculated_at=sig.calculated_at,
            sector_code=sector.sector_code,
            sector_name=sector.sector_name,
        )
        for sig in signals
    ]
