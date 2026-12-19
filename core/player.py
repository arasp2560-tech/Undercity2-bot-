# core/player.py
from __future__ import annotations

from typing import Optional
from telegram import User

from config import MASTER_CASH, MASTER_BANK, STARTING_CASH, STARTING_BANK
from core.utils import timestamp, is_master, make_id
from core.database import get_player_data, save_player_data
from core.money import add_transaction


def default_body() -> dict:
    from core.combat import BODY_PARTS

    parts = {}
    for pid, data in BODY_PARTS.items():
        parts[pid] = {
            "hp": data["max_hp"],
            "max_hp": data["max_hp"],
        }
    return {
        "hp": 100,
        "max_hp": 100,
        "parts": parts,
        "injuries": [],
    }


def create_player(user: User) -> dict:
    master = is_master(user.id)
    return {
        "user_id": int(user.id),
        "name": user.first_name or "Player",
        "username": user.username or "",
        "level": 99 if master else 1,
        "xp": 0,
        "cash": MASTER_CASH if master else STARTING_CASH,
        "bank_balance": MASTER_BANK if master else STARTING_BANK,
        "credit_score": 500,
        "reputation": 0,
        "job": None,
        "job_xp": {},
        "vehicles": [],
        "properties": [],
        "equipment": ["normal_clothes"],
        "equipped": {
            "clothes": "normal_clothes",
            "weapon": None,
            "armor": None,
            "helmet": None,
        },
        "body": default_body(),
        "transactions": [],
        "stats": {
            "jobs_done": 0,
            "vehicles_bought": 0,
            "fights_won": 0,
            "fights_lost": 0,
        },
        "pending": None,
        "last_actions": {},
        "banned": False,
        "ban_reason": "",
        "dead": False,
        "dead_until": 0,
        "district": "south",
        "created_at": timestamp(),
    }


def normalize_player(player: dict, user: Optional[User] = None) -> dict:
    if not isinstance(player, dict):
        player = {}

    if user:
        player["name"] = user.first_name or player.get("name") or "Player"
        player["username"] = user.username or player.get("username") or ""
        player["user_id"] = int(user.id)

    defaults = {
        "name": "Player",
        "username": "",
        "level": 1,
        "xp": 0,
        "cash": STARTING_CASH,
        "bank_balance": STARTING_BANK,
        "credit_score": 500,
        "reputation": 0,
        "job": None,
        "job_xp": {},
        "vehicles": [],
        "properties": [],
        "equipment": ["normal_clothes"],
        "equipped": {
            "clothes": "normal_clothes",
            "weapon": None,
            "armor": None,
            "helmet": None,
        },
        "body": default_body(),
        "transactions": [],
        "stats": {
            "jobs_done": 0,
            "vehicles_bought": 0,
            "fights_won": 0,
            "fights_lost": 0,
        },
        "pending": None,
        "last_actions": {},
        "banned": False,
        "ban_reason": "",
        "dead": False,
        "dead_until": 0,
        "district": "south",
        "created_at": timestamp(),
    }

    for key, value in defaults.items():
        if key not in player:
            player[key] = value

    # اگر مستر بود
    if is_master(player.get("user_id")):
        player["level"] = 99
        player["banned"] = False
        player["ban_reason"] = ""
        if player.get("cash", 0) < 0:
            player["cash"] = 0
        if player.get("bank_balance", 0) < 0:
            player["bank_balance"] = 0

    # اطمینان از وجود body
    if not isinstance(player.get("body"), dict):
        player["body"] = default_body()

    return player


def get_player(user: User) -> dict:
    """بارگذاری یا ساخت بازیکن + ذخیره + کسر اجاره"""
    key = str(user.id)
    player = get_player_data(key)

    if player is None:
        player = create_player(user)
        save_player_data(key, player)
        return player

    player = normalize_player(player, user)

    # کسر اجاره
    try:
        from systems.properties import process_rent
        process_rent(player)
    except Exception:
        pass

    save_player_data(key, player)
    return player


def get_player_by_id(user_id: int) -> Optional[dict]:
    player = get_player_data(user_id)
    if player is None:
        return None

    player = normalize_player(player)

    # کسر اجاره
    try:
        from systems.properties import process_rent
        process_rent(player)
        save_player_data(user_id, player)
    except Exception:
        pass

    return player


def save_player(user_id: int, player: dict) -> None:
    player = normalize_player(player)
    save_player_data(user_id, player)


def add_xp(player: dict, amount: int) -> int:
    amount = max(0, int(amount))
    player["xp"] = player.get("xp", 0) + amount
    level_ups = 0

    def xp_required(level: int) -> int:
        return 100 + (max(1, level) - 1) * 75

    while player["xp"] >= xp_required(player.get("level", 1)):
        req = xp_required(player.get("level", 1))
        player["xp"] -= req
        player["level"] = player.get("level", 1) + 1
        level_ups += 1

    return level_ups


def update_player_life(player: dict) -> None:
    if not player.get("dead"):
        return

    if timestamp() < int(player.get("dead_until", 0)):
        return

    player["dead"] = False
    player["dead_until"] = 0

    body = player.setdefault("body", default_body())
    body["hp"] = body.get("max_hp", 100)

    for part_id, part_data in body.get("parts", {}).items():
        if isinstance(part_data, dict):
            part_data["hp"] = part_data.get("max_hp", 0)
