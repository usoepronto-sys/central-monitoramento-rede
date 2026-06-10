from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from app.models.base import Base


class AssetEvent(Base):
    __tablename__ = "asset_events"

    id = Column(Integer, primary_key=True, index=True)

    asset_id = Column(Integer, index=True, nullable=True)
    ip = Column(String, index=True, nullable=True)
    mac = Column(String, index=True, nullable=True)

    event_type = Column(String, nullable=False)
    old_status = Column(String, nullable=True)
    new_status = Column(String, nullable=True)

    message = Column(String, nullable=True)
    source = Column(String, default="system")

    created_at = Column(DateTime, default=datetime.now)