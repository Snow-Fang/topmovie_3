## TopMovie 后端 API 设计思路详解

> 豆瓣 Top30 电影票房分析系统 — 后端架构与 API 设计文档
>
> 本文档对照项目源码，讲解 API 的分层设计、路由组织、数据校验、分页查询、分析聚合等核心思路。

---

### 一、整体分层架构

后端采用四层架构，请求从上到下依次经过：

```
HTTP 请求
  → Router 路由层 (api/routers/)        — 接收请求、参数校验、调用下层
    → Repository 数据访问层 (repository/)  — CRUD 封装的 SQLAlchemy 查询
    → Service 业务逻辑层 (service/)        — pandas 分析聚合
      → Infra 基础设施层 (infra/)          — 数据库引擎、会话管理
```

各层职责：

| 层 | 文件 | 职责 |
|---|---|---|
| 路由层 | `api/routers/movies_router.py` | 接收 HTTP 请求，校验参数，调用 Repository / Service |
| 路由层 | `api/routers/analytics_router.py` | 分析接口的路由定义，调用 Service 层 |
| Schema 层 | `api/schemas.py` | Pydantic 模型，定义请求体/响应体的结构和校验规则 |
| 数据访问层 | `repository/movie_repository.py` | 封装所有 SQLAlchemy CRUD 查询 |
| 业务逻辑层 | `service/box_office_analytics.py` | 原生 SQL + pandas 数据分析聚合 |
| 业务逻辑层 | `service/seed_service.py` | JSON 种子数据导入逻辑 |
| 领域层 | `domain/models.py` | SQLAlchemy ORM 模型定义（Movie / Director / Studio / Actor） |
| 基础设施层 | `infra/database.py` | 数据库引擎、会话工厂、依赖注入、建表迁移 |
| 应用入口 | `main.py` | FastAPI 应用组装：生命周期、中间件、路由挂载 |

---

### 二、路由按职责拆分为两个独立模块

在 `main.py` 中用 `include_router` 挂载了两个路由，它们的定位完全不同：

```python
# main.py
from movie_service.api.routers.movies_router import movies_router
from movie_service.api.routers.analytics_router import analytics_api

app.include_router(movies_router)   # CRUD：对电影记录的增删改查
app.include_router(analytics_api)   # 分析：只读的数据统计和导出
```

- `movies_router` 挂在 `/movies` 前缀下，面向"数据管理"场景——增删改查电影记录。
- `analytics_api` 挂在 `/api/analytics/douban` 前缀下，面向"数据分析"场景——全部是只读的 GET 接口。

两者各管一摊，互不耦合，是 RESTful 设计中常见的"按资源域拆分路由"做法。

---

### 三、CRUD 路由：标准 RESTful 风格

`movies_router.py` 中的端点定义：

```python
# movies_router.py
movies_router = APIRouter(prefix="/movies", tags=["电影管理"])

@movies_router.post("/",   response_model=MovieOut)     # 创建
@movies_router.get("/{movie_id}", response_model=MovieOut)   # 读单条
@movies_router.put("/{movie_id}", response_model=MovieOut)   # 更新
@movies_router.delete("/{movie_id}", response_model=None)    # 删除
@movies_router.get("/",    response_model=MoviePage)    # 列表查询
```

设计要点：

- **HTTP 方法表达操作语义**：POST=创建，GET=读取，PUT=更新，DELETE=删除。
- **URL 路径表达资源**：`/movies/` 是集合，`/movies/{movie_id}` 是单条记录。
- **tags 自动分组**：`tags=["电影管理"]` 让 Swagger 文档天然清晰。

完整的端点列表：

| 方法 | 路径 | 功能 | 请求体/参数 | 响应模型 |
|---|---|---|---|---|
| POST | `/movies/` | 创建电影 | `MovieCreate` | `MovieOut` |
| GET | `/movies/{movie_id}` | 获取单条 | 路径参数 `movie_id` | `MovieOut` |
| PUT | `/movies/{movie_id}` | 部分更新 | `MovieUpdate` | `MovieOut` |
| DELETE | `/movies/{movie_id}` | 删除 | 路径参数 `movie_id` | `None` |
| GET | `/movies/` | 分页列表 | Query: page, page_size, sort_by, sort_order, keyword | `MoviePage` |

