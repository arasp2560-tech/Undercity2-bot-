# config.py
import os

# ====================== Telegram & Server ======================
BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is not set")

PORT = int(os.environ.get("PORT", 10000))

# ====================== Database ======================
DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is not set")

# ====================== Master ======================
MASTER_USER_ID = int(os.environ.get("MASTER_USER_ID", "5750241558"))
MASTER_CASH = 10_000_000_000_000
MASTER_BANK = 10_000_000_000_000

# ====================== Game Settings ======================
STARTING_CASH = 50_000
STARTING_BANK = 0
