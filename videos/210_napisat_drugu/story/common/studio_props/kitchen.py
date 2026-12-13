"""Кухня: кружка-босс, гора посуды, холодильник.
Вынуто из сцен рилсов 117, 121, 134 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import kitchen
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


# ── из рилса 134 ──
def boss_mug(x, y, k, t, hp=1.0, angry=1.0, fall=0.0, clean=0.0, glow=0.0):
    """Кружка-босс (дно в (x, y)): грязная кружка с злыми глазами, над ней полоска здоровья; fall — падает набок; clean — чистая и довольная."""
    o = ''
    if glow > 0:
        o += PR.glow(0, -50, 140, glow, '#fff1b0')
    o += PR.mug(0, 0, 1.0, col='red', coffee=False)
    if clean < 1:
        for j in range(5):
            o += blob(ellipse_pts(-20 + 11 * j, -46 + 9 * (j % 3), 6, 5, 8), '#7a5a3a', 0.85 * (1 - clean))
        o += blob(ellipse_pts(0, -78, 26, 7, 12), '#6b4a2b', 0.9 * (1 - clean))
    for s_ in (-1, 1):
        o += shape(ellipse_pts(s_ * 12, -52, 8, 9, 10), '#ffffff', blob(ellipse_pts(s_ * 12 + 2, -50, 4, 5, 8), '#111'), w=2.2, seed=140 + s_)
        if angry > 0 and clean < 0.5:
            o += line([(s_ * 4, -62 + 4 * angry), (s_ * 22, -68 - 2 * angry)], 3, '#111', seed=142 + s_)
    if clean >= 0.5:
        o += line([(-10, -32), (0, -26), (10, -32)], 3, '#111', seed=145)
    else:
        o += line([(-10, -26), (0, -31), (10, -26)], 3, '#111', seed=146)
    body = tf(o, 0, 0, 1.0, 90 * ease_io(clamp(fall)))
    out = tf(body, x, y, k)
    if hp is not None:
        w_ = 50 * k
        out += f'<rect x="{x - w_:.1f}" y="{y - 86 * k - 40:.1f}" width="{2 * w_:.1f}" height="{12 * min(k, 3.2):.1f}" rx="{4 * min(k, 3.2):.1f}" fill="#3b0f0f" stroke="#111" stroke-width="{3 * k / 2:.1f}"/>'
        if hp > 0:
            out += f'<rect x="{x - w_:.1f}" y="{y - 86 * k - 40:.1f}" width="{2 * w_ * clamp(hp):.1f}" height="{12 * min(k, 3.2):.1f}" rx="{4 * min(k, 3.2):.1f}" fill="#e2453a"/>'
    return out

def _r117_eyes(x, y, k=1.0, look=(0, 0), sad=0.0):
    o = ''
    for s_ in (-1, 1):
        o += blob(ellipse_pts(x + s_ * 28 * k, y, 18 * k, 22 * k, 12), '#ffffff') + line(ellipse_pts(x + s_ * 28 * k, y, 18 * k, 22 * k, 12) + [ellipse_pts(x + s_ * 28 * k, y, 18 * k, 22 * k, 12)[0]], 3 * k, seed=3140)
        o += blob(ellipse_pts(x + s_ * 28 * k + 6 * look[0] * k, y + 6 * look[1] * k, 8 * k, 10 * k, 10), '#111')
    if sad > 0:
        o += line([(x - 50 * k, y - 30 * k), (x - 12 * k, y - 40 * k)], 4 * k, seed=3141) + line([(x + 12 * k, y - 40 * k), (x + 50 * k, y - 30 * k)], 4 * k, seed=3142)
    return o

# ── из рилса 117 ──
def dish_pile(x, y, k=1.0, n=9, t=0.0, face=True, flies=True):
    """Гора посуды (x, y — низ): тарелки, кружки; глаза на верхней тарелке; мухи."""
    o = []
    for j in range(n):
        yy = y - 26 * j
        dx = 18 * math.sin(j * 1.7)
        o.append(shape(ellipse_pts(x + dx, yy, 130 - 4 * (j % 3), 22, 22), '#ffffff', blob(ellipse_pts(x + dx, yy, 100, 12, 18), '#dbe8f3'), w=3.6, seed=3150 + j))
        if j % 3 == 1:
            o.append(PR.mug(x + dx + 90, yy - 10, 0.45, col='red' if j % 2 else 'white', seed=j))
    top = y - 26 * n
    if face:
        o.append(_r117_eyes(x, top - 10, 1.0, look=(0.2, 0), sad=1.0))
    if flies:
        for j in range(3):
            a = t * 4 + j * 2.1
            o.append(blob(ellipse_pts(x + 140 * math.cos(a), top - 80 + 40 * math.sin(a * 1.3), 8, 6, 8), '#111'))
    return tf(''.join(o), x * (1 - k), y * (1 - k), k)

# ── из рилса 121 ──
def fridge(x, y, k=1.0, op=1.0, dashed=False):
    """Холодильник, дно по центру, высота 900·k. dashed — только пунктирный контур (от него ничего не осталось)."""
    if dashed:
        d = f'M-200 0 L-200 -880 Q-200 -900 -180 -900 L180 -900 Q200 -900 200 -880 L200 0 M-200 -560 L200 -560'
        return tf(f'<path d="{d}" fill="none" stroke="#6b6f7a" stroke-width="9" stroke-dasharray="34 22" stroke-linecap="round" opacity="{op:.3f}"/>', x, y, k)
    o = shape(lib.rrect(-200, -900, 200, -10, 26), '#f2f4f7', blob(lib.rect_pts(110, -900, 200, 0), '#d7dbe2', 0.8), w=5, seed=4310)
    o += line([(-200, -560), (200, -560)], 5, seed=4311)
    for y0, y1 in ((-820, -640), (-500, -300)):
        o += shape(lib.rrect(150, y0, 172, y1, 10), '#b9bec8', '', w=3, seed=4312 + int(y0))
    o += shape(lib.rect_pts(-160, -14, 160, 4), '#9aa0aa', '', w=3, seed=4315)
    o += PR.sticky(-80, -760, 1.0, rot=-6, seed=3)
    return f'<g opacity="{op:.3f}">{tf(o, x, y, k)}</g>'
