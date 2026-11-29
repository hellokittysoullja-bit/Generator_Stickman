"""Рилс 110c «Первый будильник»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, layout, motion, pose, fx  # noqa: E402,F401
import alarm as AL  # noqa: E402
import room  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
WALL_N = "#c9c3dc"            # спальня ночью/утром — сиреневая стена


def bedroom(t, mode="day", sun=0.0, curtain=1.0):
    """Спальня: стена, окно справа (шторы раскрыты на curtain 0…1), кровать слева. Кровать: ножки (330, RFL), k 1."""
    o = [plain_room(t, wall=WALL_N)]
    o.append(PR.window(880, 1180, 420, 560, mode=mode, t=t, seed=3, curtain=False))
    # шторы: две полосы, сдвигаются к краям при curtain → 1
    for s in (-1, 1):
        w = 230 - 150 * curtain
        x_in = 880 + s * (210 - w)
        x_out = 880 + s * 250
        xa, xb = sorted((x_in, x_out))
        o.append(shape([(xa, 590, 1), (xb, 590, 1), (xb, 1200, 1), (xa, 1200, 1)], "#8a5a8f",
                       blob(lib.rect_pts(xa + 10, 590, xa + 30, 1200), "#a978ad", .7), w=4, seed=40 + s))
    o.append(line([(620, 586), (1140, 586)], 7, seed=44))
    if sun > 0:
        o.append(PR.glow(880, 900, 380, .55 * sun, "#fff1b0"))
        o.append(blob([(700, 1200), (1060, 1200), (700, 1460), (180, 1460)], "#fff4c4", .45 * sun))
    o.append(PR.bed(330, RFL, 1.0, seed=5))
    return "".join(o)


def pillow(x=150, y=1418):
    return PR.pillow(x, y, 1.0, seed=7)


def bed_blanket(op=1.0):
    return shape([(160, 1420), (600, 1410), (620, 1470, 1), (150, 1470, 1)], "#5b7fb8",
                 blob(lib.rect_pts(160, 1450, 620, 1470), "#46679c", .8), w=4, seed=61)


def stool_alarm(x, t, ring=0.0, press=0.0, size=150, hh=7, mm=0, uid="a1"):
    """Табурет (сиденье y 1380) и будильник на нём. Возвращает (svg, box будильника)."""
    o = PR.stool(x, RFL - 180, .6, seed=9)
    cy = RFL - 180 - size * .62
    o += AL.alarm(x, cy, size, hh=hh, mm=mm, ring=ring, t=t, press=press, uid=uid)
    if ring > 0:
        o += PR.ring_arcs(x, cy, size / 200, ring, t, seed=3, r=size * .9)
    return o, (x - size * .75, cy - size * .95, x + size * .75, cy + size * .62)


def hook_body(t):
    """Кадр хука: звонок, Дима уже на ногах жмёт кнопку, кот на подушке."""
    up = ease_out(ramp(t, 0.0, .35))          # Дима выпрямляется с кадра 0
    ring = 1.0 - ramp(t, W(2), .25)
    o = [bedroom(t, "day", sun=.6)]
    o.append(pillow())
    o.append(bed_blanket())
    o.append(cat(170, 1424, .62, t, dict(look=(.8, -.3), smile=.6, perk=.8)))
    al, abox = stool_alarm(800, t, ring=ring, press=1 - ring, size=230, hh=7, uid="ah")
    o.append(al)
    hip_y = RFL - (people.LEG_LEN - 12) * .82 - 6 + 60 * (1 - up)
    f = pose.reach(lambda arms: people.dima82(560, hip_y, .82, "proud82", "d82_rest", t=t, feet="stand", arms=arms),
                   n=(790, abox[1] + 20))
    o.append(f["svg"])
    hx0 = 430
    layout.prop("Дима встаёт к будильнику", (hx0, 470, abox[2], RFL))
    return "".join(o)


def frame_s01(t):
    """ХУК: будильник звенит, Дима сразу встаёт, кот на подушке."""
    return hook_view(hook_body(t), t, HIT, 560, 860, 1.0)


def frame_s02(t):
    """Дима на ногах, будильник молчит, кот на подушке потягивается."""
    a, b = T0("s02"), T1("s02")
    o = [bedroom(t, "day", sun=.6), pillow(), bed_blanket()]
    o.append(cat(170, 1424, .62, t, dict(look=(.9, -.4), smile=1.0, paw=.5 * bump(t, W(5), .5), perk=1.0)))
    al, abox = stool_alarm(800, t, size=230, hh=7, uid="ah2")
    o.append(al)
    f = stand(560, t, "proud82", "d82_one", k=.85)
    o.append(f["svg"])
    layout.prop("будильник", abox)
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 840, 1.04 + .04 * u, 0, t=t)


def frame_s03(t):
    """Раньше: лежит, сонно хлопает по будильнику."""
    a, b = T0("s03"), T1("s03")
    o = [plain_room(t, wall="#a9a3c4")]
    o.append(PR.bed(330, RFL, 1.3, seed=5))
    f = people.dima_bed(470, RFL - 126 * 1.3, .55, "sleepy", 0.0, .15 + .1 * bump(t, W(8), .4), t=t, cover="chest")
    o.append(f["svg"] if isinstance(f, dict) else f)
    hit = bump(t, W(8), .35)
    al, abox = stool_alarm(930, t, ring=1.0 - hit * .8, press=hit, size=200, hh=7, mm=10, uid="as")
    o.append(al)
    o.append(PR.zzz(250, 1150, 1.0, t=t))
    layout.prop("будильник", abox)
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 590, 1180, 1.0 + .05 * u, 0, t=t)


def frame_s04(t):
    """Будильник крупно, по нему хлопают: 5 РАЗ."""
    a, b = T0("s04"), T1("s04")
    o = [plain_room(t, wall="#a9a3c4")]
    taps = [stress(9, .3), W(10), stress(10, .5), W(11), stress(11, .5)]
    hit = max(bump(t, x, .2) for x in taps)
    o.append(AL.alarm(540, 980, 560, hh=7, mm=40, ring=1.0 - hit, t=t, press=hit, uid="ac"))
    o.append(PR.ring_arcs(540, 980, 2.6, 1 - hit, t, seed=4, r=480))
    o.append(fx.count_to(t, W(10), 5, 540, 1330, 150, unit=" РАЗ"))
    layout.prop("будильник", (180, 560, 900, 1300))
    dx, dy = fx.shake(t, W(10))
    return view("".join(o), 540 + dx, 1000 + dy, 1.0 + .05 * ease_io(ramp(t, a, b - a)), 0, t=t)


def frame_s05(t):
    """Опоздал: дверь аудитории закрыта, Дима дёргает ручку."""
    a, b = T0("s05"), T1("s05")
    o = [plain_room(t, wall="#cfd8cc")]
    o.append(PR.door(650, RFL, .95, ajar=0.0, seed=2))
    hx, hy = 650 + 150 * .95, RFL - 470 * .95
    jerk = 10 * math.sin(t * 40) * ramp(t, a + .3, .2)
    f = pose.reach(lambda arms: stand(320, t, "panic82", "d82_rest", k=.85, arms=arms), n=(hx - 10 + jerk, hy))
    o.append(f["svg"])
    o.append(PR.sweat(450, 600, 1.2))
    layout.prop("дверь", (650 - 236 * .95, RFL - 960 * .95, 650 + 236 * .95, RFL))
    u = ease_out(ramp(t, a, .4))
    return view("".join(o), 520, 1050, 1.0 + .05 * u, 0, t=t)


def frame_s06(t):
    """Клюёт носом над тетрадью."""
    a, b = T0("s06"), T1("s06")
    o = desk_room(t, mode="day")
    nod = .5 + .5 * math.sin((t - a) * 3.2)
    f = dima_desk(t, "sleepy", lean=.25 + .2 * nod, head_add=-.12 * nod)
    o.append(f["svg"])
    o.append(PR.book_open(700, DESK_Y - 20, 1.0, seed=3))
    o.append(PR.zzz(560, 640, 1.1, t=t))
    layout.prop("тетрадь", (600, DESK_Y - 140, 800, DESK_Y))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 900, 1.45 + .06 * u, 0, t=t)


def frame_s07(t):
    """Вот что я поменял: Дима показывает, кот рядом. Комната чистая."""
    a, b = T0("s07"), T1("s07")
    o = [plain_room(t)]
    f = stand(380, t, "proud82", "x82_show", k=.85)
    o.append(f["svg"])
    o.append(cat(800, RFL, 1.15, t, dict(look=(-.7, -.3), smile=1.0, perk=1.0, paw=.6 * bump(t, W(24), .6))))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1080, 1.05 + .06 * u, 0, t=t)


def frame_s08(t):
    """Будильник у двери, кровать далеко слева."""
    a, b = T0("s08"), T1("s08")
    o = [plain_room(t, wall=WALL_N)]
    o.append(PR.bed(-120, RFL, .9, seed=5))
    o.append(PR.door(920, RFL, .9, ajar=0.0, seed=2))
    land = ease_out(ramp(t, a, .3))
    al, abox = stool_alarm(560, t, size=300, hh=7, uid="ad")
    o.append(f'<g transform="translate(0 {-260 * (1 - land):.1f})">{al}</g>')
    o.append(cat(80, RFL - 126 * .9 + 6, .7, t, dict(look=(.9, -.2), smile=.6)))
    layout.prop("будильник", abox)
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 1120, 1.0 + .07 * u, 0, t=t)


def frame_s09(t):
    """Дима идёт к двери и выключает будильник."""
    a, b = T0("s09"), T1("s09")
    o = [plain_room(t, wall=WALL_N)]
    o.append(PR.door(920, RFL, .9, ajar=0.0, seed=2))
    tp = W(35)
    ring = 1.0 - ramp(t, W(36), .2)
    al, abox = stool_alarm(640, t, ring=ring, press=1 - ring, size=260, hh=7, uid="aw")
    o.append(al)
    if t < tp:
        u = ease_io(ramp(t, a, tp - a))
        x = 120 + (390 - 120) * u
        k = .85
        y = RFL - (people.LEG_LEN - 12) * k - 6
        f = people.dima82_walk(x, y, k, (t - a) * 2.2, t=t, expr="sleepy", mug=False)
        o.append(f["svg"] if isinstance(f, dict) else f)
    else:
        f = pose.reach(lambda arms: stand(420, t, "sleepy" if ring > .5 else "proud82", "d82_rest", k=.85, arms=arms), n=(620, abox[1] + 20))
        o.append(f["svg"])
    layout.prop("будильник", abox)
    return view("".join(o), 520, 1080, 1.05, 0, t=t)


def frame_s10(t):
    """Вечер: Дима раздвигает шторы."""
    a, b = T0("s10"), T1("s10")
    u = ease_io(ramp(t, a + .15, .8))
    o = [bedroom(t, "evening", curtain=u)]
    f = stand(440, t, "calm82", "d82_look_up", k=.85)
    o.append(f["svg"])
    layout.prop("окно со шторами", (630, 580, 1130, 1200))
    return view("".join(o), 680, 1050, 1.02 + .04 * u, 0, t=t)


def frame_s11(t):
    """Утро: солнце в окно, Дима садится в кровати."""
    a, b = T0("s11"), T1("s11")
    sun = .4 + .6 * ease_out(ramp(t, a, .6))
    o = [bedroom(t, "day", sun=sun)]
    o.append(PR.sun(880, 820, 90, rays=sun, t=t))
    sit = ease_io(ramp(t, W(43), .6))
    f = people.dima_bed(420, RFL - 126, .5, "awake73", 0.0, sit, t=t, cover="chest")
    o.append(f["svg"] if isinstance(f, dict) else f)
    o.append(PR.ring_arcs(1060, 900, 1.0, 1.0, t, seed=6, r=150))
    layout.prop("окно с солнцем", (670, 620, 1090, 1200))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1100, 1.02 + .06 * u, 0, t=t)


def frame_s12(t):
    """Кот прыгает на подушку и садится."""
    a, b = T0("s12"), T1("s12")
    o = [bedroom(t, "day", sun=1.0), pillow(150, 1418), bed_blanket()]
    j = ease_io(ramp(t, a, .5))
    x = 520 + (170 - 520) * j
    y = 1430 - 200 * math.sin(math.pi * j)
    o.append(cat(x, y, .8, t, dict(look=(.6, -.3), legs=1 - j, smile=1.0 if j >= 1 else .4, perk=1.0)))
    layout.prop("подушка", (40, 1370, 300, 1440))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 330, 1220, 1.6 + .08 * u, 0, t=t)


def frame_s13(t):
    """Дима у кровати смеётся: подушка занята котом."""
    a, b = T0("s13"), T1("s13")
    o = [bedroom(t, "day", sun=1.0), pillow(150, 1418), bed_blanket()]
    o.append(CT.curl(250, 1420, .95, dict(smile=1.0, look=(.6, 0)), t))
    f = stand(640, t, "laugh82", "d82_shrug", k=.85)
    o.append(f["svg"])
    layout.prop("кот на подушке", (50, 1250, 420, 1450))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 420, 1080, 1.0 + .05 * u, 0, t=t)


def frame_s14(t):
    """Призыв: кодовое слово КОТ."""
    return cta_code(t, T0("s14"), T1("s14"))


def frame_s15(t):
    """Дима выходит вовремя, кот провожает."""
    a, b = T0("s15"), T1("s15")
    o = [plain_room(t, wall=WALL_N)]
    o.append(PR.door(820, RFL, .95, ajar=ease_out(ramp(t, a, .5)) * .7, seed=2))
    f = stand(430, t, "proud82", "d82_one", k=.85)
    o.append(f["svg"])
    o.append(cat(140, RFL, .95, t, dict(look=(.8, -.4), smile=1.0, paw=.7)))
    layout.prop("открытая дверь", (600, RFL - 912, 1040, RFL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 500, 1080, 1.04 + .05 * u, 0, t=t)


def kitchen_body(t, k=.85, x=560):
    ks = room.kitchen_scene(t, "day")
    o = [ks["bg"]]
    o.append(PR.clock(330, 640, 120, angle_h=240, angle_m=0, seed=2))
    f = stand(x, t, "relief", "d82_mug", k=k)
    o.append(f["svg"])
    hx, hy = f["hold"]
    mk = 1.1 * k / .85
    o.append(PR.coffee_mug(hx - 20 * mk, hy + 70 * mk, mk, steam=1.0, t=t))
    layout.item("кофе", (hx - 80 * mk, hy - 70 * mk, hx + 60 * mk, hy + 70 * mk))
    return "".join(o)


def frame_s16(t):
    """Итог: кухня, часы на восьми, Дима с кофе."""
    a, b = T0("s16"), T1("s16")
    o = kitchen_body(t)
    layout.prop("часы 8:00", (210, 520, 450, 760))
    u = ease_io(ramp(t, a, b - a))
    return view(o, 520, 1080, 1.0 + .05 * u, 0, t=t)


def frame_s17(t):
    """Кофе крупно, Дима доволен."""
    a, b = T0("s17"), T1("s17")
    o = kitchen_body(t, k=1.25, x=480)
    layout.prop("кофе", (610, 380, 800, 620))
    u = ease_io(ramp(t, a, b - a))
    return view(o, 560, 420, 1.05 + .05 * u, 0, t=t)


def frame_s18(t):
    """ПЕТЛЯ: кадр хука."""
    return loop_view(hook_body(t), t, T0("s18"), T1("s18"), HIT, 560, 860, 1.0)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
