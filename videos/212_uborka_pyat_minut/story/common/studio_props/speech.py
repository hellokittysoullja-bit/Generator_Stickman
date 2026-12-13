"""Пузырь речи с настоящими словами (правило «не повторять» 10).
Вынуто из сцен рилсов 135 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import speech
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


_r135_INK2 = '#1d2448'

# ── из рилса 135 ──
def bubble(x, y, w, h, u, words_, tail=(-60, 70), size=60):
    if u <= 0.02:
        return ''
    o = PR.speech_bubble(x, y, w, h, u, seed=5, tail=tail)
    if u > 0.8:
        ls = words_.split('\n')
        for j, ln in enumerate(ls):
            o += plain(ln, x, y + 20 + (j - (len(ls) - 1) / 2) * size * 1.1, size, fill=_r135_INK2, anchor='middle')
    return o
