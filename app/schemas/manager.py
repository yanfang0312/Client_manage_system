"""客户经理相关数据结构"""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


# 新增经理时前端提交的字段；id、创建时间由数据库生成
class ManagerCreate(BaseModel):
    """新增客户经理时，前端提交的数据"""

    manager_id: str = Field(min_length=1, max_length=30, description="经理ID")
    name: str = Field(min_length=1, max_length=50, description="经理姓名")
    gender: str = Field(default="男", max_length=10, description="性别")
    phone: str | None = Field(default=None, max_length=20, description="手机号")
    email: str | None = Field(default=None, max_length=100, description="邮箱")
    hire_date: date | None = Field(default=None, description="入职日期")
    status: str = Field(default="在职", max_length=20, description="经理状态")
    remark: str = Field(default="", max_length=500, description="备注")


# 修改经理时前端提交的字段；经理ID和创建时间不允许修改
class ManagerModify(BaseModel):
    """修改客户经理时，前端提交的数据"""

    name: str = Field(min_length=1, max_length=50, description="经理姓名")
    gender: str = Field(default="男", max_length=10, description="性别")
    phone: str | None = Field(default=None, max_length=20, description="手机号")
    email: str | None = Field(default=None, max_length=100, description="邮箱")
    hire_date: date | None = Field(default=None, description="入职日期")
    status: str = Field(default="在职", max_length=20, description="经理状态")
    remark: str = Field(default="", max_length=500, description="备注")


# 返回给前端的单个经理信息
class ManagerOut(BaseModel):
    # 允许直接从数据库查询出来的 dict 创建对象
    model_config = ConfigDict(from_attributes=True)

    id: int
    manager_id: str
    name: str
    gender: str
    phone: str | None = None
    email: str | None = None
    hire_date: date | None = None
    status: str
    remark: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None


# 分页列表的返回结构
class ManagerPage(BaseModel):
    items: list[ManagerOut]
    total: int
    page: int
    page_size: int


# 经理统计接口的返回结构
class ManagerOption(BaseModel):
    """经理下拉选项"""

    manager_id: str
    name: str


class ManagerStats(BaseModel):
    total: int
    active_count: int
    resigned_count: int
    disabled_count: int
