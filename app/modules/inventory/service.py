import ipaddress
import platform
import re
import subprocess
from datetime import datetime

from app.core.database import SessionLocal
from app.modules.alerts.service import create_alert
from app.modules.events.service import create_event
from app.modules.inventory.model import Asset
from app.modules.network.service import get_network_summary


def get_inventory_info():
    network_data = get_network_summary()
    network_range = network_data.get("network_range")

    if not network_range or network_range == "Não encontrada":
        return {
            "status": "warning",
            "message": "Faixa de rede não encontrada",
            "network": None,
            "first_ip": None,
            "last_ip": None,
            "usable_hosts": 0
        }

    network = ipaddress.IPv4Network(network_range, strict=False)
    hosts = list(network.hosts())

    return {
        "status": "ready",
        "network": network_range,
        "first_ip": str(hosts[0]),
        "last_ip": str(hosts[-1]),
        "usable_hosts": len(hosts)
    }


def create_asset(
    ip,
    mac=None,
    hostname=None,
    status="unknown",
    source="discovery",
    discovery_method="unknown"
):
    return {
        "ip": ip,
        "mac": mac or "Não encontrado",
        "hostname": hostname,
        "status": status,
        "source": source,
        "discovery_method": discovery_method
    }


def ping_host(ip):
    system = platform.system().lower()
    command = f"ping -n 1 -w 1000 {ip}" if system == "windows" else f"ping -c 1 -W 1 {ip}"

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True
    )

    return result.returncode == 0


def refresh_arp(ip):
    subprocess.run(
        f"ping -n 1 {ip}",
        shell=True,
        capture_output=True
    )


def get_mac_from_arp(ip):
    try:
        arp = subprocess.check_output(
            "arp -a",
            shell=True,
            text=True,
            encoding="cp850",
            errors="ignore"
        )

        pattern = rf"{re.escape(ip)}\s+([a-fA-F0-9\-]+)"
        match = re.search(pattern, arp)

        if match:
            return match.group(1).replace("-", ":")

    except Exception:
        pass

    return None


def discover_asset(ip, source="manual_scan"):
    online = ping_host(ip)
    refresh_arp(ip)

    mac = get_mac_from_arp(ip)

    if online:
        return create_asset(ip, mac, None, "online", source, "ping")

    if mac:
        return create_asset(ip, mac, None, "reachable", source, "arp")

    return create_asset(ip, None, None, "offline", source, "none")


def asset_to_dict(asset):
    return {
        "id": asset.id,
        "ip": asset.ip,
        "mac": asset.mac,
        "hostname": asset.hostname,
        "status": asset.status,
        "source": asset.source,
        "discovery_method": asset.discovery_method,
        "first_seen": asset.first_seen,
        "last_seen": asset.last_seen,
        "friendly_name": asset.friendly_name,
        "asset_type": asset.asset_type
    }


def get_asset_display_name(asset):
    if asset.friendly_name:
        return asset.friendly_name

    if asset.hostname:
        return asset.hostname

    if asset.ip:
        return asset.ip

    return "Ativo desconhecido"


def register_new_asset_event(asset):
    asset_name = get_asset_display_name(asset)

    event = create_event(
        asset_id=asset.id,
        ip=asset.ip,
        mac=asset.mac,
        event_type="NEW_ASSET",
        old_status=None,
        new_status=asset.status,
        message=f"Novo ativo descoberto: {asset_name}.",
        source="inventory"
    )

    create_alert(
        asset_id=asset.id,
        event_id=event.get("id"),
        ip=asset.ip,
        mac=asset.mac,
        severity="info",
        status="open",
        title="Novo ativo descoberto",
        message=f"A Central descobriu um novo ativo: {asset_name}.",
        source="inventory"
    )


