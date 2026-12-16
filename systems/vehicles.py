# systems/vehicles.py
from __future__ import annotations

import json
import os
from typing import Optional, Tuple, Any
from core.utils import make_id, format_num, timestamp
from core.money import spend_money, add_transaction
from core.player import save_player, get_player_by_id

# بارگذاری کاتالوگ
_CATALOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "vehicles.json")

def load_vehicle_catalog() -> dict:
    try:
        with open(_CATALOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


VEHICLE_CATALOG = load_vehicle_catalog()


def get_vehicle_name(vehicle: dict) -> str:
    brand = vehicle.get("brand", "")
    model = vehicle.get("model", "")
    return f"{brand} {model}".strip()


def create_vehicle_from_catalog(catalog_id: str, owner_id: int) -> dict:
    catalog = VEHICLE_CATALOG.get(str(catalog_id), {})
    return {
        "id": make_id("VEH"),
        "catalog_id": str(catalog_id),
        "brand": catalog.get("brand", "نامشخص"),
        "model": catalog.get("model", "نامشخص"),
        "year": catalog.get("year", 0),
        "category": catalog.get("category", ""),
        "price": catalog.get("price", 0),
        "mileage": catalog.get("mileage", 0),
        "condition": catalog.get("condition", "کارکرده"),
        "color": catalog.get("color", ""),
        "engine": catalog.get("engine", ""),
        "power": catalog.get("power", 0),
        "transmission": catalog.get("transmission", ""),
        "owner_id": owner_id,
        "purchase_price": catalog.get("price", 0),
        "purchase_time": timestamp(),
    }


def buy_vehicle(buyer_id: int, catalog_id: str) -> Tuple[bool, Any]:
    """خرید خودرو از نمایشگاه"""
    player = get_player_by_id(buyer_id)
    if not player:
        return False, "بازیکن پیدا نشد."

    if player.get("banned"):
        return False, "حساب شما مسدود است."

    catalog = VEHICLE_CATALOG.get(str(catalog_id))
    if not catalog:
        return False, "خودرو پیدا نشد."

    price = int(catalog.get("price", 0))
    if price <= 0:
        return False, "قیمت نامعتبر است."

    # اول از نقد، اگر نبود از بانک
    if not spend_money(player, price, source="cash"):
        if not spend_money(player, price, source="bank"):
            return False, "موجودی کافی نیست."

    vehicle = create_vehicle_from_catalog(catalog_id, buyer_id)
    player.setdefault("vehicles", []).append(vehicle)

    # آمار
    stats = player.setdefault("stats", {})
    stats["vehicles_bought"] = stats.get("vehicles_bought", 0) + 1

    # تراکنش
    add_transaction(
        player,
        "vehicle_purchase",
        -price,
        f"خرید {get_vehicle_name(vehicle)}",
        direction="out"
    )

    save_player(buyer_id, player)

    return True, {
        "vehicle": vehicle,
        "price": price,
        "remaining_cash": player.get("cash", 0),
        "remaining_bank": player.get("bank_balance", 0),
    }


def get_player_vehicles(player: dict) -> list:
    return player.get("vehicles", [])

def sell_vehicle(owner_id: int, vehicle_id: str) -> tuple[bool, any]:
    """فروش خودرو"""
    player = get_player_by_id(owner_id)
    if not player:
        return False, "بازیکن پیدا نشد."

    if player.get("banned"):
        return False, "حساب شما مسدود است."

    vehicles = player.get("vehicles", [])
    vehicle = None
    vehicle_index = None

    for i, v in enumerate(vehicles):
        if v.get("id") == vehicle_id:
            vehicle = v
            vehicle_index = i
            break

    if not vehicle:
        return False, "خودرو پیدا نشد."

    # قیمت فروش = ۷۰٪ قیمت خرید
    sell_price = int(vehicle.get("purchase_price", 0) * 0.7)
    if sell_price <= 0:
        sell_price = int(vehicle.get("price", 0) * 0.7)

    # حذف خودرو از لیست
    vehicles.pop(vehicle_index)
    player["vehicles"] = vehicles

    # اضافه کردن پول به نقد
    from core.money import add_money, add_transaction
    add_money(player, sell_price, dest="cash")
    add_transaction(
        player,
        "vehicle_sell",
        sell_price,
        f"فروش {get_vehicle_name(vehicle)}",
        direction="in"
    )

    save_player(owner_id, player)

    return True, {
        "vehicle": vehicle,
        "sell_price": sell_price,
        "remaining_cash": player.get("cash", 0),
        "remaining_bank": player.get("bank_balance", 0),
    }
