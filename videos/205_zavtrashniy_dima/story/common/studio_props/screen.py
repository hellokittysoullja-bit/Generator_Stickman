"""Ноутбук, монитор, браузер, письмо на экране.
Вынуто из сцен рилсов 116, 124 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import screen
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


_r124_SCR = '#eef3fa'

# ── из рилса 124 ──
def laptop_front(x, y, k, inner, glow=0.0):
    """Ноутбук анфас (низ корпуса (x, y)): экран 640×400 с содержимым inner (центр экрана 0,0)."""
    o = shape([(-380, -6, 1), (380, -6, 1), (400, 26, 1), (-400, 26, 1)], '#9aa0aa', '', w=4, seed=4500)
    o += shape(lib.rrect(-340, -470, 340, -6, 22), '#2a2d36', '', w=5, seed=4501)
    scr = rect(-310, -200, 310, 200, _r124_SCR) + inner
    o += tf(f'<g clip-path="inset(0)">{scr}</g>', 0, -238)
    if glow > 0:
        o += PR.glow(0, -238, 400, 0.3 * glow, '#cfe3ff')
    return tf(o, x, y, k)

# ── из рилса 124 ──
def mail_ui(inner, title='Письмо'):
    o = rect(-310, -200, 310, -130, '#5b8fd0') + text(title, -280, -150, 40, fill='#ffffff', stroke='#5b8fd0', sw=0.01, anchor='start')
    return o + inner

# ── из рилса 124 ──
def envelope(x, y, k, open_u=0.0, dot=1.0, rot=0.0):
    """Конверт письма на экране: красная точка «непрочитано»; open_u — клапан откидывается, лист выезжает."""
    o = ''
    ou = clamp(open_u)
    if ou > 0:
        o += shape(lib.rect_pts(-120, -60 - 120 * ou, 120, 60), '#ffffff', ''.join((line([(-90, -30 - 120 * ou + 26 * j), (90 - 40 * (j % 2), -30 - 120 * ou + 26 * j)], 4, '#b9b2a2', seed=4400 + j) for j in range(3))), w=3, seed=4410)
    o += shape(lib.rect_pts(-150, -90, 150, 90), '#f3d9a4', '', w=4, seed=4420)
    o += line([(-150, 90), (0, -4), (150, 90)], 3, '#b8925a', taper=0, wmin=1, seed=4421)
    fy = -90 + 180 * (1 - 2 * ou) * 0.5 + 90 * (1 - 2 * ou) * 0
    o += shape([(-150, -90, 1), (0, -90 + 100 * (1 - 2 * ou), 1), (150, -90, 1)], '#e8c787', '', w=4, seed=4422)
    del fy
    if dot > 0:
        o += shape(ellipse_pts(150, -90, 26 * dot, 26 * dot, 14), RED, '', w=3, seed=4430)
    return tf(o, x, y, k, rot)

# ── из рилса 116 ──
def monitor(x, y, k, inner):
    """Монитор на столе: (x, y) — низ подставки."""
    o = shape(lib.rect_pts(-30, -120, 30, 0), '#5a5f6e', '', w=4, seed=2400)
    o += shape(lib.rrect(-120, -20, 120, 6, 6), '#5a5f6e', '', w=4, seed=2401)
    o += shape(lib.rrect(-330, -560, 330, -120, 20), '#2a2d36', '', w=5, seed=2402)
    o += tf(inner, 0, -340, 0.66)
    return tf(o, x, y, k)

_r116_TAB_COLS = ['#e2453a', '#3fb26a', '#FFD23F', '#9a6fd1', '#2f8fe0', '#ff8a1f', '#d26fa8', '#5a5f6e']

# ── из рилса 116 ──
def browser(n, w=900.0, h=1000.0, progress=None, page='doc', title='Отчёт', plus_x=False, active=0):
    """Окно браузера (центр 0,0): n вкладок в полосе сверху, страница — документ."""
    o = [blob(lib.rect_pts(-w / 2 + 14, -h / 2 + 18, w / 2 + 14, h / 2 + 18), '#000000', 0.18)]
    inner = rect(-w / 2, -h / 2, w / 2, -h / 2 + 140, '#dfe3ea')
    n = max(1, n)
    tw = min(260.0, (w - 120) / n)
    for j in range(n):
        x0 = -w / 2 + 20 + tw * j
        on = j == active
        inner += shape(lib.rrect(x0, -h / 2 + 30, x0 + tw - 4, -h / 2 + 90, min(14, tw / 3)), '#ffffff' if on else '#eef0f4', '', w=2.6, seed=2300 + j % 40)
        inner += blob(ellipse_pts(x0 + min(26, tw * 0.4), -h / 2 + 60, min(11, tw * 0.25), min(11, tw * 0.25), 10), _r116_TAB_COLS[j % 8])
        if tw > 120:
            inner += plain(title if j == 0 else ['Видео', 'Магазин', 'Новости', 'Мемы'][j % 4], x0 + 48, -h / 2 + 74, 34, fill='#1d2448')
    px = -w / 2 + 20 + tw * n + 24
    inner += text('+', min(px, w / 2 - 40), -h / 2 + 80, 60, fill='#5a5f6e', stroke='#5a5f6e', sw=0.01)
    if plus_x:
        inner += PR.cross_stroke((px - 30, -h / 2 + 30), (px + 30, -h / 2 + 90), (px + 30, -h / 2 + 30), (px - 30, -h / 2 + 90), u=1.0, w=14, seed=2)
    inner += rect(-w / 2, -h / 2 + 100, w / 2, -h / 2 + 140, '#ffffff')
    inner += shape(lib.rrect(-w / 2 + 30, -h / 2 + 104, w / 2 - 30, -h / 2 + 136, 16), '#eef0f4', '', w=2, seed=2350)
    if page == 'doc':
        inner += plain(title, -w / 2 + 80, -h / 2 + 240, 64, fill='#1d2448')
        for j in range(8):
            inner += line([(-w / 2 + 80, -h / 2 + 320 + 70 * j), (w / 2 - 100 - 80 * (j % 3), -h / 2 + 320 + 70 * j)], 6, '#c9cdd5', taper=0.1, wmin=0.8, seed=2360 + j)
        if progress is not None:
            inner += shape(lib.rrect(-w / 2 + 80, h / 2 - 140, w / 2 - 80, h / 2 - 90, 25), '#eef0f4', '', w=3, seed=2370)
            inner += rect(-w / 2 + 86, h / 2 - 134, -w / 2 + 86 + (w - 172) * progress, h / 2 - 96, '#3fb26a')
            inner += text(f'{int(round(progress * 100))}%', 0, h / 2 - 160, 60, fill='#1d2448', stroke='#ffffff', sw=6)
    o.append(shape(lib.rrect(-w / 2, -h / 2, w / 2, h / 2, 26), '#ffffff', inner, w=5, seed=2380))
    return ''.join(o)
