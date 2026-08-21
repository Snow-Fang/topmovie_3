from typing import Optional

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from topmovie.core.exceptions import AppException
from topmovie.domain.models import User
from topmovie.infra.database import get_db
from topmovie.service.permission_service import get_user_right_codes
from topmovie.service.auth_service import get_current_user_from_token


def get_bearer_token(authorization: Optional[str] = Header(None)) -> str:
    """从 Authorization 头中提取 Bearer Token。"""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AppException(401, "未提供访问令牌")
    return authorization.split(" ", 1)[1].strip()


def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(get_bearer_token),
) -> User:
    """FastAPI 依赖：解析令牌并返回当前用户。"""
    return get_current_user_from_token(db, token)


def require_permission(*codes: str):
    """FastAPI 依赖工厂：要求当前用户拥有指定权限码之一。"""

    def checker(
        user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> User:
        user_rights = get_user_right_codes(db, user)
        if not any(code in user_rights for code in codes):
            raise AppException(403, "权限不足")
        return user

    return checker
