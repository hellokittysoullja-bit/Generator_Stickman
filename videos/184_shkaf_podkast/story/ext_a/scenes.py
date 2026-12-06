"""Рилс 184 «ШКАФ ЖДЁТ, СЕРИАЛ ИДЁТ» — сцены (студия, формат 4, вид Н). Дима и кот; шкаф, сериал, наушники, спортзал."""
import math

from h4 import *  # noqa: F401,F403
from h4 import CT, PR, lib, people  # noqa: F401
from engine import camera, fx, layout, pose  # noqa: F401
import places as PL

HIT = stress(0, .3)
FL = PL.FLOOR
CLOTH = ("#e2453a", "#4f7bb0", "#6f9a5a", "#f2c14e", "#8a5aa0", "#ffffff", "#f08a5d")


# ═════════════ шкаф ═════════════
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


def wardrobe(x, k=1.0, open_=0.0, mess=1.0, web=0.0, t=0.0, bulge=0.0, seed=0, sleeve=0.0, main=True):
    """Шкаф на полу FL, центр x: ширина 460·k, высота 860·k. open_ — дверцы (0 закрыты, 1 распахнуты), mess 1 — бардак
    внутри, 0 — ровные стопки; web — паутина на углу; bulge — дверцы выпирают; sleeve — рукав и носок торчат из щели."""
    w, h = 230 * k, 860 * k
    x0, x1, y0, y1 = x - w, x + w, FL - h, FL - 30 * k
    o = [blob(ellipse_pts(x, FL, w * 1.05, 18 * k, 14), "#3a2a20", .2)]
    o.append(shape(lib.rect_pts(x0 - 14 * k, y0 - 26 * k, x1 + 14 * k, y0 + 4, ), "#8a6038", "", w=4, seed=seed + 1))   # карниз
    o.append(shape(lib.rect_pts(x0, y0, x1, FL - 10 * k), "#b98552", "", w=5, seed=seed + 2))
    for xx in (x0 + 30 * k, x1 - 30 * k):                                                       # ножки
        o.append(shape(lib.rect_pts(xx - 14 * k, FL - 16 * k, xx + 14 * k, FL), "#6b4a2b", "", w=3, seed=seed + 3))
    if open_ > 0.02:                                                                            # нутро
        o.append(shape(lib.rect_pts(x0 + 16 * k, y0 + 16 * k, x1 - 16 * k, y1), "#6b4a2b", "", w=3, seed=seed + 4))
        o.append(line([(x0 + 20 * k, y0 + 90 * k), (x1 - 20 * k, y0 + 90 * k)], 6, "#c9c4b8", taper=0, wmin=1, seed=seed + 5))
        for j, yy in enumerate((y0 + 430 * k, y0 + 620 * k)):
            o.append(shape(lib.rect_pts(x0 + 16 * k, yy, x1 - 16 * k, yy + 16 * k), "#d2a06a", "", w=3, seed=seed + 6 + j))
        for i in range(4):                                                                      # вешалки
            hx = x0 + (70 + 105 * i) * k
            col = CLOTH[(i + seed) % len(CLOTH)]
            rot = (18 * math.sin(i * 2.1 + t * 3) * mess)
            o.append(garment(hx, y0 + 190 * k, 1.05 * k, col, 0, rot, seed=seed + 20 + i))
        for j, yy in enumerate((y0 + 430 * k, y0 + 620 * k)):                                   # стопки
            for i in range(3):
                cx = x0 + (90 + 140 * i) * k
                for q in range(3):
                    col = CLOTH[(i * 3 + q + j + seed) % len(CLOTH)]
                    dx = mess * 26 * math.sin(i * 1.7 + q * 2.3 + j)
                    rot = mess * 20 * math.sin(i * 2.9 + q * 1.3 + j * 2)
                    o.append(garment(cx + dx * k, yy - (22 + 40 * q) * k, .9 * k, col, 1, rot, seed=seed + 40 + i * 9 + q + j * 30))
        if mess > .5:
            o.append(garment(x0 + 120 * k, y1 - 50 * k, 1.1 * k, "#4f7bb0", 2, -70, seed=seed + 90))
            o.append(PR.striped_sock(x1 - 110 * k, y1 - 40 * k, 1.1 * k, rot=20, seed=seed + 91))
    # дверцы: открываются наружу — сужаются к краю
    for side in (-1, 1):
        hinge = x0 if side < 0 else x1
        u = clamp(open_)
        wd = w * (1 - .78 * u)
        ext = 60 * k * u
        bx = bulge * 18 * k
        if side < 0:
            pts = [(hinge, y0, 1), (hinge - wd * u * 0 + (w - wd) * 0 + (x - hinge) * (1 - u) - ext * u * 1.5, y0 - ext, 1),
                   (hinge + (x - hinge) * (1 - u) - ext * u * 1.5, FL - 10 * k + ext, 1), (hinge, FL - 10 * k, 1)]
        else:
            pts = [(hinge, y0, 1), (hinge + (x - hinge) * (1 - u) + ext * u * 1.5, y0 - ext, 1),
                   (hinge + (x - hinge) * (1 - u) + ext * u * 1.5, FL - 10 * k + ext, 1), (hinge, FL - 10 * k, 1)]
        if u < .05:
            pts = [(hinge, y0, 1), (x + side * bx * .2, y0 - bx * .3, 1), (x + side * bx, (y0 + FL) / 2), (x + side * bx * .2, FL - 10 * k, 1), (hinge, FL - 10 * k, 1)]
        mx = (pts[0][0] + pts[1][0]) / 2
        inn = shape(lib.rect_pts(min(pts[0][0], pts[1][0]) + 30 * k, y0 + 60 * k, max(pts[0][0], pts[1][0]) - 30 * k, y0 + 380 * k), "#c99662", "",
                    w=2, seed=seed + 60 + side) if abs(pts[0][0] - pts[1][0]) > 90 * k else ""
        inn += shape(lib.rect_pts(min(pts[0][0], pts[1][0]) + 30 * k, y0 + 440 * k, max(pts[0][0], pts[1][0]) - 30 * k, FL - 70 * k), "#c99662", "",
                     w=2, seed=seed + 62 + side) if abs(pts[0][0] - pts[1][0]) > 90 * k else ""
        o.append(shape(pts, "#c48e58", inn, w=5, seed=seed + 64 + side))
        if u < .5:
            o.append(shape(ellipse_pts(x + side * 34 * k + side * bx * .8, y0 + 470 * k, 10 * k, 22 * k, 10), "#f2c14e", "", w=3, seed=seed + 66 + side))
        del mx
    if sleeve > 0:
        o.append(tf(shape([(-14, 0), (14, 0), (22, 130), (-4, 140)], "#e2453a", "", w=4, seed=seed + 70), x + 4, y0 + 300 * k, k * sleeve, 8))
        o.append(PR.striped_sock(x - 6, y0 + 640 * k, 1.0 * k * sleeve, rot=80, seed=seed + 71))
    if web > 0:
        o.append(PR.cobweb(x1 - 6, y0 - 20 * k, 1.4 * k * web, tremble=.3, t=t, ang=135, span=90, L=180, seed=seed + 80))
        o.append(PR.cobweb(x0 + 6, y1 - 20 * k, 1.0 * k * web, tremble=.2, t=t, ang=-45, span=90, L=130, seed=seed + 81))
    (layout.prop if main else PL._dec)("шкаф", (x0 - 14 * k, y0 - 26 * k, x1 + 14 * k, FL))
    return "".join(o)