---

### 四、Pydantic Schema 三层继承

`schemas.py` 中用了经典的继承结构，一个 Base 类服务创建和更新两个接口：

```python
# schemas.py

class MovieBase(BaseModel):
    """公共字段 + 校验规则"""
    title: str = Field(..., max_length=255, description="电影标题")
    director: str = Field(..., max_length=100, description="导演")
    genre: str = Field(..., max_length=50, description="类型")
    rating: float = Field(..., ge=0, le=10, description="评分，范围0-10")
    release_year: int = Field(..., ge=1888, le=datetime.now().year, description="上映年份")
    country: Optional[str] = Field(None, max_length=100, description="制片国家/地区")
    budget: Optional[float] = Field(None, ge=0, description="制作成本")
    total_box_office: Optional[float] = Field(None, ge=0, description="总票房")


class MovieCreate(MovieBase):
    """创建：大部分字段必填"""
    title: str = Field(..., min_length=1, max_length=100)  # 覆盖父类加严


class MovieUpdate(MovieBase):
    """更新：全部字段 Optional，只传想改的"""
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    director: Optional[str] = None
    genre: Optional[str] = None
    release_year: Optional[int] = Field(None, ge=1888, le=2100)
    rating: Optional[float] = Field(None, ge=0, le=10)
```

继承关系：

```
MovieBase          ← 公共字段 + 校验规则
  ├── MovieCreate  ← 继承后保持必填（创建接口用）
  └── MovieUpdate  ← 全部改 Optional（更新接口用）
```

`MovieCreate` 继承 `MovieBase` 后保持必填语义；`MovieUpdate` 把所有字段改成 `Optional`，这样一个 Schema 同时服务创建和更新，且更新接口天然支持"只传想改的字段"。

响应模型：

```python
class MovieOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # 支持直接接收 ORM 对象

    id: int
    title: str
    director: str
    genre: str
    rating: float
    release_year: int
    country: Optional[str] = None
    budget: Optional[float] = None
    total_box_office: Optional[float] = None
    created_at: Optional[datetime] = None


class MoviePage(BaseModel):
    items: List[MovieOut]   # 当前页的电影列表
    total: int              # 符合条件的电影总数
    page: int               # 当前页码
    page_size: int          # 每页条数
    pages: int              # 总页数
```

`from_attributes=True` 是关键配置，让 Pydantic 可以直接从 SQLAlchemy ORM 对象读取属性，无需手动转换。

---

### 五、部分更新（PATCH 语义）

路由里的 PUT 端点实现了真正的部分更新：

```python
# movies_router.py — PUT 端点
@movies_router.put("/{movie_id}", response_model=MovieOut)
def update_movie(movie_id: int, movie: MovieUpdate, db: Session = Depends(get_db)):
    db_movie = crud.get_movie(db, movie_id)
    if db_movie is None:
        raise HTTPException(status_code=404, detail="电影未找到")

    # 核心：遍历 Pydantic 模型字段，只应用非 None 的值
    for field, value in vars(movie).items():
        if value is not None:
            setattr(db_movie, field, value)
    return crud.update_movie(db, db_movie)
```

前端只需传 `{"rating": 9.5}`，其他字段保持 `None` 不被覆盖，实现 PATCH 语义（虽然 HTTP 方法用的是 PUT）。

---

### 六、分页查询：参数校验 + 安全排序

列表接口的设计值得细看：

```python
# movies_router.py — GET 列表
@movies_router.get("/", response_model=MoviePage)
def list_movies(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    sort_by: Literal["id", "release_year", "rating", "created_at"] = Query("id"),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db),
):
    movies = crud.list_movies(db, page=page, size=page_size, sort_by=sort_by,
                              sort_order=sort_order, keyword=keyword)
    total = crud.count_movies(db, keyword=keyword)
    pages = (total + page_size - 1) // page_size if total > 0 else 1
    return MoviePage(items=movies, total=total, page=page,
                     page_size=page_size, pages=pages)
```

两个关键安全设计：

1. **`Literal` 白名单排序字段**：`sort_by` 只允许 `"id"` / `"release_year"` / `"rating"` / `"created_at"` 四个值，杜绝用户传入任意字符串导致的 SQL 注入。
2. **`le=100` 限制每页上限**：`page_size` 最大 100，防止 `page_size=99999` 把数据库打爆。

