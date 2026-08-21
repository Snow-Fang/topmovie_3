from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用统一配置，所有环境变量集中在这里管理。"""

    app_name: str = "TopMovie 2"
    version: str = "2.0.0"
    debug: bool = False
    database_url: str = "mysql+pymysql://root:123456@localhost:3306/movie_db"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "dev-secret-change-me-please-use-env-in-production-0123456789"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    default_admin_username: str = "admin"
    default_admin_password: str = "admin123"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
