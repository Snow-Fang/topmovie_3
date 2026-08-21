
import os
from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base

from topmovie.core.config import settings

DATABASE_URL = settings.database_url

engine = create_engine(
    DATABASE_URL,
    echo=os.getenv("SQL_ECHO", "false").lower() == "true",
    pool_size=5,
    max_overflow=10,
    future=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    future=True,
)

Base = declarative_base()


def get_db() -> Generator:
    """FastAPI 数据库会话依赖，请求结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_schema():
    """创建缺失的表，并给旧的 movies 表补充新增字段和外键。"""
    Base.metadata.create_all(bind=engine)

    if engine.dialect.name != "mysql":
        # PostgreSQL / Neon 上 create_all 会直接创建完整表结构
        return

    inspector = inspect(engine)
    if not inspector.has_table("movies"):
        return

    existing_columns = {column["name"] for column in inspector.get_columns("movies")}
    alterations = [
        ("country", "ALTER TABLE movies ADD COLUMN country VARCHAR(100) NULL"),
        ("director_id", "ALTER TABLE movies ADD COLUMN director_id INT NULL"),
        ("studio_id", "ALTER TABLE movies ADD COLUMN studio_id INT NULL"),
        ("budget", "ALTER TABLE movies ADD COLUMN budget FLOAT NULL"),
        ("total_box_office", "ALTER TABLE movies ADD COLUMN total_box_office FLOAT NULL"),
    ]
    foreign_keys = [
        ("director_id", "directors(id)", "fk_movies_director"),
        ("studio_id", "studios(id)", "fk_movies_studio"),
    ]

    with engine.begin() as connection:
        for column, statement in alterations:
            if column not in existing_columns:
                connection.execute(text(statement))

        inspector = inspect(engine)
        new_columns = {column["name"] for column in inspector.get_columns("movies")}
        existing_fks = {
            constraint["name"]
            for constraint in inspector.get_foreign_keys("movies")
        }
        for column, reference, constraint_name in foreign_keys:
            if column in new_columns and constraint_name not in existing_fks:
                connection.execute(
                    text(
                        f"ALTER TABLE movies ADD CONSTRAINT {constraint_name} "
                        f"FOREIGN KEY ({column}) REFERENCES {reference} ON DELETE SET NULL"
                    )
                )


print("数据库已创建成功")
