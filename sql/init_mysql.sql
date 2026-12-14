-- 银行客户管理系统 MySQL 初始化脚本
-- 目标库：client_manage_system
-- 前置：先由管理员执行 sql/create_database.sql 建库并授权。
-- 用法：mysql -u user -p < sql/init_mysql.sql
--
-- 说明：业务查询已全部改为原生 SQL；这张脚本用于手工建表。
--       FastAPI 启动时也会执行同样的 CREATE TABLE IF NOT EXISTS。
--       两张表：user_password（登录账号）、client（客户档案）。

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

CREATE TABLE IF NOT EXISTS `client` (
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键，自增',
  `client_no` varchar(30) NOT NULL COMMENT '客户编号',
  `name` varchar(50) NOT NULL COMMENT '客户姓名',
  `gender` varchar(10) NOT NULL COMMENT '性别',
  `phone` varchar(20) DEFAULT NULL COMMENT '手机号',
  `manager` varchar(50) NOT NULL COMMENT '客户经理',
  `risk_level` varchar(20) NOT NULL COMMENT '风险评级',
  `aum` decimal(14,2) NOT NULL COMMENT 'AUM 资产（元）',
  `products` longtext NOT NULL COMMENT '投资的金融产品，逗号分隔',
  `status` varchar(20) NOT NULL COMMENT '客户状态',
  `created_at` datetime(6) NOT NULL COMMENT '创建时间',
  `updated_at` datetime(6) NOT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `client_no` (`client_no`),
  KEY `idx_client_name` (`name`),
  KEY `idx_client_manager` (`manager`),
  KEY `idx_client_risk_level` (`risk_level`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='客户档案表';