def register_status_change_event(asset, old_status, new_status):
    if old_status == new_status:
        return

    asset_name = get_asset_display_name(asset)

    event = create_event(
        asset_id=asset.id,
        ip=asset.ip,
        mac=asset.mac,
        event_type="STATUS_CHANGE",
        old_status=old_status,
        new_status=new_status,
        message=f"{asset_name} mudou de {old_status} para {new_status}.",
        source="inventory"
    )

    if new_status == "offline":
        create_alert(
            asset_id=asset.id,
            event_id=event.get("id"),
            ip=asset.ip,
            mac=asset.mac,
            severity="critical",
            status="open",
            title="Ativo offline",
            message=f"{asset_name} ficou offline.",
            source="inventory"
        )

    elif old_status == "offline" and new_status in ["online", "reachable"]:
        create_alert(
            asset_id=asset.id,
            event_id=event.get("id"),
            ip=asset.ip,
            mac=asset.mac,
            severity="info",
            status="open",
            title="Ativo voltou",
            message=f"{asset_name} voltou a responder.",
            source="inventory"
        )


def save_or_update_asset(asset_data):
    db = SessionLocal()

    try:
        mac = asset_data.get("mac")
        ip = asset_data.get("ip")
        new_status = asset_data.get("status")

        asset = None
        is_new_asset = False
        old_status = None

        if mac and mac != "Não encontrado":
            asset = db.query(Asset).filter(Asset.mac == mac).first()

        if not asset and ip:
            asset = db.query(Asset).filter(Asset.ip == ip).first()

        if asset:
            old_status = asset.status

            asset.ip = ip
            asset.mac = mac
            asset.hostname = asset_data.get("hostname")
            asset.status = new_status
            asset.source = asset_data.get("source")
            asset.discovery_method = asset_data.get("discovery_method")
            asset.last_seen = datetime.now()

        else:
            is_new_asset = True

            asset = Asset(
                ip=ip,
                mac=mac,
                hostname=asset_data.get("hostname"),
                status=new_status,
                source=asset_data.get("source"),
                discovery_method=asset_data.get("discovery_method"),
                first_seen=datetime.now(),
                last_seen=datetime.now()
            )

            db.add(asset)

        db.commit()
        db.refresh(asset)

        if is_new_asset:
            register_new_asset_event(asset)
        else:
            register_status_change_event(
                asset=asset,
                old_status=old_status,
                new_status=new_status
            )

        return asset_to_dict(asset)

    finally:
        db.close()


def list_assets():
    db = SessionLocal()

    try:
        assets = db.query(Asset).order_by(Asset.ip.asc()).all()
        return [asset_to_dict(asset) for asset in assets]

    finally:
        db.close()


def update_asset_identity(asset_id, friendly_name=None, asset_type=None):
    db = SessionLocal()

    try:
        asset = db.query(Asset).filter(Asset.id == asset_id).first()

        if not asset:
            return {
                "status": "error",
                "message": "Ativo não encontrado"
            }

        asset.friendly_name = friendly_name
        asset.asset_type = asset_type

        db.commit()
        db.refresh(asset)

        return {
            "status": "success",
            "asset": asset_to_dict(asset)
        }

    finally:
        db.close()


def discover_and_save_asset(ip, source="manual_scan"):
    asset_data = discover_asset(ip, source=source)
    return save_or_update_asset(asset_data)


def discover_gateway():
    network_data = get_network_summary()
    gateway = network_data.get("gateway")

    if not gateway or gateway == "Não encontrado":
        return create_asset(None, None, None, "offline", "gateway_discovery", "none")

    return discover_asset(gateway, source="gateway_discovery")


def discover_assets(start=1, limit=20):
    info = get_inventory_info()

    if info["status"] != "ready":
        return []

    network = ipaddress.IPv4Network(info["network"], strict=False)
    hosts = list(network.hosts())

    start_index = max(start - 1, 0)
    end_index = min(start_index + limit, len(hosts))

    assets = []

    for host in hosts[start_index:end_index]:
        asset = discover_asset(str(host), source="discovery")

        if asset["status"] in ["online", "reachable"]:
            assets.append(asset)

    return assets


def discover_and_save_assets(start=1, limit=20):
    discovered_assets = discover_assets(start=start, limit=limit)
    return [save_or_update_asset(asset) for asset in discovered_assets]


def discover_first_assets():
    return discover_assets(start=1, limit=20)