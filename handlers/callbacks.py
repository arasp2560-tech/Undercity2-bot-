# handlers/callback.py
from telegram import Update
from telegram.ext import ContextTypes

from core.player import get_player, get_player_by_id
from core.utils import is_master
from keyboards.main import main_menu_keyboard, back_button, wallet_menu
from texts.profile import profile_text
from texts.wallet import wallet_text, transactions_text


async def safe_edit(query, text: str, reply_markup=None, parse_mode="HTML"):
    try:
        await query.edit_message_text(
            text=text,
            reply_markup=reply_markup,
            parse_mode=parse_mode
        )
    except Exception:
        # اگر پیام تغییر نکرده بود، فقط جواب می‌دهیم
        await query.answer()


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query or not query.data:
        return

    await query.answer()

    data = query.data.split("|")
    action = data[0]
    user_id = int(data[-1]) if data[-1].isdigit() else query.from_user.id

    # فقط خود بازیکن یا Master بتواند روی حساب دیگران کار کند
    if query.from_user.id != user_id and not is_master(query.from_user.id):
        await query.answer("شما اجازه دسترسی به این بخش را ندارید.", show_alert=True)
        return

    player = get_player_by_id(user_id)
    if not player:
        await query.answer("بازیکن پیدا نشد.", show_alert=True)
        return

    if player.get("banned") and not is_master(query.from_user.id):
        await query.answer("حساب شما مسدود است.", show_alert=True)
        return

    # ---------- منوی اصلی ----------
    if action == "main":
        await safe_edit(
            query,
            "🏙️ <b>منوی اصلی UNDERCITY</b>\n\nیکی از بخش‌ها را انتخاب کن:",
            reply_markup=main_menu_keyboard(user_id)
        )
        return

    # ---------- پروفایل ----------
    if action == "profile":
        await safe_edit(
            query,
            profile_text(player),
            reply_markup=back_button(user_id, "main")
        )
        return

    # ---------- کیف پول ----------
    if action == "wallet":
        await safe_edit(
            query,
            wallet_text(player),
            reply_markup=wallet_menu(user_id)
        )
        return

    # ---------- تراکنش‌ها ----------
    if action == "transactions":
        await safe_edit(
            query,
            transactions_text(player),
            reply_markup=back_button(user_id, "wallet")
        )
        return

    # ---------- بقیه اکشن‌ها فعلاً پیام موقت ----------
    if action in ["jobs", "vehicles", "properties", "equipment", "combat", "districts", "help", "master_panel"]:
        await safe_edit(
            query,
            f"🚧 بخش <b>{action}</b> به زودی فعال می‌شود.",
            reply_markup=back_button(user_id, "main")
        )
        return
