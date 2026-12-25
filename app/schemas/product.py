"""产品相关数据结构"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    """新增产品时提交的字段"""

    product_code: str = Field(min_length=1, max_length=30, description='产品代码')
    name: str = Field(min_length=1, max_length=50, description='产品名称')
    category: str = Field(min_length=1, max_length=20, description='产品类型')
    risk_level: str = Field(default='稳健型', max_length=20, description='风险等级')
    min_amount: float = Field(default=0, ge=0, description='起投金额（元）')
    expected_return: float = Field(default=0, ge=0, le=100, description='业绩比较基准（%）')
    term: str = Field(min_length=1, max_length=30, description='投资期限')
    issuer: str = Field(min_length=1, max_length=50, description='发行机构')
    status: str = Field(default="在售", max_length=20, description='销售状态')
    description: str = Field(default="", max_length=500, description='产品说明')


class ProductModify(BaseModel):
    """修改产品时提交的字段；不允许修改产品代码"""

    name: str = Field(min_length=1, max_length=50, description='产品名称')
    category: str = Field(min_length=1, max_length=20, description='产品类型')
    risk_level: str = Field(default='稳健型', max_length=20, description='风险等级')
    min_amount: float = Field(default=0, ge=0, description='起投金额（元）')
    expected_return: float = Field(default=0, ge=0, le=100, description='业绩比较基准（%）')
    term: str = Field(min_length=1, max_length=30, description='投资期限')
    issuer: str = Field(min_length=1, max_length=50, description='发行机构')
    status: str = Field(default="在售", max_length=20, description='销售状态')
    description: str = Field(default="", max_length=500, description='产品说明')


class ProductOut(BaseModel):
    """返回给前端的单个产品信息"""

    model_config = ConfigDict(from_attributes=True)
    id: int
    product_code: str
    name: str
    category: str
    risk_level: str
    min_amount: float
    expected_return: float
    term: str
    issuer: str
    status: str
    description: str
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ProductPage(BaseModel):
    """分页列表返回结构"""

    items: list[ProductOut]
    total: int
    page: int
    page_size: int


class ProductStats(BaseModel):
    """产品统计返回结构"""

    total: int
    on_sale_count: int
    high_risk_count: int
