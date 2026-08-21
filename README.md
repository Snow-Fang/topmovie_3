# TopMovie 2

TopMovie 2 是电影系统 topmovie 的企业级架构升级版，在保留原有电影列表和豆瓣 Top30 分析功能的基础上，新增了登录注册、Redis 缓存、统一响应、审计日志和分层架构。

## 核心升级

- JWT 登录注册，access token + refresh token
- 用户角色：普通用户 `user` 和管理员 `admin`
- Redis：分析结果缓存、刷新令牌、令牌黑名单、登录限流
- 分层架构：`api -> service -> repository -> domain -> infra`
- 统一响应：`{ code, msg, data }`
- 全局异常处理、请求关联 ID、健康检查
- 操作审计日志

## 目录结构

```text
topmovie_2/
├─ backend/
│  ├─ main.py
│  ├─ src/topmovie/
│  │  ├─ api/routers/        # 路由与协议层
│  │  ├─ service/            # 应用服务编排
│  │  ├─ repository/         # 数据访问层
│  │  ├─ domain/             # ORM 模型与 Pydantic Schema
│  │  ├─ core/               # 配置、安全、异常、响应
│  │  └─ infra/              # 数据库、Redis
│  ├─ tests/
│  └─ data/douban_top30.json
├─ frontend/
│  └─ src/
│     ├─ api/                # 请求封装与认证
│     └─ components/
└─ docs/ARCHITECTURE.md
```

## 本地运行

后端：

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python main.py
```

前端：

```powershell
cd frontend
npm install
npm run dev
```

默认管理员：`admin / admin123`。
