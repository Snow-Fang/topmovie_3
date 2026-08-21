from typing import Optional

from sqlalchemy import select

from topmovie.domain.models import User
from topmovie.repository.base_repository import BaseRepository


class UserRepository(BaseRepository):
    """用户数据访问层，只负责查询和写入用户表。"""

    def get_by_username(self, username: str) -> Optional[User]:
        """按用户名查询用户。"""
        return self.db.scalar(select(User).where(User.username == username))

    def get_by_email(self, email: str) -> Optional[User]:
        """按邮箱查询用户。"""
        return self.db.scalar(select(User).where(User.email == email))

    def get_by_id(self, user_id: int) -> Optional[User]:
        """按主键查询用户。"""
        return self.db.get(User, user_id)

    def create(
        self,
        username: str,
        email: str,
        hashed_password: str,
        role: str = "user",
    ) -> User:
        """创建新用户并提交事务。"""
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            role=role,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
