-- 银行客户管理系统 MySQL 初始化脚本
-- 目标库：client_manage_system
-- 前置：先由管理员执行 sql/create_database.sql 建库并授权。
-- 用法：mysql -u user -p < sql/init_mysql.sql
--
-- 说明：user_password 按需求中的字段原样映射；
--       client（客户表）由 FastAPI 启动时自动创建，无需手工建表。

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
