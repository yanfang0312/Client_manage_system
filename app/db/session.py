"""数据库初始化与关闭"""

import logging
import warnings

from tortoise import Tortoise, connections

from app.core.config import settings
from app.db.query import execute
from app.db.schema import CREATE_TABLE_STATEMENTS

logger = logging.getLogger("app.db")

# Tortoise 连接配置
TORTOISE_ORM: dict = {
    "connections": {"default": settings.DATABASE_URL},
    "apps": {
        "models": {
            "models": ["app.models"],
            "default_connection": "default",
        }
    },
    "use_tz": True,
    "timezone": "Asia/Shanghai",
}


async def init_db() -> None:
    """建立连接、执行原生建表 DDL，并在空库时写入演示数据"""
    # FastAPI 请求可能运行在不同任务中，Tortoise 1.x 需开启全局回退
    await Tortoise.init(config=TORTOISE_ORM, _enable_global_fallback=True)

    # 忽略 MySQL “表已存在”的 warning
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Table '.*' already exists")
        for statement in CREATE_TABLE_STATEMENTS:
            await execute(statement)

    logger.info("数据库已连接：%s", settings.DATABASE_URL)

    from app.db.seed import seed_initial_data

    await seed_initial_data()


async def close_db() -> None:
    await connections.close_all()
