from pathlib import Path
import os

APP_NAME = "FRP Freedom"
APP_VERSION = "1.0.0"
BASE_DIR = Path(os.getenv("FRP_FREEDOM_HOME", Path.home() / ".frp_freedom"))
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"
LOG_DIR = BASE_DIR / "logs"
DATABASE_PATH = DATA_DIR / "frp_freedom.db"

for directory in (DATA_DIR, REPORT_DIR, LOG_DIR):
    directory.mkdir(parents=True, exist_ok=True)
