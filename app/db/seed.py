"""首次启动时写入管理员与演示客户数据（幂等）。"""

import logging
import uuid

from app.core.config import settings
from app.core.security import hash_password
from app.models.client import Client
from app.models.user import User

logger = logging.getLogger("app.seed")

# 演示客户：客户编号、姓名、客户经理、风险评级、AUM（元）、持有产品
SAMPLE_CLIENTS: list[dict] = [
    {
        "client_no": "C20260001", "name": "张建国", "gender": "男", "phone": "13800001001",
        "manager": "陈静", "risk_level": "稳健型", "aum": 1_280_000,
        "products": "稳健理财A,债券基金", "status": "正常",
    },
    {
        "client_no": "C20260002", "name": "李婉清", "gender": "女", "phone": "13800001002",
        "manager": "王磊", "risk_level": "进取型", "aum": 3_650_000,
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
        "manager": "赵敏", "risk_level": "进取型", "aum": 5_820_000,
        "products": "私募股权,海外基金,股票型基金", "status": "正常",
    },
    {
        "client_no": "C20260008", "name": "周敏", "gender": "女", "phone": "13800001008",
        "manager": "周航", "risk_level": "平衡型", "aum": 980_000,
        "products": "平衡配置基金,保险理财", "status": "正常",
    },
]


async def seed_initial_data() -> None:
    admin = await User.get_or_none(user_name=settings.DEFAULT_ADMIN_USERNAME)
    if admin is None:
        await User.create(
            id=uuid.uuid4().hex,
            user_name=settings.DEFAULT_ADMIN_USERNAME,
            user_password=hash_password(settings.DEFAULT_ADMIN_PASSWORD),
            creater="system",
            modify_persom="system",
        )
        logger.info("已创建默认管理员：%s", settings.DEFAULT_ADMIN_USERNAME)

    if await Client.all().count() == 0:
        await Client.bulk_create([Client(**item) for item in SAMPLE_CLIENTS])
        logger.info("已写入 %d 条演示客户数据", len(SAMPLE_CLIENTS))
