from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from .user import UserResponse


class PermissionResponse(BaseModel):
    id: int
    name: str
    code: Optional[str] = None
    type: Optional[str] = None
    url: Optional[str] = None
    icon_sign: Optional[str] = None
    status: bool
    sort: int
    open_type: Optional[str] = None
    pid: int


class PermissionIdResponse(BaseModel):
    id: int


class PermissionTreeNode(PermissionResponse):
    children: list["PermissionTreeNode"] = Field(default_factory=list)
    isParent: bool = False


class MenuTreeNode(BaseModel):
    id: int
    name: str
    code: Optional[str] = None
    path: Optional[str] = None
    icon: Optional[str] = None
    type: Optional[str] = None
    sort: int
    children: list["MenuTreeNode"] = Field(default_factory=list)


class PermissionProductionResponse(UserResponse):
    role_name: list[str] = Field(default_factory=list)
    role_code: list[str] = Field(default_factory=list)
    permission_code: list[str] = Field(default_factory=list)


class PermissionCreate(BaseModel):
    """创建权限的数据模型"""

    name: str = Field(..., min_length=1, max_length=50, description="权限名称")
    code: str = Field(..., min_length=1, max_length=100, description="权限编码")
    type: str = Field(..., description="权限类型：menu/path/auth")
    url: Optional[str] = Field(None, max_length=200, description="权限URL")
    icon_sign: Optional[str] = Field(None, max_length=100, description="图标标识")
    pid: Optional[int] = Field(0, ge=0, description="父权限ID")
    sort: Optional[int] = Field(0, ge=0, description="排序")
    status: Optional[int] = Field(1, description="状态：1启用，0禁用")
    open_type: Optional[str] = Field(None, max_length=50, description="打开方式")


class PermissionUpdate(BaseModel):
    """更新权限的数据模型"""

    id: int = Field(..., gt=0, description="权限ID")
    name: Optional[str] = Field(
        None, min_length=1, max_length=50, description="权限名称"
    )
    code: Optional[str] = Field(
        None, min_length=1, max_length=100, description="权限编码"
    )
    type: Optional[str] = Field(None, description="权限类型：menu/path/auth")
    url: Optional[str] = Field(None, max_length=200, description="权限URL")
    icon_sign: Optional[str] = Field(None, max_length=100, description="图标标识")
    pid: Optional[int] = Field(None, ge=0, description="父权限ID")
    sort: Optional[int] = Field(None, ge=0, description="排序")
    status: Optional[int] = Field(None, description="状态：1启用，0禁用")
    open_type: Optional[str] = Field(None, max_length=50, description="打开方式")
