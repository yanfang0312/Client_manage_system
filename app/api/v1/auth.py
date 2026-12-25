"""认证接口：登录、当前用户和退出登录"""

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.core.config import settings
from app.core.responses import ApiResponse, ok
from app.core.security import create_access_token
from app.schemas.auth import LoginData, LoginRequest
from app.schemas.user import UserOut
from app.services.auth_service import authenticate_user

router = APIRouter()

# 登录：校验账号密码并签发 JWT
@router.post(
    "/login",
    response_model=ApiResponse[LoginData],
    summary="账号密码登录",
    description="校验账号密码并签发 JWT。前端拿到 access_token 后，放入 Authorization: Bearer <token>。",
)
async def login(payload: LoginRequest) -> ApiResponse[LoginData]:
    user = await authenticate_user(payload.username, payload.password)

    # 不区分“账号不存在”和“密码错误”，避免账号探测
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

    # 记住登录时延长到 7 天，否则使用配置的默认时长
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

# 当前登录用户
@router.get(
    "/me",
    response_model=ApiResponse[UserOut],
    summary="获取当前登录用户",
)
async def get_me(current_user: CurrentUser) -> ApiResponse[UserOut]:
    return ok(UserOut.model_validate(current_user))

# 退出登录：JWT 无状态，前端删除本地令牌即可
@router.post("/logout", summary="退出登录")
async def logout(current_user: CurrentUser) -> ApiResponse[None]:
    return ok(None, "退出登录成功")
