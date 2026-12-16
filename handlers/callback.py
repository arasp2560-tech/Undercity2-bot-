# handlers/callback.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from core.player import get_player_by_id
from core.utils import is_master, format_num
from keyboards.main import main_menu_keyboard, back_button, wallet_menu
from texts.profile import profile_text
from texts.wallet import wallet_text, transactions_text
from systems.vehicles import VEHICLE_CATALOG, buy_vehicle, get_vehicle_name, get_player_vehicles

from handlers.master import (
    show_master_panel,
    master_refill,
    master_list_players,
    show_player_for_master,
    master_ban,
    master_unban,
    master_add_money,
    master_remove_money,
    master_set_level,
    master_reset_player,
)


async def safe_edit(query, text: str, reply_markup=None, parse_mode="HTML"):
    try:
        await query.edit_message_text(
            text=text,
            reply_markup=reply_markup,
            parse_mode=parse_mode
        )
    except Exception:
        await query.answer()


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query or not query.data:
        return

    await query.answer()

    data = query.data.split("|")
    action = data[0]
    user_id = int(data[-1]) if data[-1].isdigit() else query.from_user.id

    # فقط خود بازیکن یا Master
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

    # ---------- خودروها ----------
    if action == "vehicles":
        vehicles = get_player_vehicles(player)
        text = (
            f"🚗 <b>مرکز خودرو</b>\n\n"
            f"تعداد خودروهای شما: <b>{len(vehicles)}</b>\n\n"
            "یکی از گزینه‌ها را انتخاب کن:"
        )
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🏢 نمایشگاه خودرو", callback_data=f"showroom|{user_id}")],
            [InlineKeyboardButton("🚙 خودروهای من", callback_data=f"my_vehicles|{user_id}")],
            [InlineKeyboardButton("🔙 منوی اصلی", callback_data=f"main|{user_id}")],
        ])
        await safe_edit(query, text, reply_markup=kb)
        return

    # ---------- نمایشگاه ----------
    if action == "showroom":
        rows = []
        for cid, v in VEHICLE_CATALOG.items():
            name = f"{v.get('brand', '')} {v.get('model', '')}"
            price = format_num(v.get("price", 0))
            rows.append([
                InlineKeyboardButton(
                    f"🚗 {name} — {price}",
                    callback_data=f"showcar|{cid}|{user_id}"
                )
            ])
        rows.append([InlineKeyboardButton("🔙 خودروها", callback_data=f"vehicles|{user_id}")])
        await safe_edit(
            query,
            "🏢 <b>نمایشگاه خودرو</b>\n\nخودروی موردنظر را انتخاب کن:",
            reply_markup=InlineKeyboardMarkup(rows)
        )
        return

    # ---------- جزئیات خودرو ----------
    if action == "showcar":
        catalog_id = data[1]
        catalog = VEHICLE_CATALOG.get(str(catalog_id))
        if not catalog:
            await query.answer("خودرو پیدا نشد.", show_alert=True)
            return

        text = (
            f"🚗 <b>{catalog.get('brand')} {catalog.get('model')}</b>\n\n"
            f"📅 سال: {catalog.get('year')}\n"
            f"🏷 دسته: {catalog.get('category')}\n"
            f"🎨 رنگ: {catalog.get('color')}\n"
            f"⚙️ موتور: {catalog.get('engine')}\n"
            f"💪 قدرت: {catalog.get('power')} اسب\n"
            f"🛢 گیربکس: {catalog.get('transmission')}\n"
            f"📏 کارکرد: {format_num(catalog.get('mileage', 0))} کیلومتر\n"
            f"🔧 وضعیت: {catalog.get('condition')}\n\n"
            f"💰 قیمت: <b>{format_num(catalog.get('price', 0))}</b>"
        )
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("💳 خرید این خودرو", callback_data=f"buycar|{catalog_id}|{user_id}")],
            [
                InlineKeyboardButton("🔙 نمایشگاه", callback_data=f"showroom|{user_id}"),
                InlineKeyboardButton("🚗 خودروها", callback_data=f"vehicles|{user_id}"),
            ]
        ])
        await safe_edit(query, text, reply_markup=kb)
        return

    # ---------- خرید خودرو ----------
    if action == "buycar":
        catalog_id = data[1]
        success, result = buy_vehicle(user_id, catalog_id)

        if not success:
            await query.answer(str(result), show_alert=True)
            return

        vehicle = result["vehicle"]
        text = (
            f"✅ <b>خرید با موفقیت انجام شد!</b>\n\n"
            f"🚗 {get_vehicle_name(vehicle)}\n"
            f"💰 مبلغ پرداختی: {format_num(result['price'])}\n\n"
            f"💵 موجودی نقد باقی‌مانده: {format_num(result['remaining_cash'])}\n"
            f"🏦 موجودی بانک باقی‌مانده: {format_num(result['remaining_bank'])}"
        )
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🚙 خودروهای من", callback_data=f"my_vehicles|{user_id}")],
            [InlineKeyboardButton("🔙 نمایشگاه", callback_data=f"showroom|{user_id}")],
        ])
        await safe_edit(query, text, reply_markup=kb)
        return

    # ---------- خودروهای من ----------
    if action == "my_vehicles":
        vehicles = get_player_vehicles(player)
        if not vehicles:
            text = "🚙 شما هنوز هیچ خودرویی ندارید."
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("🏢 برو به نمایشگاه", callback_data=f"showroom|{user_id}")],
                [InlineKeyboardButton("🔙 خودروها", callback_data=f"vehicles|{user_id}")],
            ])
        else:
            lines = ["🚙 <b>خودروهای شما</b>\n"]
            for i, v in enumerate(vehicles, 1):
                lines.append(f"{i}. {get_vehicle_name(v)} ({v.get('year')})")
            text = "\n".join(lines)
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 خودروها", callback_data=f"vehicles|{user_id}")],
            ])
        await safe_edit(query, text, reply_markup=kb)
        return

    # ==================== پنل Master ====================
    if action == "master_panel":
        if not is_master(query.from_user.id):
            await query.answer("شما دسترسی ندارید.", show_alert=True)
            return
        await show_master_panel(query, user_id)
        return

    if action == "master_refill":
        await master_refill(query, user_id)
        return

    if action == "master_list":
        await master_list_players(query, user_id)
        return

    if action == "master_search":
        await safe_edit(
            query,
            "🔍 <b>جستجوی بازیکن</b>\n\n"
            "فعلاً از لیست بازیکنان استفاده کن.\n"
            "سیستم جستجوی پیشرفته به زودی اضافه می‌شود.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 بازگشت", callback_data=f"master_panel|{user_id}")]
            ])
        )
        return

    if action == "master_view":
        target_id = int(data[1])
        await show_player_for_master(query, target_id, user_id)
        return

    if action == "master_ban":
        target_id = int(data[1])
        await master_ban(query, target_id, user_id)
        return

    if action == "master_unban":
        target_id = int(data[1])
        await master_unban(query, target_id, user_id)
        return

    if action == "master_addmoney":
        target_id = int(data[1])
        await master_add_money(query, target_id, user_id)
        return

    if action == "master_removemoney":
        target_id = int(data[1])
        await master_remove_money(query, target_id, user_id)
        return

    if action == "master_levelup":
        target_id = int(data[1])
        player = get_player_by_id(target_id)
        current_level = player.get("level", 1) if player else 1
        await master_set_level(query, target_id, user_id, level=current_level + 10)
        return

    if action == "master_level1":
        target_id = int(data[1])
        await master_set_level(query, target_id, user_id, level=1)
        return

    if action == "master_reset":
        target_id = int(data[1])
        await master_reset_player(query, target_id, user_id)
        return

    # ---------- بقیه بخش‌ها ----------
    if action in ["jobs", "properties", "equipment", "combat", "districts", "help"]:
        await safe_edit(
            query,
            f"🚧 بخش <b>{action}</b> به زودی فعال می‌شود.",
            reply_markup=back_button(user_id, "main")
        )
        return
