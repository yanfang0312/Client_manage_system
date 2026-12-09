"""统一响应结构。

所有接口返回：``{ "code": 0, "message": "操作成功", "data": ... }``
其中 ``code == 0`` 表示业务成功，非 0 表示失败（通常与 HTTP 状态码一致）。
"""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = Field(default=0, description="0 表示成功")
    message: str = Field(default="操作成功", description="提示信息")
    data: T | None = Field(default=None, description="业务数据")


def ok(data: T | None = None, message: str = "操作成功") -> ApiResponse[T]:
    return ApiResponse[T](code=0, message=message, data=data)


def fail(message: str, code: int = 1, data: object | None = None) -> dict:
    return {"code": code, "message": message, "data": data}