def avalanche(x, y, t, t0, k=1.0, n=9, seed=0, dirx=-1):
    """Лавина вещей из шкафа: из точки (x, y) вылетают вещи дугами в сторону dirx и падают на пол."""
    o = []
    for i in range(n):
        ti = t0 + i * .05
        if t < ti:
            continue
        s = t - ti
        vx = dirx * (180 + 90 * ((i * 37) % 5)) * k
        vy = -(380 + 70 * ((i * 53) % 4)) * k
        px, py = x + vx * s + ((i * 29) % 7 - 3) * 12 * k, y + vy * s + 1800 * k * s * s
        py = min(py, FL - 30 * k)
        rot = 220 * s * (1 if i % 2 else -1) + i * 40
        if i % 4 == 3:
            o.append(PR.striped_sock(px, py, 1.1 * k, rot=rot, seed=seed + i))
        else:
            o.append(garment(px, py, 1.1 * k, CLOTH[(i + seed) % len(CLOTH)], i % 3, rot, seed=seed + 100 + i))
    return "".join(o)


def headphones(hx, hy, k, rot=0.0, col="#e2453a", on=1.0):
    """Наушники на голове: (hx, hy) — центр головы, k — масштаб головы (у Димы k .78 радиус головы ~110)."""
    if on <= 0:
        return ""
    r = 118 * k / .78
    band = line([(-r * .95, 0), (-r * .9, -r * .75), (-r * .45, -r * 1.18), (0, -r * 1.28), (r * .45, -r * 1.18), (r * .9, -r * .75), (r * .95, 0)],
                16 * k / .78, "#2a2d36", taper=0, wmin=1, seed=8801)
    cups = ""
    for sx in (-1, 1):
        cups += shape(lib.rrect(sx * r * .98 - 28 * k / .78, -50 * k / .78, sx * r * .98 + 28 * k / .78, 50 * k / .78, 22 * k / .78), col,
                      blob(lib.rect_pts(sx * r * .98 - 10 * k / .78, -36 * k / .78, sx * r * .98 + 4 * k / .78, 36 * k / .78), "#ffffff", .35), w=4, seed=8802 + sx)
    return tf(band + cups, hx, hy, 1.0, rot)


def notes(x, y, t, t0, k=1.0, n=3, seed=0):
    """Ноты вылетают вверх из (x, y) и тают."""
    o = []
    for i in range(n):
        ph = (t - t0 - i * .25) % 1.2
        if t < t0 + i * .25:
            continue
        u = ph / 1.2
        px = x + (40 * math.sin(u * 6 + i * 2) + (i - 1) * 70) * k
        py = y - 260 * u * k
        g = (f'<ellipse cx="0" cy="0" rx="20" ry="15" fill="#1d2448" transform="rotate(-20)"/>'
             f'<rect x="14" y="-70" width="7" height="70" fill="#1d2448"/>'
             f'<path d="M21 -70 q30 10 26 38" stroke="#1d2448" stroke-width="7" fill="none"/>')
        o.append(f'<g opacity="{(1 - u) * min(1, u * 5):.3f}">{tf(g, px, py, k * (1.1 + .2 * (i % 2)), 10 * math.sin(i))}</g>')
    return "".join(o)


def series_screen(t, k=1.0):
    """Картинка серии на экране ноутбука: два человечка-силуэта, у одного дрожит голова (без букв)."""
    sk = (f'<rect x="-210" y="-140" width="420" height="280" fill="#2d3770"/>'
          f'<rect x="-210" y="40" width="420" height="100" fill="#3a4a8a"/>'
          f'<circle cx="-70" cy="{-30 + 4 * math.sin(t * 9):.1f}" r="34" fill="#f2c14e"/>'
          f'<rect x="-104" y="6" width="68" height="90" rx="20" fill="#e2453a"/>'
          f'<circle cx="80" cy="-24" r="34" fill="#ecc4a2"/><rect x="46" y="12" width="68" height="84" rx="20" fill="#6f9a5a"/>'
          f'<circle cx="160" cy="-100" r="22" fill="#fff4c0"/>')
    return sk


def bag(x, y, sag=0.0, seed=0):
    return PR.bean_bag(x, y, 1.15, sag=sag, seed=seed, col=("#4f7bb0", "#3d6290", "#7aa2d0"))


def room(t, tod="evening", v=2, dark=0.0):
    """Комната Димы: место кита «спальня» без тумбы (на её месте шкаф), вечер — затемнение до героев."""
    P = PL.bedroom(t, tod=tod, v=v, stand=False, door=False)
    o = [P["svg"]]
    if dark > 0:
        o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .3 * dark))
    return P, o




WX, WK = 860, .9                       # шкаf: центр и масштаб в комнате
WTOP = FL - 860 * WK                    # верх корпуса


def hip_of(k):
    return FL - (people.LEG_LEN - 12) * k - 6


