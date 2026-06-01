"""Data fetching orchestrator — coordinates API calls, caching, and persistence."""

from datetime import date, datetime, timezone

from loguru import logger

from app.database import async_session_factory
from app.repositories.fund_flow_repo import FundFlowRepository
from app.repositories.policy_repo import PolicyRepository
from app.repositories.sector_repo import SectorRepository
from app.services.cache_service import CacheService, cache_service
from app.services.neodata_client import NeoDataClient, neodata_client


class DataFetcher:
    """数据拉取编排器。

    负责：
    1. 检查缓存是否过期
    2. 调用 NeoData API 拉取数据
    3. 数据转换与持久化
    4. 更新缓存
    """

    CACHE_KEY_SECTORS_INDUSTRY: str = "sectors:industry:realtime"
    CACHE_KEY_SECTORS_CONCEPT: str = "sectors:concept:realtime"
    CACHE_KEY_FUND_FLOWS: str = "fund_flows:all"
    CACHE_KEY_POLICIES: str = "policies:latest"

    def __init__(
        self,
        client: NeoDataClient | None = None,
        cache: CacheService | None = None,
    ) -> None:
        self._client: NeoDataClient = client or neodata_client
        self._cache: CacheService = cache or cache_service

    async def fetch_and_store_sectors(self) -> int:
        """拉取全部板块（行业+概念）实时行情并存库。

        Returns:
            upsert 的板块记录数
        """
        total_count = 0

        for sector_type in ("industry", "concept"):
            cache_key = (
                self.CACHE_KEY_SECTORS_INDUSTRY
                if sector_type == "industry"
                else self.CACHE_KEY_SECTORS_CONCEPT
            )

            # Check cache
            cached = self._cache.get(cache_key)
            if cached is not None:
                logger.debug(f"[DataFetcher] 板块行情缓存命中: {sector_type}")
                continue

            try:
                # Fetch from API
                raw_data = await self._client.fetch_sector_realtime(sector_type)
                if not raw_data:
                    logger.warning(f"[DataFetcher] 板块行情为空: {sector_type}")
                    continue

                # Transform and persist
                sectors_to_upsert = []
                for item in raw_data:
                    sectors_to_upsert.append({
                        "sector_code": item.get("sector_code", ""),
                        "sector_name": item.get("sector_name", ""),
                        "sector_type": sector_type,
                        "latest_price": item.get("latest_price"),
                        "change_pct": item.get("change_pct"),
                        "volume": item.get("volume"),
                        "turnover": item.get("turnover"),
                    })

                async with async_session_factory() as session:
                    repo = SectorRepository(session)
                    count = await repo.batch_upsert(sectors_to_upsert)
                    await session.commit()
                    total_count += count

                # Update cache
                self._cache.set(cache_key, raw_data, CacheService.TTL_REALTIME)
                logger.info(f"[DataFetcher] 板块行情已更新: {sector_type} ({count} 条)")

            except Exception as e:
                logger.error(f"[DataFetcher] 拉取板块行情失败 ({sector_type}): {e}")

        return total_count

    async def fetch_and_store_fund_flows(self) -> int:
        """拉取全部板块资金流向数据并存库（含计算连续流入天数）。

        Returns:
            处理的资金流向记录数
        """
        # Check cache
        cached = self._cache.get(self.CACHE_KEY_FUND_FLOWS)
        if cached is not None:
            logger.debug("[DataFetcher] 资金流向缓存命中")
            return 0

        try:
            # First get all sectors
            async with async_session_factory() as session:
                sector_repo = SectorRepository(session)
                sectors = await sector_repo.get_all_sectors()

            if not sectors:
                logger.warning("[DataFetcher] 无板块数据，跳过资金流向拉取")
                return 0

            today = date.today()
            flows_to_insert: list[dict] = []

            for sector in sectors:
                try:
                    flow_data = await self._client.fetch_sector_fund_flow(sector.sector_code)
                    if not flow_data:
                        continue

                    # Calculate consecutive inflow days
                    consecutive_days = await self._calculate_consecutive_inflow(
                        sector.id, flow_data.get("net_inflow", 0)
                    )

                    flows_to_insert.append({
                        "sector_id": sector.id,
                        "trade_date": today,
                        "net_inflow": flow_data.get("net_inflow"),
                        "main_inflow": flow_data.get("main_inflow"),
                        "north_inflow": flow_data.get("north_inflow"),
                        "margin_balance": flow_data.get("margin_balance"),
                        "etf_share_change": flow_data.get("etf_share_change"),
                        "consecutive_inflow_days": consecutive_days,
                    })
                except Exception as e:
                    logger.warning(
                        f"[DataFetcher] 拉取资金流向失败 ({sector.sector_code}): {e}"
                    )

            # Batch persist
            if flows_to_insert:
                async with async_session_factory() as session:
                    flow_repo = FundFlowRepository(session)
                    count = await flow_repo.batch_insert(flows_to_insert)
                    await session.commit()

                # Update cache
                self._cache.set(self.CACHE_KEY_FUND_FLOWS, True, CacheService.TTL_FUND_FLOW)
                logger.info(f"[DataFetcher] 资金流向已更新: {count} 条")
                return count

        except Exception as e:
            logger.error(f"[DataFetcher] 拉取资金流向失败: {e}")

        return 0

    async def _calculate_consecutive_inflow(
        self, sector_id: int, today_net_inflow: float
    ) -> int:
        """计算连续净流入天数。

        如果今日净流入为正，则在前一日连续天数基础上 +1；否则归零。

        Args:
            sector_id: 板块 ID
            today_net_inflow: 今日净流入额

        Returns:
            连续净流入天数
        """
        if today_net_inflow <= 0:
            return 0

        try:
            async with async_session_factory() as session:
                flow_repo = FundFlowRepository(session)
                latest = await flow_repo.get_latest_flow(sector_id)
                if latest and latest.consecutive_inflow_days is not None:
                    return latest.consecutive_inflow_days + 1
        except Exception:
            pass

        return 1

    async def fetch_and_store_policies(self) -> int:
        """拉取最新政策/财经资讯并去重存库。

        暂不做 LLM 解析（T03 任务），仅拉取原始数据。

        Returns:
            新增的政策记录数
        """
        # Check cache
        cached = self._cache.get(self.CACHE_KEY_POLICIES)
        if cached is not None:
            logger.debug("[DataFetcher] 政策缓存命中")
            return 0

        try:
            # Fetch from multiple query keywords
            queries = ["产业政策", "板块利好", "行业支持", "财政货币政策"]
            all_news: list[dict] = []

            for query in queries:
                try:
                    news = await self._client.fetch_news(query)
                    all_news.extend(news)
                except Exception as e:
                    logger.warning(f"[DataFetcher] 拉取资讯失败 (query={query}): {e}")

            if not all_news:
                logger.info("[DataFetcher] 无新资讯")
                self._cache.set(self.CACHE_KEY_POLICIES, True, CacheService.TTL_POLICY)
                return 0

            # De-duplicate and persist
            new_count = 0
            async with async_session_factory() as session:
                policy_repo = PolicyRepository(session)

                for news_item in all_news:
                    title = news_item.get("title", "").strip()
                    if not title:
                        continue

                    # Check for duplicate
                    if await policy_repo.exists_by_title(title):
                        continue

                    policy_data = {
                        "title": title,
                        "source": news_item.get("source"),
                        "content_summary": news_item.get("content_summary"),
                        "publish_time": self._parse_datetime(news_item.get("publish_time")),
                        "raw_content": news_item.get("raw_content"),
                    }
                    await policy_repo.create(policy_data)
                    new_count += 1

                await session.commit()

            # Update cache
            self._cache.set(self.CACHE_KEY_POLICIES, True, CacheService.TTL_POLICY)
            logger.info(f"[DataFetcher] 政策资讯已更新: 新增 {new_count} 条")
            return new_count

        except Exception as e:
            logger.error(f"[DataFetcher] 拉取政策失败: {e}")
            return 0

    @staticmethod
    def _parse_datetime(value: str | None) -> datetime | None:
        """解析日期时间字符串。

        Args:
            value: ISO 格式日期时间字符串

        Returns:
            datetime 对象或 None
        """
        if not value:
            return None
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except (ValueError, TypeError):
            return None


# Global data fetcher singleton
data_fetcher = DataFetcher()
