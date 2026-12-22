"""原生 SQL 执行工具。

项目约定：业务代码不再使用 Tortoise ORM 的查询 API（如 Client.all()、
User.get_or_none()），所有 SELECT / INSERT / UPDATE / DELETE 都写原生 SQL。
这里只负责“拿连接、执行 SQL、把结果转成 dict”，避免每个文件重复写。

说明：Tortoise 只负责建立 MySQL 连接；建表由 app/db/schema.py 的原生 DDL 完成，
业务读写已经全部改为原生 SQL。

所有 SQL 都会通过 app.sql 日志打印到控制台，格式：
    [SQL] SELECT * FROM client WHERE id = %s | params=[1]
"""

import logging
from typing import Any

from tortoise import connections

logger = logging.getLogger("app.sql")


def _log_sql(sql: str, params: list[Any] | None = None) -> None:
    """把多行 SQL 合并成一行并打印，方便在控制台直接看。"""
    one_line = " ".join(sql.split())
    logger.info("[SQL] %s | params=%s", one_line, params if params else [])


def get_connection():
    """返回 .env 里 DATABASE_URL 对应的默认 MySQL 连接。"""
    # Tortoise 启动时已建立连接池，这里只取默认连接
    return connections.get("default")


async def fetch_all(sql: str, params: list[Any] | None = None) -> list[dict]:
    """执行 SELECT，返回 list[dict]；没有数据时返回空列表。"""
    _log_sql(sql, params)
    # execute_query_dict 会把每一行转成 {列名: 值}
    return await get_connection().execute_query_dict(sql, params)


async def fetch_one(sql: str, params: list[Any] | None = None) -> dict | None:
    """执行 SELECT，只取第一行；没有数据时返回 None。"""
    # 内部会调用 fetch_all，所以 SQL 只打印一次
    rows = await fetch_all(sql, params)  # 先查所有行，再取第一行
    return rows[0] if rows else None


async def execute(sql: str, params: list[Any] | None = None) -> int:
    """执行 INSERT / UPDATE / DELETE，返回受影响行数。"""
    _log_sql(sql, params)
    # execute_query 返回 (受影响行数, 查询结果)，写入只需要前者
    rowcount, _ = await get_connection().execute_query(sql, params)
    logger.info("[SQL] 影响行数=%s", rowcount)
    return rowcount