def laptop_lap(lx, ly, k, t, play=1.0):
    """Ноутбук с серией: PR.laptop (экран тёмный) + картинка серии поверх экрана."""
    o = PR.laptop(lx, ly, k, open_=1.0, screen="dark", t=t, seed=3)
    if play > 0:
        o += f'<g opacity="{play:.2f}">{tf(series_screen(t), lx, ly - 245 * k, k * .98)}</g>'
    return o


def dima_bag(x, t, expr="calm82", k=.72, play=1.0, drop=0.0, head_add=0.0, sag=.3):
    """Дима в кресле-мешке, ноутбук с серией на коленях, руки на клавиатуре. drop — ещё падает сверху (0…1)."""
    bx = x + 60 * k
    hip = FL - 300 * k - 150 * drop
    o = [bag(bx, FL, sag=sag)]
    lx, ly = x + 420 * k, hip - 20 * k
    f = pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(x, hip, k)["feet"], arms=arms,
                                              head_add=head_add), n=(lx - 40 * k, ly - 30 * k), f=(lx + 60 * k, ly - 34 * k))
    o.append(f["svg"])
    o.append(laptop_lap(lx, ly, .62 * k / .72, t, play))
    layout.item("ноутбук", (lx - 170, ly - 220 * k / .72, lx + 170, ly + 12))
    return f, "".join(o), (lx, ly)


def gym(t, v=0):
    """Спортзал: стена, резиновый пол, большое окно, зеркало, стойка гантелей, гири, постер-гантель (без букв), растение, часы."""
    o = [rect(-1400, -1400, 2600, FL, "#dfe6ee"), rect(-1400, FL, 2600, 2900, "#5d6470")]
    for i in range(-10, 22):
        o.append(line([(i * 120, FL), (i * 120 - 90, 2000)], 2, "#4c525c", taper=0, wmin=1, seed=500 + i, op=.8))
    o.append(rect(-1400, FL - 30, 2600, FL, "#b9c2cc"))
    o.append(PL.sky_window(-60, 1080, 520, 560, "day", t, 1.0, "#4f7bb0", seed=11))
    o.append(shape(lib.rect_pts(560, 520, 1240, 1180), "#cfe3ee",
                   line([(620, 600), (720, 520)], 6, "#ffffff", seed=12) + line([(640, 700), (800, 560)], 4, "#ffffff", seed=13), w=5, seed=14))
    o.append(shape(lib.rect_pts(1300, 640, 1560, 940), "#f7f1e3",
                   shape(lib.rect_pts(1350, 775, 1510, 805), "#2a2d36", "", w=3, seed=16)
                   + shape(lib.rrect(1340, 730, 1380, 850, 10), "#e2453a", "", w=3, seed=17)
                   + shape(lib.rrect(1480, 730, 1520, 850, 10), "#e2453a", "", w=3, seed=18), w=4, seed=15))
    o.append(shape(lib.rect_pts(-560, 1260, -180, 1290), "#7a7f88", "", w=3, seed=20))          # стойка гантелей
    for q in range(4):
        cx = -520 + 100 * q
        o.append(shape(ellipse_pts(cx, 1240, 30, 30, 12), ("#2a2d36", "#e2453a", "#4f7bb0", "#2a2d36")[q], "", w=3, seed=21 + q))
    for xx in (-540, -200):
        o.append(shape(lib.rect_pts(xx, 1290, xx + 20, FL), "#7a7f88", "", w=3, seed=26))
    for q, cx in enumerate((1380, 1500)):
        o.append(shape(ellipse_pts(cx, FL - 50, 56, 52, 14), "#2a2d36", line([(cx - 30, FL - 120), (cx, FL - 150), (cx + 30, FL - 120)], 10,
                                                                              "#2a2d36", seed=30 + q), w=4, seed=28 + q))
    o.append(PR.houseplant(1700, FL, .9, t=t, seed=3))
    ah, am = PR.clock_hm(7, 30)
    o.append(PR.clock(900, 420, 70, ah, am, seed=7))
    for lab, bx in (("стойка гантелей", (-560, 1210, -180, FL)), ("зеркало", (560, 520, 1240, 1180)), ("постер", (1300, 640, 1560, 940)),
                    ("гири", (1320, FL - 160, 1560, FL)), ("растение", (1610, FL - 300, 1790, FL))):
        PL._dec(lab, bx)
    return o


def treadmill(x, t, run=1.0):
    """Беговая дорожка на полу FL: лента (x−330…x+330), поручни и пульт спереди справа; полоски ленты бегут влево."""
    o = [blob(ellipse_pts(x, FL, 360, 20, 14), "#1a1d24", .3)]
    o.append(shape(lib.rrect(x - 340, FL - 90, x + 340, FL - 20, 30), "#3a3f49", "", w=5, seed=40))
    off = (t * 700 * run) % 90
    stripes = "".join(line([(x - 320 + q * 90 - off, FL - 84), (x - 320 + q * 90 - off, FL - 70)], 4, "#6b7280", taper=0, wmin=1, seed=41 + q)
                      for q in range(8) if x - 320 < x - 320 + q * 90 - off < x + 320)
    o.append(shape(lib.rrect(x - 330, FL - 100, x + 330, FL - 76, 12), "#2a2d36", stripes, w=4, seed=42))
    o.append(line([(x + 300, FL - 90), (x + 360, FL - 560)], 16, "#9aa0aa", taper=0, wmin=1, seed=43))
    o.append(line([(x + 360, FL - 560), (x + 140, FL - 560)], 14, "#9aa0aa", taper=0, wmin=1, seed=44))
    o.append(shape(lib.rrect(x + 280, FL - 640, x + 440, FL - 540, 14), "#4f7bb0",
                   shape(lib.rrect(x + 300, FL - 625, x + 420, FL - 575, 8), "#9fe3a8", "", w=2, seed=46), w=4, seed=45))
    PL._dec("беговая дорожка", (x - 340, FL - 640, x + 440, FL))
    return "".join(o)


