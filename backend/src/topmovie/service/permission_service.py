from sqlalchemy import select
from sqlalchemy.orm import Session

from topmovie.domain.models import Right, User, role_rights


def get_user_right_codes(db: Session, user: User) -> set[str]:
    """解析用户所有角色拥有的权限码集合。"""
    if not user.roles:
        return set()
    role_ids = [role.id for role in user.roles]
    rows = db.execute(
        select(Right.code)
        .join(role_rights, role_rights.c.right_id == Right.id)
        .where(role_rights.c.role_id.in_(role_ids))
    ).scalars().all()
    return set(rows)
