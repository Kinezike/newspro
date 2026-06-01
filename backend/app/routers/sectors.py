"""Sector API endpoints."""

from datetime import date, timedelta

from fastapi import APIRouter, HTTPException, Query

from app.dependencies import DbSession
from app.repositories.daily_repo import SectorDailyRepository
from app.repositories.fund_flow_repo import FundFlowRepository
from app.repositories.sector_repo import SectorRepository
from app.schemas.sector import (
    FundFlowResponse,
    SectorDailyResponse,
    SectorListResponse,
    SectorResponse,
)

router = APIRouter(prefix="/sectors", tags=["sectors"])


@router.get("", response_model=SectorListResponse)
async def get_all_sectors(
    db: DbSession,
    sector_type: str | None = Query(default=None, description="过滤板块类型: industry/concept"),
) -> SectorListResponse:
    """获取全部板块列表（含实时行情+涨跌幅）。

    Args:
        db: 数据库会话
        sector_type: 可选板块类型过滤

    Returns:
        板块列表
    """
    repo = SectorRepository(db)
    if sector_type:
        sectors = await repo.get_sectors_by_type(sector_type)
    else:
        sectors = await repo.get_all_sectors()

    items = [SectorResponse.model_validate(s) for s in sectors]
    return SectorListResponse(items=items, total=len(items))


@router.get("/{code}", response_model=SectorResponse)
async def get_sector_by_code(
    code: str,
    db: DbSession,
) -> SectorResponse:
    """获取单个板块详情。

    Args:
        code: 板块代码
        db: 数据库会话

    Returns:
        板块详情

    Raises:
        HTTPException: 板块不存在
    """
    repo = SectorRepository(db)
    sector = await repo.get_sector_by_code(code)
    if sector is None:
        raise HTTPException(status_code=404, detail=f"板块 {code} 不存在")
    return SectorResponse.model_validate(sector)


@router.get("/{code}/daily", response_model=list[SectorDailyResponse])
async def get_sector_daily(
    code: str,
    db: DbSession,
    start_date: date = Query(default=None, description="起始日期 (YYYY-MM-DD)"),
    end_date: date = Query(default=None, description="结束日期 (YYYY-MM-DD)"),
) -> list[SectorDailyResponse]:
    """获取板块历史日线数据。

    Args:
        code: 板块代码
        db: 数据库会话
        start_date: 起始日期（默认30天前）
        end_date: 结束日期（默认今天）

    Returns:
        日线数据列表
    """
    # Resolve sector
    sector_repo = SectorRepository(db)
    sector = await sector_repo.get_sector_by_code(code)
    if sector is None:
        raise HTTPException(status_code=404, detail=f"板块 {code} 不存在")

    # Default date range
    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = end_date - timedelta(days=30)

    daily_repo = SectorDailyRepository(db)
    dailies = await daily_repo.get_dailies_by_sector(sector.id, start_date, end_date)
    return [SectorDailyResponse.model_validate(d) for d in dailies]


@router.get("/{code}/flow", response_model=list[FundFlowResponse])
async def get_sector_fund_flow(
    code: str,
    db: DbSession,
    start_date: date = Query(default=None, description="起始日期 (YYYY-MM-DD)"),
    end_date: date = Query(default=None, description="结束日期 (YYYY-MM-DD)"),
) -> list[FundFlowResponse]:
    """获取板块资金流向历史。

    Args:
        code: 板块代码
        db: 数据库会话
        start_date: 起始日期（默认30天前）
        end_date: 结束日期（默认今天）

    Returns:
        资金流向数据列表
    """
    sector_repo = SectorRepository(db)
    sector = await sector_repo.get_sector_by_code(code)
    if sector is None:
        raise HTTPException(status_code=404, detail=f"板块 {code} 不存在")

    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = end_date - timedelta(days=30)

    flow_repo = FundFlowRepository(db)
    flows = await flow_repo.get_flows_by_sector(sector.id, start_date, end_date)
    return [FundFlowResponse.model_validate(f) for f in flows]
