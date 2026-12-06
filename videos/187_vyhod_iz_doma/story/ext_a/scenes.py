"""Рилс 187 «ВЫЙТИ В 8:30» (вид Х, комедия): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только
из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: прихожая кита (утро, вечер), лестница подъезда (своя, обставленная). Дима целиком и в действии в каждом плане,
кроме двух вставок (ключи в замке, корзинка у двери) и крупного кота на сумке; кот — в хуке, на сумке, в решении
(корзинка, машет лапой) и в призыве."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол прихожей (1500)
HV = 0                        # прихожая: дверь справа (x 790), вешалка и зеркало слева (x 240)
DK = .78                      # Дима стоя
CLK = (330.0, 560.0)          # часы на стене над вешалкой
DOOR_X = 790.0


def HIPY(k):
    return FLR - (people.LEG_LEN - 12) * k - 6


def dstand(x, t, expr="proud82", pose_="d82_rest", k=DK, **kw):
    return stand(x, t, expr, pose_, k=k, fl=FLR, **kw)


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def dark(u, col="#1d2448"):
    return rect(-1400, -1400, 2600, 2900, col, u) if u > .005 else ""


def hall(t, tod="morning", ajar=0.0):
    return PL.hall(t, tod=tod, v=HV, ajar=ajar)


def wall_clock(t, hh, mm, k=1.0, shake_=0.0, flash=0.0):
    """Часы на стене прихожей (только стрелки, без цифр)."""
    ah, am = PR.clock_hm(hh, mm)
    x, y = CLK
    o = PR.glow(x, y, 200 * k, .6 * flash, "#ffe9a8") if flash > .01 else ""
    o += tf(PR.clock(0, 0, 75 * k * (1 + .15 * flash), ah, am, seed=3), x, y, 1.0, shake_ * math.sin(t * 40))
    return o


# ───────────── мелкие предметы ─────────────
def keys(x, y, k=1.0, rot=0.0):
    """Связка ключей: кольцо и два ключа (кольцо в (x, y))."""
    o = [shape(ellipse_pts(0, 0, 30, 30, 16), "none", "", w=6, seed=1101)]
    for i, (ang, col) in enumerate(((20, "#d9b44a"), (-25, "#b8bec8"))):
        r = math.radians(ang)
        cx, cy = 28 * math.sin(r), 28 * math.cos(r)
        body = [(cx - 14, cy, 1), (cx + 14, cy, 1), (cx + 10, cy + 40, 1), (cx - 10, cy + 40, 1)]
        blade = [(cx - 6, cy + 40, 1), (cx + 6, cy + 40, 1), (cx + 6, cy + 120, 1), (cx + 14, cy + 112, 1), (cx + 6, cy + 100, 1),
                 (cx + 14, cy + 90, 1), (cx + 6, cy + 82, 1), (cx - 6, cy + 120, 1)]
        g = shape(body, col, "", w=3.4, seed=1102 + i) + shape(blade, col, "", w=3, seed=1104 + i)
        o.append(tf(g, 0, 0, 1.0, ang))
    return tf("".join(o), x, y, k, rot)


def headphones(x, y, k=1.0, rot=0.0):
    """Наушники: дуга и две чашки (центр дуги снизу в (x, y))."""
    o = [line([(-70, 20), (-60, -50), (0, -80), (60, -50), (70, 20)], 14, "#2a2d36", taper=0, wmin=1, seed=1201)]
    for s_ in (-1, 1):
        o.append(shape(lib.rrect(s_ * 70 - 24, 0, s_ * 70 + 24, 70, 18), "#e2453a", "", w=4, seed=1202 + s_))
    return tf("".join(o), x, y, k, rot)


def badge(x, y, k=1.0, rot=0.0, cord=True):
    """Пропуск на шнурке: карточка без надписей (фото-квадрат и полоски), шнурок вверх петлёй."""
    o = []
    if cord:
        o.append(line([(-40, 0), (-55, -120), (0, -170), (55, -120), (40, 0)], 6, "#4f7bb0", taper=0, wmin=1, seed=1301))
    o.append(shape(lib.rrect(-55, 0, 55, 140, 10), "#ffffff", blob(lib.rect_pts(-40, 20, 0, 70), "#9fc0e8")
                   + blob(lib.rect_pts(10, 30, 42, 40), "#c9ccd6") + blob(lib.rect_pts(10, 52, 42, 62), "#c9ccd6")
                   + blob(lib.rect_pts(-40, 92, 42, 104), "#4f7bb0"), w=4, seed=1302))
    return tf("".join(o), x, y, k, rot)


def watering_can(x, y, k=1.0, rot=0.0):
    """Лейка (центр ручки в (x, y)): бочок, носик вперёд-влево."""
    o = [shape(lib.rrect(-60, 20, 70, 130, 24), "#6f9a5a", "", w=4, seed=1401)]
    o.append(shape([(-60, 60, 1), (-170, -10, 1), (-178, 6, 1), (-60, 95, 1)], "#6f9a5a", "", w=4, seed=1402))
    o.append(shape(ellipse_pts(-176, -2, 14, 22, 10, rot=-40), "#5a8248", "", w=3, seed=1403))
    o.append(line([(-20, 22), (10, -20), (60, -10), (70, 30)], 9, "#5a8248", taper=0, wmin=1, seed=1404))
    return tf("".join(o), x, y, k, rot)


def bag(x, y, k=1.0, strap=True):
    """Сумка через плечо (низ по центру в (x, y))."""
    o = [shape(lib.rrect(-120, -170, 120, 0, 26), "#8a5a3c", shape(lib.rrect(-120, -170, 120, -90, 26), "#a06b48", "", w=3, seed=1502)
                   + blob(lib.rect_pts(-14, -100, 14, -76), "#d9b44a"), w=4.4, seed=1501)]
    if strap:
        o.append(line([(-100, -150), (-60, -300), (60, -300), (100, -150)], 8, "#6e4a2c", taper=0, wmin=1, seed=1503))
    return tf("".join(o), x, y, k)


def cat_on_bag(x, t, st=None, k=.5):
    """Сумка на полу и кот на ней (рамка кота регистрирует cat())."""
    o = bag(x, FLR, 1.0, strap=False)
    s = dict(squint=.8, smile=.8, tail=8 * math.sin(t * 2))
    s.update(st or {})
    o += cat(x - 20, FLR - 150, k, t, s)
    layout.item("сумка", (x - 120, FLR - 170, x + 120, FLR))
    return o


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Утро: Дима с сумкой через плечо бежит к двери, часы 8:30 трясутся, кот на коврике у двери таращится."""
    P = hall(t, "morning")
    o = [P["svg"], P["fg"]]
    o.append(wall_clock(t, 8, 30, 1.25, shake_=6, flash=.4 + .4 * bump(t, HIT, .04, .3)))
    o.append(cat(DOOR_X + 150, FLR + 30, .48, t, dict(look=(-.9, -.2), perk=1.0, tilt=8 * math.sin(t * 5), tail=16 * math.sin(t * 7))))
    u = ease_out(clamp((t + .4) / .9))
    x = 160 + 260 * u
    f = people.dima82_run(x, HIPY(DK), DK, (t * 2.4) % 1, t=t, boot=False, sandwich=False, socks=None)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(bag(hx - 120, hy + 560, .8, strap=False))
    o.append(fx.sweat(hx - 80, hy - 30, t, -1.0, dur=9.0, k=1.1))
    o.append(PR.speed_arcs(hx - 260, hy + 300, 1.2, 1.0, t, seed=3, n=3, ang=180))
    if mark:
        layout.prop("Дима и часы", camera.union([hero_box(), (CLK[0] - 100, CLK[1] - 100, CLK[0] + 100, CLK[1] + 100)]))
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима мчится к двери, часы 8:30."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 520, 820, .98, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt), t, T0("s20"), T1("s20"), HIT, 520, 820, .98)


