"""Таймеры и секундомеры (число — только из текста фразы!).
Вынуто из сцен рилсов 117, 120, 133 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import timer
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


_r133_INK2 = '#1d2448'

# ── из рилса 133 ──
def timer_face(x, y, k, left, pulse=0.0):
    m, s_ = (int(left // 60), int(left % 60))
    o = shape(ellipse_pts(0, 0, 120, 120, 30), '#ffffff', text(f'{m}:{s_:02d}', 0, 26, 76, fill=_r133_INK2, stroke='#ffffff', sw=4), w=5.4, seed=9000)
    o += shape(lib.rrect(-20, -150, 20, -118, 6), '#e2453a', '', w=3.4, seed=9001)
    return tf(o, x, y, k * (1 + 0.2 * pulse))

# ── из рилса 117 ──
def timer_label(x, y, k, left, label='СЕЙЧАС'):
    m, s = (int(left // 60), int(left % 60))
    o = shape(ellipse_pts(0, 0, 220, 220, 40), '#ffffff', '', w=6, seed=3250)
    u = 1 - left / 120
    if u > 0:
        pts = [(0, 0)] + [(200 * math.sin(2 * math.pi * u * q / 30), -200 * math.cos(2 * math.pi * u * q / 30)) for q in range(31)]
        o += blob(pts, '#9fe0a4')
    o += text(f'{m}:{s:02d}', 0, 40, 130, fill='#1d2448', stroke='#ffffff', sw=8)
    o += text(label, 0, 330, 90, fill='#3fb26a', stroke='#111', sw=8)
    return tf(o, x, y, k)

# ── из рилса 120 ──
def timer_badge(x, y, k, secs, t, ring=0.0):
    m, s = (int(secs // 60), int(secs % 60))
    o = shape(lib.rrect(-170, -80, 170, 80, 40), '#1d2448', '', w=5, seed=6000)
    o += text(f'{m}:{s:02d}', 0, 32, 96, fill='#7bd65a' if secs < 120 else '#FFD23F', stroke='#111', sw=4)
    return tf(o, x, y, k * (1 + 0.12 * ring))
