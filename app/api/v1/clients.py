"""客户接口：列表、新增、统计、客户经理选项、详情、删除、修改。

【这个文件是干什么的】
前端“客户管理”页面需要看客户、搜索、翻页、看统计、新增、修改、删除客户，
这些操作最终都会变成 HTTP 请求，交给本文件的 7 个函数处理：
- GET    /clients/queryPage            分页 + 搜索客户列表
- POST   /clients/createClient         新增客户
- GET    /clients/queryStats           客户概览统计（含 AUM 总额）
- GET    /clients/queryManagers        客户经理下拉选项
- GET    /clients/queryClient/{id}     客户详情
- DELETE /clients/deleteClient/{id}    删除客户
- POST   /clients/modifyClient/{id}    修改客户

【数据访问方式】
本文件不再使用 Tortoise ORM 的查询 API，
所有 SELECT 都直接写原生 SQL，通过 app/db/query.py 执行。
WHERE 条件里的值一律用 %s 占位符，由数据库驱动安全替换，避免 SQL 注入。

【一次请求大概怎么走】
前端 GET /api/v1/clients/queryPage?page=1&page_size=10
-> FastAPI 校验参数和登录 token
-> 进入 list_clients()
-> 拼出 SELECT ... FROM client，交给 MySQL 执行
-> 把结果包装成统一 JSON 返回给前端
"""

# APIRouter：创建本文件专属的“小路由表”，把函数登记成 URL 接口
# HTTPException：主动返回 HTTP 错误，例如客户不存在时返回 404
# Query：声明 URL 问号后面的查询参数，并设置默认值/范围校验
# status：HTTP 状态码常量，例如 404、422，避免手写数字
from fastapi import APIRouter, HTTPException, Query, status

# CurrentUser：一个依赖类型。函数参数写它，FastAPI 会先校验 token、查出当前用户
from app.api.deps import CurrentUser

# ApiResponse：统一响应格式；ok(...)：快速构造 {code:0, message, data} 成功响应
from app.core.responses import ApiResponse, ok

# 原生 SQL 工具：fetch_all 查多行，fetch_one 查一行，execute 执行写入
from app.db.query import execute, fetch_all, fetch_one

# ClientCreate：新增客户的数据结构
# ClientOut：单个客户的返回结构；ClientPage：分页结构；ClientStats：统计结构
from app.schemas.client import ClientCreate, ClientOut, ClientPage, ClientStats

# 创建本文件专属的路由表，下面所有 @router.get / @router.post 都登记到它上面
router = APIRouter()

# 高净值客户门槛：AUM ≥ 1000 万元（单位：元）
# 单独定义成常量，以后想改门槛只改这一行
VIP_AUM_THRESHOLD = 10_000_000