---

### 七、Repository 层：SQL 操作封装成纯函数

`movie_repository.py` 的设计原则是"路由层不碰数据库，Repository 层不碰 HTTP"：

```python
# movie_repository.py

def create_movie(db: Session, movie: Movie) -> Movie:
    db.add(movie)        # 加入会话（还没写库）
    db.commit()          # 提交事务，写入数据库
    db.refresh(movie)    # 刷新，拿到自动生成的 id 和 created_at
    return movie


def get_movie(db: Session, movie_id: int) -> Optional[Movie]:
    stmt = select(Movie).where(Movie.id == movie_id)
    return db.execute(stmt).scalar_one_or_none()


def list_movies(db: Session, page=1, size=10, sort_by="id",
                sort_order="asc", keyword=None) -> list[Movie]:
    skip = (page - 1) * size
    order_func = asc if sort_order == "asc" else desc
    # getattr(Movie, sort_by) 等价于 Movie.id / Movie.rating —— 安全动态排序
    stmt = select(Movie).order_by(order_func(getattr(Movie, sort_by))) \
                         .offset(skip).limit(size)
    if keyword:
        # contains() → LIKE '%关键词%'；| 表示 OR
        stmt = stmt.where(
            Movie.title.contains(keyword) | Movie.director.contains(keyword)
        )
    return db.execute(stmt).scalars().all()


def count_movies(db: Session, keyword=None) -> int:
    stmt = select(func.count(Movie.id))
    if keyword:
        stmt = stmt.where(
            Movie.title.contains(keyword) | Movie.director.contains(keyword)
        )
    return db.execute(stmt).scalar_one()
```

`getattr(Movie, sort_by)` 是巧妙写法——用 Python 属性访问代替字符串拼接 SQL，既动态又安全。

---

### 八、分析路由：绕过 ORM，直连 pandas

分析路由的设计思路和 CRUD 完全不同。路由极其简洁：

```python
# analytics_router.py
analytics_api = APIRouter(prefix="/api/analytics/douban", tags=["豆瓣 Top30 票房分析"])

@analytics_api.get("/summary")
def get_summary():
    return analytics.summary()

@analytics_api.get("/top")
def get_top(limit: int = Query(10, ge=1, le=30),
            sort_by: str = Query("box_office", pattern="^(box_office|rating|year)$")):
    return analytics.top(limit=limit, sort_by=sort_by)

@analytics_api.get("/by-director")
def get_by_director():
    return analytics.by_director()

# ... 同理：by-genre / by-country / roi / export
```

分析接口没有任何 `Depends(get_db)` 注入，因为分析服务自己管理数据库连接。

在 `box_office_analytics.py` 里：

```python
# box_office_analytics.py

def load_top30_df() -> pd.DataFrame:
    """原生 SQL + LEFT JOIN 加载到 pandas DataFrame"""
    query = """
        SELECT m.id, m.title, m.rating, m.release_year, m.country, m.genre,
               m.budget, m.total_box_office,
               d.name AS director_name, s.name AS studio_name
        FROM movies m
        LEFT JOIN directors d ON m.director_id = d.id
        LEFT JOIN studios s ON m.studio_id = s.id
        ORDER BY m.rating DESC, m.total_box_office DESC
    """
    return pd.read_sql(query, engine)
```

分析层用 `pd.read_sql()` 直接执行原生 SQL 把数据加载进 DataFrame，所有聚合在 pandas 里完成。

设计选择：**CRUD 用 ORM 享受类型安全和便捷，分析用 pandas 享受向量化计算，各取所长。**

---

### 九、多值字段拆分：pandas explode 技巧

类型和国家字段存的是 `"剧情 / 犯罪"` 这种斜杠分隔格式。分析时用 `explode` 处理：

```python
# box_office_analytics.py — by_genre()

def by_genre():
    df = _clean(load_top30_df())
    expanded = (
        df.assign(genre=df["genre"].str.split("/"))  # "剧情/犯罪" → ["剧情", "犯罪"]
        .explode("genre")                             # 一行拆成多行
        .copy()
    )
    expanded["genre"] = expanded["genre"].str.strip()
    grouped = (
        expanded.groupby("genre")
        .agg(
            movie_count=("title", "count"),
            average_rating=("rating", "mean"),
            total_box_office=("total_box_office", "sum"),
        )
        .reset_index()
        .sort_values("total_box_office", ascending=False)
    )
    return grouped.to_dict(orient="records")
```

