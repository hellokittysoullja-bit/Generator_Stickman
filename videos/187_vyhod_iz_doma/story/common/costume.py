"""Костюмы кота рилсов 133, 135, 136 (владелец 26.11: «логично… без артефактов»). Всё — в координатах рисунка кота (cat.py:
CX 836, туловище 744…928 × 1142…1296, шея 1146, глаза 1072 ± 38, лоб ≈ 990…1030) и кладётся в cat.WEAR, поэтому одежда
рисуется внутри групп кота: сжимается с телом, наклоняется с головой, предмет идёт за правой лапой. Ничего не заходит на
глаза и морду (ниже 1034 по голове не рисуется), лапы кота лежат поверх одежды.
    import costume; costume.use("overalls")   # спецовка (133) | "host" — жилетка ведущего и ключ (135) | "sport" (136)
"""
import math

import cat as CT
import lib
from ink import band, ellipse_pts
from lib import blob, line, shape

STITCH = "#f2b04a"


def _dash(p0, p1, col=STITCH, n=6, w=2.2, seed=0):
    o = ""
    for i in range(n):
        a, b = i / n, (i + .55) / n
        o += line([(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a), (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)],
                  w, col, taper=0, wmin=1, seed=seed + i)
    return o


# ═════════════ 133: спецовка (комбинезон с нагрудником) и гаечный ключ в кармане ═════════════
DEN, DEN_SH, DEN_D = "#3f73b8", "#2f5c98", "#24497c"


def wrench_pts(x, y, k=1.0, rot=0.0):
    """Гаечный ключ: рукоять и зев сверху (центр низа рукояти — (x, y))."""
    body_ = [(-7, 0), (-7, -64), (-17, -72), (-19, -90, 1), (-8, -96, 1), (-6, -84), (6, -84), (8, -96, 1), (19, -90, 1), (17, -72), (7, -64), (7, 0)]
    return lib.T(body_, x, y, k, rot)


def overalls_body():
    o = []
    pts = [(794, 1166, 1), (878, 1166, 1), (884, 1224), (916, 1222), (922, 1250), (906, 1300, 1), (766, 1300, 1), (750, 1250), (756, 1222),
           (788, 1224)]
    inner = blob([(850, 1166), (884, 1224), (922, 1250), (906, 1300), (860, 1300), (880, 1240)], DEN_SH, .8)
    inner += line([(836, 1262), (836, 1300)], 2.6, DEN_D, seed=5301)                      # шов штанин
    inner += _dash((796, 1176), (876, 1176), seed=5310) + _dash((758, 1232), (914, 1232), n=9, seed=5320)
    inner += shape(lib.rect_pts(812, 1188, 860, 1216), DEN_SH, _dash((814, 1194), (858, 1194), n=4, seed=5330), w=2.6, seed=5302)   # карман
    o.append(shape(pts, DEN, inner, w=4.2, seed=5300))
    for sx in (-1, 1):                                                                    # лямки к плечам (под голову)
        x0 = 836 + sx * 36
        o.append(shape([(x0 - 9, 1172, 1), (x0 + 9, 1172, 1), (x0 + 6 + sx * 4, 1136, 1), (x0 - 10 + sx * 4, 1136, 1)], DEN_D, "", w=3, seed=5306 + sx))
        o.append(shape(ellipse_pts(x0, 1176, 7.5, 7.5, 10), "#f2c14e", "", w=2.4, seed=5308 + sx))
    return "".join(o)


# ═════════════ 135: жилетка ведущего и большой ключ ═════════════
VEST, VEST_SH = "#9c2a3a", "#7a1d2b"
GOLD, GOLD_SH = "#f2c14e", "#c8952a"


