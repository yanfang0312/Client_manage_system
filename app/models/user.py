"""用户模型：映射 MySQL 的 ``user_password`` 表。

字段沿用原表结构：
id / user_name / user_password / create_time / creater / modify_time / modify_persom。
原表没有 real_name、role 等字段，这里用只读属性为上层提供兼容值。
"""

from tortoise import fields, models

from app.core.config import settings


# 等价 DDL（对应 sql/init_mysql.sql）：
# CREATE TABLE `user_password` (
#   `id` varchar(64) NOT NULL,
#   `user_name` varchar(50) NOT NULL,
#   `user_password` varchar(50) NOT NULL,
#   `create_time` datetime DEFAULT NULL,
#   `creater` varchar(50) DEFAULT NULL,
#   `modify_time` datetime DEFAULT NULL,
#   `modify_persom` varchar(50) DEFAULT NULL,
#   PRIMARY KEY (`id`),
#   UNIQUE KEY `uk_user_password_user_name` (`user_name`)
# ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
class User(models.Model):
    id = fields.CharField(max_length=64, primary_key=True, description="主键 UUID")
    user_name = fields.CharField(max_length=50, unique=True, index=True, description="登录账号")
    user_password = fields.CharField(max_length=50, description="密码哈希")
    create_time = fields.DatetimeField(auto_now_add=True, null=True, description="创建时间")
    creater = fields.CharField(max_length=50, null=True, description="创建人")
    modify_time = fields.DatetimeField(auto_now=True, null=True, description="修改时间")
    # 沿用现有数据库中的字段拼写，避免映射时改名
    modify_persom = fields.CharField(max_length=50, null=True, description="修改人")

    class Meta:
        table = "user_password"
        ordering = ["create_time"]

    # ---------- 对上层保留原有属性名，业务代码无需感知表字段名 ----------
    @property
    def username(self) -> str:
        return self.user_name

    @property
    def hashed_password(self) -> str:
        return self.user_password

    @property
    def real_name(self) -> str:
        if self.user_name == settings.DEFAULT_ADMIN_USERNAME:
            return "系统管理员"
        return self.user_name

    @property
    def role(self) -> str:
        return "admin" if self.user_name == settings.DEFAULT_ADMIN_USERNAME else "user"

    @property
    def avatar(self) -> None:
        return None

    @property
    def is_active(self) -> bool:
        # 原表没有启用/禁用字段，默认全部可用。
        return True

    def __str__(self) -> str:
        return f"User(id={self.id!r}, user_name={self.user_name!r})"
