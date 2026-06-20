from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from apps.core.deps import CurrentUser, DbSession
from apps.core.response_models import ApiResponseModel, PaginatedResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas import (
    BatchDelete,
    PermissionCreate,
    PermissionIdResponse,
    PermissionProductionResponse,
    PermissionTreeNode,
    PermissionUpdate,
)
from apps.system.services.permission_service import PermissionService

router = APIRouter(prefix="/api/v1", tags=["permissions"])


@router.get(
    "/permissions",
    response_model=PaginatedResponseModel[list[PermissionTreeNode]],
    status_code=status.HTTP_200_OK,
    summary="分页获取权限树表",
    description="兼容旧路由，按树表结构分页返回权限节点。",
)
@router.get(
    "/permissions/tree-table",
    response_model=PaginatedResponseModel[list[PermissionTreeNode]],
    status_code=status.HTTP_200_OK,
    summary="分页获取权限树表",
    description="按树表结构分页返回权限节点。",
)
def get_permission_tree_table(
    db: DbSession,
    page: int = Query(1, ge=1),
    size: Optional[int] = Query(None, ge=1, le=200),
    per_page: Optional[int] = Query(None, ge=1, le=200),
):
    page_size = per_page or size or 10
    pages, ret = PermissionService.get_tree_table(db, page=page, page_size=page_size)
    return (
        JsonResponse()
        .set_table_info(pages)
        .set_body(ret)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/permissions/tree",
    response_model=ApiResponseModel[list[PermissionTreeNode]],
    status_code=status.HTTP_200_OK,
    summary="获取完整权限树",
    description="返回完整的权限树结构，适合树选择器或权限配置页使用。",
)
def get_permission_tree(db: DbSession):
    return (
        JsonResponse()
        .set_body(PermissionService.get_tree(db))
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/permissions",
    summary="创建权限",
    response_model=ApiResponseModel[PermissionIdResponse],
    status_code=status.HTTP_200_OK,
    description="创建新的权限节点，并返回新节点 ID。",
)
async def create_permission(
    permission_data: PermissionCreate,
    db: DbSession,
    current_user: CurrentUser,
):
    """创建新权限"""
    del current_user
    new_permission = PermissionService.create_permission(db, permission_data)
    return (
        JsonResponse()
        .set_msg("权限创建成功")
        .set_body(PermissionIdResponse(id=new_permission.id))
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.put(
    "/permissions",
    summary="更新权限",
    response_model=ApiResponseModel[PermissionIdResponse],
    status_code=status.HTTP_200_OK,
    description="更新已有权限节点，并返回更新后的节点 ID。",
)
async def update_permission(
    permission_data: PermissionUpdate,
    db: DbSession,
    current_user: CurrentUser,
):
    """更新权限信息"""
    del current_user
    updated_permission = PermissionService.update_permission(
        db, permission_data.id, permission_data
    )
    return (
        JsonResponse()
        .set_msg("权限更新成功")
        .set_body(PermissionIdResponse(id=updated_permission.id))
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.delete(
    "/permissions/{permission_id}",
    summary="删除权限",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    description="根据权限 ID 删除单个权限节点。",
)
async def delete_permission(
    permission_id: int,
    db: DbSession,
    current_user: CurrentUser,
):
    """删除权限"""
    del current_user
    PermissionService.delete_permission(db, permission_id)
    return (
        JsonResponse()
        .set_msg("权限删除成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/permissions/batch-delete",
    summary="批量删除权限",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    description="按 ID 列表批量删除权限节点。",
)
async def batch_delete_permissions(
    batch_data: BatchDelete,
    db: DbSession,
    current_user: CurrentUser,
):
    """批量删除权限"""
    del current_user
    PermissionService.batch_delete_permissions(db, batch_data.ids)
    return (
        JsonResponse()
        .set_msg("权限批量删除成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/permissions/overview",
    response_model=ApiResponseModel[PermissionProductionResponse],
    status_code=status.HTTP_200_OK,
    summary="获取当前用户权限概览",
    description="返回当前用户的角色、菜单和权限编码概览数据。",
)
def get_permission_overview(current_user: CurrentUser):
    """
    获取当前用户的权限概览数据（需要认证）
    """
    data = PermissionService.get_permission_overview(current_user)
    return (
        JsonResponse()
        .set_body(data)
        .set_msg("获取个人数据成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
