from pathlib import Path
from dotenv import load_dotenv
import os

# Pasta raiz do projeto
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Carrega o .env
load_dotenv(BASE_DIR / ".env")

# Pastas principais
APP_DIR = BASE_DIR / "app"
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"

# Cria as pastas caso não existam
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Banco de dados
DATABASE_PATH = DATA_DIR / "central_monitoramento.db"

# Configurações do sistema
APP_NAME = "Central de Monitoramento de Rede"
APP_VERSION = "1.0.0"

# Rede
SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL", 60))
PING_TIMEOUT = int(os.getenv("PING_TIMEOUT", 1000))

# Logs
LOG_FILE = LOGS_DIR / "app.log"

DISCOVERY_INTERVAL = int(os.getenv("DISCOVERY_INTERVAL", 300))

DISCOVERY_RANGES = [
    item.strip()
    for item in os.getenv("DISCOVERY_RANGES", "192.168.1.0/24").split(",")
    if item.strip()
]

DISCOVERY_WORKERS = int(os.getenv("DISCOVERY_WORKERS", 50))