"""ExitSignal ORM model."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.position import Position


class ExitSignal(Base):
    """退出信号模型。"""

    __tablename__ = "exit_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    position_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("positions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    signal_type: Mapped[str] = mapped_column(
        Enum("take_profit", "stop_loss", "reversal", "time_stop", name="exit_signal_type_enum"),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    trigger_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_triggered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    triggered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationship
    position: Mapped["Position"] = relationship("Position", back_populates="exit_signals")

    def __repr__(self) -> str:
        return f"<ExitSignal(id={self.id}, type={self.signal_type}, triggered={self.is_triggered})>"
