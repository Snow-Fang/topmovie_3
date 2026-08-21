# 电影系统：豆瓣 Top30 票房分析

这个项目从单表电影管理扩展为多表关系 + pandas 票房分析，用于学习更接近实际项目的后端结构。

## 项目结构

```text
DEMO09/
├── main.py                          # 启动入口
├── src/movie_service/
│   ├── main.py                      # FastAPI 应用组装
│   ├── api/schemas.py               # 请求/响应模型
│   ├── api/routers/                 # 路由层
│   ├── domain/models.py             # SQLAlchemy ORM 模型
│   ├── repository/                  # 数据访问层
│   ├── service/                     # 业务服务层
│   └── infra/database.py            # 数据库连接与依赖
├── scripts/seed.py                  # 数据导入脚本
├── data/douban_top30.json           # 静态 Top30 数据
└── frontend/                        # Vue3 前端
```

## 技术栈

- 后端：FastAPI + SQLAlchemy + MySQL
- 分析：pandas
- 前端：Vue3 + Vite

## 端口

- 后端：http://127.0.0.1:8000
- 后端文档：http://127.0.0.1:8000/docs
- 前端：http://127.0.0.1:5173

## 数据库关系

```text
director 1 ── N movie N ── M actor
studio   1 ── N movie
```

| 表 | 说明 |
| --- | --- |
| `directors` | 导演表 |
| `studios` | 出品公司表 |
| `actors` | 演员表 |
| `movies` | 电影主表，包含豆瓣评分和总票房 |
| `movie_actors` | 电影和演员多对多中间表 |

## 静态数据

`data/douban_top30.json` 保存豆瓣 Top250 榜单中评分最高的 30 部电影。

- 电影名称、评分、导演、主演、年份、国家、类型来自豆瓣 Top250 页面
- 总票房和制作成本来自公开票房报道，为学习分析用的近似值
- 币种统一为美元（USD）

重新导入数据：

```powershell
cd C:\Users\Admin\Desktop\DEMO09
.\.venv\Scripts\python scripts\seed.py
```

## pandas 分析接口

```text
GET /api/analytics/douban/summary
GET /api/analytics/douban/top?limit=30&sort_by=box_office
GET /api/analytics/douban/by-director
GET /api/analytics/douban/by-genre
GET /api/analytics/douban/by-country
GET /api/analytics/douban/roi
GET /api/analytics/douban/export
```

分析逻辑集中在 `src/movie_service/service/box_office_analytics.py`，使用 pandas 读取 MySQL 数据并计算平均评分、总票房、导演/类型/国家维度统计和投资回报率。

## 启动

```powershell
cd C:\Users\Admin\Desktop\DEMO09
.\.venv\Scripts\python scripts\seed.py
.\.venv\Scripts\python main.py

cd frontend
npm run dev
```
