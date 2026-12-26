"""首次启动时写入管理员与演示客户数据（幂等）"""

import logging
import uuid

from app.core.config import settings
from app.core.security import hash_password
from app.db.query import execute, fetch_all, fetch_one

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


SAMPLE_MANAGERS.extend([
    {
        "manager_id": "M20260005", "name": "林晓", "gender": "女",
        "phone": "13800002005", "email": "linxiao@hengxin.com",
        "hire_date": "2022-04-18", "status": "在职",
        "remark": "投资顾问，擅长成长型客户配置",
    },
    {
        "manager_id": "M20260006", "name": "何静", "gender": "女",
        "phone": "13800002006", "email": "hejing@hengxin.com",
        "hire_date": "2017-11-06", "status": "离职",
        "remark": "已离职",
    },
    {
        "manager_id": "M20260007", "name": "张伟", "gender": "男",
        "phone": "13800002007", "email": "zhangwei@hengxin.com",
        "hire_date": "2016-09-01", "status": "停用",
        "remark": "暂停使用",
    },
])

SAMPLE_PRODUCTS.extend([
    {
        "product_code": "P20260015", "name": "固收增强理财A", "category": "理财",
        "risk_level": "稳健型", "min_amount": 5000, "expected_return": 3.4,
        "term": "180天", "issuer": "恒信银行理财", "status": "在售",
        "description": "以固收资产为主，适当增强收益的稳健型理财产品。",
    },
    {
        "product_code": "P20260016", "name": "红利精选基金", "category": "基金",
        "risk_level": "成长型", "min_amount": 1000, "expected_return": 6.5,
        "term": "无固定期限", "issuer": "恒信基金", "status": "募集期",
        "description": "重点配置高分红与成长型企业，适合长期持有。",
    },
    {
        "product_code": "P20260017", "name": "企业债精选", "category": "债券",
        "risk_level": "平衡型", "min_amount": 10000, "expected_return": 4.8,
        "term": "2年", "issuer": "恒信证券", "status": "在售",
        "description": "精选优质企业债，兼顾票息收益与波动控制。",
    },
    {
        "product_code": "P20260018", "name": "养老年金保险", "category": "保险",
        "risk_level": "保守型", "min_amount": 10000, "expected_return": 3.0,
        "term": "10年", "issuer": "恒信保险", "status": "在售",
        "description": "长期养老规划产品，提供稳定现金流。",
    },
    {
        "product_code": "P20260019", "name": "量化对冲私募", "category": "私募",
        "risk_level": "进取型", "min_amount": 1000000, "expected_return": 8.8,
        "term": "2年", "issuer": "恒信资本", "status": "暂停",
        "description": "采用量化与对冲策略，面向合格投资者，当前暂停申购。",
    },
    {
        "product_code": "P20260020", "name": "白银积存", "category": "贵金属",
        "risk_level": "平衡型", "min_amount": 1000, "expected_return": 4.2,
        "term": "无固定期限", "issuer": "恒信银行", "status": "下架",
        "description": "按克积存白银，适合贵金属分散配置，当前已下架。",
    },
])

SAMPLE_CLIENTS.extend([
    {
        "client_no": "C20260009", "name": "赵明轩", "gender": "男", "phone": "13800001009",
        "manager": "林晓", "risk_level": "成长型", "aum": 15_000_000,
        "products": "红利精选基金,成长精选基金,股票型基金", "status": "正常",
    },
    {
        "client_no": "C20260010", "name": "林雨欣", "gender": "女", "phone": "13800001010",
        "manager": "陈静", "risk_level": "保守型", "aum": 720_000,
        "products": "国债,养老年金保险", "status": "待跟进",
    },
    {
        "client_no": "C20260011", "name": "吴思远", "gender": "男", "phone": "13800001011",
        "manager": "周航", "risk_level": "进取型", "aum": 8_600_000,
        "products": "量化对冲私募,私募股权,可转债", "status": "正常",
    },
    {
        "client_no": "C20260012", "name": "许静怡", "gender": "女", "phone": "13800001012",
        "manager": "王磊", "risk_level": "平衡型", "aum": 3_200_000,
        "products": "企业债精选,平衡配置基金,黄金积存", "status": "正常",
    },
    {
        "client_no": "C20260013", "name": "郑浩然", "gender": "男", "phone": "13800001013",
        "manager": "赵敏", "risk_level": "稳健型", "aum": 1_150_000,
        "products": "固收增强理财A,稳健理财B", "status": "待跟进",
    },
    {
        "client_no": "C20260014", "name": "何雨桐", "gender": "女", "phone": "13800001014",
        "manager": "林晓", "risk_level": "成长型", "aum": 650_000,
        "products": "红利精选基金,混合基金", "status": "待跟进",
    },
    {
        "client_no": "C20260015", "name": "马俊杰", "gender": "男", "phone": "13800001015",
        "manager": "周航", "risk_level": "进取型", "aum": 19_800_000,
        "products": "私募股权,量化对冲私募,海外基金", "status": "待跟进",
    },
])

