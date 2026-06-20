from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from apps.system.models import User
from .base import BaseRepository


class UserRepository(BaseRepository):
    _orm = User

    @classmethod
    def find_by_mobile(cls, db: Session, mobile: str) -> Optional[User]:
        return cls.get_by_field(db, "mobile", mobile)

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
                    User.username.like(like),
                    User.mobile.like(like),
                    User.email.like(like),
                )
            )
        if department_id:
            where.append(User.department_id == department_id)
        if role_id:
            where.append(User.role_id == role_id)
        return where

    @classmethod
    def create(cls, db: Session, data: dict):
        """创建用户"""
        normalized_data = data.copy()
        if not normalized_data.get("username"):
            normalized_data["username"] = normalized_data.get("mobile")
        return cls.create_instance(db, normalized_data)

    @classmethod
    def update(cls, db: Session, user_id: int, data: dict):
        """更新用户"""
        user = cls.get_by_id(db, user_id)
        if not user:
            return None
        return cls.update_instance(db, user, data)

    @classmethod
    def delete(cls, db: Session, user_id: int):
        """删除用户"""
        return cls.delete_by_id(db, user_id)

    @classmethod
    def batch_delete(cls, db: Session, ids: list):
        """批量删除用户"""
        return cls.batch_delete_by_ids(db, ids)
