"""Рилс 211 «ПРИШЁЛ И ЗАБЫЛ ЗАЧЕМ» (вид М): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: комната Димы (спальня кита, справа открытый проём на кухню), кухня (слева проём в комнату, кот сидит на столе),
прихожая (дверь, на которую показывает кот), лаборатория Нотр-Дам (коридор кита без таблички, проём, кот-учёный в очках).
Ножницы — главный предмет: в облачке мысли, в пузыре-воспоминании, в книге-главе, в пузыре речи, в руке. Числа — только
из речи («3»); печатных надписей на рисунках нет."""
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
DK = .78                      # Дима в полный рост
RED = "#e2453a"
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


def hipy(k=DK, who="dima"):
    return FLR - (people.LEG_LEN - 12) * k * people.HEIGHT.get(who, 1.0) - 6


def dstand(x, t, expr="calm82", pose_="d82_rest", k=DK, fl=FLR, **kw):
    return stand(x, t, expr, pose_, k=k, fl=fl, **kw)


def dwalk(x, t, phase, expr="calm82", k=DK, flip=False):
    return people.dima82_walk(x, hipy(k), k, phase, t=t, expr=expr, mug=False, flip=flip)


def dreach(x, t, expr, n=None, f=None, pose_="d82_rest", k=DK, **kw):
    return pose.reach(lambda arms: dstand(x, t, expr, pose_, k=k, arms=arms, **kw), n=n, f=f)


def scis(x, y, k=1.0, rot=0.0, snip=0.0, seed=0):
    """Ножницы: (x, y) — середина (между кольцами и концом лезвий)."""
    return PR.scissors(x - 56 * k * math.cos(math.radians(rot)), y - 56 * k * math.sin(math.radians(rot)), k, snip_u=snip, rot=rot, seed=seed)


def scis_in_hand(hold, k, rot, snip=0.0):
    """Ножницы в ладони: кольца в точке hold, лезвия по направлению rot."""
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return PR.scissors(hold[0] + 70 * k * c, hold[1] + 70 * k * s_, k, snip_u=snip, rot=rot, seed=3)


def qmark(x, y, k, t, t0, wob=True):
    u = clamp((t - t0) / .35)
    if u <= 0:
        return ""
    s = popu(t, t0, .3)
    rot = 8 * math.sin(t * 7) if wob else 0
    return tf(PR.question_mark(0, 0, 1.0, u=u, col=RED, w=14), x, y, k * max(.05, s), rot)


def doorway(x, other="#e6efe4", floor2="#c6a77c", leaf_side=1, leaf="#c99a6b", seed=0, glow=.0):
    """Открытый дверной проём (ширина ±236, высота 960): за ним другая комната (стена other, пол floor2), створка открыта
    к зрителю сбоку leaf_side."""
    y = FLR
    o = shape([(x - 236, y, 1), (x - 236, y - 960, 1), (x + 236, y - 960, 1), (x + 236, y, 1)], "#eee6d6", "", w=4.4, seed=900 + seed)
    inner = rect(x - 206, y - 936, x + 206, y - 150, other)
    inner += rect(x - 206, y - 150, x + 206, y, floor2)
    inner += line([(x - 206, y - 150), (x + 206, y - 150)], 3, lib.mul(other, (.8, .8, .8)), taper=0, wmin=1, seed=901 + seed)
    for j in range(3):
        inner += line([(x - 206, y - 110 + 40 * j), (x + 206, y - 110 + 40 * j)], 2, lib.mul(floor2, (.85, .85, .85)), taper=0, wmin=1,
                      seed=905 + seed + j, op=.7)
    inner += blob(lib.rect_pts(x - 140, y - 760, x - 20, y - 560), lib.mul(other, (.86, .86, .86)), .9)       # картина за дверью
    if glow > 0:
        inner += PR.glow(x, y - 500, 300, .35 * glow, "#fff1b0")
    o += shape([(x - 206, y, 1), (x - 206, y - 936, 1), (x + 206, y - 936, 1), (x + 206, y, 1)], other, inner, w=4.0, seed=902 + seed)
    o += shape(lib.rect_pts(x - 236, y - 8, x + 236, y + 10), "#b08a5c", "", w=3, seed=903 + seed)               # порог
    hx = x + leaf_side * 236
    lw = 150
    o += shape([(hx, y - 958, 1), (hx + leaf_side * lw, y - 1000, 1), (hx + leaf_side * lw, y + 36, 1), (hx, y + 2, 1)], leaf,
               blob([(hx + leaf_side * 20, y - 900), (hx + leaf_side * (lw - 20), y - 930), (hx + leaf_side * (lw - 20), y - 560),
                     (hx + leaf_side * 20, y - 540)], lib.mul(leaf, (1.06, 1.04, 1.02)), .9), w=4.4, seed=904 + seed)
    o += shape(ellipse_pts(hx + leaf_side * (lw - 26), y - 470, 12, 18, 10), "#9aa0aa", "", w=3, seed=906 + seed)
    PL._dec("дверной проём", (x - 236, y - 960, x + 236, y))
    return o


