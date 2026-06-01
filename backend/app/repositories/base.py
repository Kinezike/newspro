"""Base repository with generic CRUD operations."""

from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """通用基础 Repository，提供 CRUD 操作。

    Attributes:
        model: SQLAlchemy 模型类
        session: 异步数据库会话
    """

    def __init__(self, model: type[T], session: AsyncSession) -> None:
        self.model = model
        self.session = session

    async def get_by_id(self, entity_id: int) -> T | None:
        """根据 ID 获取单个实体。

        Args:
            entity_id: 实体主键 ID

        Returns:
            实体对象或 None
        """
        return await self.session.get(self.model, entity_id)

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[T]:
        """获取所有实体（分页）。

        Args:
            limit: 最大返回数量
            offset: 偏移量

        Returns:
            实体列表
        """
        stmt = select(self.model).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, data: dict[str, Any]) -> T:
        """创建新实体。

        Args:
            data: 实体字段字典

        Returns:
            新创建的实体对象
        """
        entity = self.model(**data)
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def update(self, entity_id: int, data: dict[str, Any]) -> T | None:
        """更新实体。

        Args:
            entity_id: 实体主键 ID
            data: 要更新的字段字典

        Returns:
            更新后的实体对象或 None
        """
        entity = await self.get_by_id(entity_id)
        if entity is None:
            return None
        for key, value in data.items():
            if hasattr(entity, key):
                setattr(entity, key, value)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def delete(self, entity_id: int) -> bool:
        """删除实体。

        Args:
            entity_id: 实体主键 ID

        Returns:
            是否成功删除
        """
        entity = await self.get_by_id(entity_id)
        if entity is None:
            return False
        await self.session.delete(entity)
        await self.session.flush()
        return True

    async def count(self) -> int:
        """获取实体总数。

        Returns:
            实体总数
        """
        from sqlalchemy import func

        stmt = select(func.count()).select_from(self.model)
        result = await self.session.execute(stmt)
        return result.scalar_one()
