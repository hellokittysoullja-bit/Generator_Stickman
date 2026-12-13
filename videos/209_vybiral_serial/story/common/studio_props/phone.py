"""Телефоны с содержимым экрана.
Вынуто из сцен рилсов 115, 122 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import phone
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


# ── из рилса 115 ──
def phone(x, y, k, inner, bg='#fbf8f1'):
    o = shape(lib.rrect(-220, -400, 220, 400, 50), '#2a2d36', '', w=5, seed=2000)
    o += shape(lib.rrect(-196, -370, 196, 370, 32), bg, inner, w=3, seed=2001)
    return tf(o, x, y, k)

# ── из рилса 122 ──
def phone_big(x, y, k, inner):
    o = shape(lib.rrect(-260, -470, 260, 470, 60), '#2a2d36', '', w=6, seed=3700)
    o += shape(lib.rrect(-230, -430, 230, 430, 34), '#e9eef5', inner, w=3, seed=3701)
    return tf(o, x, y, k)
