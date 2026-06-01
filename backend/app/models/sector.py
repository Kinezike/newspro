"""Sector ORM model."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, Enum, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.database import Base

if TYPE_CHECKING:
    from app.models.fund_flow import FundFlow
    from app.models.position import Position
    from app.models.sector_daily import SectorDaily
    from app.models.signal import Signal


class Sector(Base):
    """板块(行业/概念)主表模型。"""

    __tablename__ = "sectors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sector_code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    sector_name: Mapped[str] = mapped_column(String(100), nullable=False)
    sector_type: Mapped[str] = mapped_column(
        Enum("industry", "concept", name="sector_type_enum"),
        nullable=False,
        index=True,
    )
    latest_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    change_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    volume: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    turnover: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    sector_dailies: Mapped[list["SectorDaily"]] = relationship(
        "SectorDaily", back_populates="sector", cascade="all, delete-orphan", lazy="selectin"
    )
    fund_flows: Mapped[list["FundFlow"]] = relationship(
        "FundFlow", back_populates="sector", cascade="all, delete-orphan", lazy="selectin"
    )
    signals: Mapped[list["Signal"]] = relationship(
        "Signal", back_populates="sector", cascade="all, delete-orphan", lazy="selectin"
    )
    positions: Mapped[list["Position"]] = relationship(
        "Position", back_populates="sector", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Sector(id={self.id}, code={self.sector_code}, name={self.sector_name})>"
