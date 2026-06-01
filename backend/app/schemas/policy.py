"""Policy-related Pydantic schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class PolicySectorMappingResponse(BaseModel):
    """政策-板块关联映射响应。"""

    id: int = Field(description="映射 ID")
    sector_id: int = Field(description="板块 ID")
    benefit_score: float | None = Field(default=None, description="利好程度分数")
    reasoning: str | None = Field(default=None, description="关联理由")

    # Embedded sector info
    sector_code: str | None = Field(default=None, description="板块代码")
    sector_name: str | None = Field(default=None, description="板块名称")

    model_config = {"from_attributes": True}


class PolicyResponse(BaseModel):
    """政策/资讯响应模型。"""

    id: int = Field(description="政策 ID")
    title: str = Field(description="标题")
    source: str | None = Field(default=None, description="来源")
    content_summary: str | None = Field(default=None, description="内容摘要")
    publish_time: datetime | None = Field(default=None, description="发布时间")
    impact_level: str | None = Field(default=None, description="影响级别 (high/medium/low)")
    validity_period: str | None = Field(default=None, description="有效期 (short/medium/long)")
    analyzed_at: datetime | None = Field(default=None, description="分析完成时间")

    model_config = {"from_attributes": True}


class PolicyWithMappingsResponse(PolicyResponse):
    """含板块关联映射的政策响应。"""

    mappings: list[PolicySectorMappingResponse] = Field(
        default_factory=list, description="关联板块列表"
    )
