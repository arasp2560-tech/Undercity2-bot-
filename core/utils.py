# core/utils.py
from __future__ import annotations

import time
import uuid
import html as html_module
from typing import Optional

def timestamp() -> int:
    return int(time.time())


def make_id(prefix: str = "ID") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"


def format_num(n) -> str:
    try:
        return f"{int(n):,}"
    except Exception:
        return str(n)


def esc(text) -> str:
    """Escape text for Telegram HTML parse_mode."""
    if text is None:
        return ""
    return html_module.escape(str(text))


def normalize_digits(text: str) -> str:
    if not text:
        return ""
    table = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    return str(text).translate(table)


def parse_amount(value) -> int:
    try:
        value = normalize_digits(str(value))
        value = value.replace(",", "").replace("_", "").replace("٬", "").strip()
        return max(0, int(value))
    except Exception:
        return 0


def cooldown_remaining(player: dict, action: str, cooldown: int) -> int:
    now = timestamp()
    last = int(player.get("last_actions", {}).get(action, 0))
    remaining = cooldown - (now - last)
    return remaining if remaining > 0 else 0


def start_cooldown(player: dict, action: str) -> None:
    player.setdefault("last_actions", {})
    player["last_actions"][action] = timestamp()


def is_master(user_id) -> bool:
    from config import MASTER_USER_ID
    try:
        return int(user_id) == MASTER_USER_ID
    except Exception:
        return False
