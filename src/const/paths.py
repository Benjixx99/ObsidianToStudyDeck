import sys
from pathlib import Path

APP_DIR = (
    Path("ObsidianToStudyDeck")
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent.parent.parent
)
TEMP_DIR = (
    Path(sys._MEIPASS)
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")
    else Path(__file__).resolve().parent.parent.parent
)
RESOURCES_DIR = TEMP_DIR / "resources"
DATA_DIR = APP_DIR / "data"
LOGS_FILE = DATA_DIR / "logs.log"
HASH_OF_FILES_FILE = DATA_DIR / "hash_of_files.json"
CONFIG_FILE = DATA_DIR / "config.json"