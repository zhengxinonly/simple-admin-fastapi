from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiResponseModel(BaseModel, Generic[T]):
    code: int = Field(..., description="业务状态码")
    msg: str = Field(..., description="响应消息")
    data: T | None = Field(default=None, description="响应数据")


class PaginatedResponseModel(ApiResponseModel[T], Generic[T]):
    total: int = Field(..., ge=0, description="总条数")
    page: int = Field(..., ge=1, description="当前页")
    per_page: int = Field(..., ge=1, description="每页条数")
