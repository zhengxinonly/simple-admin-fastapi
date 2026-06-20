from __future__ import annotations

from datetime import datetime

import sqlalchemy as sqa
from sqlalchemy import Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.core.database import Base, BaseORM
from apps.core.utils import snowflake

from .user import User


class Department(BaseORM):
    __tablename__ = "ums_departments"

    id: Mapped[int] = mapped_column(sqa.Integer, primary_key=True, comment="部门 ID")
    name: Mapped[str] = mapped_column(sqa.String(50), comment="部门名称")
    leader: Mapped[str | None] = mapped_column(sqa.String(50), comment="负责人")
    enable: Mapped[bool] = mapped_column(
        sqa.Boolean, comment="状态 (1 开启，0 关闭)", default=True
    )
    sort: Mapped[int] = mapped_column(sqa.Integer, default=0)
    create_at: Mapped[datetime] = mapped_column(
        sqa.DateTime, nullable=False, comment="创建时间", default=datetime.now
    )
    update_at: Mapped[datetime] = mapped_column(
        sqa.DateTime,
        nullable=False,
        comment="更新时间",
        default=datetime.now,
        onupdate=datetime.now,
    )
    pid: Mapped[int] = mapped_column(
        sqa.Integer, sqa.ForeignKey("ums_departments.id"), nullable=False, default=0
    )

    parent: Mapped[Department | None] = relationship(
        "Department", back_populates="children", remote_side=[id]
    )
    children: Mapped[list[Department]] = relationship(
        "Department", back_populates="parent"
    )
    users: Mapped[list[User]] = relationship(
        "User",
        secondary="ums_user_departments",
        back_populates="departments",
    )


class Role(BaseORM):
    __tablename__ = "ums_roles"

    id: Mapped[int] = mapped_column(
        sqa.BIGINT(), primary_key=True, default=snowflake.generate
    )
    name: Mapped[str] = mapped_column(
        sqa.String(20), nullable=False, comment="角色名称"
    )
    code: Mapped[str] = mapped_column(
        sqa.String(20), nullable=False, comment="角色标识符"
    )
    desc: Mapped[str | None] = mapped_column(sqa.Text)
    permission_ids: Mapped[str | None] = mapped_column(
        "permission_ids",
        sqa.String(512),
        comment="权限 ids,1,2,5。冗余字段，用户缓存用户权限",
    )

    permissions: Mapped[list[Permission]] = relationship(
        "Permission",
        secondary="ums_role_permissions",
        back_populates="roles",
    )
    users: Mapped[list[User]] = relationship(
        "User",
        secondary="ums_user_roles",
        back_populates="roles",
    )


class Permission(BaseORM):
    __tablename__ = "ums_permissions"

    id: Mapped[int] = mapped_column(
        sqa.BIGINT(), primary_key=True, default=snowflake.generate
    )
    name: Mapped[str] = mapped_column(
        sqa.String(20), nullable=False, comment="权限名称"
    )
    code: Mapped[str] = mapped_column(
        sqa.String(30), nullable=False, comment="权限标识"
    )
    type: Mapped[str] = mapped_column(
        sqa.String(30), nullable=False, comment="权限类型"
    )
    url: Mapped[str | None] = mapped_column(sqa.Text, comment="路径地址")
    icon_sign: Mapped[str | None] = mapped_column(sqa.String(128), comment="图标")
    status: Mapped[bool] = mapped_column(
        sqa.Boolean, default=True, comment="是否开启"
    )
    sort: Mapped[int] = mapped_column(sqa.Integer, default=0)
    open_type: Mapped[str | None] = mapped_column(
        sqa.String(128), comment="打开方式"
    )
    pid: Mapped[int] = mapped_column(
        sqa.Integer,
        sqa.ForeignKey("ums_permissions.id"),
        nullable=False,
        default=0,
        comment="父类编号",
    )

    parent: Mapped[Permission | None] = relationship(
        "Permission", back_populates="children", remote_side=[id]
    )
    children: Mapped[list[Permission]] = relationship(
        "Permission", back_populates="parent"
    )
    roles: Mapped[list[Role]] = relationship(
        "Role",
        secondary="ums_role_permissions",
        back_populates="permissions",
    )

    def menu_json(self):
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "type": self.type,
            "path": self.url,
            "icon": self.icon_sign,
            "status": self.status,
            "sort": self.sort,
            "open_type": self.open_type,
            "pid": self.pid,
        }


