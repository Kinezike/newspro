"""Policy API endpoints."""

from fastapi import APIRouter, HTTPException, Query

from app.dependencies import DbSession
from app.repositories.policy_repo import PolicyRepository
from app.repositories.sector_repo import SectorRepository
from app.schemas.policy import (
    PolicyResponse,
    PolicySectorMappingResponse,
    PolicyWithMappingsResponse,
)

router = APIRouter(prefix="/policies", tags=["policies"])


@router.get("/recent", response_model=list[PolicyResponse])
async def get_recent_policies(
    db: DbSession,
    days: int = Query(default=7, ge=1, le=90, description="回溯天数"),
) -> list[PolicyResponse]:
    """获取最近 N 天的政策/资讯。

    Args:
        db: 数据库会话
        days: 回溯天数（默认7天）

    Returns:
        政策列表（按发布时间降序）
    """
    repo = PolicyRepository(db)
    policies = await repo.get_recent_policies(days=days)
    return [PolicyResponse.model_validate(p) for p in policies]


@router.get("/{policy_id}", response_model=PolicyWithMappingsResponse)
async def get_policy_detail(
    policy_id: int,
    db: DbSession,
) -> PolicyWithMappingsResponse:
    """获取政策详情（含关联板块映射）。

    Args:
        policy_id: 政策 ID
        db: 数据库会话

    Returns:
        政策详情（含板块映射列表）

    Raises:
        HTTPException: 政策不存在
    """
    repo = PolicyRepository(db)
    policy = await repo.get_by_id(policy_id)
    if policy is None:
        raise HTTPException(status_code=404, detail=f"政策 {policy_id} 不存在")

    # Build mappings response with sector info
    sector_repo = SectorRepository(db)
    mappings_response: list[PolicySectorMappingResponse] = []

    for mapping in policy.policy_sector_mappings:
        sector = await sector_repo.get_by_id(mapping.sector_id)
        mappings_response.append(PolicySectorMappingResponse(
            id=mapping.id,
            sector_id=mapping.sector_id,
            benefit_score=mapping.benefit_score,
            reasoning=mapping.reasoning,
            sector_code=sector.sector_code if sector else None,
            sector_name=sector.sector_name if sector else None,
        ))

    return PolicyWithMappingsResponse(
        id=policy.id,
        title=policy.title,
        source=policy.source,
        content_summary=policy.content_summary,
        publish_time=policy.publish_time,
        impact_level=policy.impact_level,
        validity_period=policy.validity_period,
        analyzed_at=policy.analyzed_at,
        mappings=mappings_response,
    )


@router.get("/sector/{code}", response_model=list[PolicyResponse])
async def get_policies_by_sector(
    code: str,
    db: DbSession,
) -> list[PolicyResponse]:
    """获取与指定板块关联的政策列表。

    Args:
        code: 板块代码
        db: 数据库会话

    Returns:
        关联政策列表

    Raises:
        HTTPException: 板块不存在
    """
    sector_repo = SectorRepository(db)
    sector = await sector_repo.get_sector_by_code(code)
    if sector is None:
        raise HTTPException(status_code=404, detail=f"板块 {code} 不存在")

    policy_repo = PolicyRepository(db)
    policies = await policy_repo.get_policies_by_sector(sector.id)
    return [PolicyResponse.model_validate(p) for p in policies]
