"""
FastAPI 数据初始化脚本

用法:
    uv run python scripts/bootstrap_db.py            # 迁移到最新并初始化完整数据
    uv run python scripts/bootstrap_db.py --drop     # 重置后迁移并初始化完整数据
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from alembic import command
from alembic.config import Config
from sqlalchemy import select

from apps.core.database import SessionLocal
from apps.core.logging import configure_logging, get_logger
from apps.core.security import hash_password
from apps.system.models import Department, Permission, Role, User

configure_logging()
logger = get_logger(__name__)

# 权限数据
PERMISSION_DATA = [
    {
        "id": 100,
        "name": "系统管理",
        "code": "ums:system",
        "type": "menu",
        "url": "/system",
        "icon_sign": "material-symbols-light:brightness-5-outline-rounded",
        "status": True,
        "sort": 2,
        "open_type": "",
        "pid": 0,
    },
    {
        "id": 101,
        "name": "权限管理",
        "code": "ums:permissions",
        "type": "path",
        "url": "/system/permissions",
        "icon_sign": "material-symbols-light:person-search-outline-rounded",
        "status": True,
        "sort": 3,
        "open_type": "",
        "pid": 100,
    },
    {
        "id": 102,
        "name": "新增权限",
        "code": "ums:permissions:create",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 101,
    },
    {
        "id": 103,
        "name": "修改权限",
        "code": "ums:permissions:update",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 101,
    },
    {
        "id": 104,
        "name": "获取权限",
        "code": "ums:permissions:read",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 101,
    },
    {
        "id": 105,
        "name": "删除权限",
        "code": "ums:permissions:delete",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 101,
    },
    {
        "id": 106,
        "name": "角色管理",
        "code": "ums:roles",
        "type": "path",
        "url": "/system/role",
        "icon_sign": "material-symbols-light:deployed-code-account-outline-sharp",
        "status": True,
        "sort": 2,
        "open_type": "",
        "pid": 100,
    },
    {
        "id": 107,
        "name": "新增角色",
        "code": "ums:roles:create",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 106,
    },
    {
        "id": 108,
        "name": "查询角色",
        "code": "ums:roles:read",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 106,
    },
    {
        "id": 109,
        "name": "修改角色",
        "code": "ums:roles:update",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 106,
    },
    {
        "id": 110,
        "name": "删除角色",
        "code": "ums:roles:delete",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 106,
    },
    {
        "id": 111,
        "name": "部门管理",
        "code": "ums:departments",
        "type": "path",
        "url": "/system/departments",
        "icon_sign": "material-symbols-light:school-outline-rounded",
        "status": True,
        "sort": 4,
        "open_type": "",
        "pid": 100,
    },
    {
        "id": 112,
        "name": "新建部门",
        "code": "ums:departments:create",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 111,
    },
    {
        "id": 113,
        "name": "修改部门",
        "code": "ums:departments:update",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 111,
    },
    {
        "id": 114,
        "name": "删除部门",
        "code": "ums:departments:delete",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 111,
    },
    {
        "id": 115,
        "name": "查询部门",
        "code": "ums:departments:read",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 111,
    },
    {
        "id": 116,
        "name": "用户管理",
        "code": "ums:users",
        "type": "path",
        "url": "/system/user",
        "icon_sign": "material-symbols-light:person-2-outline-rounded",
        "status": True,
        "sort": 1,
        "open_type": "",
        "pid": 100,
    },
    {
        "id": 117,
        "name": "新增用户",
        "code": "ums:users:create",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 1,
        "open_type": "",
        "pid": 116,
    },
    {
        "id": 118,
        "name": "修改用户",
        "code": "ums:users:update",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 116,
    },
    {
        "id": 119,
        "name": "查询用户",
        "code": "ums:users:read",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 116,
    },
    {
        "id": 120,
        "name": "删除用户",
        "code": "ums:users:delete",
        "type": "auth",
        "url": "",
        "icon_sign": "",
        "status": True,
        "sort": 0,
        "open_type": "",
        "pid": 116,
    },
    {
        "id": 121,
        "name": "字典管理",
        "code": "ums:permissions:dicts",
        "type": "path",
        "url": "/system/dicts",
        "icon_sign": "material-symbols-light:dictionary-outline-rounded",
        "status": True,
        "sort": 5,
        "open_type": "",
        "pid": 100,
    },
]

# 角色数据
ROLE_DATA = [
    {
        "id": 1,
        "name": "超级管理员",
        "code": "super_admin",
        "desc": "",
        "permission_ids": (
            "100:101:102:103:104:105:106:107:109:108:110:"
            "111:112:113:114:115:116:117:118:119:120:121"
        ),
    },
    {
        "id": 2,
        "name": "普通管理员",
        "code": "admin",
        "desc": "",
        "permission_ids": "106:107:109:108:110:111:112:113:114:115:116:117:118:119:120",
    },
    {
        "id": 3,
        "name": "普通用户",
        "code": "user",
        "desc": "",
        "permission_ids": "111:112:113:114:115:116:117:118:119:120",
    },
]

# 部门数据
DEPARTMENT_DATA = [
    {
        "id": 1,
        "name": "集团总部",
        "leader": "集团负责人",
        "enable": True,
        "sort": 0,
        "pid": 0,
    },
    {
        "id": 2,
        "name": "长沙分公司",
        "leader": "正心全栈编程",
        "enable": True,
        "sort": 0,
        "pid": 1,
    },
]

# 用户数据
USER_DATA = [
    {
        "id": 1,
        "username": "正心全栈编程",
        "password": "123456",
        "mobile": "18675867241",
        "email": "pyxxponly@gmail.com",
        "avatar": "",
        "enable": True,
        "department_ids": [1],
        "role_ids": [1],
    },
]

LEGACY_SEED_USER_MOBILES = {"15543526531"}
LEGACY_SEED_DEPARTMENT_IDS = {3, 4, 5, 6, 7, 8, 9}

def get_alembic_config() -> Config:
    return Config(str(ROOT_DIR / "alembic.ini"))


def upgrade_schema() -> None:
    logger.info("正在执行数据库迁移...")
    command.upgrade(get_alembic_config(), "head")
    logger.success("数据库迁移完成")


def reset_schema() -> None:
    logger.warning("正在重置数据库版本...")
    command.downgrade(get_alembic_config(), "base")
    logger.success("数据库已降级到 base")


def parse_ids(value) -> list[int]:
    if not value:
        return []
    if isinstance(value, str):
        return [int(item) for item in value.split(":") if item]
    return [int(item) for item in value]


def dict_to_orm(data: dict, orm_obj):
    """将字典数据设置到 ORM 对象"""
    for key, value in data.items():
        if key == "password":
            orm_obj.password_hash = hash_password(value)
        elif key not in [
            "role_ids",
            "permission_ids",
            "department_id",
            "department_ids",
        ]:
            # 跳过关联字段
            setattr(orm_obj, key, value if value != "" else None)


def init_permission_data(db: SessionLocal):
    """初始化权限数据"""
    logger.info("正在初始化权限数据...")
    for data in PERMISSION_DATA:
        existing = db.execute(
            select(Permission).where(Permission.id == data["id"])
        ).scalar()

        permission = existing or Permission()
        dict_to_orm(data, permission)
        if existing is None:
            db.add(permission)

    db.commit()
    logger.success(f"权限数据初始化完成，共 {len(PERMISSION_DATA)} 条")


def init_role_data(db: SessionLocal):
    """初始化角色数据"""
    logger.info("正在初始化角色数据...")
    for data in ROLE_DATA:
        existing = db.execute(select(Role).where(Role.id == data["id"])).scalar()

        role = existing or Role()
        dict_to_orm(data, role)
        if existing is None:
            db.add(role)
        db.flush()

        # 设置角色权限关联
        permission_ids = parse_ids(data["permission_ids"])
        permission_list = (
            db.execute(select(Permission).where(Permission.id.in_(permission_ids)))
            .scalars()
            .all()
        )

        role.permissions = permission_list

    db.commit()
    logger.success(f"角色数据初始化完成，共 {len(ROLE_DATA)} 条")


def init_department_data(db: SessionLocal):
    """初始化部门数据"""
    logger.info("正在初始化部门数据...")
    for data in DEPARTMENT_DATA:
        existing = db.execute(
            select(Department).where(Department.id == data["id"])
        ).scalar()

        department = existing or Department()
        dict_to_orm(data, department)
        if existing is None:
            db.add(department)

    db.commit()
    logger.success(f"部门数据初始化完成，共 {len(DEPARTMENT_DATA)} 条")


def init_user_data(db: SessionLocal):
    """初始化用户数据"""
    logger.info("正在初始化用户数据...")
    for data in USER_DATA:
        existing = db.execute(
            select(User).where(User.mobile == data["mobile"])
        ).scalar()

        user = existing or User()
        dict_to_orm(data, user)
        if existing is None:
            db.add(user)
        db.flush()

        # 设置用户角色关联
        role_ids = parse_ids(data["role_ids"])
        roles = (
            db.execute(select(Role).where(Role.id.in_(role_ids))).scalars().all()
        )

        user.roles = roles

        # 设置用户部门关联（如果有）
        department_ids = parse_ids(data.get("department_ids"))
        if "department_id" in data and data["department_id"]:
            department_ids.append(int(data["department_id"]))

        if department_ids:
            departments = (
                db.execute(select(Department).where(Department.id.in_(department_ids)))
                .scalars()
                .all()
            )
            user.departments = departments

    db.commit()
    logger.success(f"用户数据初始化完成，共 {len(USER_DATA)} 条")


def clean_legacy_seed_data(db: SessionLocal):
    """清理旧版初始化脚本遗留的演示数据。"""
    for mobile in LEGACY_SEED_USER_MOBILES:
        user = db.execute(select(User).where(User.mobile == mobile)).scalar()
        if user:
            user.roles = []
            user.departments = []
            db.delete(user)

    for department_id in sorted(LEGACY_SEED_DEPARTMENT_IDS, reverse=True):
        department = db.execute(
            select(Department).where(Department.id == department_id)
        ).scalar()
        if department:
            department.users = []
            db.delete(department)

    db.commit()


def bootstrap_db():
    """执行迁移并初始化种子数据。"""
    logger.info("=" * 60)
    logger.info("FastAPI 数据库初始化兼容脚本")
    logger.info("=" * 60)

    if "--drop" in sys.argv:
        confirm = input("[WARN] 警告: 这将删除所有数据库表和数据！确认继续？(yes/no): ")
        if confirm.lower() != "yes":
            logger.warning("操作已取消")
            return
        reset_schema()

    upgrade_schema()

    db = SessionLocal()
    try:
        logger.info("开始初始化数据...")

        # 1. 初始化权限数据
        init_permission_data(db)

        # 2. 初始化角色数据（包含角色-权限关联）
        init_role_data(db)

        # 3. 初始化部门数据
        init_department_data(db)

        # 4. 初始化用户数据（包含用户-角色、用户-部门关联）
        init_user_data(db)

        # 5. 清理旧版演示种子数据
        clean_legacy_seed_data(db)

        logger.success("数据库初始化完成")
        logger.info("测试账号: 18675867241 / 123456")
        logger.info("=" * 60)

    except Exception as e:
        db.rollback()
        import traceback

        logger.exception(f"初始化失败: {e}")
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    bootstrap_db()
