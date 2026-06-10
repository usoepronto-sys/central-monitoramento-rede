from app.core.database import SessionLocal
from app.modules.events.model import AssetEvent


def event_to_dict(event):
    return {
        "id": event.id,
        "asset_id": event.asset_id,
        "ip": event.ip,
        "mac": event.mac,
        "event_type": event.event_type,
        "old_status": event.old_status,
        "new_status": event.new_status,
        "message": event.message,
        "source": event.source,
        "created_at": event.created_at
    }


def create_event(
    asset_id=None,
    ip=None,
    mac=None,
    event_type="DISCOVERY",
    old_status=None,
    new_status=None,
    message=None,
    source="system"
):
    db = SessionLocal()

    try:
        event = AssetEvent(
            asset_id=asset_id,
            ip=ip,
            mac=mac,
            event_type=event_type,
            old_status=old_status,
            new_status=new_status,
            message=message,
            source=source
        )

        db.add(event)
        db.commit()
        db.refresh(event)

        return event_to_dict(event)

    finally:
        db.close()


def list_events(limit=50):
    db = SessionLocal()

    try:
        events = (
            db.query(AssetEvent)
            .order_by(AssetEvent.created_at.desc())
            .limit(limit)
            .all()
        )

        return [event_to_dict(event) for event in events]

    finally:
        db.close()


def list_events_by_asset(asset_id, limit=50):
    db = SessionLocal()

    try:
        events = (
            db.query(AssetEvent)
            .filter(AssetEvent.asset_id == asset_id)
            .order_by(AssetEvent.created_at.desc())
            .limit(limit)
            .all()
        )

        return [event_to_dict(event) for event in events]

    finally:
        db.close()