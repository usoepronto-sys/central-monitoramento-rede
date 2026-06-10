from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")

APP_DIR = BASE_DIR / "app"
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATA_DIR / "central_monitoramento.db"

APP_NAME = "Central de Monitoramento de Rede"
APP_VERSION = "1.0.0"

SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL", 60))
PING_TIMEOUT = int(os.getenv("PING_TIMEOUT", 1000))

LOG_FILE = LOGS_DIR / "app.log"

DISCOVERY_INTERVAL = int(os.getenv("DISCOVERY_INTERVAL", 300))

DISCOVERY_RANGES = [
    item.strip()
    for item in os.getenv("DISCOVERY_RANGES", "192.168.1.0/24").split(",")
    if item.strip()
]

DISCOVERY_WORKERS = int(os.getenv("DISCOVERY_WORKERS", 50))

RUN_SCHEDULER = os.getenv("RUN_SCHEDULER", "true").lower() == "true"