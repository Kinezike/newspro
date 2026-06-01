"""Policy repository for database operations."""

from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.policy import Policy
from app.models.policy_sector_mapping import PolicySectorMapping
from app.repositories.base import BaseRepository


class PolicyRepository(BaseRepository[Policy]):
    """政策/资讯 Repository。"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Policy, session)

    async def get_recent_policies(self, days: int = 7) -> list[Policy]:
        """获取最近 N 天的政策/资讯。

        Args:
            days: 回溯天数（默认7天）

        Returns:
            政策列表（按发布时间降序）
        """
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        stmt = (
            select(Policy)
            .where(Policy.publish_time >= cutoff)
            .order_by(Policy.publish_time.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_policies_by_sector(self, sector_id: int) -> list[Policy]:
        """获取与指定板块关联的政策列表。

        Args:
            sector_id: 板块 ID

        Returns:
            关联政策列表（按发布时间降序）
        """
        stmt = (
            select(Policy)
            .join(PolicySectorMapping, PolicySectorMapping.policy_id == Policy.id)
            .where(PolicySectorMapping.sector_id == sector_id)
            .order_by(Policy.publish_time.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create_policy_with_mappings(
        self, policy_data: dict[str, Any], mappings: list[dict[str, Any]]
    ) -> Policy:
        """创建政策并同时建立板块关联映射。

        Args:
            policy_data: 政策数据字典
            mappings: 板块关联映射列表，每项包含 sector_id, benefit_score, reasoning

        Returns:
            创建的政策对象（含关联）
        """
        # Create policy
        policy = Policy(**policy_data)
        self.session.add(policy)
        await self.session.flush()

        # Create mappings
        if mappings:
            for mapping_data in mappings:
                mapping = PolicySectorMapping(
                    policy_id=policy.id,
                    **mapping_data,
                )
                self.session.add(mapping)
            await self.session.flush()

        await self.session.refresh(policy)
        return policy

    async def exists_by_title(self, title: str) -> bool:
        """检查是否已存在同标题的政策（用于去重）。

        Args:
            title: 政策标题

        Returns:
            是否存在
        """
        stmt = select(Policy.id).where(Policy.title == title).limit(1)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
