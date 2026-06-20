from typing import Optional

from pydantic import BaseModel, Field


class RoleTreeOption(BaseModel):
    label: str
    value: int


class RoleResponse(BaseModel):
    id: int
    name: str
    code: str
    desc: Optional[str] = None
    permission_ids: list[int] = Field(default_factory=list)


class RoleCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=20, description="角色名称")
    code: str = Field(..., min_length=1, max_length=20, description="角色标识")
    desc: Optional[str] = Field(default=None, description="角色描述")


class RoleUpdateRequest(BaseModel):
    id: int = Field(..., gt=0, description="角色 ID")
    name: Optional[str] = Field(
        default=None, min_length=1, max_length=20, description="角色名称"
    )
    code: Optional[str] = Field(
        default=None, min_length=1, max_length=20, description="角色标识"
    )
    desc: Optional[str] = Field(default=None, description="角色描述")


class RoleAssignPermissionsRequest(BaseModel):
    permission_ids: list[int] = Field(default_factory=list, description="权限 ID 列表")
