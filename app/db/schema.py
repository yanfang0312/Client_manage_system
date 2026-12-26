"""建表 DDL（原生 SQL）

Tortoise 只负责建立连接；建表也改为执行这里的 CREATE TABLE，
不再调用 ORM 的 generate_schemas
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

    # 经理管理表
    """
    CREATE TABLE IF NOT EXISTS `manager` (
      `id` int NOT NULL AUTO_INCREMENT,
      `manager_id` varchar(30) NOT NULL,
      `name` varchar(50) NOT NULL,
      `gender` varchar(10) NOT NULL,
      `phone` varchar(20) DEFAULT NULL,
      `email` varchar(100) DEFAULT NULL,
      `hire_date` date DEFAULT NULL,
      `status` varchar(20) NOT NULL DEFAULT '在职',
      `remark` varchar(500) NOT NULL DEFAULT '',
      `created_at` datetime(6) NOT NULL,
      `updated_at` datetime(6) NOT NULL,
      PRIMARY KEY (`id`),
      UNIQUE KEY `manager_id` (`manager_id`),
      KEY `idx_manager_name` (`name`),
      KEY `idx_manager_status` (`status`)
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
      `manager_id` varchar(30) NOT NULL,
      `risk_level` varchar(20) NOT NULL,
      `aum` decimal(14,2) NOT NULL,
      `products` longtext NOT NULL,
      `status` varchar(20) NOT NULL,
      `created_at` datetime(6) NOT NULL,
      `updated_at` datetime(6) NOT NULL,
      PRIMARY KEY (`id`),
      UNIQUE KEY `client_no` (`client_no`),
      KEY `idx_client_name` (`name`),
      KEY `idx_client_risk_level` (`risk_level`),
      KEY `idx_client_manager_id` (`manager_id`),
      CONSTRAINT `fk_client_manager` FOREIGN KEY (`manager_id`) REFERENCES `manager` (`manager_id`) ON DELETE RESTRICT
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,

    # 金融产品表
    """
    CREATE TABLE IF NOT EXISTS `product` (
      `id` int NOT NULL AUTO_INCREMENT,
      `product_code` varchar(30) NOT NULL,
      `name` varchar(50) NOT NULL,
      `category` varchar(20) NOT NULL,
      `risk_level` varchar(20) NOT NULL,
      `min_amount` decimal(14,2) NOT NULL,
      `expected_return` decimal(6,2) NOT NULL,
      `term` varchar(30) NOT NULL,
      `issuer` varchar(50) NOT NULL,
      `status` varchar(20) NOT NULL,
      `description` longtext NOT NULL,
      `created_at` datetime(6) NOT NULL,
      `updated_at` datetime(6) NOT NULL,
      PRIMARY KEY (`id`),
      UNIQUE KEY `product_code` (`product_code`),
      KEY `idx_product_name` (`name`),
      KEY `idx_product_category` (`category`),
      KEY `idx_product_risk_level` (`risk_level`),
      KEY `idx_product_status` (`status`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """,

    #持仓详情表
    """
    CREATE TABLE IF NOT EXISTS `client_holding` (
        `id` int NOT NULL AUTO_INCREMENT,
        `client_id` int NOT NULL,
        `product_id` int NOT NULL,
        `holding_amount` decimal(14,2) NOT NULL DEFAULT 0.00,
        `buy_date` date DEFAULT NULL,
        `status` varchar(20) NOT NULL DEFAULT '持有中',
        `remark` varchar(500) NOT NULL DEFAULT '',
        `created_at` datetime(6) NOT NULL,
        `updated_at` datetime(6) NOT NULL,
        PRIMARY KEY (`id`),
        UNIQUE KEY `uk_holding_client_product` (`client_id`, `product_id`),
        KEY `idx_holding_client_id` (`client_id`),
        KEY `idx_holding_product_id` (`product_id`),
        CONSTRAINT `fk_holding_client`
        FOREIGN KEY (`client_id`) REFERENCES `client` (`id`) ON DELETE CASCADE,
        CONSTRAINT `fk_holding_product`
        FOREIGN KEY (`product_id`) REFERENCES `product` (`id`) ON DELETE RESTRICT
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """

]
