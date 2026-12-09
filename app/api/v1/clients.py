"""客户接口：列表、统计、客户经理选项、详情。

【本文件四个接口】
- GET /clients            分页 + 搜索客户列表
- GET /clients/stats      客户概览统计（含 AUM 总额）
- GET /clients/managers   客户经理下拉选项
- GET /clients/{id}       客户详情
"""

from fastapi import APIRouter, HTTPException, Query, status
from tortoise.expressions import Q

from app.api.deps import CurrentUser
from app.core.responses import ApiResponse, ok
from app.models.client import Client
from app.schemas.client import ClientOut, ClientPage, ClientStats

router = APIRouter()

# AUM ≥ 100 万元视为高净值客户
VIP_AUM_THRESHOLD = 1_000_000


@router.get(
    "",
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
    # 先构造查询，这时还没有真正访问数据库
    query = Client.all()

    if keyword and keyword.strip():
        text = keyword.strip()
        # 客户编号、姓名、手机号任意一项包含关键字即可（OR）
        query = query.filter(
            Q(client_no__icontains=text)
            | Q(name__icontains=text)
            | Q(phone__icontains=text)
        )

    if manager and manager.strip():
        query = query.filter(manager=manager.strip())

    if risk_level and risk_level.strip():
        query = query.filter(risk_level=risk_level.strip())

    total = await query.count()

    # 按 AUM 从高到低排列，方便优先看到高净值客户
    items = (
        await query.order_by("-aum")
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    data = ClientPage(
        items=[ClientOut.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )
    return ok(data)


@router.get(
    "/stats",
    response_model=ApiResponse[ClientStats],
    summary="客户概览统计",
)
async def client_stats(current_user: CurrentUser) -> ApiResponse[ClientStats]:
    total = await Client.all().count()
    # 当前 Tortoise 版本没有 QuerySet.sum，直接取出 AUM 在 Python 里求和。
    # 客户量很大时可改为 SQL 聚合或单独的统计表。
    aum_values = await Client.all().values_list("aum", flat=True)
    total_aum = sum(float(value or 0) for value in aum_values)
    # 先取出全部经理名，再在 Python 里用 set 去重，避免 DISTINCT 与默认排序冲突
    manager_names = await Client.all().values_list("manager", flat=True)
    vip_count = await Client.filter(aum__gte=VIP_AUM_THRESHOLD).count()

    data = ClientStats(
        total=total,
        total_aum=round(total_aum, 2),
        manager_count=len({name for name in manager_names if name}),
        vip_count=vip_count,
    )
    return ok(data)


@router.get(
    "/managers",
    response_model=ApiResponse[list[str]],
    summary="客户经理选项",
)
async def list_managers(current_user: CurrentUser) -> ApiResponse[list[str]]:
    manager_names = await Client.all().values_list("manager", flat=True)
    return ok(sorted({name for name in manager_names if name}))


# 注意：/stats、/managers 是固定路径，必须写在 /{client_id} 前面，
# 否则 FastAPI 会把 "stats" 当成客户 id，导致 422。
@router.get(
    "/{client_id}",
    response_model=ApiResponse[ClientOut],
    summary="查询客户详情",
)
async def get_client(client_id: int, current_user: CurrentUser) -> ApiResponse[ClientOut]:
    client = await Client.get_or_none(id=client_id)
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="客户不存在")
    return ok(ClientOut.model_validate(client))
