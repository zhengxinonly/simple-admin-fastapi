"""
FastAPI 数据初始化脚本

用法:
    python init_script.py            # 创建所有表并初始化完整数据
    python init_script.py --drop     # 删除所有表后重新创建并初始化数据
"""

import sys
from sqlalchemy import select
from apps.core.extensions.db import Base, engine, SessionLocal
from apps.system.orms import DepartmentORM, RightsORM, RoleORM, UserORM

# 权限数据
RIGHTS_DATA = [
    {
        "id": 100,
        "name": "系统管理",
        "code": "ums:rights",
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
        "code": "ums:rights:list",
        "type": "path",
        "url": "/system/rights",
        "icon_sign": "material-symbols-light:person-search-outline-rounded",
        "status": True,
        "sort": 3,
        "open_type": "",
        "pid": 100,
    },
    {
        "id": 102,
        "name": "新增权限",
        "code": "ums:rights:create",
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
        "code": "ums:rights:update",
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
        "code": "ums:rights:read",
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
        "code": "ums:rights:delete",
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
        "code": "ums:role",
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
        "code": "ums:role:create",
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
        "code": "ums:role:read",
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
        "code": "ums:role:update",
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
        "code": "ums:role:delete",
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
        "code": "ums:department",
        "type": "path",
        "url": "/system/department",
        "icon_sign": "material-symbols-light:school-outline-rounded",
        "status": True,
        "sort": 4,
        "open_type": "",
        "pid": 100,
    },
    {
        "id": 112,
        "name": "新建部门",
        "code": "ums:department:create",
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
        "code": "ums:department:update",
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
        "code": "ums:department:delete",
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
        "code": "ums:department:read",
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
        "code": "ums:user",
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
        "code": "ums:user:create",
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
        "code": "ums:user:update",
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
        "code": "ums:user:read",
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
        "code": "ums:user:delete",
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
        "code": "ums:rights:dicts",
        "type": "path",
        "url": "/system/dict",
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
        "desc": "拥有所有权限",
        "rights_ids": "100:101:102:103:104:105:106:107:108:109:110:111:112:113:114:115:116:117:118:119:120:121",
    },
    {
        "id": 2,
        "name": "普通管理员",
        "code": "admin",
        "desc": "拥有部分管理权限",
        "rights_ids": "106:107:108:109:110:111:112:113:114:115:116:117:118:119:120",
    },
    {
        "id": 3,
        "name": "普通用户",
        "code": "user",
        "desc": "基础用户权限",
        "rights_ids": "111:112:113:114:115:116:117:118:119:120",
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
        "name": "济南分公司",
        "leader": "就眠仪式",
        "enable": True,
        "sort": 0,
        "pid": 1,
    },
    {
        "id": 3,
        "name": "唐山分公司",
        "leader": "mkg",
        "enable": True,
        "sort": 0,
        "pid": 1,
    },
    {
        "id": 4,
        "name": "济南分公司 - 开发部",
        "leader": "就眠仪式",
        "enable": True,
        "sort": 0,
        "pid": 2,
    },
    {
        "id": 5,
        "name": "唐山分公司 - 测试部",
        "leader": "mkg",
        "enable": True,
        "sort": 0,
        "pid": 3,
    },
    {
        "id": 6,
        "name": "长沙分公司",
        "leader": "正心全栈编程",
        "enable": True,
        "sort": 0,
        "pid": 1,
    },
    {
        "id": 7,
        "name": "长沙分公司-VIP 服务中心",
        "leader": "正心全栈编程",
        "enable": True,
        "sort": 0,
        "pid": 6,
    },
    {
        "id": 8,
        "name": "长沙分公司 - 招生中心",
        "leader": "正心全栈编程",
        "enable": True,
        "sort": 0,
        "pid": 6,
    },
    {
        "id": 9,
        "name": "长沙分公司 - 运营中心",
        "leader": "正心全栈编程",
        "enable": True,
        "sort": 0,
        "pid": 6,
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
        "department_id": 1,
        "role_ids": "1",
    },
    {
        "id": 2,
        "username": "超级管理员",
        "password": "123456",
        "mobile": "15543526531",
        "email": "8540854@qq.com",
        "avatar": "",
        "enable": True,
        "department_id": 1,
        "role_ids": "1:2",
    },
]


def create_tables():
    """创建所有数据库表"""
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("[OK] 数据库表创建成功")


def drop_tables():
    """删除所有数据库表"""
    print("正在删除所有数据库表...")
    Base.metadata.drop_all(bind=engine)
    print("[OK] 数据库表删除成功")


