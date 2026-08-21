from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from topmovie.api.deps import require_permission
from topmovie.core.response import ok
from topmovie.service import analytics_service as analytics

analytics_api = APIRouter(prefix="/api/analytics/douban", tags=["豆瓣 Top30 票房分析"])


@analytics_api.get("/summary")
def get_summary(_=Depends(require_permission("analytics:read"))):
    return ok(data=analytics.summary())


@analytics_api.get("/top")
def get_top(
    limit: int = Query(10, ge=1, le=30),
    sort_by: str = Query("box_office", pattern="^(box_office|rating|year)$"),
    _=Depends(require_permission("analytics:read")),
):
    return ok(data=analytics.top(limit=limit, sort_by=sort_by))


@analytics_api.get("/by-director")
def get_by_director(_=Depends(require_permission("analytics:read"))):
    return ok(data=analytics.by_director())


@analytics_api.get("/by-genre")
def get_by_genre(_=Depends(require_permission("analytics:read"))):
    return ok(data=analytics.by_genre())


@analytics_api.get("/by-country")
def get_by_country(_=Depends(require_permission("analytics:read"))):
    return ok(data=analytics.by_country())


@analytics_api.get("/roi")
def get_roi(_=Depends(require_permission("analytics:read"))):
    return ok(data=analytics.roi())


@analytics_api.get("/export")
def export_csv(_=Depends(require_permission("analytics:read"))):
    return Response(
        content=analytics.export_csv(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=douban_top30.csv"},
    )
