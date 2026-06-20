from typing import Any, Optional

from fastapi import APIRouter, Query, status

from apps.core.deps import DbSession
from apps.core.exceptions import not_found
from apps.core.response_models import ApiResponseModel, PaginatedResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas import UserCreateRequest, UserResponse, UserTreeOption, UserUpdateRequest
from apps.system.services.user_service import UserService

router = APIRouter(prefix="/api/v1", tags=["users"])


@router.get(
    "/users",
    response_model=PaginatedResponseModel[list[UserResponse]],
    status_code=status.HTTP_200_OK,
    summary="分页获取用户列表",
    description="按分页参数查询用户列表，并支持按手机号、用户名等条件筛选。",
)
def get_users(
    db: DbSession,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=200),
    phone: Optional[str] = Query(default=None),
    username: Optional[str] = Query(default=None),
):
    """用户列表只读接口（兼容旧版参数名）。"""
    pages, ret = UserService.list_users(
        db, page=page, size=size, phone=phone, username=username
    )
    return (
        JsonResponse()
        .set_table_info(pages)
        .set_body(ret)
        .set_msg("查询用户数据成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/users",
    response_model=ApiResponseModel[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="创建用户",
    description="创建一个新的系统用户，并返回创建后的用户信息。",
)
def create_user(body: UserCreateRequest, db: DbSession):
    user = UserService.create_user(db, body)
    return (
        JsonResponse()
        .set_body(UserService.serialize_user(user))
        .set_msg("创建用户成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.put(
    "/users",
    response_model=ApiResponseModel[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="更新用户",
    description="按用户 ID 更新用户资料，并返回最新的用户信息。",
)
def update_user(body: UserUpdateRequest, db: DbSession):
    user = UserService.update_user(db, body.id, body)
    return (
        JsonResponse()
        .set_body(UserService.serialize_user(user))
        .set_msg("修改用户信息成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/users/tree-select",
    response_model=ApiResponseModel[list[UserTreeOption]],
    status_code=status.HTTP_200_OK,
    summary="获取用户下拉选项",
    description="返回适合下拉选择器使用的用户选项；可按部门过滤。",
)
def get_user_tree_options(
    db: DbSession,
    department_id: Optional[int] = Query(default=0),
):
    """出库人员下拉选项（与 Flask 版本兼容）。
    - 指定 department_id 时返回该部门人员；否则返回所有启用用户。
    - 结果结构：[{ label: username, value: id }]
    """
    ret = UserService.get_user_tree_options(db, department_id=department_id)
    return (
        JsonResponse()
        .set_msg("获取树状数据成功")
        .set_body(ret)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/users/{uid}",
    response_model=ApiResponseModel[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="获取用户详情",
    description="根据用户 ID 查询单个用户详情。",
)
def get_user_detail(uid: int, db: DbSession):
    user = UserService.get_user_by_id(db, uid)
    if not user:
        raise not_found("用户不存在")
    return (
        JsonResponse()
        .set_body(UserService.serialize_user(user))
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/users/{uid}/roles",
    response_model=ApiResponseModel[list[int]],
    status_code=status.HTTP_200_OK,
    summary="获取用户角色 ID 列表",
    description="返回指定用户已绑定的角色 ID 列表。",
)
def get_user_role_ids(uid: int, db: DbSession):
    wn_role_list = UserService.get_user_role_ids(db, uid)
    return (
        JsonResponse()
        .set_body(wn_role_list)
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
