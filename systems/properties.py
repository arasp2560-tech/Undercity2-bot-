# systems/properties.py
from __future__ import annotations

import json
import os
from typing import Tuple, Any
from core.utils import make_id, format_num, timestamp
from core.money import spend_money, add_money, add_transaction
from core.player import get_player_by_id, save_player

_CATALOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "properties.json")

def load_property_catalog() -> dict:
    try:
        with open(_CATALOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


PROPERTY_CATALOG = load_property_catalog()


def get_property_name(prop: dict) -> str:
    return prop.get("name", "ملک نامشخص")


def create_property_from_catalog(catalog_id: str, owner_id: int, is_rent: bool = False) -> dict:
    catalog = PROPERTY_CATALOG.get(str(catalog_id), {})
    return {
        "id": make_id("PROP"),
        "catalog_id": str(catalog_id),
        "name": catalog.get("name", "ملک نامشخص"),
        "type": catalog.get("type", "apartment"),
        "district": catalog.get("district", "south"),
        "price": catalog.get("price", 0),
        "rent": catalog.get("rent", 0),
        "rooms": catalog.get("rooms", 1),
        "size": catalog.get("size", 50),
        "condition": catalog.get("condition", "معمولی"),
        "income": catalog.get("income", 0),
        "owner_id": owner_id,
        "is_rented": is_rent,
        "purchase_price": catalog.get("price", 0) if not is_rent else 0,
        "rent_price": catalog.get("rent", 0) if is_rent else 0,
        "purchase_time": timestamp(),
        "last_rent_paid": timestamp() if is_rent else 0,
    }


def buy_property(buyer_id: int, catalog_id: str) -> Tuple[bool, Any]:
    """خرید ملک"""
    player = get_player_by_id(buyer_id)
    if not player:
        return False, "بازیکن پیدا نشد."

    if player.get("banned"):
        return False, "حساب شما مسدود است."

    catalog = PROPERTY_CATALOG.get(str(catalog_id))
    if not catalog:
        return False, "ملک پیدا نشد."

    price = int(catalog.get("price", 0))
    if price <= 0:
        return False, "قیمت نامعتبر است."

    # اول از نقد، اگر نبود از بانک
    if not spend_money(player, price, source="cash"):
        if not spend_money(player, price, source="bank"):
            return False, "موجودی کافی نیست."

    prop = create_property_from_catalog(catalog_id, buyer_id, is_rent=False)
    player.setdefault("properties", []).append(prop)

    stats = player.setdefault("stats", {})
    stats["properties_bought"] = stats.get("properties_bought", 0) + 1

    add_transaction(
        player,
        "property_purchase",
        -price,
        f"خرید {get_property_name(prop)}",
        direction="out"
    )

    save_player(buyer_id, player)

    return True, {
        "property": prop,
        "price": price,
        "remaining_cash": player.get("cash", 0),
        "remaining_bank": player.get("bank_balance", 0),
    }

def process_rent(player: dict) -> list:
    """
    بررسی و کسر اجاره املاک اجاره‌ای
    برمی‌گرداند لیست پیام‌های مربوط به اجاره
    """
    messages = []
    properties = player.get("properties", [])
    if not properties:
        return messages

    now = timestamp()
    one_day = 24 * 60 * 60  # ۲۴ ساعت به ثانیه
    remaining_props = []

    for prop in properties:
        if not prop.get("is_rented"):
            remaining_props.append(prop)
            continue

        last_paid = prop.get("last_rent_paid", 0)
        rent_price = int(prop.get("rent_price") or prop.get("rent", 0))

        if rent_price <= 0:
            remaining_props.append(prop)
            continue

        # چند دوره اجاره عقب افتاده؟
        elapsed = now - last_paid
        periods = int(elapsed // one_day)

        if periods <= 0:
            remaining_props.append(prop)
            continue

        total_rent = rent_price * periods

        # تلاش برای پرداخت
        paid = False
        if spend_money(player, total_rent, source="cash"):
            paid = True
        elif spend_money(player, total_rent, source="bank"):
            paid = True

        if paid:
            prop["last_rent_paid"] = last_paid + (periods * one_day)
            remaining_props.append(prop)
            add_transaction(
                player,
                "rent_payment",
                -total_rent,
                f"اجاره {get_property_name(prop)} ({periods} دوره)",
                direction="out"
            )
            messages.append(
                f"📅 اجاره «{get_property_name(prop)}» به مبلغ {format_num(total_rent)} پرداخت شد."
            )
        else:
            # پول کافی نبود → ملک از دست می‌رود
            messages.append(
                f"⚠️ به دلیل عدم پرداخت اجاره، ملک «{get_property_name(prop)}» از دست رفت."
            )
            add_transaction(
                player,
                "rent_eviction",
                0,
                f"از دست دادن ملک {get_property_name(prop)} به دلیل عدم پرداخت اجاره",
                direction="out"
            )

    player["properties"] = remaining_props
        return messages

def rent_property(buyer_id: int, catalog_id: str) -> Tuple[bool, Any]:
    """اجاره ملک"""
    player = get_player_by_id(buyer_id)
    if not player:
        return False, "بازیکن پیدا نشد."

    if player.get("banned"):
        return False, "حساب شما مسدود است."

    catalog = PROPERTY_CATALOG.get(str(catalog_id))
    if not catalog:
        return False, "ملک پیدا نشد."

    rent_price = int(catalog.get("rent", 0))
    if rent_price <= 0:
        return False, "این ملک قابل اجاره نیست."

    # پرداخت اجاره اول
    if not spend_money(player, rent_price, source="cash"):
        if not spend_money(player, rent_price, source="bank"):
            return False, "موجودی کافی برای پرداخت اجاره نیست."

    prop = create_property_from_catalog(catalog_id, buyer_id, is_rent=True)
    player.setdefault("properties", []).append(prop)

    add_transaction(
        player,
        "property_rent",
        -rent_price,
        f"اجاره {get_property_name(prop)}",
        direction="out"
    )

    save_player(buyer_id, player)

    return True, {
        "property": prop,
        "rent": rent_price,
        "remaining_cash": player.get("cash", 0),
        "remaining_bank": player.get("bank_balance", 0),
    }


def get_player_properties(player: dict) -> list:
    return player.get("properties", [])
