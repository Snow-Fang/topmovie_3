from datetime import datetime
from sqlalchemy import (

    Boolean,
    Column,
    Float,
    ForeignKey,
    Integer,
    String,
    DateTime,
    Table,
)
from sqlalchemy.orm import relationship
from topmovie.infra.database import Base

# SQLAlchemy ORM 模型：一个类对应一张数据库表，一个对象对应一行数据


class User(Base):
    """系统用户表：登录认证与角色权限的基础。"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), nullable=False, unique=True, index=True)
    email = Column(String(128), nullable=False, unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="user", index=True, comment="兼容字段，权限判断以 roles 为准")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    roles = relationship("Role", secondary="user_roles", back_populates="users")


class Role(Base):
    """角色表：用户和权限之间的中间概念。"""

    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(64), nullable=False, unique=True, index=True)
    name = Column(String(64), nullable=False)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    users = relationship("User", secondary="user_roles", back_populates="roles")
    rights = relationship("Right", secondary="role_rights", back_populates="roles")


class Right(Base):
    """权限表：定义系统里可执行的细粒度操作。"""

    __tablename__ = "rights"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(64), nullable=False, unique=True, index=True)
    name = Column(String(64), nullable=False)
    description = Column(String(255), nullable=True)
    roles = relationship("Role", secondary="role_rights", back_populates="rights")


user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
)


role_rights = Table(
    "role_rights",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("right_id", Integer, ForeignKey("rights.id"), primary_key=True),
)


class AuditLog(Base):
    """操作审计日志：记录谁在什么时间对哪个资源做了什么。"""

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(64), nullable=False)
    resource = Column(String(64), nullable=False)
    resource_id = Column(String(64), nullable=True)
    detail = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)


class Director(Base):
    """导演表"""
    __tablename__ = "directors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    movies = relationship("Movie", back_populates="director_ref")


class Studio(Base):
    """出品公司表"""
    __tablename__ = "studios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, unique=True, index=True)
    movies = relationship("Movie", back_populates="studio_ref")


class Actor(Base):
    """演员表"""
    __tablename__ = "actors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    movies = relationship("Movie", secondary="movie_actors", back_populates="actors")


movie_actors = Table(
    "movie_actors",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.id"), primary_key=True),
    Column("actor_id", Integer, ForeignKey("actors.id"), primary_key=True),
)


class Movie(Base):
    """电影模型类，映射到数据库中的movies表"""
    __tablename__ = "movies"  # 告诉 ORM 这张表在数据库里叫 movies

    # Column(...) 定义一列：类型、是否主键、是否自增、是否允许为空
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False, index=True)  # 标题；NOT NULL 表示不能为空
    director = Column(String(100), nullable=False, index=True)  # 导演
    genre = Column(String(50), nullable=False, index=True)  # 类型
    rating = Column(Float, nullable=False)  # 评分（小数）
    release_year= Column(Integer, nullable=False)  # 上映年份（整数）
    country = Column(String(100), nullable=True)
    director_id = Column(Integer, ForeignKey("directors.id", name="fk_movies_director", ondelete="SET NULL"), nullable=True)
    studio_id = Column(Integer, ForeignKey("studios.id", name="fk_movies_studio", ondelete="SET NULL"), nullable=True)
    budget = Column(Float, nullable=True)
    total_box_office = Column(Float, nullable=True)
    # default=datetime.utcnow：插入时如果没有手动赋值，就用当前时间
    created_at = Column(DateTime, default=datetime.utcnow)

    director_ref = relationship("Director", back_populates="movies")
    studio_ref = relationship("Studio", back_populates="movies")
    actors = relationship("Actor", secondary="movie_actors", back_populates="movies")

print("电影模型类已定义成功。")
