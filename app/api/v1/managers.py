"""
客户经理接口：分页查询、增、删、查、改、统计
"""

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser
from app.core.responses import ApiResponse, ok
from app.db.query import execute, fetch_all, fetch_one
from app.schemas.manager import ManagerCreate, ManagerModify, ManagerOut, ManagerPage, ManagerStats

router = APIRouter()

# 分页查询经理列表
@router.get(
    "/queryPage",
    response_model=ApiResponse[ManagerPage],
    summary="分页查询经理列表")
async def list_managers(
        current_user: CurrentUser,
        page: int = Query(default=1, ge=1, description="页码"),
        page_size: int = Query(default=10, ge=1, le=100, description="每页条数"),
        keyword: str | None = Query(default=None, description="经理ID / 姓名 / 手机号 / 邮箱关键字"),
        status_filter: str | None = Query(default=None, alias="status", description="经理状态")
) -> ApiResponse[ManagerPage]:

    where = ["1=1"]
    params: list = []

    if keyword and keyword.strip():
        text = f"%{keyword.strip()}%"
        where.append("(manager_id LIKE %s OR name LIKE %s OR phone LIKE %s OR email LIKE %s )")
        params.extend([text, text, text, text])

    if status_filter and status_filter.strip():
        where.append("status = %s")
        params.append(status_filter.strip())

    where_sql = " AND ".join(where)

    # 先查总数，再查当前页
    count_row = await fetch_one(
        f"SELECT COUNT(*) AS total FROM manager WHERE {where_sql}",
        params,
    )
    total = int(count_row["total"] or 0) if count_row else 0

    item_rows = await fetch_all(
        "SELECT * FROM manager "
        f"WHERE {where_sql} "
        "ORDER BY manager_id DESC LIMIT %s OFFSET %s",
        [*params, page_size, (page - 1) * page_size]
    )

    data = ManagerPage(
        items=[ManagerOut.model_validate(row) for row in item_rows],
        total=total,
        page=page,
        page_size=page_size,
    )

    return ok(data)



# 新增经理
@router.post(
    "/createManager",
    response_model=ApiResponse[ManagerOut],
    status_code=status.HTTP_201_CREATED,
)
async def create_manager(
        payload: ManagerCreate,
        current_user: CurrentUser,
) -> ApiResponse[ManagerOut]:
    existing = await fetch_one(
        "SELECT id FROM manager WHERE manager_id = %s LIMIT 1",
        [payload.manager_id]
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="经理ID已存在，请更换"
        )

    await execute(
        "INSERT INTO manager"
        "(manager_id, name, gender, phone, email, hire_date, status, remark, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
        [
            payload.manager_id,
            payload.name,
            payload.gender,
            payload.phone,
            payload.email,
            payload.hire_date,
            payload.status,
            payload.remark,
        ],
    )

    row = await fetch_one(
        "SELECT * FROM manager WHERE manager_id = %s LIMIT 1",
        [payload.manager_id],
    )
    return ok(ManagerOut.model_validate(row), "新增经理成功")



# 按自增id删除经理
@router.delete(
    "/deleteManager/{manager_id}",
    response_model=ApiResponse[ManagerOut],
    summary="删除经理",
)
async def delete_manager(manager_id: int, current_user: CurrentUser) -> ApiResponse[ManagerOut]:
    # DELETE 不返回被删记录，先查询再删除
    row = await fetch_one(
        "SELECT * FROM manager WHERE id = %s LIMIT 1",
        [manager_id],
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="经理不存在",
        )

    client_row = await fetch_one(
        "SELECT COUNT(*) AS total FROM client WHERE manager_id = %s",
        [row["manager_id"]],
    )
    client_total = int(client_row["total"] or 0) if client_row else 0
    if client_total > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="该客户经理名下还有客户，无法删除",
        )

    affected = await execute(
        "DELETE FROM manager WHERE id = %s LIMIT 1",
        [manager_id],
    )
    if affected == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="经理不存在",
        )

    return ok(ManagerOut.model_validate(row), "删除经理成功")



# 按自增id查询经理详情
@router.get(
    "/queryManager/{manager_id}",
    response_model=ApiResponse[ManagerOut],
    summary="查询经理详情",
)
async def get_manager(manager_id: int, current_user: CurrentUser) -> ApiResponse[ManagerOut]:
    row = await fetch_one(
        "SELECT * FROM manager WHERE id = %s LIMIT 1",
        [manager_id],
    )

    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="经理不存在")

    return ok(ManagerOut.model_validate(row))



# 按自增id查修改经理信息
@router.post(
    "/modifyManager/{manager_id}",
    response_model=ApiResponse[ManagerOut],
    summary="修改经理",
)
async def modify_manager(
    manager_id: int,
    payload: ManagerModify,
    current_user: CurrentUser,
) -> ApiResponse[ManagerOut]:
    existing = await fetch_one(
        "SELECT id FROM manager WHERE id = %s LIMIT 1",
        [manager_id],
    )
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="经理不存在",
        )

    await execute(
        "UPDATE manager SET name = %s, gender = %s, phone = %s, email = %s, "
        "hire_date = %s, status = %s, remark = %s, updated_at = NOW(6) "
        "WHERE id = %s",
        [
            payload.name,
            payload.gender,
            payload.phone,
            payload.email,
            payload.hire_date,
            payload.status,
            payload.remark,
            manager_id,
        ],
    )

    row = await fetch_one(
        "SELECT * FROM manager WHERE id = %s LIMIT 1",
        [manager_id],
    )
    return ok(ManagerOut.model_validate(row), "修改经理成功")



# 经理概览统计
@router.get(
    "/queryStats",
    response_model=ApiResponse[ManagerStats],
    summary="经理概览统计",
)
async def manager_stats(current_user: CurrentUser) -> ApiResponse[ManagerStats]:
    total_row = await fetch_one("SELECT COUNT(*) AS total FROM manager")
    total = int(total_row["total"] or 0) if total_row else 0

    active_row = await fetch_one(
        "SELECT COUNT(*) AS active_count FROM manager WHERE status = %s",
        ["在职"],
    )
    active_count = int(active_row["active_count"] or 0) if active_row else 0

    resigned_row = await fetch_one(
        "SELECT COUNT(*) AS resigned_count FROM manager WHERE status = %s",
        ["离职"],
    )
    resigned_count = int(resigned_row["resigned_count"] or 0) if resigned_row else 0

    disabled_row = await fetch_one(
        "SELECT COUNT(*) AS disabled_count FROM manager WHERE status = %s",
        ["停用"],
    )
    disabled_count = int(disabled_row["disabled_count"] or 0) if disabled_row else 0

    return ok(
        ManagerStats(
            total=total,
            active_count=active_count,
            resigned_count=resigned_count,
            disabled_count=disabled_count,
        )
    )