def vest_body():
    o = []
    for sx, sd in ((-1, 5400), (1, 5410)):
        # полочка жилетки: от плеча вниз до края тела, вырез мысом к середине
        pts = [(836 + sx * 46, 1140, 1), (836 + sx * 80, 1160), (836 + sx * 92, 1220), (836 + sx * 88, 1286, 1), (836 + sx * 10, 1292, 1),
               (836 + sx * 4, 1236, 1), (836 + sx * 22, 1176)]
        inner = blob([(836 + sx * 60, 1150), (836 + sx * 92, 1220), (836 + sx * 88, 1286), (836 + sx * 66, 1286), (836 + sx * 70, 1200)], VEST_SH, .8)
        inner += line([(836 + sx * 30, 1250), (836 + sx * 70, 1250)], 3, VEST_SH, seed=sd + 1)       # прорезной карман
        o.append(shape(pts, VEST, inner, w=4.2, seed=sd))
    for j in range(3):
        o.append(shape(ellipse_pts(826, 1212 + 26 * j, 6.5, 6.5, 10), GOLD, "", w=2.2, seed=5420 + j))
    # бабочка у шеи
    o.append(shape([(836, 1150, 1), (806, 1134, 1), (806, 1166, 1)], "#1f2430", "", w=2.6, seed=5430))
    o.append(shape([(836, 1150, 1), (866, 1134, 1), (866, 1166, 1)], "#1f2430", "", w=2.6, seed=5431))
    o.append(shape(ellipse_pts(836, 1150, 8, 8, 10), "#3a4150", "", w=2.4, seed=5432))
    return "".join(o)


def key_pts():
    """Большой старинный ключ (локально: кольцо вверху, стержень вниз, бородка внизу справа)."""
    return None


def big_key(x, y, k=1.0, rot=0.0, glow=0.0, sd=5440):
    """Ключ: (x, y) — точка хвата (середина стержня под кольцом), длина ~170·k вниз."""
    o = ""
    if glow > 0:
        o += f'<circle cx="0" cy="40" r="120" fill="#fff1a8" opacity="{.45 * glow:.3f}"/>'
    o += shape(lib.rect_pts(-8, -10, 8, 150), GOLD, blob(lib.rect_pts(2, -10, 8, 150), GOLD_SH, .7), w=3.4, seed=sd)
    o += shape([(8, 106, 1), (40, 106, 1), (40, 122, 1), (28, 122, 1), (28, 134, 1), (40, 134, 1), (40, 150, 1), (8, 150, 1)], GOLD,
               "", w=3.4, seed=sd + 1)
    ring_o = ellipse_pts(0, -48, 40, 40, 22)
    o += shape(ring_o, GOLD, blob(ellipse_pts(12, -40, 26, 30, 14), GOLD_SH, .6) + shape(ellipse_pts(0, -48, 18, 18, 16), "#7a5a1e", "", w=2.6,
                                                                                         seed=sd + 2), w=3.6, seed=sd + 3)
    o += line([(-14, -70), (-24, -50)], 3, "#fff6d0", seed=sd + 4, op=.8)
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f}) scale({k:.4f})">{o}</g>'


KEY_STATE = {"rot": 200.0, "up": 182.0, "glow": 0.0}


def key_hold(tip, raised):
    """Ключ в правой лапе: лапа держит кольцо, стержень и бородка смотрят вверх (у плеча); поднята лапа — ключ поднят прямо вверх."""
    rot = KEY_STATE["rot"] * (1 - raised) + KEY_STATE["up"] * raised
    k = .62
    return (f'<g transform="translate({tip[0] + 4:.2f} {tip[1] - 8:.2f}) rotate({rot:.2f}) scale({k}) translate(0 48)">'
            f'{big_key(0, 0, 1.0, 0.0, KEY_STATE["glow"])}</g>')


# ═════════════ 136: спортивный костюм, повязка, свисток, полотенце ═════════════
SUIT, SUIT_SH = "#d8352a", "#a8251c"
STRIPE = "#ffffff"