def book_phone(x, y, k, rot=0.0, glow=0.0):
    """Телефон с открытой книгой на экране (аудиокнига, без букв)."""
    inner = (f'<rect x="-60" y="-112" width="120" height="224" fill="#fff4c0" opacity="{.6 + .4 * glow:.2f}"/>'
             '<path d="M-44 -30 Q-22 -46 0 -30 L0 40 Q-22 26 -44 40 Z" fill="#e2453a" stroke="#111" stroke-width="4"/>'
             '<path d="M44 -30 Q22 -46 0 -30 L0 40 Q22 26 44 40 Z" fill="#f08a5d" stroke="#111" stroke-width="4"/>'
             '<path d="M-30 70 q30 -30 60 0" stroke="#4f7bb0" stroke-width="6" fill="none"/>')
    return mini_phone(x, y, k, rot, "#fff4c0", inner)


def play_phone(x, y, k, rot=0.0, on=0.0):
    """Телефон подкаста: круглая обложка и кнопка «плей» (после нажатия — «пауза» и полоска)."""
    btn = ('<path d="M-22 40 L28 70 L-22 100 Z" fill="#ffffff"/>' if on < .5 else
           '<rect x="-24" y="44" width="16" height="52" fill="#ffffff"/><rect x="8" y="44" width="16" height="52" fill="#ffffff"/>')
    inner = ('<rect x="-60" y="-112" width="120" height="224" fill="#2d3770"/>'
             '<circle cx="0" cy="-40" r="44" fill="#f2c14e" stroke="#111" stroke-width="4"/>'
             '<rect x="-14" y="-62" width="28" height="40" rx="14" fill="#1d2448"/><path d="M-22 -36 q22 26 44 0" stroke="#1d2448" stroke-width="5" fill="none"/>'
             f'<circle cx="0" cy="70" r="40" fill="#e2453a" stroke="#111" stroke-width="4"/>{btn}'
             f'<rect x="-48" y="18" width="{96 * on:.1f}" height="8" fill="#9fe3a8"/>')
    return mini_phone(x, y, k, rot, "#2d3770", inner)


def box(x, k=1.0, front=True, back=True, seed=0):
    """Открытая картонная коробка на полу FL, центр x; ширина 360·k, высота 220·k. back/front — задняя часть и передняя стенка."""
    w, h = 180 * k, 220 * k
    o = ""
    if back:
        o += blob(ellipse_pts(x, FL, w * 1.1, 16 * k, 12), "#3a2a20", .2)
        o += shape([(x - w, FL - h, 1), (x - w + 30 * k, FL - h - 40 * k, 1), (x + w - 30 * k, FL - h - 40 * k, 1), (x + w, FL - h, 1)], "#8a6038", "", w=4, seed=seed + 1)
        o += shape([(x - w, FL - h, 1), (x - w - 70 * k, FL - h - 70 * k, 1), (x - w - 40 * k, FL - h - 80 * k, 1), (x - w + 30 * k, FL - h - 40 * k, 1)],
                   "#c99662", "", w=4, seed=seed + 2)
        o += shape([(x + w, FL - h, 1), (x + w + 70 * k, FL - h - 70 * k, 1), (x + w + 40 * k, FL - h - 80 * k, 1), (x + w - 30 * k, FL - h - 40 * k, 1)],
                   "#c99662", "", w=4, seed=seed + 3)
    if front:
        o += shape(lib.rect_pts(x - w, FL - h, x + w, FL), "#c48e58",
                   line([(x - w * .3, FL - h + 8), (x - w * .3, FL - 8)], 3, "#a8774a", seed=seed + 5)
                   + shape(lib.rect_pts(x - 40 * k, FL - h, x + 40 * k, FL - h + 60 * k), "#e3c48f", "", w=2, seed=seed + 6), w=5, seed=seed + 4)
    return o


# ═════════════ планы ═════════════
def hook_body(t):
    """Тело хука (и петли): Дима с ноутбуком входит слева, дверца шкафа распахивается, вещи летят на него; кот на шкафу."""
    hit = HIT + .05
    P, o = room(t, "evening", 2, .5)
    op = ease_out(ramp(t, hit - .12, .16))
    o.append(wardrobe(WX, WK, open_=op, mess=1, t=t, bulge=.5 + .5 * math.sin(t * 22) * (1 - op)))
    x = 380 - 160 * (1 - ease_out(clamp((t + .45) / .8)))
    panic = t > hit + .05
    f = stand(x, t, "panic82" if panic else "calm82", "d82_hold", k=.78, fl=FL, head_add=.06 * math.sin(t * 7) if panic else 0)
    o.append(f["svg"])
    hx, hy = f["head"]
    mx, my = f["hold"]
    o.append(PR.laptop_closed(mx + 30, my + 20, .7, rot=-8 - 10 * ramp(t, hit, .2)))
    o.append(avalanche(WX - 60, FL - 520, t, hit - .05, k=1.0, n=11, dirx=-1))
    if t > hit + .45:                                                  # футболка шлёпается на голову
        u = ease_out(ramp(t, hit + .45, .15))
        o.append(garment(hx + 10, hy - 90 + 40 * (1 - u), 1.25, "#f2c14e", 0, -14 + 6 * math.sin(t * 9), seed=777))
    jump = ramp(t, hit, .1) * (1 - ramp(t, hit + .35, .2))
    o.append(cat(WX + 40, WTOP - 26 * WK - 50 * jump, .5, t, dict(look=(-.9, .5), perk=1.0, legs=jump, tail=30 * math.sin(t * 8))))
    if panic:
        o.append(fx.exclaim(hx + 40, hy - 230, t, hit + .05))
    layout.prop("Дима и шкаф", (x - 190, hy - 160, WX + 230 * WK, FL))
    return o


def frame_s01(t):
    """ХУК: Дима с ноутбуком идёт мимо шкафа, дверца распахивается, вещи лавиной на него, кот на шкафу подпрыгивает."""
    o = hook_body(t)
    dx, dy = shake(t, HIT + .05, 12)
    return hook_view("".join(o), t, HIT, 600, 880, 1.0, 0, dx=dx, dy=dy)


