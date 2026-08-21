from fastapi import APIRouter
from sqlalchemy import text

from topmovie.core.response import ok
from topmovie.infra.database import engine
from topmovie.infra.redis import get_redis

health_router = APIRouter(tags=["系统"])


@health_router.get("/health", summary="健康检查")
def health_check():
    """检查数据库和 Redis 是否可用。"""
    db_ok = True
    redis_ok = get_redis() is not None
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return ok(
        data={
            "status": "UP" if db_ok and redis_ok else "DEGRADED",
            "database": db_ok,
            "redis": redis_ok,
        }
    )