def sport_body():
    o = []
    pts = [(790, 1142), (882, 1142), (918, 1180), (930, 1240), (914, 1298, 1), (758, 1298, 1), (742, 1240), (754, 1180)]
    inner = blob([(860, 1140), (930, 1180), (930, 1300), (874, 1300), (888, 1220)], SUIT_SH, .85)
    inner += line([(836, 1160), (836, 1296)], 3.4, "#7a1a14", seed=5501)                         # молния
    inner += blob(ellipse_pts(836, 1206, 5, 8, 8), "#d9d9d9")
    inner += blob(lib.rect_pts(750, 1272, 922, 1298), SUIT_SH)                                       # резинка
    inner += line([(752, 1272), (920, 1272)], 2.4, "#7a1a14", seed=5502)
    for sx in (-1, 1):                                                                             # белые полосы по бокам
        inner += line([(836 + sx * 84, 1176), (836 + sx * 94, 1240), (836 + sx * 84, 1294)], 6, STRIPE, taper=0, wmin=1, seed=5503 + sx)
    o.append(shape(pts, SUIT, inner, w=4.4, seed=5500))
    # воротник-стойка
    for sx in (-1, 1):
        o.append(shape([(836 + sx * 4, 1150, 1), (836 + sx * 50, 1138, 1), (836 + sx * 46, 1166, 1), (836 + sx * 6, 1174, 1)], SUIT, "", w=3,
                       seed=5506 + sx))
    # полотенце на шее: петля за шеей и два конца на груди
    for sx, sd in ((-1, 5510), (1, 5512)):
        tw = [(836 + sx * 58, 1132, 1), (836 + sx * 30, 1136), (836 + sx * 22, 1214), (836 + sx * 30, 1226, 1), (836 + sx * 58, 1222, 1), (836 + sx * 64, 1170)]
        tin = line([(836 + sx * 26, 1206), (836 + sx * 60, 1204)], 4, "#5aa8e0", seed=sd + 1) + line([(836 + sx * 25, 1196), (836 + sx * 61, 1194)], 2, "#5aa8e0",
                                                                                                      seed=sd + 2)
        tin += blob([(836 + sx * 50, 1140), (836 + sx * 64, 1170), (836 + sx * 58, 1222), (836 + sx * 46, 1222)], "#d9dee6", .7)
        o.append(shape(tw, "#f6f7fb", tin, w=3.4, seed=sd))
    # свисток на шнурке (во рту — SPORT["blow"] > .5: тогда его рисует headband() в группе головы)
    if SPORT["blow"] <= .5:
        o.append(line([(816, 1150), (826, 1180), (836, 1204)], 2.4, "#2a2a2a", seed=5520))
        o.append(line([(856, 1150), (846, 1180), (836, 1204)], 2.4, "#2a2a2a", seed=5521))
        o.append(whistle(818, 1206))
    else:
        o.append(line([(816, 1150), (812, 1146)], 2.4, "#2a2a2a", seed=5524))
        o.append(line([(856, 1150), (860, 1146)], 2.4, "#2a2a2a", seed=5525))
    return "".join(o)


SPORT = {"blow": 0.0}


def whistle(x, y, rot=0.0):
    """Свисток: (x, y) — левый верх корпуса (мундштук слева)."""
    wh = [(0, 0, 1), (34, 0), (44, 12), (34, 24), (0, 24, 1)]
    o = shape(wh, "#c9ced6", blob([(8, 4), (30, 4), (32, 12), (8, 12)], "#f2f4f7", .8) + blob(ellipse_pts(28, 14, 5, 4, 8), "#4a4f58"), w=2.8, seed=5522)
    o += shape(lib.rect_pts(-10, 4, 2, 20), "#c9ced6", "", w=2.6, seed=5523)
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f})">{o}</g>'


