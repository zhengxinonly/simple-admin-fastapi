from typing import Any, List, Optional

from sqlalchemy.orm import Session

from apps.core.exceptions import bad_request, not_found
from apps.system.models import Role
from apps.system.repositories.role import RoleRepository
from apps.system.schemas import RoleResponse, RoleTreeOption


class RoleService:
    @staticmethod
    def serialize_role(role: Role) -> RoleResponse:
        return RoleResponse(
            id=role.id,
            name=role.name,
            code=role.code,
            desc=role.desc,
            permission_ids=[permission.id for permission in role.permissions],
        )

    @classmethod
    def get_role_list(
        cls,
        db: Session,
        page: int = 1,
        size: int = 10,
        name: str = None,
        code: str = None,
    ):
        """获取角色列表"""
        conditions = RoleRepository.search_where(name=name, code=code)
        return RoleRepository.paginate(db, where=conditions, page=page, per_page=size)

    @classmethod
    def get_role_by_id(cls, db: Session, role_id: int) -> Optional[Role]:
        """根据ID获取角色"""
        role = RoleRepository.get_by_id(db, role_id)
        if not role:
            raise not_found("角色不存在")
        return role

    @classmethod
    def get_role_tree_options(cls, db: Session) -> list[RoleTreeOption]:
        roles = RoleRepository.get_all(db)
        return [RoleTreeOption(label=role.name, value=role.id) for role in roles]

    @classmethod
    def get_role_by_code(cls, db: Session, code: str) -> Optional[Role]:
        """根据角色编码获取角色"""
        return RoleRepository.get_by_field(db, "code", code)

    @classmethod
    def create_role(cls, db: Session, role_data: Any) -> Role:
        """创建角色"""
        existing_role = cls.get_role_by_code(db, role_data.code)
        if existing_role:
            raise bad_request("角色编码已存在")
        existing_name = RoleRepository.get_by_field(db, "name", role_data.name)
        if existing_name:
            raise bad_request("角色名称已存在")
        payload = (
            role_data.model_dump()
            if hasattr(role_data, "model_dump")
            else role_data.dict()
        )
        return RoleRepository.create(db, payload)

    @classmethod
    def update_role(cls, db: Session, role_id: int, role_data: Any) -> Role:
        """更新角色"""
        existing_role = cls.get_role_by_id(db, role_id)
        update_data = (
            role_data.model_dump(exclude_unset=True)
            if hasattr(role_data, "model_dump")
            else role_data.dict(exclude_unset=True)
        )
        update_data.pop("id", None)
        if update_data.get("code") and update_data["code"] != existing_role.code:
            if cls.get_role_by_code(db, update_data["code"]):
                raise bad_request("角色编码已存在")
        if update_data.get("name") and update_data["name"] != existing_role.name:
            existing_name = RoleRepository.get_by_field(db, "name", update_data["name"])
            if existing_name:
                raise bad_request("角色名称已存在")

        updated_role = RoleRepository.update(db, role_id, update_data)
        if not updated_role:
            raise not_found("角色不存在")
        return updated_role

    @classmethod
    def delete_role(cls, db: Session, role_id: int) -> bool:
        """删除角色"""
        cls.get_role_by_id(db, role_id)
        if RoleRepository.has_users(db, role_id):
            raise bad_request("该角色下还有用户，无法删除")

        result = RoleRepository.delete(db, role_id)
        if not result:
            raise not_found("角色不存在")
        return result

    @classmethod
    def batch_delete_roles(cls, db: Session, role_ids: List[int]) -> dict:
        """批量删除角色"""
        if not role_ids:
            raise bad_request("请提供要删除的角色ID列表")
        for role_id in role_ids:
            if RoleRepository.has_users(db, role_id):
                role = cls.get_role_by_id(db, role_id)
                raise bad_request(f"角色 '{role.name}' 下还有用户，无法删除")

        return RoleRepository.batch_delete(db, role_ids)

    @classmethod
    def get_all_roles(cls, db: Session) -> List[Role]:
        """获取所有角色（用于下拉选择等）"""
        return RoleRepository.get_all(db)

    @classmethod
    def assign_permissions(
        cls, db: Session, role_id: int, permission_ids: List[int]
    ) -> bool:
        """为角色分配权限"""
        cls.get_role_by_id(db, role_id)

        return RoleRepository.assign_permissions(db, role_id, permission_ids)

    @classmethod
    def get_role_permissions(cls, db: Session, role_id: int) -> List[int]:
        """获取角色的权限ID列表"""
        cls.get_role_by_id(db, role_id)

        return RoleRepository.get_permission_ids(db, role_id)
