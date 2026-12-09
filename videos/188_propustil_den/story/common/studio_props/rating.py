"""Звёзды и карточка отзыва.
Вынуто из сцен рилсов 131 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import rating
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


_r131_GOLD, _r131_GREY = ('#f6b81f', '#d4d8de')

def _r131_star5(x, y, r, col, u=1.0, seed=0):
    if u <= 0.01:
        return ''
    s = lib.back_out(clamp(u), 2.6) if u < 1 else 1.0
    pts = [(r * (1 if i % 2 == 0 else 0.45) * math.cos(math.radians(-90 + 36 * i)), r * (1 if i % 2 == 0 else 0.45) * math.sin(math.radians(-90 + 36 * i)), 1) for i in range(10)]
    return tf(shape(pts, col, '', w=4, seed=8000 + seed), x, y, s)

# ── из рилса 131 ──
def stars(x, y, r, n_on, u_list=None, gap=None):
    """Ряд из 5 звёзд с центром (x, y): первые n_on — золотые (u_list — проявление каждой), остальные серые."""
    gap = gap or r * 2.3
    o = ''
    for i in range(5):
        on = i < n_on
        u = 1.0 if u_list is None else u_list[i] if i < len(u_list) else 1.0
        o += _r131_star5(x + (i - 2) * gap, y, r, _r131_GREY, 1.0, seed=i)
        if on:
            o += _r131_star5(x + (i - 2) * gap, y, r, _r131_GOLD, u, seed=10 + i)
    return o

_r131_INK2 = '#1d2448'

def _r131_stars(x, y, r, n_on, u_list=None, gap=None):
    """Ряд из 5 звёзд с центром (x, y): первые n_on — золотые (u_list — проявление каждой), остальные серые."""
    gap = gap or r * 2.3
    o = ''
    for i in range(5):
        on = i < n_on
        u = 1.0 if u_list is None else u_list[i] if i < len(u_list) else 1.0
        o += _r131_star5(x + (i - 2) * gap, y, r, _r131_GREY, 1.0, seed=i)
        if on:
            o += _r131_star5(x + (i - 2) * gap, y, r, _r131_GOLD, u, seed=10 + i)
    return o

def _r131_avatar(x, y, r, t=0.0, expr='calm'):
    o = shape(ellipse_pts(0, 0, r, r, 24), '#ffe3ea', '', w=4, seed=8100)
    c = lib.clip_rect(-r, -r, 2 * r, 2 * r, r)
    o += f'<g clip-path="url(#{c})">' + PR.brain_kid(0, r * 1.2, r / 150, expr, 0, t, seed=1) + '</g>'
    o += line(ellipse_pts(0, 0, r, r, 24) + [ellipse_pts(0, 0, r, r, 24)[0]], 5, '#111', taper=0, wmin=1, seed=8101)
    return tf(o, x, y)

# ── из рилса 131 ──
def review(x, y, k, n_on, lines, t=0.0, u=1.0, star_u=None, expr='calm', line_u=None, ticks=None):
    """Карточка отзыва 860×(220+70·строк) (центр): аватар-мозг, звёзды, текст отзыва."""
    if u <= 0.01:
        return ''
    s = lib.back_out(clamp(u), 2.0) if u < 1 else 1.0
    h = 200 + 74 * len(lines)
    o = blob(lib.rrect(-430 + 14, -h / 2 + 18, 430 + 14, h / 2 + 18, 40), '#000000', 0.18)
    o += shape(lib.rrect(-430, -h / 2, 430, h / 2, 40), '#ffffff', '', w=6, seed=8200)
    o += _r131_avatar(-330, -h / 2 + 100, 64, t, expr)
    o += _r131_stars(-20, -h / 2 + 100, 40, n_on, star_u)
    for j, ln in enumerate(lines):
        lu = 1.0 if line_u is None else line_u[j]
        if lu <= 0:
            continue
        c = lib.clip_rect(-400, -h / 2 + 170 + 74 * j, 800 * clamp(lu) + 10, 80)
        o += f'<g clip-path="url(#{c})">' + plain(ln, -380, -h / 2 + 230 + 74 * j, 56, fill=_r131_INK2) + '</g>'
        if ticks and ticks[j] > 0:
            o += PR.check_mark(330, -h / 2 + 210 + 74 * j, 0.8, ticks[j], col=GREEN, w=10)
    return tf(o, x, y, k * s)
