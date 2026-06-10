import time
import psutil

_last_counters = None
_last_time = None


def format_bytes_per_second(value):
    if value < 1024:
        return f"{value:.0f} B/s"

    if value < 1024 ** 2:
        return f"{value / 1024:.2f} KB/s"

    if value < 1024 ** 3:
        return f"{value / (1024 ** 2):.2f} MB/s"

    return f"{value / (1024 ** 3):.2f} GB/s"


def get_network_traffic():
    global _last_counters
    global _last_time

    now = time.time()
    counters = psutil.net_io_counters()

    if _last_counters is None or _last_time is None:
        _last_counters = counters
        _last_time = now

        return {
            "status": "warming_up",
            "source": "local_machine",
            "download_bps": 0,
            "upload_bps": 0,
            "total_bps": 0,
            "download": "0 B/s",
            "upload": "0 B/s",
            "total": "0 B/s"
        }

    elapsed = now - _last_time

    if elapsed <= 0:
        elapsed = 1

    download_bps = (counters.bytes_recv - _last_counters.bytes_recv) / elapsed
    upload_bps = (counters.bytes_sent - _last_counters.bytes_sent) / elapsed
    total_bps = download_bps + upload_bps

    _last_counters = counters
    _last_time = now

    return {
        "status": "success",
        "source": "local_machine",
        "download_bps": round(download_bps, 2),
        "upload_bps": round(upload_bps, 2),
        "total_bps": round(total_bps, 2),
        "download": format_bytes_per_second(download_bps),
        "upload": format_bytes_per_second(upload_bps),
        "total": format_bytes_per_second(total_bps)
    }