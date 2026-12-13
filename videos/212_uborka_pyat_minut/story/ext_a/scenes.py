"""Рилс 212 «УБОРКА НА 5 МИНУТ, ПРОШЛО 4 ЧАСА» (вид Х, комедия): все планы. frame(sid, t) -> SVG 1080×1920, t — время
ролика. Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Место одно — комната Димы, снятая с разных точек: слева стол с ящиком и картиной, в середине кровать под окном и часы
на стене, справа шкаф, ещё правее зеркало в рост. Абсурд нарастает: альбом → шкаф → школьная куртка у зеркала → гора
вещей на кровати до потолка → кот спит в пустом шкафу. Решение: кухонный таймер и одна полка; итог — кот спит на
чистой полке. Дима целиком и в действии везде, кроме двух вставок (альбом крупно по пояс, таймер). Числа — только из
речи («15» на таймере); печатных надписей на рисунках нет."""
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
FL = PL.FLOOR                 # пол (1500)
DK = .78                      # Дима в полный рост
CLOTH = ("#e2453a", "#4f7bb0", "#6f9a5a", "#f2c14e", "#8a5aa0", "#ffffff", "#f08a5d")
WALL_C, FLOOR_C = "#f1dccb", "#c6a77c"
BED = (440.0, FL, 1.25)       # кровать (низ ножек), изголовье слева
MAT = FL - 118 * BED[2]       # верх матраса
WIN = (520.0, 960.0)          # окно над кроватью (центр низа рамы)
CLK = (170.0, 650.0)          # часы на стене над изголовьем
DESK = (-520.0, FL - 20 - 360)  # стол: центр переднего края крышки
WX, WK = 1230.0, .9           # шкаф: центр и масштаб
WTOP = FL - 860 * WK          # верх корпуса шкафа
MX = 1730.0                   # зеркало в рост
HOOK_CAM = (470, 900, .95)


# ───────────── общие помощники ─────────────
def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def probe(fn):
    """Нарисовать без регистрации рамок (отражение в зеркале)."""
    n0 = len(layout.REG["world"])
    f = fn()
    del layout.REG["world"][n0:]
    return f


def hipy(k=DK):
    return FL - (people.LEG_LEN - 12) * k - 6


def dstand(x, t, expr="calm82", pose_="d82_rest", k=DK, **kw):
    return stand(x, t, expr, pose_, k=k, fl=FL, **kw)


def dreach(x, t, expr, n=None, f=None, pose_="d82_rest", k=DK, **kw):
    return pose.reach(lambda arms: dstand(x, t, expr, pose_, k=k, arms=arms, **kw), n=n, f=f)


def popu(t, t0, d=.28):
    if t < t0:
        return 0.0
    q = clamp((t - t0) / d)
    return ease_out(q) * (1 + .18 * math.sin(math.pi * q))


# ───────────── предметы ─────────────
def garment(x, y, k, col, kind=0, rot=0.0, seed=0):
    """Вещь: 0 — футболка, 1 — свёрнутая стопкой вещь, 2 — штаны."""
    if kind == 0:
        pts = [(-60, -50, 1), (-20, -60), (20, -60), (60, -50, 1), (90, -10, 1), (60, 10, 1), (50, -10, 1), (50, 60, 1), (-50, 60, 1),
               (-50, -10, 1), (-60, 10, 1), (-90, -10, 1)]
        inn = line([(-18, -58), (0, -44), (18, -58)], 3, lib.mul(col, (.7, .7, .7)), seed=seed + 1)
    elif kind == 1:
        pts = lib.rrect(-70, -22, 70, 22, 10)
        inn = line([(-60, 0), (60, 2)], 3, lib.mul(col, (.75, .75, .75)), seed=seed + 1)
    else:
        pts = [(-40, -60, 1), (40, -60, 1), (46, 60, 1), (10, 60, 1), (0, -10, 1), (-10, 60, 1), (-46, 60, 1)]
        inn = line([(0, -60), (0, -12)], 3, lib.mul(col, (.75, .75, .75)), seed=seed + 1)
    return tf(shape(pts, col, inn, w=4, seed=seed), x, y, k, rot)


def wall_clock(t, hh, mm, k=1.0, shake_=0.0, flash=0.0, spin=0.0):
    """Часы на стене (без цифр). spin — стрелки ещё докручиваются (0…1 — сколько осталось)."""
    ah, am = PR.clock_hm(hh, mm)
    ah -= 120 * spin
    am -= 1440 * spin
    x, y = CLK
    o = PR.glow(x, y, 200 * k, .6 * flash, "#ffe9a8") if flash > .01 else ""
    o += tf(PR.clock(0, 0, 85 * k * (1 + .15 * flash), ah, am, seed=3), x, y, 1.0, shake_ * math.sin(t * 40))
    return o


def rag(x, y, k=1.0, rot=0.0):
    """Жёлтая тряпка, комком в руке (центр в (x, y))."""
    pts = [(-60, -30), (-10, -50), (50, -40), (70, 10), (40, 50), (-20, 40), (-70, 20)]
    inn = line([(-40, -10), (0, 10), (40, -6)], 3, "#c9a227", seed=2101) + line([(-30, 22), (20, 28)], 3, "#c9a227", seed=2102)
    return tf(shape(pts, "#f2c14e", inn, w=4, seed=2100), x, y, k, rot)


def trash_bag(x, y, k=1.0, rot=0.0):
    """Мусорный пакет (горловина-завязка в (x, y), висит вниз)."""
    body = [(-20, 10), (-90, 80), (-110, 180), (-70, 250), (60, 250), (105, 180), (85, 80), (20, 10)]
    inn = blob(ellipse_pts(-40, 140, 22, 50, 10), "#4a5060", .7) + line([(10, 60), (30, 200)], 3, "#1d1f26", seed=2111)
    o = shape(body, "#2f3440", inn, w=4, seed=2110)
    o += shape([(-26, 12), (-40, -30), (-10, -10), (0, -40), (12, -10), (40, -30), (26, 12)], "#2f3440", "", w=3.4, seed=2112)
    return tf(o, x, y, k, rot)


