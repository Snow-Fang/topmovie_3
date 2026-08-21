import json
from pathlib import Path

from sqlalchemy import select, text

from topmovie.domain.models import Actor, Director, Movie, Right, Role, Studio, User, movie_actors
from topmovie.infra.database import SessionLocal, engine, ensure_schema


def get_or_create(db, model, **kwargs):
    """按唯一字段查找，不存在则创建。"""
    instance = db.query(model).filter_by(**kwargs).one_or_none()
    if instance:
        return instance
    instance = model(**kwargs)
    db.add(instance)
    db.flush()
    return instance


def seed_top30():
    """从 data/douban_top30.json 导入豆瓣 Top30 电影数据。"""
    ensure_schema()
    data_path = Path(__file__).resolve().parents[3] / "data" / "douban_top30.json"
    payload = json.loads(data_path.read_text(encoding="utf-8"))

    db = SessionLocal()
    try:
        if engine.dialect.name == "postgresql":
            db.execute(
                text(
                    "TRUNCATE TABLE directors, studios, actors, movies "
                    "RESTART IDENTITY CASCADE"
                )
            )
            db.commit()
        else:
            db.execute(movie_actors.delete())
            db.query(Movie).delete()
            db.query(Director).delete()
            db.query(Studio).delete()
            db.query(Actor).delete()
            db.commit()
            if engine.dialect.name == "mysql":
                for table_name in ("movies", "directors", "studios", "actors"):
                    db.execute(text(f"ALTER TABLE {table_name} AUTO_INCREMENT = 1"))
                db.commit()

        for item in payload["movies"]:
            director = get_or_create(db, Director, name=item["director"])
            studio = get_or_create(db, Studio, name=item["studio"])
            actors = [get_or_create(db, Actor, name=name) for name in item["actors"]]

            movie = Movie(
                title=item["title"],
                director=item["director"],
                genre=item["genre"],
                rating=item["rating"],
                release_year=item["release_year"],
                country=item.get("country"),
                director_ref=director,
                studio_ref=studio,
                budget=item.get("budget"),
                total_box_office=item.get("total_box_office"),
            )
            db.add(movie)
            db.flush()
            movie.actors = actors

        db.commit()
        print(f"豆瓣 Top30 数据导入完成，共 {len(payload['movies'])} 部电影")
    finally:
        db.close()


def repair_movie_relations():
    """回填历史电影的导演外键，修复前端新增电影缺少导演关系的问题。"""
    db = SessionLocal()
    try:
        movies = db.query(Movie).filter(Movie.director_id.is_(None)).all()
        for movie in movies:
            if movie.director:
                movie.director_ref = get_or_create(db, Director, name=movie.director)
        db.commit()
    finally:
        db.close()


DEFAULT_ROLES = [
    ("admin", "管理员", "拥有系统全部管理权限"),
    ("user", "普通用户", "只能查看电影和分析"),
]

DEFAULT_RIGHTS = [
    ("movie:read", "查看电影", "查看电影列表和详情"),
    ("movie:create", "新增电影", "新增电影记录"),
    ("movie:update", "修改电影", "修改电影记录"),
    ("movie:delete", "删除电影", "删除电影记录"),
    ("analytics:read", "查看分析", "查看票房分析接口"),
    ("user:manage", "用户管理", "管理用户与角色分配"),
    ("role:manage", "角色管理", "管理角色与权限分配"),
]

ROLE_RIGHT_MAP = {
    "admin": [item[0] for item in DEFAULT_RIGHTS],
    "user": ["movie:read", "analytics:read"],
}


def seed_roles_and_rights():
    """初始化角色和权限，并为历史用户回填角色关系。"""
    db = SessionLocal()
    try:
        roles = {}
        for code, name, description in DEFAULT_ROLES:
            role = db.scalar(select(Role).where(Role.code == code))
            if role is None:
                role = Role(code=code, name=name, description=description)
                db.add(role)
                db.flush()
            role.name = name
            role.description = description
            roles[code] = role

        rights = {}
        for code, name, description in DEFAULT_RIGHTS:
            right = db.scalar(select(Right).where(Right.code == code))
            if right is None:
                right = Right(code=code, name=name, description=description)
                db.add(right)
                db.flush()
            right.name = name
            right.description = description
            rights[code] = right

        for role_code, right_codes in ROLE_RIGHT_MAP.items():
            roles[role_code].rights = [rights[code] for code in right_codes]

        for user in db.query(User).all():
            if not user.roles:
                legacy_role = user.role or "user"
                user.roles.append(roles.get(legacy_role) or roles["user"])

        db.commit()
    finally:
        db.close()
