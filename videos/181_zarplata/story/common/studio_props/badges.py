"""Таблички, значки, штампы, кубок, батарейка, подарок, конфетти.
Вынуто из сцен рилсов 112, 120, 125, 133, 135 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import badges
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


# ── из рилса 135 ──
def plaque(n, x, y, u):
    if u <= 0.01:
        return ''
    s = lib.back_out(clamp(u), 2.4) if u < 1 else 1.0
    o = shape(lib.rrect(-130, -110, 130, 110, 20), '#fff6d0', text(str(n), 0, 60, 170, fill='#e2453a', stroke='#7a1a14', sw=6), w=5, seed=7500)
    return tf(o, x, y, s, -5)

_r133_BLUE_D, _r133_BLUE_L, _r133_GRID = ('#23407a', '#4f78b8', '#cfdcef')

# ── из рилса 133 ──
def number_badge(n, x, y, u=1.0, r=78.0):
    if u <= 0.01:
        return ''
    s = lib.back_out(clamp(u), 2.4) if u < 1 else 1.0
    o = shape(ellipse_pts(0, 0, r, r, 30), _r133_BLUE_D, blob(ellipse_pts(-r * 0.25, -r * 0.3, r * 0.55, r * 0.4, 16), '#3a5c9c', 0.7), w=5, seed=8200)
    o += f'<circle cx="0" cy="0" r="{r - 12:.1f}" fill="none" stroke="#ffffff" stroke-width="4" opacity=".8"/>'
    o += text(str(n), 0, r * 0.42, r * 1.25, fill='#ffffff', stroke=_r133_BLUE_D, sw=0.01)
    return tf(o, x, y, s, -6 + 6 * clamp(u))

# ── из рилса 112 ──
def stamp_word(x, y, k, u, word='СДАН', rot=-14.0):
    """Красный штамп: u — шлепок (масштаб с перелётом)."""
    if u <= 0:
        return ''
    s = 1.0 + 1.4 * (1 - ease_out(clamp(u / 0.6))) if u < 0.6 else 1.0
    op = clamp(u / 0.15)
    body = f'<rect x="-150" y="-62" width="300" height="124" rx="14" fill="none" stroke="#d8352a" stroke-width="12"/>' + text(word, 0, 34, 92, fill='#d8352a', stroke='#d8352a', sw=0.01)
    return f'<g opacity="{op * 0.92:.3f}" transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({k * s:.4f})">{body}</g>'

_r125_LIME = '#7bd65a'

# ── из рилса 125 ──
def check_stamp(x, y, u, t):
    """Отметка: лаймовый круг маркера и галочка; u — проявление (0…1)."""
    if u <= 0:
        return ''
    s = lib.back_out(clamp(u / 0.6), 2.4) if u < 0.6 else 1.0
    o = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{118 * s:.1f}" fill="{_r125_LIME}" opacity=".35"/>'
    o += PR.check_mark(x + 70, y + 80, 2.2, ramp(u, 0.3, 0.5), w=8)
    return o

# ── из рилса 133 ──
def trophy(x, y, k, u=1.0):
    if u <= 0.01:
        return ''
    s = lib.back_out(clamp(u), 2.2) if u < 1 else 1.0
    o = shape([(-80, -170, 1), (80, -170, 1), (70, -90), (30, -40), (-30, -40), (-70, -90)], '#f2c14e', blob([(-60, -160), (-20, -160), (-30, -60), (-50, -90)], '#fff1b0', 0.7), w=4.6, seed=8950)
    for sx in (-1, 1):
        o += line([(sx * 76, -150), (sx * 118, -140), (sx * 104, -96), (sx * 60, -86)], 9, '#c8952a', taper=0, wmin=1, seed=8951 + sx)
    o += shape(lib.rect_pts(-16, -44, 16, 0), '#e0a83a', '', w=3.6, seed=8953)
    o += shape(lib.rrect(-60, 0, 60, 34, 6), '#8a6038', '', w=3.6, seed=8954)
    return tf(o, x, y, k * s)

# ── из рилса 133 ──
def battery(x, y, k, level, col=None):
    """Батарейка горизонтально (центр x, y): корпус 300×150, ячейки по уровню."""
    col = col or ('#3fb26a' if level > 0.5 else '#f2b04a' if level > 0.2 else '#e2453a')
    o = shape(lib.rrect(-150, -75, 150, 75, 18), '#ffffff', '', w=5.4, seed=8700)
    o += shape(lib.rrect(150, -30, 178, 30, 6), '#ffffff', '', w=4, seed=8701)
    w_ = 268 * clamp(level)
    if w_ > 2:
        o += shape(lib.rrect(-134, -59, -134 + w_, 59, 10), col, blob(lib.rect_pts(-130, -55, -134 + w_ - 4, -30), '#ffffff', 0.35), w=2.6, seed=8702)
    return tf(o, x, y, k)

# ── из рилса 120 ──
def gift(x, y, k=1.0, lid=0.0, label='2 МИНУТЫ', col='#e2453a', sq=0.0):
    """Коробка-подарок (дно по центру) с бантом и надписью; lid 0…1 — крышка слетает вверх-вбок."""
    sx, sy = (1 + 0.12 * sq, 1 - 0.12 * sq)
    o = shape(lib.rect_pts(-180, -260, 180, 0), col, rect(-30, -260, 30, 0, '#ffd23f') + text(label, 0, -100, 64 if len(label) < 9 else 52, fill='#ffffff', stroke='#111', sw=8), w=5, seed=5500)
    lu = clamp(lid)
    lidg = shape(lib.rect_pts(-200, -320, 200, -250), lib.mul(col, (0.85, 0.85, 0.85)), rect(-34, -320, 34, -250, '#ffd23f'), w=5, seed=5501)
    lidg += f'<path d="M0 -320 C-90 -420 -150 -330 0 -320 C150 -330 90 -420 0 -320 Z" fill="#ffd23f" stroke="#111" stroke-width="5"/>'
    o += f'<g transform="translate({220 * lu:.1f} {-380 * lu + 300 * lu * lu:.1f}) rotate({60 * lu:.1f} 0 -290)">{lidg}</g>'
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({k * sx:.4f} {k * sy:.4f})">{o}</g>'

# ── из рилса 120 ──
def confetti(t, t0, n=22, cx=540, y0=400, spread=1000):
    if t < t0:
        return ''
    u = t - t0
    o = []
    cols = ['#e2453a', '#ffd23f', '#3fb26a', '#2f8fe0', '#ff5a8a']
    for i in range(n):
        x = cx + spread * (i * 0.618 % 1 - 0.5) + 40 * math.sin(u * 3 + i)
        y = y0 - 300 + 700 * u + 200 * (i * 0.37 % 1) - 400 * (i * 0.21 % 1)
        o.append(f'<rect x="-10" y="-6" width="20" height="12" fill="{cols[i % 5]}" transform="translate({x:.1f} {y:.1f}) rotate({(u * 400 + i * 47) % 360:.1f})"/>')
    return f'''<g opacity="{1 - ramp(t, t0 + 1.2, 0.4):.3f}">{''.join(o)}</g>'''
