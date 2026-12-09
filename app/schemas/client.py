"""客户相关数据结构。"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ClientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_no: str
    name: str
    gender: str
    phone: str | None = None
    manager: str
    risk_level: str
    aum: float
    products: str
    status: str
    created_at: datetime | None = None


class ClientPage(BaseModel):
    items: list[ClientOut]
    total: int
    page: int
    page_size: int


class ClientStats(BaseModel):
    total: int
    total_aum: float
    manager_count: int
    vip_count: int