# ───────────── места ─────────────
ROOM_DOOR = 1300.0            # проём из комнаты на кухню (справа)
KIT_DOOR = -150.0             # проём из кухни в комнату (слева)
KIT_TOP = FLR - 330           # крышка кухонного стола
CAT_T = (600.0, KIT_TOP)      # кот сидит на столе


def room(t, tod="day"):
    """Комната Димы: спальня кита (кровать, окно, тумба, картина, полка, ковёр), справа открытый проём на кухню."""
    P = PL.bedroom(t, tod=tod, v=0, door=False)
    o = [P["svg"], doorway(ROOM_DOOR, other="#e3e7f1", floor2="#d2bd98", leaf_side=-1, seed=1), P["fg"]]
    return o, P


def kitchen(t, tod="day"):
    """Кухня: кухня кита (окно на улицу, стол с чайником и кружкой, часы, полка, табурет), слева проём в комнату."""
    P = PL.kitchen(t, tod=tod, v=1)
    o = [P["svg"], doorway(KIT_DOOR, other="#efe2c8", floor2="#cdb48c", leaf_side=-1, seed=2)]
    return o, P


def table_cat(t, st=None, k=.6, x=None):
    s = dict(look=(-.9, -.1), smile=.5, squint=.25, perk=.8, tail=14 * math.sin(t * 3))
    s.update(st or {})
    return cat(CAT_T[0] if x is None else x, CAT_T[1], k, t, s)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Кухня: Дима крупно в дверном проёме, палец вверх «я же за чем-то шёл», рядом большой красный «?»; кот на столе
    ухмыляется."""
    o, P = kitchen(t, "day")
    x = KIT_DOOR - 70 * (1 - ease_out(clamp((t + .35) / .55)))            # Дима ещё входит на кадре 0
    tap = .5 + .5 * math.sin(t * 9)
    f = people.dima82_temple(x, hipy(), DK, tap=tap, t=t, expr="puzzled82", feet="stand", head_add=.05 * math.sin(t * 5))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(tf(PR.question_mark(0, 0, 1.0, u=1.0, col=RED, w=14), hx + 240, hy + 10, 2.0 + .15 * math.sin(t * 8), 10 * math.sin(t * 6)))
    o.append(table_cat(t, dict(look=(-1.0, -.2), smile=.9, squint=.45, tilt=-8 + 4 * math.sin(t * 4), tail=20 * math.sin(t * 5))))
    if mark:
        layout.prop("Дима в проёме с «?»", camera.union([hero_box(), (hx + 130, hy - 110, hx + 330, hy + 100)]))
    return "".join(o)


HOOK_CAM = (185, 880, .88)


def frame_s01(t):
    """ХУК: Дима в дверях кухни, палец у виска, «?», кот на столе ухмыляется."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s19(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s19")
    return loop_view(hook_body(tt, mark=False), t, T0("s19"), T1("s19"), HIT, *HOOK_CAM)


# ───────────── «за ножницами»: из комнаты ─────────────
def frame_s02(t):
    """«за ножницами»: комната, Дима быстро шагает вправо к проёму, над головой облачко мысли с ножницами (выскакивает на
    «ножницами»)."""
    a, b = T0("s02"), T1("s02")
    o, P = room(t, "day")
    x = 820 + 260 * (t - a) / max(.1, b - a)
    f = dwalk(x, t, (t * 1.9) % 1, "sure82")
    o.append(f["svg"])
    hx, hy = f["head"]
    u = popu(t, W(5) - .25, .3) if t < W(5) - .25 + .3 else 1.0
    u = max(u, .0)
    o.append(PR.thought_cloud(hx - 330, hy + 10, 1.0, 330, 220, u, seed=3, inner=scis(0, 0, .9, -15, .5 + .5 * math.sin(t * 14))))
    layout.prop("Дима и облачко с ножницами", camera.union([hero_box(), (hx - 210, hy - 380, hx + 130, hy - 150)]))
    u2 = ease_io(ramp(t, a, b - a))
    return view("".join(o), 960 + 90 * u2, 1030, .9, 0, t=t)


