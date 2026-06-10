from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.modules.inventory.fingerprint import enrich_assets_with_fingerprint
from app.modules.inventory.service import (
    get_inventory_info,
    discover_gateway,
    discover_first_assets,
    discover_assets,
    discover_asset,
    discover_and_save_asset,
    discover_and_save_assets,
    list_assets,
    update_asset_identity
)


class AssetIdentityUpdate(BaseModel):
    friendly_name: str | None = None
    asset_type: str | None = None


router = APIRouter(
    prefix="/api/inventory",
    tags=["Inventory"]
)


@router.get("/info")
def inventory_info():
    return get_inventory_info()


@router.get("/discovery")
def inventory_discovery():
    return discover_gateway()


@router.get("/assets")
def inventory_assets(
    start: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=254)
):
    return {
        "status": "success",
        "start": start,
        "limit": limit,
        "assets": discover_assets(start=start, limit=limit)
    }


@router.get("/assets/first")
def inventory_first_assets():
    return {
        "status": "success",
        "limit": 20,
        "assets": discover_first_assets()
    }


@router.get("/assets/saved")
def inventory_saved_assets():
    return {
        "status": "success",
        "assets": list_assets()
    }


@router.get("/assets/enriched")
def inventory_enriched_assets():
    assets = list_assets()

    return {
        "status": "success",
        "assets": enrich_assets_with_fingerprint(assets)
    }


@router.get("/assets/save")
def inventory_save_assets(
    start: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=254)
):
    return {
        "status": "success",
        "start": start,
        "limit": limit,
        "assets": discover_and_save_assets(start=start, limit=limit)
    }


@router.get("/asset/{ip}")
def inventory_asset(ip: str):
    return discover_asset(ip)


@router.get("/asset/{ip}/save")
def inventory_asset_save(ip: str):
    return discover_and_save_asset(ip)


@router.put("/asset/{asset_id}/identity")
def inventory_asset_identity(asset_id: int, data: AssetIdentityUpdate):
    return update_asset_identity(
        asset_id=asset_id,
        friendly_name=data.friendly_name,
        asset_type=data.asset_type
    )