def frame_s02(t):
    """«не разбирает шкаф»: Дима плечом и руками держит выпирающие дверцы, из щели рукав и носок, кот тянет носок."""
    a, b = T0("s02"), T1("s02")
    P, o = room(t, "evening", 2, .5)
    slam = bump(t, W(5), .05, .25)
    o.append(wardrobe(WX, WK, open_=0, mess=1, t=t, bulge=(1 - .7 * slam) * (.6 + .4 * math.sin(t * 25)), sleeve=1.0))
    f = pose.reach(lambda arms: stand(WX - 330, t, "strain", "d82_press", k=.8, fl=FL, arms=arms, head_add=-.05),
                   n=(WX - 40, FL - 520 + 10 * math.sin(t * 25)), f=(WX - 60, FL - 380))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx + 70, hy - 60, t, a + .1))
    tug = .5 + .5 * math.sin(t * 14)
    st = dict(look=(.5, -.6), perk=1.0, smile=.6, tail=25 * math.sin(t * 6))
    st.update(pose.paw(WX + 200, FL, .55, (WX + 10 - 10 * tug, WTOP + 650 * WK)))
    o.append(cat(WX + 200, FL, .55, t, st))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(5), 9)
    return view("".join(o), 700 + dx, 880 + dy, .9 + .04 * u, 0, t=t)


def frame_s03(t):
    """«зато смотрит сериал каждый вечер»: Дима плюхается в кресло-мешок с ноутбуком, серия; за окном вечер → ночь."""
    a, b = T0("s03"), T1("s03")
    night = t > W(9)
    P, o = room(t, "night" if night else "evening", 2, .6 + .4 * night)
    o.append(wardrobe(WX + 120, WK, open_=0, mess=1, t=t, bulge=.4, main=False))
    drop = 1 - ease_out(ramp(t, a - .05, .3))
    f, svg, (lx, ly) = dima_bag(300, t, "laugh82" if t > a + .5 else "relief", k=.75, drop=drop, sag=.3 + .4 * bump(t, a + .25, .05, .3))
    o.append(svg)
    o.append(PR.glow(lx, ly - 160, 300, .5, "#bcd2ff"))
    o.append(cat(740, FL, .55, t, dict(look=(-.8, -.1), smile=.8, tail=12 * math.sin(t * 3))))
    if t > W(9):
        o.append(fx.stamp(t, W(9), "", lx, ly) if False else "")
        o.append(PR.moon(600 + 60, 640, 40) if False else "")
    if night:
        o.append(PR.sparkles(P["a"]["window"][0], P["a"]["window"][1] - 300, 1.2, bump(t, W(9), .05, .5), t, seed=33, n=4, r=160))
    layout.prop("Дима с ноутбуком", (f["head"][0] - 150, f["head"][1] - 150, lx + 200, FL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, a + .25, 8)
    return view("".join(o), 560 + dx, 1180 + dy, 1.3 + .06 * u, 0, t=t)


def frame_s04(t):
    """«Скучное дело ждёт»: шкаф крупно, паутина растёт; Дима крадётся мимо на цыпочках, отвернувшись; кот смотрит на шкаф."""
    a, b = T0("s04"), T1("s04")
    P, o = room(t, "night", 2, 1.0)
    web = ease_out(ramp(t, a + .05, .6))
    o.append(wardrobe(WX, WK, open_=0, mess=1, t=t, web=web, bulge=.3 + .2 * bump(t, W(13), .05, .3)))
    ph = (t - a) * 1.4
    k = .8
    hip = hip_of(k) - 10 - 14 * abs(math.sin(math.pi * ph))
    f = people.dima82_walk(560 - 180 * (t - a), hip, k, ph, t=t, expr="squint82", mug=False, flip=True)
    o.append(f["svg"])
    o.append(cat(1110, FL, .5, t, dict(look=(-.9, -.4), perk=1.0, tilt=8, tail=10 * math.sin(t * 4))))
    o.append(fx.question(1110, FL - 280, t, W(13) - .1))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 1060, 1.1 + .06 * u, 0, t=t)


def frame_s05(t):
    """«а приятное съедает весь вечер»: Дима в мешке с ноутбуком, часы на стене крутятся, окно в ночь, Дима зевает."""
    a, b = T0("s05"), T1("s05")
    P, o = room(t, "night", 2, 1.0)
    spin = ease_io(ramp(t, a + .1, b - a - .2))
    o.append(PR.clock(600, 760, 110, 360 * 3 * spin, 360 * 36 * spin, seed=5))
    PL._dec("часы", (490, 650, 710, 870))
    yawn = t > W(17)
    f, svg, (lx, ly) = dima_bag(330, t, "sleepy" if yawn else "laugh82", k=.75)
    o.append(svg)
    o.append(PR.glow(lx, ly - 160, 300, .55, "#bcd2ff"))
    if yawn:
        o.append(fx.zzz(f["head"][0] + 90, f["head"][1] - 160, t, W(17)))
    o.append(PR.speed_arcs(600, 760, 1.4, bump(t, W(16), .05, .6), t, seed=8, n=3))
    o.append(CT.curl(820, FL, .5, dict(), t))
    layout.prop("ноутбук и часы", (lx - 190, 640, 720, ly + 20))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(16), 7)
    return view("".join(o), 560 + dx, 1100 + dy, 1.45 + .07 * u, 0, t=t)


def frame_s06(t):
    """«Знаешь, как браться за скучное без силы воли?»: Дима тянет дверцу изо всех сил, пот; кот свесился со шкафа с «?»."""
    a, b = T0("s06"), T1("s06")
    P, o = room(t, "night", 2, .8)
    slip = t > W(25) + .15
    pull = .08 + .06 * math.sin(t * 30) if not slip else 0.0
    o.append(wardrobe(WX, WK, open_=pull, mess=1, t=t, web=1.0))
    xb = WX - 360 - (60 * ease_out(ramp(t, W(25) + .15, .25)) if slip else 0)
    f = pose.reach(lambda arms: stand(xb, t, "strain" if not slip else "surprise", "d82_press", k=.8, fl=FL, arms=arms, lean_add=-.12),
                   n=(WX - 40 * WK - 20, WTOP + 470 * WK), f=(WX - 40 * WK - 30, WTOP + 500 * WK))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 60, hy - 60, t, a + .3))
    o.append(cat(WX + 40, WTOP - 26 * WK, .5, t, dict(look=(-.8, .6), tilt=18, perk=1.0, smile=.5, tail=12 * math.sin(t * 3))))
    o.append(fx.question(WX + 20, WTOP - 300, t, a + .05, dur=1.6))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(25) + .15, 9)
    return view("".join(o), 680 + dx, 1050 + dy, 1.1 + .05 * u, 0, t=t)