def album(x, y, k=1.0, rot=0.0, open_=0.0, flip=0.0, glow_=0.0, seed=0):
    """Фотоальбом (центр в (x, y)): закрытый — коричневая обложка с уголками и фото-окошком; open_ 1 — разворот с фото;
    flip 0…1 — переворачивается страница."""
    o = []
    if glow_ > .01:
        o.append(PR.glow(0, 0, 260, .55 * glow_, "#ffe9a8"))
    if open_ < .5:
        o.append(shape(lib.rrect(-150, -115, 150, 115, 12), "#8a5a3c",
                       shape(lib.rrect(-60, -60, 60, 40, 6), "#f6efe0", blob(lib.rect_pts(-46, -46, 46, 26), "#9fc0e8")
                             + blob(ellipse_pts(0, -6, 18, 20, 10), "#f2c9a0"), w=3, seed=seed + 2)
                       + blob(lib.rect_pts(-150, -115, -118, 115), "#6e4a2c"), w=5, seed=seed + 1))
        for sx, sy in ((1, 1), (1, -1)):
            o.append(shape([(sx * 150, sy * 115, 1), (sx * 116, sy * 115, 1), (sx * 150, sy * 81, 1)], "#d9b44a", "", w=3, seed=seed + 5 + sy))
    else:
        cols = (("#9fc0e8", "#f2c9a0"), ("#c8e0b0", "#f0b8a8"), ("#f6d7a8", "#b8c8e8"), ("#e8c0d8", "#a8d8c8"))
        o.append(shape([(-300, -120, 1), (0, -100, 1), (300, -120, 1), (300, 120, 1), (0, 135, 1), (-300, 120, 1)], "#8a5a3c", "", w=5, seed=seed + 10))
        for s_ in (-1, 1):
            pg = [(0, -98, 1), (s_ * 285, -112, 1), (s_ * 285, 108, 1), (0, 124, 1)]
            inn = ""
            for j in range(2):
                for i in range(2):
                    px = s_ * (70 + 120 * i)
                    py = -60 + 100 * j
                    c1, c2 = cols[(i + 2 * j + (s_ > 0)) % 4]
                    inn += shape(lib.rect_pts(px - 48, py - 38, px + 48, py + 38), "#ffffff", blob(lib.rect_pts(px - 40, py - 30, px + 40, py + 22), c1)
                                 + blob(ellipse_pts(px, py, 14, 16, 10), c2), w=2.6, seed=seed + 20 + i + 2 * j + 5 * (s_ > 0))
            o.append(shape(pg, "#f6efe0", inn, w=3.4, seed=seed + 12 + s_))
        if 0 < flip < 1:
            wx = 285 * math.cos(math.pi * flip)
            o.append(shape([(0, -98, 1), (wx, -112 - 30 * math.sin(math.pi * flip), 1), (wx, 108 - 30 * math.sin(math.pi * flip), 1), (0, 124, 1)],
                           "#fbf6ea", "", w=3.4, seed=seed + 15))
        o.append(line([(0, -100), (0, 135)], 4, "#6e4a2c", taper=0, wmin=1, seed=seed + 16))
    return tf("".join(o), x, y, k, rot)


def school_jacket(x, y, k=1.0, rot=0.0):
    """Маленькая школьная куртка-пиджак (центр ворота в (x, y)): тёмно-синяя, белый воротничок, пуговицы, эмблема без букв."""
    body = [(-70, 0, 1), (-150, 30, 1), (-200, 160, 1), (-170, 175, 1), (-120, 90, 1), (-110, 280, 1), (110, 280, 1), (120, 90, 1),
            (170, 175, 1), (200, 160, 1), (150, 30, 1), (70, 0, 1)]
    inn = blob([(-70, 0), (0, 70), (70, 0), (40, 0), (0, 40), (-40, 0)], "#ffffff")
    inn += line([(0, 60), (0, 280)], 3, "#1f2b4a", seed=2201)
    inn += "".join(blob(ellipse_pts(14, 110 + 50 * i, 8, 8, 8), "#d9b44a") for i in range(3))
    inn += shape(lib.rect_pts(-90, 110, -40, 160), "#e2453a", blob(ellipse_pts(-65, 135, 12, 12, 8), "#f2c14e"), w=2.4, seed=2202)
    return tf(shape(body, "#34477a", inn, w=4.4, seed=2200), x, y, k, rot)


def worn_jacket(f, k=DK):
    """Куртка на Диме: мала — кончается выше пояса, рукава до локтя (по точкам фигуры; плечи замерены по рисунку 3/4)."""
    nx, ny = f["neck"]
    cx, cy = f["chest"]
    s = k / .78
    sh = {"n": (nx - 85 * s, ny - 10 * s), "f": (nx + 35 * s, ny - 20 * s)}

    def sleeve(side):
        ex, ey = f["elbow"][side]
        wx, wy = f["wrist"][side]
        shx, shy = sh[side]
        sx_, sy_ = ex + (wx - ex) * .1, ey + (wy - ey) * .1
        o = shape(lib.band([(shx, shy), (ex, ey), (sx_, sy_)], 64 * s, 54 * s), "#34477a", "", w=4, seed=2210 + (side == "n"))
        dx_, dy_ = sx_ - ex, sy_ - ey
        o += shape(lib.band([(sx_ - dx_ * .9, sy_ - dy_ * .9), (sx_, sy_)], 60 * s, 58 * s), "#ffffff", "", w=3, seed=2212 + (side == "n"))
        return o
    bx = nx - 50 * s
    top, bot = ny - 25 * s, cy + 75 * s
    body = [(bx - 95 * s, top, 1), (bx + 95 * s, top, 1), (bx + 90 * s, bot, 1), (bx - 90 * s, bot, 1)]
    inn = blob([(bx - 45 * s, top), (bx + 5 * s, top + 60 * s), (bx + 50 * s, top)], "#ffffff")
    inn += line([(bx + 5 * s, top + 60 * s), (bx + 5 * s, bot)], 3, "#1f2b4a", seed=2216)
    inn += "".join(blob(ellipse_pts(bx + 22 * s, top + 95 * s + 50 * s * i, 7 * s, 7 * s, 8), "#d9b44a") for i in range(3))
    inn += shape(lib.rect_pts(bx - 70 * s, top + 90 * s, bx - 30 * s, top + 130 * s), "#e2453a", "", w=2.4, seed=2217)
    return sleeve("f") + shape(body, "#34477a", inn, w=4, seed=2215) + sleeve("n")


