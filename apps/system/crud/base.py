from typing import Optional, Sequence

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from apps.core.utils.pagination import SimplePagination


class ClassProperty:
    """带缓存功能的 ClassProperty，第一次计算后缓存结果"""

    def __init__(self, func):
        self.func = func
        self.__doc__ = getattr(func, "__doc__")

    def __get__(self, obj, owner):
        # 缓存存放在类的 cache_properties 中
        if self.func.__name__ not in owner.cache_properties:
            value = self.func(owner)
            owner.cache_properties[self.func.__name__] = value
        return owner.cache_properties[self.func.__name__]


class BaseCrud:
    """通用 CRUD 基类，使用类方法和类属性封装。

    - 统一封装常用查询、分页与文本 SQL 执行。
    - 子类通过设置 `_orm` 类属性来约定主表。
    """

    _orm = None

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        # 为每个子类创建独立的 cache_properties 字典
        cls.cache_properties = {}

    @ClassProperty
    def _init_q(cls):
        return select(cls._orm)

    @classmethod
    def query(cls, where: Optional[Sequence] = None, order_by=None):
        q = cls._init_q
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

    @staticmethod
    def exec_text_sql(db: Session, sql: str, params: Optional[dict] = None):
        return db.execute(text(sql), params or {})

    @classmethod
    def get_query_q(cls):
        return cls._init_q
