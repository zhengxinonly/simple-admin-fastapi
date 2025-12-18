from datetime import datetime

import sqlalchemy as sqa
from sqlalchemy.orm import backref, relationship
from sqlalchemy import Table

from apps.core.utils import snowflake
from apps.core.extensions.db import BaseORM, Base

from .user import UserORM as UserORM


class DepartmentORM(BaseORM):
    __tablename__ = "ums_department"
    id = sqa.Column(sqa.Integer, primary_key=True, comment="部门 ID")
    name = sqa.Column(sqa.String(50), comment="部门名称")
    leader = sqa.Column(sqa.String(50), comment="负责人")
    enable = sqa.Column(sqa.Boolean, comment="状态 (1 开启，0 关闭)", default=True)
    sort = sqa.Column(sqa.Integer, default=0)
    create_at = sqa.Column(sqa.DateTime, comment="创建时间", default=datetime.now)
    update_at = sqa.Column(
        sqa.DateTime, comment="更新时间", default=datetime.now, onupdate=datetime.now
    )

    pid = sqa.Column(sqa.Integer, sqa.ForeignKey("ums_department.id"), default=0)
    parent = relationship(
        "DepartmentORM", back_populates="children", remote_side=[id]
    )  # 自关联
    children = relationship("DepartmentORM", back_populates="parent")


class RoleORM(BaseORM):
    __tablename__ = "ums_role"

    id = sqa.Column(sqa.BIGINT(), primary_key=True, default=snowflake.generate)
    name = sqa.Column(sqa.String(20), nullable=False, comment="角色名称")
    code = sqa.Column(sqa.String(20), nullable=False, comment="角色标识符")
    desc = sqa.Column(sqa.Text)

    rights_ids = sqa.Column(
        sqa.String(512), comment="权限 ids,1,2,5。冗余字段，用户缓存用户权限"
    )

    rights_list = relationship(
        "RightsORM",
        secondary="ums_role_rights",
        backref=backref("role"),
        lazy="dynamic",
    )


class RightsORM(BaseORM):
    __tablename__ = "ums_rights"

    id = sqa.Column(sqa.BIGINT(), primary_key=True, default=snowflake.generate)
    name = sqa.Column(sqa.String(20), nullable=False, comment="权限名称")
    code = sqa.Column(sqa.String(30), comment="权限标识")
    type = sqa.Column(sqa.String(30), comment="权限类型")
    url = sqa.Column(sqa.Text, comment="路径地址")
    icon_sign = sqa.Column(sqa.String(128), comment="图标")
    status = sqa.Column(sqa.Boolean, default=True, comment="是否开启")
    sort = sqa.Column(sqa.Integer, default=0)
    open_type = sqa.Column(sqa.String(128), comment="打开方式")

    pid = sqa.Column(
        sqa.Integer, sqa.ForeignKey("ums_rights.id"), default=0, comment="父类编号"
    )
    parent = relationship(
        "RightsORM", back_populates="children", remote_side=[id]
    )  # 自关联
    children = relationship("RightsORM", back_populates="parent")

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


class AreaORM(BaseORM):
    __tablename__ = "cms_area"

    id = sqa.Column(sqa.BIGINT(), primary_key=True, default=snowflake.generate)
    c_code = sqa.Column(sqa.VARCHAR(255))
    c_name = sqa.Column(sqa.VARCHAR(255))
    cu_code = sqa.Column(sqa.VARCHAR(255))
    cu_name = sqa.Column(sqa.VARCHAR(255))
    p_code = sqa.Column(sqa.VARCHAR(255))
    p_name = sqa.Column(sqa.VARCHAR(255))


class RecycleORM(BaseORM):
    __tablename__ = "cms_recycle"
    id = sqa.Column(sqa.BIGINT(), primary_key=True, default=snowflake.generate)
    table_name = sqa.Column(sqa.VARCHAR(255))
    content = sqa.Column(sqa.Text)
    note = sqa.Column(sqa.Text)
    create_at = sqa.Column(sqa.DATETIME(), default=datetime.now)


class DictsORM(BaseORM):
    __tablename__ = "ums_dicts"
    id = sqa.Column(sqa.Integer, primary_key=True)
    dict_code = sqa.Column(sqa.String(50), comment="字典编码")
    dict_sort = sqa.Column(sqa.Integer, comment="字典排序")
    dict_label = sqa.Column(sqa.String(50), comment="字典标签")
    dict_value = sqa.Column(sqa.String(50), comment="字典键值")
    dict_type = sqa.Column(sqa.String(50), comment="字典类型")
    describe = sqa.Column(sqa.Text)
    is_default = sqa.Column(
        sqa.Boolean, default=False, comment="是否默认（True 是 False 否）"
    )
    create_at = sqa.Column(sqa.DATETIME(), default=datetime.now)


# 中间表定义
t_ums_user_department = Table(
    "ums_user_department",  # 用户 - 部门中间表名称
    Base.metadata,
    sqa.Column("id", sqa.Integer, primary_key=True, autoincrement=True, comment="标识"),
    sqa.Column("user_id", sqa.BigInteger, sqa.ForeignKey("ums_user.id"), index=True),
    sqa.Column(
        "department_id",
        sqa.BigInteger,
        sqa.ForeignKey("ums_department.id"),
        index=True,
    ),
)

t_ums_user_role = Table(
    "ums_user_role",  # 用户 - 角色中间表名称
    Base.metadata,
    sqa.Column("id", sqa.Integer, primary_key=True, autoincrement=True, comment="标识"),
    sqa.Column("user_id", sqa.BigInteger, sqa.ForeignKey("ums_user.id"), index=True),
    sqa.Column("role_id", sqa.BigInteger, sqa.ForeignKey("ums_role.id"), index=True),
)

t_ums_role_rights = Table(
    "ums_role_rights",  # 用户 - 权限中间表名称
    Base.metadata,
    sqa.Column("id", sqa.Integer, primary_key=True, autoincrement=True, comment="标识"),
    sqa.Column(
        "rights",
        sqa.BigInteger,
        sqa.ForeignKey("ums_rights.id"),
        nullable=False,
        index=True,
    ),
    sqa.Column(
        "role_id",
        sqa.BigInteger,
        sqa.ForeignKey("ums_role.id"),
        nullable=False,
        index=True,
    ),
)

# 为了兼容性，创建别名
RolePermissionORM = t_ums_role_rights