def mirror(x, t, glint=0.0, inner=""):
    """Зеркало в рост на ножках (центр низа (x, FL)); inner — отражение (рисуется под бликами, обрезано по стеклу)."""
    cx, cy, rx, ry = x, FL - 560, 190, 420
    lib.DEFS.append(f'<clipPath id="mirr"><ellipse cx="{lib.f(cx)}" cy="{lib.f(cy)}" rx="{lib.f(rx - 6)}" ry="{lib.f(ry - 6)}"/></clipPath>')
    o = [blob(ellipse_pts(x, FL, 200, 16, 12), "#3a2a20", .2)]
    for s_ in (-1, 1):
        o.append(line([(x + s_ * 120, FL - 140), (x + s_ * 170, FL)], 10, "#6e4a2c", taper=0, wmin=1, seed=2300 + s_))
    o.append(shape(ellipse_pts(cx, cy, rx + 22, ry + 22, 40), "#a8774a", "", w=5, seed=2303))
    o.append(shape(ellipse_pts(cx, cy, rx, ry, 40), "#d8e8f0", "", w=4, seed=2304))
    if inner:
        o.append(f'<g clip-path="url(#mirr)" opacity=".8">{inner}</g>')
    o.append(f'<g clip-path="url(#mirr)">' + blob([(cx - 120, cy - 300), (cx - 60, cy - 340), (cx + 60, cy + 200), (cx - 10, cy + 260)], "#ffffff", .35)
             + "</g>")
    if glint > .01:
        o.append(PR.sparkles(cx + 90, cy - 250, 1.0, glint, t, seed=23, n=3, r=70))
    PL._dec("зеркало", (cx - rx - 22, cy - ry - 22, cx + rx + 22, FL))
    return "".join(o)


def desk_drawer(out=0.0):
    """Стол у левой стены с выдвижным ящиком (out 0…1), на столе лампа, кружка, бумаги."""
    x, y = DESK
    o = [PR.desk(x, y, 560, 1.0, 150, True, "wood", seed=5, leg_h=360)]
    dy = y + 40
    ow = 40 * out
    o.append(shape(lib.rect_pts(x + 40 - ow * .2, dy, x + 250 + ow * .2, dy + 70 + ow), "#b98552",
                   shape(ellipse_pts(x + 145, dy + 35 + ow * .6, 22, 8, 10), "#6e4a2c", "", w=2.4, seed=2402), w=4, seed=2401))
    o.append(PR.lamp_desk(x - 200, y - 60, .8, on=0.0, seed=4))
    o.append(shape(lib.rect_pts(x - 60, y - 70, x + 70, y - 40), "#ffffff", line([(x - 40, y - 60), (x + 50, y - 58)], 2, "#9aa4b8", seed=2404), w=3,
                   seed=2403))
    o.append(shape(lib.rect_pts(x - 40, y - 86, x + 90, y - 66), "#f6efe0", "", w=3, seed=2405))
    PL._dec("стол", (x - 280, y - 150, x + 280, FL))
    return "".join(o)


def bed_pile(h, t, seed=0, wob=0.0):
    """Гора вещей на кровати высотой h (0…1 — до потолка): ряды вещей, внизу шире, кверху уже."""
    if h <= .01:
        return ""
    bx = BED[0] + 40
    top = MAT - 60 - 920 * h
    o = [blob([(bx - 380, MAT + 10), (bx - 300, MAT - 200 * h), (bx - 120, top + 120), (bx + 40, top + 40), (bx + 160, top + 140),
               (bx + 320, MAT - 220 * h), (bx + 380, MAT + 10)], "#7a6a8a", .55)]
    rows = max(2, int((MAT - top) / 62))
    n = 0
    for r in range(rows):
        v = r / max(1, rows - 1)
        yy = MAT - 10 - (MAT - 10 - top - 40) * v
        half = 370 * (1 - .78 * v)
        cnt = max(1, int(2 * half / 115))
        for i in range(cnt):
            xx = bx - half + (i + .5 + .3 * math.sin(r * 2.3 + i)) * 2 * half / cnt + wob * 10 * math.sin(t * 9 + r + i)
            kind = (0, 1, 2, 0, 1, 1)[(r * 3 + i) % 6]
            o.append(garment(xx, yy, 1.1, CLOTH[(r * 5 + i * 3) % len(CLOTH)], kind, ((r * 7 + i * 13) * 23) % 70 - 35,
                             seed=seed + 2510 + n))
            n += 1
    if h > .5:
        o.append(PR.striped_sock(bx + 30, top + 20, 1.2, rot=30 + 10 * math.sin(t * 4), seed=seed + 2590))
    return "".join(o)


def floor_mess(n=8, seed=0):
    """Вещи, разбросанные по полу перед кроватью и шкафом."""
    o = []
    for i in range(n):
        x = -60 + 1500 * ((i * .37 + .05) % 1)
        y = FL + 20 + 120 * ((i * .61) % 1)
        if i % 4 == 3:
            o.append(PR.striped_sock(x, y, 1.0, rot=(i * 53) % 90, seed=seed + i))
        else:
            o.append(garment(x, y, 1.0, CLOTH[(i + 2) % len(CLOTH)], i % 3, (i * 37) % 80 - 40, seed=seed + 2600 + i))
    return "".join(o)


