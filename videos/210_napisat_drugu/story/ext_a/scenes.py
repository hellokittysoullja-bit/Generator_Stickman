"""Рилс 210 «ПОЛГОДА МОЛЧАЛ, СТЫДНО НАПИСАТЬ» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: комната Димы вечером (полка с фото Димы и друга в обнимку, тумба с котом), спальня ночью, Питтсбург (мост и
башня университета), зал опыта, комната друга. Экраны телефона — аватар и пузыри без букв; печатное слово на рисунке —
одно («привет» в поле ввода, потом «Привет, как ты?» в пузыре). Чисел на рисунках нет («полгода» — только словом)."""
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
FLR = PL.FLOOR                # пол мест кита (1500)
RED = "#e2453a"
BLUE = "#4f8fe0"
INKC = "#1d1d24"
SKIN = "#f3cfae"
FRIEND = "cour82"             # друг Димы (оранжевая кепка, борода, зелёная кофта) — и на фото, и на аватаре, и в своей комнате
CAPC = "#e88a2e"

# ───────────── общие помощники ─────────────


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def probe(fn):
    n0 = len(layout.REG["world"])
    f = fn()
    del layout.REG["world"][n0:]
    return f


def popu(t, t0, d=.28):
    if t < t0:
        return 0.0
    q = clamp((t - t0) / d)
    return ease_out(q) * (1 + .18 * math.sin(math.pi * q))


def dusk(u=1.0, col="#2a2f5c", op=.26):
    return rect(-1400, -1400, 2600, 2900, col, op * u)


def heart_at(x, y, k, col=RED, beat=0.0, seed=0):
    """Сердце-рисунок (ЦЕНТР), 90·k — своё, с бликом."""
    r = 1 + .18 * beat
    pts = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        hx = 16 * math.sin(a) ** 3
        hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((x + hx * 2.8 * k * r, y + hy * 2.8 * k * r))
    return shape(pts, col, blob(ellipse_pts(x - 18 * k * r, y - 12 * k * r, 9 * k, 6 * k, 8, rot=-30), "#ffffff", .55), w=max(2.5, 4 * k), seed=seed + 5100)


def face_icon(x, y, r, mood="smile", cap=True, seed=0):
    """Аватар друга: кружок с лицом (кепка, глаза, улыбка) — без букв."""
    o = shape(ellipse_pts(x, y, r, r, 20), "#bfe0ff", "", w=max(2.5, r * .1), seed=seed + 5200)
    o += shape(ellipse_pts(x, y + r * .12, r * .62, r * .66, 16), SKIN, "", w=max(2, r * .07), seed=seed + 5201)
    if cap:
        o += shape([(x - r * .66, y - r * .12), (x - r * .55, y - r * .58), (x + r * .5, y - r * .6), (x + r * .68, y - r * .14),
                    (x + r * 1.0, y - r * .08, 1), (x + r * .6, y - r * .02, 1)], CAPC, "", w=max(2, r * .07), seed=seed + 5202)
        o += shape([(x - r * .6, y + r * .2), (x - r * .42, y + r * .64), (x, y + r * .8), (x + r * .42, y + r * .64), (x + r * .6, y + r * .2),
                    (x + r * .3, y + r * .42), (x - r * .3, y + r * .42)], "#5a3a22", "", w=max(1.5, r * .05), seed=seed + 5204)
    for s_ in (-1, 1):
        o += f'<circle cx="{x + s_ * r * .24:.1f}" cy="{y + r * .08:.1f}" r="{r * .08:.1f}" fill="{INKC}"/>'
    if mood == "smile":
        o += line([(x - r * .26, y + r * .34), (x, y + r * .5), (x + r * .26, y + r * .34)], max(2, r * .08), taper=0, wmin=1, seed=seed + 5203)
    else:
        o += line([(x - r * .22, y + r * .48), (x + r * .22, y + r * .44)], max(2, r * .08), taper=0, wmin=1, seed=seed + 5203)
    return o


def plane_icon(x, y, k, rot=0.0, col="#ffffff"):
    """Бумажный самолётик (ЦЕНТР)."""
    o = shape([(-40, 10, 1), (44, -26, 1), (-6, 34, 1)], col, "", w=3.5, seed=5300)
    o += shape([(-6, 34, 1), (44, -26, 1), (4, 10, 1)], "#cfe0f5", "", w=3, seed=5301)
    return tf(o, x, y, k, rot)


# ───────────── телефон с чатом ─────────────
SCR = "#eef3fb"


def chat_phone(x, y, k, rot=0.0, field="", cursor=None, sent=0.0, sent_txt="", reply=0.0, press=0.0, glow=0.0,
               kbd=False, keys_hit=None, del_press=0.0, old=1.0, plane=0.0, seed=0):
    """Телефон экраном к зрителю (ЦЕНТР), локально 300×600: шапка с аватаром друга, старые пузыри (смайлик, сердечко) без
    букв, поле ввода с текстом field, кнопка «отправить» (press — нажата); sent 0…1 — свой пузырь sent_txt поднимается в
    чат; reply 0…1 — ответ друга: пузырь с сердцем; kbd — клавиатура без букв с кнопкой «стереть» (del_press — нажата),
    keys_hit — номер нажатой клавиши; plane 0…1 — самолётик улетает из кнопки."""
    sd = 5400 + seed
    o = []
    if glow > .01:
        o.append(PR.glow(0, 0, 420, .55 * glow, "#bcd8ff"))
    o.append(shape(lib.rrect(-150, -300, 150, 300, 40), "#24272e", "", w=4.4, seed=sd))
    o.append(blob(lib.rrect(-136, -286, 136, 286, 30), SCR))
    cid = lib.clip_rect(-136, -286, 272, 572, 30)
    sc = []
    sc.append(rect(-140, -290, 140, -204, "#4f7bb0"))
    sc.append(face_icon(-84, -246, 30, "smile", seed=seed))
    sc.append(f'<circle cx="-60" cy="-224" r="8" fill="#5bd16a" stroke="#ffffff" stroke-width="3"/>')
    sc.append(shape([(96, -262), (110, -246), (96, -230)], "none", "", w=4, seed=sd + 1) if False else
              line([(98, -262), (112, -246), (98, -230)], 5, "#ffffff", taper=0, wmin=1, seed=sd + 1))
    bot = 90 if kbd else 196                    # верх поля ввода
    if old > 0:
        # старые сообщения: друг (слева, смайлик) и Дима (справа, сердечко) — полгода назад
        sc.append(f'<g opacity="{.85 * old:.2f}">' + shape(lib.rrect(-122, -186, 10, -114, 26), "#ffffff", "", w=3, seed=sd + 2)
                  + face_icon(-56, -150, 24, "smile", cap=False, seed=seed + 1)
                  + shape(lib.rrect(-6, -100, 122, -34, 26), "#cfe3ff", "", w=3, seed=sd + 3)
                  + heart_at(58, -66, .42, seed=seed + 2) + '</g>')
    if sent > 0:
        u = ease_out(clamp(sent))
        yy = bot - 90 - (bot - 90 - (-10)) * u
        w0 = 250
        sc.append(f'<g opacity="{min(1, u * 3):.2f}">' + shape(lib.rrect(122 - w0, yy - 34, 122, yy + 34, 28), BLUE, "", w=3, seed=sd + 4)
                  + plain(sent_txt, 122 - w0 / 2, yy + 10, 26, fill="#ffffff", anchor="middle") + '</g>')
    if reply > 0:
        u = popu(reply, 0.0, .5) if reply < 1 else 1.0
        ry = 90 if not kbd else 20
        sc.append(f'<g transform="translate(-60 {ry}) scale({max(.01, u):.3f})">' + shape(lib.rrect(-62, -44, 62, 44, 30), "#ffffff", "", w=3.5, seed=sd + 5)
                  + heart_at(-24, 0, .5, beat=.5 + .5 * math.sin(reply * 9)) + face_icon(28, 0, 24, "smile", cap=False, seed=seed + 3) + '</g>')
    # поле ввода и кнопка
    sc.append(shape(lib.rrect(-124, bot, 64, bot + 58, 26), "#ffffff", "", w=3, seed=sd + 6))
    if field:
        sc.append(plain(field, -106, bot + 39, min(32.0, 290.0 / max(1, len(field))), fill=INKC))
    if cursor is not None and (cursor % 1.0) < .55:
        cx_ = -104 + .55 * min(32.0, 290.0 / max(1, len(field) or 1)) * len(field)
        sc.append(rect(cx_, bot + 12, cx_ + 4, bot + 46, BLUE))
    pr = clamp(press)
    bx, by = 100, bot + 29
    sc.append(shape(ellipse_pts(bx, by + 3 * pr, 27 * (1 - .12 * pr), 27 * (1 - .12 * pr), 18), "#2f6fd0" if pr > .3 else BLUE, "", w=3, seed=sd + 7))
    sc.append(blob([(bx - 12, by - 11 + 3 * pr, 1), (bx + 14, by + 3 * pr, 1), (bx - 12, by + 11 + 3 * pr, 1), (bx - 6, by + 3 * pr)], "#ffffff"))
    if kbd:
        ky = bot + 76
        for r in range(4):
            n = (10, 9, 9, 5)[r]
            kw_ = 252 / 10
            for c in range(n):
                kx = -126 + (10 - n) * kw_ / 2 + c * kw_
                idx = r * 10 + c
                big = r == 3 and c == 2
                if r == 3 and c > 2:
                    kx += kw_ * 2
                ww = kw_ * (3 if big else 1) - 4
                hit = keys_hit is not None and idx == keys_hit
                sc.append(f'<rect x="{kx + 2:.1f}" y="{ky + r * 44:.1f}" width="{ww:.1f}" height="38" rx="6" '
                          f'fill="{"#9fc3f5" if hit else "#ffffff"}" stroke="#b9c2d0" stroke-width="2"/>')
        # «стереть» — справа в третьем ряду
        dp = clamp(del_press)
        dx0, dy0 = 84, ky + 2 * 44
        sc.append(f'<rect x="{dx0:.1f}" y="{dy0 + 3 * dp:.1f}" width="44" height="38" rx="6" fill="{"#e88a8a" if dp > .3 else "#d6dce6"}" '
                  f'stroke="#9aa3b2" stroke-width="2"/>')
        sc.append(line([(dx0 + 14, dy0 + 12 + 3 * dp), (dx0 + 30, dy0 + 26 + 3 * dp)], 3.5, INKC, taper=0, wmin=1, seed=sd + 8))
        sc.append(line([(dx0 + 30, dy0 + 12 + 3 * dp), (dx0 + 14, dy0 + 26 + 3 * dp)], 3.5, INKC, taper=0, wmin=1, seed=sd + 9))
    if plane > 0:
        u = ease_in(clamp(plane)) if "ease_in" in globals() else clamp(plane) ** 2
        sc.append(f'<g opacity="{1 - clamp((plane - .7) / .3):.2f}">' + plane_icon(bx - 10 + 160 * u, by - 40 - 420 * u, 1.0 + .3 * u, -20 - 10 * u) + '</g>')
    o.append(f'<g clip-path="url(#{cid})">{"".join(sc)}</g>')
    o.append(blob([(-136, -286), (-40, -286), (-120, 286), (-136, 286)], "#ffffff", .07))
    o.append(blob(lib.rrect(-30, -280, 30, -268, 6), "#24272e"))
    return tf("".join(o), x, y, k, rot)


