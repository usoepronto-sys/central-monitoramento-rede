import ipaddress

from app.modules.inventory.fingerprint import enrich_assets_with_fingerprint
from app.modules.inventory.service import list_assets


def get_network_segment(ip):
    try:
        address = ipaddress.IPv4Address(ip)
        return f"{address.packed[0]}.{address.packed[1]}.{address.packed[2]}.0/24"
    except Exception:
        return "Desconhecida"


def is_gateway_candidate(asset):
    ip = asset.get("ip")

    if not ip:
        return False

    return ip.endswith(".1")


def get_gateway_rank(asset):
    ip = asset.get("ip")

    if ip == "192.168.1.1":
        return 1

    if ip == "192.168.15.1":
        return 2

    if ip and ip.endswith(".1"):
        return 3

    return 9


def classify_gateway(asset):
    rank = get_gateway_rank(asset)

    if rank == 1:
        return "Gateway Principal"

    if rank == 2:
        return "Gateway Intermediário"

    if rank == 3:
        return "Gateway Secundário"

    return "Ativo"


def build_topology():
    assets = enrich_assets_with_fingerprint(list_assets())

    enriched_assets = []

    for asset in assets:
        item = dict(asset)
        item["network_segment"] = get_network_segment(item.get("ip"))
        item["is_gateway"] = is_gateway_candidate(item)
        item["topology_role"] = classify_gateway(item)
        item["gateway_rank"] = get_gateway_rank(item)
        enriched_assets.append(item)

    gateways = [
        asset for asset in enriched_assets
        if asset["is_gateway"]
    ]

    gateways = sorted(
        gateways,
        key=lambda item: (
            item["gateway_rank"],
            item.get("ip") or ""
        )
    )

    main_gateway = gateways[0] if gateways else None

    intermediate_gateways = [
        gateway for gateway in gateways
        if gateway["gateway_rank"] == 2
    ]

    secondary_gateways = [
        gateway for gateway in gateways
        if gateway["gateway_rank"] >= 3
    ]

    parent_gateway = None

    if intermediate_gateways:
        parent_gateway = intermediate_gateways[0]
    elif main_gateway:
        parent_gateway = main_gateway

    segments = {}

    for asset in enriched_assets:
        segment = asset["network_segment"]

        if segment not in segments:
            segments[segment] = {
                "network": segment,
                "gateway": None,
                "devices": [],
                "parent_gateway": parent_gateway
            }

        if asset["is_gateway"]:
            segments[segment]["gateway"] = asset
        else:
            segments[segment]["devices"].append(asset)

    smart_tree = {
        "internet": {
            "label": "Internet",
            "status": "online"
        },
        "main_gateway": main_gateway,
        "parent_gateway": parent_gateway,
        "segments": list(segments.values())
    }

    return {
        "status": "success",
        "total_assets": len(enriched_assets),
        "total_gateways": len(gateways),
        "total_segments": len(segments),
        "main_gateway": main_gateway,
        "parent_gateway": parent_gateway,
        "gateways": gateways,
        "segments": list(segments.values()),
        "smart_tree": smart_tree
    }