def sport_sleeve(kind, pts, sx):
    """Рукав олимпийки на передней лапе: на стоячей — от груди до запястья, на поднятой — плечо и локоть."""
    if kind == "leg":
        (fx, y0), (_, b) = pts
        y1 = y0 + (b - y0) * .45
        p = [(fx - 21, y0 - 6, 1), (fx + 21, y0 - 6, 1), (fx + 21, y1, 1), (fx - 21, y1, 1)]
        inner = line([(fx + sx * 12, y0), (fx + sx * 12, y1 - 2)], 4.4, STRIPE, taper=0, wmin=1, seed=5530 + sx)
        inner += blob(lib.rect_pts(fx - 21, y1 - 8, fx + 21, y1), SUIT_SH)
        return shape(p, SUIT, inner, w=3.6, seed=5532 + sx)
    a, m, tip = pts
    p2 = (m[0] + (tip[0] - m[0]) * .55, m[1] + (tip[1] - m[1]) * .55)
    arm = band([a, m, p2], 46, 42, step=4, cap=False)
    inner = line([(a[0] + sx * 10, a[1]), (m[0] + sx * 10, m[1]), (p2[0] + sx * 10, p2[1])], 4.4, STRIPE, taper=0, wmin=1, seed=5536 + sx)
    return shape(arm, SUIT, inner, w=3.6, seed=5538 + sx)


def headband():
    """Повязка на лбу: над глазами (ниже 1034 не заходит), под ушами."""
    pts = [(752, 1012), (790, 998), (836, 994), (882, 998), (920, 1012), (922, 1032), (882, 1020), (836, 1016), (790, 1020), (750, 1032)]
    inner = line([(756, 1022), (790, 1010), (836, 1006), (882, 1010), (918, 1022)], 3.4, "#ffffff", taper=0, wmin=1, seed=5541)
    o = shape(pts, SUIT, inner, w=3.6, seed=5540)
    # завязки сбоку справа
    o += shape([(918, 1018, 1), (948, 1006), (956, 1022, 1), (936, 1030)], SUIT, "", w=3, seed=5542)
    o += shape([(918, 1024, 1), (944, 1040), (936, 1054, 1), (922, 1036)], SUIT, "", w=3, seed=5543)
    if SPORT["blow"] > .5:      # свисток во рту: мундштук у рта, корпус вбок вправо, шнурок уходит вниз к шее
        o += line([(812, 1146), (826, 1134)], 2.4, "#2a2a2a", seed=5526) + line([(860, 1146), (850, 1134)], 2.4, "#2a2a2a", seed=5527)
        o += whistle(842, 1116, 8)
    return o


# ═════════════ 128: строгий пиджак синоптика, рубашка, галстук и указка ═════════════
JK, JK_SH, JK_D, TIE = "#5b6472", "#454c58", "#2c313a", "#2f5fd0"
POINTER = {"ang": -40.0, "on": True}       # угол указки в координатах рисунка кота (0 — вправо, −90 — вверх)


def forecast_body():
    cx = CT.CX
    o = shape([(cx - 30, 1144, 1), (cx + 30, 1144, 1), (cx + 16, 1236, 1), (cx - 16, 1236, 1)], "#fbf8f1", "", w=3, seed=7001)
    o += shape([(cx, 1150, 1), (cx - 13, 1162, 1), (cx - 9, 1222, 1), (cx, 1238, 1), (cx + 9, 1222, 1), (cx + 13, 1162, 1)], TIE, "", w=3, seed=7002)
    o += shape(ellipse_pts(cx, 1153, 13, 9, 10), TIE, "", w=3, seed=7003)
    for s_ in (-1, 1):
        pts = [(cx + s_ * 30, 1142), (cx + s_ * 62, 1142), (cx + s_ * 88, 1172), (cx + s_ * 96, 1250), (cx + s_ * 80, 1298),
               (cx + s_ * 20, 1298), (cx + s_ * 16, 1240)]
        inner = blob([(cx + s_ * 70, 1150), (cx + s_ * 94, 1190), (cx + s_ * 92, 1296), (cx + s_ * 76, 1296)], JK_SH, .7)
        o += shape(pts, JK, inner, w=4, seed=7010 + s_)
        o += line([(cx + s_ * 30, 1144), (cx + s_ * 46, 1190), (cx + s_ * 22, 1236)], 3, JK_D, seed=7020 + s_)
    for j in range(2):
        o += blob(ellipse_pts(cx + 26, 1254 + 22 * j, 5, 5, 8), JK_D)
    o += line([(cx - 76, 1214), (cx - 50, 1214)], 3, JK_D, seed=7030)
    return o


