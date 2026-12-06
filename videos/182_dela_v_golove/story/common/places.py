"""Обставленные места рилсов-историй (студия): спальня, кухня, прихожая, комната со столом, коридор аудитории, улица.
Вынесено из лучших рилсов 101–136 (спальня и кухня 110, коридор 110, стол 112/136), обстановка полная — пустых комнат нет.

    import places as PL
    P = PL.bedroom(t, tod="morning", v=2, curt=1.0)      # tod: morning | day | evening | night; v — вариант (цвета, раскладка, предметы)
    o = [P["svg"]]; … герои …; o.append(P["fg"])          # fg — свет из окна поверх (необязательно)
    P["a"]["pillow"], P["a"]["mattress"], P["a"]["window"], P["a"]["stand"] … — точки мира для героев и предметов
    return view("".join(o), *P["cam"], t=t)              # cam — общий план (cx, cy, s) ≈ вся комната; ближе — свои числа (Дима ≥ 45 % кадра)

В каждом месте: пол с фактурой и плинтус, ковёр (где уместен), окно с небом по времени суток и шторами на карнизе
(на улице — само небо), декор стены (картина, полка, лампа, часы), 2–4 предмета быта. Вариант v меняет палитру,
сторону окна и двери (зеркало), набор предметов — один и тот же рилс не повторяет комнату шаблоном.
Пол везде на y = FLOOR (1500); всё главное ставить на пол или на якоря P["a"]. Декор пишется в layout как kind "decor".
"""
import math

import lib
import props as PR
from lib import blob, ellipse_pts, line, shape

try:
    from engine import layout as _L
except ImportError:            # без движка студии (старые рилсы) — реестр не ведётся
    _L = None

FLOOR = 1500.0
TODS = ("morning", "day", "evening", "night")
WALLS = ("#efe2c8", "#e4d8ef", "#dce9df", "#f1dccb", "#dfe6ee", "#ece3d0")
RUGS = (("#b85c4a", "#d27a62"), ("#4f7bb0", "#6f98c8"), ("#6f9a5a", "#8fb878"), ("#8a5aa0", "#a97bbd"), ("#c48a3a", "#dba95c"))
CURTS = ("#c96f4a", "#8a5aa0", "#4f7bb0", "#6f9a5a", "#d0a040")
FLOORS = ("#cdb48c", "#c6a77c", "#b99a74", "#d2bd98")


def _dec(label, box):
    if _L is not None:
        _L.add("decor", box, label)


def _rect(x0, y0, x1, y1, col, op=1.0):
    o = f' opacity="{op:.3f}"' if op < 1 else ""
    return f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{col}"{o}/>'


def _pick(seq, v, k=0):
    return seq[(v * 7 + k * 3) % len(seq)]


def win_mode(tod):
    """Небо окна PR.window по времени суток: утро — рассветное (evening-палитра + низкое солнце поверх), день, вечер, ночь."""
    return {"morning": "evening", "day": "day", "evening": "evening", "night": "night"}.get(tod, "day")


