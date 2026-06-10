from fastapi import APIRouter

from app.modules.traffic.service import get_network_traffic

router = APIRouter(
    prefix="/api/traffic",
    tags=["Traffic"]
)


@router.get("/summary")
def traffic_summary():
    return get_network_traffic()