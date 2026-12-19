"""首次启动时写入管理员与演示客户数据（幂等）。

【数据访问方式】
这里不再使用 ORM 的 create / bulk_create / count，
全部改成原生 INSERT / SELECT SQL。
"""

import logging
import uuid

from app.core.config import settings
from app.core.security import hash_password
from app.db.query import execute, fetch_one

logger = logging.getLogger("app.seed")

# 空库首次启动时写入的演示客户；改这里只影响新库
# 字段：客户编号、姓名、客户经理、风险评级、AUM（元）、持有产品
SAMPLE_CLIENTS: list[dict] = [
    {
        "client_no": "C20260001", "name": "张建国", "gender": "男", "phone": "13800001001",
        "manager": "陈静", "risk_level": "稳健型", "aum": 1_280_000,
        "products": "稳健理财A,债券基金", "status": "正常",
    },
    {
        "client_no": "C20260002", "name": "李婉清", "gender": "女", "phone": "13800001002",
        "manager": "王磊", "risk_level": "进取型", "aum": 10_650_000,
        "products": "混合基金,股票型基金,私募股权", "status": "正常",
    },
    {
        "client_no": "C20260003", "name": "王海涛", "gender": "男", "phone": "13800001003",
        "manager": "赵敏", "risk_level": "平衡型", "aum": 860_000,
        "products": "平衡配置基金,黄金积存", "status": "正常",
    },
    {
        "client_no": "C20260004", "name": "陈雅琴", "gender": "女", "phone": "13800001004",
        "manager": "陈静", "risk_level": "保守型", "aum": 420_000,
        "products": "国债,货币基金", "status": "正常",
    },
    {
        "client_no": "C20260005", "name": "刘志强", "gender": "男", "phone": "13800001005",
        "manager": "周航", "risk_level": "成长型", "aum": 2_150_000,
        "products": "成长精选基金,可转债", "status": "正常",
    },
    {
        "client_no": "C20260006", "name": "赵雪莉", "gender": "女", "phone": "13800001006",
        "manager": "王磊", "risk_level": "稳健型", "aum": 760_000,
        "products": "稳健理财B,债券基金", "status": "待跟进",
    },
    {
        "client_no": "C20260007", "name": "孙国栋", "gender": "男", "phone": "13800001007",
        "manager": "赵敏", "risk_level": "进取型", "aum": 12_580_000,
        "products": "私募股权,海外基金,股票型基金", "status": "正常",
    },
    {
        "client_no": "C20260008", "name": "周敏", "gender": "女", "phone": "13800001008",
        "manager": "周航", "risk_level": "平衡型", "aum": 980_000,
        "products": "平衡配置基金,保险理财", "status": "正常",
    },
]


async def seed_initial_data() -> None:
    # 幂等：管理员已存在就不重复建；客户表非空就不再插入演示数据
    # SQL：SELECT id FROM user_password WHERE user_name = %s LIMIT 1
    admin = await fetch_one(
        "SELECT id FROM user_password WHERE user_name = %s LIMIT 1",
        [settings.DEFAULT_ADMIN_USERNAME],
    )
    # 默认管理员不存在时才创建
    if admin is None:
        # SQL：INSERT INTO user_password
        #      (id, user_name, user_password, create_time, creater, modify_time, modify_persom)
        #      VALUES (%s, %s, %s, NOW(6), %s, NOW(6), %s)
        await execute(
            "INSERT INTO user_password "
            "(id, user_name, user_password, create_time, creater, modify_time, modify_persom) "
            "VALUES (%s, %s, %s, NOW(6), %s, NOW(6), %s)",
            [
                uuid.uuid4().hex,
                settings.DEFAULT_ADMIN_USERNAME,
                hash_password(settings.DEFAULT_ADMIN_PASSWORD),
                "system",
                "system",
            ],
        )
        logger.info("已创建默认管理员：%s", settings.DEFAULT_ADMIN_USERNAME)

    # SQL：SELECT COUNT(*) AS total FROM client
    count_row = await fetch_one("SELECT COUNT(*) AS total FROM client")
    total = int(count_row["total"] or 0) if count_row else 0

    # 只有 client 表为空才写入演示客户
    if total == 0:
        # 一条一条 INSERT，8 条演示数据足够用。
        # SQL：INSERT INTO client
        #      (client_no, name, gender, phone, manager, risk_level, aum, products, status, created_at, updated_at)
        #      VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))
        for item in SAMPLE_CLIENTS:
            await execute(
                "INSERT INTO client "
                "(client_no, name, gender, phone, manager, risk_level, aum, products, status, created_at, updated_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
                [
                    item["client_no"],
                    item["name"],
                    item["gender"],
                    item["phone"],
                    item["manager"],
                    item["risk_level"],
                    item["aum"],
                    item["products"],
                    item["status"],
                ],
            )
        logger.info("已写入 %d 条演示客户数据", len(SAMPLE_CLIENTS))
