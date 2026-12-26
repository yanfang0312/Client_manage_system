"""
客户接口：分页、增、删、查、改、客户经理下拉查询、统计
关于客户经理：client.manager_id 现在保存经理业务编号，例如 M20260001，并外键关联 manager.manager_id
新增客户持仓详情页面
"""

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser
from app.core.responses import ApiResponse, ok
from app.db.query import execute, fetch_all, fetch_one
from app.schemas.client import ClientCreate, ClientOut, ClientPage, ClientStats
from app.schemas.manager import ManagerOption

from app.schemas.holdings import (
    ClientHoldingCreate,
    ClientHoldingItem,
    ClientHoldingUpdate,
    ClientHoldings,
)

router = APIRouter()

VIP_AUM_THRESHOLD = 10_000_000


async def ensure_manager_exists(manager_id: str) -> None:
    row = await fetch_one(
        "SELECT manager_id FROM manager WHERE manager_id = %s LIMIT 1",
        [manager_id],
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="客户经理不存在",
        )


async def sync_client_holdings_summary(client_id: int) -> None:
    await execute(
        "UPDATE client SET "
        "aum = (SELECT COALESCE(SUM(holding_amount), 0) FROM client_holding "
        "WHERE client_id = %s AND status = '持有中'), "
        "products = (SELECT COALESCE(GROUP_CONCAT(p.name ORDER BY p.id SEPARATOR ','), '') "
        "FROM client_holding h JOIN product p ON p.id = h.product_id "
        "WHERE h.client_id = %s AND h.status = '持有中'), "
        "updated_at = NOW(6) "
        "WHERE id = %s",
        [client_id, client_id, client_id],
    )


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
    manager_id: str | None = Query(default=None, description="客户经理业务编号筛选"),
    risk_level: str | None = Query(default=None, description="风险评级精确筛选"),
) -> ApiResponse[ClientPage]:
    # 动态拼接 WHERE；用户输入全部通过 params 传参
    where = ["1=1"]
    params: list = []

    if keyword and keyword.strip():
        text = f"%{keyword.strip()}%"
        where.append("(c.client_no LIKE %s OR c.name LIKE %s OR c.phone LIKE %s)")
        params.extend([text, text, text])

    if manager_id:
        where.append("c.manager_id = %s")
        params.append(manager_id)

    if risk_level and risk_level.strip():
        where.append("c.risk_level = %s")
        params.append(risk_level.strip())

    where_sql = " AND ".join(where)

    # 先查总数，再查当前页
    count_row = await fetch_one(
        f"SELECT COUNT(*) AS total FROM client c WHERE {where_sql}",
        params,
    )
    total = int(count_row["total"] or 0) if count_row else 0

    item_rows = await fetch_all(
        "SELECT c.*, m.name AS manager "
        "FROM client c JOIN manager m ON m.manager_id = c.manager_id "
        f"WHERE {where_sql} "
        "ORDER BY c.aum DESC LIMIT %s OFFSET %s",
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

    await ensure_manager_exists(payload.manager_id)

    await execute(
        "INSERT INTO client "
        "(client_no, name, gender, phone, manager_id, risk_level, aum, products, status, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
        [
            payload.client_no,
            payload.name,
            payload.gender,
            payload.phone,
            payload.manager_id,
            payload.risk_level,
            payload.aum,
            payload.products,
            payload.status,
        ],
    )

    row = await fetch_one(
        "SELECT c.*, m.name AS manager "
        "FROM client c JOIN manager m ON m.manager_id = c.manager_id "
        "WHERE c.client_no = %s LIMIT 1",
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
        "SELECT c.*, m.name AS manager "
        "FROM client c JOIN manager m ON m.manager_id = c.manager_id "
        "WHERE c.id = %s LIMIT 1",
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
        "SELECT c.*, m.name AS manager "
        "FROM client c JOIN manager m ON m.manager_id = c.manager_id "
        "WHERE c.id = %s LIMIT 1",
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

    await ensure_manager_exists(payload.manager_id)

    # WHERE id 必须保留，否则会更新整张表
    await execute(
        "UPDATE client "
        "SET client_no = %s, name = %s, gender = %s, phone = %s, "
        "manager_id = %s, risk_level = %s, aum = %s, products = %s, "
        "status = %s, updated_at = NOW(6) "
        "WHERE id = %s",
        [
            payload.client_no,
            payload.name,
            payload.gender,
            payload.phone,
            payload.manager_id,
            payload.risk_level,
            payload.aum,
            payload.products,
            payload.status,
            client_id,
        ],
    )

    row = await fetch_one(
        "SELECT c.*, m.name AS manager "
        "FROM client c JOIN manager m ON m.manager_id = c.manager_id "
        "WHERE c.id = %s LIMIT 1",
        [client_id],
    )
    return ok(ClientOut.model_validate(row), "修改客户成功")


# 客户经理选项
@router.get(
    "/queryManagers",
    response_model=ApiResponse[list[ManagerOption]],
    summary="客户经理选项",
)
async def list_managers(current_user: CurrentUser) -> ApiResponse[list[ManagerOption]]:
    rows = await fetch_all(
        "SELECT manager_id, name FROM manager "
        "WHERE manager_id IS NOT NULL AND manager_id <> '' "
        "ORDER BY name"
    )

    return ok([ManagerOption.model_validate(row) for row in rows])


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
        "SELECT COUNT(DISTINCT manager_id) AS manager_count FROM client"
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



"""
=======================================================================================
"""

#客户持仓明细
@router.get(
    "/queryHoldings/{client_id}",
    response_model=ApiResponse[ClientHoldings],
    summary="查询客户持仓明细",
)
async def get_client_holdings(
    client_id: int,
    current_user: CurrentUser,
) -> ApiResponse[ClientHoldings]:
    client_row = await fetch_one(
        "SELECT id, name FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    if client_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="客户不存在",
        )

    rows = await fetch_all(
        "SELECT h.id, h.product_id, p.product_code, p.name AS product_name, "
        "p.category, p.risk_level, h.holding_amount, h.buy_date, "
        "h.status, h.remark "
        "FROM client_holding h "
        "JOIN product p ON p.id = h.product_id "
        "WHERE h.client_id = %s "
        "ORDER BY h.holding_amount DESC",
        [client_id],
    )

    items = [ClientHoldingItem.model_validate(row) for row in rows]

    return ok(
        ClientHoldings(
            client_id=client_row["id"],
            client_name=client_row["name"],
            total_amount=round(sum(item.holding_amount for item in items), 2),
            items=items,
        )
    )


# 修改客户持仓
@router.post(
    "/modifyHolding/{client_id}/{holding_id}",
    response_model=ApiResponse[ClientHoldingItem],
    summary="修改客户持仓",
)
async def modify_client_holding(
    client_id: int,
    holding_id: int,
    payload: ClientHoldingUpdate,
    current_user: CurrentUser,
) -> ApiResponse[ClientHoldingItem]:
    existing = await fetch_one(
        "SELECT id FROM client_holding "
        "WHERE id = %s AND client_id = %s LIMIT 1",
        [holding_id, client_id],
    )
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="持仓记录不存在",
        )

    product_row = await fetch_one(
        "SELECT id FROM product WHERE id = %s LIMIT 1",
        [payload.product_id],
    )
    if product_row is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="产品不存在",
        )

    duplicate = await fetch_one(
        "SELECT id FROM client_holding "
        "WHERE client_id = %s AND product_id = %s AND id <> %s LIMIT 1",
        [client_id, payload.product_id, holding_id],
    )
    if duplicate is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该客户已持有该产品",
        )

    await execute(
        "UPDATE client_holding "
        "SET product_id = %s, holding_amount = %s, buy_date = %s, "
        "status = %s, remark = %s, updated_at = NOW(6) "
        "WHERE id = %s AND client_id = %s",
        [
            payload.product_id,
            payload.holding_amount,
            payload.buy_date,
            payload.status,
            payload.remark,
            holding_id,
            client_id,
        ],
    )
    await sync_client_holdings_summary(client_id)

    row = await fetch_one(
        "SELECT h.id, h.product_id, p.product_code, p.name AS product_name, "
        "p.category, p.risk_level, h.holding_amount, h.buy_date, "
        "h.status, h.remark "
        "FROM client_holding h "
        "JOIN product p ON p.id = h.product_id "
        "WHERE h.id = %s AND h.client_id = %s LIMIT 1",
        [holding_id, client_id],
    )

    return ok(ClientHoldingItem.model_validate(row), "修改持仓成功")


