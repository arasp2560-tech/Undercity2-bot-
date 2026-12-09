# core/money.py
from __future__ import annotations

from typing import Any, Optional, Tuple
from core.utils import make_id, timestamp
from core.database import get_player_data, save_player_data


def can_spend(player: dict, amount: int, source: str = "bank") -> bool:
    amount = int(amount)
    if amount <= 0:
        return False
    if source == "cash":
        return player.get("cash", 0) >= amount
    return player.get("bank_balance", 0) >= amount


def spend_money(player: dict, amount: int, source: str = "bank") -> bool:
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
        return False, "حساب شما مسدود است."
    if receiver.get("banned"):
        return False, "گیرنده مسدود است."

    # اول از نقد، اگر نبود از بانک
    if not spend_money(sender, amount, "cash"):
        if not spend_money(sender, amount, "bank"):
            return False, "موجودی کافی نیست."

    add_money(receiver, amount, "cash")

    transfer_id = make_id("TR")
    add_transaction(
        sender,
        "transfer_out",
        -amount,
        f"انتقال به {receiver.get('name', 'بازیکن')}",
        tx_id=transfer_id,
        direction="out",
    )
    add_transaction(
        receiver,
        "transfer_in",
        amount,
        f"دریافت از {sender.get('name', 'بازیکن')}",
        tx_id=transfer_id,
        direction="in",
    )

    save_player_data(sender_id, sender)
    save_player_data(receiver_id, receiver)

    return True, {
        "transfer_id": transfer_id,
        "amount": amount,
        "sender": sender,
        "receiver": receiver,
    }
