# systems/jobs.py
from __future__ import annotations

import json
import os
import random
from typing import Tuple, Any
from core.utils import timestamp, format_num
from core.money import add_money, add_transaction
from core.player import get_player_by_id, save_player, add_xp

_CATALOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "jobs.json")

def load_job_catalog() -> dict:
    try:
        with open(_CATALOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


JOB_CATALOG = load_job_catalog()


def get_job_name(job_id: str) -> str:
    job = JOB_CATALOG.get(str(job_id), {})
    return job.get("name", "شغل نامشخص")


def can_do_job(player: dict, job_id: str) -> Tuple[bool, str]:
    job = JOB_CATALOG.get(str(job_id))
    if not job:
        return False, "شغل پیدا نشد."

    if player.get("banned"):
        return False, "حساب شما مسدود است."

    if player.get("dead"):
        return False, "شما در حال حاضر زنده نیستید."

    min_level = int(job.get("min_level", 1))
    if player.get("level", 1) < min_level:
        return False, f"حداقل سطح مورد نیاز: {min_level}"

    # چک کردن کول‌داون
    last_actions = player.setdefault("last_actions", {})
    last_job_time = last_actions.get(f"job_{job_id}", 0)
    cooldown = int(job.get("cooldown", 3600))
    now = timestamp()

    if now - last_job_time < cooldown:
        remaining = cooldown - (now - last_job_time)
        minutes = remaining // 60
        seconds = remaining % 60
        return False, f"هنوز باید صبر کنی: {minutes} دقیقه و {seconds} ثانیه"

    return True, ""


def do_job(player_id: int, job_id: str) -> Tuple[bool, Any]:
    """انجام شغل"""
    player = get_player_by_id(player_id)
    if not player:
        return False, "بازیکن پیدا نشد."

    can, reason = can_do_job(player, job_id)
    if not can:
        return False, reason

    job = JOB_CATALOG.get(str(job_id))
    base_pay = int(job.get("base_pay", 0))
    xp_reward = int(job.get("xp_reward", 0))
    risk = int(job.get("risk", 0))

    # احتمال حادثه بر اساس ریسک
    accident = False
    if risk > 0 and random.randint(1, 100) <= risk:
        accident = True
        # در صورت حادثه، ۵۰٪ حقوق کم می‌شود
        base_pay = int(base_pay * 0.5)
        xp_reward = int(xp_reward * 0.5)

    # اضافه کردن پول و XP
    add_money(player, base_pay, dest="cash")
    level_ups = add_xp(player, xp_reward)

    # ثبت کول‌داون
    last_actions = player.setdefault("last_actions", {})
    last_actions[f"job_{job_id}"] = timestamp()

    # آمار
    stats = player.setdefault("stats", {})
    stats["jobs_done"] = stats.get("jobs_done", 0) + 1

    # تراکنش
    job_name = job.get("name", "شغل")
    add_transaction(
        player,
        "job_income",
        base_pay,
        f"درآمد از {job_name}" + (" (با حادثه)" if accident else ""),
        direction="in"
    )

    save_player(player_id, player)

    return True, {
        "job_name": job_name,
        "pay": base_pay,
        "xp": xp_reward,
        "level_ups": level_ups,
        "accident": accident,
        "remaining_cash": player.get("cash", 0),
        "new_level": player.get("level", 1),
    }
