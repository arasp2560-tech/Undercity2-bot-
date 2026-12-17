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

async def pay_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """انتقال پول از نقد به بازیکن دیگر (کارمزد ۵٪)"""
    user = update.effective_user
    if not user:
        return

    player = get_player_by_id(user.id)
    if not player:
        await update.message.reply_text("حساب شما پیدا نشد.")
        return

    if player.get("banned"):
        await update.message.reply_text("حساب شما مسدود است.")
        return

    if len(context.args) < 2:
        await update.message.reply_text(
            "استفاده صحیح:\n/pay [آیدی گیرنده] [مبلغ]\n\n"
            "مثال:\n/pay 123456789 5000000"
        )
        return

    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("آیدی و مبلغ باید عدد باشند.")
        return

    if amount <= 0:
        await update.message.reply_text("مبلغ باید بیشتر از صفر باشد.")
        return

    if target_id == user.id:
        await update.message.reply_text("نمی‌توانی به خودت پول بفرستی.")
        return

    receiver = get_player_by_id(target_id)
    if not receiver:
        await update.message.reply_text("گیرنده پیدا نشد.")
        return

    if receiver.get("banned"):
        await update.message.reply_text("گیرنده مسدود است.")
        return

    # کارمزد ۵٪
    fee = int(amount * 0.05)
    total = amount + fee

    if player.get("cash", 0) < total:
        await update.message.reply_text(
            f"موجودی نقد کافی نیست.\n"
            f"مبلغ + کارمزد: {format_num(total)}"
        )
        return

    # کم کردن از فرستنده
    spend_money(player, total, source="cash")
    add_transaction(player, "transfer_out", -amount, f"انتقال به {receiver.get('name', 'بازیکن')}", direction="out")
    add_transaction(player, "fee", -fee, "کارمزد انتقال (۵٪)", direction="out")

    # اضافه کردن به گیرنده
    add_money(receiver, amount, dest="cash")
    add_transaction(receiver, "transfer_in", amount, f"دریافت از {player.get('name', 'بازیکن')}", direction="in")

    save_player(user.id, player)
    save_player(target_id, receiver)

    await update.message.reply_text(
        f"✅ انتقال انجام شد.\n\n"
        f"مبلغ: <b>{format_num(amount)}</b>\n"
        f"کارمزد: <b>{format_num(fee)}</b>\n"
        f"گیرنده: <code>{target_id}</code>",
        parse_mode="HTML"
    )


async def bankpay_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """انتقال پول از بانک به بازیکن دیگر (کارمزد ۳٪)"""
    user = update.effective_user
    if not user:
        return

    player = get_player_by_id(user.id)
    if not player:
        await update.message.reply_text("حساب شما پیدا نشد.")
        return

    if player.get("banned"):
        await update.message.reply_text("حساب شما مسدود است.")
        return

    if len(context.args) < 2:
        await update.message.reply_text(
            "استفاده صحیح:\n/bankpay [آیدی گیرنده] [مبلغ]\n\n"
            "مثال:\n/bankpay 123456789 10000000"
        )
        return

    try:
        target_id = int(context.args[0])
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("آیدی و مبلغ باید عدد باشند.")
        return

    if amount <= 0:
        await update.message.reply_text("مبلغ باید بیشتر از صفر باشد.")
        return

    if target_id == user.id:
        await update.message.reply_text("نمی‌توانی به خودت پول بفرستی.")
        return

    receiver = get_player_by_id(target_id)
    if not receiver:
        await update.message.reply_text("گیرنده پیدا نشد.")
        return

    if receiver.get("banned"):
        await update.message.reply_text("گیرنده مسدود است.")
        return

    # کارمزد ۳٪
    fee = int(amount * 0.03)
    total = amount + fee

    if player.get("bank_balance", 0) < total:
        await update.message.reply_text(
            f"موجودی بانک کافی نیست.\n"
            f"مبلغ + کارمزد: {format_num(total)}"
        )
        return

    spend_money(player, total, source="bank")
    add_transaction(player, "transfer_out", -amount, f"انتقال بانکی به {receiver.get('name', 'بازیکن')}", direction="out")
    add_transaction(player, "fee", -fee, "کارمزد انتقال بانکی (۳٪)", direction="out")

    add_money(receiver, amount, dest="cash")
    add_transaction(receiver, "transfer_in", amount, f"دریافت بانکی از {player.get('name', 'بازیکن')}", direction="in")

    save_player(user.id, player)
    save_player(target_id, receiver)

    await update.message.reply_text(
        f"✅ انتقال بانکی انجام شد.\n\n"
        f"مبلغ: <b>{format_num(amount)}</b>\n"
        f"کارمزد: <b>{format_num(fee)}</b>\n"
        f"گیرنده: <code>{target_id}</code>",
        parse_mode="HTML"
    )