SAMPLE_REDEEMED_HOLDINGS: list[dict] = [
    {"client_no": "C20260001", "product_name": "货币基金", "holding_amount": 180_000, "buy_date": "2024-06-18"},
    {"client_no": "C20260002", "product_name": "成长精选基金", "holding_amount": 500_000, "buy_date": "2024-03-12"},
    {"client_no": "C20260003", "product_name": "国债", "holding_amount": 120_000, "buy_date": "2024-09-05"},
    {"client_no": "C20260004", "product_name": "稳健理财B", "holding_amount": 80_000, "buy_date": "2024-11-20"},
    {"client_no": "C20260005", "product_name": "混合基金", "holding_amount": 260_000, "buy_date": "2024-05-08"},
    {"client_no": "C20260006", "product_name": "黄金积存", "holding_amount": 60_000, "buy_date": "2024-08-16"},
    {"client_no": "C20260007", "product_name": "可转债", "holding_amount": 300_000, "buy_date": "2024-02-27"},
    {"client_no": "C20260008", "product_name": "货币基金", "holding_amount": 90_000, "buy_date": "2024-10-10"},
    {"client_no": "C20260011", "product_name": "海外基金", "holding_amount": 150_000, "buy_date": "2024-04-22"},
    {"client_no": "C20260015", "product_name": "股票型基金", "holding_amount": 400_000, "buy_date": "2024-07-30"},
]


async def seed_client_holdings() -> None:
    count_row = await fetch_one("SELECT COUNT(*) AS total FROM client_holding")
    total = int(count_row["total"] or 0) if count_row else 0
    if total > 0:
        return

    client_rows = await fetch_all("SELECT id, client_no, aum, products FROM client")
    product_rows = await fetch_all("SELECT id, name FROM product")
    product_map = {row["name"]: row["id"] for row in product_rows}
    client_map = {row["client_no"]: row["id"] for row in client_rows}

    for client in client_rows:
        text = str(client["products"] or "")
        names = [
            name.strip()
            for name in text.replace("，", ",").split(",")
            if name.strip()
        ]
        if not names:
            continue

        amount_total = float(client["aum"] or 0)
        base = round(amount_total / len(names), 2)
        amounts = [base] * len(names)
        amounts[-1] = round(amount_total - base * (len(names) - 1), 2)

        for name, amount in zip(names, amounts):
            product_id = product_map.get(name)
            if product_id is None:
                logger.warning("未找到产品，跳过持仓：%s", name)
                continue
            await execute(
                "INSERT INTO client_holding "
                "(client_id, product_id, holding_amount, buy_date, status, remark, created_at, updated_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
                [
                    client["id"],
                    product_id,
                    amount,
                    "2026-01-01",
                    "持有中",
                    "演示持仓，按客户 AUM 均分",
                ],
            )

    for item in SAMPLE_REDEEMED_HOLDINGS:
        client_id = client_map.get(item["client_no"])
        product_id = product_map.get(item["product_name"])
        if client_id is None or product_id is None:
            logger.warning("赎回演示持仓缺少客户或产品：%s / %s", item["client_no"], item["product_name"])
            continue
        await execute(
            "INSERT INTO client_holding "
            "(client_id, product_id, holding_amount, buy_date, status, remark, created_at, updated_at) "
            "VALUES (%s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
            [
                client_id,
                product_id,
                item["holding_amount"],
                item["buy_date"],
                "已赎回",
                "历史赎回演示",
            ],
        )

    logger.info("已生成客户持仓演示数据")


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

    manager_rows = await fetch_all("SELECT manager_id, name FROM manager")
    manager_map = {row["name"]: row["manager_id"] for row in manager_rows}

    count_row = await fetch_one("SELECT COUNT(*) AS total FROM client")
    total = int(count_row["total"] or 0) if count_row else 0

    if total == 0:
        for item in SAMPLE_CLIENTS:
            manager_id = manager_map.get(item["manager"])
            if manager_id is None:
                logger.warning("未找到客户经理，跳过客户：%s", item["client_no"])
                continue
            await execute(
                "INSERT INTO client "
                "(client_no, name, gender, phone, manager_id, risk_level, aum, products, status, created_at, updated_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
                [
                    item["client_no"],
                    item["name"],
                    item["gender"],
                    item["phone"],
                    manager_id,
                    item["risk_level"],
                    item["aum"],
                    item["products"],
                    item["status"],
                ],
            )
        logger.info("已写入 %d 条演示客户数据", len(SAMPLE_CLIENTS))

    await seed_client_holdings()
