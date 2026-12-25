"""
客户经理接口：分页、增、删、查、改、客户经理选项、统计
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
        keyword: str | None = Query(default=None, description="经理编号 / 姓名 / 手机号 / 邮箱关键字"),
        status_filter: str | None = Query(default=None, alias="status", description="经理状态")
) -> ApiResponse[ManagerPage]:

    where = ["1=1"]
    params: list = []

    if keyword and keyword.strip():
        text = f"%{keyword.strip()}%"
        where.append("(manager_no LIKE %s OR name LIKE %s OR phone LIKE %s OR email LIKE %s )")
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
        "ORDER BY manager_no DESC LIMIT %s OFFSET %s",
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
        "SELECT id FROM manager WHERE manager_no = %s LIMIT 1",
        [payload.manager_no]
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="经理编号已存在，请更换"
        )

    await execute(
        "INSERT INTO manager"
        "(manager_no, name, gender, phone, email, hire_date, status, remark, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
        [
            payload.manager_no,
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
        "SELECT * FROM manager WHERE manager_no = %s LIMIT 1",
        [payload.manager_no],
    )
    return ok(ManagerOut.model_validate(row), "新增经理成功")

# 按id删除经理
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

# 按id查询经理详情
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
