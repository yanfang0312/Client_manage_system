# 恒信银行 · 客户管理系统

一个面向银行客户经理的客户管理系统。

- 后端：FastAPI + 原生 SQL + MySQL + JWT（Tortoise 仅负责连接管理）
- 前端：Vue 3 + Vite + Element Plus + Pinia + Vue Router
- 数据访问：所有业务查询/写入均使用原生 SQL，见 `app/db/query.py`、`app/db/schema.py`
- 登录接口目前走本仓库的 `POST /api/v1/auth/login`，后续拿到正式接口后只需替换一处（见下文）

## 一、项目结构

```
Client_manage_system/
├── app/                          # 后端
│   ├── api/
│   │   ├── deps.py               # 当前登录用户依赖（解析 JWT）
│   │   └── v1/
│   │       ├── auth.py           # 登录 / 当前用户 / 退出
│   │       ├── clients.py        # 客户列表、统计、客户经理、详情
│   │       └── router.py         # v1 路由汇总
│   ├── core/
│   │   ├── config.py             # 读取 .env 配置
│   │   ├── exceptions.py         # 全局异常 → 统一响应
│   │   ├── responses.py          # { code, message, data } 统一响应
│   │   └── security.py           # 密码哈希 + JWT
│   ├── db/
│   │   ├── session.py            # 数据库连接与关闭
│   │   ├── query.py              # 原生 SQL 执行工具
│   │   ├── schema.py             # 原生建表 DDL
│   │   └── seed.py               # 管理员、演示客户
│   ├── models/                   # 数据模型（字段参考/对象构造）
│   ├── schemas/                  # Pydantic 请求/响应结构
│   ├── services/
│   │   └── auth_service.py       # 登录校验逻辑（换接口改这里）
│   └── main.py                   # FastAPI 应用
├── frontend/                     # 前端
│   └── src/
│       ├── api/                  # request 封装、auth、client
│       ├── components/           # BrandLogo
│       ├── layouts/              # MainLayout 主框架
│       ├── router/               # 路由与登录守卫
│       ├── stores/               # Pinia 用户状态
│       ├── styles/               # 全局样式
│       ├── utils/                # 本地存储、金额/日期格式化
│       └── views/
│           ├── LoginView.vue     # ★ 登录页
│           ├── DashboardView.vue # 工作台
│           ├── client/
│           │   ├── ClientListView.vue
│           │   └── ClientEditView.vue
│           ├── product/
│           │   ├── ProductListView.vue
│           │   └── demoProducts.js
│           └── NotFoundView.vue
├── sql/
│   ├── create_database.sql       # 管理员建库 + 授权
│   └── init_mysql.sql            # user_password 建表脚本
├── main.py                       # 后端启动入口
├── requirements.txt
├── .env / .env.example
└── start.sh
```

## 二、快速启动

### 1. 准备 MySQL

数据库名：`client_manage_system`，连接串：

```text
mysql://user:00000000@127.0.0.1:3306/client_manage_system?charset=utf8mb4
```

> 配置以项目根目录 `.env` 为准；启动时会覆盖系统中同名的 `APP_NAME`、`DATABASE_URL` 等变量，避免被其他项目污染。

先用 MySQL 管理员账号建库并给 `user` 授权（只需一次）：

```bash
mysql -u root -p < sql/create_database.sql
```

再用业务账号创建登录表（客户表由后端启动时自动创建）：

```bash
mysql -u user -p < sql/init_mysql.sql
```

如果 `client_manage_system` 库已存在，可跳过建库；只要 `user` 账号有该库的建表权限即可。
注意：当前 MySQL 的 `user` 账号默认只授权了 `student_manage_system`、`fastapi_db`，
直接启动会报 `Access denied ... to database 'client_manage_system'`，需要先执行上面的授权脚本。

### 2. 启动后端

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

- 接口文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

首次启动会自动：

1. 创建 `user_password`、`client` 两张表（已存在则跳过）
2. 创建管理员 `admin / 123456`
3. 写入 8 条演示客户数据

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

- 登录页：http://127.0.0.1:5173/login

也可以在项目根目录执行 `./start.sh`，同时启动前后端。

## 三、演示账号

| 账号 | 密码 |
| --- | --- |
| admin | 123456 |

登录表单下方有“一键填入”按钮。

## 四、登录接口说明

