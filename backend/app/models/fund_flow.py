"""FundFlow ORM model."""

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Float, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.sector import Sector


class FundFlow(Base):
    """板块资金流向模型。"""

    __tablename__ = "fund_flows"
    __table_args__ = (
        UniqueConstraint("sector_id", "trade_date", name="uq_fund_flow"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sector_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    net_inflow: Mapped[float | None] = mapped_column(Float, nullable=True)
    main_inflow: Mapped[float | None] = mapped_column(Float, nullable=True)
    north_inflow: Mapped[float | None] = mapped_column(Float, nullable=True)
    margin_balance: Mapped[float | None] = mapped_column(Float, nullable=True)
    etf_share_change: Mapped[float | None] = mapped_column(Float, nullable=True)
    consecutive_inflow_days: Mapped[int | None] = mapped_column(Integer, default=0, nullable=True)

    # Relationship
    sector: Mapped["Sector"] = relationship("Sector", back_populates="fund_flows")

    def __repr__(self) -> str:
        return f"<FundFlow(sector_id={self.sector_id}, date={self.trade_date}, net={self.net_inflow})>"
