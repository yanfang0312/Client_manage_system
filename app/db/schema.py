"""建表 DDL（原生 SQL）。

Tortoise 只负责建立连接；建表也改为执行这里的 CREATE TABLE，
不再调用 ORM 的 generate_schemas。
"""

# 启动时按顺序执行；IF NOT EXISTS 保证重复启动时不会报错
CREATE_TABLE_STATEMENTS: list[str] = [
    # 登录账号表
    """
    CREATE TABLE IF NOT EXISTS `user_password` (
      `id` varchar(64) NOT NULL,
      `user_name` varchar(50) NOT NULL,
      `user_password` varchar(50) NOT NULL,
      `create_time` datetime DEFAULT NULL,
      `creater` varchar(50) DEFAULT NULL,
      `modify_time` datetime DEFAULT NULL,
      `modify_persom` varchar(50) DEFAULT NULL,
      PRIMARY KEY (`id`),
      UNIQUE KEY `uk_user_password_user_name` (`user_name`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
    # 客户档案表
    """
    CREATE TABLE IF NOT EXISTS `client` (
      `id` int NOT NULL AUTO_INCREMENT,
      `client_no` varchar(30) NOT NULL,
      `name` varchar(50) NOT NULL,
      `gender` varchar(10) NOT NULL,
      `phone` varchar(20) DEFAULT NULL,
      `manager` varchar(50) NOT NULL,
      `risk_level` varchar(20) NOT NULL,
      `aum` decimal(14,2) NOT NULL,
      `products` longtext NOT NULL,
      `status` varchar(20) NOT NULL,
      `created_at` datetime(6) NOT NULL,
      `updated_at` datetime(6) NOT NULL,
      PRIMARY KEY (`id`),
      UNIQUE KEY `client_no` (`client_no`),
      KEY `idx_client_name` (`name`),
      KEY `idx_client_manager` (`manager`),
      KEY `idx_client_risk_level` (`risk_level`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,
]
