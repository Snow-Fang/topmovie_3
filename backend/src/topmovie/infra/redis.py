from typing import Optional

from redis import Redis

from topmovie.core.config import settings

_client: Optional[Redis] = None
_available: Optional[bool] = None


def get_redis() -> Optional[Redis]:
    """懒加载 Redis 客户端；连接失败时降级为无缓存模式。"""
    global _client, _available
    if _available is None:
        try:
            candidate = Redis.from_url(
                settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=2,
            )
            candidate.ping()
            _client = candidate
            _available = True
        except Exception:
            _client = None
            _available = False
    return _client if _available else None


def cache_get(key: str) -> Optional[str]:
    """读取字符串缓存。"""
    client = get_redis()
    if client is None:
        return None
    try:
        return client.get(key)
    except Exception:
        return None


def cache_set(key: str, value: str, ttl_seconds: int) -> None:
    """写入字符串缓存并设置过期时间。"""
    client = get_redis()
    if client is None:
        return
    try:
        client.setex(key, ttl_seconds, value)
    except Exception:
        pass


def cache_delete(key: str) -> None:
    """删除单个缓存键。"""
    client = get_redis()
    if client is None:
        return
    try:
        client.delete(key)
    except Exception:
        pass


def cache_delete_pattern(pattern: str) -> None:
    """按通配符删除缓存，用于数据变更后主动失效。"""
    client = get_redis()
    if client is None:
        return
    try:
        keys = list(client.scan_iter(match=pattern, count=100))
        if keys:
            client.delete(*keys)
    except Exception:
        pass


def check_rate_limit(key: str, limit: int, window_seconds: int) -> bool:
    """Redis 固定窗口限流；Redis 不可用时放行。"""
    client = get_redis()
    if client is None:
        return True
    try:
        count = client.incr(key)
        if count == 1:
            client.expire(key, window_seconds)
        return count <= limit
    except Exception:
        return True