# ───────────── «пришёл и стоит, не помнит зачем» ─────────────
def frame_s03(t):
    """«а пришёл и стоит, не помнит зачем»: кухня, Дима переступает порог с облачком; на «пришёл» облачко лопается (клочья,
    вспышка), Дима застывает, на «помнит» выскакивает большой «?»; кот на столе ухмыляется."""
    a, b = T0("s03"), T1("s03")
    o, P = kitchen(t, "day")
    stop = W(7) + .1
    if t < stop:
        x = KIT_DOOR - 160 + 220 * ease_out(clamp((t - a + .2) / (stop - a + .2)))
        f = dwalk(x, t, (t * 1.9) % 1, "sure82")
    else:
        x = KIT_DOOR + 60
        f = dstand(x, t, "puzzled82" if t > W(10) else "surprise", "d82_shrug" if t > W(11) else "d82_rest", head_add=.05 * math.sin(t * 4))
    o.append(f["svg"])
    hx, hy = f["head"]
    pop_ = clamp((t - W(7)) / .25)
    if pop_ < 1:
        cl = PR.thought_cloud(hx + 270, hy + 20, 1.0 + .25 * pop_, 330, 220, 1.0, seed=3, inner=scis(0, 0, .9, -15))
        o.append(f'<g opacity="{1 - pop_:.3f}">{cl}</g>')
    if t >= W(7):
        o.append(PR.puff_cloud(hx + 270, hy + 20, 1.4, u=clamp((t - W(7)) / .45), seed=4))
        o.append(PR.speed_arcs(hx + 270, hy + 20, 1.2, 1 - clamp((t - W(7) - .3) / .4), t, seed=5, n=5, ang=0))
    o.append(qmark(hx + 230, hy - 20, 1.7, t, W(11) - .05))
    o.append(table_cat(t, dict(look=(-1.0, -.1), smile=1.0, squint=.5, tilt=10 * bump(t, W(11), .1, .6))))
    layout.prop("Дима с «?»", camera.union([hero_box(), (hx + 140, hy - 140, hx + 330, hy + 100)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 250, 1000, .9 + .06 * u, 0, t=t)


# ───────────── «вернулся в комнату» ─────────────
def frame_s04(t):
    """«Вернулся в комнату»: комната, Дима влево переступает порог обратно из проёма, озадаченный."""
    a, b = T0("s04"), T1("s04")
    o, P = room(t, "day")
    x = ROOM_DOOR + 40 - 300 * ease_out(clamp((t - a) / (b - a)))
    f = dwalk(x, t, (t * 1.8) % 1, "puzzled82", flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(PR.speed_arcs(hx + 200, hy + 300, 1.0, 1.0, t, seed=6, n=3, ang=0))
    layout.prop("Дима в проёме", camera.union([hero_box(), (ROOM_DOOR - 236, FLR - 960, ROOM_DOOR + 236, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 1170 - 60 * u, 1010, .9 + .04 * u, 0, t=t)


# ───────────── «сразу вспомнил: ножницы!» ─────────────
def frame_s05(t):
    """«и сразу вспомнил: ножницы!»: комната, Дима стучит пальцем у виска, на «вспомнил» над головой загорается лампочка, на
    «ножницы» рядом выскакивают большие ножницы в пузыре-воспоминании, Дима ахает."""
    a, b = T0("s05"), T1("s05")
    o, P = room(t, "day")
    x = 1010
    if t < W(19) - .05:
        f = people.dima82_temple(x, hipy(), DK, tap=.5 + .5 * math.sin(t * 10), t=t, expr="squint82", feet="stand", flip=True)
    else:
        f = dstand(x, t, "wow82", "d82_one", flip=True, head_add=-.06)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.idea(hx + 10, hy - 250, t, W(18) - .05, dur=3.0, k=1.3))
    u = popu(t, W(19) - .05, .3)
    if u > 0:
        o.append(PR.memory_bubble(hx - 330, hy + 20, 330, 270, u, seed=4, inner=scis(0, 0, 1.15 * min(1, u), -25, .5 + .5 * math.sin(t * 12)),
                                  head=(hx - 60, hy), thread=u, warm=1.0))
        o.append(fx.sparks(hx - 330, hy + 20, t, W(19), dur=.9, k=1.0, seed=7))
    layout.prop("Дима и ножницы", camera.union([hero_box(), (hx - 500, hy - 120, hx + 80, hy + 160)]))
    u2 = ease_io(ramp(t, a, b - a))
    return view("".join(o), 860, 1010, .92 + .07 * u2, 0, t=t)


# ───────────── «по три раза в день» ─────────────
SKIES = (("#f6d9b4", "#f2c86b", "#efe2c8"), ("#bfe3f5", "#fff3b0", "#e6efe4"), ("#5a6aa8", "#ffd58a", "#d9cfe6"))


def mini_trip(cx, top, w, h, i, t, t0):
    """Окошко-вставка: своё небо (утро/день/вечер) в окне, проём, Дима в проёме с «?»."""
    sky, sun, wcol = SKIES[i]
    u = popu(t, t0, .3)
    if u <= 0:
        return ""
    x0, y0 = cx - w / 2, top
    inner = rect(x0, y0, x0 + w, y0 + h, wcol)
    inner += rect(x0, y0 + h * .82, x0 + w, y0 + h, "#cdb48c")
    wx, wy, ww, wh = cx - w * .32, y0 + h * .12, w * .3, h * .2
    inner += rect(wx - ww / 2, wy, wx + ww / 2, wy + wh, sky)
    inner += f'<circle cx="{wx + ww * .15:.1f}" cy="{wy + wh * (.75 if i == 0 else .35 if i == 1 else .8):.1f}" r="{ww * .16:.1f}" fill="{sun}"/>'
    inner += f'<rect x="{wx - ww / 2:.1f}" y="{wy:.1f}" width="{ww:.1f}" height="{wh:.1f}" fill="none" stroke="#f7f1e3" stroke-width="8"/>'
    dx_, dw, dh = cx + w * .12, w * .5, h * .62
    inner += shape(lib.rect_pts(dx_ - dw / 2, y0 + h * .82 - dh, dx_ + dw / 2, y0 + h * .82), "#eee6d6",
                   rect(dx_ - dw / 2 + 12, y0 + h * .82 - dh + 12, dx_ + dw / 2 - 12, y0 + h * .82, "#47506e"), w=4, seed=40 + i)
    if i == 2:
        inner += rect(x0, y0, x0 + w, y0 + h, "#2a2f5c", .3)
    f = dstand(0, t, "puzzled82", "d82_shrug" if i == 1 else "d82_rest", k=1.0, head_add=.06 * math.sin(t * 6 + i))
    sc = (h * .7) / 1360
    fig = tf(f["svg"], dx_ - 30, y0 + h * .82 - FLR * sc + 4, sc)
    del layout.REG["world"][-1:]
    cid = lib.clip_rect(x0, y0, w, h, 18)
    body = f'<g clip-path="url(#{cid})">{inner}{fig}</g>'
    body += f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="18" fill="none" stroke="{INKC}" stroke-width="8"/>'
    body += qmark(dx_ + w * .28, y0 + h * .22, 1.0, t, t0 + .15)
    s_ = .6 + .4 * min(1.0, u)
    return tf(body, cx * (1 - s_), (top + h / 2) * (1 - s_), s_)


def frame_s06(t):
    """«И так по три раза в день»: вставка — три окошка в ряд (утро, день, вечер), каждое выскакивает на своём слове, в каждом
    Дима в проёме с «?»; на «три» над ними выскакивает «3»."""
    a, b = T0("s06"), T1("s06")
    o = [rect(-1400, -1400, 3900, 4900, "#f1e3c6")]
    for j in range(-3, 12):
        o.append(line([(j * 140, 0), (j * 140 - 400, 1920)], 2, "#e6d2ad", taper=0, wmin=1, seed=500 + j, op=.8))
    times = [a + .02, W(23) - .05, W(26) - .1]
    w, h = 330.0, 760.0
    for i in range(3):
        o.append(mini_trip(190 + 350 * i, 540, w, h, i, t, times[i]))
    o.append(fx.count_to(t, W(23) - .05, 3, 540, 470, 260, fill="#FFD23F"))
    layout.prop("три окошка", (20, 540, 1060, 540 + h))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .04 * u, 0, bg="#f1e3c6", t=t)


# ───────────── «виновата дверь» ─────────────
def hall(t, ajar=0.0):
    return PL.hall(t, tod="day", v=0, ajar=ajar)


def frame_s07(t):
    """«Знаешь, что тут виновата дверь?»: прихожая, кот на полу у двери тянет лапу к ней, Дима рядом озадачен; на «дверь»
    дверь вздрагивает, «!» над ней."""
    a, b = T0("s07"), T1("s07")
    P = hall(t)
    o = [P["svg"]]
    dx_, dy_ = P["a"]["door"]
    jolt = bump(t, W(31), .04, .3)
    f = dstand(330, t, "puzzled82" if t < W(31) else "surprise", "d82_rest", head_add=.05)
    o.append(f["svg"])
    cx_, cy_ = 560, FLR
    st = dict(look=(.8, -.4), perk=1.0, smile=.7, tilt=-6, tail=18 * math.sin(t * 4))
    reach_u = ease_out(clamp((t - a) / .35))
    st.update(pose.paw(cx_, cy_, .75, (cx_ + 120 + 60 * reach_u, cy_ - 330 - 40 * reach_u)))
    o.append(cat(cx_, cy_, .75, t, st))
    o.append(PR.speed_arcs(dx_ - 260, dy_ - 520, 1.0, jolt, t, seed=8, n=3, ang=180))
    o.append(fx.exclaim(dx_, dy_ - 1060, t, W(31) - .05, dur=1.0, k=1.3))
    layout.prop("дверь", (dx_ - 236, dy_ - 960, dx_ + 236, dy_))
    u = ease_io(ramp(t, a, b - a))
    jx = 6 * jolt * math.sin(t * 60)
    return view("".join(o), 560 + jx, 1010, .9 + .05 * u, 0, t=t)


# ───────────── книга-глава ─────────────
def book(x, y, k, t, flip=0.0, right_inner="", left_inner="", back_inner="", new_inner=""):
    """Раскрытая книга, центр корешка (x, y): страницы 230×300. flip 0…1 — правая страница переворачивается налево (на её
    обороте back_inner), под ней — новая страница new_inner."""
    W_, H_ = 230.0, 300.0
    o = shape([(-W_ - 14, -H_ / 2 - 6), (0, -H_ / 2 + 8, 1), (W_ + 14, -H_ / 2 - 6), (W_ + 14, H_ / 2 + 14), (0, H_ / 2 + 22, 1),
               (-W_ - 14, H_ / 2 + 14)], "#c0504d", "", w=4.4, seed=1700)
    o += shape([(0, -H_ / 2 + 4, 1), (-W_, -H_ / 2 - 6), (-W_, H_ / 2), (0, H_ / 2 + 10, 1)], "#fbf8f1", left_inner, w=3.6, seed=1701)
    o += shape([(0, -H_ / 2 + 4, 1), (W_, -H_ / 2 - 6), (W_, H_ / 2), (0, H_ / 2 + 10, 1)], "#fbf8f1", new_inner if flip > 0 else right_inner,
               w=3.6, seed=1702)
    if 0 < flip < 1:
        c = math.cos(math.pi * flip)
        inner = right_inner if c > 0 else back_inner
        pg = shape([(0, -H_ / 2 + 4, 1), (W_, -H_ / 2 - 6), (W_, H_ / 2), (0, H_ / 2 + 10, 1)], "#ffffff", inner, w=3.6, seed=1703)
        lift = 30 * math.sin(math.pi * flip)
        o += f'<g transform="translate(0 {-lift:.1f}) scale({c:.4f} 1)">{pg}</g>'
    elif flip >= 1:
        o += shape([(0, -H_ / 2 + 4, 1), (-W_, -H_ / 2 - 6), (-W_, H_ / 2), (0, H_ / 2 + 10, 1)], "#fbf8f1", back_inner, w=3.6, seed=1704)
    return tf(o, x, y, k)


def page_lines(side=1, n=6, seed=0):
    o = ""
    for j in range(n):
        x0, x1 = side * 30, side * (190 - 30 * (j % 3 == 2))
        o += line([(x0, -100 + 40 * j), (x1, -100 + 40 * j)], 4, "#c9c2b0", taper=0, wmin=1, seed=1720 + seed + j)
    return o


def frame_s08(t):
    """«Когда проходишь через дверь»: прихожая, дверь распахнута проёмом; Дима шагает вправо через проём, над головой парит
    раскрытая книга, на правой странице нарисованы ножницы."""
    a, b = T0("s08"), T1("s08")
    P = hall(t)
    o = [P["svg"]]
    dx_ = P["a"]["door"][0]
    o.append(doorway(dx_, other="#f3dcc0", floor2="#c6a77c", leaf_side=1, seed=3))
    x = dx_ - 330 + 360 * (t - a) / max(.1, b - a)
    f = dwalk(x, t, (t * 1.8) % 1, "sure82")
    o.append(f["svg"])
    hx, hy = f["head"]
    bob = 10 * math.sin(t * 5)
    o.append(book(hx - 20, hy - 300 + bob, .78, t, 0.0, scis(110, 0, .85, -30), page_lines(-1, seed=1)))
    o.append(fx.sparks(dx_, FLR - 960, t, W(35) - .05, dur=.7, k=.9, seed=8))
    layout.prop("Дима с книгой в проёме", camera.union([hero_box(), (hx - 230, hy - 440, hx + 190, hy - 160)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 140 + 120 * u, 990, .9, 0, t=t)


def frame_s09(t):
    """«голова будто закрывает одну главу и открывает новую»: вставка — Дима по грудь, над головой крупная книга; на
    «закрывает» страница с ножницами переворачивается налево; на «открывает» новая страница пустая, на ней «?», Дима
    растерян."""
    a, b = T0("s09"), T1("s09")
    o = [rect(-1400, -1400, 3900, 4900, "#dfe6ee"), PR.glow(540, 700, 700, .35, "#fff1b0")]
    fl = ease_io(clamp((t - W(38) + .05) / .55))
    f = dstand(470, t, "focus" if t < W(38) else ("puzzled82" if t > W(42) else "surprise"), "d82_rest", k=1.45,
               head_add=.04 * math.sin(t * 3), fl=2850)
    o.append(f["svg"])
    hx, hy = f["head"]
    newq = PR.question_mark(110, 0, .9, u=clamp((t - W(42)) / .35), col=RED, w=12) if t > W(42) else ""
    o.append(book(540, 640, 1.55, t, fl, scis(110, 0, .85, -30), page_lines(-1, seed=1), page_lines(-1, seed=4), newq))
    o.append(PR.speed_arcs(540, 420, 1.2, bump(t, W(38), .05, .5), t, seed=9, n=4, ang=180))
    o.append(fx.sparks(720, 600, t, W(42), dur=.8, k=1.0, seed=9))
    layout.prop("книга над головой", (540 - 380, 640 - 270, 540 + 380, 640 + 280))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .05 * u, 0, bg="#dfe6ee", t=t)


# ───────────── лаборатория Нотр-Дам ─────────────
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


def sci_cat(x, y, k, t, st, write=0.0, ticks=0.0):
    """Кот-учёный: очки и планшет в лапе."""
    o = cat(x, y, k, t, st)
    o += glasses(x - 12 * k / .6, y - 230 * k, k / .6)
    o += clipboard(x + 120 * k, y - 120 * k, k * 1.3, rot=-10 + 3 * math.sin(t * 9) * write, u=ticks)
    return o


LAB_DOOR = 800.0


def lab(t):
    """Лаборатория: коридор кита без таблички (доска, скамья, окно, часы, растение), дверь — открытый проём."""
    P = PL.corridor(t, tod="day", v=2, number="")
    o = [P["svg"], doorway(LAB_DOOR, other="#dfe9e0", floor2="#c9c4b8", leaf_side=1, seed=5)]
    return o


def box_item(x, y, k=1.0, rot=0.0, seed=0):
    """Картонная коробка (центр)."""
    o = shape(lib.rect_pts(-70, -55, 70, 55), "#d9a35a", blob(lib.rect_pts(-70, 20, 70, 55), "#b8843e", .8)
              + line([(0, -55), (0, 55)], 3, "#8a5a2a", taper=0, wmin=1, seed=seed + 1), w=4, seed=9300 + seed)
    o += shape(lib.rect_pts(-70, -55, 70, -40), "#e6b673", "", w=3, seed=9302 + seed)
    return tf(o, x, y, k, rot)


def ball_item(x, y, k=1.0, seed=0):
    o = shape(ellipse_pts(0, 0, 50, 50, 18), "#4f7bb0", line([(-48, -6), (48, 6)], 5, "#ffffff", seed=seed + 1)
              + blob(ellipse_pts(-16, -18, 12, 9, 10), "#ffffff", .5), w=4, seed=9310 + seed)
    return tf(o, x, y, k)


def walker(who, x, k, phase, t, expr, flip=False, arms=None, hands=None):
    hip0 = FLR - (people.LEG_LEN - 12) * k * people.HEIGHT[who] - 6
    wk = people.walk_kw(x, hip0, k, phase, who, stride=200.0, lift=46.0)
    kw = {}
    if arms:
        kw["arms"] = arms
    if hands:
        kw["hands"] = hands
    return people._fig82(who, wk["hip"][0], wk["hip"][1], k, "x82_rest", t, expr, wk["feet"], flip, kw)


def carrier(who, x, k, phase, t, expr, item_fn, flip=False):
    """Человек идёт и несёт предмет перед собой двумя руками."""
    pr = probe(lambda: walker(who, x, k, phase, t, expr, flip))
    hx, hy = pr["head"]
    sg = -1 if flip else 1
    tgt = (hx + sg * 150 * k, hy + 330 * k)
    arms = {"n": ("ik", (tgt[0] + sg * 30 * k, tgt[1]), -1), "f": ("ik", (tgt[0] - sg * 40 * k, tgt[1] + 6 * k), -1)}
    f = walker(who, x, k, phase, t, expr, flip, arms=arms, hands={"n": dict(people._GRIP), "f": dict(people._GRIP)})
    return f, item_fn(tgt[0], tgt[1] - 20 * k)


def frame_s10(t):
    """«В университете Нотр-Дам»: лаборатория, кот-учёный в очках с планшетом объясняет; двое людей (парень с коробкой,
    девушка с мячом) ждут опыта у проёма; на «Нотр-Дам» искры и галочка."""
    a, b = T0("s10"), T1("s10")
    o = lab(t)
    k = .72
    f1, it1 = carrier("subj82", 480, k, 0.0, t, "focus", lambda x, y: box_item(x, y, 1.0, seed=1))
    o += [f1["svg"], it1]
    f2, it2 = carrier("stud82", 240, k * .98, .25, t, "smile", lambda x, y: ball_item(x, y, 1.0, seed=2))
    o += [f2["svg"], it2]
    zin = ease_out(clamp((t - a + .1) / .4))
    o.append(sci_cat(1010, FLR, .85, t, dict(look=(-.9, -.2), perk=1.0, smile=.6, tilt=-6 * bump(t, W(46), .05, .4),
                                             tail=14 * math.sin(t * 4)), write=1.0, ticks=ramp(t, W(46), .8)))
    o.append(fx.sparks(1010, FLR - 470, t, W(46), dur=.8, k=.9, seed=5))
    layout.prop("кот-учёный и люди у проёма", (120, FLR - 960, 1180, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 650, 1050, .84 + .06 * zin + .03 * u, 0, t=t)


def frame_s11(t):
    """«люди забывали больше, когда проходили через дверь»: парень с коробкой шагает через проём; над головой облачко с
    мячом-целью; на «дверь» он в проёме — облачко пустеет, «?»; кот-учёный записывает."""
    a, b = T0("s11"), T1("s11")
    o = lab(t)
    k = .74
    x = LAB_DOOR - 300 + 300 * (t - a) / max(.1, W(53) - a)
    f, it = carrier("subj82", x, k, (t * 1.7) % 1, t, "focus" if t < W(53) else "ah", lambda xx, yy: box_item(xx, yy, 1.0, seed=1))
    o += [f["svg"], it]
    hx, hy = f["head"]
    gone = clamp((t - W(53)) / .3)
    inner = f'<g opacity="{1 - gone:.3f}">{ball_item(0, 0, 1.1, seed=3)}</g>'
    o.append(PR.thought_cloud(hx - 20, hy - 230, 1.0, 280, 190, 1.0, seed=7, inner=inner))
    if gone > 0:
        o.append(qmark(hx - 20, hy - 230, 1.0, t, W(53) + .05))
        o.append(PR.puff_cloud(hx - 20, hy - 230, 1.0, u=clamp((t - W(53)) / .45), seed=8))
    o.append(sci_cat(200, FLR, .8, t, dict(look=(.9, -.2), perk=1.0, smile=.2, tail=12 * math.sin(t * 4)), write=1.0,
                     ticks=ramp(t, W(53), .6)))
    layout.prop("человек в проёме с облачком", camera.union([hero_box() if False else (x - 200, hy - 360, x + 220, FLR),
                                                              (LAB_DOOR - 236, FLR - 960, LAB_DOOR + 236, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 60 * u, 1020, .92 + .04 * u, 0, t=t)


def frame_s12(t):
    """«чем когда шли столько же по одной комнате»: девушка с мячом идёт по комнате мимо скамьи, без двери; над головой
    облачко с коробкой-целью держится; на «комнате» оно вспыхивает, кот ставит галочку."""
    a, b = T0("s12"), T1("s12")
    o = lab(t)
    k = .74
    x = 80 + 340 * (t - a) / max(.1, b - a)
    f, it = carrier("stud82", x, k, (t * 1.7) % 1, t, "smile", lambda xx, yy: ball_item(xx, yy, 1.0, seed=2))
    o += [f["svg"], it]
    hx, hy = f["head"]
    gl = bump(t, W(61), .05, .5)
    o.append(PR.thought_cloud(hx - 10, hy - 230, 1.0 + .1 * gl, 280, 190, 1.0, seed=9, inner=box_item(0, 0, 1.0, seed=4)))
    o.append(fx.sparks(hx - 10, hy - 230, t, W(61) - .05, dur=.8, k=.9, seed=10))
    o.append(sci_cat(620, FLR, .8, t, dict(look=(-.9, -.2), perk=1.0, smile=.9, tail=14 * math.sin(t * 4)), write=1.0,
                     ticks=ramp(t, W(57), 1.2)))
    layout.prop("девушка с облачком", (x - 200, hy - 360, x + 220, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 360 + 40 * u, 1020, .95 + .04 * u, 0, t=t)


# ───────────── решение ─────────────
def frame_s13(t):
    """«Поэтому теперь Дима идёт и повторяет вслух»: комната, на «Поэтому» над Димой загорается лампочка-идея, он решительно
    шагает к проёму, кот идёт рядом и смотрит на него."""
    a, b = T0("s13"), T1("s13")
    o, P = room(t, "day")
    x = 700 + 300 * ease_io(clamp((t - W(64)) / (b - W(64) + .3)))
    walking = t > W(64)
    if walking:
        f = dwalk(x, t, (t * 1.8) % 1, "proud82")
    else:
        f = dstand(x, t, "wow82", "d82_one")
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.idea(hx + 230, hy - 40, t, W(62) - .05, dur=1.6, k=1.3))
    cxx = x + 320
    o.append(cat(cxx, FLR, .6, t, dict(look=(-.8, -.4), perk=1.0, smile=.8, tail=16 * math.sin(t * 4),
                                       **({"walk": (t * 1.8) % 1} if walking else {}))))
    layout.prop("Дима и кот", camera.union([hero_box(), (cxx - 100, FLR - 240, cxx + 140, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 900 + 100 * u, 1010, .9, 0, t=t)


def frame_s14(t):
    """«Ножницы, ножницы»: кухня, Дима шагает через проём и говорит, над ним пузырь речи с ножницами (вздрагивает на
    каждом «ножницы»), кот идёт следом."""
    a, b = T0("s14"), T1("s14")
    o, P = kitchen(t, "day")
    x = KIT_DOOR - 240 + 420 * (t - a) / max(.1, b - a)
    f = dwalk(x, t, (t * 1.8) % 1, dict(people.EXPR["dima"]["proud82"], mouth="talk", open=.5 + .4 * math.sin(t * 16)))
    o.append(f["svg"])
    hx, hy = f["head"]
    pul = max(bump(t, W(69), .04, .3), bump(t, W(70), .04, .3))
    u = popu(t, W(69) - .1, .3) if t < W(69) + .3 else 1.0
    bub = PR.speech_bubble(0, 0, 330, 220, u, seed=6, tail=(-90, 90)) + (scis(0, -6, .95, -18, .5 + .5 * math.sin(t * 16)) if u > .6 else "")
    o.append(tf(bub, hx + 230, hy - 230, 1 + .12 * pul))
    cxx = x - 190
    o.append(cat(cxx, FLR, .58, t, dict(look=(.8, -.4), perk=1.0, smile=.7, walk=(t * 1.8) % 1, tail=16 * math.sin(t * 4))))
    layout.prop("Дима и пузырь с ножницами", camera.union([hero_box(), (hx + 60, hy - 350, hx + 400, hy - 110)]))
    u2 = ease_io(ramp(t, a, b - a))
    return view("".join(o), 60 + 120 * u2, 1000, .88, 0, t=t)


# ───────────── итог ─────────────
def scis_dima(x, t, expr, up=1.0, snip=0.0, k=DK):
    """Дима держит ножницы поднятой рукой: up 0…1 — рука поднимается."""
    pr = probe(lambda: dstand(x, t, expr, "d82_rest", k=k))
    hx, hy = pr["head"]
    tgt = (hx + 240, hy + 300 - 330 * up)
    f = dreach(x, t, expr, n=tgt, k=k)
    sc = scis_in_hand(f["hold"], 1.0, -70 + 20 * (1 - up), snip)
    return f, sc


def frame_s15(t):
    """«Ножницы в руке»: кухня, Дима на «Ножницы» поднимает ножницы над головой, на «руке» щёлкает ими, искры; кот на
    столе смотрит."""
    a, b = T0("s15"), T1("s15")
    o, P = kitchen(t, "day")
    up = ease_out(clamp((t - a + .1) / .35))
    snip = bump(t, W(73), .04, .25)
    f, sc = scis_dima(KIT_DOOR + 140, t, "proud82", up, snip)
    o += [f["svg"], sc]
    hx, hy = f["head"]
    o.append(fx.sparks(hx + 190, hy - 120, t, W(71), dur=1.0, k=1.1, seed=11))
    o.append(table_cat(t, dict(look=(-1.0, -.3), smile=.4, perk=1.0)))
    layout.prop("Дима с ножницами", camera.union([hero_box(), (hx + 80, hy - 320, hx + 320, hy + 40)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 260, 1000, .9 + .05 * u, 0, t=t)


def frame_s16(t):
    """«а кот смотрит на него, как на чудака»: кухня ближе к столу, Дима довольный щёлкает ножницами в воздухе, кот на столе
    щурится и склоняет голову (бровь вверх), на «чудака» над котом «?» и капля."""
    a, b = T0("s16"), T1("s16")
    o, P = kitchen(t, "day")
    snip = .5 + .5 * math.sin(t * 12)
    f, sc = scis_dima(KIT_DOOR + 200, t, "laugh82", 1.0, snip)
    o += [f["svg"], sc]
    tl = ease_out(clamp((t - W(76) + .1) / .35))
    o.append(table_cat(t, dict(look=(-1.0, -.1), smile=0.1, squint=.55 * tl + .1, tilt=14 * tl, perk=.4, tail=6 * math.sin(t * 2))))
    o.append(qmark(CAT_T[0] + 40, CAT_T[1] - 330, 1.1, t, W(81) - .05))
    o.append(fx.sweat(CAT_T[0] - 90, CAT_T[1] - 250, t, W(78), dur=1.4, k=.8))
    layout.prop("кот и Дима", camera.union([hero_box(), (CAT_T[0] - 130, CAT_T[1] - 420, CAT_T[0] + 170, CAT_T[1] + 10)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 320 + 30 * u, 1000, .95 + .05 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s17(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s17"), T1("s17"))


def frame_s18(t):
    """«если ты тоже заходишь в комнату и забываешь зачем»: кухня, Дима с ножницами, кот на столе поворачивается к
    зрителю и машет лапой."""
    a, b = T0("s18"), T1("s18")
    o, P = kitchen(t, "day")
    f, sc = scis_dima(KIT_DOOR + 160, t, "calm_smile", .8, bump(t, W(91), .04, .25))
    o += [f["svg"], sc]
    wave = ease_out(ramp(t, W(87) - .2, .3)) * (.7 + .3 * math.sin(t * 12))
    o.append(table_cat(t, dict(look=(.0, -.1), smile=1.0, squint=0, perk=1.0, paw=.8 * wave, tilt=8 * math.sin(t * 6))))
    o.append(fx.heart(CAT_T[0], CAT_T[1] - 330, t, W(91) - .1, dur=1.2, k=.7))
    layout.prop("Дима и кот", camera.union([hero_box(), (CAT_T[0] - 130, CAT_T[1] - 400, CAT_T[0] + 170, CAT_T[1] + 10)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 270, 1000, .9 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
