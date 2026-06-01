"""Position API endpoints."""

from datetime import date

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.dependencies import DbSession
from app.models.exit_signal import ExitSignal
from app.models.position import Position
from app.repositories.sector_repo import SectorRepository

router = APIRouter(prefix="/positions", tags=["positions"])


# Request schemas
class PositionCreateRequest(BaseModel):
    """新增持仓请求。"""

    etf_code: str = Field(description="ETF 代码")
    etf_name: str | None = Field(default=None, description="ETF 名称")
    entry_price: float = Field(gt=0, description="入场价格")
    sector_code: str = Field(description="关联板块代码")


class PositionExitRequest(BaseModel):
    """手动平仓请求。"""

    exit_reason: str = Field(default="manual", description="出场原因")


# Response schemas
class PositionResponse(BaseModel):
    """持仓响应模型。"""

    id: int
    etf_code: str
    etf_name: str | None = None
    sector_id: int
    entry_price: float
    entry_date: date
    highest_price: float | None = None
    current_price: float | None = None
    status: str
    exit_reason: str | None = None
    exit_date: date | None = None
    exit_signals_count: int = 0

    model_config = {"from_attributes": True}


class ExitSignalResponse(BaseModel):
    """出场信号响应模型。"""

    id: int
    position_id: int
    signal_type: str
    description: str | None = None
    trigger_value: float | None = None
    is_triggered: bool
    triggered_at: str | None = None

    model_config = {"from_attributes": True}


@router.get("", response_model=list[PositionResponse])
async def get_positions(
    db: DbSession,
    status: str | None = None,
) -> list[PositionResponse]:
    """获取持仓列表（含出场信号状态）。

    Args:
        db: 数据库会话
        status: 可选状态过滤 (active/exited)

    Returns:
        持仓列表
    """
    stmt = select(Position)
    if status:
        stmt = stmt.where(Position.status == status)
    stmt = stmt.order_by(Position.entry_date.desc())

    result = await db.execute(stmt)
    positions = list(result.scalars().all())

    items: list[PositionResponse] = []
    for pos in positions:
        items.append(PositionResponse(
            id=pos.id,
            etf_code=pos.etf_code,
            etf_name=pos.etf_name,
            sector_id=pos.sector_id,
            entry_price=pos.entry_price,
            entry_date=pos.entry_date,
            highest_price=pos.highest_price,
            current_price=pos.current_price,
            status=pos.status,
            exit_reason=pos.exit_reason,
            exit_date=pos.exit_date,
            exit_signals_count=len(pos.exit_signals) if pos.exit_signals else 0,
        ))
    return items


@router.post("", response_model=PositionResponse, status_code=201)
async def create_position(
    body: PositionCreateRequest,
    db: DbSession,
) -> PositionResponse:
    """新增持仓。

    Args:
        body: 持仓创建请求
        db: 数据库会话

    Returns:
        创建的持仓

    Raises:
        HTTPException: 板块不存在
    """
    # Resolve sector
    sector_repo = SectorRepository(db)
    sector = await sector_repo.get_sector_by_code(body.sector_code)
    if sector is None:
        raise HTTPException(status_code=404, detail=f"板块 {body.sector_code} 不存在")

    position = Position(
        etf_code=body.etf_code,
        etf_name=body.etf_name,
        sector_id=sector.id,
        entry_price=body.entry_price,
        entry_date=date.today(),
        highest_price=body.entry_price,
        current_price=body.entry_price,
        status="active",
    )
    db.add(position)
    await db.flush()
    await db.refresh(position)

    return PositionResponse(
        id=position.id,
        etf_code=position.etf_code,
        etf_name=position.etf_name,
        sector_id=position.sector_id,
        entry_price=position.entry_price,
        entry_date=position.entry_date,
        highest_price=position.highest_price,
        current_price=position.current_price,
        status=position.status,
        exit_reason=position.exit_reason,
        exit_date=position.exit_date,
        exit_signals_count=0,
    )


@router.put("/{position_id}/exit", response_model=PositionResponse)
async def exit_position(
    position_id: int,
    body: PositionExitRequest,
    db: DbSession,
) -> PositionResponse:
    """手动平仓。

    Args:
        position_id: 持仓 ID
        body: 平仓请求
        db: 数据库会话

    Returns:
        更新后的持仓

    Raises:
        HTTPException: 持仓不存在或已平仓
    """
    position = await db.get(Position, position_id)
    if position is None:
        raise HTTPException(status_code=404, detail=f"持仓 {position_id} 不存在")
    if position.status == "exited":
        raise HTTPException(status_code=400, detail="持仓已平仓")

    position.status = "exited"
    position.exit_reason = body.exit_reason
    position.exit_date = date.today()
    await db.flush()
    await db.refresh(position)

    return PositionResponse(
        id=position.id,
        etf_code=position.etf_code,
        etf_name=position.etf_name,
        sector_id=position.sector_id,
        entry_price=position.entry_price,
        entry_date=position.entry_date,
        highest_price=position.highest_price,
        current_price=position.current_price,
        status=position.status,
        exit_reason=position.exit_reason,
        exit_date=position.exit_date,
        exit_signals_count=len(position.exit_signals) if position.exit_signals else 0,
    )


@router.get("/exits", response_model=list[ExitSignalResponse])
async def get_exit_signals(
    db: DbSession,
) -> list[ExitSignalResponse]:
    """获取所有已触发的出场信号历史。

    Args:
        db: 数据库会话

    Returns:
        出场信号列表
    """
    stmt = (
        select(ExitSignal)
        .where(ExitSignal.is_triggered == True)  # noqa: E712
        .order_by(ExitSignal.id.desc())
        .limit(100)
    )
    result = await db.execute(stmt)
    signals = list(result.scalars().all())

    return [
        ExitSignalResponse(
            id=s.id,
            position_id=s.position_id,
            signal_type=s.signal_type,
            description=s.description,
            trigger_value=s.trigger_value,
            is_triggered=s.is_triggered,
            triggered_at=s.triggered_at.isoformat() if s.triggered_at else None,
        )
        for s in signals
    ]
