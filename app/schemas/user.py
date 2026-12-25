"""用户相关数据结构"""

from pydantic import BaseModel, ConfigDict


# 返回给前端的用户信息（不包含密码）
class UserOut(BaseModel):
    """返回给前端的用户信息（不包含密码）"""

    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    real_name: str = ""
    role: str = "user"
    avatar: str | None = None
    is_active: bool = True
