# keyboards/main.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from core.utils import is_master


def main_menu_keyboard(user_id: int) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton("👤 پروفایل", callback_data=f"profile|{user_id}"),
            InlineKeyboardButton("💰 کیف پول", callback_data=f"wallet|{user_id}"),
        ],
        [
            InlineKeyboardButton("💼 مشاغل", callback_data=f"jobs|{user_id}"),
            InlineKeyboardButton("🚗 خودروها", callback_data=f"vehicles|{user_id}"),
        ],
        [
            InlineKeyboardButton("🏠 املاک", callback_data=f"properties|{user_id}"),
            InlineKeyboardButton("🛡️ تجهیزات", callback_data=f"equipment|{user_id}"),
        ],
        [
            InlineKeyboardButton("⚔️ مبارزه", callback_data=f"combat|{user_id}"),
            InlineKeyboardButton("🏙️ مناطق شهر", callback_data=f"districts|{user_id}"),
        ],
        [
            InlineKeyboardButton("📖 راهنما", callback_data=f"help|0|{user_id}"),
        ],
    ]

    # فقط برای Master نمایش داده شود
    if is_master(user_id):
        rows.append([
            InlineKeyboardButton("👑 پنل Master", callback_data=f"master_panel|{user_id}")
        ])

    return InlineKeyboardMarkup(rows)


def back_button(user_id: int, target: str = "main") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 بازگشت", callback_data=f"{target}|{user_id}")]
    ])


def wallet_menu(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📜 تراکنش‌ها", callback_data=f"transactions|{user_id}"),
        ],
        [
            InlineKeyboardButton("🔙 منوی اصلی", callback_data=f"main|{user_id}"),
        ],
    ])
