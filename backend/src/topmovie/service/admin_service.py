from sqlalchemy import select
from sqlalchemy.orm import Session

from topmovie.core.exceptions import AppException
from topmovie.domain.models import Right, Role, User
from topmovie.repository.audit_repository import AuditRepository
from topmovie.repository.role_repository import RoleRepository


class AdminService:
    """权限管理服务：用户角色分配、角色权限分配。"""

    def __init__(self, db: Session):
        self.db = db
        self.audit_repo = AuditRepository(db)

    def list_users(self) -> list[dict]:
        """查询用户列表并附带角色编码。"""
        users = self.db.scalars(select(User).order_by(User.id)).all()
        return [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": [role.code for role in user.roles] or [user.role],
                "roles": [role.code for role in user.roles],
                "is_active": user.is_active,
                "created_at": user.created_at,
            }
            for user in users
        ]

    def assign_user_roles(self, user_id: int, role_ids: list[int], operator_id: int) -> User:
        """替换用户的角色集合。"""
        user = self.db.get(User, user_id)
        if user is None:
            raise AppException(404, "用户不存在")
        roles = list(self.db.scalars(select(Role).where(Role.id.in_(role_ids))))
        user.roles = roles
        self.db.commit()
        self.audit_repo.create(
            action="ASSIGN_ROLES",
            resource="user",
            user_id=operator_id,
            resource_id=str(user_id),
            detail=",".join(role.code for role in roles),
        )
        return user

    def list_roles(self) -> list[dict]:
        """查询角色列表并附带权限编码。"""
        roles = RoleRepository(self.db).list_all()
        return [
            {
                "id": role.id,
                "code": role.code,
                "name": role.name,
                "description": role.description,
                "rights": [right.code for right in role.rights],
            }
            for role in roles
        ]

    def update_role_rights(self, role_id: int, right_ids: list[int], operator_id: int) -> Role:
        """替换角色的权限集合。"""
        role = self.db.get(Role, role_id)
        if role is None:
            raise AppException(404, "角色不存在")
        rights = list(self.db.scalars(select(Right).where(Right.id.in_(right_ids))))
        role.rights = rights
        self.db.commit()
        self.audit_repo.create(
            action="ASSIGN_RIGHTS",
            resource="role",
            user_id=operator_id,
            resource_id=str(role_id),
            detail=",".join(right.code for right in rights),
        )
        return role

    def list_rights(self) -> list[dict]:
        """查询全部权限。"""
        rights = self.db.scalars(select(Right).order_by(Right.id)).all()
        return [
            {
                "id": right.id,
                "code": right.code,
                "name": right.name,
                "description": right.description,
            }
            for right in rights
        ]