class Area(BaseORM):
    __tablename__ = "cms_areas"

    id: Mapped[int] = mapped_column(
        sqa.BIGINT(), primary_key=True, default=snowflake.generate
    )
    c_code: Mapped[str | None] = mapped_column(sqa.VARCHAR(255))
    c_name: Mapped[str | None] = mapped_column(sqa.VARCHAR(255))
    cu_code: Mapped[str | None] = mapped_column(sqa.VARCHAR(255))
    cu_name: Mapped[str | None] = mapped_column(sqa.VARCHAR(255))
    p_code: Mapped[str | None] = mapped_column(sqa.VARCHAR(255))
    p_name: Mapped[str | None] = mapped_column(sqa.VARCHAR(255))


class RecycleEntry(BaseORM):
    __tablename__ = "cms_recycle_entries"

    id: Mapped[int] = mapped_column(
        sqa.BIGINT(), primary_key=True, default=snowflake.generate
    )
    table_name: Mapped[str | None] = mapped_column(sqa.VARCHAR(255))
    content: Mapped[str | None] = mapped_column(sqa.Text)
    note: Mapped[str | None] = mapped_column(sqa.Text)
    create_at: Mapped[datetime] = mapped_column(
        sqa.DATETIME(), nullable=False, default=datetime.now
    )


class DictEntry(BaseORM):
    __tablename__ = "ums_dict_entries"

    id: Mapped[int] = mapped_column(sqa.Integer, primary_key=True)
    dict_code: Mapped[str] = mapped_column(sqa.String(50), comment="字典编码")
    dict_sort: Mapped[int] = mapped_column(sqa.Integer, comment="字典排序")
    dict_label: Mapped[str] = mapped_column(
        sqa.String(50), comment="字典标签"
    )
    dict_value: Mapped[str] = mapped_column(
        sqa.String(50), comment="字典键值"
    )
    dict_type: Mapped[str] = mapped_column(
        sqa.String(50), comment="字典类型"
    )
    describe: Mapped[str | None] = mapped_column(sqa.Text)
    is_default: Mapped[bool] = mapped_column(
        sqa.Boolean, default=False, comment="是否默认（True 是 False 否）"
    )
    create_at: Mapped[datetime] = mapped_column(
        sqa.DATETIME(), nullable=False, default=datetime.now
    )


user_departments_table = Table(
    "ums_user_departments",
    Base.metadata,
    sqa.Column("id", sqa.Integer, primary_key=True, autoincrement=True, comment="标识"),
    sqa.Column("user_id", sqa.BigInteger, sqa.ForeignKey("ums_users.id"), index=True),
    sqa.Column(
        "department_id",
        sqa.BigInteger,
        sqa.ForeignKey("ums_departments.id"),
        index=True,
    ),
)

user_roles_table = Table(
    "ums_user_roles",
    Base.metadata,
    sqa.Column("id", sqa.Integer, primary_key=True, autoincrement=True, comment="标识"),
    sqa.Column("user_id", sqa.BigInteger, sqa.ForeignKey("ums_users.id"), index=True),
    sqa.Column("role_id", sqa.BigInteger, sqa.ForeignKey("ums_roles.id"), index=True),
)

role_permissions_table = Table(
    "ums_role_permissions",
    Base.metadata,
    sqa.Column("id", sqa.Integer, primary_key=True, autoincrement=True, comment="标识"),
    sqa.Column(
        "permission_id",
        sqa.BigInteger,
        sqa.ForeignKey("ums_permissions.id"),
        nullable=False,
        index=True,
    ),
    sqa.Column(
        "role_id",
        sqa.BigInteger,
        sqa.ForeignKey("ums_roles.id"),
        nullable=False,
        index=True,
    ),
)

__all__ = [
    "Area",
    "Department",
    "DictEntry",
    "Permission",
    "RecycleEntry",
    "Role",
    "User",
    "role_permissions_table",
    "user_departments_table",
    "user_roles_table",
]
