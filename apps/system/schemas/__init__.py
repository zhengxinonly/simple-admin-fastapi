"""Pydantic schemas for the system module."""

from .auth import (
    AuthLoginResponse,
    AuthUserResponse,
    ChangePasswordRequest,
    LoginRequest,
    OAuthLoginResponse,
    RefreshTokenRequest,
    RefreshTokenResponse,
)
from .area import AreaOption
from .common import BatchDelete, BatchDeleteResult
from .department import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentTreeNode,
    DepartmentTreeOption,
    DepartmentUpdate,
)
from .dict import DictCreate, DictOption, DictResponse, DictUpdate
from .permission import (
    MenuTreeNode,
    PermissionCreate,
    PermissionIdResponse,
    PermissionProductionResponse,
    PermissionResponse,
    PermissionTreeNode,
    PermissionUpdate,
)
from .role import (
    RoleAssignPermissionsRequest,
    RoleCreateRequest,
    RoleResponse,
    RoleTreeOption,
    RoleUpdateRequest,
)
from .upload import DeleteUploadRequest, UploadOrderImageResponse
from .user import SignupRequest, UserCreateRequest, UserResponse, UserTreeOption, UserUpdateRequest

__all__ = [
    "AreaOption",
    "BatchDelete",
    "BatchDeleteResult",
    "AuthLoginResponse",
    "AuthUserResponse",
    "ChangePasswordRequest",
    "DepartmentCreate",
    "DepartmentResponse",
    "DepartmentTreeNode",
    "DepartmentTreeOption",
    "DepartmentUpdate",
    "DictCreate",
    "DictOption",
    "DictResponse",
    "DictUpdate",
    "LoginRequest",
    "OAuthLoginResponse",
    "MenuTreeNode",
    "PermissionCreate",
    "PermissionIdResponse",
    "PermissionProductionResponse",
    "PermissionResponse",
    "PermissionTreeNode",
    "PermissionUpdate",
    "RefreshTokenRequest",
    "RefreshTokenResponse",
    "RoleAssignPermissionsRequest",
    "RoleCreateRequest",
    "RoleResponse",
    "RoleTreeOption",
    "RoleUpdateRequest",
    "SignupRequest",
    "DeleteUploadRequest",
    "UploadOrderImageResponse",
    "UserCreateRequest",
    "UserResponse",
    "UserTreeOption",
    "UserUpdateRequest",
]
