import ipaddress
from concurrent.futures import ThreadPoolExecutor, as_completed

from app.core.config import DISCOVERY_RANGES, DISCOVERY_WORKERS
from app.modules.inventory.service import (
    discover_asset,
    save_or_update_asset,
    list_assets
)


def scan_single_ip(ip):
    asset = discover_asset(
        ip=str(ip),
        source="discovery"
    )

    if asset["status"] in ["online", "reachable"]:
        return save_or_update_asset(asset)

    return None


def run_discovery_range(network_range):
    network = ipaddress.IPv4Network(
        network_range,
        strict=False
    )

    saved_assets = []

    with ThreadPoolExecutor(max_workers=DISCOVERY_WORKERS) as executor:
        futures = [
            executor.submit(scan_single_ip, host)
            for host in network.hosts()
        ]

        for future in as_completed(futures):
            result = future.result()

            if result:
                saved_assets.append(result)

    return {
        "network": str(network),
        "hosts": network.num_addresses - 2,
        "found": len(saved_assets),
        "assets": saved_assets
    }


def run_discovery_all_ranges():
    results = []
    total_found = 0

    for network_range in DISCOVERY_RANGES:
        result = run_discovery_range(network_range)
        results.append(result)
        total_found += result["found"]

    return {
        "status": "success",
        "ranges": DISCOVERY_RANGES,
        "total_found": total_found,
        "results": results
    }


def run_discovery_window(start=1, limit=20):
    first_range = DISCOVERY_RANGES[0]

    network = ipaddress.IPv4Network(
        first_range,
        strict=False
    )

    hosts = list(network.hosts())

    start_index = max(start - 1, 0)
    end_index = min(start_index + limit, len(hosts))

    saved_assets = []

    with ThreadPoolExecutor(max_workers=DISCOVERY_WORKERS) as executor:
        futures = [
            executor.submit(scan_single_ip, host)
            for host in hosts[start_index:end_index]
        ]

        for future in as_completed(futures):
            result = future.result()

            if result:
                saved_assets.append(result)

    return {
        "status": "success",
        "start": start,
        "limit": limit,
        "found": len(saved_assets),
        "saved": len(saved_assets),
        "assets": saved_assets
    }


def get_discovery_summary():
    assets = list_assets()

    online_assets = [
        asset for asset in assets
        if asset["status"] in ["online", "reachable"]
    ]

    offline_assets = [
        asset for asset in assets
        if asset["status"] == "offline"
    ]

    return {
        "status": "success",
        "known_assets": len(assets),
        "online_assets": len(online_assets),
        "offline_assets": len(offline_assets),
        "ranges": DISCOVERY_RANGES,
        "workers": DISCOVERY_WORKERS
    }