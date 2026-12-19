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

def list_vehicle_for_sale(owner_id: int, vehicle_id: str, price: int) -> tuple[bool, any]:
    """گذاشتن خودرو در بازار با قیمت دلخواه"""
    player = get_player_by_id(owner_id)
    if not player:
        return False, "بازیکن پیدا نشد."

    if price <= 0:
        return False, "قیمت باید بیشتر از صفر باشد."

    vehicles = player.get("vehicles", [])
    vehicle = None

    for v in vehicles:
        if v.get("id") == vehicle_id:
            vehicle = v
            break

    if not vehicle:
        return False, "خودرو پیدا نشد."

    if vehicle.get("for_sale"):
        return False, "این خودرو قبلاً در بازار قرار گرفته."

    vehicle["for_sale"] = True
    vehicle["sale_price"] = int(price)
    vehicle["seller_id"] = owner_id

    save_player(owner_id, player)
    return True, vehicle


def cancel_vehicle_sale(owner_id: int, vehicle_id: str) -> tuple[bool, any]:
    """لغو فروش خودرو از بازار"""
    player = get_player_by_id(owner_id)
    if not player:
        return False, "بازیکن پیدا نشد."

    vehicles = player.get("vehicles", [])
    vehicle = None

    for v in vehicles:
        if v.get("id") == vehicle_id:
            vehicle = v
            break

    if not vehicle:
        return False, "خودرو پیدا نشد."

    if not vehicle.get("for_sale"):
        return False, "این خودرو در بازار نیست."

    vehicle["for_sale"] = False
    vehicle.pop("sale_price", None)
    vehicle.pop("seller_id", None)

    save_player(owner_id, player)
    return True, vehicle


def get_market_vehicles() -> list:
    """لیست تمام خودروهای موجود در بازار"""
    from core.database import get_all_players
    market = []
    players = get_all_players()

    for uid, player in players.items():
        for v in player.get("vehicles", []):
            if v.get("for_sale"):
                item = v.copy()
                item["seller_name"] = player.get("name", "بازیکن")
                item["seller_id"] = int(uid)
                market.append(item)

    return market


def buy_from_market(buyer_id: int, vehicle_id: str) -> tuple[bool, any]:
    """خرید خودرو از بازار مشترک"""
    from core.database import get_all_players
    from core.money import spend_money, add_money, add_transaction

    buyer = get_player_by_id(buyer_id)
    if not buyer:
        return False, "خریدار پیدا نشد."

    if buyer.get("banned"):
        return False, "حساب شما مسدود است."

    # پیدا کردن خودرو و فروشنده
    players = get_all_players()
    seller = None
    vehicle = None
    seller_id = None

    for uid, p in players.items():
        for v in p.get("vehicles", []):
            if v.get("id") == vehicle_id and v.get("for_sale"):
                seller = p
                vehicle = v
                seller_id = int(uid)
                break
        if vehicle:
            break

    if not vehicle or not seller:
        return False, "خودرو در بازار پیدا نشد."

    if seller_id == buyer_id:
        return False, "نمی‌توانی خودروی خودت را بخری."

    price = int(vehicle.get("sale_price", 0))
    if price <= 0:
        return False, "قیمت نامعتبر است."

    # پرداخت
    if not spend_money(buyer, price, source="cash"):
        if not spend_money(buyer, price, source="bank"):
            return False, "موجودی کافی نیست."

    # انتقال خودرو
    seller["vehicles"] = [v for v in seller.get("vehicles", []) if v.get("id") != vehicle_id]
    
    # پاک کردن وضعیت فروش
    vehicle["for_sale"] = False
    vehicle.pop("sale_price", None)
    vehicle.pop("seller_id", None)
    vehicle["owner_id"] = buyer_id

    buyer.setdefault("vehicles", []).append(vehicle)

    # تراکنش‌ها
    add_money(seller, price, dest="cash")
    add_transaction(buyer, "market_buy", -price, f"خرید {get_vehicle_name(vehicle)} از بازار", direction="out")
    add_transaction(seller, "market_sell", price, f"فروش {get_vehicle_name(vehicle)} در بازار", direction="in")

    save_player(buyer_id, buyer)
    save_player(seller_id, seller)

    return True, {
        "vehicle": vehicle,
        "price": price,
        "seller_name": seller.get("name", "بازیکن"),
        "remaining_cash": buyer.get("cash", 0),
        "remaining_bank": buyer.get("bank_balance", 0),
    }
