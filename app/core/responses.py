"""统一响应结构。

所有接口返回：``{ "code": 0, "message": "操作成功", "data": ... }``
其中 ``code == 0`` 表示业务成功，非 0 表示失败（通常与 HTTP 状态码一致）。
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

# T 是类型占位符：表示 data 里装什么类型
T = TypeVar("T")


# 统一响应模型：所有接口都返回 code / message / data
class ApiResponse(BaseModel, Generic[T]):
    code: int = Field(default=0, description="0 表示成功")  # 0 成功，非 0 失败
    message: str = Field(default="操作成功", description="提示信息")
    data: T | None = Field(default=None, description="业务数据")  # 可以是任意类型，也可以为空


# 构造成功响应：code 固定为 0
def ok(data: T | None = None, message: str = "操作成功") -> ApiResponse[T]:
    return ApiResponse[T](code=0, message=message, data=data)


# 构造失败响应：返回普通 dict，不做 Pydantic 校验
def fail(message: str, code: int = 1, data: object | None = None) -> dict:
    return {"code": code, "message": message, "data": data}
