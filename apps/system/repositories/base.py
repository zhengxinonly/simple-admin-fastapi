from typing import Any, Optional, Sequence

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from apps.core.utils.pagination import SimplePagination


class BaseRepository:
    """通用 Repository 基类，使用类方法和类属性封装。

    - 统一封装常用查询、分页与文本 SQL 执行。
    - 子类通过设置 `_orm` 类属性来约定主表。
    """

    _orm = None

    @classmethod
    def query(cls, where: Optional[Sequence] = None, order_by=None):
        q = select(cls._orm)
        if where:
            for cond in where:
                q = q.where(cond)
        if order_by is not None:
            q = q.order_by(order_by)
        return q

    @classmethod
    def count(cls, db: Session, where: Optional[Sequence] = None) -> int:
        cq = select(func.count())
        # 将筛选条件应用到计数查询的 FROM 子句中
        base_q = select(cls._orm)
        if where:
            for cond in where:
                base_q = base_q.where(cond)
        cq = cq.select_from(base_q.subquery())
        return db.execute(cq).scalar_one()

    @classmethod
    def paginate(
        cls,
        db: Session,
        where: Optional[Sequence] = None,
        order_by=None,
        page: int = 1,
        per_page: int = 10,
    ) -> SimplePagination:
        q = cls.query(where=where, order_by=order_by)
        total = cls.count(db, where=where)
        items = (
            db.execute(q.offset((page - 1) * per_page).limit(per_page)).scalars().all()
        )
        return SimplePagination(items=items, total=total, page=page, per_page=per_page)

    @classmethod
    def get_by_id(cls, db: Session, _id):
        q = select(cls._orm).where(cls._orm.id == _id)
        return db.execute(q).scalar_one_or_none()

    @classmethod
    def get_by_field(cls, db: Session, field: str, value):
        if not hasattr(cls._orm, field):
            return None
        q = select(cls._orm).where(getattr(cls._orm, field) == value)
        return db.execute(q).scalar_one_or_none()

    @staticmethod
    def apply_updates(instance: Any, data: dict, *, allow_none: bool = True) -> Any:
        for key, value in data.items():
            if not hasattr(instance, key):
                continue
            if value is None and not allow_none:
                continue
            setattr(instance, key, value)
        return instance

    @staticmethod
    def commit(db: Session) -> None:
        db.commit()

    @classmethod
    def commit_and_refresh(cls, db: Session, instance: Any) -> Any:
        cls.commit(db)
        db.refresh(instance)
        return instance

    @classmethod
    def create_instance(cls, db: Session, data: dict) -> Any:
        instance = cls._orm(**data)
        db.add(instance)
        return cls.commit_and_refresh(db, instance)

    @classmethod
    def update_instance(
        cls,
        db: Session,
        instance: Any,
        data: dict,
        *,
        allow_none: bool = True,
    ) -> Any:
        cls.apply_updates(instance, data, allow_none=allow_none)
        return cls.commit_and_refresh(db, instance)

    @classmethod
    def delete_instance(cls, db: Session, instance: Any) -> bool:
        db.delete(instance)
        cls.commit(db)
        return True

    @classmethod
    def delete_by_id(cls, db: Session, obj_id) -> bool:
        instance = cls.get_by_id(db, obj_id)
        if not instance:
            return False
        return cls.delete_instance(db, instance)

    @classmethod
    def batch_delete_by_ids(cls, db: Session, obj_ids: list[int]) -> dict[str, int]:
        instances = (
            db.execute(select(cls._orm).where(cls._orm.id.in_(obj_ids))).scalars().all()
        )
        deleted_count = 0
        for instance in instances:
            db.delete(instance)
            deleted_count += 1
        cls.commit(db)
        return {"deleted": deleted_count, "requested": len(obj_ids)}

    @staticmethod
    def exec_text_sql(db: Session, sql: str, params: Optional[dict] = None):
        return db.execute(text(sql), params or {})
