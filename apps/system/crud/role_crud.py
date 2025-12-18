from typing import Optional, List, Dict, Any

from sqlalchemy.orm import Session
from sqlalchemy import text

from apps.system.orms import RoleORM, UserORM
from .base import BaseCrud


class RoleCrud(BaseCrud):
    _orm = RoleORM

    @classmethod
    def find_by_name(cls, db: Session, name: str) -> Optional[RoleORM]:
        q = cls.query(where=[RoleORM.name == name])
        return db.execute(q).scalar_one_or_none()

    @classmethod
    def get_by_field(cls, db: Session, field: str, value) -> Optional[RoleORM]:
        """根据字段获取角色"""
        if not hasattr(RoleORM, field):
            return None
        q = cls.query(where=[getattr(RoleORM, field) == value])
        return db.execute(q).scalar_one_or_none()

    @classmethod
    def search_where(cls, name: Optional[str] = None, code: Optional[str] = None):
        """构建搜索条件"""
        where = []
        if name:
            where.append(RoleORM.name.like(f"%{name}%"))
        if code:
            where.append(RoleORM.code.like(f"%{code}%"))
        return where

    @classmethod
    def create(cls, db: Session, obj_data: Dict[str, Any]) -> RoleORM:
        """创建角色"""
        try:
            db_obj = cls._orm(**obj_data)
            db.add(db_obj)
            db.commit()
            db.refresh(db_obj)
            return db_obj
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def update(
        cls, db: Session, obj_id: int, obj_data: Dict[str, Any]
    ) -> Optional[RoleORM]:
        """更新角色"""
        try:
            db_obj = db.query(cls._orm).filter(cls._orm.id == obj_id).first()
            if not db_obj:
                return None

            for field, value in obj_data.items():
                if hasattr(db_obj, field):
                    setattr(db_obj, field, value)

            db.commit()
            db.refresh(db_obj)
            return db_obj
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def delete(cls, db: Session, obj_id: int) -> bool:
        """删除角色"""
        try:
            db_obj = db.query(cls._orm).filter(cls._orm.id == obj_id).first()
            if not db_obj:
                return False

            db.delete(db_obj)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def batch_delete(cls, db: Session, obj_ids: List[int]) -> Dict[str, Any]:
        """批量删除角色"""
        try:
            deleted_count = (
                db.query(cls._orm)
                .filter(cls._orm.id.in_(obj_ids))
                .delete(synchronize_session=False)
            )
            db.commit()
            return {"deleted": deleted_count, "requested": len(obj_ids)}
        except Exception as e:
            db.rollback()
            return {"deleted": 0, "requested": len(obj_ids), "error": str(e)}

    @classmethod
    def has_users(cls, db: Session, role_id: int) -> bool:
        """检查角色是否有关联用户"""
        return db.query(UserORM).filter(UserORM.role_id == role_id).first() is not None

    @classmethod
    def assign_permissions(
        cls, db: Session, role_id: int, permission_ids: List[int]
    ) -> bool:
        """为角色分配权限"""
        try:
            # 先删除现有权限关联
            db.execute(
                text("DELETE FROM ums_role_rights WHERE role_id = :role_id"),
                {"role_id": role_id},
            )

            # 添加新的权限关联
            for perm_id in permission_ids:
                db.execute(
                    text(
                        "INSERT INTO ums_role_rights (role_id, rights) VALUES (:role_id, :rights)"
                    ),
                    {"role_id": role_id, "rights": perm_id},
                )

            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def get_permission_ids(cls, db: Session, role_id: int) -> List[int]:
        """获取角色的权限ID列表"""
        result = db.execute(
            text("SELECT rights FROM ums_role_rights WHERE role_id = :role_id"),
            {"role_id": role_id},
        )
        return [row[0] for row in result.fetchall()]

    @classmethod
    def get_all(cls, db: Session) -> List[RoleORM]:
        """获取所有启用的角色"""
        return db.query(cls._orm).filter(cls._orm.status == 1).all()
