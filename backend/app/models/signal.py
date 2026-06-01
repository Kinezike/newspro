"""Signal ORM model."""

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.sector import Sector


class Signal(Base):
    """板块轮动信号模型。"""

    __tablename__ = "signals"
    __table_args__ = (
        UniqueConstraint("sector_id", "trade_date", name="uq_signal"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sector_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trade_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    policy_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    fund_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    tech_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    composite_score: Mapped[float | None] = mapped_column(Float, nullable=True, index=True)
    signal_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_resonance: Mapped[bool | None] = mapped_column(Boolean, default=False, nullable=True)
    calculated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationship
    sector: Mapped["Sector"] = relationship("Sector", back_populates="signals")

    def __repr__(self) -> str:
        return f"<Signal(sector_id={self.sector_id}, date={self.trade_date}, score={self.composite_score})>"