def thumb(x, y, K, press=0.0, hover=0.0, t=0.0, d=(-.28, -1.0), seed=86):
    """Кисть снизу с вытянутым указательным: кончик пальца в (x, y); hover — дрожит над точкой, press — вдавливает."""
    L = math.hypot(*d)
    dx, dy = d[0] / L, d[1] / L
    jx = hover * 6 * math.sin(t * 31)
    jy = hover * 5 * math.sin(t * 23) + 22 * (1 - press) * hover
    wx, wy = x - dx * 136 * K + jx, y - dy * 136 * K + jy
    return people.hand_svg("dima", (wx, wy), (dx, dy), k=K, curl=(0.0, .95, .95, .9), spread=.02, thumb=.95, bend=.05, seed=seed)


# ───────────── фото: Дима с другом в обнимку ─────────────
def hug_photo(x, y, k, rot=0.0, dust=0.0, glow=0.0, seed=0):
    """Рамка (ЦЕНТР), 300×240·k: внутри Дима и друг в обнимку на фоне моря и солнца; dust — пыль и паутинка."""
    sd = 5600 + seed
    t0 = 1.0
    inner = [rect(-132, -102, 132, 102, "#bfe3f5"), rect(-132, 20, 132, 102, "#7fc8e8"), rect(-132, 60, 132, 102, "#f2d9a0")]
    inner.append(f'<circle cx="86" cy="-56" r="22" fill="#fff3b0"/>')
    # двое по пояс: Дима слева (тёмные волосы, синяя кофта), друг справа (красная кепка, жёлтая футболка)
    for s_, shirt, hair, cap in ((-1, "#e0a52e", "#3a2418", False), (1, "#3f9a4a", "#6b4a2a", True)):
        cx = 44 * s_
        inner.append(shape([(cx - 52, 102), (cx - 46, 40), (cx, 26), (cx + 46, 40), (cx + 52, 102)], shirt, "", w=3, seed=sd + 1 + (s_ > 0)))
        inner.append(shape(ellipse_pts(cx, -8, 30, 34, 14), SKIN, "", w=3, seed=sd + 3 + (s_ > 0)))
        if cap:
            inner.append(shape([(cx - 32, -14), (cx - 26, -40), (cx + 24, -42), (cx + 32, -14), (cx + 52, -12, 1), (cx + 28, -6, 1)], CAPC, "",
                               w=3, seed=sd + 5))
            inner.append(shape([(cx - 30, 4), (cx - 22, 26), (cx, 34), (cx + 22, 26), (cx + 30, 4), (cx + 14, 16), (cx - 14, 16)], "#5a3a22", "",
                               w=2.5, seed=sd + 8))
        else:
            inner.append(shape([(cx - 32, -6), (cx - 28, -38), (cx + 4, -46), (cx + 30, -30), (cx + 32, -8), (cx + 6, -24)], hair, "", w=3, seed=sd + 6))
        for e in (-1, 1):
            inner.append(f'<circle cx="{cx + 11 * e:.1f}" cy="-6" r="3.5" fill="{INKC}"/>')
        inner.append(line([(cx - 13, 10), (cx, 19), (cx + 13, 10)], 3, taper=0, wmin=1, seed=sd + 7 + (s_ > 0)))
    # руки на плечах друг у друга
    inner.append(line([(-60, 60), (-10, 34), (52, 30), (78, 44)], 12, "#e0a52e", taper=0, wmin=1, seed=sd + 9))
    inner.append(shape(ellipse_pts(82, 46, 12, 10, 8), SKIN, "", w=2.5, seed=sd + 10))
    cid = lib.clip_rect(-132, -102, 264, 204, 4)
    o = []
    if glow > .01:
        o.append(PR.glow(0, 0, 260, .5 * glow, "#fff1b0"))
    o.append(shape(lib.rrect(-150, -120, 150, 120, 8), "#a8774a", blob(lib.rect_pts(-150, -120, 150, -110), "#c99a6b"), w=4.5, seed=sd + 11))
    o.append(f'<g clip-path="url(#{cid})">{"".join(inner)}</g>')
    o.append(blob([(-132, -102), (-60, -102), (-110, 102), (-132, 102)], "#ffffff", .12))
    if dust > .01:
        rs = [(-120 + (37 * i) % 250, -96 + (53 * i) % 190) for i in range(26)]
        for i, (px, py) in enumerate(rs):
            if i / 26 < dust:
                o.append(blob(ellipse_pts(px, py, 3.5, 3, 6), "#9c9488", .7))
        w = clamp(dust * 1.3)
        for j in range(4):
            a = math.radians(-90 + 30 * j)
            o.append(line([(150, -120), (150 + 70 * w * math.cos(a + math.pi), -120 - 70 * w * math.sin(a + math.pi) * -1)], 1.6, "#8a8a8a",
                          taper=0, wmin=1, seed=sd + 20 + j, op=.8))
        o.append(line([(150 - 30 * w, -120), (150 - 22 * w, -92 * w), (150, -120 + 30 * w)], 1.6, "#8a8a8a", taper=0, wmin=1, seed=sd + 30, op=.8))
    return tf("".join(o), x, y, k, rot)


