"""用户相关数据结构。"""

from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    real_name: str = ""
    role: str = "user"
    avatar: str | None = None
    is_active: bool = True