# ───────────── завязка ─────────────
def frame_s02(t):
    """«в восемь тридцать»: Дима тычет пальцем в часы 8:30, часы подскакивают."""
    a, b = T0("s02"), T1("s02")
    P = hall(t, "morning")
    hit = bump(t, W(5), .05, .25)
    o = [P["svg"], P["fg"], wall_clock(t, 8, 30, 1.3, shake_=3 + 8 * hit, flash=hit)]
    tgt = (CLK[0] + 60 - 20 * hit, CLK[1] + 40)
    f = pose.reach(lambda arms: dstand(CLK[0] + 330, t, "panic82", "d82_rest", flip=True, arms=arms), n=tgt, flip=True)
    o.append(f["svg"])
    o.append(bag(f["head"][0] + 60, FLR - 440, .8, strap=False))
    hx, hy = f["head"]
    o.append(fx.exclaim(hx - 40, hy - 220, t, W(5), dur=1.0, k=.9))
    layout.prop("часы 8:30", (CLK[0] - 110, CLK[1] - 110, CLK[0] + 110, CLK[1] + 110))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(5), 8)
    return view("".join(o), 600 + 20 * u + dx, 900 + dy, 1.0 + .06 * u, 0, t=t)


def frame_s03(t):
    """«а вышел в девять десять»: дверь распахивается, Дима вылетает в неё, часы уже 9:10 вспыхивают, пот."""
    a, b = T0("s03"), T1("s03")
    aj = ease_out(ramp(t, a, .3))
    P = hall(t, "morning", ajar=aj)
    fl = bump(t, W(10), .05, .6)
    o = [P["svg"], P["fg"], wall_clock(t, 9, 10, 1.3, shake_=6 * fl, flash=fl)]
    u = ease_io(ramp(t, a, b - a))
    x = 420 + 330 * u
    f = people.dima82_run(x, HIPY(DK), DK, (t * 2.6) % 1, t=t, boot=False, sandwich=False, socks=None)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 80, hy - 20, t, a, dur=3.0, k=1.2))
    o.append(fx.exclaim(hx + 60, hy - 220, t, W(10), dur=1.0, k=1.0))
    layout.prop("часы 9:10", (CLK[0] - 110, CLK[1] - 110, CLK[0] + 110, CLK[1] + 110))
    dx, dy = fx.shake(t, W(10), 9)
    return view("".join(o), 600 + 40 * u + dx, 900 + dy, .98 + .05 * u, 0, t=t)


