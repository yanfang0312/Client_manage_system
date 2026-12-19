"""客户模型：银行客户档案。

一条记录对应一位客户，包含姓名、客户经理、风险评级、AUM 资产和持有产品。
"""

from tortoise import fields, models


# 等价 DDL（简化版；启动时由 app/db/schema.py 执行原生 CREATE TABLE）：
# CREATE TABLE `client` (
#   `id` int NOT NULL AUTO_INCREMENT,
#   `client_no` varchar(30) NOT NULL,
#   `name` varchar(50) NOT NULL,
#   `gender` varchar(10) NOT NULL,
#   `phone` varchar(20) DEFAULT NULL,
#   `manager` varchar(50) NOT NULL,
#   `risk_level` varchar(20) NOT NULL,
#   `aum` decimal(14,2) NOT NULL,
#   `products` longtext NOT NULL,
#   `status` varchar(20) NOT NULL,
#   `created_at` datetime(6) NOT NULL,
#   `updated_at` datetime(6) NOT NULL,
#   PRIMARY KEY (`id`),
#   UNIQUE KEY `client_no` (`client_no`), 
#   KEY `idx_client_name` (`name`),
#   KEY `idx_client_manager` (`manager`),
#   KEY `idx_client_risk_level` (`risk_level`)
# ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
# ORM 模型：字段与 client 表对应；业务查询使用原生 SQL
class Client(models.Model):
    id = fields.IntField(primary_key=True)
    client_no = fields.CharField(max_length=30, unique=True, index=True, description="客户编号")
    name = fields.CharField(max_length=50, index=True, description="客户姓名")
    gender = fields.CharField(max_length=10, default="男", description="性别")
    phone = fields.CharField(max_length=20, null=True, description="手机号")
    manager = fields.CharField(max_length=50, index=True, description="客户经理")
    risk_level = fields.CharField(
        max_length=20, default="稳健型", index=True, description="风险评级"
    )
    # AUM：管理资产规模，单位“元”。使用 Decimal 避免金额精度丢失。
    aum = fields.DecimalField(max_digits=14, decimal_places=2, default=0, description="AUM 资产（元）")
    # 持有的金融产品，多个产品用英文逗号分隔，例如 "稳健理财A,债券基金"
    products = fields.TextField(default="", description="投资的金融产品")
    status = fields.CharField(max_length=20, default="正常", description="客户状态")
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        # 指定对应数据库表名
        table = "client"
        # 默认排序：AUM 从高到低
        ordering = ["-aum"]

    # 打印对象时方便调试
    def __str__(self) -> str:
        return f"Client(id={self.id}, client_no={self.client_no!r})"