def tape_strip(x0, y0, x1, y1, u, seed=0):
    if u <= 0:
        return ""
    xe, ye = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return line([(x0, y0), (xe, ye)], 30, "#e8d9a8", taper=0, wmin=1, seed=seed, op=.92)


def frame_s07(t):
    """«Нужно склеить его»: кот обматывает скотчем наушники на дверце шкафа, Дима смотрит, лампочка-идея."""
    a, b = T0("s07"), T1("s07")
    P, o = room(t, "evening", 2, .4)
    o.append(wardrobe(WX, WK, open_=0, mess=1, t=t))
    hp_y = WTOP + 330 * WK
    o.append(headphones(WX, hp_y, .7, col="#e2453a"))
    u1, u2 = ease_io(ramp(t, a + .05, .35)), ease_io(ramp(t, a + .4, .35))
    o.append(tape_strip(WX - 170, hp_y - 120, WX + 170, hp_y + 60, u1, seed=1))
    o.append(tape_strip(WX + 170, hp_y - 120, WX - 170, hp_y + 60, u2, seed=2))
    tx, ty = (WX - 170 + 340 * u1, hp_y - 120 + 180 * u1) if u2 <= 0 else (WX + 170 - 340 * u2, hp_y - 120 + 180 * u2)
    o.append(PR.tape_roll(tx, ty, .9, unroll_u=.3, angle=t * 500, seed=2))
    st = dict(look=(.2, -.8), perk=1.0, smile=.8, tail=20 * math.sin(t * 5))
    st.update(pose.paw(WX + 260, FL, .6, (tx + 20, ty + 30)))
    o.append(cat(WX + 260, FL, .6, t, st))
    f = stand(410, t, "wow82", "d82_one", k=.8, fl=FL)
    o.append(f["svg"])
    o.append(fx.idea(f["head"][0], f["head"][1] - 250, t, W(28)))
    layout.prop("шкаф с наушниками", (WX - 230 * WK, WTOP, WX + 230 * WK, FL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(28), 7)
    return view("".join(o), 720 + dx, 1060 + dy, 1.06 + .05 * u, 0, t=t)


def frame_s08(t):
    """«с тем, что тебе и так нравится»: Дима в наушниках пританцовывает у шкафа, сердечки и ноты; кот машет хвостом в такт."""
    a, b = T0("s08"), T1("s08")
    P, o = room(t, "evening", 2, .3)
    o.append(wardrobe(WX, WK, open_=.25, mess=1, t=t))
    beat = abs(math.sin(t * 6))
    k = .8
    f = stand(420, t, "laugh82", "x82_show" if beat > .5 else "d82_one", k=k, fl=FL, head_add=.08 * math.sin(t * 6))
    o.append(f["svg"].replace("", "") if True else "")
    hx, hy = f["head"]
    o.append(headphones(hx, hy, k, rot=8 * math.sin(t * 6)))
    o.append(notes(hx + 120, hy - 80, t, a, k=1.0, n=3))
    o.append(fx.heart(hx - 120, hy - 200, t, W(36) - .1))
    o.append(cat(780 + 0 * beat, FL, .55, t, dict(look=(-.8, -.3), smile=1.0, tail=35 * math.sin(t * 6), legs=.3 * beat)))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(36), 6)
    return view("".join(o), 600 + dx, 1060 + dy, 1.12 + .05 * u, 0, t=t)


def frame_s09(t):
    """«В Филадельфии людям давали»: спортзал, кот в очках учёного протягивает Диме наушники лапой."""
    a, b = T0("s09"), T1("s09")
    o = gym(t)
    o.append(PR.bench(820, FL, .8, seed=2))
    k = .8
    f = stand(330, t, "wow82", "d82_one", k=k, fl=FL)
    o.append(f["svg"])
    hx, hy = f["head"]
    lift = ease_out(ramp(t, a + .1, .35))
    st = dict(look=(-.8, -.4), perk=1.0, smile=.8, tail=12 * math.sin(t * 3))
    tip_target = (660 - 40 * lift, FL - 300 - 40 * lift)
    st.update(pose.paw(820, FL - 170, .6, tip_target))
    o.append(cat(820, FL - 170, .6, t, st))
    gx, gy = pose.paw_tip(820, FL - 170, .6, st)
    o.append(headphones(gx - 90, gy - 30, .5, rot=-25, col="#e2453a"))
    o.append(shape(ellipse_pts(808, FL - 170 - 230 * .6, 26, 18, 10), "none", "", w=4, seed=91))
    o.append(shape(ellipse_pts(858, FL - 170 - 230 * .6, 26, 18, 10), "none", "", w=4, seed=92))
    layout.prop("кот с наушниками", (640, FL - 600, 1040, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 580, 1130, 1.18 + .06 * u, 0, t=t)


def frame_s10(t):
    """«любимые аудиокниги»: Дима в зале надевает наушники, в руке телефон с книгой; кот на скамье."""
    a, b = T0("s10"), T1("s10")
    o = gym(t)
    o.append(PR.bench(800, FL, .8, seed=2))
    k = .82
    put = ease_out(ramp(t, a + .1, .4))
    f = pose.reach(lambda arms: stand(380, t, "proud82", "d82_rest", k=k, fl=FL, arms=arms), n=(560, FL - 760))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy - 160 * (1 - put), k))
    mx, my = f["wrist"]["n"] if isinstance(f["wrist"], dict) else f["wrist"]
    o.append(book_phone(mx + 30, my - 90, .95, rot=8, glow=bump(t, W(42), .05, .5)))
    layout.item("телефон", (mx - 50, my - 220, mx + 110, my + 40))
    o.append(cat(820, FL - 170, .55, t, dict(look=(-.8, -.5), smile=.9, tail=14 * math.sin(t * 3))))
    o.append(fx.heart(mx + 60, my - 280, t, W(41)))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(42), 6)
    return view("".join(o), 580 + dx, 1130 + dy, 1.18 + .05 * u, 0, t=t)


