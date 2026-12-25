"""原生 SQL 执行工具：统一执行查询/写入，并打印 SQL 日志"""

import logging
from typing import Any

from tortoise import connections

logger = logging.getLogger("app.sql")


def _log_sql(sql: str, params: list[Any] | None = None) -> None:
    """把多行 SQL 合并成一行并打印，方便在控制台直接看"""
    one_line = " ".join(sql.split())
    logger.info("[SQL] %s | params=%s", one_line, params if params else [])


def get_connection():
    """返回 .env 里 DATABASE_URL 对应的默认 MySQL 连接"""
    return connections.get("default")


async def fetch_all(sql: str, params: list[Any] | None = None) -> list[dict]:
    """执行 SELECT，返回 list[dict]；没有数据时返回空列表"""
    _log_sql(sql, params)
    return await get_connection().execute_query_dict(sql, params)


async def fetch_one(sql: str, params: list[Any] | None = None) -> dict | None:
    """执行 SELECT，只取第一行；没有数据时返回 None"""
    rows = await fetch_all(sql, params)
    return rows[0] if rows else None


async def execute(sql: str, params: list[Any] | None = None) -> int:
    """执行 INSERT / UPDATE / DELETE，返回受影响行数"""
    _log_sql(sql, params)
    rowcount, _ = await get_connection().execute_query(sql, params)
    logger.info("[SQL] 影响行数=%s", rowcount)
    return rowcount
