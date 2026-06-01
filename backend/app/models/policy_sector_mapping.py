"""PolicySectorMapping ORM model."""

from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.policy import Policy
    from app.models.sector import Sector


class PolicySectorMapping(Base):
    """政策-板块关联映射模型。"""

    __tablename__ = "policy_sector_mappings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    policy_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("policies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    sector_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sectors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    benefit_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    reasoning: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    policy: Mapped["Policy"] = relationship("Policy", back_populates="policy_sector_mappings")
    sector: Mapped["Sector"] = relationship("Sector")

    def __repr__(self) -> str:
        return f"<PolicySectorMapping(policy={self.policy_id}, sector={self.sector_id}, score={self.benefit_score})>"
