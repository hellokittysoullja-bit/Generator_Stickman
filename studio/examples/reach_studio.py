"""Студия: РУКИ РАБОТАЮТ С ПРЕДМЕТАМИ — три плана на ките студии (h4, pose, layout, fx), проверены рендером кадра.
Положи в ext_a/scenes.py своего рилса и поменяй время на свои слова. Правило: предмет двигает рука, а не он сам —
штора едет, потому что её тянет кисть (цель руки = край шторы); кнопку жмёт палец (цель руки = кнопка, нажатие = bump);
кружка — в точке ладони f["hold"]."""
import math  # noqa: F401

from h4 import *  # noqa: F401,F403
from h4 import PR, lib  # noqa: F401
from engine import fx, layout, pose


def curtain(x0, y0, x1, y1, col="#d86a4a", seed=0):
    """Штора-полотнище со складками: прямоугольник x0…x1, низ y1."""
    inner = "".join(line([(x0 + (x1 - x0) * q, y0 + 10), (x0 + (x1 - x0) * q + 6, y1 - 10)], 3, lib.mul(col, (.78, .78, .78)),
                         seed=seed + i) for i, q in enumerate((.3, .6, .85)))
    return shape(lib.rect_pts(x0, y0, x1, y1), col, inner, w=4, seed=seed + 9)


def frame_curtains(t, a, b, w_open):
    """«Шторы открыты с вечера»: Дима тянет правую штору, кисть держит её край, штора едет за рукой."""
    o = [plain_room(t, wall="#5b5f8a")]
    WX, WY, WW, WH = 620, 1060, 420, 560                       # окно: центр дна рамы, ширина, высота
    o.append(PR.window(WX, WY, WW, WH, mode="evening", t=t, curtain=False))
    u = ease_io(ramp(t, w_open - .2, .7))                      # 0 — закрыта, 1 — отдёрнута
    edge = WX + 10 + (WW / 2 - 40) * u                          # край правой шторы, его держит рука (ход ≤ длины руки)
    o.append(curtain(WX - WW / 2 - 40, WY - WH - 20, WX - 10, WY + 20, seed=10))        # левая (не двигается)
    o.append(curtain(edge, WY - WH - 20, edge + 240 - 40 * u, WY + 20, seed=20))         # правая едет за рукой
    f = pose.reach(lambda arms: stand(330 + 60 * u, t, "calm82", "d82_rest", k=.85, arms=arms), n=(edge + 14, WY - WH * .55))
    o.append(f["svg"])
    layout.prop("окно со шторой", (WX - WW / 2 - 40, WY - WH - 20, edge + 260, WY + 20))
    return view("".join(o), 520, 1040, 1.02 + .04 * ease_io(ramp(t, a, b - a)), 0, t=t)


def frame_press(t, a, b, w_press):
    """«Чтобы выключить, приходится встать»: палец жмёт кнопку будильника на табурете; кнопка проседает на нажатии."""
    import alarm as AL
    o = [plain_room(t)]
    o.append(PR.stool(720, RFL - 300 * 1.1, 1.1))
    hit = bump(t, w_press, .06, .25)
    cx, cy, size = 720, RFL - 330 - 150, 300
    o.append(AL.alarm(cx, cy, size, hh=7, mm=0, ring=1.0 - ramp(t, w_press, .1), t=t, press=hit, uid="pr"))
    btn = (cx, cy - size + 12 * hit * size / 200)              # кнопка: alarm() рисует её на y = cy − size; палец за ней
    f = pose.reach(lambda arms: stand(460, t, "proud82", "d82_rest", k=.85, arms=arms), n=btn)
    o.append(f["svg"])
    o.append(fx.spring_in(PR.sparkles(0, 0, 1.2, 1.0, t, seed=3, n=5, r=120), cx, cy - size * .5, t, w_press))
    layout.prop("будильник", (cx - size * .6, cy - size * .75, cx + size * .6, cy + size * .55))
    dx, dy = fx.shake(t, w_press, 8)
    return view("".join(o), 560 + dx, 1020 + dy, 1.05, 0, t=t)


def frame_mug(t, a, b):
    """Итог: Дима держит кружку — кружка в ладони f["hold"], пар идёт (движение помимо камеры)."""
    o = [plain_room(t, wall="#efe2c8")]
    f = stand(420, t, "proud82", "d82_mug", k=.85)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.3, col="red", coffee=True, steam=1.0, t=t))
    layout.item("кофе", (mx - 60, my - 40, mx + 90, my + 110))
    return view("".join(o), 520, 1040, 1.1 + .05 * ease_io(ramp(t, a, b - a)), 0, t=t)
