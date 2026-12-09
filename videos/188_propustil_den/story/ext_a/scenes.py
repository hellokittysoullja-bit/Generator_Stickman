"""Рилс 188 «Пропустил день и бросил»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: спальня утром (хук, проспал, бросил, решение, коврик с котом), комната со столом (календарь, график),
кухня (стакан воды), улица Лондона (исследование). Чисел на экране нет: крестики календаря — рисунок."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402
import alarm as AL  # noqa: E402
from studio_props import speech  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
BV = 2                        # вариант спальни
KV = 2                        # вариант кухни
SV = 1                        # вариант комнаты со столом
RED = "#e2453a"
MAT = "#5fa889"
RING_COLS = ("#e2453a", "#f2b53a", "#5fa889", "#4f7bb0", "#b86fc0")


# ───────────── помощники ─────────────
def ease_in(u):
    return u * u


def HIPY(k):
    return FLR - (people.LEG_LEN - 12) * k - 6


def probe(draw):
    """Фигура без регистрации рамок (узнать, где голова, до настоящего рисования)."""
    nw, ns = len(layout.REG["world"]), len(layout.REG["screen"])
    f = draw()
    del layout.REG["world"][nw:], layout.REG["screen"][ns:]
    return f


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def dstand(x, t, expr="proud82", pose_="d82_rest", k=.84, lift=0.0, **kw):
    """Дима стоя на полу мест кита (FLOOR 1500), lift — подскок."""
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


def squat_dima(x, t, u, k=.84, expr="proud82", flip=False):
    """Дима приседает: стопы на полу, таз уходит вниз и назад на u (0 стоит … 1 присел), руки вперёд."""
    s = -1 if flip else 1
    hip0 = HIPY(k)
    feet = people.stand_kw(x, hip0, k, spread=90)["feet"]
    if flip:
        feet = {kk: ((2 * x - p[0], p[1]), a) for kk, (p, a) in feet.items()}
    hx, hy = x - s * 70 * u * k, hip0 + 170 * u * k

    def draw(arms=None):
        kw = {"arms": arms} if arms else {}
        return people.dima82(hx, hy, k, expr, "d82_rest", t=t, feet=feet, flip=flip, lean_add=.32 * u, **kw)

    f0 = probe(draw)
    sx_, sy_ = f0["head"]
    a = .35 + .65 * u
    tn = (sx_ + s * (360 * a) * k, sy_ + (300 - 120 * a) * k)
    tf_ = (sx_ + s * (330 * a) * k, sy_ + (310 - 120 * a) * k)
    return pose.reach(draw, n=tn, f=tf_, flip=flip)


def squat_u(t, period=1.1, phase=0.0):
    """Ход приседаний: плавно вниз-вверх с периодом period."""
    return .5 - .5 * math.cos(2 * math.pi * (t / period + phase))


def cat_squat(x, y, k, t, u, look=(-.6, -.2), smile=.8):
    """Кот приседает: тело ниже и шире, обе передние лапы вперёд."""
    st = dict(look=look, smile=smile, perk=1.0, sy=1 - .26 * u, sx=1 + .1 * u, tail=10 * math.sin(t * 3))
    st.update(paw=.6 * u, paw_dx=80 * u, paw_l=.55 * u, paw_l_dx=70 * u)
    return cat(x, y, k, t, st)


def bedroom(t, tod="morning", **kw):
    return PL.bedroom(t, tod=tod, v=BV, **kw)


def rolled_mat(x, y, k=1.0, rot=0.0, seed=0):
    """Свёрнутый коврик (центр), 300×90: зелёный цилиндр, спираль на торце."""
    o = shape(lib.rrect(-150, -45, 150, 45, 40), MAT, blob(lib.rect_pts(-140, 10, 140, 40), "#4a8f72", .8), w=5, seed=seed + 1)
    o += shape(ellipse_pts(150, 0, 30, 45, 16), "#7cc0a2", "", w=4, seed=seed + 2)
    sp = [(150 + 22 * math.cos(a) * (1 - a / 14), 34 * math.sin(a) * (1 - a / 14)) for a in [q * .4 for q in range(30)]]
    o += line(sp, 3.4, "#3d7a60", taper=.2, seed=seed + 3)
    return tf(o, x, y, k, rot)


def ring_link(x, y, r, j, seed=0, op=1.0, rot=0.0):
    """Звено бумажной цепочки: цветное кольцо, чётные — плашмя, нечётные — ребром."""
    col = RING_COLS[j % len(RING_COLS)]
    if j % 2:
        o = line([(x + r * .32 * math.cos(a), y + r * math.sin(a)) for a in [q * math.pi / 10 for q in range(21)]], r * .3, col, taper=0,
                 wmin=1, seed=seed, op=op)
        o += line([(x + r * .32 * math.cos(a), y + r * math.sin(a)) for a in [q * math.pi / 10 for q in range(21)]], 3, INK, taper=0,
                  wmin=1, seed=seed + 1, op=op)
    else:
        o = line([(x + r * math.cos(a), y + r * .55 * math.sin(a)) for a in [q * math.pi / 10 for q in range(21)]], r * .3, col, taper=0,
                 wmin=1, seed=seed, op=op)
        o += line([(x + r * math.cos(a), y + r * .55 * math.sin(a)) for a in [q * math.pi / 10 for q in range(21)]], 3, INK, taper=0,
                  wmin=1, seed=seed + 1, op=op)
    return tf(o, 0, 0, 1.0, rot) if rot == 0 else f'<g transform="rotate({rot:.2f} {x:.1f} {y:.1f})">{o}</g>'


def chain_pts(p0, p1, n, sag):
    """n точек звеньев между p0 и p1 с провисом sag (парабола)."""
    out = []
    for i in range(n):
        u = i / max(1, n - 1)
        out.append((p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + 4 * sag * u * (1 - u)))
    return out


def cross_mark(x, y, s, u=1.0, seed=0, col=RED):
    """Крестик маркером (центр), s — полуразмер; u — дорисовка (сначала первая черта, потом вторая)."""
    if u <= 0:
        return ""
    a = clamp(u * 2)
    b = clamp(u * 2 - 1)
    o = line([(x - s, y - s), (x - s + 2 * s * a, y - s + 2 * s * a)], s * .32, col, taper=.3, seed=seed)
    if b > 0:
        o += line([(x + s, y - s), (x + s - 2 * s * b, y - s + 2 * s * b)], s * .32, col, taper=.3, seed=seed + 1)
    return o


CAL = (720, 760, 520, 600)   # календарь на стене комнаты со столом: центр, ширина, высота


def calendar_with(t, crosses, gap=None, ring=0.0, seed=0):
    """Календарь кита с крестиками: crosses — список (клетка, u дорисовки); gap — пустая клетка, ring — красный круг вокруг неё."""
    cx, cy, w, h = CAL
    o = [PR.calendar(cx, cy, w, h, t=t, seed=seed)]
    cw = (w - 60) / 7
    for i, u in crosses:
        px, py = PR.calendar_cell(cx, cy, w, h, i)
        o.append(cross_mark(px, py, cw * .3, u, seed=500 + i))
    if gap is not None and ring > 0:
        px, py = PR.calendar_cell(cx, cy, w, h, gap)
        pts = [(px + cw * .62 * math.cos(a), py + cw * .55 * math.sin(a)) for a in [-1.2 + q * .3 for q in range(int(2 + 21 * ring))]]
        if len(pts) > 1:
            o.append(line(pts, 7, "#4f7bb0", taper=.2, seed=590))
    return "".join(o)


def marker_pen(x, y, k=1.0, rot=0.0):
    return tf(shape(lib.rrect(-14, -70, 14, 50, 8), "#f7f1e3", "", w=3.4, seed=601) + shape(lib.rrect(-14, -95, 14, -60, 6), RED, "", w=3.4, seed=602),
              x, y, k, rot)


def glass(x, y, k=1.0, level=1.0, rot=0.0, seed=0):
    """Стакан воды (дно по центру), 80×130; level — уровень воды 0…1."""
    o = ""
    if level > .02:
        top = -10 - 110 * level
        o += blob([(-34, -10), (34, -10), (36 + 4 * level, top), (-36 - 4 * level, top)], "#8fd0ff", .85)
    o = shape([(-36, 0), (36, 0), (42, -130), (-42, -130)], "#eaf6ff", o, w=4, seed=seed + 1)
    o += line([(-28, -110), (-24, -30)], 5, "#ffffff", seed=seed + 2, op=.7)
    return tf(o, x, y, k, rot)


# ───────────── хук и петля ─────────────
HOOK_CAM = (560, 700, .92)


def hook_body(t, mark=True):
    """Утро, спальня: Дима бодро приседает на коврике (уже в движении на кадре 0), кот рядом приседает за ним."""
    P = bedroom(t, "morning")
    o = [P["svg"], P["fg"]]
    mx = 470
    o.append(PR.mat(mx + 60, FLR + 40, 1.6, w=640, col=MAT, seed=11))
    u = squat_u(t + .35, 0.9)
    f = squat_dima(mx - 60, t, u, k=.95, expr="proud82")
    o.append(f["svg"])
    o.append(cat_squat(mx + 400, FLR + 60, .85, t, squat_u(t + .2, 0.9), look=(-.8, -.3)))
    o.append(fx.sparks(f["head"][0] - 40, f["head"][1] - 170, t, HIT, dur=.8, k=.9, seed=3))
    if mark:
        layout.prop("Дима приседает на коврике", hero_box())
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима приседает на коврике, кот повторяет."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── боль ─────────────
def study(t, tod="day"):
    return PL.study(t, tod=tod, v=SV, laptop=True)


def frame_s02(t):
    """«двенадцать дней»: комната со столом, Дима ставит маркером крестики в календаре, они вспыхивают один за другим."""
    a, b = T0("s02"), T1("s02")
    P = study(t)
    o = [P["svg"], P["fg"]]
    times = [a - .5 + (W(4) + .1 - a + .5) * q / 11 for q in range(12)]
    crosses = [(i, clamp((t - q) / .12)) for i, q in enumerate(times) if t > q]
    o.append(calendar_with(t, crosses, seed=21))
    cur = max(0, len(crosses) - 1)
    cx, cy, w, h = CAL
    px, py = PR.calendar_cell(cx, cy, w, h, min(cur + 1, 11))
    x = cx - 400
    f = pose.reach(lambda arms: dstand(x, t, "proud82", "d82_rest", k=.84, arms=arms), n=(px + 10, py + 40))
    o.append(f["svg"])
    hx, hy = f["reach"]["n"]["target"]
    o.append(marker_pen(hx + 8, hy - 20, 1.0, 30))
    o.append(fx.sparks(px, py, t, times[-1], dur=.7, k=.8, seed=22))
    layout.prop("календарь с крестиками", (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(3), 6)
    return view("".join(o), 540 + 20 * u + dx, 830 + dy, .98 + .04 * u, 0, t=t)


def frame_s03(t):
    """«а на тринадцатый проспал»: солнце высоко, Дима спит, будильник крупно звенит на тумбе, кот трогает его лапой."""
    a, b = T0("s03"), T1("s03")
    P = bedroom(t, "day")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    hx_, hy_ = A["hip"]
    f = people.dima_bed(hx_, hy_, .7, "sleep", 0.0, 0.0, t=t, cover="chest")
    o.append(f["svg"])
    fx_, fy_ = f["head"]
    o.append(fx.zzz(fx_ + 40, fy_ - 160, t, a - 1.0, k=1.1))
    cx_, cy_ = A["foot"]
    o.append(cat(A["stand"][0] - 230, FLR + 50, .58, t, dict(look=(-.9, -.4), perk=1.0, smile=.0, tilt=8 * math.sin(t * 9))))
    sx_, sy_ = A["stand"]
    ring = 1.0 if t > W(7) else .4
    o.append(AL.alarm(sx_ - 10, sy_ - 30, 260, hh=10, mm=40, ring=ring, t=t, uid="al3"))
    layout.prop("будильник", (sx_ - 10 - 270, sy_ - 30 - 520, sx_ - 10 + 270, sy_ + 20))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(8), 9)
    return view("".join(o), (fx_ + sx_) / 2 + dx, sy_ - 80 + dy, 1.08 + .05 * u, 0, t=t)


def frame_s04(t):
    """«и бросил всё!»: Дима швыряет свёрнутый коврик в угол, коврик летит и шлёпается, кот отпрыгивает."""
    a, b = T0("s04"), T1("s04")
    P = bedroom(t, "day")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    th = W(10)
    x = 330
    f0 = probe(lambda: dstand(x, t, "upset", "d82_rest", k=.88))
    hx, hy = f0["head"]
    if t < th:
        u = ease_in(ramp(t, a, th - a))
        mp = (hx + 120 + 140 * u, hy + 260 - 140 * u)
        f = pose.reach(lambda arms: dstand(x, t, "upset", "d82_rest", k=.88, arms=arms), n=(mp[0] + 40, mp[1]), f=(mp[0] - 60, mp[1] + 10))
        o.append(f["svg"])
        o.append(rolled_mat(mp[0], mp[1], 1.35, -20 * u, seed=40))
        box = (mp[0] - 160, mp[1] - 80, mp[0] + 160, mp[1] + 80)
    else:
        f = dstand(x, t, "upset", "d82_shrug", k=.88)
        o.append(f["svg"])
        u = ease_out(ramp(t, th, .45))
        x0, y0 = hx + 260, hy + 120
        x1, y1 = 900, FLR - 50
        mx = x0 + (x1 - x0) * u
        my = y0 + (y1 - y0) * u - 260 * math.sin(math.pi * u)
        o.append(rolled_mat(mx, my, 1.35, -20 + 400 * u, seed=40))
        box = (mx - 160, my - 80, mx + 160, my + 80)
        if u >= 1:
            o.append(PR.clink(x1, y1 - 20, 1.4, ramp(t, th + .45, .4), seed=41))
    j = ease_out(ramp(t, th + .1, .35))
    o.append(cat(980 - 120 * j, FLR - 160 * math.sin(math.pi * j), .55, t, dict(look=(-.9, -.3), perk=1.0, smile=0.0, legs=1.0 if 0 < j < 1 else 0.0)))
    layout.prop("свёрнутый коврик", box)
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, th + .45, 10)
    return view("".join(o), 600 + dx, 1020 + dy, 1.0 + .05 * uu, 0, t=t)


def frame_s05(t):
    """«цепочка порвалась»: Дима по пояс держит бумажную цепочку в разведённых руках, на «порвалась» она рвётся посередине."""
    a, b = T0("s05"), T1("s05")
    o = [PL.wall("#e9e2f2", "#c9b49a", seed=505)]
    o.append(PL.picture(860, 620, 2, seed=51))
    br = W(15)
    x = 500
    f0 = probe(lambda: dstand(x, t, "upset", "d82_rest", k=1.15))
    hx, hy = f0["head"]
    L = (hx - 330, hy + 380)
    R = (hx + 360, hy + 360)
    expr = "upset" if t < br else "panic82"
    f = pose.reach(lambda arms: dstand(x, t, expr, "d82_rest", k=1.15, arms=arms), n=R, f=L)
    o.append(f["svg"])
    pl = f["reach"]["f"]["target"]
    pr = f["reach"]["n"]["target"]
    n = 10
    if t < br:
        pts = chain_pts(pl, pr, n, 230 + 12 * math.sin(t * 6))
        for j, (px, py) in enumerate(pts):
            o.append(ring_link(px, py, 46, j, seed=700 + 3 * j))
    else:
        u = ease_out(ramp(t, br, .35))
        mid = n // 2
        for j in range(n):
            if j < mid:
                q = j / (mid - 1)
                px = pl[0] + 24 * j * (1 - u) + 10 * j * u
                py = pl[1] + q * (180 * (1 - u) + 360 * u) * .9
            else:
                q = (n - 1 - j) / (mid - 1)
                px = pr[0] - 24 * (n - 1 - j) * (1 - u) - 10 * (n - 1 - j) * u
                py = pr[1] + q * (180 * (1 - u) + 360 * u) * .9
            if j in (mid - 1, mid):
                py += 120 * u
            o.append(ring_link(px, py, 46, j, seed=700 + 3 * j))
        o.append(fx.exclaim(hx + 160, hy - 120, t, br, dur=1.2, k=1.1))
        cxm, cym = (pl[0] + pr[0]) / 2, (pl[1] + pr[1]) / 2 + 200
        o.append(PR.clink(cxm, cym, 1.6, ramp(t, br, .4), seed=52))
    layout.prop("бумажная цепочка", (pl[0] - 40, pl[1] - 50, pr[0] + 40, pl[1] + 400))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, br, 10)
    return view("".join(o), hx + 20 + dx, hy + 300 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s06(t):
    """«начинать заново нет смысла»: Дима плюхается на кровать, пузырь «нет смысла», свёрнутый коврик брошен в углу, кот смотрит."""
    a, b = T0("s06"), T1("s06")
    P = bedroom(t, "day")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    o.append(rolled_mat(900, FLR - 50, 1.0, 20, seed=40))
    hx_, hy_ = A["hip"]
    sit = 1 - ease_in(ramp(t, a, .45))
    f = people.dima_bed(hx_, hy_, .7, "upset", 0.0, sit, t=t, cover="chest")
    o.append(f["svg"])
    fx_, fy_ = f["head"]
    uu = ease_out(ramp(t, W(17), .3))
    o.append(speech.bubble(fx_ + 300, fy_ - 230, 400, 210, uu, "нет\nсмысла", tail=(-130, 90), size=66))
    o.append(cat(1040, FLR, .6, t, dict(look=(-.9, -.5), perk=.6, smile=0.0, tilt=10 * math.sin(t * 2))))
    layout.prop("пузырь «нет смысла»", (fx_ + 100, fy_ - 335, fx_ + 500, fy_ - 125), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(18), 7)
    return view("".join(o), fx_ + 290 + dx, fy_ + 160 + dy, .98 + .05 * u, 0, t=t)


# ───────────── вопрос кота ─────────────
def frame_s07(t):
    """«Знаешь, почему один пропуск кажется концом?»: кот на кровати поднимает лапу, над ним «?»; Дима сидит рядом и поворачивается."""
    a, b = T0("s07"), T1("s07")
    P = bedroom(t, "day")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    o.append(rolled_mat(900, FLR - 50, 1.0, 20, seed=40))
    cxp, cyp = A["pillow"][0] + 420, A["mattress"] - 18
    st = dict(look=(-.9, -.3), perk=1.0, smile=.6, tail=14 * math.sin(t * 4))
    if t > W(21):
        st.update(pose.paw(cxp, cyp, .8, (cxp - 40, cyp - 460)))
        st.pop("_reach", None)
    o.append(cat(cxp, cyp, .8, t, st))
    o.append(fx.question(cxp + 30, cyp - 560, t, W(21), dur=3.0, k=1.3))
    k = .8
    hip = A["mattress"] + 10
    turn = W(23)
    f = people.dima82(cxp - 420, hip, k, "puzzled82" if t > turn else "upset", "d82_rest", t=t, feet=people.sit_kw(cxp - 420, hip, k)["feet"],
                      head_add=.05 * math.sin(t * 3))
    o.append(f["svg"])
    layout.prop("кот с вопросом", (cxp - 180, cyp - 650, cxp + 260, cyp + 10))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(25), 6)
    return view("".join(o), cxp - 200 + dx, 1000 + dy, 1.1 + .06 * uu, 0, t=t)


# ───────────── механизм: цепочка в голове ─────────────
def cloud_scene(t, broken=None, fall=None):
    """Дима стоит в комнате, над головой облако мысли с цепочкой звеньев. broken — время, когда звено лопается; fall — когда всё сыплется."""
    P = study(t, "day")
    o = [P["svg"], P["fg"]]
    x = 400
    grab = fall is not None and t > fall
    if grab:
        f0 = probe(lambda: dstand(x, t, "panic82", "d82_rest", k=.84))
        hx, hy = f0["head"]
        f = pose.reach(lambda arms: dstand(x, t, "panic82", "d82_rest", k=.84, arms=arms), n=(hx + 90, hy - 30), f=(hx - 90, hy - 30), bend="up")
    else:
        f = dstand(x, t, "puzzled82" if broken is None else "upset", "d82_rest", k=.84, head_add=.04 * math.sin(t * 3))
    o.append(f["svg"])
    hx, hy = f["head"]
    cx, cy = hx + 170, hy - 330
    o.append(PR.thought_cloud(cx, cy, 2.3, w=300, h=150, u=1.0, seed=81))
    n = 7
    x0, x1 = cx - 270, cx + 270
    appear = [T0("s08") + .1 + (W(29) - T0("s08")) * q / n for q in range(n)]
    for j in range(n):
        if t < appear[j]:
            continue
        px = x0 + (x1 - x0) * j / (n - 1)
        py = cy + 10 * math.sin(j * 1.3 + t * 3)
        rot = 0.0
        if broken is not None and t > broken:
            if j == 3:
                continue
            if fall is not None and t > fall:
                u = ease_in(ramp(t, fall + .04 * j, .5))
                py += 900 * u
                px += (j - 3) * 60 * u
                rot = 200 * u * (1 if j % 2 else -1)
        o.append(ring_link(px, py, 40, j, seed=800 + 3 * j, rot=rot))
    if broken is not None and t > broken:
        bx = x0 + (x1 - x0) * 3 / (n - 1)
        u = ramp(t, broken, .4)
        for q in range(6):
            ang = q * math.pi / 3
            r = 30 + 120 * u
            o.append(line([(bx + math.cos(ang) * r, cy + math.sin(ang) * r), (bx + math.cos(ang) * (r + 40), cy + math.sin(ang) * (r + 40))], 8, RED,
                          seed=860 + q, op=1 - u))
    if fall is not None:
        o.append(fx.exclaim(hx - 150, hy - 60, t, fall, dur=1.2, k=1.0))
    layout.prop("облако мысли с цепочкой", (cx - 330, cy - 160, cx + 330, cy + 160))
    return o, (hx, hy)


def frame_s08(t):
    """«Голова считает привычку цепочкой»: над головой Димы облако мысли, звенья цепочки появляются одно за другим."""
    a, b = T0("s08"), T1("s08")
    o, (hx, hy) = cloud_scene(t)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(29), 6)
    return view("".join(o), hx + 120 + dx, hy + 260 + dy, .98 + .06 * u, 0, t=t)


def frame_s09(t):
    """«порвал одно звено, и всё пропало»: среднее звено лопается, на «пропало» кольца сыплются вниз, Дима хватается за голову."""
    a, b = T0("s09"), T1("s09")
    o, (hx, hy) = cloud_scene(t, broken=W(32), fall=W(35))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(32), 9)
    dx2, dy2 = fx.shake(t, W(35), 8)
    return view("".join(o), hx + 120 + dx + dx2, hy + 260 + dy + dy2, 1.06 - .05 * u, 0, t=t)


# ───────────── исследование ─────────────
def clock_tower(x, y, k=1.0, seed=0):
    """Башня с часами (низ по центру (x, y)), высота 900·k: кирпичный ствол, циферблат, тёмный шпиль."""
    o = shape(lib.rect_pts(-90, -700, 90, 0), "#d9b77a", "".join(
        line([(-90, -600 + 100 * q), (90, -600 + 100 * q)], 2.4, "#b8955a", taper=0, wmin=1, seed=seed + q) for q in range(6)), w=5, seed=seed + 10)
    o += shape(lib.rect_pts(-115, -860, 115, -680), "#e3c48a", "", w=5, seed=seed + 11)
    o += shape(ellipse_pts(0, -770, 80, 80, 24), "#f7f1e3", line([(0, -770), (0, -830)], 7, seed=seed + 12) + line([(0, -770), (40, -770)], 9, seed=seed + 13),
               w=5, seed=seed + 14)
    o += shape([(-120, -860), (0, -1060), (120, -860)], "#4b5a6e", "", w=5, seed=seed + 15)
    o += line([(0, -1060), (0, -1110)], 6, seed=seed + 16)
    return tf(o, x, y, k)


def frame_s10(t):
    """«В Лондоне люди двенадцать недель…»: улица Лондона, башня с часами, красный автобус, Дима идёт вместе с людьми."""
    a, b = T0("s10"), T1("s10")
    P = PL.street(t, tod="day", v=1)
    o = [P["svg"], clock_tower(870, 1080, .95, seed=1000)]
    u = ramp(t, a - .2, b - a + .4)
    hip = 1400 - (people.LEG_LEN - 12) * .78 - 6
    walkers = [("curly", 120, .74), ("youth", 720, .76)]
    for i, (who, x0, sc) in enumerate(walkers):
        xx = x0 + 160 * u
        hp = 1400 - (people.LEG_LEN - 12) * sc - 6
        ph = (t * 1.7 + i * .4) % 1
        o.append(people.person(who, xx, hp, sc, "smile", feet=people.walk_kw(xx, hp, sc, ph, who)["feet"])["svg"])
    f = people.dima82_walk(400 + 170 * u, hip, .8, (t * 1.8) % 1, t=t, expr="proud82", mug=False)
    o.append(f["svg"])
    o.append(fx.sparks(870, 260, t, W(37), dur=.9, k=1.0, seed=101))
    layout.prop("башня с часами", (760, 0, 960, 1100))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(37), 6)
    return view("".join(o), 560 + dx, 880 + dy, .9 + .05 * uu, 0, t=t)


def frame_s11(t):
    """«приучали себя к одной новой привычке»: кухня утром, Дима выпивает стакан воды, на «привычке» искры."""
    a, b = T0("s11"), T1("s11")
    P = PL.kitchen(t, tod="morning", v=KV)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    x = A["table"][0] - 360
    f0 = probe(lambda: dstand(x, t, "calm_smile", "d82_rest", k=.88))
    hx, hy = f0["head"]
    drink = ease_io(ramp(t, a + .2, .5))
    gp = (hx + 210 - 40 * drink, hy + 300 - 110 * drink)
    f = pose.reach(lambda arms: dstand(x, t, "calm_smile" if t < W(46) else "proud82", "d82_rest", k=.88, arms=arms), n=gp)
    o.append(f["svg"])
    level = 1 - .85 * ramp(t, a + .6, W(46) - a - .4)
    o.append(glass(gp[0] + 20, gp[1] + 70, 1.15, level, -35 * drink, seed=110))
    o.append(fx.sparks(hx + 40, hy - 150, t, W(46), dur=.9, k=1.0, seed=111))
    layout.prop("стакан воды", (gp[0] - 60, gp[1] - 100, gp[0] + 100, gp[1] + 90))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(46), 6)
    return view("".join(o), x + 230 + 30 * uu + dx, hy + 380 + dy, 1.15 + .05 * uu, 0, t=t)


def frame_s12(t):
    """«И один пропущенный день»: календарь, ряд крестиков и одна пустая клетка; на «пропущенный» — круг, Дима ставит крестики дальше."""
    a, b = T0("s12"), T1("s12")
    P = study(t)
    o = [P["svg"], P["fg"]]
    crosses = [(i, 1.0) for i in range(12)]
    nxt = [W(50) + .25 * q for q in range(4)]
    crosses += [(13 + q, clamp((t - tq) / .12)) for q, tq in enumerate(nxt) if t > tq]
    o.append(calendar_with(t, crosses, gap=12, ring=ramp(t, W(49), .35), seed=21))
    cx, cy, w, h = CAL
    cur = 13 + max(0, sum(1 for q in nxt if t > q) - 1)
    px, py = PR.calendar_cell(cx, cy, w, h, min(cur, 16))
    x = cx - 400
    f = pose.reach(lambda arms: dstand(x, t, "focus", "d82_rest", k=.84, arms=arms), n=(px + 10, py + 40))
    o.append(f["svg"])
    hx, hy = f["reach"]["n"]["target"]
    o.append(marker_pen(hx + 8, hy - 20, 1.0, 30))
    layout.prop("календарь с пустой клеткой", (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(49), 6)
    return view("".join(o), 600 + dx, 900 + dy, 1.08 + .05 * u, 0, t=t)


def frame_s13(t):
    """«почти не мешал привычке закрепиться»: лист на стене, линия привычки рисуется вверх с крошечной ямкой, Дима показывает, искры."""
    a, b = T0("s13"), T1("s13")
    P = study(t)
    o = [P["svg"], P["fg"]]
    sx0, sy0, sx1, sy1 = 380, 420, 1000, 920
    o.append(shape(lib.rect_pts(sx0, sy0, sx1, sy1), "#fbf6e6", line([(sx0 + 50, sy0 + 40), (sx0 + 50, sy1 - 40), (sx1 - 30, sy1 - 40)], 5, seed=131),
                   w=5, seed=130))
    pts = []
    for q in range(41):
        u = q / 40
        y = sy1 - 60 - 380 * (1 - math.exp(-3.2 * u)) / (1 - math.exp(-3.2))
        if .42 < u < .52:
            y += 26 * math.sin(math.pi * (u - .42) / .1)
        pts.append((sx0 + 70 + (sx1 - sx0 - 120) * u, y))
    d = ramp(t, a + .1, W(55) - a)
    m = max(2, int(41 * d))
    o.append(line(pts[:m], 12, "#3f9a6e", taper=.1, seed=132))
    if t > W(55):
        o.append(PR.star4(pts[-1][0], pts[-1][1], 26, 1.0))
    o.append(fx.sparks(pts[-1][0], pts[-1][1], t, W(55), dur=.9, k=1.1, seed=133))
    dip = pts[19]
    x = 230
    tgt = dip if t < W(53) else pts[m - 1]
    f = pose.reach(lambda arms: dstand(x, t, "proud82" if t > W(53) else "focus", "d82_rest", k=.84, arms=arms), n=(tgt[0] - 20, tgt[1] + 40))
    o.append(f["svg"])
    layout.prop("линия привычки", (sx0, sy0, sx1, sy1))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(55), 7)
    return view("".join(o), 590 + dx, 900 + dy, .94 + .05 * u, 0, t=t)


# ───────────── решение ─────────────
def frame_s14(t):
    """«Поэтому теперь, если Дима пропустил день»: спальня утром, Дима садится в кровати, на «теперь» лампочка-идея; кот в ногах."""
    a, b = T0("s14"), T1("s14")
    P = bedroom(t, "morning")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    hx_, hy_ = A["hip"]
    sit = ease_out(ramp(t, a, .5))
    f = people.dima_bed(hx_, hy_, .7, "sleepy" if t < W(57) else "calm_smile", 0.0, sit, t=t, cover="chest")
    o.append(f["svg"])
    fx_, fy_ = f["head"]
    o.append(fx.idea(fx_ + 40, fy_ - 230, t, W(57), dur=2.2, k=1.1))
    cx_, cy_ = A["stand"]
    o.append(cat(cx_ - 20, cy_, .6, t, dict(look=(-.9, -.4), perk=1.0, smile=1.0, tail=14 * math.sin(t * 4), legs=.6 * bump(t, W(59), .1, .4))))
    o.append(rolled_mat(900, FLR - 50, 1.0, 20, seed=40))
    layout.prop("лампочка-идея", (fx_ - 60, fy_ - 330, fx_ + 140, fy_ - 130))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(57), 6)
    return view("".join(o), fx_ + 250 + dx, fy_ + 180 + dy, 1.12 + .05 * u, 0, t=t)


def frame_s15(t):
    """«назавтра он делает хотя бы одно приседание»: Дима на коврике делает одно приседание на «одно приседание», кот смотрит, искры."""
    a, b = T0("s15"), T1("s15")
    P = bedroom(t, "morning")
    o = [P["svg"], P["fg"]]
    o.append(PR.mat(560, FLR + 40, 1.6, w=640, col=MAT, seed=11))
    d, up = W(67), WE(68)
    u = ease_io(ramp(t, d - .1, .45)) * (1 - ease_io(ramp(t, up - .35, .45)))
    f = squat_dima(440, t, u, k=.92, expr="focus" if t < up - .2 else "proud82")
    o.append(f["svg"])
    o.append(cat(860, FLR + 60, .8, t, dict(look=(-.9, -.4), perk=1.0, smile=.4 + .6 * ramp(t, up - .2, .3), tail=12 * math.sin(t * 3))))
    o.append(fx.sparks(f["head"][0], f["head"][1] - 170, t, up - .2, dur=.9, k=1.1, seed=151))
    layout.prop("Дима приседает на коврике", hero_box())
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 880, .98 + .05 * uu, 0, t=t)


def frame_s16(t):
    """«Сегодня он снова на коврике»: комната со столом, солнце, Дима приседает на коврике у календаря с новыми крестиками."""
    a, b = T0("s16"), T1("s16")
    P = study(t, "morning")
    o = [P["svg"], P["fg"]]
    crosses = [(i, 1.0) for i in range(12)] + [(13 + q, 1.0) for q in range(5)]
    crosses.append((18, clamp((t - W(73)) / .15)))
    o.append(calendar_with(t, crosses, seed=21))
    o.append(PR.mat(230, FLR + 40, 1.4, w=560, col=MAT, seed=12))
    u = squat_u(t - a, 1.0)
    f = squat_dima(130, t, u, k=.86, expr="proud82")
    o.append(f["svg"])
    cx, cy, w, h = CAL
    px, py = PR.calendar_cell(cx, cy, w, h, 18)
    o.append(fx.sparks(px, py, t, W(73), dur=.8, k=.8, seed=161))
    layout.prop("Дима на коврике", hero_box())
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520 + 20 * uu, 960, .92 + .04 * uu, 0, t=t)


def frame_s17(t):
    """«а кот приседает рядом»: ближе к коврику, кот приседает рядом с Димой в такт, на «кот» — сердечко."""
    a, b = T0("s17"), T1("s17")
    P = bedroom(t, "morning")
    o = [P["svg"], P["fg"]]
    o.append(PR.mat(560, FLR + 40, 1.6, w=640, col=MAT, seed=11))
    u = squat_u(t - a, 1.0)
    f = squat_dima(380, t, u, k=.9, expr="laugh82")
    o.append(f["svg"])
    o.append(cat_squat(800, FLR + 60, 1.05, t, u, look=(-.6, -.2), smile=1.0))
    o.append(fx.heart(800, FLR - 420, t, W(75), dur=1.4, k=1.0))
    layout.prop("кот приседает", (680, FLR - 320, 940, FLR + 60))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640 - 20 * uu, 1040, 1.12 + .06 * uu, 0, t=t)


def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно с первого кадра, Дима показывает, кот прыгает к нему."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«бросаешь всё после одного пропуска»: спальня, Дима и кот вместе приседают на коврике, календарь не нужен, СТАРТ в углу."""
    a, b = T0("s19"), T1("s19")
    P = bedroom(t, "day")
    o = [P["svg"], P["fg"]]
    o.append(PR.mat(500, FLR + 40, 1.7, w=660, col=MAT, seed=13))
    u = squat_u(t - a + .3, 1.1)
    f = squat_dima(380, t, u, k=.86, expr="proud82")
    o.append(f["svg"])
    o.append(cat_squat(760, FLR + 60, .9, t, u, look=(-.7, -.3), smile=1.0))
    o.append(fx.sparks(560, FLR - 760, t, W(86), dur=.9, k=1.0, seed=191))
    layout.prop("Дима и кот на коврике", hero_box())
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1010 - 20 * uu, .96 + .05 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