def dict_to_orm(data: dict, orm_obj):
    """将字典数据设置到 ORM 对象"""
    for key, value in data.items():
        if key == "password":
            # 密码字段特殊处理，会自动加密
            orm_obj.password = value
        elif key not in ["role_ids", "rights_ids", "department_id"]:
            # 跳过关联字段
            setattr(orm_obj, key, value if value != "" else None)


def init_rights_data(db: SessionLocal):
    """初始化权限数据"""
    print("正在初始化权限数据...")
    for data in RIGHTS_DATA:
        # 检查是否已存在
        existing = db.execute(
            select(RightsORM).where(RightsORM.id == data["id"])
        ).scalar()
        if existing:
            continue

        rights = RightsORM()
        dict_to_orm(data, rights)
        db.add(rights)

    db.commit()
    print(f"[OK] 权限数据初始化完成，共 {len(RIGHTS_DATA)} 条")


def init_role_data(db: SessionLocal):
    """初始化角色数据"""
    print("正在初始化角色数据...")
    for data in ROLE_DATA:
        # 检查是否已存在
        existing = db.execute(select(RoleORM).where(RoleORM.id == data["id"])).scalar()
        if existing:
            continue

        role = RoleORM()
        dict_to_orm(data, role)
        db.add(role)
        db.flush()

        # 设置角色权限关联
        rights_ids = [int(rid) for rid in data["rights_ids"].split(":")]
        rights_list = (
            db.execute(select(RightsORM).where(RightsORM.id.in_(rights_ids)))
            .scalars()
            .all()
        )

        for rights in rights_list:
            role.rights_list.append(rights)

    db.commit()
    print(f"[OK] 角色数据初始化完成，共 {len(ROLE_DATA)} 条")


def init_department_data(db: SessionLocal):
    """初始化部门数据"""
    print("正在初始化部门数据...")
    for data in DEPARTMENT_DATA:
        # 检查是否已存在
        existing = db.execute(
            select(DepartmentORM).where(DepartmentORM.id == data["id"])
        ).scalar()
        if existing:
            continue

        department = DepartmentORM()
        dict_to_orm(data, department)
        db.add(department)

    db.commit()
    print(f"[OK] 部门数据初始化完成，共 {len(DEPARTMENT_DATA)} 条")


def init_user_data(db: SessionLocal):
    """初始化用户数据"""
    print("正在初始化用户数据...")
    for data in USER_DATA:
        # 检查是否已存在
        existing = db.execute(
            select(UserORM).where(UserORM.mobile == data["mobile"])
        ).scalar()
        if existing:
            print(f"[WARN] 用户 {data['mobile']} 已存在，跳过")
            continue

        user = UserORM()
        dict_to_orm(data, user)
        db.add(user)
        db.flush()

        # 设置用户角色关联
        role_ids = [int(rid) for rid in data["role_ids"].split(":")]
        role_list = (
            db.execute(select(RoleORM).where(RoleORM.id.in_(role_ids))).scalars().all()
        )

        for role in role_list:
            user.role_list.append(role)

        # 设置用户部门关联（如果有）
        if "department_id" in data and data["department_id"]:
            department = db.execute(
                select(DepartmentORM).where(DepartmentORM.id == data["department_id"])
            ).scalar()
            if department:
                user.department_list.append(department)

    db.commit()
    print(f"[OK] 用户数据初始化完成，共 {len(USER_DATA)} 条")


def init_db():
    """主函数"""
    print("=" * 60)
    print("FastAPI 数据库完整初始化脚本")
    print("=" * 60)

    # 检查是否需要删除表
    if "--drop" in sys.argv:
        confirm = input("[WARN] 警告: 这将删除所有数据库表和数据！确认继续？(yes/no): ")
        if confirm.lower() != "yes":
            print("操作已取消")
            return
        drop_tables()

    # 创建表
    create_tables()

    # 初始化数据
    db = SessionLocal()
    try:
        print("\n开始初始化数据...")
        print("-" * 60)

        # 1. 初始化权限数据
        init_rights_data(db)

        # 2. 初始化角色数据（包含角色-权限关联）
        init_role_data(db)

        # 3. 初始化部门数据
        init_department_data(db)

        # 4. 初始化用户数据（包含用户-角色、用户-部门关联）
        init_user_data(db)

        print("-" * 60)
        print("\n[OK] 数据库初始化完成！")
        print("\n测试账号:")
        print("  1. 超级管理员")
        print("     - 手机号: 18675867241")
        print("     - 密码: 123456")
        print("  2. 管理员")
        print("     - 手机号: 15543526531")
        print("     - 密码: 123456")
        print("=" * 60)

    except Exception as e:
        db.rollback()
        print(f"[ERROR] 初始化失败: {e}")
        import traceback

        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
