"""Рилс 110b «Первый будильник»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из shots.json и
voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана). Справка — studio/STUDIO.md."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, layout, motion, pose  # noqa: E402,F401
import alarm as AL  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука

# ═════════════ спальня (одна на весь рилс) ═════════════
BX, BK = 520, 1.6                       # кровать: центр, масштаб (изголовье слева)
MT = RFL - 118 * BK                      # верх матраса
DK = .7                                  # Дима
PX, PY = 650, MT - 105                   # таз лежащего Димы
PIL = (200, MT + 2)                      # подушка (низ)
SX, SY = 1000, RFL - 300 * .9            # табурет у двери (верх сиденья)
AX, AY, AS = SX, SY - 88, 170            # будильник на табурете
DX = 1380                                # дверь спальни
NX, NY = -70, RFL - 330                  # тумбочка у кровати (верх) — старое место будильника
WX, WY, WW, WH = 520, 1040, 440, 470     # окно над кроватью (низ рамы)
PJ, PJ_SH = "#5b7fb5", "#456694"         # пижама
WALL_EVE = "#c9bfd6"


def hip_of(k):
    return RFL - (people.LEG_LEN - 12) * k - 6


def cam(boxes, hero=None, **kw):
    return camera.frame(boxes, hero=hero, **kw)


def curtains(u, col="#d9714f"):
    """Две шторы у окна: u = 0 закрыты, 1 раздвинуты к краям."""
    u = ease_io(clamp(u))
    x0, x1, y0, y1 = WX - WW / 2, WX + WW / 2, WY - WH, WY
    o = [line([(x0 - 90, y0 - 30), (x1 + 90, y0 - 30)], 9, "#6b4a2e", taper=.05, wmin=.9, seed=601)]
    for side in (-1, 1):
        wc = (WW / 2 + 40) * (1 - u) + 95 * u
        if side < 0:
            a, b = x0 - 70, x0 - 70 + wc
        else:
            a, b = x1 + 70 - wc, x1 + 70
        pts = [(a, y0 - 34, 1), (b, y0 - 34, 1), (b + side * -8, y1 + 70), (a, y1 + 74, 1)]
        inner = "".join(line([(a + (b - a) * j / 4, y0 - 20), (a + (b - a) * j / 4 + 6, y1 + 60)], 3, lib.mul(col, (.78, .74, .72)), taper=.3, wmin=.5,
                             seed=610 + j + (side > 0) * 9) for j in range(1, 4))
        o.append(shape(pts, col, inner, w=4, seed=620 + (side > 0)))
    return "".join(o)


def window_room(mode, t, sun=0.0):
    o = [PR.window(WX, WY, WW, WH, mode=mode, t=t, seed=5, curtain=False)]
    if sun > 0:
        o.append(PR.sun(WX + 110, WY - WH + 120, 52, rays=sun, t=t, seed=2))
    return "".join(o)


def sun_beam(u):
    if u <= .01:
        return ""
    pts = [(WX - WW / 2 + 30, WY - 30), (WX + WW / 2 - 30, WY - 30), (BX + 470, MT + 40), (BX - 420, MT + 40)]
    return blob(pts, "#fff2a8", .38 * clamp(u)) + PR.glow(BX, MT - 60, 420, .5 * u, "#fff1b0")


def door_alarm(t, ring=0.0, press=0.0, k=1.0, uid="al"):
    o = [PR.door(DX, RFL, .85, seed=3), PR.stool(SX, SY, .9, seed=1)]
    o.append(AL.alarm(AX, AY, AS * k, 7, 0, ring=ring, t=t, press=press, uid=uid))
    layout.prop("будильник", (AX - AS * k * .6, AY - AS * k * .7, AX + AS * k * .6, AY + AS * k * .6))
    return "".join(o)


def nightstand(alarm_on=False, t=0.0, ring=0.0, press=0.0, size=150, uid="an", cross=0.0):
    o = [shape(lib.rrect(NX - 110, NY, NX + 110, RFL - 4, 10), "#b98955", line([(NX - 90, NY + 120), (NX + 90, NY + 120)], 4, seed=631)
               + shape(ellipse_pts(NX, NY + 70, 14, 10, 10), "#7a5a3a", "", w=2.4, seed=632), w=4.2, seed=630)]
    if alarm_on:
        o.append(AL.alarm(NX, NY - size * .52, size, 7, 0, ring=ring, t=t, press=press, uid=uid))
    if cross > 0:
        c = clamp(cross)
        o.append(line([(NX - 80, NY - 150), (NX - 80 + 160 * c, NY - 10)], 12, RED, taper=.2, wmin=.6, seed=640))
        if c > .5:
            c2 = (c - .5) * 2
            o.append(line([(NX + 80, NY - 150), (NX + 80 - 160 * c2, NY - 10)], 12, RED, taper=.2, wmin=.6, seed=641))
    return "".join(o)


def bedroom(t, mode="day", wall=WALL, sun=0.0, curt=1.0, stand_=True):
    o = [plain_room(t, wall=wall), window_room(mode, t, sun), curtains(curt), rug(BX + 380, RFL + 40, 380)]
    o.append(PR.bed(BX, RFL, BK, seed=2))
    if stand_:
        o.append(nightstand())
    return o


def empty_bed(cat_on=False, t=0.0, cst=None):
    o = [PR.pillow(PIL[0] + 20, PIL[1], 1.7, seed=4), PR.blanket(BX + 130, MT + 6, 1.0, w=560, h=120, bump=.55, seed=3)]
    return "".join(o)


def in_bed(t, expr="sleepy", sit=0.0, cover="chest", roll=0.0):
    f = people.dima_bed(PX, PY, DK, expr, sit=sit, roll=roll, t=t, cover=cover, col="blue")
    layout.figure_boxes(f, "Дима")
    return f


def bed_cat(t, st=None, k=.75):
    s = dict(look=(.5, -.1), smile=.6, perk=.4)
    s.update(st or {})
    return cat(PIL[0], PIL[1], k, t, s)


# ═════════════ планы ═════════════
def hook_body(t):
    o = bedroom(t, "day", sun=1.0)
    o.append(sun_beam(.6))
    o.append(door_alarm(t, ring=1.0 if t < W(4) else max(0.0, 1 - ramp(t, W(4), .2)), uid="hk"))
    sit = .3 + .7 * ease_out(ramp(t, 0.0, .45))
    f = in_bed(t, "surprise" if t < .6 else "proud82", sit=sit)
    o.append(f["svg"])
    o.append(bed_cat(t, dict(look=(.8, -.3), perk=.8, smile=.3 + .6 * ramp(t, .5, .4), tail=12 * math.sin(t * 4))))
    o.append(PR.speed_arcs(AX - 120, AY - 40, 1.2, 1.0 - ramp(t, W(4), .2), t, seed=3, n=3, ang=200))
    return "".join(o)


def frame_s01(t):
    """ХУК: будильник у двери звенит, Дима рывком садится, кот на подушке."""
    return hook_view(hook_body(t), t, HIT, 580, 1230, 1.12)


def frame_s02(t):
    """«с первого будильника»: Дима у табурета жмёт кнопку, крупно по пояс."""
    a, b = T0("s02"), T1("s02")
    o = bedroom(t, "day", sun=1.0)
    o.append(empty_bed())
    o.append(sun_beam(.6))
    pr = bump(t, W(5), .06, .25)
    o.append(door_alarm(t, ring=1.0 - ramp(t, W(5), .1), press=pr, uid="h2"))
    hip = hip_of(DK)
    f = pose.reach(lambda arms: people.dima82(770, hip, DK, "proud82" if t > W(5) else "focus", "d82_rest", t=t, feet="stand", arms=arms),
                   n=(AX - 10, AY - AS * .62 + 20 * pr))
    o.append(f["svg"])
    if t > W(5):
        o.append(PR.sparkles(AX, AY - 60, 1.4, bump(t, W(5) + .02, .05, .5), t, seed=12, n=5, r=130))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 860 + 20 * u, 900, 1.25 + .05 * u, 0, t=t)


def frame_s03(t):
    """«раньше переставлял»: Дима спит, рука хлопает по будильнику на тумбочке."""
    a, b = T0("s03"), T1("s03")
    o = bedroom(t, "day", curt=0.0, stand_=False)
    slap = ramp(t, W(8) - .25, .25)
    o.append(nightstand(True, t, ring=1.0 - ramp(t, W(8), .06), press=bump(t, W(8), .05, .3), uid="n3"))
    f = in_bed(t, "sleepy", cover=.6)
    o.append(f["svg"])
    sh = (f["head"][0] + 40, f["head"][1] + 60)
    wr = (NX + 10, NY - 200 + 100 * slap)
    o.append(line([sh, wr], 34, PJ, taper=.1, wmin=.8, seed=650))
    o.append(people.hand_svg("dima", wr, (-.4, 1), k=DK, curl=(.25, .2, .2, .25)))
    o.append(PR.zzz(f["head"][0] + 60, f["head"][1] - 160, 1.0, t))
    dx, dy = shake(t, W(8), 8)
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(NX - 260, NY - 260, NX + 120, RFL), (60, MT - 260, 760, MT + 60)])
    return view("".join(o), cx + dx + 10 * u, cy + dy, s * (1 + .04 * u), 0, t=t)


def frame_s04(t):
    """«пять раз»: будильник крупно, рука бьёт по кнопке, плашка ПЯТЬ РАЗ."""
    a, b = T0("s04"), T1("s04")
    o = bedroom(t, "day", curt=0.0, stand_=False)
    hit = W(10)
    pr = bump(t, hit, .05, .25)
    o.append(nightstand(True, t, ring=0.0 if t > hit else .8, press=pr, size=190, uid="n4"))
    layout.prop("будильник", (NX - 120, NY - 200, NX + 120, NY))
    y = NY - 230 + 40 * pr - 70 * (1 - ramp(t, hit - .2, .2))
    o.append(line([(NX + 260, y - 160), (NX + 40, y)], 44, PJ, taper=.1, wmin=.8, seed=651))
    o.append(people.hand_svg("dima", (NX + 40, y), (-.5, .9), k=1.0, curl=(.25, .2, .2, .25)))
    o.append(PR.zzz(NX + 200, NY - 420, 1.2, t))
    dx, dy = shake(t, hit, 12)
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), NX + 60 + dx, NY - 140 + dy, 2.2 + .12 * u, -1.5, t=t)


def corridor(t, ajar=0.0):
    wall = "#cfd8c4"
    o = [plain_room(t, wall=wall, stripes=False)]
    o.append(rect(-1400, 1180, 2600, 1240, "#b7c2a8"))
    o.append(PR.door(640, RFL, 1.0, ajar=ajar, seed=8, col="#8a6038"))
    return o


def frame_s05(t):
    """«опаздывал на пары»: дверь аудитории закрыта, Дима прибегает и упирается в неё."""
    a, b = T0("s05"), T1("s05")
    o = corridor(t)
    layout.prop("дверь", (404, 600, 876, RFL))
    u = ease_out(ramp(t, a, W(14) + .1 - a))
    x = 120 + 230 * u
    k = .78
    hip = hip_of(k)
    if t < W(14) + .1:
        f = people.dima82_run(x, hip, k, (t * 2.6) % 1.0, t=t, expr="rush82", boot=False, sandwich=False, socks=None)
    else:
        f = people.dima82(x, hip, k, "upset", "d82_shrug", t=t, feet="stand")
        o.append(PR.sweat(f["head"][0] + 90, f["head"][1] - 40, 1.2))
    o.append(f["svg"])
    dx, dy = shake(t, W(14), 10)
    cx, cy, s = cam([(0, 480, 900, RFL)], hero=(x - 120, 480, x + 160, RFL))
    return view("".join(o), cx + dx, cy + dy, s, 0, t=t)


def frame_s06(t):
    """«весь день разбитым»: Дима клюёт носом над тетрадью."""
    a, b = T0("s06"), T1("s06")
    o = desk_room(t, "day")
    nod = .5 + .5 * math.sin((t - a) * 3.2)
    drop = ramp(t, W(20), .25)
    f = dima_desk(t, "sleepy", "sit_desk", head_add=.12 + .18 * nod + .25 * drop, lean=.2 + .15 * drop)
    o.append(f["svg"])
    o.append(shape([(520, DESK_Y - 8, 1), (760, DESK_Y - 8, 1), (770, DESK_Y + 4, 1), (510, DESK_Y + 4, 1)], "#fbf8f1",
                   line([(640, DESK_Y - 8), (640, DESK_Y + 4)], 3, seed=661), w=3.6, seed=660))
    layout.prop("тетрадь", (510, DESK_Y - 20, 770, DESK_Y + 10))
    o.append(PR.zzz(f["head"][0] + 80, f["head"][1] - 150, 1.0, t))
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(260, 620, 800, FL)], hero=(330, 620, 560, FL))
    return view("".join(o), cx, cy, s * (1 + .05 * u), 0, t=t)


def frame_s07(t):
    """«Вот что я поменял»: Дима показывает, кот рядом с поднятой лапой."""
    a, b = T0("s07"), T1("s07")
    o = [plain_room(t), rug(560, RFL + 30, 520)]
    f = stand(370, t, "sure82", "x82_point", k=.78)
    o.append(f["svg"])
    p = pop(t, W(24))
    o.append(cat(780, RFL, 1.05, t, dict(look=(-.6, -.3), smile=1.0, perk=.6, paw=.7 * p, tilt=-6 * p)))
    o.append(PR.sparkles(560, 520, 1.5, bump(t, W(24), .06, .5), t, seed=21, n=5, r=240))
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(240, 480, 1040, RFL)], hero=(300, 480, 600, RFL))
    return view("".join(o), cx, cy, s * (1 + .05 * u), 0, t=t)


def frame_s08(t):
    """«у двери, а не у кровати»: будильник на табурете у двери; на «кровати» камера к пустой тумбочке, крест."""
    a, b = T0("s08"), T1("s08")
    o = bedroom(t, "day")
    o.append(empty_bed())
    o.append(door_alarm(t, uid="d8", k=1.0 + .15 * bump(t, W(25) + .05, .08, .35)))
    o.append(nightstand(cross=ramp(t, W(32), .3)))
    u = ease_io(ramp(t, W(29), .55))
    cx0, cy0, s0 = 1150, 1150, 1.45
    cx1, cy1, s1 = 300, 1150, 1.0
    return view("".join(o), cx0 + (cx1 - cx0) * u, cy0 + (cy1 - cy0) * u, s0 + (s1 - s0) * u, 0, t=t)


def frame_s09(t):
    """«чтобы выключить, приходится встать»: Дима идёт от кровати к табурету и жмёт кнопку."""
    a, b = T0("s09"), T1("s09")
    o = bedroom(t, "day")
    o.append(empty_bed())
    press_t = W(36)
    o.append(door_alarm(t, ring=1.0 - ramp(t, press_t, .08), press=bump(t, press_t, .05, .25), uid="w9"))
    hip = hip_of(DK)
    walk_end = press_t - .45
    u = ease_io(ramp(t, a, walk_end - a))
    x = 560 + 330 * u
    if t < walk_end:
        f = people.dima82_walk(x, hip, DK, (t - a) * 1.6 % 1.0, t=t, expr="sleepy", mug=False)
    else:
        f = pose.reach(lambda arms: people.dima82(x, hip, DK, "sleepy" if t < press_t else "relief", "d82_rest", t=t, feet="stand", arms=arms),
                       n=(AX - 10, AY - AS * .62 + 20 * bump(t, press_t, .05, .25)))
    o.append(f["svg"])
    v = ease_io(ramp(t, a, b - a))
    return view("".join(o), 760 + 140 * v, 1000, .95 + .12 * v, 0, t=t)


def frame_s10(t):
    """«шторы открыты с вечера»: вечер, Дима раздвигает шторы."""
    a, b = T0("s10"), T1("s10")
    o = [plain_room(t, wall=WALL_EVE), window_room("evening", t)]
    cu = .25 + .75 * ease_io(ramp(t, a + .1, W(40) + .2 - a))
    o.append(curtains(cu))
    o.append(PR.bed(BX, RFL, BK, seed=2))
    o.append(empty_bed())
    o.append(PR.lamp_floor(1000, RFL, 1.0, on=1.0, seed=1))
    hip = hip_of(DK)
    ex, ey = WX + WW / 2 + 70 - ((WW / 2 + 40) * (1 - ease_io(cu)) + 95 * ease_io(cu)), WY - WH / 2
    f = pose.reach(lambda arms: people.dima82(800, hip, DK, "focus", "d82_rest", t=t, feet="stand", arms=arms), n=(ex, ey))
    o.append(f["svg"])
    layout.prop("окно", (WX - WW / 2, WY - WH, WX + WW / 2, WY))
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(160, WY - WH - 60, 1000, RFL)], hero=(700, 600, 920, RFL))
    return view("".join(o), cx, cy, s * (1 + .04 * u), 0, t=t)


def frame_s11(t):
    """«свет будит вместе со звонком»: утро, солнце в окно на кровать, Дима жмурится и просыпается."""
    a, b = T0("s11"), T1("s11")
    sun = ramp(t, a, W(42) + .3 - a)
    o = bedroom(t, "day", sun=sun)
    o.append(sun_beam(sun))
    o.append(door_alarm(t, ring=ramp(t, W(46) - .2, .1), uid="s11"))
    sit = .35 * ease_out(ramp(t, W(43), .5))
    f = in_bed(t, "squint82" if t < W(44) else "calm_smile", sit=sit)
    o.append(f["svg"])
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(40, WY - WH - 80, 1200, RFL)], hero=(60, MT - 300, 1000, RFL))
    return view("".join(o), cx + 40 * u, cy, s * (1 + .05 * u), 0, t=t)


def frame_s12(t):
    """«кот садится на подушку»: кот прыгает с пола на подушку, Дима сидит в кровати."""
    a, b = T0("s12"), T1("s12")
    o = bedroom(t, "day", sun=1.0)
    o.append(sun_beam(.6))
    f = in_bed(t, "wow82" if t < W(51) else "laugh82", sit=1.0)
    o.append(f["svg"])
    j0, j1 = a + .05, W(51)
    j = ease_io(ramp(t, j0, j1 - j0))
    x = -260 + (PIL[0] + 260) * j
    y = RFL + (PIL[1] - RFL) * j - 260 * math.sin(math.pi * j)
    land = bump(t, j1, .05, .25)
    o.append(cat(x, y, .75, t, dict(look=(.6, -.2), legs=1.0 - j if j < 1 else 0.0, smile=.5 + .5 * (j >= 1), perk=.8, sy=1 - .12 * land, sx=1 + .1 * land)))
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(-200, 800, 900, RFL)], hero=(380, 800, 800, RFL))
    return view("".join(o), cx + 30 * u, cy, s * (1 + .04 * u), 0, t=t)


def frame_s13(t):
    """«обратно лечь уже некуда»: Дима у кровати разводит руками, кот лёг на подушку."""
    a, b = T0("s13"), T1("s13")
    o = bedroom(t, "day", sun=1.0)
    o.append(sun_beam(.6))
    o.append(PR.blanket(BX + 130, MT + 6, 1.0, w=560, h=120, bump=.55, seed=3))
    o.append(PR.pillow(PIL[0] + 20, PIL[1], 1.7, seed=4))
    o.append(CT.curl(PIL[0] + 20, PIL[1] - 70, .8, dict(eye=.6 * (t > W(55)), look=(.5, 0)), t))
    layout.add("cat", (PIL[0] - 160, PIL[1] - 260, PIL[0] + 200, PIL[1] - 40), "кот")
    f = stand(920, t, "laugh82" if t > W(55) else "puzzled82", "d82_shrug", k=DK)
    o.append(f["svg"])
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(20, 600, 1200, RFL)], hero=(780, 600, 1160, RFL))
    return view("".join(o), cx, cy, s * (1 + .05 * u), 0, t=t)


def frame_s14(t):
    """ПРИЗЫВ: поле комментария, жёлтое КОТ."""
    return cta_code(t, T0("s14"), T1("s14"))


def frame_s15(t):
    """«вставать с первого раза и успевать к первой паре»: дверь аудитории открыта, Дима входит, кот рядом."""
    a, b = T0("s15"), T1("s15")
    o = corridor(t, ajar=.75)
    layout.prop("дверь", (404, 600, 876, RFL))
    o.append(PR.glow(640, 1100, 360, .45, "#fff1b0"))
    u = ease_io(ramp(t, a, W(67) - a))
    x = -40 + 420 * u
    k = .78
    hip = hip_of(k)
    if t < W(67):
        f = people.dima82_walk(x, hip, k, (t - a) * 1.3 % 1.0, t=t, expr="proud82", mug=False)
    else:
        f = stand(x, t, "proud82", "d82_one", k=k)
    o.append(f["svg"])
    cx_ = x + 330 + 30 * math.sin(t * 2)
    o.append(cat(min(cx_, 900), RFL, .9, t, dict(look=(-.6, -.3), smile=1.0, walk=((t * 1.6) % 1.0) if t < W(67) else None)))
    v = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(-60, 480, 1000, RFL)], hero=(x - 120, 480, x + 160, RFL))
    return view("".join(o), cx + 60 * v, cy, s, 0, t=t)


def kitchen(t, bus_u=None):
    o = [plain_room(t, wall="#f0d9a8", stripes=False)]
    kx, ky, kw, kh = 700, 1060, 460, 500
    o.append(PR.window(kx, ky, kw, kh, mode="day", t=t, seed=9, curtain=False))
    o.append(PR.sun(kx - 120, ky - kh + 110, 46, rays=1.0, t=t, seed=4))
    if bus_u is not None:
        cid = "kwin"
        lib.DEFS.append(f'<clipPath id="{cid}"><rect x="{kx - kw / 2 + 18}" y="{ky - kh + 18}" width="{kw - 36}" height="{kh - 36}"/></clipPath>')
        bx = kx + 420 - 900 * bus_u
        o.append(f'<g clip-path="url(#{cid})">{tf(PR.bus(0, 0, .4, u=bus_u, seed=1, puff=1.0), bx, ky - kh * .38, 1.0)}</g>')
        o.append(line([(kx, ky - kh + 18), (kx, ky - 18)], 12, "#ffffff", taper=0, wmin=1, seed=671))
        o.append(line([(kx - kw / 2 + 18, ky - kh / 2), (kx + kw / 2 - 18, ky - kh / 2)], 12, "#ffffff", taper=0, wmin=1, seed=672))
    o.append(PR.desk(700, RFL - 420, w=760, depth=110, leg_h=410, seed=11))
    return o


def frame_s16(t):
    """«в восемь пил кофе»: кухня, будильник 8:00 на столе, Дима с кружкой, кот на стуле."""
    a, b = T0("s16"), T1("s16")
    o = kitchen(t)
    ty = RFL - 420
    p = pop(t, W(73) - .1)
    o.append(AL.alarm(880, ty - 80, 150 * (.85 + .15 * p), 8, 0, t=t, uid="k16"))
    layout.prop("будильник", (800, ty - 170, 960, ty))
    f = stand(330, t, "calm_smile", "d82_mug", k=.78)
    o.append(f["svg"])
    hx, hy = f["hold"]
    o.append(PR.coffee_mug(hx, hy, .9, steam=1.0, t=t, seed=2))
    layout.item("кружка", (hx - 60, hy - 90, hx + 60, hy + 10))
    o.append(cat(620, ty - 2, .62, t, dict(look=(-.7, -.2), smile=1.0, tail=10 * math.sin(t * 2))))
    u = ease_io(ramp(t, a, b - a))
    cx, cy, s = cam([(120, 480, 1000, RFL)], hero=(220, 480, 520, RFL))
    return view("".join(o), cx, cy, s * (1 + .05 * u), 0, t=t)


def frame_s17(t):
    """«а не бежал на остановку»: за окном уходит автобус, Дима спокойно отпивает."""
    a, b = T0("s17"), T1("s17")
    o = kitchen(t, bus_u=ease_io(ramp(t, a, b - a + .2)))
    ty = RFL - 420
    o.append(AL.alarm(880, ty - 80, 150, 8, 0, t=t, uid="k17"))
    f = stand(330, t, "relief", "d82_mug", k=.78, head_add=-.08 * ramp(t, W(79), .3))
    o.append(f["svg"])
    hx, hy = f["hold"]
    o.append(PR.coffee_mug(hx, hy, .9, steam=1.0, t=t, seed=2))
    layout.item("кружка", (hx - 60, hy - 90, hx + 60, hy + 10))
    o.append(cat(620, ty - 2, .62, t, dict(look=(.6, -.4), smile=.8)))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 40 * u, 980, .95 + .08 * u, 0, t=t)


def frame_s18(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    return loop_view(hook_body(t - T1("s18")), t, T0("s18"), T1("s18"), HIT, 580, 1230, 1.12)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
