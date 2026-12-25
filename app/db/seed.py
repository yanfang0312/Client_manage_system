"""首次启动时写入管理员与演示客户数据（幂等）"""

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


SAMPLE_PRODUCTS: list[dict] = [{'product_code': 'P20260001',
  'name': '稳健理财A',
  'category': '理财',
  'risk_level': '稳健型',
  'min_amount': 10000,
  'expected_return': 3.2,
  'term': '90天',
  'issuer': '恒信银行理财',
  'status': '在售',
  'description': '低波动稳健型理财产品，适合风险承受能力为稳健型的客户。'},
 {'product_code': 'P20260002',
  'name': '稳健理财B',
  'category': '理财',
  'risk_level': '稳健型',
  'min_amount': 50000,
  'expected_return': 3.5,
  'term': '180天',
  'issuer': '恒信银行理财',
  'status': '在售',
  'description': '中短期封闭式理财产品，收益相对稳定。'},
 {'product_code': 'P20260003',
  'name': '债券基金',
  'category': '基金',
  'risk_level': '稳健型',
  'min_amount': 1000,
  'expected_return': 4.1,
  'term': '无固定期限',
  'issuer': '恒信基金',
  'status': '在售',
  'description': '主要投资于债券资产，适合稳健型客户长期配置。'},
 {'product_code': 'P20260004',
  'name': '货币基金',
  'category': '基金',
  'risk_level': '保守型',
  'min_amount': 100,
  'expected_return': 2.1,
  'term': '无固定期限',
  'issuer': '恒信基金',
  'status': '在售',
  'description': '流动性较好，适合作为客户闲置资金的现金管理工具。'},
 {'product_code': 'P20260005',
  'name': '平衡配置基金',
  'category': '基金',
  'risk_level': '平衡型',
  'min_amount': 1000,
  'expected_return': 5.5,
  'term': '无固定期限',
  'issuer': '恒信基金',
  'status': '在售',
  'description': '股票与债券均衡配置，兼顾收益和波动控制。'},
 {'product_code': 'P20260006',
  'name': '混合基金',
  'category': '基金',
  'risk_level': '平衡型',
  'min_amount': 1000,
  'expected_return': 5.2,
  'term': '无固定期限',
  'issuer': '恒信基金',
  'status': '在售',
  'description': '灵活配置股票、债券和现金类资产。'},
 {'product_code': 'P20260007',
  'name': '成长精选基金',
  'category': '基金',
  'risk_level': '成长型',
  'min_amount': 1000,
  'expected_return': 6.8,
  'term': '无固定期限',
  'issuer': '恒信基金',
  'status': '募集期',
  'description': '聚焦成长行业机会，波动相对较大。'},
 {'product_code': 'P20260008',
  'name': '股票型基金',
  'category': '基金',
  'risk_level': '进取型',
  'min_amount': 1000,
  'expected_return': 7.8,
  'term': '无固定期限',
  'issuer': '恒信基金',
  'status': '在售',
  'description': '主要投资于股票市场，适合风险承受能力较强的客户。'},
 {'product_code': 'P20260009',
  'name': '私募股权',
  'category': '私募',
  'risk_level': '进取型',
  'min_amount': 1000000,
  'expected_return': 9.5,
  'term': '3年',
  'issuer': '恒信资本',
  'status': '在售',
  'description': '面向合格投资者的长期股权投资产品，流动性较低。'},
 {'product_code': 'P20260010',
  'name': '黄金积存',
  'category': '贵金属',
  'risk_level': '稳健型',
  'min_amount': 1000,
  'expected_return': 3.8,
  'term': '无固定期限',
  'issuer': '恒信银行',
  'status': '在售',
  'description': '按克积存黄金，可作为资产组合的分散配置工具。'},
 {'product_code': 'P20260011',
  'name': '国债',
  'category': '债券',
  'risk_level': '保守型',
  'min_amount': 100,
  'expected_return': 2.6,
  'term': '3年',
  'issuer': '财政部',
  'status': '在售',
  'description': '国家信用支持，适合风险偏好较低的客户。'},
 {'product_code': 'P20260012',
  'name': '保险理财',
  'category': '保险',
  'risk_level': '稳健型',
  'min_amount': 10000,
  'expected_return': 3,
  'term': '5年',
  'issuer': '恒信保险',
  'status': '在售',
  'description': '兼顾保障和长期资金规划的保险理财产品。'},
 {'product_code': 'P20260013',
  'name': '海外基金',
  'category': '基金',
  'risk_level': '成长型',
  'min_amount': 10000,
  'expected_return': 6.2,
  'term': '无固定期限',
  'issuer': '恒信海外',
  'status': '暂停',
  'description': '投资海外市场，当前暂停申购。'},
 {'product_code': 'P20260014',
  'name': '可转债',
  'category': '债券',
  'risk_level': '平衡型',
  'min_amount': 1000,
  'expected_return': 4.5,
  'term': '1年',
  'issuer': '恒信证券',
  'status': '下架',
  'description': '兼具债券和股票特性的可转换债券产品。'}]


