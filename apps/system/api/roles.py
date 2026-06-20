from typing import Optional

from fastapi import APIRouter, Query, status

from apps.core.deps import DbSession
from apps.core.response_models import ApiResponseModel, PaginatedResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas import (
    RoleAssignPermissionsRequest,
    RoleCreateRequest,
    RoleResponse,
    RoleTreeOption,
    RoleUpdateRequest,
)
from apps.system.services.role_service import RoleService

router = APIRouter(prefix="/api/v1", tags=["roles"])


@router.get(
    "/roles",
    response_model=PaginatedResponseModel[list[RoleResponse]],
    status_code=status.HTTP_200_OK,
    summary="分页获取角色列表",
    description="按分页参数查询角色列表，并支持按角色名称筛选。",
)
def get_roles(
    db: DbSession,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    name: Optional[str] = Query(default=None),
):
    pages = RoleService.get_role_list(db, page=page, size=size, name=name)
    data = [RoleService.serialize_role(role) for role in pages.items]
    return (
        JsonResponse()
        .set_table_info(pages)
        .set_body(data)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/roles/tree-select",
    response_model=ApiResponseModel[list[RoleTreeOption]],
    status_code=status.HTTP_200_OK,
    summary="获取角色下拉选项",
    description="返回适合下拉选择器使用的角色选项列表。",
)
def get_role_tree_options(db: DbSession):
    return (
        JsonResponse()
        .set_body(RoleService.get_role_tree_options(db))
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/roles/{rid}",
    response_model=ApiResponseModel[RoleResponse],
    status_code=status.HTTP_200_OK,
    summary="获取角色详情",
    description="根据角色 ID 查询角色详情。",
)
def get_role(rid: int, db: DbSession):
    role = RoleService.get_role_by_id(db, rid)
    return (
        JsonResponse()
        .set_body(RoleService.serialize_role(role))
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/roles/{rid}/permissions",
    response_model=ApiResponseModel[list[int]],
    status_code=status.HTTP_200_OK,
    summary="获取角色权限 ID 列表",
    description="返回指定角色已绑定的权限 ID 列表。",
)
def get_role_permission_ids(rid: int, db: DbSession):
    permission_ids = RoleService.get_role_permissions(db, rid)
    return (
        JsonResponse()
        .set_body(permission_ids)
        .set_msg("返回角色权限数据成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/roles",
    response_model=ApiResponseModel[RoleResponse],
    status_code=status.HTTP_200_OK,
    summary="创建角色",
    description="创建一个新的角色，并返回创建后的角色信息。",
)
def create_role(body: RoleCreateRequest, db: DbSession):
    role = RoleService.create_role(db, body)
    return (
        JsonResponse()
        .set_body(RoleService.serialize_role(role))
        .set_msg("创建角色成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.put(
    "/roles",
    response_model=ApiResponseModel[RoleResponse],
    status_code=status.HTTP_200_OK,
    summary="更新角色",
    description="按角色 ID 更新角色信息，并返回最新数据。",
)
def update_role(body: RoleUpdateRequest, db: DbSession):
    role = RoleService.update_role(db, body.id, body)
    return (
        JsonResponse()
        .set_body(RoleService.serialize_role(role))
        .set_msg("修改角色信息成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.delete(
    "/roles/{rid}",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="删除角色",
    description="根据角色 ID 删除角色；若角色仍绑定用户则会拒绝删除。",
)
def delete_role(rid: int, db: DbSession):
    RoleService.delete_role(db, rid)
    return (
        JsonResponse()
        .set_msg("删除角色成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.put(
    "/roles/{rid}/permissions",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="更新角色权限",
    description="按角色 ID 重设角色的权限绑定关系。",
)
def update_role_permissions(
    rid: int,
    body: RoleAssignPermissionsRequest,
    db: DbSession,
):
    RoleService.assign_permissions(db, rid, body.permission_ids or [])
    return (
        JsonResponse()
        .set_msg("授权成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