# ============================================================
# 接口 1：GET /api/v1/clients/queryPage
# 作用：分页查询客户列表，支持关键字搜索、客户经理和风险评级筛选。
# 什么时候调用：打开“客户管理”页、点“查询”、翻页、改每页条数、点刷新。
# 返回：{code, message, data: {items, total, page, page_size}}
#
# 最终 URL：
#   /api/v1 + /clients + /queryPage = /api/v1/clients/queryPage
# 注：旧的 /clients 地址已停用，前端统一请求 /clients/queryPage。
# ============================================================
@router.get(
    "/queryPage",  # 固定子路径：最终地址 /api/v1/clients/queryPage
    response_model=ApiResponse[ClientPage],
    summary="分页查询客户列表",
)
# @router.get(
#     "",  # 空字符串：就用 /clients 这个路径本身，不再加子路径
#     response_model=ApiResponse[ClientPage],  # 告诉 FastAPI 成功时返回的数据结构
#     summary="分页查询客户列表",  # 只用于 /docs 文档里的标题
# )
async def list_clients(
    # current_user：必须登录。FastAPI 会先执行 deps.py 的校验，失败直接 401
    current_user: CurrentUser,
    # page：页码，从 URL 的 ?page=1 来；默认第 1 页，必须 ≥ 1
    page: int = Query(default=1, ge=1, description="页码"),
    # page_size：每页条数，从 ?page_size=10 来；默认 10，范围 1~100
    page_size: int = Query(default=10, ge=1, le=100, description="每页条数"),
    # keyword：可选关键字，从 ?keyword=张 来；不传就是 None
    keyword: str | None = Query(default=None, description="客户编号 / 姓名 / 手机号关键字"),
    # manager：可选客户经理筛选，从 ?manager=陈静 来；不传就是 None
    manager: str | None = Query(default=None, description="客户经理精确筛选"),
    # risk_level：可选风险评级筛选，从 ?risk_level=稳健型 来；不传就是 None
    risk_level: str | None = Query(default=None, description="风险评级精确筛选"),
) -> ApiResponse[ClientPage]:
    # 1. 准备 WHERE 条件和参数。
    #    where 里只放 SQL 片段（固定字符串），params 里放用户传入的值。
    #    先放一个 1=1，后面统一用 AND 追加，避免判断“这是不是第一个条件”。
    where = ["1=1"]
    params: list = []

    # 2. 关键字：客户编号、姓名、手机号任意一项包含关键字即可（OR）。
    #    %s 是占位符，%text% 作为参数传入，驱动会自动加引号并转义。
    if keyword and keyword.strip():
        text = f"%{keyword.strip()}%"
        where.append("(client_no LIKE %s OR name LIKE %s OR phone LIKE %s)")
        params.extend([text, text, text])

    # 3. 客户经理：精确匹配，追加 AND manager = %s
    if manager and manager.strip():
        where.append("manager = %s")
        params.append(manager.strip())

    # 4. 风险评级：精确匹配，追加 AND risk_level = %s
    if risk_level and risk_level.strip():
        where.append("risk_level = %s")
        params.append(risk_level.strip())

    # 把所有条件用 AND 拼成一段 SQL，例如：
    # 1=1 AND (client_no LIKE %s OR ...) AND manager = %s
    where_sql = " AND ".join(where)

    # 5. 先查总条数，给前端分页组件算总页数。
    # 等价 SQL：SELECT COUNT(*) AS total FROM client WHERE ...
    count_row = await fetch_one(
        f"SELECT COUNT(*) AS total FROM client WHERE {where_sql}",
        params,
    )
    total = int(count_row["total"] or 0) if count_row else 0

    # 6. 再查当前页的具体数据。
    #    ORDER BY aum DESC：按 AUM 从高到低
    #    LIMIT %s OFFSET %s：每页多少条、跳过前面多少条
    # 等价 SQL：
    # SELECT * FROM client
    # WHERE ...
    # ORDER BY aum DESC
    # LIMIT page_size OFFSET (page - 1) * page_size
    item_rows = await fetch_all(
        "SELECT * FROM client "
        f"WHERE {where_sql} "
        "ORDER BY aum DESC LIMIT %s OFFSET %s",
        [*params, page_size, (page - 1) * page_size],
    )

    # 7. 把数据库返回的 dict 转成前端需要的分页结构。
    #    ClientOut.model_validate(row)：从 dict 中挑出安全字段。
    #    ClientPage：把 items/total/page/page_size 打包在一起。
    data = ClientPage(
        items=[ClientOut.model_validate(row) for row in item_rows],
        total=total,
        page=page,
        page_size=page_size,
    )

    # 8. 用统一格式返回：{code:0, message:"操作成功", data:{...}}
    return ok(data)