def frame_s04(t):
    """«Сначала десять минут искал ключи»: Дима роется в куртке на вешалке, через плечо летят шарф и перчатка."""
    a, b = T0("s04"), T1("s04")
    P = hall(t, "morning")
    A = P["a"]
    rx, ry = A["rack"]
    o = [P["svg"], P["fg"], wall_clock(t, 8, 45, 1.1)]
    dig = (rx + 40 + 40 * math.sin(t * 22), ry + 260 + 30 * math.sin(t * 17))
    f = pose.reach(lambda arms: dstand(rx + 300, t, "panic82", "d82_rest", flip=True, arms=arms), n=dig,
                   f=(rx + 60 + 30 * math.sin(t * 19 + 1), ry + 300), flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    for i, t0 in enumerate((a + .2, W(15))):
        q = ramp(t, t0, .7)
        if 0 < q < 1:
            px = rx + 80 + 520 * q
            py = ry + 250 - 420 * math.sin(math.pi * q) + 200 * q
            if i == 0:
                o.append(tf(shape(lib.band([(-90, 0), (90, 10)], 40, 34), "#e2453a", "", w=4, seed=1601), px, py, 1.0, 400 * q))
            else:
                o.append(tf(shape(lib.rrect(-30, -40, 30, 40, 16), "#4f7bb0", "", w=4, seed=1602), px, py, 1.0, -500 * q))
    o.append(fx.sweat(hx + 60, hy - 30, t, a, dur=3.0, k=1.1))
    layout.prop("вешалка с курткой", (rx - 210, ry - 50, rx + 210, ry + 420))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(15), 7)
    return view("".join(o), 460 + 20 * u + dx, 920 + dy, 1.0 + .07 * u, 0, t=t)


def frame_s05(t):
    """«а они торчали в двери»: вставка — замок двери крупно, в скважине висят ключи и качаются; рука Димы влетает и
    застывает; на «двери» — вспышка."""
    a, b = T0("s05"), T1("s05")
    o = [rect(-1400, -1400, 2600, 2900, "#c99a6b")]
    for i in range(-3, 6):
        o.append(line([(i * 260 + 60, -200), (i * 260 + 60, 2200)], 4, "#a87a4e", taper=0, wmin=1, seed=1700 + i))
    o.append(shape(lib.rrect(240, 300, 840, 1500, 30), "#d4a878", "", w=6, seed=1710))
    o.append(shape(lib.rrect(480, 640, 620, 1180, 30), "#b8bec8", blob(ellipse_pts(550, 760, 26, 26, 14), "#2a2d36")
                   + blob(lib.rect_pts(540, 760, 560, 830), "#2a2d36"), w=5, seed=1711))
    o.append(shape(lib.rrect(600, 940, 860, 1000, 26), "#d9b44a", "", w=5, seed=1712))
    sw = 26 * math.sin(t * 9) * (1 - .6 * ramp(t, a, b - a)) + 10 * bump(t, W(19), .03, .3)
    o.append(keys(550, 800, 2.2, sw))
    o.append(PR.sparkles(560, 960, 1.6, bump(t, W(19), .05, .6), t, seed=7, n=5, r=220))
    hu = .9 + .1 * ease_out(ramp(t, a, .35))                   # рука уже в кадре на старте плана
    hx, hy = -300 + 560 * hu, 1260
    o.append(shape(lib.band([(hx - 700, hy + 120), (hx - 120, hy + 40)], 170, 130), "#d9a441", "", w=5, seed=1720))
    o.append(shape(lib.band([(hx - 140, hy + 50), (hx + 10, hy + 10)], 120, 84), "#ecc4a2", "", w=5, seed=1721))
    o.append(shape(lib.band([(hx, hy + 14), (hx + 60, hy - 10)], 36, 30), "#f2d2b6", "", w=4, seed=1722))
    if t >= W(19):
        o.append(fx.exclaim(800, 560, t, W(19), dur=1.2, k=1.3))
    layout.prop("ключи в замке", (360, 640, 760, 1300))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(19), 10)
    return view("".join(o), 560 + dx, 1000 + dy, 1.0 + .12 * u, -1.5 * u, bg="#c99a6b", t=t)


