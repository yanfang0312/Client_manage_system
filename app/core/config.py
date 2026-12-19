"""全局配置：统一从环境变量 / .env 读取。"""

from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# 项目根目录（config.py 在 app/core 下，往上三层）
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 先加载项目自己的 .env，并覆盖系统里可能残留的同名变量。
# 例如本机从其他项目导出过 APP_NAME / DATABASE_URL，若不覆盖，
# 本项目会被带到别的数据库（student_manage_system）。
load_dotenv(BASE_DIR / ".env", override=True)


# 配置类：字段名和 .env 的键一一对应，值会自动转成这里的类型
class Settings(BaseSettings):
    # 指定 .env 路径、编码和大小写规则
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # 应用基础信息
    APP_NAME: str = "恒信银行客户管理系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # 安全相关
    SECRET_KEY: str = "dev-only-change-me-3f8c2a1e9b7d4c6f5a0e8d2b1c9f7a3e"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    # 数据库连接串（Tortoise 负责建立连接）
    DATABASE_URL: str = (
        "mysql://user:00000000@127.0.0.1:3306/client_manage_system?charset=utf8mb4"
    )

    # 跨域：多个地址用英文逗号分隔
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # 首次启动时自动创建的管理员
    DEFAULT_ADMIN_USERNAME: str = "admin"
    DEFAULT_ADMIN_PASSWORD: str = "123456"

    # 把逗号分隔的跨域地址转成列表，供 CORSMiddleware 使用
    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


# 缓存配置对象，避免每次请求都重新读取 .env
@lru_cache
def get_settings() -> Settings:
    return Settings()


# 全局唯一配置实例，其他模块直接 import settings 使用
settings = get_settings()
