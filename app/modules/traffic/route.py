from fastapi import APIRouter

from app.modules.traffic.service import get_network_traffic
from app.modules.traffic.snmp_service import (
    test_snmp_device,
    probe_snmp_gateways,
    get_snmp_interfaces
)

router = APIRouter(
    prefix="/api/traffic",
    tags=["Traffic"]
)


@router.get("/summary")
def traffic_summary():
    return get_network_traffic()


@router.get("/snmp/test/{ip}")
def traffic_snmp_test(ip: str):
    return test_snmp_device(ip)


@router.get("/snmp/probe")
def traffic_snmp_probe():
    return probe_snmp_gateways()


@router.get("/snmp/interfaces/{ip}")
def traffic_snmp_interfaces(ip: str):
    return get_snmp_interfaces(ip)