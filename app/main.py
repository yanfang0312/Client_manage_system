"""FastAPI 应用入口。"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.session import close_db, init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时连接 MySQL、自动建表并写入演示数据
    await init_db()
    logger.info("%s 启动成功，接口文档：/docs", settings.APP_NAME)
    yield
    # 关闭时断开 MySQL 连接
    await close_db()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "银行客户管理系统后端基础框架。\n\n"
            "**统一响应格式**：`{ code, message, data }`，`code == 0` 表示成功。\n\n"
            "**认证方式**：登录后从 `data.access_token` 取令牌，"
            "后续请求携带请求头 `Authorization: Bearer <token>`。"
        ),
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/", tags=["系统"], summary="服务信息")
    async def root() -> dict:
        return {
            "code": 0,
            "message": "success",
            "data": {
                "name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "docs": "/docs",
                "health": "/health",
            },
        }

    @app.get("/health", tags=["系统"], summary="健康检查")
    async def health() -> dict:
        return {"code": 0, "message": "ok", "data": {"status": "healthy"}}

    return app


app = create_app()
