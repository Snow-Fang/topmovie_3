from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from topmovie.api.schemas import MovieCreate, MovieUpdate
from topmovie.domain.models import Director, Movie
from topmovie.repository import movie_repository as crud
from topmovie.repository.audit_repository import AuditRepository
from topmovie.service.cache_service import invalidate_movie_cache


class MovieService:
    """电影业务服务：编排仓储、审计和缓存失效。"""

    def __init__(self, db: Session):
        self.db = db
        self.audit_repo = AuditRepository(db)

    def list(self, page: int, page_size: int, sort_by: str, sort_order: str, keyword: Optional[str]):
        """分页查询电影列表。"""
        return crud.list_movies(
            self.db,
            page=page,
            size=page_size,
            sort_by=sort_by,
            sort_order=sort_order,
            keyword=keyword,
        )

    def count(self, keyword: Optional[str]) -> int:
        """统计电影总数。"""
        return crud.count_movies(self.db, keyword=keyword)

    def get(self, movie_id: int) -> Optional[Movie]:
        """按 ID 查询电影。"""
        return crud.get_movie(self.db, movie_id)

    def _get_or_create_director(self, name: str) -> Director:
        """按名称查找导演，不存在则创建，保证外键关系完整。"""
        director = self.db.scalar(select(Director).where(Director.name == name))
        if director is None:
            director = Director(name=name)
            self.db.add(director)
            self.db.flush()
        return director

    def create(self, payload: MovieCreate, user_id: int) -> Movie:
        """创建电影并记录审计日志。"""
        movie = Movie(
            title=payload.title,
            director=payload.director,
            director_ref=self._get_or_create_director(payload.director),
            genre=payload.genre,
            rating=payload.rating,
            release_year=payload.release_year,
            country=payload.country,
            budget=payload.budget,
            total_box_office=payload.total_box_office,
        )
        saved = crud.create_movie(self.db, movie)
        self.audit_repo.create(
            action="CREATE",
            resource="movie",
            user_id=user_id,
            resource_id=str(saved.id),
            detail=saved.title,
        )
        invalidate_movie_cache()
        return saved

    def update(self, movie: Movie, payload: MovieUpdate, user_id: int) -> Movie:
        """更新电影字段并记录审计日志。"""
        for field, value in vars(payload).items():
            if value is not None:
                setattr(movie, field, value)
        if payload.director is not None:
            movie.director_ref = self._get_or_create_director(movie.director)
        saved = crud.update_movie(self.db, movie)
        self.audit_repo.create(
            action="UPDATE",
            resource="movie",
            user_id=user_id,
            resource_id=str(saved.id),
            detail=saved.title,
        )
        invalidate_movie_cache()
        return saved

    def delete(self, movie_id: int, user_id: int) -> None:
        """删除电影并记录审计日志。"""
        crud.delete_movie(self.db, movie_id)
        self.audit_repo.create(
            action="DELETE",
            resource="movie",
            user_id=user_id,
            resource_id=str(movie_id),
        )
        invalidate_movie_cache()
