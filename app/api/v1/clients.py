"""
客户接口：分页、增、删、查、改、客户经理下拉查询、统计
"""

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser
from app.core.responses import ApiResponse, ok
from app.db.query import execute, fetch_all, fetch_one
from app.schemas.client import ClientCreate, ClientOut, ClientPage, ClientStats

router = APIRouter()

VIP_AUM_THRESHOLD = 10_000_000


# 分页查询客户列表
@router.get(
    "/queryPage",
    response_model=ApiResponse[ClientPage],
    summary="分页查询客户列表",
)
async def list_clients(
    current_user: CurrentUser,
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=10, ge=1, le=100, description="每页条数"),
    keyword: str | None = Query(default=None, description="客户编号 / 姓名 / 手机号关键字"),
    manager: str | None = Query(default=None, description="客户经理精确筛选"),
    risk_level: str | None = Query(default=None, description="风险评级精确筛选"),
) -> ApiResponse[ClientPage]:
    # 动态拼接 WHERE；用户输入全部通过 params 传参
    where = ["1=1"]
    params: list = []

    if keyword and keyword.strip():
        text = f"%{keyword.strip()}%"
        where.append("(client_no LIKE %s OR name LIKE %s OR phone LIKE %s)")
        params.extend([text, text, text])

    if manager and manager.strip():
        where.append("manager = %s")
        params.append(manager.strip())

    if risk_level and risk_level.strip():
        where.append("risk_level = %s")
        params.append(risk_level.strip())

    where_sql = " AND ".join(where)

    # 先查总数，再查当前页
    count_row = await fetch_one(
        f"SELECT COUNT(*) AS total FROM client WHERE {where_sql}",
        params,
    )
    total = int(count_row["total"] or 0) if count_row else 0

    item_rows = await fetch_all(
        "SELECT * FROM client "
        f"WHERE {where_sql} "
        "ORDER BY aum DESC LIMIT %s OFFSET %s",
        [*params, page_size, (page - 1) * page_size],
    )

    data = ClientPage(
        items=[ClientOut.model_validate(row) for row in item_rows],
        total=total,
        page=page,
        page_size=page_size,
    )

    return ok(data)


# 新增客户
@router.post(
    "/createClient",
    response_model=ApiResponse[ClientOut],
    status_code=status.HTTP_201_CREATED,
    summary="新增客户",
)
async def create_client(payload: ClientCreate, current_user: CurrentUser) -> ApiResponse[ClientOut]:
    existing = await fetch_one(
        "SELECT id FROM client WHERE client_no = %s LIMIT 1",
        [payload.client_no],
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="客户编号已存在，请更换客户id",
        )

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

    row = await fetch_one(
        "SELECT * FROM client WHERE client_no = %s LIMIT 1",
        [payload.client_no],
    )
    return ok(ClientOut.model_validate(row), "新增客户成功")


# 按id删除客户
@router.delete(
    "/deleteClient/{client_id}",
    response_model=ApiResponse[ClientOut],
    summary="删除客户",
)
async def delete_client(client_id: int, current_user: CurrentUser) -> ApiResponse[ClientOut]:
    # DELETE 不返回被删记录，先查询再删除
    row = await fetch_one(
        "SELECT * FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="客户不存在",
        )

    affected = await execute(
        "DELETE FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    if affected == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="客户不存在",
        )

    return ok(ClientOut.model_validate(row), "删除客户成功")


# 按id查询客户详情
@router.get(
    "/queryClient/{client_id}",
    response_model=ApiResponse[ClientOut],
    summary="查询客户详情",
)
async def get_client(client_id: int, current_user: CurrentUser) -> ApiResponse[ClientOut]:
    row = await fetch_one(
        "SELECT * FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )

    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="客户不存在")

    return ok(ClientOut.model_validate(row))


# 按id修改客户
@router.post(
    "/modifyClient/{client_id}",
    response_model=ApiResponse[ClientOut],
    summary="修改客户",
)
async def modify_client(
    client_id: int,
    payload: ClientCreate,
    current_user: CurrentUser,
) -> ApiResponse[ClientOut]:

    # WHERE id 必须保留，否则会更新整张表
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

    row = await fetch_one(
        "SELECT * FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    return ok(ClientOut.model_validate(row), "修改客户成功")


# 客户经理选项
@router.get(
    "/queryManagers",
    response_model=ApiResponse[list[str]],
    summary="客户经理选项",
)
async def list_managers(current_user: CurrentUser) -> ApiResponse[list[str]]:
    rows = await fetch_all(
        "SELECT DISTINCT manager FROM client "
        "WHERE manager IS NOT NULL AND manager <> '' "
        "ORDER BY manager"
    )

    return ok([row["manager"] for row in rows])


# 客户概览统计
@router.get(
    "/queryStats",
    response_model=ApiResponse[ClientStats],
    summary="客户概览统计",
)
async def client_stats(current_user: CurrentUser) -> ApiResponse[ClientStats]:
    total_row = await fetch_one("SELECT COUNT(*) AS total FROM client")
    total = int(total_row["total"] or 0) if total_row else 0

    aum_row = await fetch_one(
        "SELECT COALESCE(SUM(aum), 0) AS total_aum FROM client"
    )
    total_aum = float(aum_row["total_aum"] or 0) if aum_row else 0.0

    manager_row = await fetch_one(
        "SELECT COUNT(DISTINCT manager) AS manager_count "
        "FROM client WHERE manager IS NOT NULL AND manager <> ''"
    )
    manager_count = int(manager_row["manager_count"] or 0) if manager_row else 0

    follow_up_row = await fetch_one(
        "SELECT COUNT(*) AS follow_up_count FROM client WHERE status = %s",
        ["待跟进"],
    )
    follow_up_count = int(follow_up_row["follow_up_count"] or 0) if follow_up_row else 0

    vip_row = await fetch_one(
        "SELECT COUNT(*) AS vip_count FROM client WHERE aum >= %s",
        [VIP_AUM_THRESHOLD],
    )
    vip_count = int(vip_row["vip_count"] or 0) if vip_row else 0

    data = ClientStats(
        total=total,
        total_aum=round(total_aum, 2),
        manager_count=manager_count,
        follow_up_count=follow_up_count,
        vip_count=vip_count,
    )
    return ok(data)