from typing import Optional, Literal
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, asc, desc, func
from topmovie.domain.models import Movie

# crud 层：把业务操作翻译成 SQLAlchemy 对数据库的操作
# main.py 的接口函数负责接收请求，这里负责读写 MySQL

# 新增电影
def create_movie(db: Session, movie: Movie) -> Movie:
    db.add(movie)        # 1. 把 ORM 对象加入会话（此时还没写库）
    db.commit()          # 2. 提交事务，真正把数据写入 MySQL
    db.refresh(movie)    # 3. 刷新对象，拿到数据库自动生成的 id 和 created_at
    return movie

# 根据id查询单条电影
def get_movie(db: Session, movie_id: int) -> Optional[Movie]:
    """根据ID获取电影记录，同时加载关联的演员数据"""
    # selectinload 先查电影，再用 IN 查询演员，避免集合 JOIN 产生重复行
    stmt = select(Movie).options(selectinload(Movie.actors)).where(Movie.id == movie_id)
    # scalar_one_or_none()：查到 0 条返回 None，查到 1 条返回对象
    result = db.execute(stmt).scalar_one_or_none()
    return result

# 更新电影
def update_movie(db: Session, movie: Movie) -> Movie:
    db.merge(movie)      # 把已修改的对象合并回会话，主键存在时会生成 UPDATE
    db.commit()          # 对象已经被修改过，直接提交
    db.refresh(movie)    # 刷新最新数据
    return movie

def delete_movie(db: Session, movie_id: int) -> None:
    """删除电影记录"""
    stmt = select(Movie).where(Movie.id == movie_id)
    movie = db.execute(stmt).scalar_one_or_none()
    if movie:            # 查到才删除，避免对不存在的记录操作
        db.delete(movie)
        db.commit()


def list_movies(
        db:Session,
        page: int = 1,                          # 页码，默认第1页
        size: int = 10,                         # 每页条数，默认10条
        sort_by: Literal["id", "rating", "release_year", "created_at"]="id",
        # Literal 限制 sort_by 只能传上面列出的 4 个字段，防止拼出非法 SQL
        sort_order: Literal["asc", "desc"] = "asc",
        # 排序方向：asc升序 / desc降序，默认desc降序
        keyword: Optional[str] = None,          # 搜索关键词，可选，不传为None
) -> list[Movie]:                        # 返回值：Movie ORM对象列表
    """列出电影记录，支持分页和排序"""
    skip = (page - 1) * size       # 跳过前几页的数据：第2页就跳过前10条
    order_func = asc if sort_order == "asc" else desc  # 选择升序/降序函数
    # getattr(Movie, sort_by) 等价于 Movie.id / Movie.rating，避免直接拼 SQL 字符串
    # selectinload(Movie.actors) 分两次查询：先查电影（带分页），再用 IN 查询演员
    # 比 joinedload 更适合分页，因为 JOIN 会让一部电影产生多行，导致 LIMIT 不准
    stmt = select(Movie).options(selectinload(Movie.actors)).order_by(order_func(getattr(Movie, sort_by))).offset(skip).limit(size)
    if keyword:
        # contains() 生成 LIKE '%关键词%'；| 表示 OR，即标题或导演匹配都返回
        stmt = stmt.where(
            Movie.title.contains(keyword) |
            Movie.director.contains(keyword)
        )
    result = db.execute(stmt).scalars().all()   # 执行查询，得到 Movie 对象列表
    return result


def count_movies(db: Session, keyword: Optional[str] = None) -> int:
    """统计符合条件的电影总数，供分页计算总页数使用"""
    stmt = select(func.count(Movie.id))
    if keyword:
        stmt = stmt.where(
            Movie.title.contains(keyword) |
            Movie.director.contains(keyword)
        )
    return db.execute(stmt).scalar_one()
