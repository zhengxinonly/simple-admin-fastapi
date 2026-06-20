from collections import OrderedDict
from copy import deepcopy

from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.core.exceptions import bad_request
from apps.core.security import (
    create_access_token,
    create_refresh_token,
    credentials_exception,
    get_user_by_subject,
    require_token_payload,
    hash_password,
    verify_password,
)
from apps.system.models import User
from apps.system.repositories import UserRepository
from apps.system.schemas import (
    AuthLoginResponse,
    AuthUserResponse,
    MenuTreeNode,
    OAuthLoginResponse,
    RefreshTokenResponse,
)
from apps.system.services.user_service import UserService


class AuthService:
    @staticmethod
    def serialize_user(user: User) -> AuthUserResponse:
        base = UserService.serialize_user(user)
        return AuthUserResponse(
            **base.model_dump(),
            role_name=[role.name for role in user.roles],
            role_code=[role.code for role in user.roles],
            permission_codes=list(
            {
                permission.code
                for role in user.roles
                for permission in role.permissions
                if permission.code
            }
            ),
        )

    @classmethod
    def signup(cls, db: Session, mobile: str, password: str, **extra_fields) -> AuthUserResponse:
        exist = UserRepository.find_by_mobile(db, mobile)
        if exist:
            raise bad_request("用户已经存在")

        create_data = {
            "mobile": mobile,
            "password_hash": hash_password(password),
            **extra_fields,
        }
        user = UserRepository.create(db, create_data)
        return cls.serialize_user(user)

    @classmethod
    def authenticate_mobile(
        cls, db: Session, mobile: str, password: str
    ) -> User:
        user = UserRepository.find_by_mobile(db, mobile)
        if not user:
            raise credentials_exception("手机号码不存在")

        if not verify_password(password, user.password_hash):
            raise credentials_exception("用户密码错误")
        return user

    @classmethod
    def login_payload(cls, db: Session, mobile: str, password: str) -> AuthLoginResponse:
        user = cls.authenticate_mobile(db, mobile, password)
        access_token = create_access_token(user)
        refresh_token = create_refresh_token(user)
        payload = cls.serialize_user(user)
        return AuthLoginResponse(
            **payload.model_dump(),
            access_token=f"Bearer {access_token}",
            refresh_token=refresh_token,
        )

    @classmethod
    def oauth_login_payload(cls, db: Session, mobile: str, password: str) -> OAuthLoginResponse:
        user = cls.authenticate_mobile(db, mobile, password)
        access_token = create_access_token(user)
        refresh_token = create_refresh_token(user)
        return OAuthLoginResponse(
            access_token=f"Bearer {access_token}",
            token_type="bearer",
            refresh_token=refresh_token,
            user_info=cls.serialize_user(user),
        )

    @classmethod
    def build_menu_tree(cls, current_user: User) -> list[MenuTreeNode]:
        permission_nodes = set()
        for role in current_user.roles:
            for permission in role.permissions:
                if permission.type != "auth":
                    permission_nodes.add(permission)

        if not permission_nodes:
            return []

        permission_items = [permission.menu_json() for permission in permission_nodes]
        permission_items.sort(key=lambda x: (x["pid"], x["id"]), reverse=True)

        menu_dict_list = OrderedDict()
        for menu_dict in permission_items:
            if menu_dict["id"] in menu_dict_list.keys():
                menu_dict["child"] = deepcopy(menu_dict_list[menu_dict["id"]])
                menu_dict["child"].sort(key=lambda item: item["sort"])
                del menu_dict_list[menu_dict["id"]]

            if menu_dict["pid"] not in menu_dict_list:
                menu_dict_list[menu_dict["pid"]] = [menu_dict]
            else:
                menu_dict_list[menu_dict["pid"]].append(menu_dict)

        return [
            cls._serialize_menu_tree(item)
            for item in sorted(menu_dict_list.get(0, []), key=lambda item: item["sort"])
        ]

    @classmethod
    def _serialize_menu_tree(cls, item: dict) -> MenuTreeNode:
        return MenuTreeNode(
            id=item["id"],
            name=item["name"],
            code=item.get("code"),
            path=item.get("path"),
            icon=item.get("icon"),
            type=item.get("type"),
            sort=item.get("sort", 0),
            children=[
                cls._serialize_menu_tree(child)
                for child in sorted(item.get("child", []), key=lambda value: value["sort"])
            ],
        )

    @staticmethod
    def change_password(
        db: Session, current_user: User, old_password: str, new_password: str
    ) -> None:
        if not verify_password(old_password, current_user.password_hash):
            raise bad_request("旧密码错误")
        UserRepository.update(
            db, current_user.id, {"password_hash": hash_password(new_password)}
        )

    @classmethod
    def refresh_access_token(cls, db: Session, raw_token: str) -> RefreshTokenResponse:
        payload = require_token_payload(raw_token, detail="Token 已失效，请重新登录")
        if payload.get("type") != "refresh":
            raise credentials_exception("Token 已失效，请重新登录")

        user = get_user_by_subject(
            db,
            payload.get("sub"),
            detail="Token 已失效，请重新登录",
        )
        new_access = create_access_token(user)
        return RefreshTokenResponse(access_token=f"Bearer {new_access}")
