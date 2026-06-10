from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import APP_NAME, APP_VERSION, RUN_SCHEDULER
from app.core.database import create_database

from app.modules.dashboard.route import router as dashboard_router
from app.modules.network.route import router as network_router
from app.modules.inventory.route import router as inventory_router
from app.modules.discovery.route import router as discovery_router
from app.modules.scheduler.route import router as scheduler_router
from app.modules.events.route import router as events_router
from app.modules.alerts.route import router as alerts_router
from app.modules.traffic.route import router as traffic_router
from app.modules.topology.route import router as topology_router
from app.modules.scheduler.service import start_scheduler

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


@app.on_event("startup")
def startup_event():
    create_database()

    if RUN_SCHEDULER:
        start_scheduler()


app.include_router(dashboard_router)
app.include_router(network_router)
app.include_router(inventory_router)
app.include_router(discovery_router)
app.include_router(scheduler_router)
app.include_router(events_router)
app.include_router(alerts_router)
app.include_router(traffic_router)
app.include_router(topology_router)


@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "app": APP_NAME,
        "version": APP_VERSION
    }