def tear_cal(x, y, k, torn=0, t=0.0, flying=(), seed=0):
    """Отрывной календарь (ЦЕНТР), 200×240·k: красная планка, белая стопка листков без цифр (листок — солнышко-кружок);
    flying — список (u, dir) листков в полёте (u 0…1)."""
    sd = 5700 + seed
    o = [shape(lib.rrect(-100, -120, 100, -76, 8), RED, "", w=4, seed=sd)]
    for j in range(3):
        o.append(f'<circle cx="{-50 + 50 * j}" cy="-98" r="6" fill="#ffffff"/>')
    o.append(shape(lib.rect_pts(-92, -76, 92, 124), "#fbf8f1", line([(-92, 116), (92, 116)], 2, "#c9c0b0", taper=0, wmin=1, seed=sd + 2), w=4, seed=sd + 1))
    o.append(shape(ellipse_pts(0, 20, 46, 46, 16), "#f2c14e" if torn % 2 == 0 else "#8fd0ff", "", w=3.5, seed=sd + 3 + torn % 3))
    for (u, dr) in flying:
        a = ease_out(clamp(u))
        px, py = 0 + dr * 260 * a, -10 - 120 * a + 260 * a * a
        o.append(f'<g opacity="{1 - clamp((u - .6) / .4):.2f}" transform="translate({px:.1f} {py:.1f}) rotate({dr * 300 * a:.1f})">'
                 + shape(lib.rect_pts(-80, -90, 80, 90), "#fbf8f1", "", w=3.4, seed=sd + 10) + '</g>')
    return tf("".join(o), x, y, k)


# ───────────── комната Димы (вечер) ─────────────
SHELF = (880.0, 880.0)        # полка справа: фото с другом и кот
TUMBA = (930.0, FLR)          # тумба под полкой, на ней кот


def my_room(t, tod="evening", v=0, cal=False):
    """Комната Димы: стена, окно со шторами слева, торшер, ковёр, растение; справа полка с фото Димы и друга, отрывной
    календарь, тумба (на ней кот)."""
    o = [PL.wall(PL._pick(PL.WALLS, 1 + v), PL._pick(PL.FLOORS, 1 + v), seed=210 + v)]
    o.append(PL.sky_window(60, 1000, 360, 470, tod, t, 1.0, PL._pick(PL.CURTS, 2 + v), seed=21 + v))
    o.append(PL.picture(-260, 620, 1 + v, seed=31 + v))
    o.append(PL.rug(520, FLR + 80, 560, PL._pick(PL.RUGS, 2 + v), seed=41 + v))
    o.append(PR.houseplant(-230, FLR, .8, t=t, seed=3 + v))
    sx, sy = SHELF
    o.append(shape(lib.rect_pts(sx - 230, sy, sx + 260, sy + 20), "#a8774a", "", w=3.4, seed=2101))
    for q in (-1, 1):
        o.append(shape([(sx + q * 150 - 8, sy + 18, 1), (sx + q * 150 + 8, sy + 18, 1), (sx + q * 150 + 8, sy + 70, 1), (sx + q * 150 - 40 * q, sy + 18, 1)],
                       "#8a6038", "", w=3, seed=2105 + (q > 0)))
    o.append(PL.shelf(sx - 20, 560, 300, 2 + v, seed=2120 + v))
    if cal:
        o.append(tear_cal(sx - 340, 760, .9, t=t, seed=1))
    tx, ty = TUMBA
    o.append(shape(lib.rrect(tx - 170, ty - 280, tx + 170, ty, 10), "#8a5a3a",
                   blob(lib.rect_pts(tx - 170, ty - 280, tx + 170, ty - 262), "#a8774a")
                   + line([(tx - 160, ty - 140), (tx + 160, ty - 140)], 3, "#5e3e28", taper=0, wmin=1, seed=2111)
                   + shape(ellipse_pts(tx, ty - 200, 10, 10, 8), "#d8c3a0", "", w=2, seed=2112)
                   + shape(ellipse_pts(tx, ty - 70, 10, 10, 8), "#d8c3a0", "", w=2, seed=2113), w=4.5, seed=2110))
    PL._dec("тумба", (tx - 170, ty - 280, tx + 170, ty))
    PL._dec("полка с фото", (sx - 230, sy - 200, sx + 260, sy + 20))
    if tod == "evening":
        o.append(dusk())
        o.append(PR.glow(420, 700, 520, .35, "#ffd58a"))
    return o


def photo_on_shelf(t, glow=0.0, dust=.6):
    sx, sy = SHELF
    return hug_photo(sx - 100, sy - 98, .82, rot=-3, dust=dust, glow=glow)


def cat_on_tumba(t, st, k=.6):
    """Кот сидит на полке справа от фото."""
    sx, sy = SHELF
    return cat(sx + 120, sy, k, t, st)


BODY = ("legs", "pelvis", "arm_f", "body")


def btn_pt(ph, phk, rot):
    """Где на телефоне (ЦЕНТР ph, масштаб phk, поворот rot) кнопка «отправить» — в мире."""
    a = math.radians(rot)
    lx, ly = 100 * phk, 225 * phk
    return ph[0] + lx * math.cos(a) - ly * math.sin(a), ph[1] + lx * math.sin(a) + ly * math.cos(a)


def dima_phone(t, expr, x=330.0, k=.8, ph=None, phk=1.0, rot=4.0, hover=0.0, press=0.0, **pkw):
    """Дима стоит и держит телефон экраном к зрителю: дальняя рука держит левый край, ближняя — пальцами у кнопки
    «отправить» (hover — дрожит над ней, press — жмёт). Возвращает (фигура без ближней руки, ближняя рука, ph)."""
    hx, hy = probe(lambda: stand(x, t, "calm82", "d82_rest", k=k, fl=FLR))["head"]
    if ph is None:
        ph = (hx + 280 * k / .8, hy + 100 * k / .8)
    bx, by = btn_pt(ph, phk, rot)
    jx = hover * 7 * math.sin(t * 31)
    jy = hover * 6 * math.sin(t * 23) - 12 * press
    n = (bx + 34 * phk + jx, by + 64 * phk + jy)
    f_ = (ph[0] - 128 * phk, ph[1] + 170 * phk)
    f = pose.reach(lambda arms: stand(x, t, expr, "d82_rest", k=k, fl=FLR, arms=arms, layers=BODY, **pkw), n=n, f=f_)
    arm = probe(lambda: pose.reach(lambda arms: stand(x, t, expr, "d82_rest", k=k, fl=FLR, arms=arms, layers=("arm_n",), **pkw), n=n, f=f_))
    if os.environ.get("DBG"):
        print("REACH", f["reach"], file=sys.stderr)
    return f, arm["svg"], ph


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер, комната: Дима держит телефон с чатом друга, большой палец дрожит над «отправить», лицо — стыд и пот; на
    полке фото Димы с другом в обнимку; кот на тумбе водит головой: телефон → Дима."""
    o = my_room(t)
    o.append(photo_on_shelf(t, glow=.3 + .3 * bump(t, W(5), .05, .4), dust=.5))
    ex = dict(people.EXPR["dima"]["awkward"], look=(.8, .25), blush=.8)
    x = 300 - 70 * (1 - ease_out(clamp((t + .3) / .7)))
    f, arm, ph = dima_phone(t, ex, x=x, k=.82, phk=.8, rot=8, hover=1.0)
    o.append(f["svg"])
    o.append(chat_phone(ph[0], ph[1], .8, rot=8, field="", cursor=t * 1.6, glow=.8))
    o.append(arm)
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 70, hy - 40, t, -1.0, dur=99, k=1.1))
    o.append(PR.glow(hx + 60, hy + 20, 170, .35, "#bcd8ff"))
    sw = .5 + .5 * math.sin(t * 5)
    o.append(cat_on_tumba(t, dict(look=(-.9 * sw - .2, .3 - .5 * sw), tilt=8 * math.sin(t * 5), perk=1.0, smile=.1, squint=.15,
                                  tail=16 * math.sin(t * 6))))
    if mark:
        layout.prop("Дима с телефоном", camera.union([hero_box(), (ph[0] - 140, ph[1] - 270, ph[0] + 140, ph[1] + 270)]))
    return "".join(o)


HOOK_CAM = (560, 560, 1.0)


def frame_s01(t):
    """ХУК: Дима с телефоном, палец дрожит над кнопкой, кот смотрит то на телефон, то на Диму."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s19(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s19")
    return loop_view(hook_body(tt, mark=False), t, T0("s19"), T1("s19"), HIT, *HOOK_CAM)


