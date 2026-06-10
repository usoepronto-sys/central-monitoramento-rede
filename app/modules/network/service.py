import socket
import uuid
import platform
import subprocess
import ipaddress
import requests
import psutil


def get_hostname():
    return socket.gethostname()


def get_local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as connection:
            connection.connect(("8.8.8.8", 80))
            return connection.getsockname()[0]
    except Exception:
        return None


def get_mac_address():
    mac = uuid.getnode()

    return ":".join(
        f"{(mac >> shift) & 0xff:02X}"
        for shift in range(40, -1, -8)
    )


def get_public_ip():
    try:
        response = requests.get("https://api.ipify.org", timeout=5)
        return response.text.strip()
    except Exception:
        return None


def get_active_interface():
    local_ip = get_local_ip()

    if not local_ip:
        return None

    for interface_name, addresses in psutil.net_if_addrs().items():
        for address in addresses:
            if address.family == socket.AF_INET and address.address == local_ip:
                return interface_name

    return None


def get_network_range():
    local_ip = get_local_ip()

    if not local_ip:
        return None

    for interface_name, addresses in psutil.net_if_addrs().items():
        for address in addresses:
            if address.family == socket.AF_INET and address.address == local_ip:
                try:
                    network = ipaddress.IPv4Network(
                        f"{address.address}/{address.netmask}",
                        strict=False
                    )
                    return str(network)
                except Exception:
                    return None

    return None


def is_ipv4(value):
    try:
        ipaddress.IPv4Address(value)
        return True
    except Exception:
        return False


def get_gateway_windows():
    try:
        result = subprocess.check_output(
            "ipconfig",
            shell=True,
            text=True,
            encoding="cp850",
            errors="ignore"
        )

        gateway_candidates = []
        capture_gateway = False

        for line in result.splitlines():
            clean_line = line.strip()

            if "Gateway Padr" in clean_line or "Default Gateway" in clean_line:
                capture_gateway = True

                parts = clean_line.split(":")

                if len(parts) > 1:
                    gateway_value = parts[1].strip()

                    if gateway_value and is_ipv4(gateway_value):
                        gateway_candidates.append(gateway_value)

                continue

            if capture_gateway:
                if clean_line and is_ipv4(clean_line):
                    gateway_candidates.append(clean_line)
                    capture_gateway = False
                elif clean_line == "":
                    capture_gateway = False
                elif ":" in clean_line:
                    continue
                else:
                    capture_gateway = False

        local_network = get_network_range()

        if local_network:
            network = ipaddress.IPv4Network(local_network, strict=False)

            for gateway in gateway_candidates:
                try:
                    if ipaddress.IPv4Address(gateway) in network:
                        return gateway
                except Exception:
                    continue

        return gateway_candidates[0] if gateway_candidates else None

    except Exception:
        return None


def get_gateway():
    system_name = platform.system().lower()

    if system_name == "windows":
        return get_gateway_windows()

    return None


def get_dns_servers():
    try:
        result = subprocess.check_output(
            "ipconfig /all",
            shell=True,
            text=True,
            encoding="cp850",
            errors="ignore"
        )

        dns_servers = []
        capture_dns = False

        for line in result.splitlines():
            clean_line = line.strip()

            if "Servidores DNS" in clean_line or "DNS Servers" in clean_line:
                capture_dns = True
                parts = clean_line.split(":")

                if len(parts) > 1:
                    dns_value = parts[1].strip()

                    if dns_value and is_ipv4(dns_value):
                        dns_servers.append(dns_value)

                continue

            if capture_dns:
                if clean_line and is_ipv4(clean_line):
                    dns_servers.append(clean_line)
                elif clean_line == "":
                    capture_dns = False
                elif ":" in clean_line:
                    continue
                else:
                    capture_dns = False

        return list(dict.fromkeys(dns_servers))

    except Exception:
        return []


def get_network_summary():
    local_ip = get_local_ip()
    gateway = get_gateway()

    status = "online" if local_ip and gateway else "warning"

    return {
        "status": status,
        "hostname": get_hostname(),
        "local_ip": local_ip or "Não encontrado",
        "public_ip": get_public_ip() or "Não encontrado",
        "gateway": gateway or "Não encontrado",
        "interface": get_active_interface() or "Não encontrada",
        "mac": get_mac_address(),
        "network_range": get_network_range() or "Não encontrada",
        "dns": get_dns_servers(),
    }