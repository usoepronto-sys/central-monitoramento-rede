from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from app.models.base import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)

    asset_id = Column(Integer, index=True, nullable=True)
    event_id = Column(Integer, index=True, nullable=True)

    ip = Column(String, index=True, nullable=True)
    mac = Column(String, index=True, nullable=True)

    severity = Column(String, default="info")
    status = Column(String, default="open")

    title = Column(String, nullable=False)
    message = Column(String, nullable=True)

    source = Column(String, default="events")

    created_at = Column(DateTime, default=datetime.now)
    resolved_at = Column(DateTime, nullable=True)