def wall(wcol, floor_col, x0=-1400.0, x1=2600.0, fl=FLOOR, stripes=True, seed=0):
    """Стена (в полоску или однотонная), плинтус, пол с досками (фактура)."""
    o = [_rect(x0, -1400, x1, fl, wcol)]
    if stripes:
        for i in range(int(x0 // 120), int(x1 // 120) + 1):
            o.append(_rect(i * 120, -1400, i * 120 + 46, fl, lib.mul(wcol, (.96, .95, .93)), .55))
    o.append(_rect(x0, fl, x1, fl + 1400, floor_col))
    for j in range(1, 6):                                           # доски пола
        o.append(line([(x0, fl + 60 * j + 10 * j * j), (x1, fl + 60 * j + 10 * j * j)], 2.2, lib.mul(floor_col, (.86, .84, .8)),
                      taper=0, wmin=1, seed=seed + 40 + j, op=.7))
    o.append(_rect(x0, fl - 40, x1, fl, "#f4ecdc"))                 # плинтус
    o.append(line([(x0, fl - 40), (x1, fl - 40)], 3, seed=seed + 7))
    o.append(line([(x0, fl), (x1, fl)], 5, seed=seed + 11))
    return "".join(o)


def curtains(x, y, w, h, u, col, seed=0):
    """Шторы на карнизе: u 0 — задёрнуты, 1 — раздвинуты к краям (как в рилсе 110)."""
    o = []
    hw = w / 2
    for s_ in (-1, 1):
        x_in = x + s_ * hw * .85 * u
        x_out = x + s_ * (hw + 40)
        a, b = sorted((x_in, x_out))
        pts = [(a, y - h - 30), (b, y - h - 30), (b + 10 * s_, y + 20), (a - 10 * s_, y + 20)]
        folds = "".join(line([(a + (b - a) * q, y - h), (a + (b - a) * q + 6, y)], 3, lib.mul(col, (.75, .75, .75)), taper=0, wmin=1,
                             seed=seed + 600 + j + (10 if s_ > 0 else 0)) for j, q in enumerate((.25, .5, .75)))
        o.append(shape(pts, col, folds, w=4, seed=seed + 610 + s_))
    o.append(_rect(x - hw - 80, y - h - 50, x + hw + 80, y - h - 30, "#6e4a2c"))             # карниз
    for s_ in (-1, 1):
        o.append(shape(ellipse_pts(x + s_ * (hw + 80), y - h - 40, 16, 16, 10), "#6e4a2c", "", w=3, seed=seed + 620 + s_))
    return "".join(o)


def sky_window(x, y, w, h, tod, t, curt=1.0, curt_col="#c96f4a", seed=0):
    """Окно с небом по времени суток и шторами на карнизе; утром — низкое солнце, днём — облака; ночью — луна (PR.window)."""
    o = [PR.window(x, y, w, h, mode=win_mode(tod), t=t, seed=seed, curtain=False)]
    if tod == "morning":
        o.append(PR.glow(x - w * .2, y - h * .25, w * .45, .55, "#ffd79a"))
    if tod == "day":
        o.append(PR.sun(x + w * .25, y - h * .72, 34, 1.0, t, seed=seed + 3))
    o.append(curtains(x, y, w, h, curt, curt_col, seed=seed))
    _dec("окно", (x - w / 2 - 80, y - h - 50, x + w / 2 + 80, y + 26))
    return "".join(o)


def rug(cx, cy, w, cols, seed=0):
    a, b = cols
    o = blob(ellipse_pts(cx, cy, w, 70, 30), a, .92) + blob(ellipse_pts(cx, cy, w - 80, 50, 30), b, .92)
    o += "".join(line([(cx - w * .55 + 60 * k, cy - 30), (cx - w * .55 + 60 * k + 20, cy + 30)], 3, lib.mul(a, (.8, .8, .8)), taper=0, wmin=1,
                      seed=seed + k, op=.6) for k in range(int(w * 1.1 / 60)))
    _dec("ковёр", (cx - w, cy - 70, cx + w, cy + 70))
    return o


def picture(x, y, v, seed=0):
    """Картина или набросок на стене."""
    kind = ("house", "sun", "tree", "heart")[v % 4]
    _dec("картина", (x - 110, y - 90, x + 110, y + 90))
    if v % 2:
        return PR.wall_sketch(x, y, 1.2, rot=-3 + 6 * (v % 3) / 2, seed=seed, kind=kind)
    return PR.photo_frame(x, y, 1.0, seed=seed)


def shelf(x, y, w, v, seed=0):
    """Настенная полка с книгами и горшком."""
    o = [shape(lib.rect_pts(x - w / 2, y, x + w / 2, y + 18), "#a8774a", "", w=3.4, seed=seed)]
    cx = x - w / 2 + 20
    for k in range(4 + v % 3):
        bw = 26 + 8 * ((k + v) % 3)
        bh = 90 + 25 * ((k * 2 + v) % 3)
        col = ("#c96f4a", "#4f7bb0", "#6f9a5a", "#d0a040", "#8a5aa0")[(k + v) % 5]
        o.append(shape(lib.rect_pts(cx, y - bh, cx + bw, y), col, "", w=3, seed=seed + 10 + k))
        cx += bw + 4
    o.append(PR.houseplant(x + w / 2 - 50, y, .45, t=0.0, seed=seed + 3))
    _dec("полка", (x - w / 2, y - 150, x + w / 2, y + 18))
    return "".join(o)


def _place(svg, fg, a, cam):
    return {"svg": svg, "fg": fg, "a": a, "cam": cam}


# ═════════════ спальня ═════════════
def bedroom(t, tod="day", v=0, curt=1.0, sun=None, door=True, stand=True):
    """Спальня (рилс 110 + декор): кровать с изголовьем, подушкой и покрывалом, окно со шторами, тумба с лампой, дверь,
    ковёр, картина и полка. Якоря: bed, mattress (верх матраса), pillow, hip (таз Димы в кровати: people.dima_bed(*a["hip"], .62)), foot (место
    кота в ногах, когда Дима лежит; на pillow — когда кровать пуста), window, stand (верх тумбы), door, floor. curt — шторы (0 задёрнуты, 1 открыты); sun — свет из окна поверх (по умолчанию утром и днём)."""
    m = -1 if v % 2 else 1                                          # раскладка: окно слева или справа
    wcol, fcol = _pick(WALLS, v), _pick(FLOORS, v, 1)
    bed = (540 - 100 * m, FLOOR, 1.25)
    mat = FLOOR - 118 * bed[2]
    pil = (bed[0] - 250, mat - 30)
    win = (540 + 60 * m, 960.0)
    stand_ = (540 + 470 * m, FLOOR)
    door_ = (540 + 760 * m, FLOOR)
    o = [wall(wcol, fcol, seed=v * 100)]
    o.append(sky_window(win[0], win[1], 400, 500, tod, t, curt, _pick(CURTS, v, 2), seed=3 + v))
    o.append(picture(540 - 430 * m, 760, v, seed=40 + v))
    o.append(shelf(540 - 420 * m, 1030, 300, v, seed=60 + v))
    if door:
        o.append(PR.door(door_[0], door_[1], 1.0, ajar=0.0, seed=2 + v))
        _dec("дверь", (door_[0] - 236, door_[1] - 960, door_[0] + 236, door_[1]))
    if stand:
        o.append(shape(lib.rrect(stand_[0] - 110, stand_[1] - 300, stand_[0] + 110, stand_[1], 10), "#a8774a",
                       blob(lib.rect_pts(stand_[0] - 110, stand_[1] - 160, stand_[0] + 110, stand_[1] - 150), "#8a6038"), w=4, seed=620))
        o.append(PR.table_lamp(stand_[0] - 50, stand_[1] - 300, .7, on=1.0 if tod in ("evening", "night") else 0.0, seed=7, table=False))
        o.append(PR.book_closed(stand_[0] + 55, stand_[1] - 300, .5))
        _dec("тумба с лампой", (stand_[0] - 110, stand_[1] - 520, stand_[0] + 110, stand_[1]))
    o.append(rug(540, FLOOR + 80, 520, _pick(RUGS, v, 3), seed=80 + v))
    o.append(PR.bed(*bed, seed=1 + v))
    o.append(PR.pillow(pil[0] + 20, mat - 10, 1.3, seed=1 + v))
    o.append(PR.blanket(bed[0] + 120, mat + 4, 1.0, w=520, h=90, seed=2 + v, col="quilt", bump=.6))
    o.append(shape(ellipse_pts(bed[0] + 330, FLOOR - 8, 46, 14, 12), _pick(RUGS, v, 1)[1], "", w=3, seed=90 + v))   # тапки
    o.append(shape(ellipse_pts(bed[0] + 400, FLOOR - 6, 46, 14, 12), _pick(RUGS, v, 1)[1], "", w=3, seed=91 + v))
    _dec("кровать", (bed[0] - 288 * bed[2], FLOOR - 330 * bed[2], bed[0] + 290 * bed[2], FLOOR))
    sun = (1.0 if tod in ("morning", "day") else 0.0) if sun is None else sun
    fg = ""
    if sun > 0:
        fg += PR.glow(win[0], win[1] - 250, 860, .45 * sun, "#fff1b0")
        fg += (f'<path d="M{win[0] - 200} {win[1] - 500} L{win[0] + 200} {win[1] - 500} L{win[0] + 680 * m} {FLOOR + 300} '
               f'L{win[0] - 520 * m} {FLOOR + 300} Z" fill="#fff4c0" opacity="{.28 * sun:.3f}"/>')
    if tod == "night":
        fg += _rect(-1400, -1400, 2600, 2900, "#1d2448", .45)
    a = {"bed": bed, "mattress": mat, "pillow": pil, "hip": (bed[0] + 60, mat + 10), "foot": (bed[0] + 260, mat - 4), "window": win,
         "stand": (stand_[0], stand_[1] - 300), "door": door_, "floor": FLOOR}
    return _place("".join(o), fg, a, (600.0, 1040.0, .95))


# ═════════════ кухня ═════════════
def kitchen(t, tod="morning", v=0, bus_u=None, people_run=False):
    """Кухня (рилс 110 + обстановка): плитка-фартук, окно на улицу (небо по времени, автобус по bus_u), стол с чайником,
    кружкой и тарелкой, часы на стене, полка с банками, табурет. Якоря: table (центр переднего края крышки), table_top
    (y крышки), window, clock, stool, floor."""
    m = -1 if v % 2 else 1
    wcol, fcol = _pick(("#f3dcc0", "#e6efe4", "#f1e4d4", "#e3e7f1"), v), _pick(FLOORS, v, 2)
    o = [wall(wcol, fcol, stripes=False, seed=v * 100 + 1)]
    for i in range(-6, 18):                                          # плитка-фартук
        o.append(line([(i * 90, 1010), (i * 90, 1190)], 2, lib.mul(wcol, (.85, .85, .85)), taper=0, wmin=1, seed=300 + i, op=.8))
    for j in range(3):
        o.append(line([(-1400, 1010 + 60 * j), (2600, 1010 + 60 * j)], 2, lib.mul(wcol, (.85, .85, .85)), taper=0, wmin=1, seed=330 + j, op=.8))
    win = (540 - 260 * m, 980.0)
    o.append(street_view(win[0], win[1], 430, 470, tod, t, bus_u=bus_u, people_run=people_run, seed=v))
    o.append(curtains(win[0], win[1], 430, 470, 1.0, _pick(CURTS, v, 1), seed=20 + v))
    _dec("окно на улицу", (win[0] - 295, win[1] - 520, win[0] + 295, win[1] + 26))
    clk = (540 + 300 * m, 560.0)
    ah, am = PR.clock_hm(8, 0)
    o.append(PR.clock(clk[0], clk[1], 80, ah, am, seed=3 + v))
    _dec("часы", (clk[0] - 80, clk[1] - 80, clk[0] + 80, clk[1] + 80))
    o.append(shelf(540 + 330 * m, 820, 320, v + 1, seed=70 + v))
    ty = FLOOR - 330
    tab = (540 + 120 * m, ty)
    o.append(PR.desk(tab[0], ty, w=560, depth=90, leg_h=320, seed=9 + v))
    o.append(PR.coffee_pot(tab[0] + 170 * m, ty - 30, .7, seed=v))
    o.append(PR.mug(tab[0] - 40 * m, ty - 24, 1.1, col=("red", "blue", "green")[v % 3], coffee=True, steam=.6, t=t, seed=v))
    o.append(shape(ellipse_pts(tab[0] + 60 * m, ty - 20, 70, 14, 16), "#f7f1e3", "", w=3, seed=95 + v))   # тарелка
    _dec("стол с чайником", (tab[0] - 280, ty - 200, tab[0] + 280, FLOOR))
    stool_ = (tab[0] - 330 * m, FLOOR - 300 * .9)
    o.append(PR.stool(stool_[0], stool_[1], .9, seed=4 + v))
    a = {"table": tab, "table_top": ty, "window": win, "clock": clk, "stool": stool_, "floor": FLOOR}
    return _place("".join(o), "", a, (600.0, 1040.0, .95))


def street_view(x, y, w, h, tod, t, bus_u=None, people_run=False, seed=0):
    """Вид в окно на улицу: небо по времени, дома и дерево, дорога; bus_u — автобус уезжает (0…1), None — нет."""
    c = lib.clip_rect(x - w / 2, y - h, w, h)
    sky = {"morning": "#f6d9b4", "day": "#bfe3f5", "evening": "#8fa3d6", "night": "#1d2448"}[tod]
    inner = [_rect(x - w / 2, y - h, x + w / 2, y, sky)]
    if tod == "day":
        inner.append(PR.sun(x + w * .3, y - h * .78, 30, 1.0, t, seed=seed + 1))
    inner.append(PR.house(x - w * .25, y - h * .3, .55, warm=1.0 if tod in ("evening", "night") else .6, seed=seed))
    inner.append(PR.tree(x + w * .28, y - h * .3, .55, t=t, seed=seed))
    inner.append(_rect(x - w / 2, y - h * .3, x + w / 2, y, "#9aa3ad"))
    if bus_u is not None:
        inner.append(PR.bus(x - 60 + 500 * bus_u, y - h * .12, .55, u=bus_u, seed=1, puff=bus_u))
    o = f'<g clip-path="url(#{c})">{"".join(inner)}</g>'
    o += f'<rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" fill="none" stroke="#f7f1e3" stroke-width="22"/>'
    o += line([(x, y - h), (x, y)], 14, "#f7f1e3", taper=0, wmin=1, seed=700)
    o += _rect(x - w / 2 - 30, y, x + w / 2 + 30, y + 26, "#e8dcc4")
    return o


# ═════════════ прихожая ═════════════
def hall(t, tod="morning", v=0, ajar=0.0):
    """Прихожая: входная дверь, вешалка с курткой, зеркало, обувница с кроссовками, коврик, маленькое окно с небом."""
    m = -1 if v % 2 else 1
    o = [wall(_pick(WALLS, v, 4), _pick(FLOORS, v, 3), seed=v * 100 + 2)]
    door_ = (540 + 250 * m, FLOOR)
    o.append(PR.door(door_[0], door_[1], 1.0, ajar=ajar, seed=5 + v))
    _dec("входная дверь", (door_[0] - 236, door_[1] - 960, door_[0] + 236, door_[1]))
    o.append(PR.coat_rack(540 - 300 * m, 700, .8, coat=1 + v % 2, t=t, seed=v))
    _dec("вешалка", (540 - 300 * m - 210, 650, 540 - 300 * m + 210, 1100))
    mir = (540 - 300 * m, 980.0)
    o.append(shape(ellipse_pts(mir[0], mir[1], 90, 120, 30), "#c8dcea", line([(mir[0] - 40, mir[1] - 60), (mir[0] - 10, mir[1] - 90)], 4,
                                                                          "#ffffff", seed=11), w=5, seed=12))
    _dec("зеркало", (mir[0] - 90, mir[1] - 120, mir[0] + 90, mir[1] + 120))
    o.append(shape(lib.rect_pts(540 - 300 * m - 200, FLOOR - 160, 540 - 300 * m + 200, FLOOR), "#a8774a", "", w=4, seed=13))
    for k in range(3):
        o.append(shape(ellipse_pts(540 - 300 * m - 130 + 120 * k, FLOOR - 175, 50, 18, 12), ("#e2453a", "#4f7bb0", "#ffffff")[(k + v) % 3], "",
                       w=3, seed=14 + k))
    _dec("обувница", (540 - 300 * m - 200, FLOOR - 200, 540 - 300 * m + 200, FLOOR))
    o.append(sky_window(540 - 30 * m, 640, 220, 260, tod, t, 1.0, _pick(CURTS, v, 3), seed=30 + v))
    o.append(rug(door_[0], FLOOR + 70, 300, _pick(RUGS, v, 4), seed=40 + v))
    o.append(picture(540 + 620 * m, 760, v + 2, seed=44 + v))
    o.append(shelf(540 + 620 * m, 1000, 260, v + 2, seed=46 + v))
    o.append(PR.houseplant(540 - 620 * m, FLOOR, .7, t=t, seed=v + 2))
    _dec("растение", (540 - 620 * m - 80, FLOOR - 260, 540 - 620 * m + 80, FLOOR))
    a = {"door": door_, "rack": (540 - 300 * m, 700), "mirror": mir, "floor": FLOOR}
    return _place("".join(o), "", a, (600.0, 1040.0, .95))


# ═════════════ комната со столом ═════════════
def study(t, tod="evening", v=0, laptop=True, lamp=1.0):
    """Комната с рабочим столом: стол с ноутбуком, книгами и кружкой, стул, настольная лампа, книжный шкаф, окно со шторами,
    картина, ковёр. Якоря: desk (центр переднего края), desk_top (y крышки), chair (x, y сиденья), hip (таз сидящего Димы),
    window, floor."""
    m = -1 if v % 2 else 1
    o = [wall(_pick(WALLS, v, 5), _pick(FLOORS, v, 4), seed=v * 100 + 3)]
    win = (540 + 280 * m, 960.0)
    o.append(sky_window(win[0], win[1], 380, 470, tod, t, 1.0, _pick(CURTS, v, 4), seed=50 + v))
    o.append(PR.bookshelf(540 - 400 * m, FLOOR, 300, 700, shelves=4, seed=v))
    _dec("книжный шкаф", (540 - 400 * m - 150, FLOOR - 700, 540 - 400 * m + 150, FLOOR))
    o.append(picture(540 - 20 * m, 600, v + 1, seed=60 + v))
    ty = FLOOR - 330
    dsk = (540 + 140 * m, ty)
    o.append(rug(540, FLOOR + 80, 520, _pick(RUGS, v, 5), seed=70 + v))
    o.append(PR.desk(dsk[0], ty, w=600, depth=100, leg_h=320, seed=11 + v))
    if laptop:
        o.append(PR.laptop(dsk[0] + 40 * m, ty - 10, .7, open_=1.0, screen="dark", t=t, seed=v))
    o.append(PR.table_lamp(dsk[0] + 230 * m, ty, .7, on=lamp if tod in ("evening", "night") else 0.0, seed=8 + v, table=False))
    o.append(PR.mug(dsk[0] - 200 * m, ty - 8, .9, col=("blue", "red", "green")[v % 3], coffee=True, steam=.4, t=t, seed=v))
    for k in range(3):
        o.append(shape(lib.rect_pts(dsk[0] - 160 * m - 70, ty - 18 - 16 * k, dsk[0] - 160 * m + 40, ty - 4 - 16 * k),
                       ("#c96f4a", "#4f7bb0", "#6f9a5a")[(k + v) % 3], "", w=3, seed=20 + k))
    _dec("стол с ноутбуком", (dsk[0] - 300, ty - 260, dsk[0] + 300, FLOOR))
    chair_ = (dsk[0] - 300 * m, FLOOR - 240)
    a = {"desk": dsk, "desk_top": ty, "chair": chair_, "hip": (chair_[0], chair_[1] - 10), "window": win, "floor": FLOOR}
    fg = _rect(-1400, -1400, 2600, 2900, "#1d2448", .35) if tod == "night" else ""
    return _place("".join(o), fg, a, (600.0, 1040.0, .95))


# ═════════════ коридор у аудитории ═════════════
def corridor(t, tod="day", v=0, ajar=0.0, number="205"):
    """Коридор у аудитории: дверь с табличкой номера (number="" — без таблички; номер только из речи сценария), доска объявлений с листками, скамья, окно с небом, растение, плитка пола."""
    m = -1 if v % 2 else 1
    o = [wall(_pick(("#dfe6e9", "#e8e1d4", "#dfe9e0"), v), "#c9c4b8", stripes=False, seed=v * 100 + 4)]
    for i in range(-8, 18):                                         # плитка пола
        o.append(line([(i * 160, FLOOR), (i * 160 - 120, FLOOR + 400)], 2, "#b0aa9c", taper=0, wmin=1, seed=400 + i, op=.7))
    door_ = (540 + 260 * m, FLOOR)
    o.append(PR.door(door_[0], door_[1], 1.0, ajar=ajar, seed=4 + v, col=("#8fa7c9", "#c99a6b", "#9fb88f")[v % 3]))
    if number:                                                       # пустой номер — без таблички (не пустой белый прямоугольник)
        o.append(shape(lib.rrect(door_[0] - 80, FLOOR - 1110, door_[0] + 80, FLOOR - 1010, 10), "#ffffff", "", w=4, seed=630))
        o.append(f'<text x="{door_[0]}" y="{FLOOR - 1036}" font-family="IDB" font-size="70" text-anchor="middle" fill="#1d2448">{number}</text>')
    _dec("дверь аудитории", (door_[0] - 236, FLOOR - 1110, door_[0] + 236, FLOOR))
    brd = (540 - 300 * m, 760.0)
    o.append(PR.cork_board(brd[0], brd[1], 360, 260, seed=v))
    _dec("доска объявлений", (brd[0] - 180, brd[1] - 130, brd[0] + 180, brd[1] + 130))
    o.append(PR.bench(540 - 300 * m, FLOOR, .9, seed=v))
    _dec("скамья", (540 - 300 * m - 260, FLOOR - 260, 540 - 300 * m + 260, FLOOR))
    o.append(PR.window(540 - 640 * m, 900, 300, 420, mode=win_mode(tod), t=t, seed=7 + v, curtain=False))
    o.append(PR.houseplant(540 + 600 * m, FLOOR, .8, t=t, seed=v))
    _dec("растение", (540 + 600 * m - 90, FLOOR - 300, 540 + 600 * m + 90, FLOOR))
    ah, am = PR.clock_hm(9, 5)
    o.append(PR.clock(540 + 640 * m, 560, 70, ah, am, seed=6 + v))
    o.append(picture(540 - 300 * m, 460, v + 3, seed=48 + v))
    _dec("часы", (540 + 640 * m - 70, 490, 540 + 640 * m + 70, 630))
    a = {"door": door_, "board": brd, "bench": (540 - 300 * m, FLOOR), "floor": FLOOR}
    return _place("".join(o), "", a, (600.0, 1040.0, .95))


# ═════════════ улица ═════════════
def street(t, tod="morning", v=0, bus_u=None):
    """Улица у остановки: небо по времени суток (солнце/луна), дома, деревья, остановка со скамьёй, фонарь, дорога с
    разметкой, тротуар. bus_u — автобус подъезжает/уезжает. Якоря: stop (скамья), road (y дороги), floor (тротуар)."""
    sky = {"morning": ("#f6d9b4", "#fbe9d2"), "day": ("#bfe3f5", "#e3f2fa"), "evening": ("#8fa3d6", "#f2b38a"), "night": ("#1d2448", "#2d3770")}[tod]
    o = [_rect(-1400, -1400, 2600, 1100, sky[0]), _rect(-1400, 700, 2600, 1100, sky[1], .8)]
    if tod == "night":
        o.append(PR.moon(900, 300, 60))
    elif tod == "day":
        o.append(PR.sun(880, 300, 60, 1.0, t, seed=v))
    for k in range(3):
        hx = -100 + 420 * k + 60 * (v % 3)
        o.append(PR.house(hx, 1100, .9 + .15 * ((k + v) % 2), warm=1.0 if tod in ("evening", "night") else .7, seed=v + k))
        _dec("дом", (hx - 220, 700, hx + 220, 1100))
    for k in range(2):
        o.append(PR.tree(250 + 560 * k, 1110, .9, t=t, seed=v + 5 + k))
    if tod != "night":
        for k in range(2):
            o.append(PR.cloud(150 + 600 * k + 80 * (v % 3), 420 + 60 * k, 200, 110, seed=v + k, col="#ffffff"))
    for k in range(-3, 9):                                          # забор вдоль тротуара
        o.append(shape(lib.rect_pts(k * 160, 1040, k * 160 + 22, 1100), "#a8774a", "", w=2.6, seed=200 + k))
    o.append(line([(-500, 1060), (1600, 1060)], 5, "#a8774a", taper=0, wmin=1, seed=230))
    _dec("деревья", (100, 800, 950, 1110))
    _dec("забор", (-480, 1040, 1440, 1100))
    o.append(shape(lib.rect_pts(150, 900, 166, 1400), "#555b66", "", w=3, seed=33))        # фонарь
    o.append(shape(ellipse_pts(158, 892, 34, 22, 14), "#fff1b0" if tod in ("evening", "night") else "#dfe4ea", "", w=3, seed=34))
    _dec("фонарь", (120, 860, 200, 1400))
    o.append(_rect(-1400, 1100, 2600, 1300, "#8c939c"))
    for k in range(-4, 12):
        o.append(_rect(k * 220, 1195, k * 220 + 120, 1210, "#f4f0e6"))
    o.append(_rect(-1400, 1300, 2600, 1400, "#c9c1b2"))
    o.append(_rect(-1400, 1400, 2600, 2900, "#b9b1a2"))
    o.append(line([(-1400, 1300), (2600, 1300)], 4, seed=9))
    if bus_u is not None:
        o.append(PR.bus(300 + 900 * bus_u, 1200, 1.0, u=bus_u, seed=v, puff=bus_u))
    o.append(PR.bench(760, 1400, .9, seed=v))
    o.append(shape(lib.rect_pts(960, 760, 980, 1400), "#555b66", "", w=3, seed=31))       # столб остановки
    o.append(shape(lib.rrect(900, 700, 1040, 800, 10), "#4f7bb0", "", w=4, seed=32))
    _dec("остановка", (680, 700, 1040, 1400))
    a = {"stop": (760, 1400), "road": 1200, "floor": 1400}
    return _place("".join(o), "", a, (560.0, 1000.0, .9))


PLACES = {"bedroom": bedroom, "kitchen": kitchen, "hall": hall, "study": study, "corridor": corridor, "street": street}
