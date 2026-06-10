from pysnmp.hlapi import *

SNMP_PORT = 161
SNMP_COMMUNITY = "public"

CANDIDATE_GATEWAYS = [
    "192.168.1.1",
    "192.168.15.1",
    "192.168.2.1",
    "192.168.3.1",
    "10.0.0.1"
]


def snmp_get(ip, oid, timeout=1, retries=0):
    try:
        iterator = getCmd(
            SnmpEngine(),
            CommunityData(SNMP_COMMUNITY, mpModel=1),
            UdpTransportTarget((ip, SNMP_PORT), timeout=timeout, retries=retries),
            ContextData(),
            ObjectType(ObjectIdentity(oid))
        )

        error_indication, error_status, error_index, var_binds = next(iterator)

        if error_indication:
            return {
                "status": "error",
                "ip": ip,
                "message": str(error_indication)
            }

        if error_status:
            return {
                "status": "error",
                "ip": ip,
                "message": str(error_status)
            }

        results = []

        for name, value in var_binds:
            results.append({
                "oid": str(name),
                "value": str(value)
            })

        return {
            "status": "success",
            "ip": ip,
            "results": results
        }

    except Exception as error:
        return {
            "status": "error",
            "ip": ip,
            "message": str(error)
        }


def snmp_walk(ip, oid, timeout=1, retries=0):
    results = []

    try:
        iterator = nextCmd(
            SnmpEngine(),
            CommunityData(SNMP_COMMUNITY, mpModel=1),
            UdpTransportTarget((ip, SNMP_PORT), timeout=timeout, retries=retries),
            ContextData(),
            ObjectType(ObjectIdentity(oid)),
            lexicographicMode=False
        )

        for error_indication, error_status, error_index, var_binds in iterator:
            if error_indication:
                return {
                    "status": "error",
                    "ip": ip,
                    "message": str(error_indication),
                    "results": results
                }

            if error_status:
                return {
                    "status": "error",
                    "ip": ip,
                    "message": str(error_status),
                    "results": results
                }

            for name, value in var_binds:
                results.append({
                    "oid": str(name),
                    "value": str(value)
                })

        return {
            "status": "success",
            "ip": ip,
            "results": results
        }

    except Exception as error:
        return {
            "status": "error",
            "ip": ip,
            "message": str(error),
            "results": results
        }


def test_snmp_device(ip):
    return snmp_get(ip, "1.3.6.1.2.1.1.1.0")


def probe_snmp_gateways():
    results = []

    for ip in CANDIDATE_GATEWAYS:
        result = test_snmp_device(ip)

        results.append({
            "ip": ip,
            "status": result.get("status"),
            "message": result.get("message"),
            "device": result.get("results", [])
        })

    working = [
        item for item in results
        if item["status"] == "success"
    ]

    return {
        "status": "success",
        "tested": len(results),
        "working": len(working),
        "results": results
    }


def get_snmp_interfaces(ip):
    return {
        "ip": ip,
        "descriptions": snmp_walk(ip, "1.3.6.1.2.1.2.2.1.2"),
        "in_octets": snmp_walk(ip, "1.3.6.1.2.1.2.2.1.10"),
        "out_octets": snmp_walk(ip, "1.3.6.1.2.1.2.2.1.16")
    }