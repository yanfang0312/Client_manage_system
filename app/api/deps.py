"""接口公共依赖：Bearer 令牌校验、当前用户。"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.security import decode_access_token
from app.db.query import fetch_one
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False, description="Authorization: Bearer <token>")


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="未登录或登录已过期，请重新登录",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None or not credentials.credentials:
        raise unauthorized

    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise unauthorized

    user_id = payload.get("sub")
    if not isinstance(user_id, str) or not user_id:
        raise unauthorized

    # SQL：SELECT * FROM user_password WHERE id = %s LIMIT 1
    row = await fetch_one(
        "SELECT * FROM user_password WHERE id = %s LIMIT 1",
        [user_id],
    )
    if row is None:
        raise unauthorized

    # 用查询结果构造 User 对象；不会触发 ORM 查询。
    user = User(**row)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账号已被禁用，请联系管理员",
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