def forecast_sleeve(kind, pts, sx):
    """Рукав пиджака: на стоячей лапе — до середины, на поднятой — плечо и локоть, манжета рубашки."""
    if kind == "leg":
        (fx, y0), (_, b) = pts
        y1 = y0 + (b - y0) * .5
        p = [(fx - 22, y0 - 8, 1), (fx + 22, y0 - 8, 1), (fx + 22, y1, 1), (fx - 22, y1, 1)]
        inner = blob(lib.rect_pts(fx - 22, y1 - 8, fx + 22, y1), "#fbf8f1")
        return shape(p, JK, inner, w=3.6, seed=7050 + sx)
    a, m, tip = pts
    p2 = (m[0] + (tip[0] - m[0]) * .6, m[1] + (tip[1] - m[1]) * .6)
    arm = band([a, m, p2], 48, 44, step=4, cap=False)
    return shape(arm, JK, blob(ellipse_pts(p2[0], p2[1], 20, 20, 10), "#fbf8f1", .9), w=3.6, seed=7052 + sx)


def pointer_hold(tip, raised):
    """Указка в правой лапе (идёт за лапой): деревянная палка с красным кончиком."""
    if not POINTER["on"]:
        return ""
    a = math.radians(POINTER["ang"])
    L = 420.0
    p0 = (tip[0] - 30 * math.cos(a), tip[1] - 30 * math.sin(a))
    p1 = (tip[0] + L * math.cos(a), tip[1] + L * math.sin(a))
    o = line([p0, p1], 12, "#7a4b28", taper=0, wmin=1, seed=7060)
    o += blob(ellipse_pts(p1[0], p1[1], 11, 11, 10), "#e2453a")
    o += shape(ellipse_pts(tip[0] + 4, tip[1], 24, 21, 12), CT.CAT, "", w=4.4, seed=7061)
    return o


def use(name):
    CT.WEAR.clear()
    if name == "overalls":
        CT.WEAR["body"] = overalls_body
    elif name == "host":
        CT.WEAR["body"] = vest_body
        CT.WEAR["hold"] = key_hold
    elif name == "sport":
        CT.WEAR["body"] = sport_body
        CT.WEAR["sleeve"] = sport_sleeve
        CT.WEAR["head"] = headband
    elif name == "forecast":
        CT.WEAR["body"] = forecast_body
        CT.WEAR["sleeve"] = forecast_sleeve
        CT.WEAR["hold"] = pointer_hold
    elif name in ("detective", "driver", "anchor"):
        CT.WEAR["st"] = name        # эти три — через st кота (wear_body / wear_head / paw_item / sleeve), см. dress()
    elif name not in ("", "none", None):
        raise ValueError(f"нет костюма {name!r}: overalls, host, sport, forecast, detective, driver, anchor")


_ = math


# ═════════════ студия: костюмы рилсов 129, 130, 132 (через st кота) ═════════════
CAP, CAP_SH, VISOR, BADGE = "#2c3e66", "#1d2a48", "#14161c", "#e8c25a"
AJK, AJK_SH, AJK_HI, ASHIRT, ATIE, ATIE_SH = "#2c3a5e", "#1e2944", "#3c4c76", "#f7f5ef", "#d8352a", "#a8241c"


