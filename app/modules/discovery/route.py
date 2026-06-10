from fastapi import APIRouter, Query

from app.modules.discovery.service import (
    run_discovery_window,
    run_discovery_all_ranges,
    get_discovery_summary
)

router = APIRouter(
    prefix="/api/discovery",
    tags=["Discovery"]
)


@router.get("/summary")
def discovery_summary():
    return get_discovery_summary()


@router.get("/scan")
def discovery_scan(
    start: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=254)
):
    return run_discovery_window(
        start=start,
        limit=limit
    )


@router.get("/scan-all")
def discovery_scan_all():
    return run_discovery_all_ranges()