from typing import Optional, List, Dict, Any

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from apps.system.models import Role, User
from .base import BaseRepository


class RoleRepository(BaseRepository):
    _orm = Role

    @classmethod
    def find_by_name(cls, db: Session, name: str) -> Optional[Role]:
        return cls.get_by_field(db, "name", name)

    @classmethod
    def search_where(cls, name: Optional[str] = None, code: Optional[str] = None):
        """构建搜索条件"""
        where = []
        if name:
            where.append(Role.name.like(f"%{name}%"))
        if code:
            where.append(Role.code.like(f"%{code}%"))
        return where

    @classmethod
    def create(cls, db: Session, obj_data: Dict[str, Any]) -> Role:
        """创建角色"""
        return cls.create_instance(db, obj_data)

    @classmethod
    def update(
        cls, db: Session, obj_id: int, obj_data: Dict[str, Any]
    ) -> Optional[Role]:
        """更新角色"""
        db_obj = cls.get_by_id(db, obj_id)
        if not db_obj:
            return None
        return cls.update_instance(db, db_obj, obj_data)

    @classmethod
    def delete(cls, db: Session, obj_id: int) -> bool:
        """删除角色"""
        return cls.delete_by_id(db, obj_id)

    @classmethod
    def batch_delete(cls, db: Session, obj_ids: List[int]) -> Dict[str, Any]:
        """批量删除角色"""
        return cls.batch_delete_by_ids(db, obj_ids)

    @classmethod
    def has_users(cls, db: Session, role_id: int) -> bool:
        """检查角色是否有关联用户"""
        return (
            db.execute(select(User).join(User.roles).where(Role.id == role_id))
            .scalars()
            .one_or_none()
            is not None
        )

    @classmethod
    def assign_permissions(
        cls, db: Session, role_id: int, permission_ids: List[int]
    ) -> bool:
        """为角色分配权限"""
        db.execute(
            text("DELETE FROM ums_role_permissions WHERE role_id = :role_id"),
            {"role_id": role_id},
        )
        for perm_id in permission_ids:
            db.execute(
                text(
                    "INSERT INTO ums_role_permissions (role_id, permission_id) "
                    "VALUES (:role_id, :permission_id)"
                ),
                {"role_id": role_id, "permission_id": perm_id},
            )
        cls.commit(db)
        return True

    @classmethod
    def get_permission_ids(cls, db: Session, role_id: int) -> List[int]:
        """获取角色的权限ID列表"""
        result = db.execute(
            text(
                "SELECT permission_id FROM ums_role_permissions WHERE role_id = :role_id"
            ),
            {"role_id": role_id},
        )
        return [row[0] for row in result.fetchall()]

    @classmethod
    def get_all(cls, db: Session) -> List[Role]:
        """获取所有角色"""
        return db.execute(select(cls._orm)).scalars().all()
