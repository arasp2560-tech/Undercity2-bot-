# core/combat.py
from __future__ import annotations

from typing import Dict

BODY_PARTS: Dict[str, dict] = {
    "head": {"name": "🧠 سر", "max_hp": 80, "multiplier": 1.5},
    "face": {"name": "😶 صورت", "max_hp": 70, "multiplier": 1.4},
    "chest": {"name": "🫁 سینه", "max_hp": 120, "multiplier": 1.1},
    "abdomen": {"name": "🫃 شکم", "max_hp": 110, "multiplier": 1.0},
    "right_arm": {"name": "💪 دست راست", "max_hp": 90, "multiplier": 0.85},
    "left_arm": {"name": "💪 دست چپ", "max_hp": 90, "multiplier": 0.85},
    "right_shoulder": {"name": "🔹 شانه راست", "max_hp": 90, "multiplier": 0.9},
    "left_shoulder": {"name": "🔹 شانه چپ", "max_hp": 90, "multiplier": 0.9},
    "right_leg": {"name": "🦵 پای راست", "max_hp": 100, "multiplier": 0.9},
    "left_leg": {"name": "🦵 پای چپ", "max_hp": 100, "multiplier": 0.9},
}

ATTACKS: Dict[str, dict] = {
    "fist": {
        "name": "👊 مشت",
        "min": 6,
        "max": 14,
        "accuracy": 85,
        "xp": 5,
        "level": 1,
    },
    "kick": {
        "name": "🦵 لگد",
        "min": 8,
        "max": 18,
        "accuracy": 75,
        "xp": 7,
        "level": 1,
    },
    "heavy": {
        "name": "💥 ضربه سنگین",
        "min": 12,
        "max": 22,
        "accuracy": 65,
        "xp": 10,
        "level": 3,
    },
    "knife": {
        "name": "🔪 چاقو",
        "min": 16,
        "max": 28,
        "accuracy": 70,
        "xp": 14,
        "level": 5,
    },
}

INJURY_TYPES: Dict[str, dict] = {
    "bruise": {"name": "کبودی", "severity": 1, "cost": 8_000, "heal_sec": 60},
    "wound": {"name": "زخم", "severity": 2, "cost": 25_000, "heal_sec": 180},
    "bleeding": {"name": "خونریزی", "severity": 3, "cost": 55_000, "heal_sec": 300},
    "dislocation": {"name": "دررفتگی", "severity": 4, "cost": 95_000, "heal_sec": 480},
    "fracture": {"name": "شکستگی", "severity": 5, "cost": 180_000, "heal_sec": 900},
}
