from typing import Optional

from sqlalchemy import select

from topmovie.domain.models import Right, Role
from topmovie.repository.base_repository import BaseRepository


class RoleRepository(BaseRepository):
    """角色数据访问层。"""

    def list_all(self) -> list[Role]:
        """查询全部角色。"""
        return list(self.db.scalars(select(Role).order_by(Role.id)))

    def get_by_code(self, code: str) -> Optional[Role]:
        """按编码查询角色。"""
        return self.db.scalar(select(Role).where(Role.code == code))

    def get_by_id(self, role_id: int) -> Optional[Role]:
        """按主键查询角色。"""
        return self.db.get(Role, role_id)

    def create(self, code: str, name: str, description: Optional[str] = None) -> Role:
        """创建角色。"""
        role = Role(code=code, name=name, description=description)
        self.db.add(role)
        self.db.commit()
        self.db.refresh(role)
        return role

    def set_rights(self, role: Role, rights: list[Right]) -> None:
        """替换角色的权限集合。"""
        role.rights = rights
        self.db.commit()