def wardrobe(x=WX, k=WK, open_=0.0, content="mess", t=0.0, neat=0, cat_svg="", main=False, seed=0):
    """Шкаф на полу FL, центр x: ширина 460·k, высота 860·k. open_ — дверцы (0 закрыты, 1 распахнуты). content: mess —
    бардак, empty — пусто, one — верхняя полка ровная (neat — сколько вещей уже уложено, до 6), остальное бардак.
    cat_svg — рисуется внутри (кот) поверх полок, но под дверцами."""
    w, h = 230 * k, 860 * k
    x0, x1, y0, y1 = x - w, x + w, FL - h, FL - 30 * k
    sh = (y0 + 430 * k, y0 + 620 * k)
    o = [blob(ellipse_pts(x, FL, w * 1.05, 18 * k, 14), "#3a2a20", .2)]
    o.append(shape(lib.rect_pts(x0 - 14 * k, y0 - 26 * k, x1 + 14 * k, y0 + 4), "#8a6038", "", w=4, seed=seed + 1))
    o.append(shape(lib.rect_pts(x0, y0, x1, FL - 10 * k), "#b98552", "", w=5, seed=seed + 2))
    for xx in (x0 + 30 * k, x1 - 30 * k):
        o.append(shape(lib.rect_pts(xx - 14 * k, FL - 16 * k, xx + 14 * k, FL), "#6b4a2b", "", w=3, seed=seed + 3))
    if open_ > 0.02:
        o.append(shape(lib.rect_pts(x0 + 16 * k, y0 + 16 * k, x1 - 16 * k, y1), "#6b4a2b", "", w=3, seed=seed + 4))
        o.append(line([(x0 + 20 * k, y0 + 90 * k), (x1 - 20 * k, y0 + 90 * k)], 6, "#c9c4b8", taper=0, wmin=1, seed=seed + 5))
        for j, yy in enumerate(sh):
            o.append(shape(lib.rect_pts(x0 + 16 * k, yy, x1 - 16 * k, yy + 16 * k), "#d2a06a", "", w=3, seed=seed + 6 + j))
        if content != "empty":
            mess = 1.0
            for i in range(4):
                hx = x0 + (70 + 105 * i) * k
                rot = 18 * math.sin(i * 2.1 + t * 3) * mess
                o.append(garment(hx, y0 + 190 * k, 1.05 * k, CLOTH[(i + seed) % len(CLOTH)], 0, rot, seed=seed + 20 + i))
            for j, yy in enumerate(sh):
                if content == "one" and j == 0:
                    for q in range(min(6, neat)):
                        cx = x0 + (110 + 190 * (q % 2)) * k
                        o.append(garment(cx, yy - (22 + 40 * (q // 2)) * k, .95 * k, CLOTH[(q * 2 + 1) % len(CLOTH)], 1, 0, seed=seed + 300 + q))
                    continue
                for i in range(3):
                    cx = x0 + (90 + 140 * i) * k
                    for q in range(3):
                        col = CLOTH[(i * 3 + q + j + seed) % len(CLOTH)]
                        dx = 26 * math.sin(i * 1.7 + q * 2.3 + j)
                        rot = 20 * math.sin(i * 2.9 + q * 1.3 + j * 2)
                        o.append(garment(cx + dx * k, yy - (22 + 40 * q) * k, .9 * k, col, 1, rot, seed=seed + 40 + i * 9 + q + j * 30))
            o.append(garment(x0 + 120 * k, y1 - 50 * k, 1.1 * k, "#4f7bb0", 2, -70, seed=seed + 90))
            o.append(PR.striped_sock(x1 - 110 * k, y1 - 40 * k, 1.1 * k, rot=20, seed=seed + 91))
        if cat_svg:
            o.append(cat_svg)
    for side in (-1, 1):
        hinge = x0 if side < 0 else x1
        u = clamp(open_)
        ext = 60 * k * u
        far = hinge + (x - hinge) * (1 - u) + side * ext * u * 1.5
        pts = [(hinge, y0, 1), (far, y0 - ext, 1), (far, FL - 10 * k + ext, 1), (hinge, FL - 10 * k, 1)]
        inn = ""
        if abs(pts[0][0] - pts[1][0]) > 90 * k:
            lo, hi = min(hinge, far) + 30 * k, max(hinge, far) - 30 * k
            inn = shape(lib.rect_pts(lo, y0 + 60 * k, hi, y0 + 380 * k), "#c99662", "", w=2, seed=seed + 60 + side)
            inn += shape(lib.rect_pts(lo, y0 + 440 * k, hi, FL - 70 * k), "#c99662", "", w=2, seed=seed + 62 + side)
        o.append(shape(pts, "#c48e58", inn, w=5, seed=seed + 64 + side))
        if u < .5:
            o.append(shape(ellipse_pts(x + side * 34 * k, y0 + 470 * k, 10 * k, 22 * k, 10), "#f2c14e", "", w=3, seed=seed + 66 + side))
    (layout.prop if main else PL._dec)("шкаф", (x0 - 14 * k, y0 - 26 * k, x1 + 14 * k, FL))
    return "".join(o)


def shelf_y(j=0, k=WK):
    return FL - 860 * k + (430, 620)[j] * k


def avalanche(x, y, t, t0, k=1.0, n=9, seed=0, dirx=-1, land=None):
    """Вещи вылетают дугами из (x, y) в сторону dirx и падают до y land."""
    land = FL - 30 * k if land is None else land
    o = []
    for i in range(n):
        ti = t0 + i * .06
        if t < ti:
            continue
        s = t - ti
        vx = dirx * (260 + 90 * ((i * 37) % 5)) * k
        vy = -(520 + 70 * ((i * 53) % 4)) * k
        px, py = x + vx * s, y + vy * s + 1900 * k * s * s
        py = min(py, land - ((i * 29) % 5) * 20)
        rot = 260 * s * (1 if i % 2 else -1) + i * 40
        if i % 4 == 3:
            o.append(PR.striped_sock(px, py, 1.1 * k, rot=rot, seed=seed + i))
        else:
            o.append(garment(px, py, 1.1 * k, CLOTH[(i + seed) % len(CLOTH)], i % 3, rot, seed=seed + 100 + i))
    return "".join(o)


def timer(x, y, k, t, ring=0.0, shake_=0.0, seed=0):
    """Кухонный таймер-помидор, заведён на 15 минут (сектор четверть круга)."""
    return PR.tomato_timer(x, y, k, wedge=.25, ring=ring, shake=shake_, t=t, seed=seed)


# ───────────── комната ─────────────
def room(t, tod="day", mess=0.0, pile=0.0, clock=(10, 0), clk_fx=None, wob=0.0):
    """Комната Димы. tod — небо в окне; mess — вещи на полу; pile — гора на кровати. Возвращает список слоёв (свет из
    окна уже внутри, до героев)."""
    o = [PL.wall(WALL_C, FLOOR_C, seed=300)]
    o.append(PL.sky_window(WIN[0], WIN[1], 400, 500, tod, t, 1.0, "#4f7bb0", seed=7))
    PL._dec("окно", (WIN[0] - 260, WIN[1] - 540, WIN[0] + 260, WIN[1] + 26))
    o.append(PL.picture(DESK[0], 700, 1, seed=41))
    o.append(PL.shelf(DESK[0] + 30, 900, 300, 2, seed=61))
    o.append(PL.picture(MX + 360, 760, 2, seed=42))
    o.append(PL.rug(BED[0] + 200, FL + 80, 520, PL.RUGS[1], seed=81))
    o.append(desk_drawer())
    o.append(PR.bed(*BED, seed=1))
    o.append(PR.pillow(BED[0] - 230, MAT - 10, 1.3, seed=1))
    o.append(PR.blanket(BED[0] + 120, MAT + 4, 1.0, w=520, h=90, seed=2, col="quilt", bump=.6))
    PL._dec("кровать", (BED[0] - 288 * BED[2], FL - 330 * BED[2], BED[0] + 290 * BED[2], FL))
    cf = clk_fx or {}
    o.append(wall_clock(t, clock[0], clock[1], **cf))
    PL._dec("часы", (CLK[0] - 90, CLK[1] - 90, CLK[0] + 90, CLK[1] + 90))
    if tod in ("morning", "day"):
        o.append(PR.glow(WIN[0], WIN[1] - 250, 860, .4, "#fff1b0"))
    if pile > 0:
        o.append(bed_pile(pile, t, wob=wob))
    if mess > 0:
        o.append(floor_mess(int(10 * mess)))
    if tod == "night":
        o.append(rect(-1400, -1400, 2600, 2900, "#1d2448", .38))
        o.append(PR.glow(CLK[0], CLK[1], 240, .35, "#ffe9a8"))
    return o


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """День: Дима бодро влетает слева с тряпкой над головой и мусорным пакетом, часы на стене, кот на кровати таращится."""
    o = room(t, "day", clock=(10, 0), clk_fx=dict(flash=.3 * bump(t, HIT, .04, .3)))
    o.append(cat(BED[0] + 300, MAT - 4, .55, t, dict(look=(-.9, -.1), perk=1.0, tilt=6 * math.sin(t * 5), tail=18 * math.sin(t * 6),
                                                    legs=.6 * bump(t, HIT, .05, .3))))
    x = 380 - 110 * (1 - ease_out(clamp((t + .35) / .6)))
    hy0 = 600
    wave = math.sin(t * 13)
    f = dreach(x, t, "laugh82", n=(x + 240 + 30 * wave, hy0 + 150 + 25 * math.cos(t * 13)), f=(x - 120, hy0 + 470))
    o.append(f["svg"])
    hx, hy = f["head"]
    rx_, ry_ = f["hold"]
    o.append(rag(rx_ + 10, ry_ - 20, 1.0, 25 * wave))
    fx_, fy_ = f["hold_f"]
    o.append(trash_bag(fx_, fy_ + 10, .9, 8 * math.sin(t * 7)))
    o.append(PR.sparkles(rx_ + 20, ry_ - 40, 1.0, 1.0, t, seed=5, n=4, r=110))
    o.append(PR.speed_arcs(hx - 300, hy + 320, 1.1, 1.0 - ramp(t, .3, .4), t, seed=3, n=3, ang=180))
    if mark:
        layout.prop("Дима и часы", camera.union([hero_box(), (CLK[0] - 90, CLK[1] - 90, CLK[0] + 90, CLK[1] + 90)]))
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима бодро с тряпкой и пакетом, часы, кот на кровати."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── «пять минут» / «четыре часа» ─────────────
def frame_s02(t):
    """«пять минут»: Дима тычет тряпкой в часы, подмигивает; кот на кровати зевает."""
    a, b = T0("s02"), T1("s02")
    hit = bump(t, W(4), .05, .3)
    o = room(t, "day", clock=(10, 0), clk_fx=dict(flash=.6 * hit, shake_=4 * hit))
    o.append(cat(BED[0] + 300, MAT - 4, .55, t, dict(look=(-.8, -.3), squint=.8, smile=.3, tail=10 * math.sin(t * 3))))
    tgt = (CLK[0] + 90 - 20 * hit, CLK[1] + 30)
    f = dreach(CLK[0] + 330, t, "sure82", n=tgt, flip=True)
    o.append(f["svg"])
    rx_, ry_ = f["hold"]
    o.append(rag(rx_, ry_ - 10, .9, -20))
    hx, hy = f["head"]
    o.append(fx.sparks(hx - 160, hy - 140, t, W(4), dur=.7, k=.8, seed=2))
    layout.prop("часы", (CLK[0] - 95, CLK[1] - 95, CLK[0] + 95, CLK[1] + 95))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 380 + 20 * u, 930, 1.02 + .05 * u, 0, t=t)


def frame_s03(t):
    """«а прошло четыре часа»: ночь, часы докрутились, разгром, гора на кровати, Дима хватается за голову."""
    a, b = T0("s03"), T1("s03")
    spin = 1 - ease_out(ramp(t, a, .35))
    hit = bump(t, W(8), .05, .5)
    o = room(t, "night", mess=1.0, pile=.55, clock=(2, 0), clk_fx=dict(spin=spin, flash=hit, shake_=6 * hit))
    o.append(avalanche(BED[0] + 200, MAT - 300, t, a - .6, k=.9, n=5, dirx=1))
    hyy = 600
    x = 760
    f = dreach(x, t, "panic82", n=(x + 190, hyy - 40), f=(x - 90, hyy - 40), head_add=.04 * math.sin(t * 9))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.exclaim(hx + 140, hy - 230, t, W(8), dur=1.2, k=1.0))
    o.append(fx.sweat(hx - 110, hy - 40, t, a, dur=2.0, k=1.1))
    o.append(cat(BED[0] - 250, MAT - 60, .45, t, dict(look=(.6, .2), perk=1.0, smile=.5, tail=20 * math.sin(t * 5))))
    layout.prop("Дима и часы", camera.union([hero_box(), (CLK[0] - 90, CLK[1] - 90, CLK[0] + 90, CLK[1] + 90)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(8), 10)
    return view("".join(o), 590 + dx, 920 + dy, .93 + .06 * u, -1.5 * u, t=t)


# ───────────── стол и альбом ─────────────
def frame_s04(t):
    """«Начал со стола»: Дима трёт столешницу тряпкой, кот сидит на краю стола."""
    a, b = T0("s04"), T1("s04")
    o = room(t, "day", clock=(10, 5))
    x, y = DESK
    rubx = x + 60 + 90 * math.sin(t * 11)
    f = dreach(x + 380, t, "focus", n=(rubx, y - 50), f=(x + 200, y - 30), flip=True)
    o.append(f["svg"])
    rx_, ry_ = f["hold"]
    o.append(rag(rx_ - 10, ry_ + 6, .8, 10 * math.sin(t * 11)))
    o.append(PR.sparkles(rubx, y - 90, .8, 1.0, t, seed=9, n=3, r=70))
    o.append(cat(x - 180, y - 140, .42, t, dict(look=(.9, .1), perk=1.0, tail=12 * math.sin(t * 4), smile=.6)))
    layout.prop("стол", (x - 280, y - 150, x + 280, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), x + 180 - 40 * u, 960, .92 + .04 * u, 0, t=t)


def frame_s05(t):
    """«и нашёл старый фотоальбом»: крупно по пояс — Дима достаёт альбом из ящика и поднимает к груди, сияние, искры."""
    a, b = T0("s05"), T1("s05")
    o = room(t, "day", clock=(10, 10))
    x, y = DESK
    lift = ease_out(ramp(t, W(14) - .1, .4))
    ax, ay = x + 260 + 120 * lift, y + 60 - 230 * lift
    f = dreach(x + 520, t, "wow82", n=(ax - 120, ay + 10), f=(ax + 110, ay + 20), flip=True)
    o.append(f["svg"])
    o.append(album(ax, ay, 1.05, -6 + 6 * lift, glow_=bump(t, W(16), .1, .8) + .4 * lift))
    o.append(PR.sparkles(ax, ay - 40, 1.4, lift, t, seed=11, n=5, r=220))
    layout.prop("фотоальбом", (ax - 160, ay - 120, ax + 160, ay + 120))
    hx, hy = f["head"]
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx - 60, hy + 300, 1.45 + .08 * u, 0, t=t)


def frame_s06(t):
    """«Полчаса листал альбом»: Дима сидит на полу с открытым альбомом, умиляется, вокруг фото, сердечко; кот на кровати."""
    a, b = T0("s06"), T1("s06")
    o = room(t, "day", clock=(10, 40))
    x = 200
    hip = FL - 60
    k = .8
    feet = {"n": ((x + 470 * k, FL - 10), 0.0), "f": ((x + 430 * k, FL - 4), 0.0)}
    ax, ay = x + 270, hip - 120
    f = pose.reach(lambda arms: people.dima82(x, hip, k, "calm_smile", "sit_desk", t=t, feet=feet, arms=arms), n=(ax + 120, ay), f=(ax - 140, ay))
    for i in range(6):
        px = x - 260 + 140 * i + (i % 2) * 40
        py = FL + 40 + 50 * (i % 3)
        o.append(PR.photo_frame(px, py, .55, rot=(i * 41) % 50 - 25, seed=60 + i))
    o.append(f["svg"])
    fl = ramp(t, W(18), .3) if t < W(19) else ramp(t, W(19), .3)
    o.append(album(ax, ay, .75, -4, open_=1.0, flip=fl))
    hx, hy = f["head"]
    o.append(fx.heart(hx + 40, hy - 200, t, W(17), dur=1.6, k=.9))
    o.append(cat(BED[0] + 280, MAT - 4, .5, t, dict(look=(-.8, .4), smile=.8, squint=.4, tail=10 * math.sin(t * 3))))
    layout.prop("альбом", (ax - 230, ay - 100, ax + 230, ay + 110))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), x + 220, 1110, 1.15 + .06 * u, 0, t=t)


# ───────────── шкаф ─────────────
def frame_s07(t):
    """«потом решил разобрать шкаф»: Дима у шкафа распахивает дверцы, вещи сыплются."""
    a, b = T0("s07"), T1("s07")
    o = room(t, "day", clock=(11, 0))
    op = ease_out(ramp(t, W(22) - .05, .25))
    o.append(wardrobe(open_=op, t=t, main=True))
    o.append(avalanche(WX - 40, FL - 520, t, W(22) + .1, k=.9, n=6, dirx=-1))
    hx_ = WX - 380
    f = dreach(hx_, t, "sure82" if op < .5 else "wow82", n=(WX - 40 - 140 * op, WTOP + 470 * WK), f=(WX - 60, WTOP + 500 * WK))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.exclaim(hx + 20, hy - 220, t, W(23), dur=1.0, k=.9))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(22) + .1, 7)
    return view("".join(o), 1020 + 30 * u + dx, 960 + dy, .92 + .05 * u, 0, t=t)


