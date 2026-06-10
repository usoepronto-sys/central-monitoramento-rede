from fastapi import APIRouter

from app.modules.scheduler.service import get_scheduler_status

router = APIRouter(
    prefix="/api/scheduler",
    tags=["Scheduler"]
)


@router.get("/status")
def scheduler_status():
    return get_scheduler_status()