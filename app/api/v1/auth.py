"""认证接口：登录、当前用户、退出。

登录接口目前对接本地 MySQL 的 ``user_password`` 表。
你稍后提供真正的登录接口时，只需要改
``app/services/auth_service.py`` 里的 ``authenticate_user``，
或者把这里的 ``login`` 改成调用远程接口；前端无需改动。
"""

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.core.config import settings
from app.core.responses import ApiResponse, ok
from app.core.security import create_access_token
from app.models.user import User
from app.schemas.auth import LoginData, LoginRequest
from app.schemas.user import UserOut
from app.services.auth_service import authenticate_user

router = APIRouter()


@router.post(
    "/login",
    response_model=ApiResponse[LoginData],
    summary="账号密码登录",
    description="校验账号密码并签发 JWT。前端拿到 access_token 后，放入 Authorization: Bearer <token>。",
)
async def login(payload: LoginRequest) -> ApiResponse[LoginData]:
    # 业务层负责查用户 + 校验密码；失败统一返回“用户名或密码错误”
    user = await authenticate_user(payload.username, payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用，请联系管理员",
        )

    # 勾选“记住我”时令牌有效期 7 天，否则使用配置中的默认值（1 天）
    expires_minutes = 60 * 24 * 7 if payload.remember else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    token, expires_in = create_access_token(
        subject=user.id,
        extra={"username": user.username, "role": user.role},
        expires_minutes=expires_minutes,
    )

    data = LoginData(
        access_token=token,
        token_type="bearer",
        expires_in=expires_in,
        user=UserOut.model_validate(user),
    )
    return ok(data, "登录成功")


@router.get(
    "/me",
    response_model=ApiResponse[UserOut],
    summary="获取当前登录用户",
)
async def get_me(current_user: CurrentUser) -> ApiResponse[UserOut]:
    return ok(UserOut.model_validate(current_user))


@router.post("/logout", summary="退出登录")
async def logout(current_user: CurrentUser) -> ApiResponse[None]:
    # JWT 无状态：真正的退出动作是前端删除本地令牌。
    # 如需强制失效，可在这里接入 Redis 黑名单。
    return ok(None, "退出登录成功")