当前登录接口：

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "123456",
  "remember": true
}
```

成功响应（统一结构）：

```json
{
  "code": 0,
  "message": "登录成功",
  "data": {
    "access_token": "eyJ...",
    "token_type": "bearer",
    "expires_in": 604800,
    "user": {
      "id": "...",
      "username": "admin",
      "real_name": "系统管理员",
      "role": "admin"
    }
  }
}
```

之后前端会自动在请求头带上 `Authorization: Bearer <token>`。

### 稍后换成你的正式登录接口

只需要改一个地方：`app/services/auth_service.py` 的 `authenticate_user()`。
保持“成功返回一个带 `id`、`user_name`、`user_password` 的对象（或兼容用户对象），失败返回 `None`”即可，路由和前端都不用动。

如果正式接口返回的字段名不同，前端 `stores/user.js` 里的 `normalizeLoginPayload()` 已兼容：

- 令牌：`access_token` / `accessToken` / `token`
- 用户：`user` / `userInfo` / `profile`
- 外层包了一层 `data` 也能识别

> 当前统一约定 `code === 0` 表示成功（见 `frontend/src/api/request.js`）。
> 如果正式接口用 `code === 200` 或 `success: true` 表示成功，需要同步修改这里的判断。

## 五、接口一览

| 方法 | 路径 | 说明 | 需要登录 |
| --- | --- | --- | --- |
| POST | `/api/v1/auth/login` | 账号密码登录 | 否 |
| GET | `/api/v1/auth/me` | 当前登录用户 | 是 |
| POST | `/api/v1/auth/logout` | 退出登录 | 是 |
| GET | `/api/v1/clients/queryPage` | 客户分页列表（支持搜索/筛选） | 是 |
| POST | `/api/v1/clients/createClient` | 新增客户 | 是 |
| GET | `/api/v1/clients/queryStats` | 客户数、AUM 总额等统计 | 是 |
| GET | `/api/v1/clients/queryManagers` | 客户经理下拉选项 | 是 |
| GET | `/api/v1/clients/queryClient/{id}` | 客户详情 | 是 |
| POST | `/api/v1/clients/modifyClient/{id}` | 修改客户 | 是 |
| DELETE | `/api/v1/clients/deleteClient/{id}` | 删除客户 | 是 |
| GET | `/api/v1/products/queryPage` | 产品分页列表（支持搜索/筛选） | 是 |
| GET | `/api/v1/products/queryStats` | 产品概览统计 | 是 |
| POST | `/api/v1/products/createProduct` | 新增产品 | 是 |
| GET | `/api/v1/products/queryProduct/{id}` | 产品详情 | 是 |
| POST | `/api/v1/products/modifyProduct/{id}` | 修改产品 | 是 |
| DELETE | `/api/v1/products/deleteProduct/{id}` | 删除产品 | 是 |

客户列表查询参数：`page`、`page_size`、`keyword`（编号/姓名/手机号）、`manager`、`risk_level`。

## 六、客户数据模型

表 `client`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | int | 主键，自增 |
| client_no | varchar(30) | 客户编号，唯一 |
| name | varchar(50) | 客户姓名 |
| gender | varchar(10) | 性别 |
| phone | varchar(20) | 手机号 |
| manager_id | varchar(30) | 客户经理业务编号，外键指向 manager.manager_id |
| risk_level | varchar(20) | 风险评级：保守型/稳健型/平衡型/成长型/进取型 |
| aum | decimal(14,2) | AUM 资产，单位“元” |
| products | text | 持有金融产品，英文逗号分隔 |
| status | varchar(20) | 客户状态：正常/待跟进 |
| created_at / updated_at | datetime | 创建 / 更新时间 |

> 说明：为保持简单，客户持有产品仍先用逗号分隔的文本保存；产品目录已由 `product` 表维护，
> 后续需要“产品-持仓”明细时可再新增关联表。

## 七、前端页面说明

- `/login`：登录页（深蓝 + 金色银行风格），支持记住账号、错误提示、登录后回跳
- `/dashboard`：工作台，展示客户数、AUM 总额、客户经理数、高净值客户数
- `/clients`：客户列表，支持关键字搜索、客户经理/风险评级筛选、分页、详情抽屉
- `/clients/:id/edit`：修改客户页面
- `/products`：产品管理（已接入后端产品接口，读写 MySQL，支持筛选、分页、详情、新增、修改、删除）
- 路由守卫：未登录访问业务页会跳转登录；令牌过期时自动清理并提示重新登录

## 八、常见问题

**1. 启动报 `Access denied for user 'user'@'localhost'`**

检查 `.env` 里的 `DATABASE_URL` 用户名、密码是否与 MySQL 一致。密码含 `@`、`#` 等字符时要做 URL 编码。

**2. 启动报 `Unknown database 'client_manage_system'`**

说明库还没创建。先用管理员账号执行 `sql/create_database.sql` 建库并授权，再执行 `sql/init_mysql.sql`。

**3. 启动报 `Access denied ... to database 'client_manage_system'`**

说明 `user` 账号还没有该库权限，执行 `sql/create_database.sql` 授权即可。

**4. 登录提示无法连接服务器**

确认后端已启动在 `127.0.0.1:8000`，且前端是通过 `npm run dev` 启动的（Vite 会把 `/api` 代理到后端）。

## 九、后续可以继续做

- 客户新增 / 编辑 / 删除
- 产品后端接口与客户持仓关联
- 操作日志、角色权限
- 对接正式登录接口与真实客户数据

