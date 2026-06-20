from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from apps.core.deps import CurrentActiveUser, CurrentUser, DbSession
from apps.core.exceptions import bad_request
from apps.core.response_models import ApiResponseModel
from apps.core.utils.response_code import ResponseCodeEnum
from apps.core.utils.responses import JsonResponse
from apps.system.schemas import (
    AuthLoginResponse,
    AuthUserResponse,
    ChangePasswordRequest,
    LoginRequest,
    MenuTreeNode,
    OAuthLoginResponse,
    RefreshTokenResponse,
    RefreshTokenRequest,
    SignupRequest,
)
from apps.system.services.auth_service import AuthService

router = APIRouter(prefix="/api/v1", tags=["auth"])


@router.post(
    "/auth/signup",
    response_model=ApiResponseModel[AuthUserResponse],
    status_code=status.HTTP_200_OK,
    summary="注册用户",
    description="使用手机号和密码注册用户，并返回注册后的用户信息。",
)
def signup(signup_data: SignupRequest, db: DbSession):
    user_data = AuthService.signup(
        db,
        mobile=signup_data.mobile,
        password=signup_data.password,
        username=signup_data.username,
        email=signup_data.email,
        avatar=signup_data.avatar,
        enable=bool(signup_data.enable) if signup_data.enable is not None else True,
    )
    return (
        JsonResponse()
        .set_body(user_data)
        .set_msg("注册成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/auth/login",
    response_model=ApiResponseModel[AuthLoginResponse],
    status_code=status.HTTP_200_OK,
    summary="手机号密码登录",
    description="通过手机号和密码登录，返回访问令牌、刷新令牌和当前用户信息。",
)
def login_json(login_data: LoginRequest, db: DbSession):
    """
    JSON Body 登录接口（兼容旧版本）
    - mobile: 手机号码
    - password: 密码
    """
    payload = AuthService.login_payload(db, login_data.mobile, login_data.password)
    return (
        JsonResponse()
        .set_body(payload)
        .set_msg("用户登录成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/auth/oauth-login",
    response_model=OAuthLoginResponse,
    status_code=status.HTTP_200_OK,
    summary="OAuth2 密码登录",
    description="兼容 OAuth2 Password Flow 的登录入口，适合 Swagger Authorize 与标准 OAuth2 客户端。",
)
async def login(
    db: DbSession,
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """
    OAuth2 密码登录接口
    - username: 手机号码
    - password: 密码

    支持 Swagger UI 的 Authorize 按钮和标准 OAuth2 客户端
    """
    return AuthService.oauth_login_payload(db, form_data.username, form_data.password)


@router.get(
    "/auth/menu",
    response_model=ApiResponseModel[list[MenuTreeNode]],
    status_code=status.HTTP_200_OK,
    summary="获取当前用户菜单",
    description="返回当前登录用户可见的菜单树结构。",
)
def menus_api(current_user: CurrentUser):
    """
    获取当前用户的菜单权限（需要认证）
    """
    data = AuthService.build_menu_tree(current_user)
    return (
        JsonResponse()
        .set_body(data or [])
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.get(
    "/auth/me",
    response_model=AuthUserResponse,
    status_code=status.HTTP_200_OK,
    summary="获取当前登录用户",
    description="返回当前登录用户的基础信息、角色和权限概览。",
)
async def get_me(current_user: CurrentActiveUser):
    """
    获取当前登录用户信息（需要 OAuth2 认证）

    该接口展示了如何使用 OAuth2 认证保护 API
    在 Swagger UI 中，点击右上角的 "Authorize" 按钮登录后即可访问此接口
    """
    return AuthService.serialize_user(current_user)


@router.post(
    "/auth/change-password",
    response_model=ApiResponseModel[None],
    status_code=status.HTTP_200_OK,
    summary="修改当前用户密码",
    description="校验旧密码后更新当前登录用户的密码。",
)
def re_password(
    body: ChangePasswordRequest,
    db: DbSession,
    current_user: CurrentUser,
):
    """
    修改当前用户密码（需要认证）
    """
    AuthService.change_password(db, current_user, body.old_password, body.new_password)
    return (
        JsonResponse()
        .set_msg("修改密码成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )


@router.post(
    "/auth/refresh",
    response_model=ApiResponseModel[RefreshTokenResponse],
    status_code=status.HTTP_200_OK,
    summary="刷新访问令牌",
    description="使用刷新令牌换取新的访问令牌。",
)
async def refresh_token(
    db: DbSession,
    request: Request,
    body: RefreshTokenRequest | None = None,
):
    header_auth = request.headers.get("Authorization") or ""
    raw = (body.refresh_token if body else None) or (
        header_auth.split(" ", 1)[1].strip()
        if header_auth.lower().startswith("bearer ")
        else None
    )
    if not raw:
        raise bad_request("缺少刷新 Token")

    payload = AuthService.refresh_access_token(db, raw)
    return (
        JsonResponse()
        .set_body(payload)
        .set_msg("刷新 Token 成功")
        .set_response_code_enum(ResponseCodeEnum.ok)
        .payload()
    )
