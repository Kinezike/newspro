"""Signal-related Pydantic schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class SignalResponse(BaseModel):
    """信号响应模型。"""

    id: int = Field(description="信号 ID")
    sector_id: int = Field(description="板块 ID")
    trade_date: date = Field(description="交易日期")
    policy_score: float | None = Field(default=None, description="政策维度得分")
    fund_score: float | None = Field(default=None, description="资金维度得分")
    tech_score: float | None = Field(default=None, description="技术维度得分")
    composite_score: float | None = Field(default=None, description="综合得分")
    signal_type: str | None = Field(default=None, description="信号类型")
    is_resonance: bool | None = Field(default=False, description="是否三维共振")
    calculated_at: datetime = Field(description="计算时间")

    # Embedded sector info for convenience
    sector_code: str | None = Field(default=None, description="板块代码")
    sector_name: str | None = Field(default=None, description="板块名称")

    model_config = {"from_attributes": True}


class SignalListResponse(BaseModel):
    """信号列表响应。"""

    items: list[SignalResponse] = Field(default_factory=list, description="信号列表")
    total: int = Field(default=0, description="总数")
    trade_date: date | None = Field(default=None, description="交易日期")


class ResonanceSignalResponse(BaseModel):
    """三维共振信号响应。"""

    items: list[SignalResponse] = Field(default_factory=list, description="共振信号列表")
    total: int = Field(default=0, description="共振信号总数")
    description: str = Field(
        default="政策+资金+技术三维同时为正的板块",
        description="共振信号说明",
    )
