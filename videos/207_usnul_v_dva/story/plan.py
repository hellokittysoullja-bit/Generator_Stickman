"""План рилса 207 по голосу: python3 plan.py (studio/story_make.py зовёт сам) → shots.json и sound.json."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "common"))
import plan_studio  # noqa: E402

# (id, сцена, начало: индекс слова | секунды | None — петля после последнего слова, хлёст, что в кадре[, опции])
# опции: {"events": [("hit", слово), ("fly", секунды), …], "closeup": True, "group": "ext_a"}
P = [
    ("s01", "hook", 0.0, False, "ХУК с 0 с: …", {"events": [("hit", 0)]}),
    ("s02", "loop", None, True, "ПЕТЛЯ: кадр хука"),
]


def extra(W, WE, T, T1, end):
    # studio/must.py проверяет: title с кадра 0 (3+ слова — две строки через 
, кегль ≥ 103); фраза «Вот что я поменял»
    # → label «ВОТ ЧТО Я ПОМЕНЯЛ»; итог (reel.json result_screen) → label2 на фразе-итоге; призыв code → kot с t0 призыва.
    return {
        "title": {"text": "ХУК
НА ЭКРАНЕ", "t_in": 0.0, "t_out": T["s02"], "hits": [0], "why": "надпись хука с кадра 0"},
        # "label": {"text": "ВОТ ЧТО Я ПОМЕНЯЛ", "t_in": W(21), "t_out": W(57), "why": "фраза решения и решение"},
        # "label2": {"text": "8:00 И КОФЕ", "t_in": W(73), "t_out": T["s18"] - .12, "why": "итог"},
        # "kot": {"text": "КОТ", "t_in": T["s14"], "t_small": T["s15"], "t_out": W(70), "why": "кодовое слово"},
    }


def sfx(W, T):
    return []      # ручные звуки (главнее авто): ("level_up", "почему", {"word": 12})


if __name__ == "__main__":
    plan_studio.build(HERE, "207", P, extra, sfx)
