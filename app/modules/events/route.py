from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.modules.events.service import (
    create_event,
    list_events,
    list_events_by_asset
)


class EventCreateRequest(BaseModel):
    asset_id: int | None = None
    ip: str | None = None
    mac: str | None = None
    event_type: str = "DISCOVERY"
    old_status: str | None = None
    new_status: str | None = None
    message: str | None = None
    source: str = "manual"


router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


@router.get("/")
def events_list(
    limit: int = Query(default=50, ge=1, le=500)
):
    return {
        "status": "success",
        "events": list_events(limit=limit)
    }


@router.get("/asset/{asset_id}")
def events_by_asset(
    asset_id: int,
    limit: int = Query(default=50, ge=1, le=500)
):
    return {
        "status": "success",
        "asset_id": asset_id,
        "events": list_events_by_asset(
            asset_id=asset_id,
            limit=limit
        )
    }


@router.post("/")
def events_create(data: EventCreateRequest):
    return create_event(
        asset_id=data.asset_id,
        ip=data.ip,
        mac=data.mac,
        event_type=data.event_type,
        old_status=data.old_status,
        new_status=data.new_status,
        message=data.message,
        source=data.source
    )