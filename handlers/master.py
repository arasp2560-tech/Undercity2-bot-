# handlers/master.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from core.player import get_player_by_id, save_player, create_player
from core.utils import is_master, format_num, esc
from core.money import add_money, spend_money, add_transaction
from core.database import get_all_players
from keyboards.master import master_main_keyboard, master_player_keyboard
from keyboards.main import back_button
from texts.profile import profile_text
from config import MASTER_CASH, MASTER_BANK


async def safe_edit(query, text: str, reply_markup=None, parse_mode="HTML"):
    try:
        await query.edit_message_text(text=text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception:
        await query.answer()


async def show_master_panel(query, master_id: int):
    if not is_master(master_id):
        await query.answer("شما دسترسی ندارید.", show_alert=True)
        return

    text = (
        "👑 <b>پنل Master</b>\n\n"
        "از گزینه‌های زیر استفاده کن:"
    )
    await safe_edit(query, text, reply_markup=master_main_keyboard(master_id))


async def master_refill(query, master_id: int):
    if not is_master(master_id):
        await query.answer("دسترسی ندارید.", show_alert=True)
        return

    player = get_player_by_id(master_id)
    if not player:
        await query.answer("حساب پیدا نشد.", show_alert=True)
        return

    player["cash"] = MASTER_CASH
    player["bank_balance"] = MASTER_BANK
    save_player(master_id, player)

    await query.answer("✅ حساب Master با موفقیت شارژ شد.", show_alert=True)
    await show_master_panel(query, master_id)


async def master_list_players(query, master_id: int):
    if not is_master(master_id):
        return

    players = get_all_players()
    if not players:
        text = "هنوز هیچ بازیکنی ثبت نشده."
    else:
        lines = ["📋 <b>لیست بازیکنان</b>\n"]
        for i, (uid, p) in enumerate(list(players.items())[:20], 1):
            name = esc(p.get("name", "بازیکن"))
            level = p.get("level", 1)
            banned = "🚫" if p.get("banned") else ""
            lines.append(f"{i}. {name} | Lv.{level} | <code>{uid}</code> {banned}")
        text = "\n".join(lines)

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 بازگشت", callback_data=f"master_panel|{master_id}")]
    ])
    await safe_edit(query, text, reply_markup=kb)


async def show_player_for_master(query, target_id: int, master_id: int):
    if not is_master(master_id):
        return

    player = get_player_by_id(target_id)
    if not player:
        await query.answer("بازیکن پیدا نشد.", show_alert=True)
        return

    text = profile_text(player)
    text += f"\n\n🆔 <code>{target_id}</code>"
    await safe_edit(query, text, reply_markup=master_player_keyboard(target_id, master_id))
