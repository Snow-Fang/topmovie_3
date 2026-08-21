import json

from topmovie.infra.redis import (
    cache_delete_pattern,
    cache_get,
    cache_set,
    check_rate_limit,
)


def get_json(key: str):
    """读取 JSON 缓存，未命中或解析失败返回 None。"""
    raw = cache_get(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return None


def set_json(key: str, data, ttl_seconds: int) -> None:
    """把可序列化数据写入 Redis 缓存。"""
    cache_set(key, json.dumps(data, ensure_ascii=False, default=str), ttl_seconds)


def invalidate_movie_cache() -> None:
    """电影或分析数据变化后，清除相关缓存。"""
    cache_delete_pattern("analytics:*")


def check_login_rate(ip: str) -> bool:
    """登录接口限流：同一 IP 每分钟最多尝试 5 次。"""
    return check_rate_limit(f"rate:login:{ip}", 5, 60)