def frame_s06(t):
    """«Потом вернулся за наушниками»: Дима у двери разворачивается и хватает наушники с полки у зеркала, надевает."""
    a, b = T0("s06"), T1("s06")
    P = hall(t, "morning")
    A = P["a"]
    mx, my = A["mirror"]
    sx, sy = mx + 130, my + 170                         # полочка под зеркалом
    o = [P["svg"], P["fg"], wall_clock(t, 8, 55, 1.1)]
    o.append(shape(lib.rect_pts(sx - 120, sy, sx + 120, sy + 18), "#a8774a", "", w=3.4, seed=1801))
    grab = W(25)
    if t < W(23):
        f = dstand(DOOR_X - 150, t, "rush82", "d82_rest")
        o.append(f["svg"])
        o.append(headphones(sx, sy - 10, 1.0))
    elif t < grab:
        u = ease_io(ramp(t, W(23), grab - W(23)))
        x = DOOR_X - 150 - (DOOR_X - 150 - (sx + 250)) * u
        f = people.dima82_run(x, HIPY(DK), DK, (t * 2.6) % 1, t=t, boot=False, sandwich=False, socks=None, flip=True)
        o.append(f["svg"])
        o.append(headphones(sx, sy - 10, 1.0))
    else:
        f = pose.reach(lambda arms: dstand(sx + 250, t, "proud82", "d82_rest", flip=True, arms=arms),
                       n=(sx + 10, sy - 30 - 260 * ramp(t, grab + .15, .3)), flip=True)
        o.append(f["svg"])
        hx, hy = f["head"]
        q = ramp(t, grab + .15, .3)
        o.append(headphones(sx + (hx - sx) * q, sy - 10 + (hy + 30 - sy) * q, 1.0 + .5 * q))
        o.append(fx.sparks(hx, hy - 120, t, grab + .4, dur=.6, k=.7, seed=3))
    layout.prop("наушники на полке", (sx - 130, sy - 120, sx + 130, sy + 20))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, grab, 6)
    return view("".join(o), 560 + 30 * u + dx, 920 + dy, .98 + .05 * u, 0, t=t)


# ───────────── лестница ─────────────
STEP_W, STEP_H = 150.0, 70.0


def stairs(t):
    """Лестница подъезда: стена с панелью, окно, почтовые ящики, ступени снизу слева вверх направо, перила с балясинами,
    цветок на подоконнике. Возвращает svg и функцию «пол под x»."""
    o = [rect(-1400, -1400, 2600, 2900, "#dfe6d6"), rect(-1400, 900, 2600, 2900, "#a9c2a0")]
    o.append(line([(-1400, 900), (2600, 900)], 4, seed=1900))
    o.append(PR.window(880, 760, 300, 380, mode="day", t=t, seed=19, curtain=False))
    o.append(PR.houseplant(960, 760, .5, t=t, seed=4))
    for i in range(3):
        for j in range(2):
            o.append(shape(lib.rect_pts(60 + 110 * i, 520 + 90 * j, 160 + 110 * i, 600 + 90 * j), "#8fa7c9",
                           blob(lib.rect_pts(80 + 110 * i, 540 + 90 * j, 140 + 110 * i, 550 + 90 * j), "#2a2d36"), w=3, seed=1910 + i * 2 + j))
    o.append(PL.picture(560, 560, 2, seed=1920))

    def floor_at(x):
        n = int(clamp((x + 300) / STEP_W, 0, 11))
        return 1800 - STEP_H * n
    pts = []
    for n in range(12):
        x0 = -300 + STEP_W * n
        y = 1800 - STEP_H * n
        o.append(shape(lib.rect_pts(x0, y, x0 + STEP_W + 4, 2400), "#c9c4b8", line([(x0, y + 6), (x0 + STEP_W, y + 6)], 3, "#e8e1d4",
                                                                                   taper=0, wmin=1, seed=1930 + n), w=3.4, seed=1950 + n))
        pts.append((x0 + 20, y - 240))
        o.append(line([(x0 + 20, y), (x0 + 20, y - 240)], 4, "#6e4a2c", taper=0, wmin=1, seed=1970 + n))
    o.append(line(pts, 10, "#8a5a3c", taper=0, wmin=1, seed=1990))
    return "".join(o), floor_at


