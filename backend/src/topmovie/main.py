import logging
import time
import uuid
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select
from starlette.exceptions import HTTPException as StarletteHTTPException

from topmovie.api.routers.analytics_router import analytics_api
from topmovie.api.routers.admin_router import admin_router
from topmovie.api.routers.auth_router import auth_router
from topmovie.api.routers.health_router import health_router
from topmovie.api.routers.movies_router import movies_router
from topmovie.core.config import settings
from topmovie.core.exceptions import AppException
from topmovie.core.response import fail
from topmovie.core.security import hash_password
from topmovie.domain.models import Movie
from topmovie.infra.database import SessionLocal
from topmovie.repository.role_repository import RoleRepository
from topmovie.repository.user_repository import UserRepository
from topmovie.service.seed_service import (
    repair_movie_relations,
    seed_roles_and_rights,
    seed_top30,
)

logger = logging.getLogger("topmovie")


def ensure_admin_user() -> None:
    """首次启动时创建默认管理员，便于登录体验。"""
    db = SessionLocal()
    try:
        repo = UserRepository(db)
        admin = repo.get_by_username(settings.default_admin_username)
        if admin is None:
            admin = repo.create(
                username=settings.default_admin_username,
                email=f"{settings.default_admin_username}@topmovie.local",
                hashed_password=hash_password(settings.default_admin_password),
                role="admin",
            )
        admin_role = RoleRepository(db).get_by_code("admin")
        if admin_role is not None and not any(
            role.code == "admin" for role in admin.roles
        ):
            admin.roles.append(admin_role)
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时初始化角色权限、Top30 数据和默认管理员。
    表结构由 Alembic 迁移管理，启动前需运行 alembic upgrade head。"""
    seed_roles_and_rights()
    with SessionLocal() as db:
        exists = db.scalar(select(Movie.id).limit(1))
    if exists is None:
        seed_top30()
    repair_movie_relations()
    ensure_admin_user()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_context_middleware(request: Request, call_next):
    """为每个请求注入关联 ID，并记录基础访问日志。"""
    request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex)
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request %s %s status=%s cost=%.2fms",
        request.method,
        request.url.path,
        response.status_code,
        (time.perf_counter() - start) * 1000,
    )
    return response


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """统一处理业务异常。"""
    status_code = exc.code if 400 <= exc.code < 600 else 500
    return JSONResponse(
        status_code=status_code,
        content=fail(code=exc.code, msg=exc.msg, data=exc.data),
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """统一处理 FastAPI/Starlette HTTP 异常。"""
    return JSONResponse(
        status_code=exc.status_code,
        content=fail(code=exc.status_code, msg=str(exc.detail)),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """统一处理参数校验异常。"""
    return JSONResponse(
        status_code=422,
        content=fail(code=422, msg="参数校验失败", data=exc.errors()),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """兜底异常，避免把内部错误细节暴露给前端。"""
    logger.exception("unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content=fail(code=500, msg="服务器内部错误"),
    )


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(movies_router)
app.include_router(analytics_api)


def main() -> None:
    """启动电影系统服务。"""
    uvicorn.run(
        "topmovie.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
