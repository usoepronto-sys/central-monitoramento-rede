from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(tags=["Dashboard"])

templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(
        request,
        "dashboard.html"
    )


@router.get("/ativos", response_class=HTMLResponse)
def assets_page(request: Request):
    return templates.TemplateResponse(
        request,
        "assets.html"
    )


@router.get("/eventos", response_class=HTMLResponse)
def events_page(request: Request):
    return templates.TemplateResponse(
        request,
        "events.html"
    )


@router.get("/alertas", response_class=HTMLResponse)
def alerts_page(request: Request):
    return templates.TemplateResponse(
        request,
        "alerts.html"
    )


@router.get("/topologia", response_class=HTMLResponse)
def topology_page(request: Request):
    return templates.TemplateResponse(
        request,
        "topology.html"
    )