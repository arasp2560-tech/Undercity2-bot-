# bot.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UNDERCITY 2 — Modular Version
"""

from __future__ import annotations

import logging
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
)

from config import BOT_TOKEN, PORT
from core.database import load_all_players
from core.player import get_player
from core.utils import is_master
from keyboards.main import main_menu_keyboard
from handlers.callback import handle_callback
from handlers.commands import (
    setcash_command,
    setbank_command,
    player_command,
    setlevel_command,
    setxp_command,
    setrep_command,
    ban_command,
    unban_command,
    pay_command,
    bankpay_command,
    balance_command,
    deposit_command,
    withdraw_command,
)
# ====================== Logging ======================
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

logger = logging.getLogger("UNDERCITY")


# ====================== Health Server ======================
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"UNDERCITY is alive")

    def log_message(self, format, *args):
        return


def run_health_server():
    server = HTTPServer(("0.0.0.0", PORT), HealthHandler)
    server.serve_forever()


# ====================== Commands ======================
async def start_command(update: Update, context):
    user = update.effective_user
    if not user:
        return

    player = get_player(user)

    if player.get("banned"):
        await update.message.reply_text(
            f"🚫 حساب شما مسدود است.\n\nدلیل: {player.get('ban_reason', 'بدون توضیح')}"
        )
        return

    name = player.get("name", user.first_name or "بازیکن")
    master_line = "\n👑 دسترسی MASTER فعال است.\n" if is_master(user.id) else ""

    text = (
        f"درود {name} 👋{master_line}\n"
        "🌃 به <b>UNDERCITY</b> خوش آمدی\n\n"
        "یک شهر زنده و بی‌رحم که در آن می‌توانی از هیچ شروع کنی "
        "و به قدرتمندترین فرد شهر تبدیل شوی.\n\n"
        "💰 <b>پول دربیاور</b>\n"
        "با کار، تجارت، سرمایه‌گذاری، خرید و فروش و فرصت‌های مختلف ثروت بساز.\n\n"
        "🏠 <b>املاک و دارایی</b>\n"
        "خانه، آپارتمان، مغازه و دارایی‌های ارزشمند بخر و مدیریت کن.\n\n"
        "🚗 <b>خودرو و وسایل نقلیه</b>\n"
        "از خودروهای اقتصادی تا سوپراسپرت و لوکس را خریداری و ارتقا بده.\n\n"
        "⚔️ <b>مبارزه و تجهیزات</b>\n"
        "در نبردها شرکت کن و از تجهیزات مختلف استفاده کن.\n\n"
        "🏙️ <b>مناطق شهر</b>\n"
        "مناطق مختلف شهر را کشف کن و بین آن‌ها جابه‌جا شو.\n\n"
        "👑 <b>هدف نهایی</b>\n"
        "ثروت، قدرت، نفوذ و اعتبار خودت را افزایش بده و امپراتوری خودت را بساز.\n\n"
        "━━━━━━━━━━━━━━\n"
        "💡 منوی اصلی: /menu\n"
        "📖 راهنما: /help"
    )

    await update.message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(user.id)
    )


async def menu_command(update: Update, context):
    user = update.effective_user
    if not user:
        return

    player = get_player(user)

    if player.get("banned"):
        await update.message.reply_text("🚫 حساب شما مسدود است.")
        return

    await update.message.reply_text(
        "🏙️ <b>منوی اصلی UNDERCITY</b>\n\nیکی از بخش‌ها را انتخاب کن:",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(user.id)
    )


async def help_command(update: Update, context):
    user = update.effective_user
    if not user:
        return

    player = get_player(user)
    if player.get("banned"):
        await update.message.reply_text("🚫 حساب شما مسدود است.")
        return

    await update.message.reply_text(
        "📖 راهنمای کامل به زودی اضافه می‌شود.\n\n"
        "فعلاً از منوی اصلی استفاده کن: /menu"
    )


async def error_handler(update: object, context):
    logger.error("Exception while handling an update:", exc_info=context.error)


# ====================== Main ======================
def build_application() -> Application:
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .pool_timeout(30)
        .get_updates_connect_timeout(30)
        .get_updates_read_timeout(60)
        .build()
    )

    # Commands
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("menu", menu_command))
    app.add_handler(CommandHandler("help", help_command))

    # Master Commands
    app.add_handler(CommandHandler("setcash", setcash_command))
    app.add_handler(CommandHandler("setbank", setbank_command))
    app.add_handler(CommandHandler("player", player_command))
    app.add_handler(CommandHandler("setlevel", setlevel_command))
    app.add_handler(CommandHandler("setxp", setxp_command))
    app.add_handler(CommandHandler("setrep", setrep_command))
    app.add_handler(CommandHandler("ban", ban_command))
    app.add_handler(CommandHandler("unban", unban_command))
    app.add_handler(CommandHandler("pay", pay_command))
    app.add_handler(CommandHandler("bankpay", bankpay_command))
    app.add_handler(CommandHandler("balance", balance_command))
    app.add_handler(CommandHandler("deposit", deposit_command))
    app.add_handler(CommandHandler("withdraw", withdraw_command))
 
    # Callbacks
    app.add_handler(CallbackQueryHandler(handle_callback))

    # Error handler
    app.add_error_handler(error_handler)

    return app

def main():
    print("=" * 60)
    print("UNDERCITY 2 — Modular Build")
    print("=" * 60)

    try:
        players = load_all_players()
        logger.info(f"Database ready. Players loaded: {len(players)}")
    except Exception as e:
        logger.exception("Failed to load players")
        raise

    try:
        t = threading.Thread(target=run_health_server, daemon=True, name="health-server")
        t.start()
        logger.info(f"Health server started on port {PORT}")
    except Exception:
        logger.exception("Health server failed to start")

    app = build_application()
    logger.info("Starting polling...")

    app.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
