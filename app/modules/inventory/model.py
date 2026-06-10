from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from app.models.base import Base


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)

    ip = Column(String, index=True, nullable=False)
    mac = Column(String, index=True, nullable=True)
    hostname = Column(String, nullable=True)

    status = Column(String, default="unknown")
    source = Column(String, default="discovery")
    discovery_method = Column(String, default="unknown")

    first_seen = Column(DateTime, default=datetime.now)
    last_seen = Column(DateTime, default=datetime.now)

    friendly_name = Column(String, nullable=True)
    asset_type = Column(String, nullable=True)