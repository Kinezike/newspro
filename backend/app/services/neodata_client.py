"""NeoData Financial API client for fetching market data."""

from typing import Any

import httpx
from loguru import logger

from app.config import settings


class NeoDataClient:
    """NeoData 金融数据 API 客户端。

    提供板块行情、资金流向、历史日线、ETF数据、财经资讯等接口调用。
    采用 httpx.AsyncClient 异步请求，支持重试和超时控制。
    """

    BASE_URL: str = "https://api.neodata.com/v1"
    MAX_RETRIES: int = 3
    TIMEOUT: float = 30.0

    def __init__(self) -> None:
        self._api_key: str = settings.NEODATA_API_KEY
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """获取或创建 HTTP 客户端实例。"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.BASE_URL,
                timeout=httpx.Timeout(self.TIMEOUT),
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
            )
        return self._client

    async def close(self) -> None:
        """关闭 HTTP 客户端。"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def _request(
        self, method: str, endpoint: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any] | list[dict[str, Any]]:
        """发送带重试的 HTTP 请求。

        Args:
            method: HTTP 方法 (GET/POST)
            endpoint: API 端点路径
            params: 查询参数

        Returns:
            API 响应 JSON 数据

        Raises:
            httpx.HTTPStatusError: HTTP 状态码错误
            httpx.TimeoutException: 请求超时
        """
        client = await self._get_client()
        last_exception: Exception | None = None

        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                response = await client.request(method, endpoint, params=params)
                response.raise_for_status()
                data = response.json()
                return data.get("data", data) if isinstance(data, dict) else data
            except httpx.TimeoutException as e:
                last_exception = e
                logger.warning(
                    f"[NeoData] 请求超时 (尝试 {attempt}/{self.MAX_RETRIES}): {endpoint}"
                )
            except httpx.HTTPStatusError as e:
                last_exception = e
                if e.response.status_code >= 500:
                    logger.warning(
                        f"[NeoData] 服务器错误 {e.response.status_code} "
                        f"(尝试 {attempt}/{self.MAX_RETRIES}): {endpoint}"
                    )
                else:
                    # Client error, don't retry
                    logger.error(f"[NeoData] 客户端错误 {e.response.status_code}: {endpoint}")
                    raise
            except httpx.RequestError as e:
                last_exception = e
                logger.warning(
                    f"[NeoData] 网络错误 (尝试 {attempt}/{self.MAX_RETRIES}): {endpoint} - {e}"
                )

        logger.error(f"[NeoData] 请求失败，已重试 {self.MAX_RETRIES} 次: {endpoint}")
        raise last_exception  # type: ignore[misc]

    async def fetch_sector_realtime(self, sector_type: str) -> list[dict[str, Any]]:
        """拉取板块实时行情数据。

        Args:
            sector_type: 板块类型 ("industry" 或 "concept")

        Returns:
            板块行情数据列表，每项包含：
            - sector_code, sector_name, latest_price, change_pct, volume, turnover
        """
        logger.info(f"[NeoData] 拉取 {sector_type} 板块实时行情")
        result = await self._request("GET", "/sectors/realtime", params={"type": sector_type})
        if isinstance(result, list):
            return result
        return result.get("items", []) if isinstance(result, dict) else []

    async def fetch_sector_fund_flow(self, sector_code: str) -> dict[str, Any]:
        """拉取指定板块资金流向数据。

        Args:
            sector_code: 板块代码

        Returns:
            资金流向数据字典，包含：
            - net_inflow, main_inflow, north_inflow, margin_balance, etf_share_change
        """
        logger.info(f"[NeoData] 拉取板块资金流向: {sector_code}")
        result = await self._request("GET", f"/sectors/{sector_code}/fund-flow")
        return result if isinstance(result, dict) else {}

    async def fetch_sector_daily(
        self, sector_code: str, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """拉取板块历史日线数据。

        Args:
            sector_code: 板块代码
            start_date: 起始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)

        Returns:
            日线数据列表，每项包含：
            - trade_date, open, close, high, low, volume, turnover, change_pct
        """
        logger.info(f"[NeoData] 拉取板块日线: {sector_code} ({start_date} ~ {end_date})")
        result = await self._request(
            "GET",
            f"/sectors/{sector_code}/daily",
            params={"start_date": start_date, "end_date": end_date},
        )
        if isinstance(result, list):
            return result
        return result.get("items", []) if isinstance(result, dict) else []

    async def fetch_etf_flow(self, etf_code: str) -> dict[str, Any]:
        """拉取 ETF 资金流向数据。

        Args:
            etf_code: ETF 代码

        Returns:
            ETF 资金流向字典
        """
        logger.info(f"[NeoData] 拉取 ETF 资金流向: {etf_code}")
        result = await self._request("GET", f"/etf/{etf_code}/flow")
        return result if isinstance(result, dict) else {}

    async def fetch_news(self, query: str) -> list[dict[str, Any]]:
        """拉取财经资讯/政策新闻。

        Args:
            query: 搜索关键词

        Returns:
            资讯列表，每项包含：
            - title, source, content_summary, publish_time, raw_content
        """
        logger.info(f"[NeoData] 搜索财经资讯: {query}")
        result = await self._request("GET", "/news", params={"query": query})
        if isinstance(result, list):
            return result
        return result.get("items", []) if isinstance(result, dict) else []

    async def fetch_tech_indicators(self, sector_code: str) -> dict[str, Any]:
        """拉取板块技术指标（MA、MACD等）。

        Args:
            sector_code: 板块代码

        Returns:
            技术指标字典，包含：
            - ma5, ma10, ma20, macd, macd_signal, macd_hist
        """
        logger.info(f"[NeoData] 拉取技术指标: {sector_code}")
        result = await self._request("GET", f"/sectors/{sector_code}/indicators")
        return result if isinstance(result, dict) else {}


# Global client singleton
neodata_client = NeoDataClient()
