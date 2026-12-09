"""数据库初始化与关闭。"""

import logging
import warnings

from tortoise import Tortoise, connections

from app.core.config import settings

logger = logging.getLogger("app.db")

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
    """建立连接、同步表结构，并在空库时写入演示数据。"""
    # FastAPI 的 lifespan 与请求处理可能运行在不同任务中，
    # Tortoise 1.x 需要开启 global fallback 才能跨任务访问同一上下文。
    await Tortoise.init(config=TORTOISE_ORM, _enable_global_fallback=True)
    # MySQL 下 safe=True 仍会返回 "Table already exists" 警告，这里只过滤该提示
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Table '.*' already exists")
        await Tortoise.generate_schemas(safe=True)
    logger.info("数据库已连接：%s", settings.DATABASE_URL)

    # 延迟导入，避免模型注册前被引用
    from app.db.seed import seed_initial_data

    await seed_initial_data()


async def close_db() -> None:
    await connections.close_all()
