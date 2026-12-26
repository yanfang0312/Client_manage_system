-- 银行客户管理系统 MySQL 初始化脚本
-- 目标库：client_manage_system
-- 前置：先由管理员执行 sql/create_database.sql 建库并授权
-- 用法：mysql -u user -p < sql/init_mysql.sql
--
-- 说明：业务查询已全部改为原生 SQL；这张脚本用于手工建表
--       FastAPI 启动时也会执行同样的 CREATE TABLE IF NOT EXISTS
--       五张表：user_password（登录账号）、manager（客户经理）、client（客户档案）、product（金融产品）、client_holding（持仓明细）

USE `client_manage_system`;

CREATE TABLE IF NOT EXISTS `user_password` (
  `id` varchar(64) NOT NULL COMMENT '主键，UUID',
  `user_name` varchar(50) NOT NULL COMMENT '登录账号',
  `user_password` varchar(50) NOT NULL COMMENT '密码哈希（50 位 PBKDF2 紧凑格式）',
  `create_time` datetime DEFAULT NULL COMMENT '创建时间',
  `creater` varchar(50) DEFAULT NULL COMMENT '创建人',
  `modify_time` datetime DEFAULT NULL COMMENT '修改时间',
  `modify_persom` varchar(50) DEFAULT NULL COMMENT '修改人（沿用原表字段拼写）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_password_user_name` (`user_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户注册/登录表';

-- ============================================================
-- 表：manager（客户经理）
-- 说明：与 app/db/schema.py 里的建表语句保持一致
-- ============================================================
CREATE TABLE IF NOT EXISTS `manager` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增',
  `manager_id` varchar(30) NOT NULL COMMENT '经理ID',
  `name` varchar(50) NOT NULL COMMENT '经理姓名',
  `gender` varchar(10) NOT NULL COMMENT '性别',
  `phone` varchar(20) DEFAULT NULL COMMENT '手机号',
  `email` varchar(100) DEFAULT NULL COMMENT '邮箱',
  `hire_date` date DEFAULT NULL COMMENT '入职日期',
  `status` varchar(20) NOT NULL DEFAULT '在职' COMMENT '经理状态',
  `remark` varchar(500) NOT NULL DEFAULT '' COMMENT '备注',
  `created_at` datetime(6) NOT NULL COMMENT '创建时间',
  `updated_at` datetime(6) NOT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `manager_id` (`manager_id`),
  KEY `idx_manager_name` (`name`),
  KEY `idx_manager_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='客户经理表';

CREATE TABLE IF NOT EXISTS `client` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增',
  `client_no` varchar(30) NOT NULL COMMENT '客户编号',
  `name` varchar(50) NOT NULL COMMENT '客户姓名',
  `gender` varchar(10) NOT NULL COMMENT '性别',
  `phone` varchar(20) DEFAULT NULL COMMENT '手机号',
  `manager_id` varchar(30) NOT NULL COMMENT '关联客户经理业务编号',
  `risk_level` varchar(20) NOT NULL COMMENT '风险评级',
  `aum` decimal(14,2) NOT NULL COMMENT 'AUM 资产（元）',
  `products` longtext NOT NULL COMMENT '投资的金融产品，逗号分隔',
  `status` varchar(20) NOT NULL COMMENT '客户状态',
  `created_at` datetime(6) NOT NULL COMMENT '创建时间',
  `updated_at` datetime(6) NOT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `client_no` (`client_no`),
  KEY `idx_client_name` (`name`),
  KEY `idx_client_risk_level` (`risk_level`),
  KEY `idx_client_manager_id` (`manager_id`),
  CONSTRAINT `fk_client_manager` FOREIGN KEY (`manager_id`) REFERENCES `manager` (`manager_id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='客户档案表';

-- ============================================================
-- 表：product（产品目录）
-- 说明：与 app/db/schema.py 里的建表语句保持一致
-- ============================================================
CREATE TABLE IF NOT EXISTS `product` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增',
  `product_code` varchar(30) NOT NULL COMMENT '产品代码',
  `name` varchar(50) NOT NULL COMMENT '产品名称',
  `category` varchar(20) NOT NULL COMMENT '产品类型',
  `risk_level` varchar(20) NOT NULL COMMENT '风险等级',
  `min_amount` decimal(14,2) NOT NULL COMMENT '起投金额（元）',
  `expected_return` decimal(6,2) NOT NULL COMMENT '业绩比较基准（%）',
  `term` varchar(30) NOT NULL COMMENT '投资期限',
  `issuer` varchar(50) NOT NULL COMMENT '发行机构',
  `status` varchar(20) NOT NULL COMMENT '销售状态',
  `description` longtext NOT NULL COMMENT '产品说明',
  `created_at` datetime(6) NOT NULL COMMENT '创建时间',
  `updated_at` datetime(6) NOT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `product_code` (`product_code`),
  KEY `idx_product_name` (`name`),
  KEY `idx_product_category` (`category`),
  KEY `idx_product_risk_level` (`risk_level`),
  KEY `idx_product_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='金融产品表';


-- ============================================================
-- 表：client_holding（持仓详情）
-- 说明：与 app/db/schema.py 里的建表语句保持一致
-- ============================================================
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
