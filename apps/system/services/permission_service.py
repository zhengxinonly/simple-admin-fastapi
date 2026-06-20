from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from apps.core.exceptions import bad_request, not_found
from apps.core.utils.pagination import SimplePagination
from apps.system.models import Permission, User
from apps.system.repositories import PermissionRepository
from apps.system.schemas import (
    PermissionProductionResponse,
    PermissionResponse,
    PermissionTreeNode,
)
from apps.system.services.user_service import UserService


class PermissionService:
    @staticmethod
    def serialize_permission(permission: Permission) -> PermissionResponse:
        return PermissionResponse(
            id=permission.id,
            name=permission.name,
            code=permission.code,
            type=permission.type,
            url=permission.url,
            icon_sign=permission.icon_sign,
            status=bool(permission.status),
            sort=permission.sort or 0,
            open_type=permission.open_type,
            pid=permission.pid or 0,
        )

    @staticmethod
    def build_treetable(permission: Permission) -> PermissionTreeNode:
        children: list[PermissionTreeNode] = []
        for child in permission.children:
            if child.children:
                child_children = [
                    PermissionService.build_treetable(sub_child)
                    for sub_child in child.children
                ]
                child_children.sort(key=lambda item: item.sort)
            else:
                child_children = []

            children.append(
                PermissionTreeNode(
                    **PermissionService.serialize_permission(child).model_dump(),
                    children=child_children,
                    isParent=bool(child_children),
                )
            )

        children.sort(key=lambda item: item.sort)
        return PermissionTreeNode(
            **PermissionService.serialize_permission(permission).model_dump(),
            children=children,
            isParent=bool(children),
        )

    @classmethod
    def get_tree_table(cls, db: Session, page: int, page_size: int):
        total = (
            db.execute(select(func.count(Permission.id)).where(Permission.type == "menu"))
            .scalar()
            or 0
        )
        items = (
            db.execute(
                select(Permission)
                .where(Permission.type == "menu")
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
            .scalars()
            .all()
        )
        ret = [cls.build_treetable(item) for item in items]
        ret.sort(key=lambda item: item.sort)
        pages = SimplePagination(items=items, total=total, page=page, per_page=page_size)
        return pages, ret

    @classmethod
    def get_tree(cls, db: Session) -> list[PermissionTreeNode]:
        permissions = PermissionRepository.get_all(db)
        permission_dict = {permission.id: permission for permission in permissions}
        root_nodes = [
            permission
            for permission in permissions
            if (permission.pid or 0) == 0 or permission.pid not in permission_dict
        ]
        ret = [cls.build_treetable(item) for item in root_nodes]
        ret.sort(key=lambda item: item.sort)
        return ret

    @classmethod
    def get_permission_by_id(cls, db: Session, permission_id: int) -> Permission:
        permission = PermissionRepository.get_by_id(db, permission_id)
        if not permission:
            raise not_found("权限不存在")
        return permission

    @staticmethod
    def get_permission_by_code(db: Session, code: str) -> Permission | None:
        return PermissionRepository.get_by_code(db, code)

    @classmethod
    def create_permission(cls, db: Session, permission_data: Any) -> Permission:
        payload = (
            permission_data.model_dump()
            if hasattr(permission_data, "model_dump")
            else dict(permission_data)
        )
        existing_permission = cls.get_permission_by_code(db, payload["code"])
        if existing_permission:
            raise bad_request("权限编码已存在")

        if payload.get("pid"):
            parent_permission = PermissionRepository.get_by_id(db, payload["pid"])
            if not parent_permission:
                raise bad_request("父权限不存在")

        return PermissionRepository.create(db, payload)

    @classmethod
    def update_permission(
        cls, db: Session, permission_id: int, permission_data: Any
    ) -> Permission:
        existing_permission = cls.get_permission_by_id(db, permission_id)
        payload = (
            permission_data.model_dump(exclude_unset=True)
            if hasattr(permission_data, "model_dump")
            else dict(permission_data)
        )
        payload.pop("id", None)

        if payload.get("code") and payload["code"] != existing_permission.code:
            code_exists = cls.get_permission_by_code(db, payload["code"])
            if code_exists and code_exists.id != permission_id:
                raise bad_request("权限编码已存在")

        if payload.get("pid") is not None and payload["pid"] > 0:
            if payload["pid"] == permission_id:
                raise bad_request("不能将自己设置为父权限")
            parent_permission = PermissionRepository.get_by_id(db, payload["pid"])
            if not parent_permission:
                raise bad_request("父权限不存在")

        updated_permission = PermissionRepository.update(db, permission_id, payload)
        if not updated_permission:
            raise not_found("权限不存在")
        return updated_permission

    @classmethod
    def delete_permission(cls, db: Session, permission_id: int) -> None:
        cls.get_permission_by_id(db, permission_id)
        if PermissionRepository.has_children(db, permission_id):
            raise bad_request("该权限下存在子权限，无法删除")
        if PermissionRepository.has_roles(db, permission_id):
            raise bad_request("该权限已被角色使用，无法删除")
        PermissionRepository.delete(db, permission_id)

    @classmethod
    def batch_delete_permissions(cls, db: Session, permission_ids: list[int]) -> dict:
        if not permission_ids:
            raise bad_request("请提供权限 ID 列表")

        for permission_id in permission_ids:
            cls.get_permission_by_id(db, permission_id)
            if PermissionRepository.has_children(db, permission_id):
                raise bad_request(f"权限ID {permission_id} 下存在子权限，无法删除")
            if PermissionRepository.has_roles(db, permission_id):
                raise bad_request(f"权限ID {permission_id} 已被角色使用，无法删除")

        return PermissionRepository.batch_delete(db, permission_ids)

    @staticmethod
    def get_permission_overview(current_user: User) -> PermissionProductionResponse:
        user_data = UserService.serialize_user(current_user)
        return PermissionProductionResponse(
            **user_data.model_dump(),
            role_name=[role.name for role in current_user.roles],
            role_code=[role.code for role in current_user.roles],
            permission_code=list(
                {
                    permission.code
                    for role in current_user.roles
                    for permission in role.permissions
                    if permission.code
                }
            ),
        )
