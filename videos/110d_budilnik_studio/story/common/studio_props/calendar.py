"""Календари: месяц, листок, отрывной.
Вынуто из сцен рилсов 120, 121, 123, 124 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import calendar
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


_r124_INK2 = '#1d2448'

# ── из рилса 124 ──
def cal30(x, y, k=1.0, circle=0.0, paw=0.0, crossed=0, mark2=0.0, glow=0.0, rot=0.0):
    """Настенный календарь 30 дней (центр). circle — красный круг вокруг «1» рисуется; paw — отпечаток лапы на «1»;
    crossed — сколько первых клеток зачёркнуто; mark2 — «?» над клеткой «2»."""
    Wc, Hc = (760.0, 760.0)
    cw, ch = (Wc / 6, (Hc - 170) / 5)
    o = blob(lib.rect_pts(-Wc / 2 + 16, -Hc / 2 + 20, Wc / 2 + 16, Hc / 2 + 20), '#000000', 0.18)
    inner = blob(lib.rect_pts(-Wc / 2, -Hc / 2, Wc / 2, -Hc / 2 + 150), '#c8553d')
    inner += text('30 ДНЕЙ', 0, -Hc / 2 + 108, 92, fill='#ffffff', stroke='#7a2a1e', sw=6)
    if glow > 0:
        inner += blob(lib.rect_pts(-Wc / 2 + 4, -Hc / 2 + 154, -Wc / 2 + cw, -Hc / 2 + 154 + ch), '#fff1b0', glow)
    for i in range(30):
        cx_ = -Wc / 2 + cw * (i % 6) + cw / 2
        cy_ = -Hc / 2 + 170 + ch * (i // 6) + ch / 2
        inner += line([(cx_ - cw / 2, cy_ + ch / 2), (cx_ + cw / 2, cy_ + ch / 2)], 2, '#d6cbb4', taper=0, wmin=1, seed=4000 + i)
        inner += text(str(i + 1), cx_, cy_ + 20, 54 if i else 66, fill=_r124_INK2 if i else RED, stroke='#ffffff', sw=0.01)
        if i < crossed:
            inner += PR.cross_stroke((cx_ - 40, cy_ - 36), (cx_ + 40, cy_ + 36), (cx_ + 40, cy_ - 36), (cx_ - 40, cy_ + 36), u=1.0, w=10, seed=i)
    for j in range(1, 6):
        x_ = -Wc / 2 + cw * j
        inner += line([(x_, -Hc / 2 + 160), (x_, Hc / 2 - 10)], 2, '#d6cbb4', taper=0, wmin=1, seed=4100 + j)
    c1 = (-Wc / 2 + cw / 2, -Hc / 2 + 170 + ch / 2)
    if circle > 0:
        n = max(2, int(40 * clamp(circle)))
        pts = [(c1[0] + 56 * math.cos(-1.7 + 6.6 * q / 39), c1[1] + 50 * math.sin(-1.7 + 6.6 * q / 39)) for q in range(n)]
        inner += line(pts, 9, RED, taper=0.2, wmin=0.6, seed=4200)
    if paw > 0:
        s = 1 + 0.6 * (1 - ease_out(clamp(paw)))
        pr = blob(ellipse_pts(0, 8, 20, 17, 12), '#e8823a') + ''.join((blob(ellipse_pts(dx, -20 - (6 if abs(dx) < 15 else 0), 8, 9, 10), '#e8823a') for dx in (-22, -8, 8, 22)))
        inner += f'<g opacity="{min(1.0, paw * 3):.2f}" transform="translate({c1[0] + 26:.1f} {c1[1] - 10:.1f}) scale({s:.3f})">{pr}</g>'
    if mark2 > 0:
        c2 = (c1[0] + cw, c1[1])
        inner += blob(lib.rect_pts(c2[0] - cw / 2 + 4, c2[1] - ch / 2 + 4, c2[0] + cw / 2 - 4, c2[1] + ch / 2 - 4), '#ffe08a', 0.9 * clamp(mark2))
        inner += tf(text('?', 0, 40, 120, fill=RED, stroke='#ffffff', sw=8), c2[0], c2[1] - 10, pop(mark2, 0, 1.0) if mark2 < 1 else 1.0)
    o += shape(lib.rect_pts(-Wc / 2, -Hc / 2, Wc / 2, Hc / 2), '#fbf6ea', inner, w=5, seed=4300)
    for j in range(6):
        o += shape(ellipse_pts(-Wc / 2 + 70 + 124 * j, -Hc / 2 - 4, 12, 20, 10), '#5a5f6e', '', w=3, seed=4310 + j)
    return tf(o, x, y, k, rot)

# ── из рилса 123 ──
def big_cal(x, y, k, label, num, flip=0.0, seed=0):
    o = shape(lib.rect_pts(-230, -280, 230, 280), '#fbf8f1', blob(lib.rect_pts(-230, -280, 230, -150), '#c8553d'), w=5, seed=7600 + seed)
    o += text(label, 0, -185, 96, fill='#ffffff', stroke='#7a2a1e', sw=6)
    o += text(num, 0, 130, 220, fill='#1d2448', stroke='#ffffff', sw=4)
    return f'<g opacity="{1 - flip:.3f}">{tf(o, x, y - 500 * flip * flip, k, -25 * flip)}</g>'

# ── из рилса 123 ──
def mini_cal(x, y, k, rot=0.0):
    o = shape(lib.rect_pts(-90, -100, 90, 100), '#fbf8f1', blob(lib.rect_pts(-90, -100, 90, -40), '#c8553d'), w=5, seed=7020)
    o += text('ПН', 0, -55, 46, fill='#ffffff', stroke='#7a2a1e', sw=4)
    o += text('9:00', 0, 50, 62, fill='#1d2448', stroke='#fbf8f1', sw=2)
    return tf(o, x, y, k, rot)

# ── из рилса 121 ──
def cal_leaf(label, sub, x, y, k, rot=0.0):
    o = shape(lib.rect_pts(-130, -160, 130, 160), '#fbf8f1', blob(lib.rect_pts(-130, -160, 130, -70), '#c8553d'), w=4, seed=4600 + len(label))
    o += text(label, 0, -92, 70, fill='#ffffff', stroke='#7a2a1e', sw=5)
    o += text(sub, 0, 80, 130, fill='#1d2448', stroke='#fbf8f1', sw=2)
    return tf(o, x, y, k, rot)

# ── из рилса 120 ──
def wall_cal(x, y, k, year, t, circ=0.0, cross=0.0, seed=0):
    """Настенный лист месяца с годом сверху; «ПН» в первой колонке обведён / перечёркнут."""
    o = shape(lib.rect_pts(-200, -240, 200, 240), '#fbf8f1', blob(lib.rect_pts(-200, -240, 200, -130), '#c8553d'), w=4, seed=5900 + seed)
    o += text(year, 0, -165, 68, fill='#ffffff', stroke='#7a2a1e', sw=5)
    for i, d in enumerate(('ПН', 'ВТ', 'СР', 'ЧТ')):
        o += plain(d, -170 + 90 * i, -80, 34, fill='#1d2448' if i else '#e2453a')
    for r_ in range(4):
        for c in range(4):
            o += rect(-170 + 90 * c, -50 + 70 * r_, -110 + 90 * c, 0 + 70 * r_, '#e3d6bb', 0.8)
    if circ > 0:
        pts = [(-150 + 50 * math.cos(2 * math.pi * q * circ * 1.1), -92 + 34 * math.sin(2 * math.pi * q * circ * 1.1)) for q in [i / 40 for i in range(41)]]
        o += line(pts, 7, '#e2453a', taper=0.1, wmin=0.6, seed=5950 + seed)
    if cross > 0:
        o += PR.cross_stroke((-200, -120), (60, -60), (60, -120), (-200, -60), u=cross, w=14, seed=5960 + seed)
    return tf(o, x, y, k)
