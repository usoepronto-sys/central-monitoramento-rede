def normalize_mac(mac):
    if not mac or mac == "Não encontrado":
        return None

    return mac.upper().replace("-", ":").strip()


MANUFACTURER_PREFIXES = {
    "20:37:F0": "Arcadyan",
    "78:22:88": "Samsung",
    "38:7A:CC": "Intelbras / Dispositivo IoT",
    "30:B5:C2": "TP-Link / Dispositivo de rede",
    "B8:AE:ED": "Apple",
    "CC:64:1A": "Dispositivo de rede",
    "B0:37:95": "Dispositivo de rede",
    "C0:3D:D9": "MitraStar",
    "94:EA:EA": "Dispositivo de rede",
    "98:7E:CA": "Dispositivo de rede",
}


def get_manufacturer(mac):
    normalized_mac = normalize_mac(mac)

    if not normalized_mac:
        return "Não identificado"

    prefix = ":".join(normalized_mac.split(":")[:3])

    return MANUFACTURER_PREFIXES.get(
        prefix,
        "Fabricante desconhecido"
    )


def classify_asset(asset, manufacturer):
    ip = asset.get("ip") or ""
    manual_type = asset.get("asset_type")

    if manual_type:
        return manual_type

    if ip.endswith(".1"):
        if ip == "192.168.1.1":
            return "Gateway Principal"

        return "Gateway Secundário"

    manufacturer_lower = manufacturer.lower()

    if "samsung" in manufacturer_lower:
        return "Smart TV / Smartphone"

    if "apple" in manufacturer_lower:
        return "iPhone / iPad / Mac"

    if "arcadyan" in manufacturer_lower:
        return "Gateway / ONT"

    if "mitrastar" in manufacturer_lower:
        return "Roteador / Bridge"

    if "tp-link" in manufacturer_lower:
        return "Roteador / Access Point"

    if "intelbras" in manufacturer_lower:
        return "Câmera / IoT"

    if "rede" in manufacturer_lower:
        return "Dispositivo de Rede"

    return "Não classificado"


def enrich_asset_with_fingerprint(asset):
    enriched_asset = dict(asset)

    manufacturer = get_manufacturer(
        asset.get("mac")
    )

    enriched_asset["manufacturer"] = manufacturer
    enriched_asset["detected_type"] = classify_asset(
        asset,
        manufacturer
    )

    return enriched_asset


def enrich_assets_with_fingerprint(assets):
    return [
        enrich_asset_with_fingerprint(asset)
        for asset in assets
    ]