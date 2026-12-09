"""认证相关数据结构。"""

from pydantic import BaseModel, Field, field_validator

from app.schemas.user import UserOut


class LoginRequest(BaseModel):
    username: str = Field(min_length=2, max_length=50, examples=["admin"], description="登录账号")
    password: str = Field(min_length=6, max_length=64, examples=["123456"], description="登录密码")
    remember: bool = Field(default=False, description="是否记住登录（延长令牌有效期）")

    @field_validator("username")
    @classmethod
    def strip_username(cls, value: str) -> str:
        return value.strip()


class LoginData(BaseModel):
    access_token: str = Field(description="访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
    expires_in: int = Field(description="有效期（秒）")
    user: UserOut
