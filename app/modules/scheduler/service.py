import threading
import time
from datetime import datetime

from app.core.config import DISCOVERY_INTERVAL
from app.modules.discovery.service import run_discovery_all_ranges

scheduler_running = False
last_run = None
last_result = None
last_error = None


def scheduler_loop():
    global scheduler_running
    global last_run
    global last_result
    global last_error

    scheduler_running = True

    while scheduler_running:
        try:
            print("[SCHEDULER] Executando descoberta automática da rede inteira...")

            result = run_discovery_all_ranges()

            last_run = datetime.now()
            last_result = result
            last_error = None

            print("[SCHEDULER] Descoberta automática concluída.")

        except Exception as error:
            last_error = str(error)
            print("[SCHEDULER] Erro:", error)

        time.sleep(DISCOVERY_INTERVAL)


def start_scheduler():
    thread = threading.Thread(
        target=scheduler_loop,
        daemon=True
    )

    thread.start()

    return thread


def get_scheduler_status():
    return {
        "running": scheduler_running,
        "interval_seconds": DISCOVERY_INTERVAL,
        "last_run": last_run,
        "last_result": last_result,
        "last_error": last_error
    }