"""全局异常处理：保证错误响应与成功响应结构一致。"""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

# 单独创建日志器，方便按模块过滤
logger = logging.getLogger("app.errors")


# 统一错误响应体：和成功响应保持一样的 code/message/data 结构
def _error_body(code: int, message: str, data: Any = None) -> dict[str, Any]:
    return {"code": code, "message": message, "data": data}


# 把三类异常统一包装成 JSON，避免前端拿到不同格式
def register_exception_handlers(app: FastAPI) -> None:
    # HTTPException：例如 401、404、409
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        message = exc.detail if isinstance(exc.detail, str) else "请求失败"
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.status_code, message),
            headers=getattr(exc, "headers", None),
        )

    # 参数校验失败：例如缺字段、类型不对、长度超限
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = [
            {
                "field": ".".join(str(part) for part in error.get("loc", ())[-2:]),
                "message": error.get("msg", "参数不合法").removeprefix("Value error, "),
            }
            for error in exc.errors()
        ]
        first = errors[0]["message"] if errors else "参数校验失败"
        return JSONResponse(
            status_code=422,
            content=_error_body(422, f"参数校验失败：{first}", errors),
        )

    # 未处理异常：记录日志，但不把堆栈直接暴露给前端
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("未处理的异常：%s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content=_error_body(500, "服务器内部错误，请稍后重试"),
        )