def frame_s08(t):
    """«В шкафу нашёл школьную куртку»: Дима поднимает из шкафа маленькую куртку на вытянутых руках, искры."""
    a, b = T0("s08"), T1("s08")
    o = room(t, "day", clock=(11, 30), mess=.4)
    o.append(wardrobe(open_=1.0, t=t))
    up = ease_out(ramp(t, W(26) - .1, .35))
    jx, jy = WX - 260 - 120 * up, WTOP + 360 - 220 * up
    f = dreach(WX - 520, t, "wow82", n=(jx + 170, jy + 140), f=(jx - 170, jy + 140))
    o.append(f["svg"])
    o.append(school_jacket(jx, jy, .95, 4 * math.sin(t * 6)))
    o.append(PR.sparkles(jx, jy + 120, 1.3, up, t, seed=13, n=5, r=200))
    layout.prop("школьная куртка", (jx - 200, jy, jx + 200, jy + 290))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 880 + 20 * u, 930, 1.0 + .05 * u, 0, t=t)


def mirror_dima(x, t, flip=False):
    """Дима в маленькой куртке позирует: дальняя рука согнута «бицепсом», ближняя на поясе."""
    hy0 = 600
    s = -1 if flip else 1
    flex = .5 + .5 * math.sin(t * 6)
    f = dreach(x, t, "proud82", n=(x + s * 150, hy0 + 330), f=(x + s * 210, hy0 - 40 - 30 * flex), flip=flip)
    return f, f["svg"] + worn_jacket(f)


