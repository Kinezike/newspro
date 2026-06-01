"""Common/shared Pydantic schemas."""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class HealthResponse(BaseModel):
    """健康检查响应模型。"""

    status: str = Field(default="healthy", description="服务状态")
    app: str = Field(description="应用名称")
    version: str = Field(description="应用版本")


class PaginatedResponse(BaseModel, Generic[T]):
    """通用分页响应模型。"""

    items: list[T] = Field(default_factory=list, description="数据列表")  # type: ignore[assignment]
    total: int = Field(default=0, description="总记录数")
    page: int = Field(default=1, description="当前页码")
    page_size: int = Field(default=20, description="每页数量")
    total_pages: int = Field(default=0, description="总页数")


class MessageResponse(BaseModel):
    """通用消息响应。"""

    message: str = Field(description="响应消息")
    success: bool = Field(default=True, description="是否成功")
