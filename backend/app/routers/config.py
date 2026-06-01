"""Config API endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from app.dependencies import DbSession
from app.models.app_config import AppConfig

router = APIRouter(prefix="/config", tags=["config"])


class ConfigResponse(BaseModel):
    """配置项响应。"""

    config_key: str
    config_value: str | None = None
    config_type: str
    description: str | None = None

    model_config = {"from_attributes": True}


class ConfigUpdateRequest(BaseModel):
    """配置更新请求。"""

    value: str = Field(description="配置值")
    description: str | None = Field(default=None, description="配置说明（可选更新）")


@router.get("", response_model=list[ConfigResponse])
async def get_all_configs(
    db: DbSession,
) -> list[ConfigResponse]:
    """获取所有配置项。

    Args:
        db: 数据库会话

    Returns:
        配置列表
    """
    stmt = select(AppConfig).order_by(AppConfig.config_key)
    result = await db.execute(stmt)
    configs = list(result.scalars().all())
    return [ConfigResponse.model_validate(c) for c in configs]


@router.put("/{key}", response_model=ConfigResponse)
async def update_config(
    key: str,
    body: ConfigUpdateRequest,
    db: DbSession,
) -> ConfigResponse:
    """更新配置项（不存在则创建）。

    Args:
        key: 配置键名
        body: 更新请求体
        db: 数据库会话

    Returns:
        更新后的配置
    """
    stmt = select(AppConfig).where(AppConfig.config_key == key)
    result = await db.execute(stmt)
    config = result.scalar_one_or_none()

    if config is None:
        # Create new config
        config = AppConfig(
            config_key=key,
            config_value=body.value,
            config_type="str",
            description=body.description,
        )
        db.add(config)
    else:
        # Update existing
        config.config_value = body.value
        if body.description is not None:
            config.description = body.description

    await db.flush()
    await db.refresh(config)
    return ConfigResponse.model_validate(config)
