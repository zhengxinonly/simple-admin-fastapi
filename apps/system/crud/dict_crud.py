from typing import Optional, List, Dict, Any

from sqlalchemy.orm import Session

from apps.system.orms import DictsORM
from .base import BaseCrud


class DictCrud(BaseCrud):
    _orm = DictsORM

    @classmethod
    def find_by_key(cls, db: Session, key: str) -> Optional[DictsORM]:
        q = cls.query(where=[DictsORM.key == key])
        return db.execute(q).scalar_one_or_none()

    @classmethod
    def create(cls, db: Session, obj_data: Dict[str, Any]) -> DictsORM:
        """创建字典"""
        try:
            db_obj = DictsORM(**obj_data)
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
    ) -> Optional[DictsORM]:
        """更新字典"""
        try:
            db_obj = db.query(DictsORM).filter(DictsORM.id == obj_id).first()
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
        """删除字典"""
        try:
            db_obj = db.query(DictsORM).filter(DictsORM.id == obj_id).first()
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
        """批量删除字典"""
        try:
            deleted_count = (
                db.query(DictsORM)
                .filter(DictsORM.id.in_(obj_ids))
                .delete(synchronize_session=False)
            )
            db.commit()
            return {
                "success": True,
                "deleted_count": deleted_count,
                "message": f"成功删除 {deleted_count} 个字典项",
            }
        except Exception as e:
            db.rollback()
            raise e
