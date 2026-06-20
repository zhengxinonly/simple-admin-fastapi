from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .base import BaseRepository
from apps.system.models import Permission


class PermissionRepository(BaseRepository):
    """权限仓库"""

    _orm = Permission

    @classmethod
    def create(cls, db: Session, data: dict) -> Permission:
        """创建权限"""
        payload = data.copy()
        if not payload.get("pid"):
            payload["pid"] = 0
        if "sort" in payload and not payload["sort"]:
            payload["sort"] = 0
        payload.pop("create_at", None)
        payload.pop("id", None)
        return cls.create_instance(db, payload)

    @classmethod
    def update(cls, db: Session, permission_id: int, data: dict) -> Optional[Permission]:
        """更新权限"""
        permission = cls.get_by_id(db, permission_id)
        if not permission:
            return None
        filtered_data = cls.filter_update_fields(data)
        return cls.update_instance(db, permission, filtered_data)

    @classmethod
    def delete(cls, db: Session, permission_id: int) -> bool:
        """删除权限"""
        return cls.delete_by_id(db, permission_id)

    @classmethod
    def batch_delete(cls, db: Session, permission_ids: List[int]) -> dict:
        """批量删除权限"""
        return cls.batch_delete_by_ids(db, permission_ids)

    @classmethod
    def get_by_code(cls, db: Session, code: str) -> Optional[Permission]:
        """根据权限编码获取权限"""
        return cls.get_by_field(db, "code", code)

    @classmethod
    def get_by_type(cls, db: Session, permission_type: str) -> List[Permission]:
        """根据类型获取权限列表"""
        return (
            db.execute(select(cls._orm).where(cls._orm.type == permission_type))
            .scalars()
            .all()
        )

    @classmethod
    def has_children(cls, db: Session, permission_id: int) -> bool:
        """检查权限是否有子权限"""
        count = db.execute(
            select(func.count(cls._orm.id)).where(cls._orm.pid == permission_id)
        ).scalar()
        return count > 0

    @classmethod
    def has_roles(cls, db: Session, permission_id: int) -> bool:
        """检查权限是否被角色使用"""
        from apps.system.models import Role

        roles_with_permission = (
            db.execute(
                select(Role)
                .join(Role.permissions)
                .where(Permission.id == permission_id)
            )
            .scalars()
            .all()
        )

        return len(roles_with_permission) > 0

    @classmethod
    def get_user_permissions(cls, db: Session, user_id: int) -> List[Permission]:
        """获取用户的所有权限"""
        from apps.system.models import User

        user = db.execute(select(User).where(User.id == user_id)).scalar()
        if not user:
            return []

        permissions = []
        for role in user.roles:
            permissions.extend(role.permissions)

        unique_permissions = {}
        for perm in permissions:
            unique_permissions[perm.id] = perm

        return list(unique_permissions.values())

    @classmethod
    def check_user_permission(
        cls, db: Session, user_id: int, permission_code: str
    ) -> bool:
        """检查用户是否有指定权限"""
        user_permissions = cls.get_user_permissions(db, user_id)
        return any(perm.code == permission_code for perm in user_permissions)

    @classmethod
    def get_all(cls, db: Session) -> List[Permission]:
        """获取所有权限"""
        return db.execute(select(cls._orm)).scalars().all()

    @classmethod
    def search_where(
        cls, name: str = None, code: str = None, permission_type: str = None
    ):
        """构建搜索条件"""
        conditions = []

        if name:
            conditions.append(cls._orm.name.like(f"%{name}%"))
        if code:
            conditions.append(cls._orm.code.like(f"%{code}%"))
        if permission_type:
            conditions.append(cls._orm.type == permission_type)

        return conditions

    @classmethod
    def filter_update_fields(cls, data: dict) -> dict:
        """过滤更新字段"""
        filtered_data = data.copy()
        filtered_data.pop("id", None)
        filtered_data.pop("create_at", None)
        return filtered_data
