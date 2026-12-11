# texts/profile.py
from core.utils import format_num, esc


def profile_text(player: dict) -> str:
    name = esc(player.get("name", "بازیکن"))
    username = player.get("username") or "ندارد"
    if username != "ندارد" and not str(username).startswith("@"):
        username = f"@{username}"
    username = esc(username)

    user_id = player.get("user_id", "—")
    level = player.get("level", 1)
    xp = player.get("xp", 0)
    reputation = player.get("reputation", 0)
    credit = player.get("credit_score", 500)
    job = player.get("job") or "بیکار"
    district = player.get("district", "south")
    cash = format_num(player.get("cash", 0))
    bank = format_num(player.get("bank_balance", 0))

    banned = player.get("banned", False)
    ban_reason = player.get("ban_reason", "")

    text = (
        f"👤 <b>پروفایل بازیکن</b>\n\n"
        f"🏷️ نام: <b>{name}</b>\n"
        f"🔗 یوزرنیم: {username}\n"
        f"🆔 شناسه: <code>{user_id}</code>\n"
        f"📊 سطح: <b>{level}</b>\n"
        f"⭐ تجربه: {format_num(xp)}\n"
        f"🏅 شهرت: {format_num(reputation)}\n"
        f"💳 اعتبار: {format_num(credit)}\n"
        f"💼 شغل: {esc(job)}\n"
        f"📍 منطقه: {esc(district)}\n\n"
        f"💵 نقد: <b>{cash}</b>\n"
        f"🏦 بانک: <b>{bank}</b>\n"
    )

    if banned:
        text += f"\n🚫 <b>مسدود شده</b>\nدلیل: {esc(ban_reason)}"

    return text
