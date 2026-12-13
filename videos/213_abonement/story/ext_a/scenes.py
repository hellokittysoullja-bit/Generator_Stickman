"""Рилс 213 «ГОД ПЛАТИТ ЗА ЗАЛ, БЫЛ 3 РАЗА» (вид М): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: гостиная вечером (диван, чипсы), прихожая утром и вечером (сумка у двери, кот нюхает кроссовки), улица у зала
(вывеска-гантель без букв, дом с котом в окне), лаборатория Беркли (двое разных экономистов у доски со столбиками, кот-учёный),
вход зала с турникетом, пустой зал, стойка зала, офис. Карта зала — яркая, с гантелью, без букв. Числа на экране — только
из речи («3»); печатных надписей на рисунках нет."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
from studio_props import things  # noqa: E402
import places as PL  # noqa: E402
import room as RM  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
DK = .78                      # Дима в полный рост
RED = "#e2453a"
GOLD = "#f2c14e"
GREEN = "#7cc46a"
LIME = "#c7f04a"
ORANGE = "#ff7a3c"
INKC = "#1d1d24"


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


def hipy(k=DK, who="dima", fl=FLR):
    return fl - (people.LEG_LEN - 12) * k * people.HEIGHT.get(who, 1.0) - 6


def dstand(x, t, expr="calm82", pose_="d82_rest", k=DK, fl=FLR, **kw):
    return stand(x, t, expr, pose_, k=k, fl=fl, **kw)


def dreach(x, t, expr, n=None, f=None, pose_="d82_rest", k=DK, fl=FLR, **kw):
    return pose.reach(lambda arms: dstand(x, t, expr, pose_, k=k, fl=fl, arms=arms, **kw), n=n, f=f)


def dwalk(x, t, phase, expr="calm82", k=DK, flip=False, fl=FLR, n=None, lean=0.0, head_add=0.0):
    """Ходьба Димы; n — точка, к которой тянется ближняя рука (несёт сумку)."""
    hip0 = hipy(k, fl=fl)
    wk = people.walk_kw(x, hip0, k, phase, "dima", stride=210.0, lift=50.0)
    sw = math.sin(2 * math.pi * phase)
    sg = -1 if flip else 1
    arms = {"f": ("ang", .18 + .3 * sw, .25), "n": ("ang", -.1 - .3 * sw, .25)}
    if n is not None:
        arms["n"] = ("ik", n, -1)
    return people.dima82(wk["hip"][0], wk["hip"][1], k, expr, "d82_rest", t=t, feet=wk["feet"], flip=flip, arms=arms,
                         lean_add=lean * sg, head_add=head_add)


def dusk(u=1.0):
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .26 * u)


# ───────────── предметы ─────────────
def dumbbell_icon(x, y, k=1.0, rot=0.0, col="#2a2d36", bar="#9aa0aa", seed=0):
    g = (shape(lib.rect_pts(-62, -10, 62, 10), bar, "", w=3, seed=seed)
         + shape(lib.rrect(-96, -40, -58, 40, 9), col, "", w=3, seed=seed + 1)
         + shape(lib.rrect(58, -40, 96, 40, 9), col, "", w=3, seed=seed + 2)
         + shape(lib.rrect(-118, -26, -92, 26, 7), col, "", w=3, seed=seed + 3)
         + shape(lib.rrect(92, -26, 118, 26, 7), col, "", w=3, seed=seed + 4))
    return tf(g, x, y, k, rot)


def gym_card(x, y, k=1.0, rot=0.0, shine=0.0, seed=0):
    """Карта зала (центр): оранжевая с лаймовой полосой, белый круг с гантелью, без букв; shine — блик пробегает."""
    inner = blob([(-60, -105), (40, -105), (-40, 105), (-140, 105)], LIME, .95)
    inner += blob([(80, -105), (120, -105), (-20, 105), (-60, 105)], "#ffd36b", .8)
    inner += shape(ellipse_pts(95, 0, 62, 62, 18), "#ffffff", "", w=3.4, seed=seed + 2)
    inner += dumbbell_icon(95, 0, .42, -20, seed=seed + 10)
    for q in range(4):
        inner += blob(ellipse_pts(-120 + 34 * q, 72, 11, 7, 8), "#ffffff", .85)
    if shine > 0:
        sx = -260 + 520 * shine
        inner += blob([(sx - 30, -105), (sx + 10, -105), (sx - 60, 105), (sx - 100, 105)], "#ffffff", .55)
    o = shape(lib.rrect(-170, -105, 170, 105, 18), ORANGE, inner, w=5, seed=seed + 1)
    return tf(o, x, y, k, rot)


def chips(x, y, k=1.0, rot=0.0, seed=0):
    """Пачка чипсов (центр): гофрированный верх и низ, жёлтая, красный овал с чипсом, без букв."""
    top = [(-90 + 20 * q, -150 + (8 if q % 2 else -4)) for q in range(10)]
    bot = [(90 - 20 * q, 150 + (-6 if q % 2 else 6)) for q in range(10)]
    pts = top + [(96, -120), (104, 0), (96, 120)] + bot + [(-96, 120), (-104, 0), (-96, -120)]
    inner = blob(ellipse_pts(0, 10, 66, 52, 16), RED, .95)
    inner += shape(ellipse_pts(0, 10, 34, 24, 12, rot=-15), "#f7c86a", "", w=3, seed=seed + 3)
    inner += blob(lib.rect_pts(-104, -150, 104, -118), "#e8a93a", .9) + blob(lib.rect_pts(-104, 118, 104, 152), "#e8a93a", .9)
    inner += blob([(-70, -100), (-50, -100), (-62, 100), (-82, 100)], "#ffffff", .3)
    o = shape(pts, GOLD, inner, w=4.4, seed=seed + 1)
    return tf(o, x, y, k, rot)


def chip(x, y, k=1.0, rot=0.0, seed=0):
    return tf(shape(ellipse_pts(0, 0, 26, 18, 10, rot=10), "#f7c86a", "", w=3, seed=seed), x, y, k, rot)


def duffel(x, y, k=1.0, seed=0, col=RED):
    """Спортивная сумка, дно по центру в (x, y): корпус, белая полоса, молния, ручки сверху."""
    sh = lib.mul(col, (.8, .8, .82))
    o = [line([(-90, -190), (-70, -280), (70, -280), (90, -190)], 12, INKC, taper=0, wmin=1, seed=seed + 5)]
    inner = blob(lib.rect_pts(-190, -60, 190, 0), sh, .85)
    inner += blob(lib.rect_pts(-190, -130, 190, -100), "#ffffff", .95)
    inner += line([(-150, -175), (150, -175)], 4, "#2a2d36", taper=0, wmin=1, seed=seed + 2)
    inner += shape(ellipse_pts(150, -175, 10, 8, 8), "#9aa0aa", "", w=2, seed=seed + 3)
    o.append(shape(lib.rrect(-190, -200, 190, 0, 70), col, inner, w=4.6, seed=seed + 1))
    o.append(shape(ellipse_pts(-190, -100, 26, 90, 14), sh, "", w=3.6, seed=seed + 6))
    o.append(shape(ellipse_pts(190, -100, 26, 90, 14), sh, "", w=3.6, seed=seed + 7))
    return tf("".join(o), x, y, k)


def sneaker(x, y, k=1.0, rot=0.0, col="#e2574c", flip=False, seed=0):
    o = [shape([(-120, 30), (-110, -30), (-40, -40), (10, -70), (60, -64), (70, -10), (130, 0), (140, 40), (-120, 46)], col,
               blob([(-120, 26), (140, 30), (140, 46), (-120, 46)], "#ffffff"), w=4, seed=7201 + seed)]
    for j in range(3):
        o.append(line([(-10 + 18 * j, -52 + 6 * j), (20 + 18 * j, -40 + 6 * j)], 4, "#ffffff", taper=0, wmin=1, seed=7202 + j + seed))
    g = "".join(o)
    if flip:
        g = f'<g transform="scale(-1 1)">{g}</g>'
    return tf(g, x, y, k, rot)


def coin(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(ellipse_pts(0, 0, 34, 34, 18), GOLD, shape(ellipse_pts(0, 0, 22, 22, 14), "#f7d77a", "", w=2.4, seed=seed + 2)
              + blob(ellipse_pts(-10, -12, 7, 5, 8), "#ffffff", .7), w=4, seed=seed + 1)
    return tf(o, x, y, k, rot)


def bill(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(lib.rect_pts(-80, -40, 80, 40), "#8fcf7a", shape(ellipse_pts(0, 0, 22, 22, 12), "#bfe6ae", "", w=2.4, seed=seed + 2)
              + line([(-64, -26), (-40, -26)], 3, "#4f8a44", seed=seed + 3) + line([(40, 26), (64, 26)], 3, "#4f8a44", seed=seed + 4), w=4, seed=seed + 1)
    return tf(o, x, y, k, rot)


def money_stack(x, y, k=1.0, seed=0):
    """Толстая пачка купюр с бумажной лентой (низ по центру)."""
    o = []
    for q in range(7):
        o.append(bill(4 * (q % 2) - 2, -20 - 22 * q, 1.0, (q % 3 - 1) * 2, seed=seed + q))
    o.append(shape(lib.rect_pts(-22, -190, 22, 10), "#f7f1e3", "", w=3, seed=seed + 20))
    return tf("".join(o), x, y, k)


def x_mark(x, y, s, u, seed=0, col=RED):
    if u <= 0:
        return ""
    return PR.cross_stroke((x - s, y - s), (x + s, y + s), (x + s, y - s), (x - s, y + s), u=u, w=14, seed=seed, col=col)


# ───────────── гостиная ─────────────
SOFA_X, SK = 330.0, .8
SEAT = FLR - 310 * SK


def living(t, tod="evening", v=0):
    """Гостиная: стена, окно со шторами, картина, полка, ковёр, торшер, телевизор на тумбе справа, диван слева."""
    o = [PL.wall(PL._pick(PL.WALLS, 3 + v), PL._pick(PL.FLOORS, 2 + v), seed=330 + v)]
    o.append(PL.sky_window(940, 1000, 340, 440, tod, t, 1.0, PL._pick(PL.CURTS, 2 + v), seed=9 + v))
    o.append(PL.picture(300, 600, 3 + v, seed=43 + v))
    o.append(PL.shelf(-260, 800, 240, 2 + v, seed=63 + v))
    o.append(PL.rug(560, FLR + 80, 600, PL._pick(PL.RUGS, 2 + v), seed=83 + v))
    o.append(RM.floor_lamp(-200, FLR, 1.0, mode="day", on=1.0 if tod in ("evening", "night") else 0.0))
    o.append(PR.houseplant(1260, FLR, .8, t=t, seed=6 + v))
    PL._dec("растение", (1170, FLR - 300, 1350, FLR))
    sf = RM.sofa(SOFA_X, FLR, SK, mode="day", seed=3, col="#6a8f5a")
    o.append(sf["back"])
    if tod == "evening":
        o.append(dusk())
        o.append(PR.glow(-200, FLR - 820, 420, .5, "#ffd58a"))
    PL._dec("диван", (SOFA_X - 410 * SK, FLR - 640 * SK, SOFA_X + 410 * SK, FLR))
    return o, sf


def sofa_dima(t, expr, n=None, f=None, x=SOFA_X - 20, k=.8, lean=0.0, head_add=0.0):
    hip = SEAT - 4
    feet = {"n": ((x + 250 * k, FLR - 10), 0.0), "f": ((x + 200 * k, FLR - 16), 0.0)}
    if n is None and f is None:
        return people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, lean_add=lean, head_add=head_add)
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, lean_add=lean, head_add=head_add, arms=arms),
                      n=n, f=f)


def couch_scene(t, expr="laugh82", wave=0.0, card_shine=0.0, munch=0.0):
    """Дима развалился на диване: ближняя рука машет картой зала, дальняя держит чипсы на коленях. Возвращает (svg, f, card)."""
    pr = probe(lambda: sofa_dima(t, expr, lean=-.1))
    hx, hy = pr["head"]
    cp = (hx + 210 + 14 * wave, hy + 120 - 30 * wave)
    chp = (hx + 120, hy + 300 - 14 * munch)
    f = sofa_dima(t, expr, n=cp, f=(chp[0] - 20, chp[1] - 40), lean=-.1, head_add=.04 * math.sin(t * 5))
    card = gym_card(f["hold"][0] + 70, f["hold"][1] - 50, .62, -14 + 10 * wave, shine=card_shine, seed=40)
    bag = chips(chp[0], chp[1], .55, 18, seed=50)
    return f, bag, card


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер, гостиная: Дима развалился на диване с чипсами и машет яркой картой зала; кот у дивана смотрит укоризненно."""
    o, sf = living(t, "evening")
    wave = math.sin(t * 9)
    f, bag, card = couch_scene(t, "laugh82", wave, card_shine=(t * .9) % 1.0, munch=.5 + .5 * math.sin(t * 12))
    o.append(bag)
    o.append(f["svg"])
    o.append(card)
    hx, hy = f["head"]
    for q in range(4):                                     # крошки чипсов летят
        ph = (t * 1.6 + q * .25) % 1.0
        o.append(chip(hx + 120 + 40 * q - 30 * ph, hy + 220 + 260 * ph, .6, 90 * ph + 40 * q, seed=60 + q))
    o.append(sf["arm_r"])
    o.append(cat(830, FLR, .72, t, dict(look=(-.9, -.2), smile=0.0, squint=.55, tilt=-10 + 4 * math.sin(t * 3), perk=.4,
                                          cross=1.0, tail=22 * math.sin(t * 5))))
    if mark:
        layout.prop("Дима на диване с картой", camera.union([hero_box(), (hx + 80, hy - 60, hx + 330, hy + 200)]))
    return "".join(o)


