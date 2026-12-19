"""数据库初始化与关闭。"""

import logging
import warnings

from tortoise import Tortoise, connections

from app.core.config import settings
from app.db.query import execute
from app.db.schema import CREATE_TABLE_STATEMENTS

logger = logging.getLogger("app.db")

# Tortoise 连接配置：数据库地址、模型位置、时区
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
    """建立连接、执行原生建表 DDL，并在空库时写入演示数据。"""
    # 等价操作：使用 .env 里的 DATABASE_URL 连接 MySQL
    # FastAPI 的 lifespan 与请求处理可能运行在不同任务中，
    # Tortoise 1.x 需要开启 global fallback 才能跨任务访问同一上下文。
    # 建立 MySQL 连接，并注册 app.models 里的模型
    await Tortoise.init(config=TORTOISE_ORM, _enable_global_fallback=True)

    # 建表也改为原生 SQL：CREATE TABLE IF NOT EXISTS ...
    # MySQL 对“表已存在”会给 warning，这里只过滤这条提示，不影响执行。
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Table '.*' already exists")
        for statement in CREATE_TABLE_STATEMENTS:
            await execute(statement)

    logger.info("数据库已连接：%s", settings.DATABASE_URL)

    # 延迟导入，避免模型注册前被引用
    from app.db.seed import seed_initial_data

    # 原生 SELECT / INSERT：查管理员/客户数据，空库时写入
    await seed_initial_data()


async def close_db() -> None:
    # 等价操作：关闭所有 MySQL 连接
    await connections.close_all()
