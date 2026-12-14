"""认证接口：登录、当前用户、退出。

【这个文件是干什么的】
它负责“登录发通行证”这一套：
- POST /login   校验账号密码，成功返回 JWT 令牌
- GET  /me      根据令牌返回当前登录用户
- POST /logout  退出登录（JWT 无状态，主要是前端删令牌）

【一次登录请求怎么走】
前端登录页点“登录”
-> POST /api/v1/auth/login，请求体 {"username":"admin","password":"123456"}
-> FastAPI 用 LoginRequest 校验请求体
-> login() 调用 authenticate_user() 查 user_password 表并校验密码
-> 校验通过后 create_access_token() 签一个 JWT
-> 返回 {code:0, data:{access_token, token_type, expires_in, user}}
-> 前端保存 token，之后请求带 Authorization: Bearer <token>

【最终 URL 怎么来的】
main.py 的 /api/v1 + router.py 的 /auth + 这里的 /login
= /api/v1/auth/login

登录接口目前对接本地 MySQL 的 ``user_password`` 表。
你稍后提供真正的登录接口时，只需要改
``app/services/auth_service.py`` 里的 ``authenticate_user``，
或者把这里的 ``login`` 改成调用远程接口；前端无需改动。
"""

# APIRouter：创建本文件专属的“小路由表”，把函数登记成 URL 接口
# HTTPException：主动返回 HTTP 错误，例如密码错误返回 401、账号禁用返回 403
# status：HTTP 状态码常量，写 status.HTTP_401_UNAUTHORIZED 比写 401 更好懂
from fastapi import APIRouter, HTTPException, status

# CurrentUser：一个依赖类型。参数写它，FastAPI 会先校验 token、查出当前用户
from app.api.deps import CurrentUser

# settings：读取 .env 配置，例如令牌默认有效期 ACCESS_TOKEN_EXPIRE_MINUTES
from app.core.config import settings

# ApiResponse：统一响应格式；ok(...)：快速构造 {code:0, message, data} 成功响应
from app.core.responses import ApiResponse, ok

# create_access_token：把用户 id 等信息签成一个 JWT 字符串
from app.core.security import create_access_token

# LoginRequest：登录请求体的结构；LoginData：登录成功返回的结构
from app.schemas.auth import LoginData, LoginRequest

# UserOut：返回给前端的用户信息，故意不包含密码
from app.schemas.user import UserOut

# authenticate_user：真正“查用户 + 校验密码”的函数，在 services 层
from app.services.auth_service import authenticate_user

# 创建本文件专属的路由表，下面所有 @router.post / @router.get 都登记到它上面
router = APIRouter()


# ============================================================
# 接口 1：POST /api/v1/auth/login
# 作用：校验账号密码，成功返回 JWT 令牌。
# 什么时候调用：登录页点“登录”按钮。
# 请求体：{"username":"admin","password":"123456","remember":true}
# 返回：{code, message, data:{access_token, token_type, expires_in, user}}
# ============================================================
@router.post(
    "/login",  # 相对路径；最终是 /api/v1/auth/login
    response_model=ApiResponse[LoginData],  # 规定成功响应的结构
    summary="账号密码登录",  # 只用于 /docs 文档标题
    description="校验账号密码并签发 JWT。前端拿到 access_token 后，放入 Authorization: Bearer <token>。",
)
# payload：FastAPI 会自动把请求体 JSON 转成 LoginRequest 对象，并校验字段
async def login(payload: LoginRequest) -> ApiResponse[LoginData]:
    # 1. 调用业务层：按用户名查 user_password 表，并校验密码哈希。
    #    成功返回 User 对象；用户不存在或密码错误返回 None。
    # 等价 SQL：SELECT * FROM user_password WHERE user_name = ? LIMIT 1
    user = await authenticate_user(payload.username, payload.password)

    # 2. 如果 user 是 None，说明账号或密码不对。
    if user is None:
        # 主动返回 401：身份认证失败。
        # detail 是给前端看的提示；故意不区分“账号不存在”和“密码错误”，防止别人试探账号。
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,  # 401 = 未认证
            detail="用户名或密码错误",
        )

    # 3. 账号密码正确，但账号被禁用时也不让登录。
    #    is_active 是 User 模型的属性；当前表没有禁用字段，所以它恒为 True。
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,  # 403 = 身份没问题，但没有权限
            detail="账号已被禁用，请联系管理员",
        )

    # 4. 计算令牌有效期（分钟）。
    #    remember=True  -> 7 天 = 60 * 24 * 7 分钟
    #    remember=False -> 用 .env 里的默认值（默认 1440 分钟 = 1 天）
    expires_minutes = 60 * 24 * 7 if payload.remember else settings.ACCESS_TOKEN_EXPIRE_MINUTES

    # 5. 签发 JWT，返回两个值：token 字符串、有效期秒数。
    token, expires_in = create_access_token(
        subject=user.id,  # 放进 JWT 的 sub，之后靠它知道“你是谁”
        extra={"username": user.username, "role": user.role},  # 附加信息；不要放密码
        expires_minutes=expires_minutes,  # 令牌多久过期
    )

    # 6. 组装登录成功后要返回给前端的数据。
    data = LoginData(
        access_token=token,  # 前端要保存的令牌
        token_type="bearer",  # 令牌类型，固定写 bearer
        expires_in=expires_in,  # 有效期（秒），方便前端做过期提醒
        user=UserOut.model_validate(user),  # User 对象 -> 安全字段对象（不含密码）
    )

    # 7. 用统一格式返回：{code:0, message:"登录成功", data:{...}}
    return ok(data, "登录成功")


# ============================================================
# 接口 2：GET /api/v1/auth/me
# 作用：返回当前登录用户的信息，前端可以用它确认登录状态、显示用户名。
# 什么时候调用：刷新页面后恢复用户信息，或前端路由守卫检查登录。
# 返回：当前用户的安全字段（不含密码）
# ============================================================
# current_user: CurrentUser 是依赖：
# FastAPI 会先读请求头 Authorization: Bearer <token>，解析 JWT，
# 再用 token 里的用户 id 查一次 user_password。
# 等价 SQL：SELECT * FROM user_password WHERE id = ? LIMIT 1
@router.get(
    "/me",
    response_model=ApiResponse[UserOut],
    summary="获取当前登录用户",
)
async def get_me(current_user: CurrentUser) -> ApiResponse[UserOut]:
    # current_user 已经是 User 对象；转成 UserOut 去掉密码，再统一返回
    return ok(UserOut.model_validate(current_user))


# ============================================================
# 接口 3：POST /api/v1/auth/logout
# 作用：退出登录。
# 说明：JWT 是无状态的，服务端不保存“谁在线”，
#       所以真正的退出是前端删掉 localStorage 里的 token。
# 参数 current_user 只是用来强制要求“必须登录才能调用”这个接口。
# 返回：{code:0, message:"退出登录成功", data:null}
# ============================================================
@router.post("/logout", summary="退出登录")
async def logout(current_user: CurrentUser) -> ApiResponse[None]:
    # 这里不需要改数据库；返回成功，前端收到后清除本地 token 即可。
    # 如果想强制某个 token 立刻失效，需要额外做黑名单（例如 Redis）。
    return ok(None, "退出登录成功")