def frame_s11(t):
    """«слушать только в спортзале»: Дима бежит по дорожке в наушниках, ноты; кот на скамье с секундомером."""
    a, b = T0("s11"), T1("s11")
    o = gym(t)
    o.append(treadmill(460, t))
    k = .78
    ph = (t - a) * 2.2
    hip = FL - 90 - (people.LEG_LEN - 12) * k - 6 - 14 * abs(math.sin(math.pi * 2 * ph))
    f = people.dima82_run(400, hip, k, ph, t=t, expr="laugh82", lean=.15, boot=False, socks=None, sandwich=False)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy, k))
    o.append(notes(hx, hy - 120, t, a, k=1.0, n=3))
    o.append(PR.bench(1000, FL, .7, seed=2))
    o.append(cat(1000, FL - 150, .5, t, dict(look=(-.9, -.3), smile=1.0, tail=16 * math.sin(t * 4))))
    o.append(PR.speed_arcs(220, hip - 100, 1.2, .8, t, seed=4, n=3))
    layout.prop("Дима на дорожке", (120, hy - 160, 900, FL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(49), 6)
    return view("".join(o), 620 + dx, 1120 + dy, 1.12 + .05 * u, 0, t=t)


def wall_grid(x, y, w, h, n, t, t0, step):
    """Календарь на стене: 7×4 клеток, галочки встают одна за другой (n штук, с t0 через step)."""
    o = [shape(lib.rect_pts(x - w / 2, y - h / 2, x + w / 2, y + h / 2), "#fbf6e6",
               shape(lib.rect_pts(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 70), "#e2453a", "", w=3, seed=61), w=5, seed=60)]
    cw, ch = w / 7, (h - 70) / 4
    for i in range(1, 7):
        o.append(line([(x - w / 2 + cw * i, y - h / 2 + 70), (x - w / 2 + cw * i, y + h / 2)], 2, "#c9c4b8", taper=0, wmin=1, seed=62 + i))
    for j in range(1, 4):
        o.append(line([(x - w / 2, y - h / 2 + 70 + ch * j), (x + w / 2, y - h / 2 + 70 + ch * j)], 2, "#c9c4b8", taper=0, wmin=1, seed=70 + j))
    cells = [(0, 0), (2, 0), (4, 0), (6, 0), (1, 1), (3, 1), (5, 1), (0, 2), (2, 2), (4, 2), (6, 2), (1, 3), (3, 3), (5, 3)]
    for q in range(n):
        tq = t0 + q * step
        if t < tq:
            continue
        cx = x - w / 2 + cw * (cells[q][0] + .5)
        cy = y - h / 2 + 70 + ch * (cells[q][1] + .5)
        o.append(PR.check_mark(cx, cy, .8 * (1 + .3 * bump(t, tq, .04, .15)), u=ramp(t, tq, .12), col="#2f9a4a"))
    for c in (-.3, .3):
        o.append(shape(ellipse_pts(x + c * w, y - h / 2, 12, 22, 8), "#9aa0aa", "", w=3, seed=80))
    return "".join(o)


def frame_s12(t):
    """«И в зал они стали ходить заметно чаще»: Дима с сумкой шагает, на календаре зала одна за другой галочки; кот шагает рядом."""
    a, b = T0("s12"), T1("s12")
    o = gym(t)
    o.append(wall_grid(560, 850, 620, 520, 12, t, a + .2, (W(57) - a - .3) / 11))
    PL._dec("календарь", (250, 590, 870, 1110))
    k = .78
    ph = (t - a) * 1.6
    hip = hip_of(k) - 10 * abs(math.sin(math.pi * ph))
    x = 260 + 120 * (t - a)
    f = people.dima82_walk(x, hip, k, ph, t=t, expr="proud82", mug=False)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy, k))
    o.append(shape(lib.rrect(x - 40, hip + 20, x + 150, hip + 120, 30), "#4f7bb0",
                   line([(x - 10, hip + 20), (x + 50, hip - 120)], 6, "#2a2d36", seed=91), w=4, seed=90))
    o.append(cat(x + 330, FL, .5, t, dict(look=(-.5, -.4), smile=1.0, walk=ph * 2, tail=20 * math.sin(t * 5))))
    o.append(fx.sparks(560, 600, t, W(56)))
    layout.prop("календарь", (250, 590, 870, 1110))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1120, 1.12 + .05 * u, 0, t=t)


def frame_s13(t):
    """«Поэтому теперь»: дома у открытого шкафа Дима надевает наушники, кот подаёт лапой телефон; лампочка-идея."""
    a, b = T0("s13"), T1("s13")
    P, o = room(t, "evening", 4, .3)
    o.append(wardrobe(WX, WK, open_=1.0, mess=1, t=t))
    k = .8
    put = ease_out(ramp(t, a + .2, .4))
    f = stand(360, t, "proud82", "d82_rest", k=k, fl=FL)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy - 170 * (1 - put), k))
    o.append(fx.idea(hx, hy - 260, t, a + .1))
    o.append(cat(620, FL, .55, t, dict(look=(-.6, -.6), smile=1.0, paw=.8, tail=18 * math.sin(t * 4))))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, a + .1, 6)
    return view("".join(o), 620 + dx, 1060 + dy, 1.08 + .05 * u, 0, t=t)


def frame_s14(t):
    """«новую серию любимого подкаста Дима включает»: по пояс, Дима жмёт «плей» на телефоне, ноты вылетают; за спиной открытый шкаф."""
    a, b = T0("s14"), T1("s14")
    P, o = room(t, "evening", 4, .3)
    o.append(wardrobe(WX - 40, WK, open_=1.0, mess=1, t=t, main=False))
    k = .9
    press = bump(t, W(65), .06, .25)
    on = 1.0 if t > W(65) else 0.0
    px, py = 720, hip_of(k) - 250
    f = pose.reach(lambda arms: stand(400, t, "proud82", "d82_rest", k=k, fl=FL, arms=arms), n=(px - 10 + 20 * press, py + 70), f=(px - 30, py + 140))
    o.append(f["svg"])
    o.append(play_phone(px, py, 1.5, rot=-6, on=on))
    hx, hy = f["head"]
    o.append(headphones(hx, hy, k))
    if on:
        o.append(notes(px, py - 200, t, W(65), k=1.2, n=3))
        o.append(PR.sparkles(px, py, 1.4, bump(t, W(65), .05, .5), t, seed=21, n=5, r=200))
    o.append(cat(880, FL, .6, t, dict(look=(-.8, -.6), smile=1.0, perk=1.0, tail=16 * math.sin(t * 4))))
    layout.prop("телефон", (px - 120, py - 210, px + 120, py + 210))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(65), 7)
    return view("".join(o), 560 + dx, 900 + dy, 1.45 + .05 * u, 0, t=t)


