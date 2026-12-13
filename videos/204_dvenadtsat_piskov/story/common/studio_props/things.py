"""Мелочи: замок, микрофон, дрель, лупа, очки кота.
Вынуто из сцен рилсов 122, 123, 131, 132, 135 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import things
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


_r135_INK2 = '#1d2448'

# ── из рилса 135 ──
def padlock(x, y, k, state='red', shake_=0.0, t=0.0, tag='', open_=0.0):
    """Огромный навесной замок: дужка, корпус, скважина, лампочка (red/green). open_ — дужка выскакивает."""
    j = shake_ * 10 * math.sin(t * 60)
    o = ''
    lift = 60 * open_
    o += line([(-70, -90 - lift), (-70, -170 - lift), (-40, -230 - lift), (40, -230 - lift), (70, -170 - lift), (70, -90 + 20 * (1 - open_) - lift * 0.3)], 30, '#8a8f99', taper=0, wmin=1, seed=7200)
    o += line([(-70, -90 - lift), (-70, -170 - lift), (-40, -230 - lift), (40, -230 - lift), (70, -170 - lift)], 10, '#c9ced6', taper=0, wmin=1, seed=7201)
    o += shape(lib.rrect(-120, -100, 120, 120, 26), '#e0a83a', blob(lib.rect_pts(50, -96, 116, 116), '#b8862a', 0.8) + blob(ellipse_pts(-60, -60, 30, 16, 10), '#ffe08a', 0.8), w=5.4, seed=7202)
    o += shape([(0, -10), (-14, 16), (-8, 64, 1), (8, 64, 1), (14, 16)], '#2a2230', '', w=3, seed=7203) + f'<circle cx="0" cy="-10" r="20" fill="#2a2230"/>'
    col = {'red': '#ff3b30', 'green': '#3fd26a'}.get(state, '#6b6f78')
    o += f'<circle cx="80" cy="-60" r="18" fill="{col}" stroke="#111" stroke-width="4"/>'
    if state in ('red', 'green'):
        o += f'<circle cx="80" cy="-60" r="40" fill="{col}" opacity=".25"/>'
    if tag:
        o += line([(-100, 90), (-150, 170)], 4, '#2a2230', seed=7204)
        o += shape([(-250, 170, 1), (-60, 170, 1), (-40, 210, 1), (-60, 250, 1), (-250, 250, 1)], '#fff6d0', text(tag, -150, 232, 56, fill=_r135_INK2, stroke='#fff6d0', sw=0.01), w=4, seed=7205)
    return tf(o, x + j, y, k, j * 0.4)

# ── из рилса 132 ──
def mic(x, y, k=1.0, rot=0.0):
    o = line([(0, 0), (0, 190)], 22, '#2a2c30', taper=0, wmin=1, seed=14500)
    o += shape(ellipse_pts(0, -26, 44, 50, 18), '#5a5f6e', ''.join((line([(-40, -26 + 14 * j), (40, -26 + 14 * j)], 2, '#3a3d46', taper=0, wmin=1, seed=14501 + j) for j in range(-3, 4))), w=4, seed=14502)
    o += shape(lib.rect_pts(-36, 36, 36, 96), '#d8352a', '', w=3.4, seed=14503)
    return tf(o, x, y, k, rot)

# ── из рилса 131 ──
def drill(x, y, k, rot=0.0, spin=0.0):
    o = shape(lib.rrect(-90, -40, 60, 40, 16), '#e2453a', '', w=4, seed=8600)
    o += shape([(-40, 30, 1), (0, 30, 1), (10, 140, 1), (-50, 140, 1)], '#2a2d36', '', w=4, seed=8601)
    o += shape(lib.rect_pts(60, -12, 110, 12), '#9aa0aa', '', w=3, seed=8602)
    o += line([(110, 0), (170, 0)], 8, '#5a5f6e', taper=0, wmin=1, seed=8603)
    o += line([(120, -6 + 6 * math.sin(spin)), (160, 6 - 6 * math.sin(spin))], 3, '#ffffff', seed=8604)
    return tf(o, x, y, k, rot)

# ── из рилса 123 ──
def loupe(x, y, k, rot=0.0):
    o = line([(40, 40), (110, 110)], 22, '#7a5232', taper=0, wmin=1, seed=7040)
    o += f'<circle r="58" fill="#cfe8ff" fill-opacity=".55" stroke="#111" stroke-width="12"/><path d="M-30 -24 Q-14 -40 8 -40" stroke="#fff" stroke-width="8" fill="none"/>'
    return tf(o, x, y, k, rot)

# ── из рилса 122 ──
def cat_glasses(x, y, k):
    """Круглые очки на кота draw(x, y, k): глаза в (±44, −234)·k от точки лап."""
    hy = y - 234 * k
    o = ''
    for sx in (-1, 1):
        o += f'<circle cx="{x + sx * 46 * k:.1f}" cy="{hy:.1f}" r="{44 * k:.1f}" fill="#ffffff" fill-opacity=".18" stroke="#1a1a1a" stroke-width="{7 * k:.1f}"/>'
    o += line([(x - 6 * k, hy - 6 * k), (x + 6 * k, hy - 6 * k)], 6 * k, '#1a1a1a', taper=0, wmin=1, seed=3180)
    return o
