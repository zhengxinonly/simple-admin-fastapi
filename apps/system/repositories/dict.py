from typing import Optional, List, Dict, Any

from sqlalchemy.orm import Session

from apps.system.models import DictEntry
from .base import BaseRepository


class DictRepository(BaseRepository):
    _orm = DictEntry

    @classmethod
    def find_by_key(cls, db: Session, key: str) -> Optional[DictEntry]:
        return cls.get_by_field(db, "dict_code", key)

    @classmethod
    def search_where(cls, key: Optional[str] = None):
        where = []
        if key:
            like = f"%{key}%"
            where.append(
                (DictEntry.dict_code.like(like))
                | (DictEntry.dict_label.like(like))
                | (DictEntry.dict_value.like(like))
            )
        return where

    @classmethod
    def list_by_code(
        cls, db: Session, dict_code: Optional[str] = None
    ) -> List[DictEntry]:
        q = cls.query(where=[DictEntry.dict_code == dict_code] if dict_code else None)
        return db.execute(q).scalars().all()

    @classmethod
    def create(cls, db: Session, obj_data: Dict[str, Any]) -> DictEntry:
        """创建字典"""
        return cls.create_instance(db, obj_data)

    @classmethod
    def update(
        cls, db: Session, obj_id: int, obj_data: Dict[str, Any]
    ) -> Optional[DictEntry]:
        """更新字典"""
        db_obj = cls.get_by_id(db, obj_id)
        if not db_obj:
            return None
        return cls.update_instance(db, db_obj, obj_data)

    @classmethod
    def delete(cls, db: Session, obj_id: int) -> bool:
        """删除字典"""
        return cls.delete_by_id(db, obj_id)

    @classmethod
    def batch_delete(cls, db: Session, obj_ids: List[int]) -> Dict[str, Any]:
        """批量删除字典"""
        return cls.batch_delete_by_ids(db, obj_ids)
