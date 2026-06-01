"""Sector-related Pydantic schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class SectorBase(BaseModel):
    """板块基础字段。"""

    sector_code: str = Field(description="板块代码")
    sector_name: str = Field(description="板块名称")
    sector_type: str = Field(description="板块类型 (industry/concept)")


class SectorResponse(SectorBase):
    """板块响应模型（含行情数据）。"""

    id: int = Field(description="板块 ID")
    latest_price: float | None = Field(default=None, description="最新价格")
    change_pct: float | None = Field(default=None, description="涨跌幅(%)")
    volume: int | None = Field(default=None, description="成交量")
    turnover: int | None = Field(default=None, description="成交额")
    updated_at: datetime = Field(description="最后更新时间")

    model_config = {"from_attributes": True}


class SectorListResponse(BaseModel):
    """板块列表响应。"""

    items: list[SectorResponse] = Field(default_factory=list, description="板块列表")
    total: int = Field(default=0, description="总数")


class SectorDailyResponse(BaseModel):
    """板块日线数据响应。"""

    id: int = Field(description="记录 ID")
    sector_id: int = Field(description="板块 ID")
    trade_date: date = Field(description="交易日期")
    open_price: float | None = Field(default=None, description="开盘价")
    close_price: float | None = Field(default=None, description="收盘价")
    high_price: float | None = Field(default=None, description="最高价")
    low_price: float | None = Field(default=None, description="最低价")
    volume: int | None = Field(default=None, description="成交量")
    turnover: int | None = Field(default=None, description="成交额")
    change_pct: float | None = Field(default=None, description="涨跌幅(%)")
    ma5: float | None = Field(default=None, description="5日均线")
    ma10: float | None = Field(default=None, description="10日均线")
    ma20: float | None = Field(default=None, description="20日均线")
    macd: float | None = Field(default=None, description="MACD值")
    macd_signal: float | None = Field(default=None, description="MACD信号线")
    macd_hist: float | None = Field(default=None, description="MACD柱状图")

    model_config = {"from_attributes": True}


class FundFlowResponse(BaseModel):
    """资金流向响应模型。"""

    id: int = Field(description="记录 ID")
    sector_id: int = Field(description="板块 ID")
    trade_date: date = Field(description="交易日期")
    net_inflow: float | None = Field(default=None, description="净流入(元)")
    main_inflow: float | None = Field(default=None, description="主力净流入(元)")
    north_inflow: float | None = Field(default=None, description="北向资金净流入(元)")
    margin_balance: float | None = Field(default=None, description="融资余额(元)")
    etf_share_change: float | None = Field(default=None, description="ETF份额变化")
    consecutive_inflow_days: int | None = Field(default=None, description="连续净流入天数")

    model_config = {"from_attributes": True}
