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
    MessageHandler,
    filters,
)

from config import BOT_TOKEN, PORT
from core.database import load_all_players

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


# ====================== Handlers (فعلاً ساده) ======================
async def start_command(update: Update, context):
    user = update.effective_user
    if not user:
        return

    from core.player import get_player
    player = get_player(user)

    if player.get("banned"):
        await update.message.reply_text(
            f"🚫 حساب شما مسدود است.\n\nدلیل: {player.get('ban_reason', 'بدون توضیح')}"
        )
        return

    text = (
        "🏙️ <b>خوش آمدی به UNDERCITY</b>\n\n"
        "نسخه ماژولار جدید.\n"
        "هنوز در حال توسعه است...\n\n"
        "از دستور /menu استفاده کن."
    )
    await update.message.reply_text(text, parse_mode="HTML")


async def menu_command(update: Update, context):
    user = update.effective_user
    if not user:
        return

    from core.player import get_player
    from keyboards.main import main_menu_keyboard
    from core.utils import is_master

    player = get_player(user)

    if player.get("banned"):
        await update.message.reply_text("🚫 حساب شما مسدود است.")
        return

    await update.message.reply_text(
        "🏙️ <b>منوی اصلی UNDERCITY</b>\n\nیکی از بخش‌ها را انتخاب کن:",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(user.id, is_master(user.id))
    )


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

    # Error handler
    app.add_error_handler(error_handler)

    return app


def main():
    print("=" * 60)
    print("UNDERCITY 2 — Modular Build")
    print("=" * 60)

    # بارگذاری اولیه کش بازیکنان
    try:
        players = load_all_players()
        logger.info(f"Database ready. Players loaded: {len(players)}")
    except Exception as e:
        logger.exception("Failed to load players")
        raise

    # Health server
    try:
        t = threading.Thread(target=run_health_server, daemon=True, name="health-server")
        t.start()
        logger.info(f"Health server started on port {PORT}")
    except Exception:
        logger.exception("Health server failed to start")

    async def help_command(update: Update, context):
    await update.message.reply_text("📖 راهنما به زودی کامل می‌شود.")
    app = build_application()
    logger.info("Starting polling...")

    app.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
