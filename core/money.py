# core/money.py
from __future__ import annotations

from typing import Any, Optional, Tuple
from core.utils import make_id, timestamp, is_master
from core.database import get_player_data, save_player_data, get_all_players


def can_spend(player: dict, amount: int, source: str = "bank") -> bool:
    amount = int(amount)
    if amount <= 0:
        return False
    if source == "cash":
        return player.get("cash", 0) >= amount
    return player.get("bank_balance", 0) >= amount


def spend_money(player: dict, amount: int, source: str = "bank") -> bool:
    """
    پول را از بازیکن کم می‌کند.
    برای مستر هم درست کار می‌کند (دیگر معافیت بی‌منطق ندارد).
    """
    amount = int(amount)
    if amount <= 0:
        return False

    if source == "cash":
        if player.get("cash", 0) < amount:
            return False
        player["cash"] -= amount
    else:
        if player.get("bank_balance", 0) < amount:
            return False
        player["bank_balance"] -= amount
    return True


def add_money(player: dict, amount: int, dest: str = "bank") -> bool:
    amount = int(amount)
    if amount <= 0:
        return False
    if dest == "cash":
        player["cash"] = player.get("cash", 0) + amount
    else:
        player["bank_balance"] = player.get("bank_balance", 0) + amount
    return True


def add_transaction(
    player: dict,
    tx_type: str,
    amount: int,
    description: str,
    tx_id: Optional[str] = None,
    direction: Optional[str] = None,
    reference_id: Optional[str] = None,
) -> bool:
    player.setdefault("transactions", [])
    tx_id = tx_id or make_id("TX")

    entry = {
        "id": tx_id,
        "type": tx_type,
        "amount": int(amount),
        "description": description,
        "direction": direction or ("out" if amount < 0 else "in"),
        "time": timestamp(),
    }
    if reference_id:
        entry["reference_id"] = reference_id

    player["transactions"].append(entry)
    # فقط ۱۰۰ تراکنش آخر نگه داشته می‌شود
    player["transactions"] = player["transactions"][-100:]
    return True


def execute_money_transfer(
    sender_id: int, receiver_id: int, amount: int
) -> Tuple[bool, Any]:
    amount = int(amount)

    if amount <= 0:
        return False, "مبلغ نامعتبر است."

    if int(sender_id) == int(receiver_id):
        return False, "نمی‌توانی به خودت پول انتقال بدهی."

    sender = get_player_data(sender_id)
    receiver = get_player_data(receiver_id)

    if not sender:
        return False, "فرستنده پیدا نشد."
    if not receiver:
        return False, "گیرنده پیدا نشد."

    if sender.get("banned"):
        return False, "حساب شما
