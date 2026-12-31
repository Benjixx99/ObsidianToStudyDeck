import sys
from pathlib import Path

APP_DIR = Path("ObsidianToStudyDeck") if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent
DATA_DIR = APP_DIR / "data"
LOGS_FILE = DATA_DIR / "logs.log"
HASH_OF_FILES_FILE = DATA_DIR / "hash_of_files.json"
CONFIG_FILE = DATA_DIR / "config.json"