# ───────────── «не писал лучшему другу»: фото и календарь ─────────────
def frame_s02(t):
    """«не писал лучшему другу»: вставка — полка: фото Димы с другом в обнимку крупно, слева отрывной календарь — листки
    срываются один за другим, на фото оседает пыль, на «другу» фото теплеет."""
    a, b = T0("s02"), T1("s02")
    o = [rect(-1400, -1400, 2600, 2900, "#e9d6b8"), PR.glow(560, 900, 700, .35, "#fff1c0")]
    o.append(shape(lib.rect_pts(-200, 1250, 1300, 1290), "#a8774a", "", w=4, seed=2201))
    n = int(clamp((t - a) / max(.1, b - a - .1)) * 6)
    fl = [(clamp((t - (a + .02 + q * (b - a - .15) / 6)) / .5), (-1) ** q) for q in range(6)]
    fl = [(u, d) for u, d in fl if 0 < u < 1]
    o.append(tear_cal(300, 960, 1.4, torn=n, t=t, flying=fl, seed=2))
    o.append(hug_photo(700, 1000, 1.7, rot=-3, dust=clamp((t - a) / (b - a)), glow=bump(t, W(5), .05, .5)))
    o.append(fx.heart(840, 700, t, W(5), dur=1.0, k=.8))
    layout.prop("фото с другом", (700 - 260, 1000 - 210, 700 + 260, 1000 + 210))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 850, 1.18 + .06 * u, 0, bg="#e9d6b8", t=t)


# ───────────── «а теперь стыдно даже начать» ─────────────
def frame_s03(t):
    """«а теперь стыдно даже начать»: Дима по пояс крупно, прижимает телефон к груди, краснеет и вжимает голову; пот; на
    «начать» отводит глаза; кот с тумбы тянет лапу."""
    a, b = T0("s03"), T1("s03")
    o = my_room(t)
    o.append(photo_on_shelf(t, dust=.6))
    sh = ease_io(ramp(t, W(8) - .1, .3))
    ex = dict(people.EXPR["dima"]["guilty"], blush=.6 + .4 * sh, look=(-.6 * sh + .5 * (1 - sh), .3))
    xd = 440 - 50 * sh
    hx, hy = probe(lambda: stand(xd, t, "calm82", "d82_rest", k=.95, fl=FLR))["head"]
    ph = (hx + 120, hy + 380)
    f = pose.reach(lambda arms: stand(xd, t, ex, "d82_rest", k=.95, fl=FLR, arms=arms, head_add=-.08 * sh), n=(ph[0] - 40, ph[1] + 120),
                   f=(ph[0] - 110, ph[1] + 60))
    o.append(f["svg"])
    o.append(chat_phone(ph[0], ph[1], .7, rot=-14, glow=.4))
    fhx, fhy = f["head"]
    o.append(fx.sweat(fhx - 90, fhy - 50, t, W(8), dur=2.0, k=1.3))
    o.append(fx.sweat(fhx + 90, fhy - 80, t, W(10), dur=1.0, k=1.0))
    st = dict(look=(-.9, -.2), perk=.6, smile=.0, tilt=-8, tail=10 * math.sin(t * 3))
    st.update(pose.paw(TUMBA[0] - 10, TUMBA[1] - 278, .5, (fhx + 260, fhy + 300)))
    o.append(cat_on_tumba(t, st))
    layout.prop("Дима с телефоном", camera.union([hero_box(), (ph[0] - 120, ph[1] - 220, ph[0] + 120, ph[1] + 220)]))
    u = ease_io(ramp(t, a, b - a))
    sc_ = 1.3 + .05 * u
    return view("".join(o), 640, fhy + (960 - 740) / sc_, sc_, 0, t=t)


