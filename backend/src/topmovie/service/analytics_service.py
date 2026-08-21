from topmovie.service import box_office_analytics as analytics
from topmovie.service.cache_service import get_json, set_json


def summary():
    """分析摘要：优先读 Redis，未命中再执行 pandas 计算。"""
    cached = get_json("analytics:summary")
    if cached is not None:
        return cached
    data = analytics.summary()
    set_json("analytics:summary", data, ttl_seconds=300)
    return data


def top(limit: int = 10, sort_by: str = "box_office"):
    """Top 榜单：按排序字段缓存。"""
    key = f"analytics:top:{sort_by}:{limit}"
    cached = get_json(key)
    if cached is not None:
        return cached
    data = analytics.top(limit=limit, sort_by=sort_by)
    set_json(key, data, ttl_seconds=300)
    return data


def by_director():
    """导演维度统计。"""
    cached = get_json("analytics:by-director")
    if cached is not None:
        return cached
    data = analytics.by_director()
    set_json("analytics:by-director", data, ttl_seconds=300)
    return data


def by_genre():
    """类型维度统计。"""
    cached = get_json("analytics:by-genre")
    if cached is not None:
        return cached
    data = analytics.by_genre()
    set_json("analytics:by-genre", data, ttl_seconds=300)
    return data


def by_country():
    """国家/地区维度统计。"""
    cached = get_json("analytics:by-country")
    if cached is not None:
        return cached
    data = analytics.by_country()
    set_json("analytics:by-country", data, ttl_seconds=300)
    return data


def roi():
    """投资回报率统计。"""
    cached = get_json("analytics:roi")
    if cached is not None:
        return cached
    data = analytics.roi()
    set_json("analytics:roi", data, ttl_seconds=300)
    return data
