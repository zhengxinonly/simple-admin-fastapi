from __future__ import annotations

from datetime import datetime

import sqlalchemy as sqa
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.core.database import BaseORM
from apps.core.utils import snowflake


class User(BaseORM):
    __tablename__ = "ums_users"

    id: Mapped[int] = mapped_column(
        sqa.Integer,
        primary_key=True,
        default=snowflake.generate,
        comment="用户 ID",
    )
    username: Mapped[str] = mapped_column(
        sqa.String(128), nullable=False, comment="登录名"
    )
    password_hash: Mapped[str] = mapped_column(
        sqa.String(255), nullable=False, comment="登录密码"
    )
    mobile: Mapped[str] = mapped_column(sqa.String(32), nullable=False, comment="手机")
    email: Mapped[str | None] = mapped_column(sqa.String(64), comment="邮箱")
    avatar: Mapped[str | None] = mapped_column(sqa.Text, comment="头像地址")

    enable: Mapped[bool] = mapped_column(
        sqa.Boolean, default=False, comment="是否启用"
    )
    create_at: Mapped[datetime] = mapped_column(
        sqa.DateTime, nullable=False, comment="创建时间", default=datetime.now
    )

    departments: Mapped[list["Department"]] = relationship(
        "Department",
        secondary="ums_user_departments",
        back_populates="users",
    )

    roles: Mapped[list["Role"]] = relationship(
        "Role",
        secondary="ums_user_roles",
        back_populates="users",
    )
