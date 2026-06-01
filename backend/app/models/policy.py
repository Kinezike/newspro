"""Policy ORM model."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.policy_sector_mapping import PolicySectorMapping


class Policy(Base):
    """政策/资讯模型。"""

    __tablename__ = "policies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    source: Mapped[str | None] = mapped_column(String(200), nullable=True)
    content_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    publish_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True
    )
    impact_level: Mapped[str | None] = mapped_column(
        Enum("high", "medium", "low", name="impact_level_enum"),
        nullable=True,
    )
    validity_period: Mapped[str | None] = mapped_column(
        Enum("short", "medium", "long", name="validity_period_enum"),
        nullable=True,
    )
    raw_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    analyzed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    policy_sector_mappings: Mapped[list["PolicySectorMapping"]] = relationship(
        "PolicySectorMapping", back_populates="policy", cascade="all, delete-orphan", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<Policy(id={self.id}, title={self.title[:30]})>"