def frame_s09(t):
    """«и примерил её перед зеркалом»: Дима в куртке с рукавами по локоть позирует у зеркала, в зеркале отражение, кот
    прыскает со смеху."""
    a, b = T0("s09"), T1("s09")
    o = room(t, "day", clock=(12, 0), mess=.4)
    dxp = MX - 330
    ref = probe(lambda: mirror_dima(2 * MX - dxp - 120, t, flip=True))
    o.append(mirror(MX, t, glint=bump(t, W(33), .05, .6), inner=ref[1]))
    f, sv = mirror_dima(dxp, t)
    o.append(sv)
    hx, hy = f["head"]
    o.append(fx.sparks(hx - 100, hy - 160, t, W(30) + .1, dur=.7, k=.8, seed=4))
    laugh = .5 + .5 * math.sin(t * 22)
    st = dict(look=(-.9, -.1), smile=1.0, squint=1.0, tilt=10 * laugh, sy=1 + .04 * laugh, tail=30 * math.sin(t * 9))
    st.update(pose.paw(MX + 330, FL, .55, (MX + 300, FL - 170)))
    o.append(cat(MX + 330, FL, .55, t, st))
    o.append(fx.exclaim(MX + 330, FL - 330, t, W(33), dur=1.0, k=.7))
    layout.prop("Дима в куртке у зеркала", camera.union([hero_box(), (MX - 212, FL - 1002, MX + 212, FL)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), MX - 40 + 30 * u, 960, .9 + .05 * u, 0, t=t)


def frame_s10(t):
    """«Потом вытащил всё из шкафа»: Дима швыряет охапки вещей из шкафа на кровать, лавина дугами."""
    a, b = T0("s10"), T1("s10")
    grow = ramp(t, a, b - a)
    o = room(t, "day", clock=(1, 0), mess=.6, pile=.15 + .25 * grow)
    o.append(wardrobe(open_=1.0, t=t))
    for q, t0 in enumerate((a - .3, W(35), W(38))):
        o.append(avalanche(WX - 160, FL - 640, t, t0, k=.95, n=7, seed=q * 10, dirx=-1, land=MAT - 40))
    throw = (t * 3.2) % 1
    x = WX - 330
    f = dreach(x, t, "rush82", n=(x - 120 - 120 * throw, 450 + 150 * throw), f=(x + 160, 700 - 80 * throw), flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx + 90, hy - 40, t, a, dur=2.0, k=1.0))
    layout.prop("шкаф и кровать", (BED[0] - 100, WTOP - 30, WX + 220, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 830 - 40 * u, 960, .88 + .03 * u, 0, t=t)


def frame_s11(t):
    """«на кровать, и спать стало негде»: гора вещей на кровати до потолка, Дима с подушкой в руках растерян, «?»."""
    a, b = T0("s11"), T1("s11")
    h = .75 + .25 * ease_out(ramp(t, a, .5))
    o = room(t, "evening", mess=.8, pile=h, clock=(5, 0), wob=bump(t, W(40), .05, .4))
    o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .18))
    x = BED[0] + 520
    f = dreach(x, t, "puzzled82", n=(x - 140, 1000), f=(x - 40, 1010), flip=True)
    o.append(f["svg"])
    px, py = f["hold"]
    o.append(PR.pillow(px - 40, py + 30, 1.0, seed=6))
    hx, hy = f["head"]
    o.append(fx.question(hx + 40, hy - 220, t, W(42), dur=1.6, k=1.0))
    o.append(fx.sweat(hx - 100, hy - 30, t, W(44), dur=1.0, k=1.0))
    top = MAT - 60 - 920 * h
    layout.prop("гора вещей на кровати", (BED[0] - 340, top, BED[0] + 420, MAT + 10))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(40), 6)
    return view("".join(o), 640 + dx, 900 + dy, .86 + .04 * u, 0, t=t)


