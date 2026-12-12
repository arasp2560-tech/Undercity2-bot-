# keyboards/master.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def master_main_keyboard(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔍 جستجوی بازیکن", callback_data=f"master_search|{user_id}")],
        [InlineKeyboardButton("💰 شارژ حساب Master", callback_data=f"master_refill|{user_id}")],
        [InlineKeyboardButton("📋 لیست بازیکنان", callback_data=f"master_list|{user_id}")],
        [InlineKeyboardButton("🔙 منوی اصلی", callback_data=f"main|{user_id}")],
    ])


def master_player_keyboard(target_id: int, master_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💵 تغییر پول", callback_data=f"master_money|{target_id}|{master_id}"),
            InlineKeyboardButton("📊 تغییر سطح", callback_data=f"master_level|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("🚫 بن کردن", callback_data=f"master_ban|{target_id}|{master_id}"),
            InlineKeyboardButton("✅ آنبن کردن", callback_data=f"master_unban|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("🚗 مدیریت خودروها", callback_data=f"master_vehicles|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("🔄 ریست بازیکن", callback_data=f"master_reset|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("🔙 بازگشت", callback_data=f"master_panel|{master_id}"),
        ],
    ])