SAMPLE_MANAGERS: list[dict] = [
    {
        "manager_id": "M20260001", "name": "陈静", "gender": "女",
        "phone": "13800002001", "email": "chenjing@hengxin.com",
        "hire_date": "2019-03-15", "status": "在职",
        "remark": "资深理财经理，擅长稳健配置",
    },
    {
        "manager_id": "M20260002", "name": "王磊", "gender": "男",
        "phone": "13800002002", "email": "wanglei@hengxin.com",
        "hire_date": "2018-07-01", "status": "在职",
        "remark": "私人银行客户经理",
    },
    {
        "manager_id": "M20260003", "name": "赵敏", "gender": "女",
        "phone": "13800002003", "email": "zhaomin@hengxin.com",
        "hire_date": "2020-05-20", "status": "在职",
        "remark": "高净值客户服务",
    },
    {
        "manager_id": "M20260004", "name": "周航", "gender": "男",
        "phone": "13800002004", "email": "zhouhang@hengxin.com",
        "hire_date": "2021-09-10", "status": "在职",
        "remark": "基金与权益类配置",
    },
]


async def seed_initial_data() -> None:
    admin = await fetch_one(
        "SELECT id FROM user_password WHERE user_name = %s LIMIT 1",
        [settings.DEFAULT_ADMIN_USERNAME],
    )
    if admin is None:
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

    manager_count_row = await fetch_one("SELECT COUNT(*) AS total FROM manager")
    manager_total = int(manager_count_row["total"] or 0) if manager_count_row else 0
    if manager_total == 0:
        for item in SAMPLE_MANAGERS:
            await execute(
                "INSERT INTO manager "
                "(manager_id, name, gender, phone, email, hire_date, status, remark, created_at, updated_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
                [
                    item["manager_id"],
                    item["name"],
                    item["gender"],
                    item["phone"],
                    item["email"],
                    item["hire_date"],
                    item["status"],
                    item["remark"],
                ],
            )
        logger.info("已写入 %d 条演示经理数据", len(SAMPLE_MANAGERS))

    product_count_row = await fetch_one("SELECT COUNT(*) AS total FROM product")
    product_total = int(product_count_row["total"] or 0) if product_count_row else 0
    if product_total == 0:
        for item in SAMPLE_PRODUCTS:
            await execute(
                "INSERT INTO product "
                "(product_code, name, category, risk_level, min_amount, expected_return, term, issuer, status, description, created_at, updated_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
                [
                    item["product_code"],
                    item["name"],
                    item["category"],
                    item["risk_level"],
                    item["min_amount"],
                    item["expected_return"],
                    item["term"],
                    item["issuer"],
                    item["status"],
                    item["description"],
                ],
            )
        logger.info("已写入 %d 条演示产品数据", len(SAMPLE_PRODUCTS))

    count_row = await fetch_one("SELECT COUNT(*) AS total FROM client")
    total = int(count_row["total"] or 0) if count_row else 0

    if total == 0:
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
