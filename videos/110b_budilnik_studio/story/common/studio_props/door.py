"""Дверь.
Вынуто из сцен рилсов 118 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import door
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


# ── из рилса 118 ──
def door_ajar(x, y, u):
    o = shape(lib.rect_pts(x - 160, y - 520, x + 160, y), '#3a2f2a', '', w=5, seed=4130)
    o += f'<g transform="translate({x - 160} 0) scale({max(0.05, 1 - u):.3f} 1) translate({-(x - 160)} 0)">' + shape(lib.rect_pts(x - 160, y - 520, x + 160, y), '#c99a6b', shape(ellipse_pts(x + 110, y - 260, 14, 14, 10), '#6b432b', '', w=3, seed=4131), w=5, seed=4132) + '</g>'
    return o
