-- 创建数据库并给业务账号授权
-- 需要 MySQL 管理员（root）执行，例如：
--   mysql -u root -p < sql/create_database.sql
-- 如果 client_manage_system 已存在且 user 已有权限，可跳过本文件。

CREATE DATABASE IF NOT EXISTS `client_manage_system`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;

-- 项目使用的业务账号
CREATE USER IF NOT EXISTS 'user'@'127.0.0.1' IDENTIFIED BY '00000000';
GRANT ALL PRIVILEGES ON `client_manage_system`.* TO 'user'@'127.0.0.1';
FLUSH PRIVILEGES;