def frame_s07(t):
    """«На лестнице понял, что забыл телефон»: Дима в наушниках замер на ступеньке, хлопает себя по карманам, а телефон —
    у него в руке; «?» на «телефон»."""
    a, b = T0("s07"), T1("s07")
    bg_, floor_at = stairs(t)
    o = [bg_]
    x = 560
    fl = floor_at(x)
    stop = W(28)
    if t < stop:
        f = people.dima82_walk(x - 120 + 120 * ramp(t, a - .5, stop - a + .5), fl - (people.LEG_LEN - 12) * DK - 6, DK, (t * 1.6) % 1,
                               t=t, expr="calm82", mug=False)
        o.append(f["svg"])
        hx, hy = f["head"]
    else:
        pat = .5 + .5 * math.sin(t * 16)
        f = pose.reach(lambda arms: stand(x, t, "panic82", "d82_hold", k=DK, fl=fl, arms=arms),
                       f=(x - 60, fl - 560 - 40 * pat))
        o.append(f["svg"])
        hx, hy = f["head"]
        px, py = f["hold"]
        o.append(mini_phone(px + 6, py + 10, .75, rot=-10, screen="#9fc0e8"))
        layout.item("телефон", (px - 40, py - 60, px + 50, py + 80))
        o.append(fx.question(hx + 120, hy - 200, t, W(30), dur=1.4, k=1.0))
    o.append(headphones(hx, hy + 30, 1.5))
    layout.prop("Дима на лестнице", hero_box())
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(31), 7)
    return view("".join(o), 600 + 20 * u + dx, fl - 560 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s08(t):
    """«а телефон был у него в руке»: ближе — Дима поднимает руку, телефон в ней светится, на «руке» он хохочет."""
    a, b = T0("s08"), T1("s08")
    bg_, floor_at = stairs(t)
    x = 560
    fl = floor_at(x)
    lift = ease_out(ramp(t, a, W(36) - a))
    rel = t >= W(38)
    hx0 = x + 46 * DK
    f = pose.reach(lambda arms: stand(x, t, "laugh82" if rel else "wow82", "d82_rest", k=DK, fl=fl, arms=arms),
                   n=(hx0 + 160, fl - 560 - 300 * lift))
    o = [bg_, f["svg"]]
    hx, hy = f["head"]
    px, py = f["wrist"]["n"] if isinstance(f.get("wrist"), dict) else (hx0 + 160, fl - 860)
    o.append(PR.glow(px + 20, py - 50, 160, .4 + .4 * bump(t, W(38), .05, .5), "#dde8ff"))
    o.append(mini_phone(px + 20, py - 50, .7, rot=10, screen="#9fc0e8"))
    layout.item("телефон в руке", (px - 40, py - 150, px + 80, py + 40))
    o.append(headphones(hx, hy + 30, 1.5))
    o.append(fx.exclaim(px + 120, py - 200, t, W(38), dur=1.0, k=1.0))
    layout.prop("телефон в руке", (px - 60, py - 160, px + 100, py + 50), text_ok=False)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(38), 8)
    return view("".join(o), hx + 60 + dx, hy + 260 + dy, 1.35 + .06 * u, 0, t=t)


# ───────────── снова дома ─────────────
def frame_s09(t):
    """«Вернулся за пропуском»: Дима в наушниках снимает пропуск с крючка вешалки и надевает на шею."""
    a, b = T0("s09"), T1("s09")
    P = hall(t, "morning")
    A = P["a"]
    rx, ry = A["rack"]
    hook = (rx + 150, ry + 120)
    o = [P["svg"], P["fg"], wall_clock(t, 9, 0, 1.1)]
    put = W(41) + .1
    q = ease_io(ramp(t, put, .35))
    f = pose.reach(lambda arms: dstand(rx + 420, t, "rush82" if q < 1 else "proud82", "d82_rest", flip=True, arms=arms),
                   n=(hook[0] + 10, hook[1] + 40) if t < put else None, flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy + 30, 1.5))
    bx = hook[0] + (hx + 10 - hook[0]) * q
    by = hook[1] + 170 * (1 - q) + (hy + 330 - hook[1]) * q
    o.append(badge(bx, by - 170 * (1 - q), .9 + .2 * q, rot=-8 * (1 - q), cord=True))
    layout.item("пропуск", (bx - 60, by - 200, bx + 60, by + 130))   # карточка без шнурка
    layout.prop("вешалка с пропуском", (rx - 210, ry - 50, rx + 210, ry + 420))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, put, 6)
    return view("".join(o), 520 + 20 * u + dx, 920 + dy, 1.0 + .05 * u, 0, t=t)


PLANT = (1010.0, FLR)


