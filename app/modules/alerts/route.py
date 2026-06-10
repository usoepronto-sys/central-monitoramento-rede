from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.modules.alerts.service import (
    create_alert,
    list_alerts,
    count_open_alerts,
    resolve_alert
)


class AlertCreateRequest(BaseModel):
    asset_id: int | None = None
    event_id: int | None = None
    ip: str | None = None
    mac: str | None = None
    severity: str = "info"
    status: str = "open"
    title: str = "Alerta"
    message: str | None = None
    source: str = "manual"


router = APIRouter(
    prefix="/api/alerts",
    tags=["Alerts"]
)


@router.get("/")
def alerts_list(
    limit: int = Query(default=50, ge=1, le=500)
):
    return {
        "status": "success",
        "alerts": list_alerts(limit=limit)
    }


@router.get("/summary")
def alerts_summary():
    return {
        "status": "success",
        "open_alerts": count_open_alerts()
    }


@router.post("/")
def alerts_create(data: AlertCreateRequest):
    return create_alert(
        asset_id=data.asset_id,
        event_id=data.event_id,
        ip=data.ip,
        mac=data.mac,
        severity=data.severity,
        status=data.status,
        title=data.title,
        message=data.message,
        source=data.source
    )


@router.put("/{alert_id}/resolve")
def alerts_resolve(alert_id: int):
    return resolve_alert(alert_id)