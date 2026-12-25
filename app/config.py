"""Settings, read once from environment variables (handy for Docker and CI)."""
import os
from pathlib import Path

APP_VERSION = "1.4.2"

MIN_BET = 0.10
MAX_BET = float(os.environ.get("MAX_BET", "10"))
BET_STEP = 0.10
START_BALANCE = 100.00
CURRENCY = "EUR"

SESSION_TTL_SECONDS = int(os.environ.get("SESSION_TTL_SECONDS", "1800"))

# QA tooling: lets tests force the reels with the X-Debug-Outcome header.
DEBUG_TOOLS = os.environ.get("DEBUG_TOOLS", "1") == "1"

# 1 = the practice build with seeded defects, 0 = the fixed build.
SEEDED_BUGS = os.environ.get("SLOTLAB_SEEDED_BUGS", "1") == "1"

ROOT_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT_DIR / "logs"
STATIC_DIR = Path(__file__).resolve().parent / "static"
