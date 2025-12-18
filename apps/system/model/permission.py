from pydantic import BaseModel, Field
from typing import Optional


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
