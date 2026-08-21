from datetime import datetime, timedelta, timezone
from uuid import uuid4

import bcrypt
import jwt

from topmovie.core.config import settings


def hash_password(password: str) -> str:
    """密码加盐哈希，数据库中不保存明文密码。"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """校验用户输入的密码与数据库哈希是否一致。"""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


def create_access_token(user_id: int, roles: list[str]) -> str:
    """签发短期访问令牌，包含用户身份、角色和唯一 jti。"""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "roles": roles,
        "type": "access",
        "jti": uuid4().hex,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_refresh_token() -> str:
    """签发不透明刷新令牌，实际值只保存在 Redis 中。"""
    return uuid4().hex


def decode_token(token: str) -> dict:
    """解析并校验 JWT，失败时抛出 jwt 异常。"""
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
