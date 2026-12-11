# texts/profile.py
from core.utils import format_num, esc


def profile_text(player: dict) -> str:
    name = esc(player.get("name", "بازیکن"))
    username = player.get("username") or "ندارد"
    if username != "ندارد" and not str(username).startswith("@"):
        username = f"@{username}"
    username = esc(username)

    level = player.get("level", 1)
    xp = player.get("xp", 0)
    cash = format_num(player.get("cash", 0))
    bank = format_num(player.get("bank_balance", 0))
    district = player.get("district", "south")
    job = player.get("job") or "بیکار"

    text = (
        f"👤 <b>پروفایل بازیکن</b>\n\n"
        f"🏷️ نام: <b>{name}</b>\n"
        f"🔗 یوزرنیم: {username}\n"
        f"📊 سطح: <b>{level}</b>\n"
        f"⭐ تجربه: {format_num(xp)}\n"
        f"💼 شغل: {esc(job)}\n"
        f"📍 منطقه: {esc(district)}\n\n"
        f"💵 نقد: <b>{cash}</b>\n"
        f"🏦 بانک: <b>{bank}</b>\n"
    )
    return text
