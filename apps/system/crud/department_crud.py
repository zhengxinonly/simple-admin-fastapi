from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.system.orms import DepartmentORM
from apps.core.utils.pagination import SimplePagination
from .base import BaseCrud


class DepartmentCrud(BaseCrud):
    _orm = DepartmentORM

    @classmethod
    def paginate_root(
        cls, db: Session, page: int = 1, per_page: int = 10
    ) -> SimplePagination:
        """分页查询顶级部门（pid == 0）。"""
        return cls.paginate(
            db, where=[DepartmentORM.pid == 0], page=page, per_page=per_page
        )

    @classmethod
    def tree_select(cls, db: Session):
        """生成部门树选择结构（value/label/children）。"""
        roots = (
            db.execute(select(DepartmentORM).where(DepartmentORM.pid == 0))
            .scalars()
            .all()
        )
        ret = []
        for item in roots:
            data = {"value": item.id, "label": item.name, "children": []}
            if item.children:
                data["isParent"] = True
            for child in item.children:
                child_data = {"value": child.id, "label": child.name, "children": []}
                if child.children:
                    child_data["isParent"] = True
                for son in child.children:
                    son_data = {"value": son.id, "label": son.name}
                    child_data["children"].append(son_data)
                data["children"].append(child_data)
            ret.append(data)
        return ret

    @classmethod
    def list_top_level(cls, db: Session):
        """返回所有顶级部门的结果列表（不分页）。"""
        return db.execute(select(DepartmentORM).where(DepartmentORM.pid == 0)).scalars()

    @classmethod
    def create(cls, db: Session, data: dict):
        """创建部门"""
        try:
            department = DepartmentORM()
            for k, v in data.items():
                setattr(department, k, v)
            db.add(department)
            db.commit()
            return department
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def update(cls, db: Session, department_id: int, data: dict):
        """更新部门"""
        try:
            department = db.execute(
                select(DepartmentORM).where(DepartmentORM.id == department_id)
            ).scalar()
            if not department:
                return None

            # 过滤掉不需要更新的字段
            update_data = {
                k: v
                for k, v in data.items()
                if k not in ["id", "update_at"] and v is not None
            }

            for k, v in update_data.items():
                setattr(department, k, v)
            db.add(department)
            db.commit()
            return department
        except Exception as e:
            db.rollback()
            raise e

    @classmethod
    def delete(cls, db: Session, department_id: int):
        """删除部门"""
        department = db.execute(
            select(DepartmentORM).where(DepartmentORM.id == department_id)
        ).scalar()
        if not department:
            return False
        db.delete(department)
        db.commit()
        return True

    @classmethod
    def batch_delete(cls, db: Session, ids: list):
        """批量删除部门"""
        departments = (
            db.execute(select(DepartmentORM).where(DepartmentORM.id.in_(ids)))
            .scalars()
            .all()
        )

        deleted_count = 0
        for department in departments:
            db.delete(department)
            deleted_count += 1

        db.commit()
        return {"deleted": deleted_count, "requested": len(ids)}