# ───────────── «пишет «привет», стирает» ─────────────
def frame_s04(t):
    """«Открывает чат, пишет «привет», стирает»: вставка — телефон крупно, на «Открывает» экран загорается, на «пишет»
    палец жмёт клавиши и в поле печатается «привет», на «стирает» палец жмёт «стереть» — буквы уходят с конца."""
    a, b = T0("s04"), T1("s04")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3458"), PR.glow(540, 800, 760, .5, "#8fd0ff")]
    word = "привет"
    tp0, tp1 = W(13), WE(14)
    n = int(clamp((t - tp0) / max(.1, tp1 - tp0)) * len(word) + .001)
    d0 = W(15)
    nd = int(clamp((t - d0) / .45) * len(word))
    shown = word[:max(0, n - nd)] if t < d0 else word[:max(0, len(word) - nd)]
    typing_ = tp0 <= t < tp1
    kh = (int((t - tp0) * 12) * 7) % 28 if typing_ else None
    dp = max(bump(t, d0, .03, .15), bump(t, d0 + .2, .03, .15), bump(t, d0 + .4, .03, .15)) if t >= d0 - .05 else 0.0
    gl = ease_out(ramp(t, W(11) - .1, .3))
    px, py, pk = 540.0, 780.0 - 40 * ease_io(ramp(t, a, b - a)), 2.0
    o.append(chat_phone(px, py, pk, rot=-3, field=shown, cursor=t * 1.6, kbd=True, keys_hit=kh, del_press=dp, glow=gl))
    # большой палец — к клавише или к «стереть»
    if t >= d0 - .2:
        tx_, ty_ = px + 106 * pk, py + (90 + 76 + 88 + 20) * pk
        pr = dp
    else:
        col = (kh or 0) % 10
        tx_, ty_ = px + (-112 + 25.2 * col) * pk, py + (90 + 76 + 20 + 44 * ((kh or 0) // 10 % 3)) * pk
        pr = .6 if typing_ else 0.0
    o.append(thumb(tx_, ty_, 2.3, press=pr, hover=.0 if typing_ else .5, t=t))
    o.append(fx.exclaim(860, 300, t, d0, dur=.8, k=1.1))
    layout.prop("телефон крупно", (px - 300, py - 600, px + 300, py + 560))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 900, 1.0 + .05 * u, 0, bg="#2d3458", t=t)


# ───────────── «и так каждую неделю»: спальня ночью ─────────────
def bed_sit(P, t, expr, x=None, k=.8, n=None, f=None, head_add=0.0, lean=0.0):
    """Дима сидит на краю кровати (таз на матрасе), ноги на полу."""
    A = P["a"]
    x = A["bed"][0] - 40 if x is None else x
    hip = A["mattress"] - 6
    feet = {"n": ((x + 240 * k, FLR - 8), 0.0), "f": ((x + 190 * k, FLR - 14), 0.0)}

    def mk(arms=None):
        kw = dict(feet=feet, lean_add=lean, head_add=head_add)
        if arms:
            kw["arms"] = arms
        return people.dima82(x, hip, k, expr, "sit_desk", t=t, **kw)
    if n is None and f is None:
        return mk()
    return pose.reach(mk, n=n, f=f)


def night_bedroom(t):
    P = PL.bedroom(t, tod="night", v=2, curt=1.0)
    return P, [P["svg"]]


def frame_s05(t):
    """«и так каждую неделю»: ночь, спальня, Дима сидит на кровати с телефоном (свет экрана на лице), на стене отрывной
    календарь: на «так», «каждую», «неделю» листок срывается и улетает; на «неделю» Дима вздыхает, опускает телефон; кот
    на кровати следит за листками."""
    a, b = T0("s05"), T1("s05")
    P, o = night_bedroom(t)
    A = P["a"]
    beats = [W(17), W(18), W(19)]
    torn = sum(1 for q in beats if t > q)
    fl = [(clamp((t - q) / .55), 1) for i, q in enumerate(beats)]
    fl = [(u, d) for u, d in fl if 0 < u < 1]
    cx_, cy_ = 930, 700
    o.append(tear_cal(cx_, cy_, 1.3, torn=torn, t=t, flying=fl, seed=3))
    sg = ease_io(ramp(t, W(19), .4))
    ex = dict(people.EXPR["dima"]["downcast"] if sg > .5 else people.EXPR["dima"]["awkward"], blush=.4)
    o.append(P["fg"])
    hx, hy = probe(lambda: bed_sit(P, t, "calm82"))["head"]
    ph = (hx + 170, hy + 300 + 80 * sg)
    f = bed_sit(P, t, ex, n=(ph[0] - 30, ph[1] + 100), f=(ph[0] - 90, ph[1] + 70), head_add=-.06 * sg)
    o.append(f["svg"])
    o.append(chat_phone(ph[0], ph[1], .5, rot=-10 + 30 * sg, field="", glow=.6))
    fhx, fhy = f["head"]
    o.append(PR.glow(fhx + 40, fhy + 20, 160, .5, "#bcd8ff"))
    o.append(PR.glow(cx_, cy_, 260, .25, "#fff1c0"))
    o.append(cat(A["foot"][0] + 120, A["mattress"] + 4, .55, t, dict(look=(.6, -.6 + .3 * math.sin(t * 6)), perk=1.0, smile=.0,
                                                                   tail=12 * math.sin(t * 4))))
    o.append(fx.question(fhx - 40, fhy - 220, t, W(19), dur=1.0, k=.8))
    layout.prop("Дима на кровати и календарь", camera.union([hero_box(), (cx_ - 130, cy_ - 160, cx_ + 130, cy_ + 160)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1050, 1.1 + .05 * u, 0, t=t)


def frame_s06(t):
    """«Знаешь, почему так страшно написать первым?»: та же спальня, кот крупно спереди на кровати поворачивается к зрителю,
    над ним «?»; за ним Дима с телефоном, на «страшно» вздрагивает."""
    a, b = T0("s06"), T1("s06")
    P, o = night_bedroom(t)
    A = P["a"]
    jump = bump(t, W(23), .05, .3)
    o.append(P["fg"])
    hx, hy = probe(lambda: bed_sit(P, t, "calm82", x=A["bed"][0] - 140))["head"]
    ph = (hx + 170, hy + 250)
    f = bed_sit(P, t, dict(people.EXPR["dima"]["scared"] if jump > .2 else people.EXPR["dima"]["awkward"], blush=.4), x=A["bed"][0] - 140,
                n=(ph[0] - 30, ph[1] + 100), f=(ph[0] - 90, ph[1] + 70), lean=-.05 * jump)
    o.append(f["svg"])
    o.append(chat_phone(ph[0] + 6 * jump, ph[1] - 20 * jump, .5, rot=-10, glow=.6))
    fhx, fhy = f["head"]
    o.append(PR.glow(fhx + 40, fhy + 20, 160, .5, "#bcd8ff"))
    o.append(fx.sweat(fhx - 80, fhy - 40, t, W(23), dur=1.0, k=1.0))
    turn = ease_out(ramp(t, a, .35))
    cx_, cy_ = 780, A["mattress"] + 8
    o.append(PR.glow(cx_, cy_ - 250, 260, .3, "#ffd58a"))
    o.append(cat(cx_, cy_, .95, t, dict(look=(-.8 + .8 * turn, -.3 + .3 * turn), perk=1.0, smile=.4, tilt=10 * turn,
                                       paw=.5 * bump(t, W(20), .1, .6), tail=14 * math.sin(t * 4))))
    o.append(fx.question(cx_ + 40, cy_ - 470, t, W(20) - .05, dur=2.3, k=1.3))
    layout.prop("кот и Дима", camera.union([hero_box(), (cx_ - 150, cy_ - 380, cx_ + 220, cy_)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1060, 1.1 + .05 * u, 0, t=t)


# ───────────── «тебе будут не рады»: мысль ─────────────
def cloud(x, y, k, inner="", tail=(-1, 1)):
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        rr = 1.0 + .1 * math.sin(i * 2.7)
        pts.append((x + 300 * k * rr * math.cos(a), y + 220 * k * rr * math.sin(a)))
    o = shape(pts, "#ffffff", "", w=5, seed=8800)
    sx, sy = tail
    o += shape(ellipse_pts(x + sx * 200 * k, y + sy * 250 * k, 40 * k, 30 * k, 12), "#ffffff", "", w=4, seed=8801)
    o += shape(ellipse_pts(x + sx * 260 * k, y + sy * 320 * k, 22 * k, 17 * k, 10), "#ffffff", "", w=3.5, seed=8802)
    return o + inner


def friend_fig(x, y_floor, k, t, expr, flip=False, n=None, f=None, lean=0.0, pose_="rest"):
    hip = y_floor - (people.LEG_LEN - 12) * k * people.HEIGHT.get(FRIEND, 1.0) - 6

    def mk(arms=None):
        kw = {"lean_add": lean}
        if arms:
            kw["arms"] = arms
        return people._fig82(FRIEND, x, hip, k, pose_, t, expr, "stand", flip, kw)
    if n is None and f is None:
        return mk()
    return pose.reach(mk, n=n, f=f)


def friend_bust(cx, cy, k, t, expr, flip=False, cross=0.0, lean=0.0):
    """Друг по пояс: голова в (cx, cy); cross — скрещивает руки на груди."""
    hx, hy = probe(lambda: friend_fig(0, 0, k, t, "calm", flip=flip))["head"]
    x0, fl = cx - hx, cy - hy
    n = f = None
    if cross > 0:
        n = (cx + (-1 if flip else 1) * 10 * k / .58, cy + 260 * k / .58)
        f = (cx + (-1 if flip else 1) * 60 * k / .58, cy + 240 * k / .58)
    return friend_fig(x0, fl, k, t, expr, flip=flip, n=n, f=f, lean=lean)


FROWN = {"brows": "frown", "mouth": "frown", "lid": .6, "look": (.8, .1)}


def frame_s07(t):
    """«Кажется, что после долгой паузы»: комната вечером, Дима стоит с телефоном, над ним выплывает облачко мысли: в нём
    друг, пока нейтральный; кот на тумбе смотрит на облачко."""
    a, b = T0("s07"), T1("s07")
    o = my_room(t)
    o.append(photo_on_shelf(t, dust=.6))
    xd = 230 + 60 * ease_io(ramp(t, a, b - a))
    f, arm, ph = dima_phone(t, dict(people.EXPR["dima"]["awkward"], look=(.5, -.6)), x=xd, k=.78, phk=.75, hover=.4)
    o.append(f["svg"])
    o.append(chat_phone(ph[0], ph[1], .75, rot=4, glow=.6))
    o.append(arm)
    hx, hy = f["head"]
    cu = popu(t, W(26) - .1, .4)
    cx, cy = hx + 330, hy - 150
    fr = probe(lambda: friend_bust(cx, cy - 40, .62, t, dict(people.EXPR[FRIEND]["calm"], look=(-.6, .2))))
    inner = f'<g clip-path="url(#{lib.clip_rect(cx - 270, cy - 190, 540, 380, 160)})">' + fr["svg"] + '</g>'
    if cu > 0:
        o.append(tf(cloud(0, 0, 1.0, tf(inner, -cx, -cy), tail=(-1, 1)), cx, cy, .8 * cu))
    o.append(fx.sweat(hx - 70, hy - 40, t, W(29), dur=1.2, k=1.0))
    o.append(cat_on_tumba(t, dict(look=(-.4, -.9), perk=1.0, smile=.0, tail=12 * math.sin(t * 4))))
    layout.prop("Дима и мысль", camera.union([hero_box(), (cx - 250, cy - 180, cx + 250, cy + 180)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 840, 1.06 + .05 * u, 0, t=t)


def frame_s08(t):
    """«тебе будут не рады»: вставка — облачко мысли крупно: воображаемый друг на «не» хмурится и скрещивает руки, на
    «рады» отворачивается; облачко темнеет, капли пота у края."""
    a, b = T0("s08"), T1("s08")
    o = [rect(-1400, -1400, 2600, 2900, "#3a4068"), PR.glow(540, 900, 700, .35, "#8fa3d6")]
    cx, cy = 540.0, 900.0
    turn = t >= W(34)
    fr0 = W(33) - .05
    ex = dict(FROWN) if t >= fr0 else dict(people.EXPR[FRIEND]["calm"])
    if turn:
        ex["look"] = (.9, .2)
    cross = ease_out(ramp(t, fr0, .25))
    fr = probe(lambda: friend_bust(cx + (30 if turn else 0), cy - 40, .56, t, ex, flip=turn, cross=cross, lean=-.05 * cross))
    inner = f'<g clip-path="url(#{lib.clip_rect(cx - 280, cy - 200, 560, 400, 160)})">' + fr["svg"] + '</g>'
    dk = ease_out(ramp(t, fr0, .3))
    o.append(tf(cloud(0, 0, 1.0, tf(inner, -cx, -cy), tail=(-1, 1)), cx, cy, 1.3 + .05 * bump(t, W(34), .05, .3)))
    if dk > 0:
        o.append(f'<g opacity="{.18 * dk:.2f}">' + tf(cloud(0, 0, 1.0, "", tail=(-1, 1)), cx, cy, 1.3) .replace("#ffffff", "#2a2f5c") + '</g>')
    fhx, fhy = fr["head"]
    o.append(fx.exclaim(fhx + 150, fhy - 150, t, W(33), dur=1.0, k=1.0))
    pz = 1.3 + .05 * bump(t, W(34), .05, .3)
    layout.prop("облачко с другом", (cx - 300 * pz, cy - 230 * pz, cx + 300 * pz, cy + 230 * pz))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(34), 7)
    return view("".join(o), 540 + dx, 940 + dy, 1.0 + .05 * u, 0, bg="#3a4068", t=t)


# ───────────── Питтсбург ─────────────
def glasses(x, y, k):
    o = ""
    for s in (-1, 1):
        o += f'<circle cx="{x + s * 30 * k:.1f}" cy="{y:.1f}" r="{24 * k:.1f}" fill="#ffffff" fill-opacity=".25" stroke="#111" stroke-width="{6 * k:.1f}"/>'
    o += f'<line x1="{x - 6 * k:.1f}" y1="{y:.1f}" x2="{x + 6 * k:.1f}" y2="{y:.1f}" stroke="#111" stroke-width="{6 * k:.1f}"/>'
    return o


def clipboard(x, y, k, rot=0.0, u=0.0):
    o = shape(lib.rrect(-60, -80, 60, 80, 8), "#a8774a", "", w=4, seed=9200)
    o += shape(lib.rect_pts(-48, -64, 48, 72), "#fbf8f1", "", w=3, seed=9201)
    o += shape(lib.rrect(-24, -92, 24, -70, 5), "#9aa0aa", "", w=3, seed=9202)
    for i in range(3):
        if u * 3 > i:
            o += PR.check_mark(-10, -36 + 34 * i, .5, clamp(u * 3 - i), seed=9210 + i)
    return tf(o, x, y, k, rot)


def sci_cat(x, y, k, t, st, write=0.0):
    """Кот-учёный: очки и планшет в лапе."""
    o = cat(x, y, k, t, st)
    o += glasses(x - 12 * k / .6, y - 230 * k, k / .6)
    o += clipboard(x + 120 * k, y - 120 * k, k * 1.3, rot=-10 + 3 * math.sin(t * 9) * write, u=write)
    return o


def tower(x, y, k):
    """Высокая башня университета (готическая, ступенями), окна-полосы."""
    o = []
    for i, (w, h) in enumerate(((300, 260), (240, 300), (190, 300), (140, 200), (90, 120))):
        y0 = y - sum(hh for _, hh in ((300, 260), (240, 300), (190, 300), (140, 200), (90, 120))[:i + 1])
        body = "".join(line([(x + (-w / 2 + 20 + 26 * q) * k, (y0 + 20) * 1), (x + (-w / 2 + 20 + 26 * q) * k, y0 + h - 20)], 5 * k, "#9a8a70",
                            taper=0, wmin=1, seed=9300 + i * 20 + q, op=.8) for q in range(int((w - 30) / 26)))
        o.append(shape(lib.rect_pts(x - w / 2 * k, y0, x + w / 2 * k, y0 + h), "#d9c7a0", body, w=4.5, seed=9290 + i))
    return "".join(o)


def bridge(x0, x1, y, t):
    """Жёлтый арочный мост через реку (Питтсбург)."""
    o = [rect(-1400, y + 30, 2600, y + 260, "#5a8fc0")]
    for j in range(5):
        o.append(line([(-1400 + 500 * j + 80 * math.sin(t * 2 + j), y + 90 + 40 * j % 160), (-1200 + 500 * j + 80 * math.sin(t * 2 + j), y + 90 + 40 * j % 160)],
                      4, "#8fc0e8", taper=.3, wmin=.3, seed=9400 + j))
    pts = [(x0 + (x1 - x0) * q / 20, y - 220 * math.sin(math.pi * q / 20)) for q in range(21)]
    o.append(line(pts, 16, "#f2c14e", taper=0, wmin=1, seed=9410))
    o.append(line([(x0 - 60, y), (x1 + 60, y)], 18, "#f2c14e", taper=0, wmin=1, seed=9411))
    for q in range(1, 20, 2):
        px, py = pts[q]
        o.append(line([(px, py), (px, y)], 6, "#e0a830", taper=0, wmin=1, seed=9420 + q))
    o.append(line(pts, 4, INKC, taper=0, wmin=1, seed=9430, op=.6))
    return "".join(o)


def frame_s09(t):
    """«В Питтсбургском университете»: солнечный день, река с жёлтым арочным мостом, высокая башня университета; кот-учёный
    в очках с планшетом идёт по набережной к зрителю; на «университете» солнце вспыхивает."""
    a, b = T0("s09"), T1("s09")
    o = [rect(-1400, -1400, 2600, 1300, "#bfe3f5"), rect(-1400, 1300, 2600, 2900, "#d9cfb8")]
    sun = 1 + .25 * bump(t, W(37), .05, .4)
    o.append(PR.glow(860, 380, 280 * sun, .6, "#fff3b0"))
    o.append(PR.sun(860, 380, 70 * sun, 1.0, t, seed=5))
    o.append(PR.cloud(220, 430, 240, 110, seed=3, anchor="bottom"))
    o.append(tower(360, 1060, 1.0))
    for i in range(4):
        o.append(PR.house(700 + 140 * i, 1040, .55 + .1 * (i % 2), warm=.5, seed=i))
    o.append(rect(-1400, 1040, 2600, 1080, "#7a9a5a"))
    o.append(bridge(80, 1000, 1080, t))
    o.append(rect(-1400, 1300, 2600, 1320, "#b8a888"))
    walk = (t - a) * 1.2
    cx = 640 + 60 * (t - a)
    o.append(sci_cat(cx, 1520, 1.15, t, dict(look=(-.3, -.2), perk=1.0, smile=.8, walk=walk, tail=14 * math.sin(t * 4)), write=0.0))
    o.append(fx.sparks(360, 300, t, W(37), dur=.8, k=1.0, seed=5))
    layout.prop("башня и мост", (60, 360, 1020, 1300))
    u = ease_io(ramp(t, a, b - a))
    zin = 1 - ease_out(ramp(t, a - .05, .4))
    return view("".join(o), 540, 960, 1.0 + .1 * zin + .04 * u, 0, bg="#bfe3f5", t=t)


# ───────────── опыт: отправители и получатели ─────────────
def hall_bg(col="#f1e3c6", floor="#d9d2c4"):
    o = [rect(-1400, -1400, 2600, FLR, col), rect(-1400, FLR, 2600, 2900, floor), line([(-1400, FLR), (2600, FLR)], 5, seed=9501)]
    for q in range(-2, 10):
        o.append(rect(q * 160, -1400, q * 160 + 60, FLR, lib.mul(col, (.96, .95, .93)), .55))
    o.append(PR.window(140, 900, 300, 380, mode="day", t=0.0, seed=7, curtain=False))
    o.append(PR.clock(940, 520, 70, *PR.clock_hm(11, 0), seed=6))
    PL._dec("окно зала", (-10, 500, 290, 920))
    return "".join(o)


def person(who, x, k, t, expr, n=None, f=None, flip=False, lean=0.0, floor=FLR):
    hip = floor - (people.LEG_LEN - 12) * k * people.HEIGHT.get(who, 1.0) - 6

    def mk(arms=None):
        kw = {"lean_add": lean}
        if arms:
            kw["arms"] = arms
        return people._fig82(who, x, hip, k, "rest", t, expr, "stand", flip, kw)
    if n is None and f is None:
        return mk()
    return pose.reach(mk, n=n, f=f)


def small_phone(x, y, k, rot=0.0, glow=0.0, heart=0.0):
    """Маленький телефон экраном к зрителю (ЦЕНТР), 120×220·k: светлый экран, при heart — сердце на экране."""
    o = shape(lib.rrect(-60, -110, 60, 110, 18), "#24272e", "", w=3.6, seed=9600)
    o += blob(lib.rrect(-52, -102, 52, 102, 12), "#eef3fb" if glow < .5 else "#fff3c8")
    o += shape(lib.rrect(-44, -60, 30, -20, 14), "#cfe3ff", "", w=2.5, seed=9601)
    if heart > 0:
        o += heart_at(0, 30, .55 * heart, beat=heart)
    if glow > .01:
        o = PR.glow(0, 0, 200, .6 * glow, "#fff1b0") + o
    return tf(o, x, y, k, rot)


SENDERS = [("stud82", 210, False), ("elder82", 540, False), ("mom82", 870, True)]


def frame_s10(t):
    """«люди писали короткие сообщения старым знакомым»: светлый зал: трое разных людей (студентка, пожилой мужчина,
    женщина) стоят с телефонами и пишут, лица скромные; на «знакомым» из телефонов вылетают конверты; кот-учёный внизу
    справа ставит галочки."""
    a, b = T0("s10"), T1("s10")
    o = [hall_bg()]
    for i, (who, x, fl) in enumerate(SENDERS):
        k = .74
        pr = probe(lambda: person(who, x, k, t, "focus", flip=fl))
        hx, hy = pr["head"]
        sg = -1 if fl else 1
        ph = (hx + sg * 40, hy + 300)
        tap = 6 * math.sin(t * 18 + i)
        f = person(who, x, k, t, "focus", n=(ph[0] + tap, ph[1] + 40), f=(ph[0] - sg * 30, ph[1] + 70), flip=fl, lean=.04 * sg)
        o.append(f["svg"])
        o.append(small_phone(ph[0], ph[1], .9, rot=sg * 8))
        tt = W(43) + .08 * i
        u = clamp((t - tt) / .6)
        if 0 < u < 1:
            o.append(f'<g opacity="{1 - u:.2f}">' + tf(shape(lib.rect_pts(-40, -28, 40, 28), "#ffffff",
                                                              line([(-38, -26), (0, 4), (38, -26)], 3, "#7c8594", taper=0, wmin=1, seed=9610 + i),
                                                              w=3, seed=9611 + i), ph[0] + 120 * u * sg, ph[1] - 260 * u, 1.0) + '</g>')
    o.append(sci_cat(980, FLR, .62, t, dict(look=(-.8, -.3), perk=1.0, smile=.5, tail=12 * math.sin(t * 4)), write=ramp(t, W(39), 2.0)))
    layout.prop("трое пишут сообщения", (80, 560, 1000, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 545, 1040, .98 + .05 * u, 0, bg="#f1e3c6", t=t)


RECEIVERS = [("subj82", 210, False), ("sci82b", 540, False), ("sci82c", 870, True)]


def frame_s11(t):
    """«И те радовались им гораздо сильнее»: тёплый зал «на другой стороне»: трое других людей получают сообщения —
    на «радовались» телефоны вспыхивают и люди сияют, на «гораздо» над ними взлетают сердечки."""
    a, b = T0("s11"), T1("s11")
    o = [hall_bg("#fbe3d0", "#e3cfc0")]
    o.append(PR.glow(540, 900, 800, .3, "#ffd58a"))
    for i, (who, x, fl) in enumerate(RECEIVERS):
        k = .74
        joy = t >= W(46) - .05 + .06 * i
        ex = "wow" if joy and t < W(48) else ("smile" if joy else "calm")
        pr = probe(lambda: person(who, x, k, t, "calm", flip=fl))
        hx, hy = pr["head"]
        sg = -1 if fl else 1
        hop = 30 * bump(t, W(46) + .06 * i, .05, .3)
        ph = (hx + sg * 50, hy + 280 - hop)
        f = person(who, x, k, t, ex, n=(ph[0], ph[1] + 40), f=(ph[0] - sg * 40, ph[1] + 70), flip=fl, lean=-.04 * sg * joy)
        o.append(f["svg"])
        gl = ease_out(ramp(t, W(46) - .05 + .06 * i, .2))
        o.append(small_phone(ph[0], ph[1], .9, rot=sg * 8, glow=gl, heart=gl))
        fhx, fhy = f["head"]
        o.append(fx.sparks(fhx, fhy - 120, t, W(46) + .06 * i, dur=.8, k=.8, seed=i))
        for j in range(3):
            tt = W(48) + .1 * j + .05 * i
            u = clamp((t - tt) / 1.1)
            if u > 0:
                o.append(f'<g opacity="{1 - clamp((u - .7) / .3):.2f}">' + heart_at(fhx + (j - 1) * 70 + 20 * math.sin(t * 4 + j), fhy - 160 - 330 * u,
                                                                                  .45 + .2 * j, seed=i * 3 + j) + '</g>')
    layout.prop("трое радуются", (80, 560, 1000, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 545, 1040, .98 + .05 * u, 0, bg="#fbe3d0", t=t)


def frame_s12(t):
    """«чем ожидали отправители»: вставка — слева отправитель (студентка) скромно, над ней маленькое сердечко-ожидание, на
    «ожидали» оно выскакивает; справа получатель, над ним на «отправители» вырастает огромное сердце; кот-учёный между ними
    показывает лапой на большое."""
    a, b = T0("s12"), T1("s12")
    o = [rect(-1400, -1400, 2600, FLR, "#f6e6cf"), rect(-1400, FLR, 2600, 2900, "#e3d6c0"), line([(-1400, FLR), (2600, FLR)], 5, seed=9701)]
    o.append(PR.glow(800, 800, 600, .35, "#ffd58a"))
    fs = person("stud82", 220, .7, t, "calm")
    o.append(fs["svg"])
    fr = person("sci82b", 840, .7, t, "wow" if t >= W(52) else "smile", flip=True)
    o.append(fr["svg"])
    shx, shy = fs["head"]
    rhx, rhy = fr["head"]
    s1 = popu(t, W(51) - .1, .3)
    if s1 > 0:
        o.append(heart_at(shx, shy - 200, .55 * s1, beat=bump(t, W(51), .05, .3), seed=1))
    s2 = popu(t, W(52) - .1, .45)
    if s2 > 0:
        o.append(PR.glow(rhx, rhy - 300, 300 * s2, .5, "#ffb0b0"))
        o.append(heart_at(rhx, rhy - 300, 2.1 * s2, beat=.4 + .4 * math.sin(t * 8), seed=2))
    st = dict(look=(.8, -.5), perk=1.0, smile=.8, tail=14 * math.sin(t * 4))
    st.update(pose.paw(540, FLR, .55, (rhx - 140, rhy - 220)))
    o.append(sci_cat(540, FLR, .55, t, st, write=1.0))
    hb = [(shx - 160, shy - 120, rhx + 160, FLR)]
    if s1 > 0:
        hb.append((shx - 40 * s1, shy - 240, shx + 40 * s1, shy - 160))
    if s2 > 0:
        hb.append((rhx - 160 * s2, rhy - 300 - 150 * s2, rhx + 160 * s2, rhy - 300 + 150 * s2))
    layout.prop("два сердца", camera.union(hb))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1010, 1.0 + .05 * u, 0, bg="#f6e6cf", t=t)


# ───────────── решение ─────────────
def frame_s13(t):
    """«Поэтому теперь Дима пишет просто»: комната вечером, на «Поэтому» над Димой лампочка-идея, он решительно поднимает
    телефон и на «пишет» быстро печатает большим пальцем; пыль с фото сдута, фото светится; кот на тумбе поднимает уши."""
    a, b = T0("s13"), T1("s13")
    o = my_room(t, cal=False)
    o.append(photo_on_shelf(t, glow=.5, dust=0.0))
    ex = "resolve" if t < W(56) else dict(people.EXPR["dima"]["sure82"], look=(.8, .3))
    typing_ = t >= W(56) - .05
    pr = (.5 + .5 * math.sin(t * 30)) if typing_ else 0.0
    xd = 250 + 60 * ease_out(ramp(t, W(53), .6))
    f, arm, ph = dima_phone(t, ex, x=xd, k=.82, phk=.8, press=pr)
    o.append(f["svg"])
    o.append(chat_phone(ph[0], ph[1], .8, rot=4, field="", cursor=t * 1.6, glow=.8, press=pr))
    o.append(arm)
    hx, hy = f["head"]
    o.append(fx.idea(hx - 20, hy - 240, t, W(53), dur=1.8, k=1.0))
    o.append(PR.glow(hx + 60, hy + 20, 170, .35, "#bcd8ff"))
    o.append(cat_on_tumba(t, dict(look=(-.9, -.2), perk=1.0, smile=.9, legs=.3 * bump(t, W(55), .05, .3), tail=16 * math.sin(t * 4))))
    layout.prop("Дима с телефоном", camera.union([hero_box(), (ph[0] - 160, ph[1] - 310, ph[0] + 160, ph[1] + 310)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 960, 1.04 + .05 * u, 0, t=t)


def frame_s14(t):
    """«Привет, вспомнил тебя, как ты?»: вставка — телефон крупно: в поле набрано «Привет, как ты?», на «как» палец жмёт
    «отправить», на «ты» пузырь поднимается в чат, самолётик улетает, искры."""
    a, b = T0("s14"), T1("s14")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3458"), PR.glow(540, 860, 760, .55, "#8fd0ff")]
    msg = "Привет, как ты?"
    send_t = W(61)
    pr = bump(t, send_t, .04, .2)
    sent = ease_out(ramp(t, send_t + .1, .35))
    fld = "" if t >= send_t + .1 else msg
    px, py, pk = 540.0, 905.0 - 30 * ease_io(ramp(t, a, b - a)), 1.75
    o.append(chat_phone(px, py, pk, rot=2, field=fld, cursor=t * 1.6, sent=sent if t >= send_t + .1 else 0.0,
                        sent_txt=msg, press=pr, glow=1.0, plane=clamp((t - W(62)) / .6)))
    o.append(thumb(px + 100 * pk, py + 225 * pk, 2.2, press=pr, hover=.6 if t < send_t else 0.0, t=t))
    o.append(fx.sparks(px + 150, py - 400, t, W(62), dur=.8, k=1.2, seed=8))
    layout.prop("телефон крупно", (px - 290, py - 555, px + 290, py + 555))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .05 * u, 0, bg="#2d3458", t=t)


# ───────────── итог ─────────────
def frame_s15(t):
    """«Друг ответил через минуту»: кухня друга днём, друг в кепке у стола держит телефон — на «Друг» телефон вспыхивает,
    друг расплывается в улыбке, на «ответил» печатает ответ, на «минуту» над телефоном выскакивает сердечко."""
    a, b = T0("s15"), T1("s15")
    P = PL.kitchen(t, tod="day", v=1)
    o = [P["svg"]]
    lit = ease_out(ramp(t, a, .2))
    ex = "wow" if t < W(64) else "smile"
    k = .86
    x = 400 + 50 * ease_out(ramp(t, a, .6))
    pr = probe(lambda: friend_fig(x, FLR, k, t, "calm"))
    hx, hy = pr["head"]
    ph = (hx + 170, hy + 300)
    tap = 8 * math.sin(t * 22) if t >= W(64) else 0.0
    f = friend_fig(x, FLR, k, t, ex, n=(ph[0] - 40 + tap, ph[1] + 70), f=(ph[0] - 90, ph[1] + 90), lean=.03)
    o.append(f["svg"])
    o.append(small_phone(ph[0], ph[1], 1.2, rot=10, glow=lit, heart=popu(t, W(66) - .1, .3)))
    fhx, fhy = f["head"]
    o.append(fx.sparks(fhx + 40, fhy - 150, t, a + .05, dur=.8, k=1.0, seed=3))
    o.append(fx.heart(ph[0] + 60, ph[1] - 260, t, W(66), dur=1.2, k=1.0))
    layout.prop("друг с телефоном", camera.union([(fhx - 170, fhy - 150, fhx + 170, FLR), (ph[0] - 90, ph[1] - 160, ph[0] + 90, ph[1] + 160)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 900, 1.0 + .05 * u, 0, t=t)


def purr_waves(x, y, t, k=1.0):
    """Мурчание: дуги-волны расходятся от кота и тают, без букв."""
    o = ""
    for j in range(3):
        ph = ((t * 1.4 + j / 3) % 1.0)
        r = (40 + 120 * ph) * k
        o += f'<path d="M{x - r * .7:.1f} {y - r * .5:.1f} Q{x:.1f} {y - r * 1.05:.1f} {x + r * .7:.1f} {y - r * .5:.1f}" fill="none" stroke="#e88a2e" ' \
             f'stroke-width="{6 * k:.1f}" stroke-linecap="round" opacity="{.85 * (1 - ph):.2f}"/>'
    return o


def frame_s16(t):
    """«а кот лежит рядом с телефоном и мурчит»: та же комната, телефон стоит на тумбе и горит ответом друга (пузырь с
    сердцем и смайликом), Дима рядом улыбается, рука на груди; на «кот» кот на тумбе сворачивается клубком у телефона и
    жмурится, на «мурчит» от него идут волны мурчания; фото на полке светится."""
    a, b = T0("s16"), T1("s16")
    o = my_room(t, cal=False)
    o.append(photo_on_shelf(t, glow=.8, dust=0.0))
    tx, ty = TUMBA
    top = ty - 278
    phx, phy = tx - 105, top - 125
    o.append(PR.glow(phx, phy, 260, .5 + .2 * math.sin(t * 6), "#bcd8ff"))
    o.append(chat_phone(phx, phy, .42, rot=-5, reply=1.0 + (t - a), glow=.0))
    curl = ease_out(ramp(t, W(68) - .1, .35))
    cx_ = tx + 75
    if curl < .5:
        o.append(cat(cx_, top, .52, t, dict(look=(-.8, .3), perk=.6, smile=.6, blink=curl * 2, tail=10 * math.sin(t * 3))))
    else:
        o.append(CT.curl(cx_, top + 4, .46, dict(eye=0.0, squint=1.0, breath=1.0, tail=8 * math.sin(t * 2)), t))
    if t >= W(74) - .3:
        o.append(purr_waves(cx_ - 40, top - 120, t, 1.0))
    xd = 380 + 60 * ease_io(ramp(t, a, b - a))
    hx0, hy0 = probe(lambda: stand(xd, t, "calm82", "d82_rest", k=.82, fl=FLR))["head"]
    f = pose.reach(lambda arms: stand(xd, t, dict(people.EXPR["dima"]["calm_smile"], look=(.9, .4)), "d82_rest", k=.82, fl=FLR, arms=arms),
                   n=(hx0 + 30, hy0 + 270))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.heart(phx, phy - 200, t, a + .15, dur=1.6, k=.9))
    o.append(fx.sparks(hx + 40, hy - 160, t, W(74), dur=.8, k=.9, seed=4))
    layout.prop("Дима, телефон и кот", camera.union([hero_box(), (phx - 80, phy - 140, cx_ + 130, ty)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 960, 1.0 + .05 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s17(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s17"), T1("s17"))


def frame_s18(t):
    """«если ты тоже давно не пишешь кому-то близкому»: комната, Дима с телефоном улыбается, фото на полке светится, кот на
    тумбе поворачивается к зрителю и машет лапой; на «близкому» сердечко над фото."""
    a, b = T0("s18"), T1("s18")
    o = my_room(t, cal=False)
    o.append(photo_on_shelf(t, glow=.8, dust=0.0))
    xd = 230 + 50 * ease_io(ramp(t, a, b - a))
    f, arm, ph = dima_phone(t, dict(people.EXPR["dima"]["calm_smile"], look=(.8, .2)), x=xd, k=.82, phk=.8)
    o.append(f["svg"])
    o.append(chat_phone(ph[0], ph[1], .8, rot=4, reply=2.0, glow=.8))
    o.append(arm)
    wave = ease_out(ramp(t, W(80) - .2, .3)) * (.7 + .3 * math.sin(t * 12))
    turn = ease_io(ramp(t, a, .35))
    o.append(cat_on_tumba(t, dict(look=(-.8 + .8 * turn, -.2), perk=1.0, smile=1.0, paw=.8 * wave, tail=14 * math.sin(t * 4))))
    sx, sy = SHELF
    o.append(fx.heart(sx - 40, sy - 330, t, W(84) - .1, dur=1.2, k=.9))
    layout.prop("Дима с телефоном", camera.union([hero_box(), (ph[0] - 160, ph[1] - 310, ph[0] + 160, ph[1] + 310)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 960, 1.04 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