# ============================================================
# 接口 2：POST /api/v1/clients/createClient
# 作用：新增一位客户，写入 MySQL 的 client 表。
# 什么时候调用：前端客户管理页点“新增客户”保存后。
# 请求体：ClientCreate（客户编号、姓名、经理、评级、AUM 等）
# 返回：新增后的客户信息
# ============================================================
@router.post(
    "/createClient",
    response_model=ApiResponse[ClientOut],
    status_code=status.HTTP_201_CREATED,
    summary="新增客户",
)
async def create_client(payload: ClientCreate, current_user: CurrentUser) -> ApiResponse[ClientOut]:
    # 1. 检查客户编号是否重复
    existing = await fetch_one(
        "SELECT id FROM client WHERE client_no = %s LIMIT 1",
        [payload.client_no],
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="客户编号已存在，请更换",
        )

    # 2. 插入客户
    #    created_at / updated_at 由数据库 NOW(6) 生成
    await execute(
        "INSERT INTO client "
        "(client_no, name, gender, phone, manager, risk_level, aum, products, status, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
        [
            payload.client_no,
            payload.name,
            payload.gender,
            payload.phone,
            payload.manager,
            payload.risk_level,
            payload.aum,
            payload.products,
            payload.status,
        ],
    )

    # 3. 查回刚插入的数据，按统一结构返回
    row = await fetch_one(
        "SELECT * FROM client WHERE client_no = %s LIMIT 1",
        [payload.client_no],
    )
    return ok(ClientOut.model_validate(row), "新增客户成功")


# ============================================================
# 接口 3：GET /api/v1/clients/queryStats
# 作用：给工作台/统计卡片提供数据——客户总数、AUM 总额、
#       客户经理人数、高净值客户数。
# ============================================================
@router.get(
    "/queryStats",
    response_model=ApiResponse[ClientStats],
    summary="客户概览统计",
)
async def client_stats(current_user: CurrentUser) -> ApiResponse[ClientStats]:
    # 1. 客户总数
    # SQL：SELECT COUNT(*) AS total FROM client
    total_row = await fetch_one("SELECT COUNT(*) AS total FROM client")
    total = int(total_row["total"] or 0) if total_row else 0

    # 2. AUM 总额
    # SQL：SELECT COALESCE(SUM(aum), 0) AS total_aum FROM client
    # COALESCE 防止表里没有记录时 SUM 返回 NULL。
    aum_row = await fetch_one(
        "SELECT COALESCE(SUM(aum), 0) AS total_aum FROM client"
    )
    total_aum = float(aum_row["total_aum"] or 0) if aum_row else 0.0

    # 3. 客户经理人数
    # SQL：SELECT COUNT(DISTINCT manager) AS manager_count
    #      FROM client WHERE manager IS NOT NULL AND manager <> ''
    manager_row = await fetch_one(
        "SELECT COUNT(DISTINCT manager) AS manager_count "
        "FROM client WHERE manager IS NOT NULL AND manager <> ''"
    )
    manager_count = int(manager_row["manager_count"] or 0) if manager_row else 0

    # 4. 高净值客户数（AUM ≥ 1000 万）
    # SQL：SELECT COUNT(*) AS vip_count FROM client WHERE aum >= %s
    # %s 的值由第二个参数传入，不要自己拼字符串。
    vip_row = await fetch_one(
        "SELECT COUNT(*) AS vip_count FROM client WHERE aum >= %s",
        [VIP_AUM_THRESHOLD],
    )
    vip_count = int(vip_row["vip_count"] or 0) if vip_row else 0

    # 5. 组装统计结果
    data = ClientStats(
        total=total,
        total_aum=round(total_aum, 2),  # 金额保留两位小数
        manager_count=manager_count,
        vip_count=vip_count,
    )
    return ok(data)


# ============================================================
# 接口 4：GET /api/v1/clients/queryManagers
# 作用：给前端“客户经理”下拉框提供选项列表。
# ============================================================
@router.get(
    "/queryManagers",
    response_model=ApiResponse[list[str]],
    summary="客户经理选项",
)
async def list_managers(current_user: CurrentUser) -> ApiResponse[list[str]]:
    # SQL：SELECT DISTINCT manager FROM client
    #      WHERE manager IS NOT NULL AND manager <> ''
    #      ORDER BY manager
    # DISTINCT 去重；ORDER BY 让下拉框顺序稳定。
    rows = await fetch_all(
        "SELECT DISTINCT manager FROM client "
        "WHERE manager IS NOT NULL AND manager <> '' "
        "ORDER BY manager"
    )

    # rows 是 [{"manager": "周航"}, ...]，取出每一行的 manager 组成列表。
    return ok([row["manager"] for row in rows])