# 新增客户持仓
@router.post(
    "/createHolding/{client_id}",
    response_model=ApiResponse[ClientHoldingItem],
    status_code=status.HTTP_201_CREATED,
    summary="新增客户持仓",
)
async def create_client_holding(
    client_id: int,
    payload: ClientHoldingCreate,
    current_user: CurrentUser,
) -> ApiResponse[ClientHoldingItem]:
    client_row = await fetch_one(
        "SELECT id FROM client WHERE id = %s LIMIT 1",
        [client_id],
    )
    if client_row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="客户不存在",
        )

    product_row = await fetch_one(
        "SELECT id FROM product WHERE id = %s LIMIT 1",
        [payload.product_id],
    )
    if product_row is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="产品不存在",
        )

    existing = await fetch_one(
        "SELECT id FROM client_holding "
        "WHERE client_id = %s AND product_id = %s LIMIT 1",
        [client_id, payload.product_id],
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该客户已持有该产品",
        )

    await execute(
        "INSERT INTO client_holding "
        "(client_id, product_id, holding_amount, buy_date, status, remark, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
        [
            client_id,
            payload.product_id,
            payload.holding_amount,
            payload.buy_date,
            payload.status,
            payload.remark,
        ],
    )
    await sync_client_holdings_summary(client_id)

    row = await fetch_one(
        "SELECT h.id, h.product_id, p.product_code, p.name AS product_name, "
        "p.category, p.risk_level, h.holding_amount, h.buy_date, "
        "h.status, h.remark "
        "FROM client_holding h "
        "JOIN product p ON p.id = h.product_id "
        "WHERE h.client_id = %s AND h.product_id = %s LIMIT 1",
        [client_id, payload.product_id],
    )

    return ok(ClientHoldingItem.model_validate(row), "新增持仓成功")


# 删除客户持仓
@router.delete(
    "/deleteHolding/{client_id}/{holding_id}",
    response_model=ApiResponse[ClientHoldingItem],
    summary="删除客户持仓",
)
async def delete_client_holding(
    client_id: int,
    holding_id: int,
    current_user: CurrentUser,
) -> ApiResponse[ClientHoldingItem]:
    row = await fetch_one(
        "SELECT h.id, h.product_id, p.product_code, p.name AS product_name, "
        "p.category, p.risk_level, h.holding_amount, h.buy_date, "
        "h.status, h.remark "
        "FROM client_holding h "
        "JOIN product p ON p.id = h.product_id "
        "WHERE h.id = %s AND h.client_id = %s LIMIT 1",
        [holding_id, client_id],
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="持仓记录不存在",
        )

    await execute(
        "DELETE FROM client_holding WHERE id = %s AND client_id = %s",
        [holding_id, client_id],
    )
    await sync_client_holdings_summary(client_id)

    return ok(ClientHoldingItem.model_validate(row), "删除持仓成功")
