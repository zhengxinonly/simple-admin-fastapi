"""
数据库初始化脚本

用法:
    python init_db.py            # 创建所有表并初始化数据
    python init_db.py --drop     # 删除所有表后重新创建并初始化数据
"""

import sys
import pathlib
sys.path.append(str(pathlib.Path(__file__).parent.parent))

from sqlalchemy import select
from apps.core.extensions.db import Base, engine, SessionLocal
from apps.system.orms import UserORM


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


def init_user_data():
    """初始化用户数据"""
    db = SessionLocal()
    try:
        # 检查用户是否已经存在
        existing_user = db.execute(
            select(UserORM).where(UserORM.mobile == "18675867241")
        ).scalar()

        if existing_user:
            print("[WARN] 用户 18675867241 已存在，跳过创建")
            return

        # 创建初始用户
        user = UserORM()
        user.mobile = "18675867241"
        user.username = "admin"
        user.password = "123456"  # 会自动加密
        user.email = "admin@example.com"
        user.enable = True

        db.add(user)
        db.commit()

        print("[OK] 初始用户创建成功")
        print(f"  - 手机号: {user.mobile}")
        print(f"  - 用户名: {user.username}")
        print(f"  - 密码: 123456")
        print(f"  - 状态: {'启用' if user.enable else '禁用'}")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] 初始化用户数据失败: {e}")
        raise
    finally:
        db.close()


def main():
    """主函数"""
    print("=" * 50)
    print("数据库初始化脚本")
    print("=" * 50)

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
    print("\n开始初始化数据...")
    init_user_data()

    print("\n" + "=" * 50)
    print("[OK] 数据库初始化完成！")
    print("=" * 50)


if __name__ == "__main__":
    main()