HOOK_CAM = (520, 900, 1.05)


def frame_s01(t):
    """ХУК: Дима на диване с чипсами машет картой зала, кот укоризненно."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── «целый год»: карта крупно, улетают монеты ─────────────
def frame_s02(t):
    """«целый год»: вставка — рука держит карту зала крупно, с карты одна за другой улетают монеты; карта блестит."""
    a, b = T0("s02"), T1("s02")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3458"), PR.glow(540, 920, 700, .55, "#ffb36b")]
    for j in range(-3, 12):
        o.append(line([(j * 140, 0), (j * 140 - 400, 1920)], 2, "#3a4270", taper=0, wmin=1, seed=500 + j, op=.8))
    cx, cy = 540.0, 920.0
    s_ = 2.3 + .08 * ease_io(ramp(t, a, b - a))
    o.append(gym_card(cx, cy, s_, -6, shine=ramp(t, a, b - a), seed=70))
    o.append(people.hand_svg("dima", (cx + 60, cy + 360), (-.15, -1.0), k=2.4, curl=(.85, .9, .9, .9), spread=.05, thumb=.6, seed=86))
    times = [a + .02 + q * (b - a - .1) / 5 for q in range(5)]
    for q, t0 in enumerate(times):
        if t < t0:
            continue
        u = clamp((t - t0) / .55)
        x = cx - 200 + 90 * q + 380 * u
        y = cy - 120 - 520 * u + 400 * u * u
        o.append(f'<g opacity="{1 - ramp(t, t0 + .45, .1):.2f}">{coin(x, y, 1.4, 360 * u, seed=80 + q)}</g>')
    o.append(PR.speed_arcs(cx + 330, cy - 260, 1.1, .8, t, seed=3, n=3, ang=-45))
    layout.prop("карта зала", (cx - 170 * s_, cy - 105 * s_, cx + 170 * s_, cy + 105 * s_))
    u2 = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .04 * u2, 0, bg="#2d3458", t=t)


# ───────────── «три раза»: календарь года ─────────────
def year_cal(cx, top, w, h, ticks, t, seed=0):
    """Настенный календарь года: кольца, шапка-полоса, 12 листков-месяцев 4×3 (сетка точек без цифр); ticks — {i: u}."""
    o = shape(lib.rrect(cx - w / 2, top, cx + w / 2, top + h, 20), "#fbf8f1", blob(lib.rect_pts(cx - w / 2, top, cx + w / 2, top + 70), "#4f7bb0", .95),
              w=5, seed=seed)
    for q in range(6):
        rx = cx - w / 2 + 60 + q * (w - 120) / 5
        o += shape(ellipse_pts(rx, top + 4, 12, 22, 10), "#9aa0aa", "", w=3, seed=seed + 10 + q)
    cols, rows = 4, 3
    gx0, gy0 = cx - w / 2 + 30, top + 100
    cw, ch = (w - 60) / cols, (h - 130) / rows
    MC = ["#9fd0ff", "#b5f0c9", "#ffd36b", "#ff9fd0", "#c79bff", "#ffb36b"]
    for i in range(12):
        r, c = divmod(i, cols)
        x0, y0 = gx0 + c * cw + 8, gy0 + r * ch + 8
        x1, y1 = x0 + cw - 16, y0 + ch - 16
        cell = blob(lib.rect_pts(x0, y0, x1, y0 + 26), MC[i % 6], .95)
        for p in range(5):
            for q in range(4):
                cell += blob(ellipse_pts(x0 + 20 + p * (x1 - x0 - 40) / 4, y0 + 50 + q * (y1 - y0 - 66) / 3, 5, 5, 6), "#c9c2b0", .9)
        o += shape(lib.rect_pts(x0, y0, x1, y1), "#ffffff", cell, w=3, seed=seed + 30 + i)
        u = ticks.get(i, 0.0)
        if u > 0:
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2 + 10
            o += shape(ellipse_pts(mx, my, (x1 - x0) * .4 * min(1, u * 1.5), (y1 - y0) * .36 * min(1, u * 1.5), 16), "#c7f04a", "", w=3,
                       seed=seed + 60 + i)
            o += PR.check_mark(mx, my, 1.1, clamp(u * 1.4 - .3), seed=seed + 80 + i)
    return o


def frame_s03(t):
    """«а был там три раза»: вставка — календарь года, на «три» в трёх клетках выскакивают галочки, сбоку «3»; кот снизу
    смотрит укоризненно."""
    a, b = T0("s03"), T1("s03")
    o = [rect(-1400, -1400, 2600, 2900, "#efe2c8")]
    for j in range(-3, 14):
        o.append(line([(j * 120, 0), (j * 120, 1920)], 3, "#e6d4b0", taper=0, wmin=1, seed=520 + j, op=.8))
    tt = [W(9) - .08, W(9) + .1, W(10) - .02]
    ticks = {i: clamp((t - t0) / .3) for i, t0 in zip((1, 6, 10), tt)}
    o.append(year_cal(420, 580, 700, 720, ticks, t, seed=900))
    o.append(fx.count_to(t, W(10) - .02, 3, 900, 900, 260))
    o.append(cat(920, 1290, .6, t, dict(look=(-.9, -.4), smile=0.0, squint=.6, tilt=12 * bump(t, W(10) + .1, .1, .6), perk=.3,
                                          cross=1.0, tail=18 * math.sin(t * 4))))
    o.append(fx.sweat(870, 1080, t, W(10) + .1, dur=1.0, k=.8))
    layout.prop("календарь года", (70, 580, 770, 1300))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .04 * u, 0, bg="#efe2c8", t=t)


# ───────────── «каждое утро сумка у двери» ─────────────
def frame_s04(t):
    """«Каждое утро сумка у двери»: прихожая утром, солнце в окошке; спортивная сумка у двери (вздрагивает на «сумка»), Дима
    бодро кивает и показывает на неё, кот сидит у сумки."""
    a, b = T0("s04"), T1("s04")
    P = PL.hall(t, tod="morning", v=0)
    o = [P["svg"]]
    dx_, dy_ = P["a"]["door"]
    jolt = bump(t, W(13), .04, .3)
    bx = dx_ - 130
    o.append(tf(duffel(0, 0, 1.0, seed=10), bx, FLR - 30 * jolt, .85))
    pr = probe(lambda: dstand(360, t, "proud82"))
    hx, hy = pr["head"]
    nod = .08 * math.sin(t * 10) * (1 if t > W(15) - .1 else .3)
    f = dreach(360, t, "proud82", n=(bx - 90, FLR - 360), head_add=nod)
    o.append(f["svg"])
    o.append(cat(bx + 280, FLR, .55, t, dict(look=(-.8, -.3), perk=1.0, smile=.6, tail=16 * math.sin(t * 4))))
    o.append(PR.speed_arcs(bx, FLR - 230, .9, jolt, t, seed=8, n=3, ang=-90))
    o.append(fx.sparks(bx, FLR - 200, t, W(15) - .05, dur=.8, k=.9, seed=4))
    o.append(P["fg"])
    layout.prop("сумка у двери", (bx - 165, FLR - 245, bx + 165, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 30 * u, 1030, .95 + .04 * u, 0, t=t)


# ───────────── улица у зала ─────────────
SFL = 1400.0                  # тротуар


def gym_front(x0, x1, top, t, door_x, open_u=0.0, glow=0.0, seed=0):
    """Фасад зала: стена, большое окно с силуэтами тренажёров, стеклянная дверь, вывеска с крупной гантелью (без букв)."""
    base = 1300.0
    o = shape(lib.rect_pts(x0, top, x1, base), "#5d6b8a", "".join(
        line([(x0, top + 80 + 70 * j), (x1, top + 80 + 70 * j)], 2, "#4f5c79", taper=0, wmin=1, seed=seed + 300 + j, op=.7)
        for j in range(int((base - top) / 70))), w=5, seed=seed)
    sx, sy = (x0 + x1) / 2, top + 120                               # вывеска
    o += shape(lib.rrect(sx - 230, sy - 90, sx + 230, sy + 90, 24), "#1d2448", PR.glow(sx, sy, 200, .5 * (1 + glow), "#ffb36b"),
               w=5, seed=seed + 1)
    o += dumbbell_icon(sx, sy, 1.55 + .15 * glow, -8, col=ORANGE, bar="#ffd36b", seed=seed + 10)
    wx0, wx1, wy0, wy1 = x0 + 40, door_x - 150, top + 270, base - 120   # окно
    if wx1 - wx0 > 120:
        win = rect(wx0, wy0, wx1, wy1, "#ffe6a8")
        win += PR.glow((wx0 + wx1) / 2, (wy0 + wy1) / 2, 260, .4, "#fff1b0")
        for q in range(2):
            mx = wx0 + 90 + q * 200
            if mx + 60 < wx1:
                win += line([(mx - 70, wy1 - 30), (mx + 70, wy1 - 30)], 14, "#3a3f49", taper=0, wmin=1, seed=seed + 40 + q)
                win += line([(mx + 60, wy1 - 30), (mx + 80, wy1 - 200)], 10, "#3a3f49", taper=0, wmin=1, seed=seed + 50 + q)
        win += line([(wx0, wy0 + 60), (wx1, wy0 + 60)], 3, "#ffffff", taper=0, wmin=1, seed=seed + 60, op=.6)
        o += shape(lib.rect_pts(wx0, wy0, wx1, wy1), "#ffe6a8", win, w=6, seed=seed + 2)
    dw = 120
    din = rect(door_x - dw, base - 420, door_x + dw, base, "#ffe6a8") + PR.glow(door_x, base - 200, 200, .4 + .5 * open_u, "#fff1b0")
    o += shape(lib.rect_pts(door_x - dw - 10, base - 430, door_x + dw + 10, base), "#2a2d36", "", w=5, seed=seed + 3)
    o += shape(lib.rect_pts(door_x - dw, base - 420, door_x + dw, base), "#ffe6a8", din, w=4, seed=seed + 4)
    lw = dw * (1 - .8 * open_u)
    o += shape(lib.rect_pts(door_x - dw, base - 420, door_x - dw + 2 * lw, base), "#bcd8e8",
               line([(door_x - dw + 20, base - 380), (door_x - dw + 60, base - 420)], 4, "#ffffff", seed=seed + 6), w=4, seed=seed + 5)
    o += line([(door_x - dw + 2 * lw - 24, base - 240), (door_x - dw + 2 * lw - 24, base - 170)], 8, "#9aa0aa", taper=0, wmin=1, seed=seed + 7)
    o += shape(lib.rect_pts(door_x - dw - 30, base - 8, door_x + dw + 30, base + 14), "#9aa0aa", "", w=3, seed=seed + 8)
    PL._dec("зал", (x0, top, x1, base))
    PL._dec("вывеска", (sx - 230, sy - 90, sx + 230, sy + 90))
    return o


def home_front(x0, x1, top, t, win_x, cat_svg="", seed=0):
    """Фасад дома: тёплая стена, окно с подоконником (кот — внутри окна), дверь, фонарик у двери."""
    base = 1300.0
    o = shape(lib.rect_pts(x0, top, x1, base), "#c98a6a", "".join(
        line([(x0 + 40 * (j % 2), top + 60 + 60 * j), (x1, top + 60 + 60 * j)], 2, "#b2775a", taper=0, wmin=1, seed=seed + 300 + j, op=.6)
        for j in range(int((base - top) / 60))), w=5, seed=seed)
    o += shape([(x0 - 40, top + 10, 1), ((x0 + x1) / 2, top - 160, 1), (x1 + 40, top + 10, 1)], "#7a4a3a", "", w=5, seed=seed + 1)
    wy0, wy1 = top + 160, top + 500
    inner = rect(win_x - 160, wy0, win_x + 160, wy1, "#ffe1a0") + PR.glow(win_x, (wy0 + wy1) / 2, 220, .5, "#fff1b0")
    inner += cat_svg
    o += shape(lib.rect_pts(win_x - 160, wy0, win_x + 160, wy1), "#ffe1a0", inner, w=6, seed=seed + 2)
    o += shape(lib.rect_pts(win_x - 190, wy1, win_x + 190, wy1 + 26), "#f7f1e3", "", w=4, seed=seed + 3)
    dx = x1 - 150
    o += shape(lib.rect_pts(dx - 90, base - 400, dx + 90, base), "#7a4a3a", shape(ellipse_pts(dx + 55, base - 200, 10, 10, 8), GOLD, "", w=2,
                                                                                   seed=seed + 5), w=5, seed=seed + 4)
    PL._dec("дом", (x0, top - 160, x1, base))
    return o


def street_base(t, tod="evening", v=1):
    o = [PL.street(t, tod=tod, v=v)["svg"]]
    return o


def frame_s05(t):
    """«а вечером ноги несут домой»: вечерняя улица; Дима идёт к залу с вывеской-гантелью, у двери зала ноги сами
    разворачивают его к дому (он клонится назад и оглядывается), кот в окне дома качает головой."""
    a, b = T0("s05"), T1("s05")
    o = street_base(t, "evening", 1)
    turn = W(19) - .15
    gx = 400.0
    o.append(gym_front(-30, 650, 110, t, gx, glow=.5 + .5 * math.sin(t * 6)))
    shake_ = 12 * math.sin(t * 7) * (1 if t > turn else .3)
    cat_in = cat(990, 960, .42, t, dict(look=(-.9, .1), smile=0.0, squint=.5, tilt=shake_, perk=.5, cross=1.0, tail=10 * math.sin(t * 3)))
    o.append(home_front(730, 1400, 470, t, 990, cat_svg=cat_in, seed=40))
    o.append(dusk(.7))
    x = 150 + 400 * (t - a) / max(.1, b - a)
    back = t > turn
    f = dwalk(x, t, (t * 1.9) % 1, "awkward" if back else "calm82", lean=-.12 if back else 0.0, head_add=-.1 if back else 0.0)
    o.append(f["svg"])
    hx, hy = f["head"]
    if back:
        o.append(PR.dash_arrow([(x + 160, SFL - 40), (x + 300, SFL - 70), (x + 440, SFL - 50)], u=clamp((t - turn) / .3), w=8, col=RED, seed=5))
        o.append(PR.speed_arcs(x - 140, SFL - 200, 1.0, 1.0, t, seed=6, n=3, ang=180))
        o.append(fx.question(hx - 120, hy - 160, t, turn, dur=1.2, k=1.0))
    layout.prop("зал с вывеской", (-30, 20, 650, 1300))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 20 * u, 960, .92, 0, t=t)


# ───────────── «знаешь, что так почти у всех?» ─────────────
def frame_s06(t):
    """«Знаешь, что так почти у всех?»: гостиная, Дима на диване с чипсами; кот на переднем плане поворачивается к зрителю,
    лапа вверх, на «всех» над ним «!»."""
    a, b = T0("s06"), T1("s06")
    o, sf = living(t, "evening")
    f, bag, card = couch_scene(t, "awkward", 0.0, munch=.5 + .5 * math.sin(t * 10))
    o.append(bag)
    o.append(f["svg"])
    o.append(card)
    o.append(sf["arm_r"])
    turn = ease_out(clamp((t - a) / .35))
    cx_, cy_ = 820, FLR + 40
    st = dict(look=(-.8 + .8 * turn, -.1), perk=1.0, smile=.7, tilt=-6 * turn, tail=18 * math.sin(t * 4))
    st.update(pose.paw(cx_, cy_, 1.0, (cx_ + 120, cy_ - 520 - 30 * math.sin(t * 6))))
    o.append(cat(cx_, cy_, 1.0, t, st))
    o.append(fx.exclaim(cx_ + 20, cy_ - 470, t, W(26) - .05, dur=1.0, k=1.3))
    layout.prop("кот", (cx_ - 160, cy_ - 400, cx_ + 240, cy_ + 10))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1100, 1.05 + .05 * u, 0, t=t)


# ───────────── лаборатория Беркли ─────────────
def lab_room(t, bars_u=1.0, drop=0.0):
    """Лаборатория: стена в плитку, окно, доска со столбиками (без букв и цифр), полка с колбами, растение."""
    o = [PL.wall("#e3edf2", "#b7c3c9", seed=820)]
    for j in range(-3, 14):
        o.append(line([(j * 110, 200), (j * 110, FLR)], 2, "#cad8df", taper=0, wmin=1, seed=830 + j, op=.7))
    o.append(PL.sky_window(-180, 900, 340, 460, "day", t, 1.0, "#8a9fb5", seed=5))
    bx0, by0, bx1, by1 = 430, 560, 1130, 1060
    inner = line([(bx0 + 50, by1 - 50), (bx1 - 40, by1 - 50)], 4, INKC, taper=0, wmin=1, seed=841)
    inner += line([(bx0 + 50, by1 - 50), (bx0 + 50, by0 + 40)], 4, INKC, taper=0, wmin=1, seed=842)
    hs = [.9, .55, .3, .18, .12, .1]
    for q, hh in enumerate(hs):
        u = clamp(bars_u * 6 - q)
        if u <= 0:
            continue
        x = bx0 + 100 + q * 95
        top = by1 - 50 - (by1 - by0 - 120) * hh * u
        inner += shape(lib.rect_pts(x, top, x + 64, by1 - 52), ("#4f7bb0" if q == 0 else "#e2453a"), "", w=3.4, seed=850 + q)
    if drop > 0:
        inner += PR.dash_path([(bx0 + 130, by0 + 80), (bx0 + 330, by0 + 260), (bx1 - 120, by1 - 140)], u=drop, w=7, col=RED, seed=860)
    o.append(shape(lib.rect_pts(bx0, by0, bx1, by1), "#fbfdff", inner, w=6, seed=840))
    o.append(shape(lib.rect_pts(bx0, by1, bx1, by1 + 20), "#9aa0aa", "", w=4, seed=844))
    o.append(shape(lib.rect_pts(-60, 560, 240, 580), "#9aa0aa", "", w=3.5, seed=870))
    for j, (col, h) in enumerate((("#8fd0ff", 90), ("#b5f0c9", 120), ("#ffd36b", 80), ("#ff9fd0", 110))):
        x = -30 + 70 * j
        o.append(shape([(x - 18, 560 - h, 1), (x + 18, 560 - h, 1), (x + 30, 560, 1), (x - 30, 560, 1)], "#fbfdff",
                       blob(lib.rect_pts(x - 26, 560 - h * .45, x + 26, 560), col, .9), w=3.5, seed=871 + j))
    o.append(PR.houseplant(1250, FLR, .9, t=t, seed=4))
    for lab, bx in (("доска", (bx0, by0, bx1, by1)), ("полка с колбами", (-60, 440, 240, 580)), ("растение", (1160, FLR - 320, 1340, FLR))):
        PL._dec(lab, bx)
    return o


def clipboard(x, y, k, rot=0.0, u=0.0):
    o = shape(lib.rrect(-60, -80, 60, 80, 8), "#a8774a", "", w=4, seed=9200)
    o += shape(lib.rect_pts(-48, -64, 48, 72), "#fbf8f1", "", w=3, seed=9201)
    o += shape(lib.rrect(-24, -92, 24, -70, 5), "#9aa0aa", "", w=3, seed=9202)
    for i in range(3):
        if u * 3 > i:
            o += PR.check_mark(-10, -36 + 34 * i, .5, clamp(u * 3 - i), seed=9210 + i)
    return tf(o, x, y, k, rot)


def sci_cat(x, y, k, t, st, write=0.0, ticks=0.0):
    o = cat(x, y, k, t, st)
    o += things.cat_glasses(x, y, k)
    o += clipboard(x + 130 * k, y - 120 * k, k * 1.3, rot=-10 + 4 * math.sin(t * 9) * write, u=ticks)
    return o


def sci(kind, x, k, t, expr="focus", n=None, f=None, flip=False):
    y = FLR - (people.LEG_LEN - 12) * k * people.HEIGHT["sci82" + kind] - 6
    if n is None and f is None:
        return people.scientist82(kind, x, y, k, "rest", t, expr, "stand", flip=flip)
    return pose.reach(lambda arms: people.scientist82(kind, x, y, k, "rest", t, expr, "stand", flip=flip, arms=arms), n=n, f=f)


def frame_s07(t):
    """«Экономисты из Беркли изучили»: лаборатория, экономистка слева показывает на доску, где растут столбики (первый
    высокий, дальше всё ниже), экономист справа с бородкой кивает; кот-учёный в очках с планшетом в центре."""
    a, b = T0("s07"), T1("s07")
    o = lab_room(t, bars_u=ramp(t, a, W(30) - a), drop=ramp(t, W(30), .5))
    f1 = sci("a", 300, .78, t, "talk", n=(560 + 20 * math.sin(t * 5), 760))
    o.append(f1["svg"])
    f2 = sci("c", 1200, .8, t, "focus", flip=True)
    o.append(f2["svg"])
    o.append(sci_cat(760, FLR, .75, t, dict(look=(.4, -.5), perk=1.0, smile=.5, tilt=-8 * bump(t, W(29), .05, .4),
                                            tail=14 * math.sin(t * 4)), write=1.0, ticks=ramp(t, W(30), .6)))
    o.append(fx.sparks(780, 640, t, W(29), dur=.8, k=1.0, seed=5))
    layout.prop("доска со столбиками", (430, 560, 1130, 1060))
    zin = ease_out(clamp((t - a + .1) / .4))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 720, 1040, .82 + .05 * zin + .03 * u, 0, t=t)


# ───────────── вход зала: турникет ─────────────
def gym_hall(t, run=0.0, web=0.0):
    """Зал: светлая стена, резиновый пол, окно, зеркало, стойка гантелей, беговая дорожка, растение, часы."""
    o = [rect(-1400, -1400, 2600, FLR, "#dfe6ee"), rect(-1400, FLR, 2600, 2900, "#5d6470")]
    for i in range(-10, 22):
        o.append(line([(i * 120, FLR), (i * 120 - 90, 2000)], 2, "#4c525c", taper=0, wmin=1, seed=500 + i, op=.8))
    o.append(rect(-1400, FLR - 30, 2600, FLR, "#b9c2cc"))
    o.append(PL.sky_window(-120, 1000, 420, 520, "evening", t, 1.0, "#4f7bb0", seed=11))
    o.append(shape(lib.rect_pts(560, 480, 1240, 1100), "#cfe3ee",
                   line([(620, 560), (720, 480)], 6, "#ffffff", seed=12) + line([(640, 660), (800, 520)], 4, "#ffffff", seed=13), w=5, seed=14))
    o.append(shape(lib.rect_pts(-560, FLR - 240, -180, FLR - 210), "#7a7f88", "", w=3, seed=20))
    for q in range(4):
        cx = -520 + 100 * q
        o.append(shape(ellipse_pts(cx, FLR - 260, 30, 30, 12), ("#2a2d36", "#e2453a", "#4f7bb0", "#2a2d36")[q], "", w=3, seed=21 + q))
    for xx in (-540, -200):
        o.append(shape(lib.rect_pts(xx, FLR - 210, xx + 20, FLR), "#7a7f88", "", w=3, seed=26))
    if web > 0:
        o.append(PR.cobweb(-560, FLR - 300, 1.3 * web, tremble=.3, t=t, ang=0, span=90, L=170, seed=3))
        o.append(PR.cobweb(1240, 480, 1.2 * web, tremble=.3, t=t, ang=90, span=90, L=170, seed=4))
    o.append(PR.houseplant(1380, FLR, .9, t=t, seed=3))
    ah, am = PR.clock_hm(7, 40)
    o.append(PR.clock(250, 470, 70, ah, am, seed=7))
    for lab, bx in (("стойка гантелей", (-560, FLR - 290, -180, FLR)), ("зеркало", (560, 480, 1240, 1100)),
                    ("растение", (1290, FLR - 300, 1470, FLR)), ("часы", (180, 400, 320, 540)), ("окно", (-330, 480, 90, 1000))):
        PL._dec(lab, bx)
    return o


def treadmill(x, t, run=1.0, fl=FLR):
    o = [blob(ellipse_pts(x, fl, 360, 20, 14), "#1a1d24", .3)]
    off = (t * 700 * run) % 90
    stripes = "".join(line([(x - 320 + q * 90 - off, fl - 84), (x - 320 + q * 90 - off, fl - 70)], 4, "#6b7280", taper=0, wmin=1, seed=41 + q)
                      for q in range(8) if x - 320 < x - 320 + q * 90 - off < x + 320)
    o.append(shape(lib.rrect(x - 340, fl - 90, x + 340, fl - 20, 30), "#3a3f49", "", w=5, seed=40))
    o.append(shape(lib.rrect(x - 330, fl - 100, x + 330, fl - 76, 12), "#2a2d36", stripes, w=4, seed=42))
    o.append(line([(x + 300, fl - 90), (x + 360, fl - 560)], 16, "#9aa0aa", taper=0, wmin=1, seed=43))
    o.append(line([(x + 360, fl - 560), (x + 140, fl - 560)], 14, "#9aa0aa", taper=0, wmin=1, seed=44))
    o.append(shape(lib.rrect(x + 280, fl - 640, x + 440, fl - 540, 14), "#4f7bb0",
                   shape(lib.rrect(x + 300, fl - 625, x + 420, fl - 575, 8), "#9fe3a8" if run > 0 else "#3a3f49", "", w=2, seed=46), w=4, seed=45))
    PL._dec("беговая дорожка", (x - 340, fl - 640, x + 440, fl))
    return "".join(o)


def turnstile(x, t, arm=0.0, green=0.0):
    """Турникет (низ по центру): тумба со считывателем, лампочка (красная → зелёная), вращающаяся планка."""
    y = FLR
    o = shape(lib.rrect(x - 70, y - 560, x + 70, y, 14), "#9aa0aa", blob(lib.rect_pts(x - 70, y - 560, x - 40, y), "#b9c2cc", .9), w=5, seed=1100)
    o += shape(lib.rrect(x - 100, y - 620, x + 100, y - 540, 16), "#3a3f49",
               shape(lib.rrect(x - 60, y - 604, x + 60, y - 560, 10), "#9fe3a8" if green > .5 else "#6b7280", "", w=3, seed=1102), w=4, seed=1101)
    o += shape(ellipse_pts(x + 72, y - 640, 16, 16, 10), "#7cc46a" if green > .5 else RED, "", w=3, seed=1103)
    if green > .5:
        o += PR.glow(x + 72, y - 640, 60, .7, "#b5f0c9")
    ang = math.radians(90 * arm)
    L = 280
    ex, ey = x - L * math.cos(ang), y - 380 + L * .35 * math.sin(ang)
    o += line([(x - 60, y - 380), (ex, ey)], 22, "#c9ccd2", taper=0, wmin=1, seed=1104)
    o += line([(x - 60, y - 380), (ex, ey)], 6, "#ffffff", taper=0, wmin=1, seed=1105, op=.6)
    PL._dec("турникет", (x - 340, y - 660, x + 100, y))
    return o


def visitor(who, x, k, t, expr, n=None, flip=False):
    y = FLR - (people.LEG_LEN - 12) * k * people.HEIGHT[who] - 6

    def mk(arms):
        kk = {}
        if arms:
            kk["arms"] = arms
        return people._fig82(who, x, y, k, "x82_rest", t, expr, "stand", flip, kk)
    if n is None:
        return mk(None)
    return pose.reach(mk, n=n)


def frame_s08(t):
    """«как ходят в спортзалы люди с абонементом»: вход зала, турникет; студентка прикладывает карту к считывателю, на
    «абонементом» лампочка зелёная и планка поворачивается; за ней мужчина с картой ждёт; кот-учёный ставит галочки."""
    a, b = T0("s08"), T1("s08")
    o = gym_hall(t)
    o.append(treadmill(980, t, 0.0))
    tx = 560.0
    tap = W(37) - .1
    green = 1.0 if t > tap else 0.0
    arm = ease_io(clamp((t - tap - .1) / .4))
    reader = (tx, FLR - 590)
    f1 = visitor("stud82", tx - 300 + 60 * arm, .76, t, "smile", n=(reader[0] - 40, reader[1] - 30 + 40 * arm))
    o.append(f1["svg"])
    cx, cy = f1["hold"]
    o.append(gym_card(cx + 20, cy - 10, .38, -30, seed=110))
    o.append(turnstile(tx, t, arm, green))
    f2 = visitor("elder82", tx - 640, .74, t, "focus")
    o.append(f2["svg"])
    h2 = f2["head"]
    o.append(gym_card(h2[0] + 120, h2[1] + 360, .32, 10, seed=120))
    o.append(sci_cat(900, FLR, .7, t, dict(look=(-.9, -.3), perk=1.0, smile=.4, tail=14 * math.sin(t * 4)), write=1.0,
                     ticks=ramp(t, W(32), 1.4)))
    if green:
        o.append(fx.sparks(reader[0] + 72, reader[1] - 50, t, tap, dur=.7, k=.8, seed=9))
    layout.prop("турникет и студентка", (tx - 520, FLR - 1000, tx + 110, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 420 + 80 * u, 1040, .86 + .03 * u, 0, t=t)


# ───────────── «ходили так редко»: пустой зал ─────────────
def frame_s09(t):
    """«Ходили так редко»: пустой зал, беговая дорожка стоит, на гантелях и в углу зеркала растёт паутина; кот-учёный
    зевает и роняет голову на планшет."""
    a, b = T0("s09"), T1("s09")
    web = ease_out(clamp((t - a + .1) / .7))
    o = gym_hall(t, web=web)
    o.append(treadmill(380, t, 0.0))
    o.append(PR.cobweb(380 + 360, FLR - 560, 1.0 * web, tremble=.4, t=t, ang=100, span=80, L=150, seed=7))
    yawn = bump(t, W(40) - .1, .25, .7)
    o.append(sci_cat(880, FLR, .9, t, dict(look=(-.4, .3), blink=.4 + .6 * yawn, tilt=-10 * yawn, perk=.2, smile=0.0, sy=1 + .05 * yawn,
                                           tail=6 * math.sin(t * 2)), write=0.0, ticks=1.0))
    o.append(fx.zzz(920, FLR - 420, t, W(40) - .05, k=.8))
    o.append(PR.dust_puff(160, FLR - 30, 1.0, u=clamp((t - a) / .9), seed=3))
    layout.prop("пустая беговая дорожка", (40, FLR - 640, 820, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 - 40 * u, 1060, .9 + .05 * u, 0, t=t)


# ───────────── весы ─────────────
def frame_s10(t):
    """«что разовые посещения вышли бы им дешевле»: вставка — весы; на левой чаше толстая пачка денег и карта зала
    (абонемент), на правой несколько монет (разовые визиты); на «разовые» левая чаша падает вниз, на «дешевле» монеты
    подпрыгивают и светятся."""
    a, b = T0("s10"), T1("s10")
    o = [rect(-1400, -1400, 2600, 2900, "#e8eef5"), PR.glow(540, 860, 760, .35, "#fff1c0")]
    for j in range(-3, 14):
        o.append(line([(j * 120, 0), (j * 120, 1920)], 3, "#dbe3ec", taper=0, wmin=1, seed=540 + j, op=.8))
    tilt = -16 * ease_out(clamp((t - W(42) + .05) / .45)) - 4 * bump(t, W(42) + .4, .05, .3)
    left = money_stack(-10, 0, .9, seed=200) + gym_card(10, -190, .42, -8, seed=210)
    hop = bump(t, W(47), .04, .3)
    right = "".join(coin(-40 + 40 * q, -30 - 24 * (q % 2) - 30 * hop, 1.1, 15 * q, seed=220 + q) for q in range(3))
    if t > W(47):
        right += PR.glow(0, -40, 90, .6 * (1 - ramp(t, W(47) + .4, .5)), "#ffe14a")
    o.append(PR.scales(540, 1240, 1.55, tilt=tilt, left=left, right=right, seed=3))
    o.append(fx.sparks(540 + 230 * 1.55, 1240 - 330 * 1.55 + 230 * 1.55 * math.sin(math.radians(tilt)) + 120, t, W(47), dur=.8, k=1.0, seed=7))
    layout.prop("весы", (540 - 330 * 1.55, 1240 - 420 * 1.55, 540 + 330 * 1.55, 1240))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .04 * u, 0, bg="#e8eef5", t=t)


# ───────────── «купить абонемент кажется началом» ─────────────
def frame_s11(t):
    """«Купить абонемент кажется началом»: стойка зала; администратор за стойкой протягивает карту, на «абонемент» Дима
    берёт её и гордо поднимает над головой, искры; кот на стойке."""
    a, b = T0("s11"), T1("s11")
    o = gym_hall(t)
    dsk_x, ty = 820.0, FLR - 330
    adm = visitor("mom82", 900, .72, t, "smile", flip=True)
    o.append(adm["svg"])
    o.append(PR.desk(dsk_x, ty, w=560, depth=90, leg_h=320, seed=31, col="wood"))
    o.append(shape(lib.rect_pts(dsk_x - 280, ty + 10, dsk_x + 280, FLR), "#4f7bb0", dumbbell_icon(dsk_x, ty + 170, .9, 0, col="#ffd36b",
                                                                                                   bar="#ffffff", seed=300), w=5, seed=301))
    PL._dec("стойка", (dsk_x - 280, ty - 90, dsk_x + 280, FLR))
    got = t > W(49) - .1
    pr = probe(lambda: dstand(330, t, "proud82"))
    hx, hy = pr["head"]
    up = ease_out(clamp((t - W(49) + .1) / .35))
    tgt = (hx + 170 + 120 * (1 - up), hy + 260 - 330 * up) if got else (dsk_x - 300, ty - 60)
    f = dreach(330, t, "proud82" if got else "calm82", n=tgt, head_add=.05 * math.sin(t * 4))
    o.append(f["svg"])
    cx, cy = f["hold"]
    o.append(gym_card(cx + 40, cy - 30, .5, -12, shine=ramp(t, W(49), .6), seed=130))
    o.append(cat(dsk_x + 150, ty - 8, .5, t, dict(look=(-.9, -.3), perk=1.0, smile=.8, tail=14 * math.sin(t * 4))))
    if got:
        o.append(fx.sparks(cx + 40, cy - 60, t, W(49), dur=1.2, k=1.2, seed=11))
    layout.prop("Дима с картой", camera.union([hero_box(), (cx - 60, cy - 110, cx + 140, cy + 40)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1030, .92 + .04 * u, 0, t=t)


# ───────────── «приводит только привычка»: тропинка следов ─────────────
def building(x, y, k, kind, t, seed=0, glow=0.0):
    """Значок-здание на карте (низ по центру): office — серый офис с окнами, gym — зал с гантелью, home — домик."""
    if kind == "home":
        return PR.house(x, y, k, warm=1.0, seed=seed)
    if kind == "office":
        inner = "".join(blob(lib.rect_pts(-110 + 60 * c, -320 + 70 * r, -70 + 60 * c, -280 + 70 * r), "#ffe6a8", .9)
                        for r in range(4) for c in range(4))
        o = shape(lib.rect_pts(-140, -360, 140, 0), "#8a95a8", inner, w=5, seed=seed)
        return tf(o, x, y, k)
    inner = PR.glow(0, -170, 160, .3 + .5 * glow, "#ffb36b")
    o = shape(lib.rect_pts(-170, -260, 170, 0), "#5d6b8a", inner, w=5, seed=seed)
    o += shape(lib.rrect(-150, -380, 150, -250, 20), "#1d2448", "", w=5, seed=seed + 1)
    o += dumbbell_icon(0, -315, .95, -8, col=ORANGE, bar="#ffd36b", seed=seed + 2)
    o += shape(lib.rect_pts(-50, -150, 50, 0), "#ffe6a8", "", w=4, seed=seed + 3)
    return tf(o, x, y, k)


def footprints(pts, u, k=1.0, seed=0):
    """Следы по ломаной pts: u 0…1 — доля проявленных отпечатков."""
    segs = []
    tot = 0.0
    for p, q in zip(pts, pts[1:]):
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        segs.append((p, q, d))
        tot += d
    n = int(tot / 70)
    o = ""
    for i in range(n):
        if i / n > u:
            break
        s = i * tot / n
        for p, q, d in segs:
            if s <= d:
                break
            s -= d
        x, y = p[0] + (q[0] - p[0]) * s / d, p[1] + (q[1] - p[1]) * s / d
        ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        side = 1 if i % 2 else -1
        nx, ny = -math.sin(math.radians(ang)) * 16 * side, math.cos(math.radians(ang)) * 16 * side
        o += tf(blob(ellipse_pts(0, 0, 20, 11, 10), "#3a2f2a", .85) + blob(ellipse_pts(26, 0, 9, 8, 8), "#3a2f2a", .85),
                x + nx, y + ny, k, ang)
    return o


def frame_s12(t):
    """«но в зал приводит только привычка»: вставка-карта на зелёном фоне — офис слева, зал справа, домик внизу; от офиса к залу
    проявляется тропинка следов, кот бежит по ней; на «привычка» зал вспыхивает."""
    a, b = T0("s12"), T1("s12")
    o = [rect(-1400, -1400, 2600, 2900, "#cfe7b8")]
    for j in range(8):
        o.append(blob(ellipse_pts(100 + 140 * j, 1200 - 60 * (j % 3), 60, 24, 10), "#b9d9a0", .8))
    road = [(250, 1300), (420, 1230), (520, 1080), (700, 1000), (820, 870)]
    o.append(line(road, 80, "#e9dcc0", taper=0, wmin=1, seed=601))
    o.append(building(250, 1300, 1.15, "office", t, seed=610))
    o.append(building(800, 880, 1.1, "gym", t, seed=620, glow=bump(t, W(57), .1, .8)))
    o.append(building(250, 820, .9, "home", t, seed=630))
    pu = clamp((t - a) / max(.1, W(57) - a))
    trail = [(400, 1250), (470, 1150), (560, 1060), (680, 1000), (760, 900)]
    o.append(footprints(trail, pu, 1.0, seed=640))
    seg = min(len(trail) - 2, int(pu * (len(trail) - 1)))
    lu = pu * (len(trail) - 1) - seg
    p, q = trail[seg], trail[seg + 1]
    cx_ = p[0] + (q[0] - p[0]) * lu
    cy_ = p[1] + (q[1] - p[1]) * lu
    o.append(cat(cx_, cy_ + 10, .5, t, dict(look=(.9, -.2), perk=1.0, smile=.8, walk=(t * 2.2) % 1, tail=16 * math.sin(t * 5))))
    o.append(fx.sparks(800, 560, t, W(57), dur=.9, k=1.2, seed=12))
    layout.prop("карта с тропинкой", (90, 460, 990, 1300))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .04 * u, 0, bg="#cfe7b8", t=t)


# ───────────── решение: офис ─────────────
def frame_s13(t):
    """«Поэтому теперь Дима ходит в зал»: офис вечером; на «Поэтому» над Димой лампочка-идея, он закрывает ноутбук, на «зал»
    поднимает спортивную сумку; кот на столе подпрыгивает."""
    a, b = T0("s13"), T1("s13")
    P = PL.study(t, tod="evening", v=0, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dkx, ty = A["desk"]
    lid = 1.0 - ease_io(clamp((t - W(60)) / .4))
    lx = dkx + 40
    o.append(PR.laptop(lx, ty - 10, .7, open_=max(.02, lid), screen="dark", t=t, seed=0))
    lift = ease_out(clamp((t - W(63) + .15) / .35))
    x = dkx - 380
    pr = probe(lambda: dstand(x, t, "wow82"))
    hx, hy = pr["head"]
    n_t = (lx - 120, ty - 200 * lid - 30)
    f_t = (x - 140, FLR - 400 - 260 * lift)
    f = dreach(x, t, "proud82" if t > W(61) else "wow82", n=n_t, f=f_t)
    o.append(f["svg"])
    bx, by = f["hold_f"]
    o.append(duffel(bx, by + 240 - 40 * lift + 30, .62, seed=20))
    o.append(fx.idea(hx + 20, hy - 250, t, W(58) - .05, dur=2.0, k=1.3))
    jump = bump(t, W(63), .1, .4)
    o.append(cat(dkx + 210, ty - 8 - 70 * jump, .5, t, dict(look=(-.9, -.3), perk=1.0, smile=1.0, legs=jump, tail=18 * math.sin(t * 5))))
    layout.prop("Дима с сумкой и ноутбук", camera.union([hero_box(), (lx - 170, ty - 260, lx + 170, ty)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1030, .95 + .04 * u, 0, t=t)


# ───────────── «сразу после работы, по пути домой» ─────────────
def frame_s14(t):
    """«сразу после работы, по пути домой»: вечерняя улица; слева офис, посередине зал с вывеской-гантелью, справа дом; Дима
    с сумкой выходит из офиса и шагает прямо к двери зала, на «домой» дверь открывается светом; кот идёт рядом."""
    a, b = T0("s14"), T1("s14")
    o = street_base(t, "evening", 2)
    o.append(shape(lib.rect_pts(-500, 380, 60, 1300), "#8a95a8", "".join(
        blob(lib.rect_pts(-460 + 110 * c, 440 + 120 * r, -390 + 110 * c, 510 + 120 * r), "#ffe6a8", .9) for r in range(6) for c in range(5)),
        w=5, seed=700))
    o.append(shape(lib.rect_pts(-120, 900, 40, 1300), "#2a2d36", "", w=4, seed=701))
    PL._dec("офис", (-500, 380, 60, 1300))
    gx = 760.0
    open_u = ease_out(clamp((t - W(68)) / .4))
    o.append(gym_front(380, 1160, 420, t, gx, open_u=open_u, glow=open_u))
    o.append(dusk(.6))
    x = 40 + (gx - 220 - 40) * ease_io(clamp((t - a) / (b - a)))
    pr = probe(lambda: dwalk(x, t, (t * 1.9) % 1, "proud82"))
    sh = (pr["head"][0] + 100, pr["head"][1] + 470)
    f = dwalk(x, t, (t * 1.9) % 1, "proud82", n=sh)
    o.append(f["svg"])
    hx_, hy_ = f["hold"] if "hold" in f else sh
    o.append(duffel(hx_, hy_ + 250, .55, seed=30))
    o.append(cat(x + 330, SFL, .5, t, dict(look=(.8, -.3), perk=1.0, smile=.9, walk=(t * 1.9) % 1, tail=16 * math.sin(t * 4))))
    o.append(fx.sparks(gx, 1000, t, W(69) - .05, dur=.8, k=1.0, seed=13))
    layout.prop("Дима идёт к залу", camera.union([hero_box(), (gx - 130, 880, gx + 130, 1300)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 380 + 160 * u, 960, .92, 0, t=t)


# ───────────── «в одни и те же дни» ─────────────
def week_cal(cx, top, w, h, marks, glow=0.0, seed=0):
    """Календарь недель: шапка, 7 столбцов (цветные полоски вместо названий дней), 4 строки; marks — {(r, c): u}; glow —
    выбранные столбцы светятся."""
    o = shape(lib.rrect(cx - w / 2, top, cx + w / 2, top + h, 20), "#fbf8f1", blob(lib.rect_pts(cx - w / 2, top, cx + w / 2, top + 60), "#6f9a5a", .95),
              w=5, seed=seed)
    cw = (w - 40) / 7
    rh = (h - 130) / 4
    x0, y0 = cx - w / 2 + 20, top + 110
    for c in range(7):
        col = "#4f7bb0" if c in (0, 2, 4) else "#c9c2b0"
        o += blob(lib.rect_pts(x0 + c * cw + 8, top + 76, x0 + (c + 1) * cw - 8, top + 96), col, .95)
        if c in (0, 2, 4) and glow > 0:
            o += blob(lib.rect_pts(x0 + c * cw + 4, y0 - 6, x0 + (c + 1) * cw - 4, y0 + 4 * rh), "#ffe14a", .35 * glow)
    for r in range(4):
        for c in range(7):
            xa, ya = x0 + c * cw + 6, y0 + r * rh + 6
            o += shape(lib.rect_pts(xa, ya, xa + cw - 12, ya + rh - 12), "#ffffff", "", w=2.6, seed=seed + 20 + r * 7 + c)
            u = marks.get((r, c), 0.0)
            if u > 0:
                o += PR.check_mark(xa + (cw - 12) / 2, ya + (rh - 12) / 2, .9, u, seed=seed + 60 + r * 7 + c)
    return o


def frame_s15(t):
    """«в одни и те же дни»: вставка — календарь недель; кот снизу лапой ставит отметки в одних и тех же трёх столбцах,
    строка за строкой; на «дни» эти столбцы светятся."""
    a, b = T0("s15"), T1("s15")
    o = [rect(-1400, -1400, 2600, 2900, "#f1e3c6")]
    for j in range(-3, 12):
        o.append(line([(j * 140, 0), (j * 140 - 400, 1920)], 2, "#e6d2ad", taper=0, wmin=1, seed=560 + j, op=.8))
    cells = [(r, c) for r in range(4) for c in (0, 2, 4)]
    span = W(75) - a - .05
    marks = {}
    for i, rc in enumerate(cells):
        t0 = a + .02 + span * i / len(cells)
        marks[rc] = clamp((t - t0) / .15)
    CX, TOP, WW, HH = 430.0, 600.0, 740.0, 640.0
    o.append(week_cal(CX, TOP, WW, HH, marks, glow=ramp(t, W(75) - .05, .3), seed=950))
    n_done = sum(1 for v in marks.values() if v > 0)
    r, c = cells[min(len(cells) - 1, max(0, n_done - 1))]
    cw, rh = (WW - 40) / 7, (HH - 130) / 4
    px = CX - WW / 2 + 20 + c * cw + cw / 2
    py = TOP + 110 + r * rh + rh / 2
    cx_, cy_ = 930.0, 1300.0
    st = dict(look=(-.9, -.6), perk=1.0, smile=.9, tail=16 * math.sin(t * 5))
    st.update(pose.paw(cx_, cy_, .75, (px + 30, py + 20)))
    o.append(cat(cx_, cy_, .75, t, st))
    o.append(fx.sparks(CX, TOP + HH / 2, t, W(75) - .05, dur=.8, k=1.2, seed=14))
    layout.prop("календарь недель", (CX - WW / 2, TOP, CX + WW / 2, TOP + HH))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .04 * u, 0, bg="#f1e3c6", t=t)


# ───────────── итог: «третий месяц без пропусков» ─────────────
def frame_s16(t):
    """«Третий месяц без пропусков»: зал, Дима бодро поднимает гантели обеими руками, на «пропусков» искры; рядом работающая
    дорожка; кот на скамье машет лапой."""
    a, b = T0("s16"), T1("s16")
    o = gym_hall(t)
    o.append(treadmill(1000, t, 1.0))
    x = 430.0
    pr = probe(lambda: dstand(x, t, "proud82"))
    hx, hy = pr["head"]
    cyc = .5 + .5 * math.sin((t - a) * 2 * math.pi * 1.3)
    n_t = (hx + 190, hy + 330 - 300 * cyc)
    f_t = (hx - 150, hy + 330 - 300 * (1 - cyc))
    f = dreach(x, t, "laugh82", n=n_t, f=f_t, head_add=.04 * math.sin(t * 6))
    o.append(f["svg"])
    for p, s in ((f["hold"], 1), (f["hold_f"], -1)):
        o.append(dumbbell_icon(p[0], p[1], .7, 80 * s, col=RED if s > 0 else "#4f7bb0", seed=400 + (s > 0)))
    o.append(fx.sweat(hx + 90, hy - 40, t, a + .2, dur=1.0, k=.8))
    o.append(fx.sparks(hx, hy - 200, t, W(79), dur=1.0, k=1.3, seed=15))
    o.append(PR.bench(800, FLR, .8, seed=2))
    o.append(cat(800, FLR - 200, .5, t, dict(look=(-.9, -.4), perk=1.0, smile=1.0, paw=.6 + .3 * math.sin(t * 10), tail=18 * math.sin(t * 5))))
    layout.prop("Дима с гантелями", camera.union([hero_box(), (hx - 260, hy - 60, hx + 320, hy + 400)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1030, .92 + .05 * u, 0, t=t)


# ───────────── «кот встречает и нюхает кроссовки» ─────────────
def smell(x, y, k, t, u, seed=0):
    """Волны запаха: три зелёные волнистые линии вверх."""
    if u <= 0:
        return ""
    o = ""
    for j in range(3):
        ph = (t * 1.5 + j * .33) % 1.0
        xx = x - 50 + 50 * j
        pts = [(xx + 18 * math.sin(q * 1.4 + t * 6 + j), y - 30 * q - 60 * ph) for q in range(7)]
        o += line(pts, 8, "#7aa84a", taper=.4, wmin=.3, seed=seed + j, op=u * (1 - ph))
    return o


def frame_s17(t):
    """«а кот встречает его и нюхает кроссовки»: прихожая вечером, дверь открыта; Дима вернулся с сумкой через плечо и
    смеётся; кот подходит и нюхает его кроссовок, вьются волны запаха, на «нюхает» кот отшатывается и морщится, «!»."""
    a, b = T0("s17"), T1("s17")
    P = PL.hall(t, tod="evening", v=1, ajar=.6)
    o = [P["svg"], rect(-1400, -1400, 2600, 2900, "#2a2f5c", .18), PR.glow(540, 500, 500, .3, "#ffd58a")]
    x = 420.0
    pr = probe(lambda: dstand(x, t, "laugh82"))
    hx, hy = pr["head"]
    f = dreach(x, t, "laugh82" if t > W(85) else "calm_smile", f=(hx - 160, hy + 420), head_add=.06 * math.sin(t * 7))
    o.append(duffel(f["hold_f"][0], f["hold_f"][1] + 250, .6, seed=40))
    o.append(f["svg"])
    recoil = ease_out(clamp((t - W(85) - .1) / .25))
    walk_in = ease_out(clamp((t - a) / .6))
    cx_ = x + 520 - 290 * walk_in + 110 * recoil
    st = dict(look=(-1.0, .6 - .9 * recoil), perk=1.0 - .6 * recoil, smile=.0, squint=.2 + .7 * recoil, tilt=14 - 30 * recoil,
              tail=20 * math.sin(t * 6), sy=1 - .08 * recoil, legs=.6 * bump(t, W(85) + .1, .1, .3))
    if walk_in < 1:
        st["walk"] = (t * 2) % 1
    o.append(cat(cx_, FLR, .62, t, st))
    o.append(smell(x + 150, FLR - 70, 1.0, t, ramp(t, W(82), .3), seed=900))
    o.append(fx.exclaim(cx_ - 20, FLR - 360, t, W(86) - .05, dur=1.0, k=1.0))
    o.append(fx.sweat(cx_ - 90, FLR - 250, t, W(86), dur=1.0, k=.8))
    layout.prop("Дима и кот у кроссовок", camera.union([hero_box(), (cx_ - 130, FLR - 300, cx_ + 160, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1030, .95 + .05 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если ты тоже платишь за то, куда не ходишь»: гостиная днём, Дима стоит с картой зала и пожимает плечами с улыбкой;
    кот на диване поворачивается к зрителю и машет лапой, сердечко."""
    a, b = T0("s19"), T1("s19")
    o, sf = living(t, "day", v=1)
    o.append(sf["arm_r"])
    x = 640.0
    pr = probe(lambda: dstand(x, t, "calm_smile"))
    hx, hy = pr["head"]
    jolt = bump(t, W(97), .04, .25)
    f = dreach(x, t, "calm_smile", n=(hx + 200, hy + 230 - 30 * jolt), head_add=.05 * math.sin(t * 4))
    o.append(f["svg"])
    cx, cy = f["hold"]
    o.append(gym_card(cx + 60, cy - 40, .55, -14 + 8 * jolt, shine=ramp(t, W(92), .6), seed=140))
    wave = ease_out(ramp(t, W(90) - .2, .3)) * (.7 + .3 * math.sin(t * 12))
    o.append(cat(SOFA_X - 40, SEAT + 6, .62, t, dict(look=(.0, -.1), smile=1.0, squint=0, perk=1.0, paw=.8 * wave, tilt=8 * math.sin(t * 6))))
    o.append(fx.heart(SOFA_X - 40, SEAT - 300, t, W(92) - .1, dur=1.2, k=.7))
    layout.prop("Дима с картой и кот", camera.union([hero_box(), (SOFA_X - 180, SEAT - 260, SOFA_X + 120, SEAT + 10)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 1030, .95 + .04 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