# ============================================================
# 接口 5：GET /api/v1/clients/queryClient/{client_id}
# 作用：根据客户 id 查询单个客户详情。
# 例子：GET /api/v1/clients/queryClient/3，client_id 就是 3。
# ============================================================
@router.get(
    "/queryClient/{client_id}",  # {client_id} 是路径参数，会从 URL 路径里取值
    response_model=ApiResponse[ClientOut],
    summary="查询客户详情",
)
async def get_client(client_id: int, current_user: CurrentUser) -> ApiResponse[ClientOut]:
    # client_id: int 表示 FastAPI 会自动把 URL 里的字符串转成整数。
    # 如果访问 /clients/queryClient/abc，转不成 int，会自动返回 422。
    # SQL：SELECT * FROM client WHERE id = %s LIMIT 1
    row = await fetch_one(
        "SELECT * FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )

    # 查不到就返回 404，而不是返回 null 让前端猜。
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="客户不存在")

    # 查到就转成 ClientOut（只含安全字段），再用统一格式返回。
    return ok(ClientOut.model_validate(row))



# ============================================================
# 接口 6：DELETE /api/v1/clients/deleteClient/{client_id}
# 作用：按客户 id 删除客户。
# 什么时候调用：前端客户管理页点“删除”并确认后。
# 返回：被删除的客户信息。
#
# 说明：DELETE 只返回受影响行数，不返回被删的那一行；
#       所以要先 SELECT 查出客户，再 DELETE，最后返回删除前的数据。
# ============================================================
@router.delete(
    "/deleteClient/{client_id}",  # 路径参数；最终 URL 是 /api/v1/clients/deleteClient/3
    response_model=ApiResponse[ClientOut],
    summary="删除客户",
)
async def delete_client(client_id: int, current_user: CurrentUser) -> ApiResponse[ClientOut]:
    # 1. 先查客户是否存在
    # SQL：SELECT * FROM client WHERE id = %s LIMIT 1
    row = await fetch_one(
        "SELECT * FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="客户不存在",
        )

    # 2. 执行删除；affected 是受影响行数
    # SQL：DELETE FROM client WHERE id = %s LIMIT 1
    affected = await execute(
        "DELETE FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    if affected == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="客户不存在",
        )

    # 3. 返回删除前的客户信息，前端可以用它提示“已删除某某”
    return ok(ClientOut.model_validate(row), "删除客户成功")

















# ============================================================
# 接口 7：POST /api/v1/clients/modifyClient/{client_id}
# 作用：修改客户信息，写入 MySQL 的 client 表。
# 什么时候调用：前端“修改客户”页面点“保存修改”后。
# 请求体：ClientCreate（客户编号、姓名、经理、评级、AUM 等）
# 返回：修改后的客户信息
# ============================================================
@router.post(
    "/modifyClient/{client_id}",  # 路径参数；最终 URL 是 /api/v1/clients/modifyClient/3
    response_model=ApiResponse[ClientOut],
    summary="修改客户",
)
async def modify_client(
    client_id: int,
    payload: ClientCreate,
    current_user: CurrentUser,
) -> ApiResponse[ClientOut]:
    # 1. 更新客户信息；updated_at 由数据库 NOW(6) 生成
    #    注意：WHERE id = %s 不能少，否则会更新整张表。
    # SQL：UPDATE client SET ... WHERE id = %s
    await execute(
        "UPDATE client "
        "SET client_no = %s, name = %s, gender = %s, phone = %s, "
        "manager = %s, risk_level = %s, aum = %s, products = %s, "
        "status = %s, updated_at = NOW(6) "
        "WHERE id = %s",
        [
            payload.client_no,
            payload.name,
            payload.gender,
            payload.phone,
            payload.manager,
            payload.risk_level,
            payload.aum,
            payload.products,
            payload.status,
            client_id,
        ],
    )

    # 2. 查回修改后的客户信息，按统一结构返回
    # SQL：SELECT * FROM client WHERE id = %s LIMIT 1
    row = await fetch_one(
        "SELECT * FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    return ok(ClientOut.model_validate(row), "修改客户成功")
