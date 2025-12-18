import os
from sqlalchemy import create_engine, Table
from sqlalchemy.orm import sessionmaker, declarative_base

from apps.core.config import get_settings

# Create the declarative base for SQLAlchemy models
Base = declarative_base()


class BaseORM(Base):
    __abstract__ = True

    def as_json(self):
        d = {}
        for c in self.__table__.columns:
            # 格式化输出时间（时间字段最后都要以 _at 结尾）
            if c.name.endswith("_at"):
                value = getattr(self, c.name)
                if value:
                    d[c.name] = value.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    d[c.name] = None
            else:
                d[c.name] = getattr(self, c.name)
        return d

    @classmethod
    def create(cls, data):
        orm_obj = cls()
        for key, value in data.items():
            setattr(orm_obj, key, value)
        return orm_obj

    def update(self, data):
        for key, value in data.items():
            setattr(self, key, value)

    @classmethod
    def create_without_save(cls, data):
        orm_obj = cls()
        for key, value in data.items():
            setattr(orm_obj, key, value)
        return orm_obj


class StrIdORM(BaseORM):
    __abstract__ = True

    def as_json(self):
        d = super().as_json()
        d["id"] = str(d["id"])
        return d

settings = get_settings()
engine = create_engine(settings.SQLALCHEMY_DATABASE_URI)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


# Create a db object for compatibility with Flask-SQLAlchemy patterns
class DBSession:
    def __init__(self):
        self.session = None
        # Use Base.metadata for compatibility
        self.metadata = Base.metadata

    def Table(self, *args, **kwargs):
        # Ensure metadata is passed to Table constructor
        return Table(*args, metadata=self.metadata, **kwargs)

    def get_session(self):
        if not self.session:
            self.session = SessionLocal()
        return self.session

    def close(self):
        if self.session:
            self.session.close()
            self.session = None


# Global db instance for compatibility
db = DBSession()


def get_db():
    db_session = SessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()