def frame_s10(t):
    """«и заодно полил цветок»: Дима с лейкой поливает цветок у двери, цветок расправляет листья."""
    a, b = T0("s10"), T1("s10")
    P = hall(t, "morning")
    o = [P["svg"], P["fg"], wall_clock(t, 9, 5, 1.1)]
    perk = ease_out(ramp(t, W(44), .6))
    o.append(PR.houseplant(PLANT[0], PLANT[1], 1.15, droop=1.0, perk=perk, t=t, seed=7))
    o.append(PR.sparkles(PLANT[0], PLANT[1] - 400, 1.3, bump(t, W(45), .05, .6), t, seed=8, n=4, r=200))
    tilt = ease_out(ramp(t, a, .3))
    f = dstand(PLANT[0] - 360, t, "calm_smile", "d82_mug", k=DK)
    o.append(f["svg"])
    hx_, hy_ = f["hold"]
    r = 35 * tilt
    cx_, cy_ = hx_ + 20, hy_ + 10
    o.append(f'<g transform="translate({cx_:.1f} {cy_:.1f}) rotate({r:.1f}) scale(-1 1)">{watering_can(0, 0, 1.0)}</g>')
    tipx = cx_ + 176 * math.cos(math.radians(r)) + 2 * math.sin(math.radians(r))
    tipy = cy_ + 176 * math.sin(math.radians(r)) - 2 * math.cos(math.radians(r))
    layout.item("лейка", (cx_ - 80, cy_ - 40, tipx + 30, cy_ + 140))
    if tilt > .5:
        for i in range(6):
            ph = (t * 3 + i / 6) % 1
            o.append(blob(ellipse_pts(tipx + 30 * ph, tipy + 300 * ph, 7, 11, 8), "#8fc6ee"))
    hx, hy = f["head"]
    o.append(headphones(hx, hy + 30, 1.5))
    o.append(badge(hx + 10, hy + 330, 1.0))
    layout.prop("цветок", (PLANT[0] - 170, PLANT[1] - 520, PLANT[0] + 170, PLANT[1]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 760 + 20 * u, 930, 1.0 + .05 * u, 0, t=t)


BAGX = 980.0


def frame_s11(t):
    """«А кот всё это время»: Дима носится туда-сюда по прихожей, а кот неподвижно сидит на его сумке у двери."""
    a, b = T0("s11"), T1("s11")
    P = hall(t, "morning")
    o = [P["svg"], P["fg"], wall_clock(t, 9, 8, 1.1)]
    o.append(cat_on_bag(BAGX, t, dict(look=(-.6, 0), squint=.6)))
    ph = (t - a) * 2.2
    x = 540 + 210 * math.sin(math.pi * ph)
    goes_left = math.cos(math.pi * ph) < 0
    f = people.dima82_run(x, HIPY(DK), DK, (t * 3) % 1, t=t, boot=False, sandwich=False, socks=None, flip=goes_left)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy + 30, 1.5))
    o.append(PR.speed_arcs(hx + (200 if goes_left else -200), hy + 300, 1.1, 1.0, t, seed=5, n=3, ang=0 if goes_left else 180))
    layout.prop("кот на сумке", (BAGX - 160, FLR - 360, BAGX + 140, FLR))
    return view("".join(o), 600, 920, .9, 0, t=t)


def frame_s12(t):
    """«спокойно сидел на его сумке»: ближе — кот на сумке довольно жмурится, хвост покачивается, сердечко."""
    a, b = T0("s12"), T1("s12")
    P = hall(t, "morning")
    o = [P["svg"], P["fg"]]
    o.append(cat_on_bag(BAGX, t, dict(squint=1.0, smile=1.0, tail=12 * math.sin(t * 2.5)), k=.62))
    o.append(fx.heart(BAGX - 40, FLR - 520, t, W(55), dur=1.2, k=1.0))
    layout.prop("кот на сумке", (BAGX - 160, FLR - 420, BAGX + 160, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), BAGX - 40, FLR - 300, 1.9 + .1 * u, 0, t=t)


# ───────────── решение ─────────────
STOOL_X = DOOR_X - 330.0


def basket_on_stool(t, n_in=0, drop_t=(), pre=""):
    """Табурет у двери с корзинкой; в ней первые n_in предметов (ключи, наушники, пропуск)."""
    sy = FLR - 300 * .8
    o = [PR.stool(STOOL_X, sy, .8, seed=7), PR.basket(STOOL_X, sy + 4, .75, seed=2)]
    rx, ry = PR.basket_rim(STOOL_X, sy + 4, .75)
    items = [lambda d: keys(rx - 50, ry - 10 - d, .9, -20), lambda d: headphones(rx + 30, ry - 20 - d, .8, 15),
             lambda d: badge(rx + 70, ry - 60 - d, .6, 10, cord=False)]
    for i in range(min(3, n_in)):
        d = 120 * (1 - ease_out(ramp(t, drop_t[i] if i < len(drop_t) else -9, .2))) if drop_t else 0
        o.append(items[i](d))
    return "".join(o), (rx, ry)


