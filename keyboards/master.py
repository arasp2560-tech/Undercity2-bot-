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
            InlineKeyboardButton("💵 +۱۰ میلیون", callback_data=f"master_addmoney|{target_id}|{master_id}"),
            InlineKeyboardButton("💸 -۱۰ میلیون", callback_data=f"master_removemoney|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("📊 سطح +۱۰", callback_data=f"master_levelup|{target_id}|{master_id}"),
            InlineKeyboardButton("📉 سطح =۱", callback_data=f"master_level1|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("🚫 بن کردن", callback_data=f"master_ban|{target_id}|{master_id}"),
            InlineKeyboardButton("✅ آنبن کردن", callback_data=f"master_unban|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("🔄 ریست بازیکن", callback_data=f"master_reset|{target_id}|{master_id}"),
        ],
        [
            InlineKeyboardButton("🔙 بازگشت به پنل", callback_data=f"master_panel|{master_id}"),
        ],
    ])
