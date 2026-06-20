from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.system.models import Department
from apps.core.utils.pagination import SimplePagination
from .base import BaseRepository


class DepartmentRepository(BaseRepository):
    _orm = Department

    @classmethod
    def paginate_root(
        cls, db: Session, page: int = 1, per_page: int = 10
    ) -> SimplePagination:
        """分页查询顶级部门（pid == 0）。"""
        return cls.paginate(
            db, where=[Department.pid == 0], page=page, per_page=per_page
        )

    @classmethod
    def list_top_level(cls, db: Session):
        """返回所有顶级部门的结果列表（不分页）。"""
        return (
            db.execute(select(Department).where(Department.pid == 0))
            .scalars()
            .all()
        )

    @classmethod
    def create(cls, db: Session, data: dict):
        """创建部门"""
        return cls.create_instance(db, data)

    @classmethod
    def update(cls, db: Session, department_id: int, data: dict):
        """更新部门"""
        department = cls.get_by_id(db, department_id)
        if not department:
            return None
        update_data = {
            k: v for k, v in data.items() if k not in ["id", "update_at"] and v is not None
        }
        return cls.update_instance(db, department, update_data, allow_none=False)

    @classmethod
    def delete(cls, db: Session, department_id: int):
        """删除部门"""
        return cls.delete_by_id(db, department_id)

    @classmethod
    def batch_delete(cls, db: Session, ids: list):
        """批量删除部门"""
        return cls.batch_delete_by_ids(db, ids)
