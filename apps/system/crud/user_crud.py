from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from apps.system.orms import UserORM
from .base import BaseCrud


class UserCrud(BaseCrud):
    _orm = UserORM

    @classmethod
    def find_by_mobile(cls, db: Session, mobile: str) -> Optional[UserORM]:
        q = select(UserORM).where(UserORM.mobile == mobile)
        return db.execute(q).scalar_one_or_none()

    @classmethod
    def get_by_field(cls, db: Session, field: str, value) -> Optional[UserORM]:
        """根据字段获取用户"""
        if not hasattr(UserORM, field):
            return None
        q = select(UserORM).where(getattr(UserORM, field) == value)
        return db.execute(q).scalar_one_or_none()

    @classmethod
    def search_where(
        cls,
        keywords: Optional[str] = None,
        department_id: Optional[int] = None,
        role_id: Optional[int] = None,
    ):
        where = []
        if keywords:
            like = f"%{keywords}%"
            where.append(
                or_(
                    UserORM.name.like(like),
                    UserORM.username.like(like),
                    UserORM.mobile.like(like),
                    UserORM.email.like(like),
                )
            )
        if department_id:
            where.append(UserORM.department_id == department_id)
        if role_id:
            where.append(UserORM.role_id == role_id)
        return where

    @classmethod
    def create(cls, db: Session, data: dict):
        """创建用户"""
        try:
            user = UserORM()
            for k, v in data.items():
                setattr(user, k, v)
            db.add(user)
            db.commit()
            return user
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def update(cls, db: Session, user_id: int, data: dict):
        """更新用户"""
        try:
            user = cls.get_by_id(db, user_id)
            if not user:
                return None

            for k, v in data.items():
                if hasattr(user, k):
                    setattr(user, k, v)

            db.commit()
            return user
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def delete(cls, db: Session, user_id: int):
        """删除用户"""
        try:
            user = cls.get_by_id(db, user_id)
            if not user:
                return False

            db.delete(user)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def batch_delete(cls, db: Session, ids: list):
        """批量删除用户"""
        try:
            users = db.query(UserORM).filter(UserORM.id.in_(ids)).all()
            for user in users:
                db.delete(user)
            db.commit()
            return True
        except Exception as e:
            db.rollback()
            raise e
