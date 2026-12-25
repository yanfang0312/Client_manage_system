"""v1 路由汇总：把各模块的小路由表拼成一张大路由表"""

from fastapi import APIRouter

from app.api.v1 import auth, clients, managers, products


api_router = APIRouter()

# 最终地址 = /api/v1 + /auth + /login
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])

# 最终地址 = /api/v1 + /clients + /...
api_router.include_router(clients.router, prefix="/clients", tags=["客户管理"])

# 最终地址 = /api/v1 + /managers + /...
api_router.include_router(managers.router, prefix="/managers", tags=["客户经理管理"])

# 最终地址 = /api/v1 + /products + /...
api_router.include_router(products.router, prefix="/products", tags=["产品管理"])