def frame_s15(t):
    """«только когда разбирает шкаф»: Дима в наушниках складывает вещи в коробку, пританцовывая; кот бросает туда носок."""
    a, b = T0("s15"), T1("s15")
    P, o = room(t, "evening", 4, .3)
    o.append(wardrobe(WX, WK, open_=1.0, mess=1 - .5 * ramp(t, a, b - a), t=t, main=False))
    o.append(box(560, .9, front=False))
    k = .8
    cyc = ((t - a) % .9) / .9
    lift = math.sin(math.pi * cyc)
    tgt = (WX - 120 + (560 - WX + 120) * cyc, WTOP + 470 * WK - 200 * lift + (FL - 260 - WTOP - 470 * WK) * cyc)
    f = pose.reach(lambda arms: stand(380, t, "laugh82", "d82_rest", k=k, fl=FL, arms=arms, head_add=.07 * math.sin(t * 7)), n=tgt)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy, k, rot=6 * math.sin(t * 7)))
    o.append(garment(tgt[0] + 20, tgt[1] + 10, 1.0, CLOTH[int((t - a) / .9) % 7], 1, 20 * math.sin(t * 5), seed=300))
    o.append(box(560, .9, back=False))
    o.append(notes(hx + 100, hy - 120, t, a, n=2))
    sock_u = ramp(t, W(68), .35)
    st = dict(look=(-.7, -.3), smile=1.0, tail=20 * math.sin(t * 5))
    st.update(pose.paw(1180, FL, .55, (1040 - 300 * sock_u, FL - 330 + 120 * sock_u)))
    o.append(cat(1180, FL, .55, t, st))
    o.append(PR.striped_sock(1040 - 420 * sock_u, FL - 330 - 160 * math.sin(math.pi * sock_u) + 100 * sock_u, .9, rot=200 * sock_u, seed=9)
             if sock_u < 1 else "")
    layout.prop("коробка и шкаф", (380, WTOP, WX + 230 * WK, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 700, 1060, 1.02 + .05 * u, 0, t=t)


def frame_s16(t):
    """«Шкаф разобран за три выпуска»: ровные стопки, Дима закрывает дверцы, искры; над шкафом три кружка-выпуска встают по одному."""
    a, b = T0("s16"), T1("s16")
    P, o = room(t, "day", 4, 0)
    cl = ease_io(ramp(t, W(71) + .2, .4))
    o.append(wardrobe(WX, WK, open_=1 - .85 * cl, mess=0, t=t))
    k = .8
    f = pose.reach(lambda arms: stand(WX - 400, t, "proud82", "d82_rest", k=k, fl=FL, arms=arms),
                   n=(WX - 230 * WK * (.22 + .78 * (1 - cl)) - 30 * cl, WTOP + 480 * WK))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy, k))
    for q in range(3):
        tq = W(73) + q * .12
        if t > tq:
            cx = WX - 140 + 140 * q
            o.append(fx.spring_in(shape(ellipse_pts(0, 0, 50, 50, 18), "#f2c14e", '<path d="M-14 -22 L24 0 L-14 22 Z" fill="#1d2448"/>', w=4,
                                        seed=50 + q), cx, WTOP - 90, t, tq))
    o.append(PR.sparkles(WX, WTOP + 400, 2.0, bump(t, W(71), .05, .6), t, seed=41, n=6, r=300))
    o.append(cat(WX + 330, FL, .55, t, dict(look=(-.8, -.5), smile=1.0, tail=20 * math.sin(t * 4))))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(71), 6)
    return view("".join(o), 680 + dx, 1080 + dy, 1.05 + .05 * u, 0, t=t)


def frame_s17(t):
    """«а кот спит в пустой коробке»: кот клубком в коробке, zzz; Дима в наушниках гладит его."""
    a, b = T0("s17"), T1("s17")
    P, o = room(t, "day", 4, 0)
    o.append(wardrobe(WX + 80, WK, open_=0, mess=0, t=t, main=False))
    bx = 640
    o.append(box(bx, 1.1, front=False))
    o.append(CT.curl(bx + 10, FL - 250, .62, dict(squint=.0), t))
    o.append(box(bx, 1.1, back=False))
    k = .8
    pet = .5 + .5 * math.sin(t * 5)
    f = pose.reach(lambda arms: stand(300, t, "calm_smile", "d82_rest", k=k, fl=FL, arms=arms, lean_add=.22), n=(bx - 60 + 40 * pet, FL - 360))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy, k))
    o.append(fx.zzz(bx + 120, FL - 420, t, W(77) - .1))
    o.append(fx.heart(hx + 60, hy - 200, t, W(76)))
    layout.prop("кот в коробке", (bx - 230, FL - 380, bx + 230, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1020, 1.15 + .05 * u, 0, t=t)


def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима слева, кот прыгает к нему."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«скучное дело, которое ждёт неделями»: Дима и кот у разобранного шкафа; кот на коробке лапой вверх, Дима машет."""
    a, b = T0("s19"), T1("s19")
    P, o = room(t, "day", 4, 0)
    o.append(wardrobe(WX, WK, open_=0, mess=0, t=t, main=False))
    o.append(box(560, .9))
    layout.prop("кот на коробке", (380, FL - 560, 760, FL))
    k = .8
    f = stand(300, t, "proud82", "x82_point" if t > W(91) else "d82_one", k=k, fl=FL)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headphones(hx, hy - 10, k * .95, rot=-20))
    o.append(cat(560, FL - 230 * .9, .55, t, dict(look=(-.3, -.8), smile=1.0, paw=1.0, tail=16 * math.sin(t * 4))))
    o.append(PR.sparkles(560, FL - 600, 1.2, bump(t, W(91), .05, .5), t, seed=7, n=4, r=160))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(91), 5)
    return view("".join(o), 600 + dx, 1080 + dy, 1.05 + .05 * u, 0, t=t)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    o = hook_body(0.0 + (t - T0("s20")) * 0 - 0.0)
    return loop_view("".join(o), t, T0("s20"), T1("s20"), HIT, 600, 880, 1.0)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
