from typing import Optional

from sqlalchemy import select

from topmovie.domain.models import Right
from topmovie.repository.base_repository import BaseRepository


class RightRepository(BaseRepository):
    """权限数据访问层。"""

    def list_all(self) -> list[Right]:
        """查询全部权限。"""
        return list(self.db.scalars(select(Right).order_by(Right.id)))

    def get_by_code(self, code: str) -> Optional[Right]:
        """按编码查询权限。"""
        return self.db.scalar(select(Right).where(Right.code == code))

    def get_by_id(self, right_id: int) -> Optional[Right]:
        """按主键查询权限。"""
        return self.db.get(Right, right_id)

    def create(self, code: str, name: str, description: Optional[str] = None) -> Right:
        """创建权限。"""
        right = Right(code=code, name=name, description=description)
        self.db.add(right)
        self.db.commit()
        self.db.refresh(right)
        return right
