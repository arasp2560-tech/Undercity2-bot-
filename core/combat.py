# core/combat.py (موقت)
BODY_PARTS = {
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