async def balance_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نمایش موجودی"""
    user = update.effective_user
    if not user:
        return

    player = get_player_by_id(user.id)
    if not player:
        await update.message.reply_text("حساب شما پیدا نشد.")
        return

    cash = format_num(player.get("cash", 0))
    bank = format_num(player.get("bank_balance", 0))
    total = format_num(player.get("cash", 0) + player.get("bank_balance", 0))

    await update.message.reply_text(
        f"💰 <b>موجودی شما</b>\n\n"
        f"💵 نقد: <b>{cash}</b>\n"
        f"🏦 بانک: <b>{bank}</b>\n"
        f"━━━━━━━━━━━━\n"
        f"💎 مجموع: <b>{total}</b>",
        parse_mode="HTML"
        )

async def deposit_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """واریز پول از نقد به بانک"""
    user = update.effective_user
    if not user:
        return

    player = get_player_by_id(user.id)
    if not player:
        await update.message.reply_text("حساب شما پیدا نشد.")
        return

    if player.get("banned"):
        await update.message.reply_text("حساب شما مسدود است.")
        return

    if not context.args:
        await update.message.reply_text(
            "استفاده صحیح:\n/deposit [مبلغ]\n\n"
            "مثال:\n/deposit 5000000"
        )
        return

    try:
        amount = int(context.args[0])
    except ValueError:
        await update.message.reply_text("مبلغ باید عدد باشد.")
        return

    if amount <= 0:
        await update.message.reply_text("مبلغ باید بیشتر از صفر باشد.")
        return

    if player.get("cash", 0) < amount:
        await update.message.reply_text("موجودی نقد کافی نیست.")
        return

    spend_money(player, amount, source="cash")
    add_money(player, amount, dest="bank")
    add_transaction(player, "deposit", -amount, "واریز به بانک", direction="out")
    add_transaction(player, "deposit", amount, "واریز به بانک", direction="in")

    save_player(user.id, player)

    await update.message.reply_text(
        f"✅ واریز انجام شد.\n\n"
        f"مبلغ: <b>{format_num(amount)}</b>\n"
        f"💵 نقد باقی‌مانده: {format_num(player.get('cash', 0))}\n"
        f"🏦 بانک: {format_num(player.get('bank_balance', 0))}",
        parse_mode="HTML"
    )


async def withdraw_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """برداشت پول از بانک به نقد"""
    user = update.effective_user
    if not user:
        return

    player = get_player_by_id(user.id)
    if not player:
        await update.message.reply_text("حساب شما پیدا نشد.")
        return

    if player.get("banned"):
        await update.message.reply_text("حساب شما مسدود است.")
        return

    if not context.args:
        await update.message.reply_text(
            "استفاده صحیح:\n/withdraw [مبلغ]\n\n"
            "مثال:\n/withdraw 3000000"
        )
        return

    try:
        amount = int(context.args[0])
    except ValueError:
        await update.message.reply_text("مبلغ باید عدد باشد.")
        return

    if amount <= 0:
        await update.message.reply_text("مبلغ باید بیشتر از صفر باشد.")
        return

    if player.get("bank_balance", 0) < amount:
        await update.message.reply_text("موجودی بانک کافی نیست.")
        return

    spend_money(player, amount, source="bank")
    add_money(player, amount, dest="cash")
    add_transaction(player, "withdraw", -amount, "برداشت از بانک", direction="out")
    add_transaction(player, "withdraw", amount, "برداشت از بانک", direction="in")

    save_player(user.id, player)

    await update.message.reply_text(
        f"✅ برداشت انجام شد.\n\n"
        f"مبلغ: <b>{format_num(amount)}</b>\n"
        f"💵 نقد: {format_num(player.get('cash', 0))}\n"
        f"🏦 بانک باقی‌مانده: {format_num(player.get('bank_balance', 0))}",
        parse_mode="HTML"
        )
    
