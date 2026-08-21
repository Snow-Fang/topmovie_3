from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from topmovie.api.deps import get_bearer_token, get_current_user
from topmovie.api.schemas import LogoutRequest, RefreshRequest, UserCreate, UserLogin
from topmovie.core.exceptions import AppException
from topmovie.core.response import ok
from topmovie.domain.models import User
from topmovie.infra.database import get_db
from topmovie.service import auth_service
from topmovie.service.cache_service import check_login_rate

auth_router = APIRouter(prefix="/auth", tags=["认证"])


def _serialize_user(user: User) -> dict:
    """把用户对象转成含角色编码列表的响应数据。"""
    roles = [role.code for role in user.roles] or [user.role]
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": roles[0],
        "roles": roles,
        "is_active": user.is_active,
        "created_at": user.created_at,
    }


@auth_router.post("/register", summary="用户注册")
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """注册新用户。"""
    user = auth_service.register(db, payload.username, payload.email, payload.password)
    return ok(data=_serialize_user(user), msg="注册成功")


@auth_router.post("/login", summary="用户登录")
def login(payload: UserLogin, request: Request, db: Session = Depends(get_db)):
    """登录并返回访问令牌和刷新令牌。"""
    if not check_login_rate(request.client.host if request.client else "unknown"):
        raise AppException(429, "尝试次数过多，请稍后再试")
    return ok(data=auth_service.login(db, payload.username, payload.password))


@auth_router.post("/refresh", summary="刷新访问令牌")
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    """使用刷新令牌换取新的访问令牌。"""
    return ok(data=auth_service.refresh(db, payload.refresh_token))


@auth_router.post("/logout", summary="退出登录")
def logout(
    payload: LogoutRequest,
    db: Session = Depends(get_db),
    token: str = Depends(get_bearer_token),
):
    """删除刷新令牌并把当前访问令牌拉黑。"""
    auth_service.logout(payload.refresh_token, token)
    return ok(msg="已退出登录")


@auth_router.get("/me", summary="当前用户信息")
def me(user: User = Depends(get_current_user)):
    """返回当前登录用户信息。"""
    return ok(data=_serialize_user(user))
