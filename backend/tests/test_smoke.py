import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_smoke.db"
os.environ["REDIS_URL"] = "redis://localhost:6379/0"

Path("./test_smoke.db").unlink(missing_ok=True)

from fastapi.testclient import TestClient  # noqa: E402

from topmovie.infra.database import Base, engine  # noqa: E402
from topmovie.main import app  # noqa: E402


def test_auth_and_movie_apis():
    """冒烟测试：注册、登录、获取用户、电影列表和分析接口。"""
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["data"]["database"] is True

        register = client.post(
            "/auth/register",
            json={"username": "alice", "email": "alice@test.com", "password": "secret123"},
        )
        assert register.status_code == 200
        assert register.json()["data"]["role"] == "user"
        assert register.json()["data"]["roles"] == ["user"]

        login = client.post(
            "/auth/login",
            json={"username": "alice", "password": "secret123"},
        )
        assert login.status_code == 200
        access_token = login.json()["data"]["access_token"]

        me = client.get("/auth/me", headers={"Authorization": f"Bearer {access_token}"})
        assert me.status_code == 200
        assert me.json()["data"]["username"] == "alice"

        movies = client.get(
            "/movies/?page=1&page_size=30",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert movies.status_code == 200
        assert movies.json()["data"]["total"] == 30

        summary = client.get(
            "/api/analytics/douban/summary",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert summary.status_code == 200
        assert summary.json()["data"]["total_movies"] == 30
