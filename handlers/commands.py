# handlers/commands.py
from telegram import Update
from telegram.ext import ContextTypes

from core.player import get_player_by_id, save_player
from core.utils import is_master, format_num, esc
from core.money import add_money, spend_money, add_transaction
from texts.profile import profile_text
from config import MASTER_CASH, MASTER_BANK


async def setcash_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if len(context.args) < 2:
        await update.message.reply_text("استفاده صحیح:\n/setcash [آیدی بازیکن] [مبلغ]")
        return

    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("آیدی و مبلغ باید عدد باشند.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    player["cash"] = amount
    save_player(target_id, player)

    await update.message.reply_text(
        f"✅ پول نقد بازیکن <code>{target_id}</code> به <b>{format_num(amount)}</b> تغییر کرد.",
        parse_mode="HTML"
    )


async def setbank_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if len(context.args) < 2:
        await update.message.reply_text("استفاده صحیح:\n/setbank [آیدی بازیکن] [مبلغ]")
        return

    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("آیدی و مبلغ باید عدد باشند.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    player["bank_balance"] = amount
    save_player(target_id, player)

    await update.message.reply_text(
        f"✅ موجودی بانک بازیکن <code>{target_id}</code> به <b>{format_num(amount)}</b> تغییر کرد.",
        parse_mode="HTML"
    )


async def player_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if not context.args:
        await update.message.reply_text("استفاده صحیح:\n/player [آیدی بازیکن]")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("آیدی باید عدد باشد.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    text = profile_text(player)
    text += f"\n\n🆔 <code>{target_id}</code>"
    await update.message.reply_text(text, parse_mode="HTML")


async def setlevel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if len(context.args) < 2:
        await update.message.reply_text("استفاده صحیح:\n/setlevel [آیدی] [سطح]")
        return

    try:
        target_id = int(context.args[0])
        level = int(context.args[1])
    except ValueError:
        await update.message.reply_text("آیدی و سطح باید عدد باشند.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    player["level"] = max(1, level)
    save_player(target_id, player)

    await update.message.reply_text(
        f"✅ سطح بازیکن <code>{target_id}</code> به <b>{level}</b> تغییر کرد.",
        parse_mode="HTML"
    )


async def setxp_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if len(context.args) < 2:
        await update.message.reply_text("استفاده صحیح:\n/setxp [آیدی] [مقدار]")
        return

    try:
        target_id = int(context.args[0])
        xp = int(context.args[1])
    except ValueError:
        await update.message.reply_text("آیدی و XP باید عدد باشند.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    player["xp"] = max(0, xp)
    save_player(target_id, player)

    await update.message.reply_text(
        f"✅ XP بازیکن <code>{target_id}</code> به <b>{format_num(xp)}</b> تغییر کرد.",
        parse_mode="HTML"
    )


async def setrep_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if len(context.args) < 2:
        await update.message.reply_text("استفاده صحیح:\n/setrep [آیدی] [مقدار]")
        return

    try:
        target_id = int(context.args[0])
        rep = int(context.args[1])
    except ValueError:
        await update.message.reply_text("آیدی و شهرت باید عدد باشند.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    player["reputation"] = rep
    save_player(target_id, player)

    await update.message.reply_text(
        f"✅ شهرت بازیکن <code>{target_id}</code> به <b>{format_num(rep)}</b> تغییر کرد.",
        parse_mode="HTML"
    )


async def ban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if not context.args:
        await update.message.reply_text("استفاده صحیح:\n/ban [آیدی] [دلیل اختیاری]")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("آیدی باید عدد باشد.")
        return

    if is_master(target_id):
        await update.message.reply_text("نمی‌توانی خودت را بن کنی.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    reason = " ".join(context.args[1:]) if len(context.args) > 1 else "بن شده توسط Master"
    player["banned"] = True
    player["ban_reason"] = reason
    save_player(target_id, player)

    await update.message.reply_text(
        f"🚫 بازیکن <code>{target_id}</code> بن شد.\nدلیل: {esc(reason)}",
        parse_mode="HTML"
    )


async def unban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or not is_master(user.id):
        await update.message.reply_text("شما دسترسی ندارید.")
        return

    if not context.args:
        await update.message.reply_text("استفاده صحیح:\n/unban [آیدی]")
        return

    try:
        target_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("آیدی باید عدد باشد.")
        return

    player = get_player_by_id(target_id)
    if not player:
        await update.message.reply_text("بازیکن پیدا نشد.")
        return

    player["banned"] = False
    player["ban_reason"] = ""
    save_player(target_id, player)

    await update.message.reply_text(
        f"✅ بازیکن <code>{target_id}</code> آنبن شد.",
        parse_mode="HTML"
  )