def frame_s13(t):
    """«Теперь с вечера Дима»: вечер в прихожей, лампа, Дима идёт к двери с ключами, наушниками и пропуском в руках;
    корзинка на табурете у двери."""
    a, b = T0("s13"), T1("s13")
    P = hall(t, "evening")
    o = [P["svg"], dark(.28), PR.glow(540, 500, 600, .35, "#ffd58a")]
    bs, rim = basket_on_stool(t)
    o.append(bs)
    u = ease_io(ramp(t, a - .2, b - a + .2))
    x = 280 + (STOOL_X - 300 - 280) * u
    f = dstand(x, t, "calm_smile", "d82_hold", k=DK)
    o.append(f["svg"])
    px, py = f["hold"]
    o.append(keys(px - 20, py - 20, .8, 10) + headphones(px + 40, py - 40, .7) + badge(px + 20, py + 10, .5, cord=False))
    layout.item("вещи в руках", (px - 70, py - 90, px + 100, py + 90))
    o.append(cat(DOOR_X + 160, FLR + 30, .45, t, dict(look=(-.9, -.2), smile=.6, tail=12 * math.sin(t * 3))))
    layout.prop("корзинка у двери", (STOOL_X - 130, FLR - 400, STOOL_X + 130, FLR))
    return view("".join(o), 560 + 40 * u, 930, 1.0 + .04 * u, 0, t=t)


def frame_s14(t):
    """«кладёт ключи, наушники и пропуск»: Дима кладёт их в корзинку по одному, точно на каждое слово."""
    a, b = T0("s14"), T1("s14")
    P = hall(t, "evening")
    o = [P["svg"], dark(.28), PR.glow(540, 500, 600, .35, "#ffd58a")]
    drops = (W(61), W(62), W(64))
    n = sum(1 for q in drops if t >= q)
    bs, (rx, ry) = basket_on_stool(t, n, drops)
    o.append(bs)
    nxt = drops[min(n, 2)]
    reach_y = ry - 60 - 40 * (1 - bump(t, nxt, .1, .2))
    f = pose.reach(lambda arms: dstand(STOOL_X - 300, t, "focus" if n < 3 else "proud82", "d82_hold", k=DK, arms=arms),
                   n=(rx - 20 + 40 * n, reach_y))
    o.append(f["svg"])
    if n < 3:
        px, py = f["hold_f"] if f.get("hold_f") else f["hold"]
        rest = [keys(px, py, .7, 0), headphones(px + 30, py - 20, .6), badge(px + 10, py + 20, .45, cord=False)][n:]
        o.append("".join(rest))
    o.append(fx.sparks(rx, ry - 80, t, drops[-1], dur=.8, k=.8, seed=4))
    layout.prop("корзинка", (rx - 160, ry - 140, rx + 160, FLR))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, nxt, 5)
    return view("".join(o), STOOL_X - 80 + dx, 960 + dy, 1.12 + .05 * u, 0, t=t)


def frame_s15(t):
    """«в одну корзинку у двери»: вставка — корзинка у двери крупно, ключи, наушники, пропуск в ней; кот трогает лапой."""
    a, b = T0("s15"), T1("s15")
    P = hall(t, "evening")
    o = [P["svg"], dark(.2), PR.glow(STOOL_X, FLR - 400, 500, .35, "#ffd58a")]
    bs, (rx, ry) = basket_on_stool(t, 3)
    o.append(bs)
    cx_ = STOOL_X + 230
    st = dict(look=(-.8, -.4), smile=.8, tail=12 * math.sin(t * 3))
    st.update(pose.paw(cx_, FLR, .5, (rx + 120, ry - 30 + 10 * math.sin(t * 8)), side="l"))
    o.append(cat(cx_, FLR, .5, t, st))
    o.append(PR.sparkles(rx, ry - 120, 1.4, bump(t, W(67), .05, .6), t, seed=6, n=5, r=200))
    layout.prop("корзинка", (rx - 160, ry - 140, rx + 160, FLR))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(67), 6)
    return view("".join(o), STOOL_X + 80 + dx, FLR - 300 + dy, 1.6 + .1 * u, 0, t=t)


