"""Position ORM model."""

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.exit_signal import ExitSignal
    from app.models.sector import Sector


class Position(Base):
    """ETF持仓模型。"""

    __tablename__ = "positions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    etf_code: Mapped[str] = mapped_column(String(20), nullable=False)
    etf_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    sector_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    entry_price: Mapped[float] = mapped_column(Float, nullable=False)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    highest_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    current_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(
        Enum("active", "exited", name="position_status_enum"),
        default="active",
        nullable=False,
        index=True,
    )
    exit_reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
    exit_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Relationships
    sector: Mapped["Sector"] = relationship("Sector", back_populates="positions")
    exit_signals: Mapped[list["ExitSignal"]] = relationship(
        "ExitSignal", back_populates="position", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Position(id={self.id}, etf={self.etf_code}, status={self.status})>"
