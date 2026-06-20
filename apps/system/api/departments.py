from fastapi import APIRouter, Query, status

from apps.core.deps import DbSession
from apps.core.response_models import ApiResponseModel, PaginatedResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas.common import BatchDelete, BatchDeleteResult
from apps.system.schemas.department import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentTreeNode,
    DepartmentTreeOption,
    DepartmentUpdate,
)
from apps.system.services.department_service import DepartmentService

router = APIRouter(prefix="/api/v1", tags=["departments"])


@router.get(
    "/departments",
    response_model=PaginatedResponseModel[list[DepartmentTreeNode]],
    status_code=status.HTTP_200_OK,
    summary="分页获取部门树",
    description="按树表结构分页返回部门节点。",
)
def department_list(
    db: DbSession,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
):
    pages, ret = DepartmentService.list_departments(db, page=page, size=size)
    return (
        JsonResponse()
        .set_table_info(pages)
        .set_body(ret)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/departments/tree-select",
    response_model=ApiResponseModel[list[DepartmentTreeOption]],
    status_code=status.HTTP_200_OK,
    summary="获取部门下拉选项",
    description="返回适合下拉选择器使用的部门树选项。",
)
def get_department_tree(db: DbSession):
    return (
        JsonResponse()
        .set_body(DepartmentService.get_department_tree_options(db))
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/departments",
    response_model=ApiResponseModel[DepartmentResponse],
    status_code=status.HTTP_200_OK,
    summary="创建部门",
    description="创建新的部门节点，并返回创建后的部门信息。",
)
def create_department(body: DepartmentCreate, db: DbSession):
    department = DepartmentService.create_department(db, body)
    return (
        JsonResponse()
        .set_body(DepartmentService.serialize_department(department))
        .set_msg("新增部门成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.put(
    "/departments",
    response_model=ApiResponseModel[DepartmentResponse],
    status_code=status.HTTP_200_OK,
    summary="更新部门",
    description="按部门 ID 更新部门信息，并返回最新数据。",
)
def update_department(body: DepartmentUpdate, db: DbSession):
    department_obj = DepartmentService.update_department(db, body.id, body)
    return (
        JsonResponse()
        .set_body(DepartmentService.serialize_department(department_obj))
        .set_msg("修改部门成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.delete(
    "/departments/{rid}",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="删除部门",
    description="根据部门 ID 删除单个部门节点。",
)
def delete_department(rid: int, db: DbSession):
    DepartmentService.delete_department(db, rid)
    return (
        JsonResponse()
        .set_msg("删除部门成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.delete(
    "/departments/batch-delete",
    response_model=ApiResponseModel[BatchDeleteResult],
    status_code=status.HTTP_200_OK,
    summary="批量删除部门",
    description="按 ID 列表批量删除部门节点，并返回处理结果统计。",
)
def batch_delete_department(body: BatchDelete, db: DbSession):
    result = DepartmentService.batch_delete_departments(db, body.ids)
    return (
        JsonResponse()
        .set_body(BatchDeleteResult(**result))
        .set_msg("批量删除部门成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
