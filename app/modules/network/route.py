from fastapi import APIRouter

from app.modules.network.service import get_network_summary

router = APIRouter(
    prefix="/api/network",
    tags=["Network"]
)


@router.get("/summary")
def network_summary():
    return get_network_summary()