"""
数据库种子数据脚本

用法:
    uv run python scripts/seed_data.py
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from apps.core.database import SessionLocal
from apps.core.logging import configure_logging, get_logger
from scripts.bootstrap_db import (
    clean_legacy_seed_data,
    init_department_data,
    init_permission_data,
    init_role_data,
    init_user_data,
)

configure_logging()
logger = get_logger(__name__)


def seed_data() -> None:
    db = SessionLocal()
    try:
        logger.info("=" * 60)
        logger.info("FastAPI 数据库种子脚本")
        logger.info("=" * 60)
        logger.info("开始初始化数据...")

        init_permission_data(db)
        init_role_data(db)
        init_department_data(db)
        init_user_data(db)
        clean_legacy_seed_data(db)

        logger.success("种子数据初始化完成")
        logger.info("测试账号: 18675867241 / 123456")
        logger.info("=" * 60)
    except Exception:
        db.rollback()
        logger.exception("种子数据初始化失败")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
