from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from topmovie.core.exceptions import AppException
from topmovie.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from topmovie.domain.models import User
from topmovie.infra.redis import cache_delete, cache_get, cache_set
from topmovie.repository.role_repository import RoleRepository
from topmovie.repository.user_repository import UserRepository


def _refresh_key(token: str) -> str:
    return f"auth:refresh:{token}"


def _blacklist_key(jti: str) -> str:
    return f"auth:blacklist:{jti}"


def register(db: Session, username: str, email: str, password: str) -> User:
    """注册新用户，默认角色为普通用户。"""
    repo = UserRepository(db)
    if repo.get_by_username(username):
        raise AppException(400, "用户名已存在")
    if repo.get_by_email(email):
        raise AppException(400, "邮箱已注册")
    user = repo.create(username, email, hash_password(password), role="user")
    user_role = RoleRepository(db).get_by_code("user")
    if user_role is not None:
        user.roles.append(user_role)
        db.commit()
    return user


def login(db: Session, username: str, password: str) -> dict:
    """校验用户名密码，签发访问令牌和刷新令牌。"""
    repo = UserRepository(db)
    user = repo.get_by_username(username)
    if user is None or not verify_password(password, user.hashed_password):
        raise AppException(401, "用户名或密码错误")
    if not user.is_active:
        raise AppException(403, "账号已停用")

    roles = [role.code for role in user.roles] or [user.role]
    access_token = create_access_token(user.id, roles)
    refresh_token = create_refresh_token()
    cache_set(
        _refresh_key(refresh_token),
        str(user.id),
        ttl_seconds=60 * 60 * 24 * 7,
    )
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": roles[0],
            "roles": roles,
            "is_active": user.is_active,
            "created_at": user.created_at,
        },
    }


def refresh(db: Session, refresh_token: str) -> dict:
    """校验刷新令牌并签发新的访问令牌，同时轮换刷新令牌。"""
    user_id = cache_get(_refresh_key(refresh_token))
    if user_id is None:
        raise AppException(401, "刷新令牌无效或已过期")
    user = UserRepository(db).get_by_id(int(user_id))
    if user is None or not user.is_active:
        raise AppException(401, "用户不存在或已停用")

    cache_delete(_refresh_key(refresh_token))
    new_refresh_token = create_refresh_token()
    cache_set(
        _refresh_key(new_refresh_token),
        str(user.id),
        ttl_seconds=60 * 60 * 24 * 7,
    )
    roles = [role.code for role in user.roles] or [user.role]
    return {
        "access_token": create_access_token(user.id, roles),
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
    }


def logout(refresh_token: Optional[str], access_token: str) -> None:
    """登出：删除刷新令牌并把访问令牌加入黑名单。"""
    if refresh_token:
        cache_delete(_refresh_key(refresh_token))
    try:
        payload = decode_token(access_token)
        jti = payload.get("jti")
        exp = payload.get("exp")
        if jti and exp:
            ttl = int(exp) - int(datetime.now(timezone.utc).timestamp())
            if ttl > 0:
                cache_set(_blacklist_key(jti), "1", ttl_seconds=ttl)
    except Exception:
        pass


def get_current_user_from_token(db: Session, token: str) -> User:
    """解析访问令牌并加载当前用户，用于 FastAPI 依赖注入。"""
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise AppException(401, "令牌类型错误")
    if cache_get(_blacklist_key(payload.get("jti", ""))):
        raise AppException(401, "令牌已失效")
    user = UserRepository(db).get_by_id(int(payload["sub"]))
    if user is None or not user.is_active:
        raise AppException(401, "用户不存在或已停用")
    return user
