"""产品接口：分页查询、增、删、查、改、统计"""

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import CurrentUser
from app.core.responses import ApiResponse, ok
from app.db.query import execute, fetch_all, fetch_one
from app.schemas.product import ProductCreate, ProductModify, ProductOut, ProductPage, ProductStats

router = APIRouter()

# 分页查询产品
@router.get('/queryPage', response_model=ApiResponse[ProductPage], summary='分页查询产品列表')
async def list_products(
        current_user: CurrentUser,
        page: int = Query(default=1, ge=1, description='页码'),
        page_size: int = Query(default=10, ge=1, le=100, description='每页条数'),
        keyword: str | None = Query(default=None, description="产品代码 / 名称 / 发行机构关键字"),
        category: str | None = Query(default=None, description="产品类型"),
        risk_level: str | None = Query(default=None, description="风险等级"),
        status_filter: str | None = Query(default=None, alias="status", description="销售状态"),
) -> ApiResponse[ProductPage]:

    # 动态拼接 WHERE；用户输入通过 params 传参
    where: list[str] = ["1=1"]
    params: list = []

    if keyword:
        like = f"%{keyword.strip()}%"
        where.append("(product_code LIKE %s OR name LIKE %s OR issuer LIKE %s)")
        params.extend([like, like, like])

    if category:
        where.append("category = %s")
        params.append(category)

    if risk_level:
        where.append("risk_level = %s")
        params.append(risk_level)

    if status_filter:
        where.append("status = %s")
        params.append(status_filter)

    where_sql = " AND ".join(where)

    total_row = await fetch_one(
        f"SELECT COUNT(*) AS total FROM product WHERE {where_sql}",
        params,
    )
    total = int(total_row["total"] or 0) if total_row else 0

    offset = (page - 1) * page_size
    rows = await fetch_all(
        f"SELECT * FROM product WHERE {where_sql} "
        "ORDER BY id DESC LIMIT %s OFFSET %s",
        [*params, page_size, offset],
    )

    items = [ProductOut.model_validate(row) for row in rows]
    return ok(ProductPage(items=items, total=total, page=page, page_size=page_size))



# 新增产品
@router.post(
    "/createProduct",
    response_model=ApiResponse[ProductOut],
    status_code=status.HTTP_201_CREATED,
    summary="新增产品",
)
async def create_product(
    payload: ProductCreate,
    current_user: CurrentUser,
) -> ApiResponse[ProductOut]:
    # 产品代码必须唯一
    existing = await fetch_one(
        "SELECT id FROM product WHERE product_code = %s LIMIT 1",
        [payload.product_code],
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="产品代码已存在，请更换",
        )

    await execute(
        "INSERT INTO product "
        "(product_code, name, category, risk_level, min_amount, expected_return, "
        "term, issuer, status, description, created_at, updated_at) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6), NOW(6))",
        [
            payload.product_code,
            payload.name,
            payload.category,
            payload.risk_level,
            payload.min_amount,
            payload.expected_return,
            payload.term,
            payload.issuer,
            payload.status,
            payload.description,
        ],
    )

    row = await fetch_one(
        "SELECT * FROM product WHERE product_code = %s LIMIT 1",
        [payload.product_code],
    )
    return ok(ProductOut.model_validate(row), "新增产品成功")



# 删除产品
@router.delete(
    "/deleteProduct/{product_id}",
    response_model=ApiResponse[ProductOut],
    summary="删除产品",
)
async def delete_product(
    product_id: int,
    current_user: CurrentUser,
) -> ApiResponse[ProductOut]:
    # DELETE 不返回被删记录，先查询再删除
    row = await fetch_one(
        "SELECT * FROM product WHERE id = %s LIMIT 1",
        [product_id],
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )

    affected = await execute(
        "DELETE FROM product WHERE id = %s LIMIT 1",
        [product_id],
    )
    if affected == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )

    return ok(ProductOut.model_validate(row), "删除产品成功")



# 查询产品详情
@router.get(
    "/queryProduct/{product_id}",
    response_model=ApiResponse[ProductOut],
    summary="查询产品详情",
)
async def get_product(
    product_id: int,
    current_user: CurrentUser,
) -> ApiResponse[ProductOut]:
    row = await fetch_one(
        "SELECT * FROM product WHERE id = %s LIMIT 1",
        [product_id],
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )
    return ok(ProductOut.model_validate(row))



# 修改产品
@router.post(
    "/modifyProduct/{product_id}",
    response_model=ApiResponse[ProductOut],
    summary="修改产品",
)
async def modify_product(
    product_id: int,
    payload: ProductModify,
    current_user: CurrentUser,
) -> ApiResponse[ProductOut]:
    # 先确认产品存在；修改时不允许改产品代码
    existing = await fetch_one(
        "SELECT id FROM product WHERE id = %s LIMIT 1",
        [product_id],
    )
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="产品不存在",
        )

    await execute(
        "UPDATE product SET name = %s, category = %s, risk_level = %s, "
        "min_amount = %s, expected_return = %s, term = %s, issuer = %s, "
        "status = %s, description = %s, updated_at = NOW(6) "
        "WHERE id = %s",
        [
            payload.name,
            payload.category,
            payload.risk_level,
            payload.min_amount,
            payload.expected_return,
            payload.term,
            payload.issuer,
            payload.status,
            payload.description,
            product_id,
        ],
    )

    row = await fetch_one(
        "SELECT * FROM product WHERE id = %s LIMIT 1",
        [product_id],
    )
    return ok(ProductOut.model_validate(row), "修改产品成功")



# 产品概览统计
@router.get('/queryStats', response_model=ApiResponse[ProductStats], summary='产品概览统计')
async def product_stats(current_user: CurrentUser) -> ApiResponse[ProductStats]:
    total_row = await fetch_one("SELECT COUNT(*) AS total FROM product")
    total = int(total_row["total"] or 0) if total_row else 0

    on_sale_row = await fetch_one(
        "SELECT COUNT(*) AS on_sale_count FROM product WHERE status = %s",
        ["在售"],
    )
    on_sale_count = int(on_sale_row["on_sale_count"] or 0) if on_sale_row else 0

    high_risk_row = await fetch_one(
        "SELECT COUNT(*) AS high_risk_count FROM product WHERE risk_level IN (%s, %s)",
        ["成长型", "进取型"],
    )
    high_risk_count = int(high_risk_row["high_risk_count"] or 0) if high_risk_row else 0

    return ok(
        ProductStats(
            total=total,
            on_sale_count=on_sale_count,
            high_risk_count=high_risk_count,
        )
    )
