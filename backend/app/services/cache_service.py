"""In-memory cache service with TTL support."""

import time
from typing import Any

from loguru import logger


class CacheEntry:
    """缓存条目，带过期时间。"""

    __slots__ = ("value", "expire_at")

    def __init__(self, value: Any, ttl_seconds: float) -> None:
        self.value: Any = value
        self.expire_at: float = time.time() + ttl_seconds

    @property
    def is_expired(self) -> bool:
        """判断缓存是否已过期。"""
        return time.time() > self.expire_at


class CacheService:
    """内存缓存服务，支持 TTL 过期。

    使用 dict 存储缓存条目，每次 get 时检查过期状态。
    适合单进程应用场景，不引入 Redis 依赖。

    默认 TTL 配置：
    - 行情数据：30秒
    - 资金流向：300秒（5分钟）
    - 政策资讯：1800秒（30分钟）
    """

    # 默认 TTL 常量（秒）
    TTL_REALTIME: int = 30
    TTL_FUND_FLOW: int = 300
    TTL_POLICY: int = 1800
    TTL_DEFAULT: int = 60

    def __init__(self) -> None:
        self._store: dict[str, CacheEntry] = {}

    def set(self, key: str, value: Any, ttl_seconds: float | None = None) -> None:
        """设置缓存值。

        Args:
            key: 缓存键
            value: 缓存值
            ttl_seconds: 过期时间（秒），默认使用 TTL_DEFAULT
        """
        if ttl_seconds is None:
            ttl_seconds = self.TTL_DEFAULT
        self._store[key] = CacheEntry(value, ttl_seconds)
        logger.debug(f"[Cache] SET {key} (TTL={ttl_seconds}s)")

    def get(self, key: str) -> Any | None:
        """获取缓存值（过期则返回 None 并清除）。

        Args:
            key: 缓存键

        Returns:
            缓存值，如果不存在或已过期则返回 None
        """
        entry = self._store.get(key)
        if entry is None:
            return None
        if entry.is_expired:
            del self._store[key]
            logger.debug(f"[Cache] EXPIRED {key}")
            return None
        logger.debug(f"[Cache] HIT {key}")
        return entry.value

    def invalidate(self, key: str) -> bool:
        """手动使指定缓存失效。

        Args:
            key: 缓存键

        Returns:
            是否成功删除（键不存在返回 False）
        """
        if key in self._store:
            del self._store[key]
            logger.debug(f"[Cache] INVALIDATE {key}")
            return True
        return False

    def clear_all(self) -> int:
        """清除所有缓存。

        Returns:
            清除的条目数
        """
        count = len(self._store)
        self._store.clear()
        logger.info(f"[Cache] CLEAR ALL ({count} entries)")
        return count

    def cleanup_expired(self) -> int:
        """清理所有已过期的缓存条目。

        Returns:
            清理的条目数
        """
        expired_keys = [k for k, v in self._store.items() if v.is_expired]
        for key in expired_keys:
            del self._store[key]
        if expired_keys:
            logger.debug(f"[Cache] CLEANUP {len(expired_keys)} expired entries")
        return len(expired_keys)

    @property
    def size(self) -> int:
        """当前缓存条目数（含可能已过期但未清理的）。"""
        return len(self._store)


# Global cache singleton
cache_service = CacheService()
