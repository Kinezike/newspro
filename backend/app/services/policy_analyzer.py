"""Policy analysis service using DeepSeek LLM API."""

from typing import Any

import httpx
from loguru import logger
from pydantic import BaseModel, Field

from app.config import Settings, settings


class SectorMapping(BaseModel):
    """政策关联板块映射。"""

    sector_name: str = Field(description="板块名称")
    benefit_score: float = Field(default=3.0, description="利好程度 1-5")
    reasoning: str = Field(default="", description="关联理由")


class PolicyAnalysisResult(BaseModel):
    """政策 LLM 分析结果结构。"""

    source: str = Field(default="", description="政策来源机构")
    summary: str = Field(default="", description="一句话核心内容")
    sectors: list[SectorMapping] = Field(default_factory=list, description="关联板块列表")
    validity_period: str = Field(default="medium", description="有效期: short/medium/long")
    impact_level: str = Field(default="medium", description="影响级别: high/medium/low")


# System prompt for policy analysis
POLICY_ANALYSIS_PROMPT = """你是一个专业的金融政策分析师。你的任务是分析给定的政策/新闻，提取结构化信息。

请以严格的 JSON 格式回复，不要包含其他文本：
{
    "source": "发布机构名称（如国务院、发改委、工信部、证监会等）",
    "summary": "一句话概括政策核心内容（不超过50字）",
    "sectors": [
        {
            "sector_name": "受益板块名称",
            "benefit_score": 利好程度1-5的数字,
            "reasoning": "简短说明为什么利好该板块"
        }
    ],
    "validity_period": "short/medium/long（短期3天/中期14天/长期30天）",
    "impact_level": "high/medium/low（对市场的影响程度）"
}

注意事项：
- sectors 列表通常包含1-5个受益板块
- benefit_score 使用1-5分制：1=微弱利好，3=中性偏好，5=重大利好
- validity_period 根据政策性质判断：突发事件=short，行业规划=medium，国家战略=long
- impact_level 根据政策发布层级和影响范围综合判断
"""


class PolicyAnalyzer:
    """政策分析器——调用 DeepSeek API 对政策新闻做结构化提取。

    使用 DeepSeek Chat API (compatible with OpenAI format) 进行分析，
    返回标准化的 PolicyAnalysisResult。
    """

    MAX_RETRIES: int = 2
    TIMEOUT: float = 60.0

    def __init__(self, config: Settings | None = None) -> None:
        cfg = config or settings
        self.api_key: str = cfg.DEEPSEEK_API_KEY
        self.base_url: str = "https://api.deepseek.com/v1"
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """获取或创建 HTTP 客户端。"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.TIMEOUT),
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
            )
        return self._client

    async def close(self) -> None:
        """关闭 HTTP 客户端。"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def analyze_policy(self, title: str, content: str) -> PolicyAnalysisResult:
        """分析单条政策/新闻，返回结构化结果。

        Args:
            title: 政策标题
            content: 政策正文内容

        Returns:
            PolicyAnalysisResult 结构化分析结果

        Raises:
            Exception: API 调用失败且重试耗尽
        """
        user_message = f"标题：{title}\n\n内容：{content or '无正文，仅根据标题分析'}"
        last_exception: Exception | None = None

        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                client = await self._get_client()
                response = await client.post(
                    "/chat/completions",
                    json={
                        "model": "deepseek-chat",
                        "messages": [
                            {"role": "system", "content": POLICY_ANALYSIS_PROMPT},
                            {"role": "user", "content": user_message},
                        ],
                        "temperature": 0.3,
                        "response_format": {"type": "json_object"},
                    },
                )
                response.raise_for_status()
                data = response.json()

                # Extract content from response
                content_str = data["choices"][0]["message"]["content"]
                result = self._parse_result(content_str)
                logger.info(f"[PolicyAnalyzer] 分析完成: {title[:30]}...")
                return result

            except httpx.HTTPStatusError as e:
                last_exception = e
                logger.warning(
                    f"[PolicyAnalyzer] API 错误 {e.response.status_code} "
                    f"(尝试 {attempt}/{self.MAX_RETRIES}): {title[:30]}"
                )
            except (KeyError, IndexError, ValueError) as e:
                last_exception = e
                logger.warning(
                    f"[PolicyAnalyzer] 解析响应失败 (尝试 {attempt}/{self.MAX_RETRIES}): {e}"
                )
            except Exception as e:
                last_exception = e
                logger.warning(
                    f"[PolicyAnalyzer] 请求失败 (尝试 {attempt}/{self.MAX_RETRIES}): {e}"
                )

        logger.error(f"[PolicyAnalyzer] 分析失败: {title[:50]} - {last_exception}")
        # Return empty result on failure
        return PolicyAnalysisResult(summary=f"分析失败: {title[:50]}")

    def _parse_result(self, content: str) -> PolicyAnalysisResult:
        """解析 LLM 返回的 JSON 字符串为 PolicyAnalysisResult。

        Args:
            content: JSON 字符串

        Returns:
            解析后的结果对象
        """
        import json

        data = json.loads(content)

        # Normalize impact_level from numeric to string if needed
        impact_raw = data.get("impact_level", "medium")
        if isinstance(impact_raw, (int, float)):
            if impact_raw >= 4:
                impact_level = "high"
            elif impact_raw >= 2:
                impact_level = "medium"
            else:
                impact_level = "low"
        else:
            impact_level = str(impact_raw)

        sectors = []
        for s in data.get("sectors", []):
            sectors.append(SectorMapping(
                sector_name=s.get("sector_name", ""),
                benefit_score=float(s.get("benefit_score", 3.0)),
                reasoning=s.get("reasoning", ""),
            ))

        return PolicyAnalysisResult(
            source=data.get("source", ""),
            summary=data.get("summary", ""),
            sectors=sectors,
            validity_period=data.get("validity_period", "medium"),
            impact_level=impact_level,
        )

    async def batch_analyze(self, policies: list[dict[str, Any]]) -> list[PolicyAnalysisResult]:
        """批量分析政策（串行调用，避免并发限流）。

        Args:
            policies: 政策列表，每项包含 title 和 content/raw_content

        Returns:
            分析结果列表（与输入顺序一一对应）
        """
        results: list[PolicyAnalysisResult] = []

        for policy in policies:
            title = policy.get("title", "")
            content = policy.get("raw_content") or policy.get("content_summary") or ""
            result = await self.analyze_policy(title, content)
            results.append(result)

        logger.info(f"[PolicyAnalyzer] 批量分析完成: {len(results)} 条")
        return results


# Global singleton
policy_analyzer = PolicyAnalyzer()
