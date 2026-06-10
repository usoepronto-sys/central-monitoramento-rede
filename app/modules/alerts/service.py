from datetime import datetime

from app.core.database import SessionLocal
from app.modules.alerts.model import Alert


def alert_to_dict(alert):
    return {
        "id": alert.id,
        "asset_id": alert.asset_id,
        "event_id": alert.event_id,
        "ip": alert.ip,
        "mac": alert.mac,
        "severity": alert.severity,
        "status": alert.status,
        "title": alert.title,
        "message": alert.message,
        "source": alert.source,
        "created_at": alert.created_at,
        "resolved_at": alert.resolved_at
    }


def create_alert(
    asset_id=None,
    event_id=None,
    ip=None,
    mac=None,
    severity="info",
    status="open",
    title="Alerta",
    message=None,
    source="events"
):
    db = SessionLocal()

    try:
        alert = Alert(
            asset_id=asset_id,
            event_id=event_id,
            ip=ip,
            mac=mac,
            severity=severity,
            status=status,
            title=title,
            message=message,
            source=source
        )

        db.add(alert)
        db.commit()
        db.refresh(alert)

        return alert_to_dict(alert)

    finally:
        db.close()


def list_alerts(limit=50):
    db = SessionLocal()

    try:
        alerts = (
            db.query(Alert)
            .order_by(Alert.created_at.desc())
            .limit(limit)
            .all()
        )

        return [alert_to_dict(alert) for alert in alerts]

    finally:
        db.close()


def count_open_alerts():
    db = SessionLocal()

    try:
        return (
            db.query(Alert)
            .filter(Alert.status == "open")
            .count()
        )

    finally:
        db.close()


def resolve_alert(alert_id):
    db = SessionLocal()

    try:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()

        if not alert:
            return {
                "status": "error",
                "message": "Alerta não encontrado"
            }

        alert.status = "resolved"
        alert.resolved_at = datetime.now()

        db.commit()
        db.refresh(alert)

        return {
            "status": "success",
            "alert": alert_to_dict(alert)
        }

    finally:
        db.close()