def driver_cap(st):
    h = []
    crown = [(764, 958, 1), (758, 924), (780, 896), (836, 884), (892, 894), (914, 922), (908, 958, 1)]
    h.append(shape(crown, CAP, blob([(870, 890), (914, 920), (910, 958), (872, 958)], CAP_SH, .9)
                   + line([(790, 904), (836, 896), (884, 904)], 3, "#4a5c86", seed=13010, op=.8), w=4.6, seed=13011))
    h.append(shape(lib.rect_pts(770, 940, 904, 962), "#14161c", "", w=3.2, seed=13012))
    h.append(shape(ellipse_pts(836, 922, 16, 14, 12), BADGE, blob(ellipse_pts(832, 918, 6, 5, 8), "#fff1b0"), w=2.6, seed=13013))
    visor = [(772, 962, 1), (790, 984), (836, 992), (882, 984), (900, 962, 1)]
    h.append(shape(visor, VISOR, blob([(800, 966), (870, 966), (860, 978), (812, 978)], "#3a3c44", .7), w=4.0, seed=13014))
    return f'<g transform="rotate(-4 836 960)">{"".join(h)}</g>'


def anchor_suit():
    o = []
    body = [(784, 1140), (888, 1140), (924, 1182), (940, 1246), (930, 1302, 1), (742, 1302, 1), (732, 1246), (748, 1182)]
    inner = blob([(870, 1150), (932, 1190), (940, 1300), (884, 1300), (892, 1220)], AJK_SH, .9)
    o.append(shape(body, AJK, inner, w=4.6, seed=13200))
    # рубашка клином и воротничок
    o.append(shape([(800, 1142, 1), (872, 1142, 1), (836, 1240, 1)], ASHIRT, "", w=3.4, seed=13201))
    for sx, sd in ((-1, 13202), (1, 13203)):
        o.append(shape([(836, 1150, 1), (836 + sx * 38, 1140, 1), (836 + sx * 30, 1172, 1)], ASHIRT, "", w=3.0, seed=sd))
    # галстук: узел и лопасть
    o.append(shape([(824, 1150, 1), (848, 1150, 1), (844, 1168, 1), (828, 1168, 1)], ATIE, "", w=3.0, seed=13204))
    o.append(shape([(828, 1168, 1), (844, 1168, 1), (854, 1226), (836, 1246, 1), (818, 1226)], ATIE, blob([(838, 1170), (846, 1170), (852, 1224), (840, 1236)], ATIE_SH, .8),
                   w=3.2, seed=13205))
    # лацканы
    for sx, sd in ((-1, 13206), (1, 13207)):
        lap = [(836 + sx * 4, 1240), (836 + sx * 40, 1144), (836 + sx * 62, 1150), (836 + sx * 46, 1190), (836 + sx * 56, 1200)]
        o.append(shape(lap, AJK_HI, "", w=3.4, seed=sd))
    # пуговица и нагрудный карман с платочком
    o.append(shape(ellipse_pts(836, 1262, 7, 7, 8), "#11151f", "", w=1.8, seed=13208))
    o.append(line([(880, 1200), (914, 1200)], 3, "#11151f", taper=0, wmin=1, seed=13209))
    o.append(shape([(886, 1200, 1), (896, 1186, 1), (906, 1200, 1)], ASHIRT, "", w=2.2, seed=13210))
    return "".join(o)



def dress(st=None, name=None, **kw):
    """Костюм в st кота (рилсы 129, 130, 132: wear_body / wear_head / paw_item / sleeve рисуются внутри групп кота).
    name — "detective" (плащ, шляпа, очки, лупа в левой лапе; kw: paw, loupe_on, loupe_rot, glint), "driver" (кепка),
    "anchor" (пиджак диктора). Без name — тот, что включён costume.use(...). Для WEAR-костюмов (overalls, host, sport,
    forecast) st не меняется: они уже рисуются внутри кота."""
    st = dict(st or {})
    name = name or CT.WEAR.get("st")
    if name == "detective":
        import costume129
        return costume129.dress(st, **kw)
    if name == "driver":
        st["wear_head"] = driver_cap
    elif name == "anchor":
        st["wear_body"] = anchor_suit()
        st["sleeve"] = (AJK, AJK_SH)
    return st
