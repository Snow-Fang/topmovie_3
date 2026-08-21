from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from topmovie.api.deps import require_permission
from topmovie.api.schemas import AssignRightsRequest, AssignRolesRequest
from topmovie.core.response import ok
from topmovie.domain.models import User
from topmovie.infra.database import get_db
from topmovie.service.admin_service import AdminService

admin_router = APIRouter(prefix="/admin", tags=["权限管理"])


@admin_router.get("/users", summary="用户列表（管理员）")
def list_users(
    db: Session = Depends(get_db),
    _=Depends(require_permission("user:manage")),
):
    """查询用户列表及其角色。"""
    return ok(data=AdminService(db).list_users())


@admin_router.put("/users/{user_id}/roles", summary="分配用户角色（管理员）")
def assign_user_roles(
    user_id: int,
    payload: AssignRolesRequest,
    db: Session = Depends(get_db),
    operator: User = Depends(require_permission("user:manage")),
):
    """给指定用户分配角色。"""
    AdminService(db).assign_user_roles(user_id, payload.role_ids, operator.id)
    return ok(msg="角色分配成功")


@admin_router.get("/roles", summary="角色列表（管理员）")
def list_roles(
    db: Session = Depends(get_db),
    _=Depends(require_permission("role:manage")),
):
    """查询角色及其权限。"""
    return ok(data=AdminService(db).list_roles())


@admin_router.put("/roles/{role_id}/rights", summary="分配角色权限（管理员）")
def assign_role_rights(
    role_id: int,
    payload: AssignRightsRequest,
    db: Session = Depends(get_db),
    operator: User = Depends(require_permission("role:manage")),
):
    """给指定角色分配权限。"""
    AdminService(db).update_role_rights(role_id, payload.right_ids, operator.id)
    return ok(msg="权限分配成功")


@admin_router.get("/rights", summary="权限列表（管理员）")
def list_rights(
    db: Session = Depends(get_db),
    _=Depends(require_permission("role:manage")),
):
    """查询全部权限。"""
    return ok(data=AdminService(db).list_rights())
