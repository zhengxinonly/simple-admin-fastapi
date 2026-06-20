from fastapi import APIRouter, Query, status

from apps.core.deps import DbSession
from apps.core.response_models import ApiResponseModel, PaginatedResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas import (
    BatchDelete,
    BatchDeleteResult,
    DictCreate,
    DictOption,
    DictResponse,
    DictUpdate,
)
from apps.system.services.dict_service import DictService

router = APIRouter(prefix="/api/v1", tags=["dicts"])


@router.get(
    "/dicts",
    response_model=PaginatedResponseModel[list[DictResponse]],
    status_code=status.HTTP_200_OK,
    summary="分页获取字典列表",
    description="按分页参数查询字典列表，并支持按字典编码筛选。",
)
def get_dicts(
    db: DbSession,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    key: str | None = Query(default=None),
):
    pages, data = DictService.list_dicts(db, page=page, size=size, key=key)
    return (
        JsonResponse()
        .set_table_info(pages)
        .set_body(data)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/dicts/search",
    response_model=ApiResponseModel[list[DictOption]],
    status_code=status.HTTP_200_OK,
    summary="按编码查询字典选项",
    description="按字典编码查询适合下拉选择器使用的字典选项。",
)
def search_dict(
    db: DbSession,
    dict_code: str | None = Query(default=None),
):
    rets = DictService.search_dict_options(db, dict_code=dict_code)
    return (
        JsonResponse()
        .set_msg("获取字典数据成功")
        .set_body(rets)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/dicts",
    response_model=ApiResponseModel[DictResponse],
    status_code=status.HTTP_200_OK,
    summary="创建字典",
    description="创建新的字典项，并返回创建后的字典信息。",
)
def create_dict(body: DictCreate, db: DbSession):
    dict_obj = DictService.create_dict(db, body)
    return (
        JsonResponse()
        .set_body(DictService.serialize_dict(dict_obj))
        .set_msg("新增字典成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.put(
    "/dicts",
    response_model=ApiResponseModel[DictResponse],
    status_code=status.HTTP_200_OK,
    summary="更新字典",
    description="按字典 ID 更新字典信息，并返回最新数据。",
)
def update_dict(body: DictUpdate, db: DbSession):
    dict_obj = DictService.update_dict(db, body.id, body)
    return (
        JsonResponse()
        .set_body(DictService.serialize_dict(dict_obj))
        .set_msg("修改字典成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.delete(
    "/dicts/{did}",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="删除字典",
    description="根据字典 ID 删除单个字典项。",
)
def delete_dict(did: int, db: DbSession):
    DictService.delete_dict(db, did)
    return (
        JsonResponse()
        .set_msg("删除字典成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.delete(
    "/dicts/batch-delete",
    response_model=ApiResponseModel[BatchDeleteResult],
    status_code=status.HTTP_200_OK,
    summary="批量删除字典",
    description="按 ID 列表批量删除字典项，并返回处理结果统计。",
)
def batch_delete_dict(body: BatchDelete, db: DbSession):
    result = DictService.batch_delete_dicts(db, body.ids)
    return (
        JsonResponse()
        .set_body(BatchDeleteResult(**result))
        .set_msg("批量删除字典成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
