from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from topmovie.api.deps import require_permission
from topmovie.api.schemas import MovieCreate, MovieOut, MoviePage, MovieUpdate
from topmovie.core.exceptions import AppException
from topmovie.core.response import ok
from topmovie.infra.database import get_db
from topmovie.service.movie_service import MovieService

movies_router = APIRouter(prefix="/movies", tags=["电影管理"])


@movies_router.post("/", summary="创建电影（管理员）")
def create_movie(
    movie: MovieCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_permission("movie:create")),
):
    """管理员创建电影记录。"""
    saved = MovieService(db).create(movie, admin.id)
    return ok(data=MovieOut.model_validate(saved).model_dump(mode="json"), msg="创建成功")


@movies_router.get("/{movie_id}", summary="电影详情")
def read_movie(
    movie_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_permission("movie:read")),
):
    """根据 ID 获取电影记录。"""
    movie = MovieService(db).get(movie_id)
    if movie is None:
        raise AppException(404, "电影未找到")
    return ok(data=MovieOut.model_validate(movie).model_dump(mode="json"))


@movies_router.put("/{movie_id}", summary="更新电影（管理员）")
def update_movie(
    movie_id: int,
    movie: MovieUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_permission("movie:update")),
):
    """管理员更新电影记录。"""
    service = MovieService(db)
    db_movie = service.get(movie_id)
    if db_movie is None:
        raise AppException(404, "电影未找到")
    saved = service.update(db_movie, movie, admin.id)
    return ok(data=MovieOut.model_validate(saved).model_dump(mode="json"), msg="更新成功")


@movies_router.delete("/{movie_id}", summary="删除电影（管理员）")
def delete_movie(
    movie_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_permission("movie:delete")),
):
    """管理员删除电影记录。"""
    service = MovieService(db)
    if service.get(movie_id) is None:
        raise AppException(404, "电影未找到")
    service.delete(movie_id, admin.id)
    return ok(msg="删除成功")


@movies_router.get("/", summary="分页查询电影")
def list_movies(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    sort_by: Literal["id", "release_year", "rating", "created_at"] = Query(
        "id", description="排序字段"
    ),
    sort_order: Literal["asc", "desc"] = Query("asc", description="排序方式"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db),
    _=Depends(require_permission("movie:read")),
):
    """分页查询电影列表。"""
    service = MovieService(db)
    movies = service.list(page, page_size, sort_by, sort_order, keyword)
    total = service.count(keyword)
    pages = (total + page_size - 1) // page_size if total > 0 else 1
    payload = MoviePage(
        items=movies,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )
    return ok(data=payload.model_dump(mode="json"))
