# texts/wallet.py
from core.utils import format_num, esc
from datetime import datetime


def wallet_text(player: dict) -> str:
    cash = format_num(player.get("cash", 0))
    bank = format_num(player.get("bank_balance", 0))
    total = format_num(player.get("cash", 0) + player.get("bank_balance", 0))

    text = (
        f"💰 <b>کیف پول</b>\n\n"
        f"💵 موجودی نقد: <b>{cash}</b>\n"
        f"🏦 موجودی بانک: <b>{bank}</b>\n"
        f"━━━━━━━━━━━━━━\n"
        f"💎 مجموع دارایی: <b>{total}</b>"
    )
    return text


def transactions_text(player: dict, limit: int = 10) -> str:
    txs = player.get("transactions", [])[-limit:]
    if not txs:
        return "📜 هنوز تراکنشی ثبت نشده است."

    lines = ["📜 <b>آخرین تراکنش‌ها</b>\n"]
    for tx in reversed(txs):
        amount = tx.get("amount", 0)
        sign = "+" if amount > 0 else ""
        desc = esc(tx.get("description", "بدون توضیح"))
        t = tx.get("time", 0)
        time_str = datetime.fromtimestamp(t).strftime("%Y/%m/%d %H:%M") if t else "-"
        lines.append(f"• {sign}{format_num(amount)} | {desc}\n  <i>{time_str}</i>")

    return "\n".join(lines)
