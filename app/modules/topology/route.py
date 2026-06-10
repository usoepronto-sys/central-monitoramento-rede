from fastapi import APIRouter

from app.modules.topology.service import build_topology

router = APIRouter(
    prefix="/api/topology",
    tags=["Topology"]
)


@router.get("/summary")
def topology_summary():
    return build_topology()