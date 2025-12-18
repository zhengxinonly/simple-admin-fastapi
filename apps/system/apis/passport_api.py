from typing import Optional
from collections import OrderedDict
from copy import deepcopy

from fastapi import APIRouter, Depends, Request, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.utils.responses import JsonResponse
from apps.system.crud import UserCrud
from apps.system.orms import UserORM
from apps.core.extensions.db import get_db
from apps.core.auth import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    get_current_active_user, decode_token,
)
from apps.system.model import SignupRequest

router = APIRouter(prefix="/api/v1", tags=["passport"])


# Pydantic 模型用于请求体验证
class LoginRequest(BaseModel):
    mobile: str = Field(..., min_length=1, description="手机号码")
    password: str = Field(..., min_length=1, description="密码")


# OAuth2 登录响应模型
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    refresh_token: Optional[str] = None
    user_info: Optional[dict] = None


@router.post("/auth/signup")
async def signup(signup_data: SignupRequest, db: Session = Depends(get_db)):
    # Check if user already exists
    exist = UserCrud.find_by_mobile(db, signup_data.mobile)
    
    if exist:
        return JsonResponse().set_msg("用户已经存在").failure()

    user = UserORM()
    user.mobile = signup_data.mobile
    user.username = signup_data.username
    # Handle optional fields
    if signup_data.email:
        user.email = signup_data.email
    if signup_data.avatar:
        user.avatar = signup_data.avatar
    if signup_data.enable is not None:
        user.enable = bool(signup_data.enable)

    user.password = signup_data.password
    db.add(user)
    db.commit()
    # Return data without sensitive fields
    user_data = user.as_json()
    user_data.pop("password_hash", None)
    return JsonResponse().set_body(user_data).set_msg("注册成功").ok()


@router.post("/auth/login")
async def login_json(login_data: LoginRequest, db: Session = Depends(get_db)):
    """
    JSON Body 登录接口（兼容旧版本）
    - mobile: 手机号码
    - password: 密码
    """
    user = UserCrud.find_by_mobile(db, login_data.mobile)
    if not user:
        return JsonResponse().set_msg("手机号码不存在").failure()
    if not user.check_password(login_data.password):
        return JsonResponse().set_msg("用户密码错误").failure()

    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)
    ret = {
        "access_token": "Bearer " + access_token,
        "refresh_token": refresh_token,
    }
    user_data = user.as_json()
    user_data.pop("password_hash", None)
    ret.update(user_data)
    ret["role_name"] = [role.name for role in user.role_list]
    ret["role_code"] = [role.code for role in user.role_list]
    ret["role_rights"] = list(
        {
            rights.code
            for role in user.role_list
            for rights in role.rights_list
            if rights.code
        }
    )
    return JsonResponse().set_body(ret).set_msg("用户登录成功").ok()


@router.post("/auth/login_oauth", response_model=None)
async def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
):
    """
    OAuth2 密码登录接口
    - username: 手机号码
    - password: 密码

    支持 Swagger UI 的 Authorize 按钮和标准 OAuth2 客户端
    """
    # username 字段映射到手机号
    user = UserCrud.find_by_mobile(db, form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号码不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.check_password(form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)

    # 构建用户信息
    user_data = user.as_json()
    user_data.pop("password_hash", None)
    # 添加权限信息
    user_data["role_name"] = [role.name for role in user.role_list]
    user_data["role_code"] = [role.code for role in user.role_list]
    user_data["role_rights"] = list(
        {
            rights.code
            for role in user.role_list
            for rights in role.rights_list
            if rights.code
        }
    )

    # 返回 OAuth2 标准格式的响应
    return {
        "access_token": "Bearer" + access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "user_info": user_data,
    }


@router.get("/auth/menu")
def menus_api(
        db: Session = Depends(get_db),
        current_user: UserORM = Depends(get_current_user),
):
    """
    获取当前用户的菜单权限（需要认证）
    """
    rights_orm_list = set()
    for role in current_user.role_list:
        for rights_orm in role.rights_list:
            if rights_orm.type != "auth":
                rights_orm_list.add(rights_orm)

    if not rights_orm_list:
        return JsonResponse().set_body([]).ok()

    rights_list = [rights_orm.menu_json() for rights_orm in rights_orm_list]
    rights_list.sort(key=lambda x: (x["pid"], x["id"]), reverse=True)

    menu_dict_list = OrderedDict()
    for menu_dict in rights_list:
        if menu_dict["id"] in menu_dict_list.keys():
            menu_dict["child"] = deepcopy(menu_dict_list[menu_dict["id"]])
            menu_dict["child"].sort(key=lambda item: item["sort"])
            del menu_dict_list[menu_dict["id"]]

        if menu_dict["pid"] not in menu_dict_list:
            menu_dict_list[menu_dict["pid"]] = [menu_dict]
        else:
            menu_dict_list[menu_dict["pid"]].append(menu_dict)

    if not menu_dict_list.get(0):
        return (
            JsonResponse().set_msg("当前用户没有权限，请联系相关技术人员。").failure()
        )

    data = sorted(menu_dict_list.get(0), key=lambda item: item["sort"])
    return JsonResponse().set_body(data).ok()


@router.get("/auth/me")
async def get_me(current_user: UserORM = Depends(get_current_active_user)):
    """
    获取当前登录用户信息（需要 OAuth2 认证）

    该接口展示了如何使用 OAuth2 认证保护 API
    在 Swagger UI 中，点击右上角的 "Authorize" 按钮登录后即可访问此接口
    """
    user_data = current_user.as_json()
    user_data.pop("password_hash", None)
    user_data["role_name"] = [role.name for role in current_user.role_list]
    user_data["role_code"] = [role.code for role in current_user.role_list]
    user_data["role_rights"] = list(
        {
            rights.code
            for role in current_user.role_list
            for rights in role.rights_list
            if rights.code
        }
    )
    return user_data


@router.post("/auth/repassword")
async def re_password(
        request: Request,
        db: Session = Depends(get_db),
        current_user: UserORM = Depends(get_current_user),
):
    """
    修改当前用户密码（需要认证）
    """
    data = await request.json()
    old_password = data.get("old_password")
    new_password = data.get("new_password")
    if not old_password or not new_password:
        return JsonResponse().set_msg("缺少必传参数").failure()
    if not current_user.check_password(old_password):
        return JsonResponse().set_msg("旧密码错误").failure()

    current_user.password = new_password
    db.add(current_user)
    db.commit()
    return JsonResponse().set_msg("修改密码成功").ok()


@router.post("/auth/refresh")
async def refresh_token(request: Request, db: Session = Depends(get_db)):
    body = (
        await request.json()
        if request.headers.get("content-type", "").startswith("application/json")
        else {}
    )
    header_auth = request.headers.get("Authorization") or ""
    raw = body.get("refresh_token") or (
        header_auth.split(" ", 1)[1].strip()
        if header_auth.lower().startswith("bearer ")
        else None
    )
    if not raw:
        return JsonResponse().set_msg("缺少刷新 Token").failure()

    # 验证 refresh token 并签发新的 access token
    payload = decode_token(raw)
    if not payload or payload.get("type") != "refresh":
        return JsonResponse().set_msg("Token 已失效，请重新登录").failure()

    uid = payload.get("sub")
    user = db.execute(select(UserORM).where(UserORM.id == int(uid))).scalar()
    if not user:
        return JsonResponse().set_msg("用户不存在").failure()

    new_access = create_access_token(user)
    return (
        JsonResponse()
        .set_body({"access_token": "Bearer " + new_access})
        .set_msg("刷新 Token 成功")
        .ok()
    )