def frame_s12(t):
    """«А кот залез в пустой шкаф и уснул»: пустой распахнутый шкаф, кот прыгает внутрь и сворачивается клубком, zzz;
    Дима рядом разводит руками."""
    a, b = T0("s12"), T1("s12")
    o = room(t, "evening", mess=1.0, pile=1.0, clock=(6, 0))
    o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .18))
    y1 = FL - 30 * WK
    jump0, land = W(47) - .1, W(47) + .4
    if t < land:
        q = ramp(t, jump0, land - jump0)
        cx_ = WX + 420 - 420 * q
        cy_ = FL + (y1 - FL) * q - 380 * math.sin(math.pi * q)
        csv = cat(cx_, cy_, .52, t, dict(look=(-.8, -.2), perk=1.0, legs=math.sin(math.pi * q), tail=20 * math.sin(t * 6)))
        o.append(wardrobe(open_=1.0, content="empty", t=t, main=True))
        o.append(csv)
    elif t < W(52):
        csv = cat(WX, y1, .52, t, dict(look=(.3, .2), squint=.6, smile=.6, tilt=8 * math.sin(t * 4), tail=10 * math.sin(t * 3)))
        o.append(wardrobe(open_=1.0, content="empty", t=t, main=True, cat_svg=csv))
    else:
        csv = CT.curl(WX + 20, y1, .55, dict(breath=1.0), t)
        o.append(wardrobe(open_=1.0, content="empty", t=t, main=True, cat_svg=csv))
        o.append(PR.zzz(WX + 130, y1 - 220, 1.0, t, u=ramp(t, W(52), .3)))
    x = WX - 470
    f = dreach(x, t, "puzzled82", pose_="d82_shrug")
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.question(hx + 30, hy - 220, t, W(50), dur=1.4, k=.9))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), WX - 170 + 30 * u, 1140, .92 + .04 * u, 0, t=t)


# ───────────── решение ─────────────
def frame_s13(t):
    """«Теперь Дима ставит таймер»: утро, Дима у шкафа поднимает кухонный таймер и заводит его, лампочка-идея; кот рядом."""
    a, b = T0("s13"), T1("s13")
    o = room(t, "morning", mess=.5, pile=.3, clock=(9, 0))
    o.append(wardrobe(open_=1.0, t=t))
    x = WX - 470
    up = ease_out(ramp(t, W(55) - .1, .3))
    tx, ty = x + 180, 960 - 120 * up
    f = dreach(x, t, "sure82", n=(tx - 60, ty + 60), f=(tx + 70, ty + 50))
    o.append(f["svg"])
    o.append(timer(tx, ty, .75 + .1 * up, t, shake_=3 * bump(t, W(56), .05, .3), seed=1))
    hx, hy = f["head"]
    o.append(fx.idea(hx - 20, hy - 240, t, W(53), dur=1.4, k=1.0))
    o.append(cat(x - 290, FL, .55, t, dict(look=(.8, -.5), perk=1.0, smile=1.0, tail=14 * math.sin(t * 4), paw=.5 * bump(t, W(56), .1, .5))))
    layout.prop("таймер", (tx - 110, ty - 110, tx + 110, ty + 90))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), x + 60, 960, .95 + .05 * u, 0, t=t)


