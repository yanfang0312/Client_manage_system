"""客户相关数据结构。"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

# 新增客户时前端提交的字段；id 和创建时间由数据库生成
class ClientCreate(BaseModel):
    """新增客户时，前端提交的数据。"""

    client_no: str = Field(min_length=1, max_length=30, description="客户编号")
    name: str = Field(min_length=1, max_length=50, description="客户姓名")
    gender: str = Field(default="男", max_length=10, description="性别")
    phone: str | None = Field(default=None, max_length=20, description="手机号")
    manager: str = Field(min_length=1, max_length=50, description="客户经理")
    risk_level: str = Field(default="稳健型", max_length=20, description="风险评级")
    aum: float = Field(default=0, ge=0, description="AUM 资产（元）")
    products: str = Field(default="", max_length=2000, description="持有金融产品，英文逗号分隔")
    status: str = Field(default="正常", max_length=20, description="客户状态")


# 修改客户时前端提交的字段；id 和创建时间由数据库生成
class ClientModify(BaseModel):
    """修改客户时，前端提交的数据。"""
    name: str = Field(min_length=1, max_length=50, description="客户姓名")
    gender: str = Field(default="男", max_length=10, description="性别")
    phone: str | None = Field(default=None, max_length=20, description="手机号")
    manager: str = Field(min_length=1, max_length=50, description="客户经理")
    risk_level: str = Field(default="稳健型", max_length=20, description="风险评级")
    aum: float = Field(default=0, ge=0, description="AUM 资产（元）")
    products: str = Field(default="", max_length=2000, description="持有金融产品，英文逗号分隔")
    status: str = Field(default="正常", max_length=20, description="客户状态")


# 返回给前端的单个客户信息（不包含敏感字段）
class ClientOut(BaseModel):
    # 允许从 ORM 对象/字典读取字段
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


# 分页列表的返回结构
class ClientPage(BaseModel):
    items: list[ClientOut]
    total: int
    page: int
    page_size: int


# 客户统计接口的返回结构
class ClientStats(BaseModel):
    total: int
    total_aum: float
    manager_count: int
    vip_count: int