def frame_s16(t):
    """«Утром берёт корзинку и выходит в восемь тридцать»: утро, Дима берёт корзинку с табурета, дверь открывается, он
    шагает к ней; часы 8:30 вспыхивают на «восемь тридцать»."""
    a, b = T0("s16"), T1("s16")
    aj = ease_io(ramp(t, W(73), .4))
    P = hall(t, "morning", ajar=aj)
    fl = bump(t, W(76), .05, .7)
    o = [P["svg"], P["fg"], wall_clock(t, 8, 30, 1.25, flash=fl)]
    o.append(fx.sparks(CLK[0], CLK[1], t, W(76), dur=.9, k=1.0, seed=5))
    take = W(71) + .1
    sy = FLR - 300 * .8
    o.append(PR.stool(STOOL_X, sy, .8, seed=7))
    if t < take:
        bs, (rx, ry) = basket_on_stool(t, 3)
        o.append(bs)
        f = pose.reach(lambda arms: dstand(STOOL_X - 250, t, "calm_smile", "d82_rest", k=DK, arms=arms), n=(rx - 60, ry - 20))
        o.append(f["svg"])
    else:
        w = ease_io(ramp(t, take, b - take))
        x = STOOL_X - 250 + 380 * w
        f = people.dima82_walk(x, HIPY(DK), DK, (t * 1.5) % 1, t=t, expr="proud82", mug=False) if w < .99 else dstand(x, t, "proud82",
                                                                                                                   "d82_hold")
        o.append(f["svg"])
        hx, hy = f["head"]
        o.append(PR.basket(hx + 170, hy + 620, .5, seed=2) + keys(hx + 150, hy + 520, .5) + headphones(hx + 190, hy + 515, .45))
    hx, hy = f["head"]
    o.append(badge(hx + 10, hy + 330, 1.0))
    o.append(cat(DOOR_X + 170, FLR + 30, .45, t, dict(look=(-.9, -.2), smile=.8, tail=12 * math.sin(t * 3))))
    layout.prop("Дима выходит", hero_box())
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(76), 6)
    return view("".join(o), 600 + 30 * u + dx, 920 + dy, .98 + .04 * u, 0, t=t)


def frame_s17(t):
    """«а кот машет ему лапой»: дверь открыта, Дима в проёме с корзинкой машет в ответ, кот у порога машет лапой."""
    a, b = T0("s17"), T1("s17")
    P = hall(t, "morning", ajar=1.0)
    o = [P["svg"], P["fg"], wall_clock(t, 8, 30, 1.1)]
    wave = .5 + .5 * math.sin(t * 12)
    f = pose.reach(lambda arms: dstand(DOOR_X + 40, t, "laugh82", "d82_rest", flip=True, arms=arms),
                   n=(DOOR_X - 300 + 30 * wave, HIPY(DK) - 760 - 30 * wave), flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(badge(hx - 10, hy + 330, 1.0))
    cx_ = DOOR_X - 300
    st = dict(look=(.8, -.3), smile=1.0, tail=16 * math.sin(t * 5), paw=.6 + .4 * ramp(t, W(80) - .2, .2), paw_dx=40 + 40 * wave)
    o.append(cat(cx_, FLR + 20, .6, t, st))
    o.append(fx.heart(cx_ + 20, FLR - 330, t, W(80), dur=1.2, k=.9))
    layout.prop("кот машет", (cx_ - 100, FLR - 230, cx_ + 140, FLR + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640 + 20 * u, 930, 1.0 + .05 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно с первого кадра; Дима слева, кот прыгает к нему."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«каждое утро возвращаешься домой по три раза»: Дима влетает обратно в дверь, тормозит, кот на коврике закатывает
    глаза и качает головой; на «три раза» — тряска."""
    a, b = T0("s19"), T1("s19")
    aj = 1.0 - ease_io(ramp(t, W(92), .4))
    P = hall(t, "morning", ajar=aj)
    o = [P["svg"], P["fg"], wall_clock(t, 8, 50, 1.1)]
    u = ease_out(ramp(t, a, W(91) - a))
    x = DOOR_X - 80 - 400 * u
    if u < .99:
        f = people.dima82_run(x, HIPY(DK), DK, (t * 2.6) % 1, t=t, boot=False, sandwich=False, socks=None, flip=True)
    else:
        f = dstand(x, t, "panic82", "d82_shrug", flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 70, hy - 20, t, a + .2, dur=2.0, k=1.1))
    o.append(cat(DOOR_X + 160, FLR + 30, .5, t, dict(look=(0, -.8), squint=.6, tilt=10 * math.sin(t * 6), tail=10 * math.sin(t * 3))))
    layout.prop("Дима влетает обратно", hero_box())
    dx, dy = fx.shake(t, W(93), 9)
    return view("".join(o), x + 200 + dx, 920 + dy, .98 + .04 * ramp(t, a, b - a), 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