def frame_s14(t):
    """«на пятнадцать минут»: вставка — таймер крупно, рука заводит его, рядом «15»."""
    a, b = T0("s14"), T1("s14")
    bg = "#f6d7a8"
    o = [rect(-1400, -1400, 2600, 2900, bg)]
    for i in range(-4, 8):
        o.append(line([(i * 200, -400), (i * 200 + 300, 2400)], 30, "#f2cc96", taper=0, wmin=1, seed=2700 + i, op=.6))
    tx, ty = 480, 1020
    o.append(blob(ellipse_pts(tx, ty + 270, 300, 30, 16), "#3a2a20", .15))
    o.append(timer(tx, ty, 2.7, t, shake_=4 * bump(t, W(59), .05, .3), seed=2))
    tw = ease_out(ramp(t, a, .3))
    hx, hy = tx + 330 - 30 * tw, ty - 80 + 30 * math.sin(math.pi * tw)
    o.append(shape(lib.band([(hx + 600, hy + 220), (hx + 80, hy + 40)], 170, 130), "#34477a", "", w=5, seed=2720))
    o.append(shape(lib.band([(hx + 120, hy + 50), (hx - 20, hy + 10)], 120, 90), "#f2c9a0", "", w=5, seed=2721))
    o.append(shape(lib.band([(hx - 10, hy + 20), (hx - 70, hy - 20)], 38, 30), "#f6d6b6", "", w=4, seed=2722))
    o.append(fx.count_to(t, W(58), 15, 860, 640, 230))
    o.append(PR.sparkles(860, 620, 1.4, bump(t, W(58), .05, .6), t, seed=17, n=4, r=180))
    layout.prop("таймер", (tx - 310, ty - 300, tx + 310, ty + 260))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .06 * u, -1.0 * u, bg=bg, t=t)


def frame_s15(t):
    """«и убирает только одну полку»: Дима складывает вещи стопками на одну полку шкафа, таймер тикает на полу, кот смотрит."""
    a, b = T0("s15"), T1("s15")
    o = room(t, "morning", mess=.5, pile=.3, clock=(9, 5))
    n = 1 + int(5 * clamp((t - a) / max(.1, b - a - .2)))
    o.append(wardrobe(open_=1.0, content="one", neat=n, t=t))
    sy = shelf_y(0)
    put = (t * 2.6) % 1
    x = WX - 420
    f = dreach(x, t, "focus", n=(WX - 100 + 120 * (n % 2), sy - 60 - 40 * math.sin(math.pi * put)), f=(WX - 160, sy - 40))
    o.append(f["svg"])
    o.append(timer(WX - 90, WTOP - 26 * WK - 75, .6, t, seed=3))
    o.append(cat(WX + 420, FL, .55, t, dict(look=(-.9, -.3), perk=1.0, smile=.7, tail=12 * math.sin(t * 3))))
    o.append(fx.sparks(WX, sy - 120, t, W(63), dur=.7, k=.8, seed=6))
    layout.prop("полка", (WX - 207, sy - 160, WX + 207, sy + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), WX - 150 + 40 * u, 960, .95 + .04 * u, 0, t=t)


def frame_s16(t):
    """«Таймер звенит, полка чистая»: таймер на полке звенит и подпрыгивает, полка ровная, искры; Дима доволен, палец вверх."""
    a, b = T0("s16"), T1("s16")
    o = room(t, "morning", mess=.5, pile=.3, clock=(9, 15))
    ring = clamp(ramp(t, W(66) - .1, .1)) * (1 - ramp(t, W(68) + .3, .4))
    o.append(wardrobe(open_=1.0, content="one", neat=6, t=t))
    sy = shelf_y(0)
    o.append(PR.glow(WX, sy - 60, 260, .5 * bump(t, W(68), .1, .9), "#fff1b0"))
    o.append(PR.sparkles(WX, sy - 80, 1.3, bump(t, W(68), .05, .9), t, seed=21, n=5, r=200))
    x = WX - 440
    o.append(timer(WX - 90, WTOP - 26 * WK - 80 - 40 * ring * abs(math.sin(t * 20)), .65, t, ring=ring, seed=4))
    f = dreach(x, t, "laugh82", pose_="d82_one")
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.exclaim(WX + 40, WTOP - 230, t, W(66), dur=.8, k=.7))
    o.append(cat(WX + 420, FL, .55, t, dict(look=(-.8, -.4), perk=1.0, smile=1.0, legs=.6 * bump(t, W(68), .05, .35), tail=20 * math.sin(t * 6))))
    layout.prop("чистая полка", (WX - 207, sy - 160, WX + 207, sy + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), WX - 200, 920, 1.0 + .05 * u, 0, t=t)


def frame_s17(t):
    """«а кот спит на чистой полке»: кот клубком на ровных стопках верхней полки, zzz; Дима рядом улыбается с таймером."""
    a, b = T0("s17"), T1("s17")
    o = room(t, "morning", mess=.5, pile=.3, clock=(9, 20))
    sy = shelf_y(0)
    csv = CT.curl(WX + 10, sy - 44 * WK, .5, dict(breath=1.0, squint=.4), t)
    o.append(wardrobe(open_=1.0, content="one", neat=2, t=t, cat_svg=csv))
    o.append(PR.zzz(WX + 120, sy - 260, .9, t, u=1.0))
    x = WX - 420
    f = dreach(x, t, "calm_smile", n=(x + 150, 980))
    o.append(f["svg"])
    px, py = f["hold"]
    o.append(timer(px + 20, py - 20, .45, t, seed=5))
    hx, hy = f["head"]
    o.append(fx.heart(hx - 40, hy - 200, t, W(71), dur=1.4, k=.8))
    layout.prop("кот на полке", (WX - 207, sy - 260, WX + 207, sy + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), WX - 140 + 20 * u, 880, 1.05 + .07 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если твоя уборка тоже растягивается на весь день»: Дима с таймером у чистого шкафа, кот машет зрителю."""
    a, b = T0("s19"), T1("s19")
    o = room(t, "morning", clock=(9, 30))
    o.append(wardrobe(open_=0.0, t=t))
    x = WX - 470
    f = dreach(x, t, "calm_smile", n=(x + 150, 960))
    o.append(f["svg"])
    px, py = f["hold"]
    o.append(timer(px + 20, py - 20, .5, t, shake_=3 * bump(t, W(84), .05, .3), seed=6))
    wave = ease_out(ramp(t, a + .1, .3)) * (.7 + .3 * math.sin(t * 12))
    o.append(cat(WX + 20, FL, .6, t, dict(look=(0, -.1), smile=1.0, perk=1.0, paw=.8 * wave, tilt=8 * math.sin(t * 6))))
    o.append(fx.heart(WX + 20, FL - 420, t, W(81), dur=1.4, k=.7))
    layout.prop("Дима и кот", camera.union([hero_box(), (WX - 100, FL - 260, WX + 160, FL)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), WX - 250, 1090, .9 + .04 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