流程：`split("/")` 拆成列表 → `explode` 展开成多行 → 一部属于两个类型的电影被拆成两行，分别参与两个类型的聚合。比建多对多关联表更轻量，适合小型分析场景。

`by_country()` 用了完全相同的模式处理国家字段。

---

### 十、CSV 导出：直接返回 Response 对象

```python
# analytics_router.py
@analytics_api.get("/export")
def export_csv():
    return Response(
        content=analytics.export_csv(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=douban_top30.csv"},
    )

# box_office_analytics.py
def export_csv():
    return load_top30_df().to_csv(index=False)
```

没有用 Pydantic 模型，而是直接返回 FastAPI 的 `Response` 对象，设置 `Content-Disposition` 头让浏览器触发下载。前端只需 `window.open(url)` 就能拿到文件，不需要额外的 fetch + blob 处理。

---

### 十一、数据库会话依赖注入

`database.py` 中的 `get_db()` 是 FastAPI 依赖注入的标准模式：

```python
# database.py
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:123456@localhost:3306/movie_db",
)

engine = create_engine(DATABASE_URL, pool_size=5, max_overflow=10, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator:
    """FastAPI 数据库会话依赖，请求结束自动关闭"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

路由函数通过 `db: Session = Depends(get_db)` 注入会话，`yield` + `finally` 保证请求结束后会话一定被关闭，避免连接泄漏。

---

### 十二、Lifespan 自动建表 + 种子数据

`main.py` 用 FastAPI 的 `lifespan` 上下文管理器实现启动时自动初始化：

```python
# main.py
@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_schema()                     # 1. 创建/迁移表结构
    with SessionLocal() as db:
        exists = db.scalar(select(Movie.id).limit(1))  # 2. 检查是否有数据
    if exists is None:
        seed_top30()                    # 3. 空表则自动导入种子数据
    yield


app = FastAPI(title="电影系统 API", version="1.0", lifespan=lifespan)
```

这意味着部署后数据库自动就绪，零手动初始化步骤。

---

### 十三、跨数据库兼容

`database.py` 的 `ensure_schema()` 和 `seed_service.py` 都做了 MySQL / PostgreSQL 分支处理：

```python
# database.py — ensure_schema()
def ensure_schema():
    Base.metadata.create_all(bind=engine)
    if engine.dialect.name != "mysql":
        return  # PostgreSQL 的 create_all 直接创建完整表结构

    # MySQL 需要增量迁移：检测已有列，补齐新增字段
    inspector = inspect(engine)
    existing_columns = {c["name"] for c in inspector.get_columns("movies")}
    alterations = [
        ("country", "ALTER TABLE movies ADD COLUMN country VARCHAR(100) NULL"),
        ("director_id", "ALTER TABLE movies ADD COLUMN director_id INT NULL"),
        ("budget", "ALTER TABLE movies ADD COLUMN budget FLOAT NULL"),
        # ...
    ]
    for column, statement in alterations:
        if column not in existing_columns:
            connection.execute(text(statement))
```

```python
# seed_service.py — 清空表的方言差异
if engine.dialect.name == "postgresql":
    db.execute(text("TRUNCATE TABLE directors, studios, actors, movies "
                     "RESTART IDENTITY CASCADE"))
else:
    db.query(Movie).delete()
    # ... MySQL 用 DELETE + ALTER TABLE AUTO_INCREMENT = 1
```

本地开发用 MySQL，生产用 Neon PostgreSQL，代码自动适配两种环境。

---

### 总结

整个 API 设计思路可以概括为：

- **两条线分离**：CRUD 和分析各自独立路由，互不干扰。
- **CRUD 走标准三层**：Router → Repository → Database，ORM 保证类型安全。
- **分析走 pandas 直达**：原生 SQL → DataFrame → 聚合，绕开 ORM 的性能瓶颈。
- **Schema 继承复用**：一个 `MovieBase` 派生出创建和更新两套校验规则。
- **参数安全约束**：`Literal` 白名单排序字段、`Query(ge, le)` 限制范围、`pattern` 正则校验。
