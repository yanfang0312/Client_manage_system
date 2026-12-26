"""客户持仓相关数据结构"""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class ClientHoldingItem(BaseModel):
    """单条持仓明细"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    product_code: str
    product_name: str
    category: str
    risk_level: str
    holding_amount: float
    buy_date: date | None = None
    status: str
    remark: str = ""


class ClientHoldings(BaseModel):
    """某个客户的全部持仓"""

    client_id: int
    client_name: str
    total_amount: float
    items: list[ClientHoldingItem]


class ClientHoldingCreate(BaseModel):
    """新增客户持仓时前端提交的数据"""

    product_id: int = Field(gt=0, description="产品 id")
    holding_amount: float = Field(ge=0, description="持有金额")
    buy_date: date | None = Field(default=None, description="买入日期")
    status: str = Field(default="持有中", max_length=20, description="持仓状态")
    remark: str = Field(default="", max_length=500, description="备注")


class ClientHoldingUpdate(BaseModel):
    """修改客户持仓时前端提交的数据"""

    product_id: int = Field(gt=0, description="产品 id")
    holding_amount: float = Field(ge=0, description="持有金额")
    buy_date: date | None = Field(default=None, description="买入日期")
    status: str = Field(default="持有中", max_length=20, description="持仓状态")
    remark: str = Field(default="", max_length=500, description="备注")