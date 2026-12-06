"""Рилс 182 «ПОЛНОЧЬ И ДВАДЦАТЬ ДЕЛ»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: спальня кита v0 ночью (окно с луной, лампа на тумбе), комната со столом днём (исследование во Флориде).
Дела — облачка мыслей с предметами: конверт (письмо начальнику), лампочка (оплатить свет), телефон с сердцем (позвонить маме)."""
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
BV = 0                        # спальня: кровать слева, окно в середине, тумба с лампой справа
SV = 2                        # комната со столом


# ───────────── общее ─────────────
def room(t, tod="night"):
    return PL.bedroom(t, tod=tod, v=BV)


def night(P, u=1.0):
    """Ночь без черноты: лёгкая синяя тень и тёплый круг от лампы на тумбе (картинка остаётся светлой)."""
    sx, sy = P["a"]["stand"]
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .22 * u) + PR.glow(sx - 50, sy - 150, 520, .6 * u, "#ffd58a")


def dstand(x, t, expr="proud82", pose_="d82_rest", k=.82, lift=0.0, **kw):
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def envelope(k=1.0, seed=0):
    """Конверт (центр 0,0): письмо начальнику."""
    w, h = 74 * k, 50 * k
    o = shape(lib.rect_pts(-w, -h, w, h), "#f7f1e3", "", w=4, seed=8100 + seed)
    o += line([(-w + 4, -h + 4), (0, h * .25), (w - 4, -h + 4)], 4, seed=8101 + seed)
    o += shape(ellipse_pts(0, h * .25, 13 * k, 13 * k, 10), "#e2453a", "", w=3, seed=8102 + seed)
    return o


def bulb(k=1.0, t=0.0, seed=0):
    """Лампочка: оплатить свет."""
    return PR.idea_bulb(0, -6 * k, .95 * k, on=.8, t=t, seed=seed, rays=False)


def phone(k=1.0, seed=0):
    """Телефон экраном к нам, на экране сердце: позвонить маме."""
    o = shape(lib.rrect(-36 * k, -62 * k, 36 * k, 62 * k, 12 * k), "#2b2f3a", "", w=4, seed=8200 + seed)
    o += shape(lib.rrect(-27 * k, -50 * k, 27 * k, 44 * k, 6 * k), "#bfe3f5", "", w=2.5, seed=8201 + seed)
    hx, hy = 0, -4 * k
    heart = [(hx, hy + 18 * k, 1), (hx - 20 * k, hy - 2 * k), (hx - 14 * k, hy - 16 * k), (hx, hy - 8 * k, 1), (hx + 14 * k, hy - 16 * k), (hx + 20 * k, hy - 2 * k)]
    o += shape(heart, "#e2453a", "", w=2.6, seed=8202 + seed)
    return o


ICON = {"mail": lambda k, t, s: envelope(k, s), "light": lambda k, t, s: bulb(k, t, s), "mom": lambda k, t, s: phone(k, s)}
KINDS = ("mail", "light", "mom")


def cloud(x, y, kind, u=1.0, k=1.0, t=0.0, seed=0):
    """Облачко мысли с делом внутри."""
    return PR.thought_cloud(x, y, k, w=230, h=160, u=u, seed=seed, inner=ICON[kind](1.0, t, seed))


def swirl(cx, cy, t, n=6, rx=300, ry=120, k=.8, speed=1.6, t_in=-.3, step=.08, kinds=KINDS):
    """Облачка дел кружат вокруг головы (эллипс, задние меньше). Возвращает (svg, рамка)."""
    items = []
    for i in range(n):
        a = t * speed + 2 * math.pi * i / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        depth = .82 + .18 * math.sin(a)
        u = clamp((t - t_in - step * i) / .3)
        items.append((math.sin(a), cloud(x, y, kinds[i % len(kinds)], u, k * depth, t, seed=i * 7 + 3)))
    items.sort(key=lambda q: q[0])
    box = (cx - rx - 130 * k, cy - ry - 110 * k, cx + rx + 130 * k, cy + ry + 110 * k)
    return "".join(s for _, s in items), box


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Полночь: Дима рывком сел в кровати (в кадре 0 уже поднимается), над головой кружат облачка дел, кот на одеяле вскинул уши."""
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    sit = ease_out(clamp((t + .35) / .5))
    hx_, hy_ = A["hip"]
    f = people.dima_bed(hx_, hy_, .66, "gape", 0.0, sit, t=t, cover="chest")
    fx_, fy_ = f["head"]
    cx, cy = A["stand"][0] + 30, A["stand"][1]
    o.append(cat(cx, cy, .55, t,
                 dict(look=(-.9, -.4), perk=1.0, smile=.0, tilt=8 * math.sin(t * 5), legs=.5 * bump(t, .05, .05, .35))))
    o.append(f["svg"])
    sw, box = swirl(fx_ + 50, fy_ - 215, t, n=6, rx=300, ry=85, k=.74, speed=1.8)
    o.append(sw)
    o.append(fx.exclaim(fx_ - 150, fy_ - 60, t, -1.0, dur=9.0, k=.7))
    if mark:
        layout.prop("Дима и облачка дел", camera.union([hero_box(), box]))
    return "".join(o)


HOOK_CAM = (630, 990, 1.08)


def frame_s01(t):
    """ХУК: полночь, Дима сел в кровати, над ним кружат облачка дел."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s18(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0, камера разгоняется к первому кадру."""
    tt = t - T1("s18")
    return loop_view(hook_body(tt, mark=False), t, T0("s18"), T1("s18"), HIT, *HOOK_CAM)


# ───────────── боль ─────────────
def sit_on_bed(P, t, x, expr, k=.8, hands=None, head_add=0.0):
    """Дима сидит на краю кровати, ноги на полу; hands — цели рук {"n": (x, y), "f": (x, y)}."""
    hip = P["a"]["mattress"] - 6
    feet = {"n": ((x + 210 * k, FLR - 4), 0.0), "f": ((x + 150 * k, FLR - 2), 0.0)}

    def mk(arms):
        kw = {"arms": arms} if arms else {}
        return people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add, **kw)
    if hands:
        return pose.reach(mk, **hands)
    return mk(None)


def frame_s02(t):
    """«а в голове крутятся двадцать дел»: Дима сидит на кровати, руками за голову, облачка кружат всё быстрее, «20» на «двадцать»."""
    a, b = T0("s02"), T1("s02")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    x = 470
    probe = sit_on_bed(P, t, x, "panic82")
    hx, hy = probe["head"]
    layout.REG["world"][:] = [q for q in layout.REG["world"] if q["kind"] != "hero"]
    sway = 10 * math.sin(t * 7)
    f = sit_on_bed(P, t, x, "panic82", hands={"n": (hx + 115 + sway, hy - 70), "f": (hx - 95 + sway, hy - 80)}, head_add=.04 * math.sin(t * 7))
    fx_, fy_ = f["head"]
    cx, cy = A["foot"]
    o.append(cat(cx + 120, cy - 4, .5, t, dict(look=(-.8, -.5), perk=1.0, smile=.0, tail=14 * math.sin(t * 4))))
    o.append(f["svg"])
    sp = 1.6 + 1.8 * ramp(t, W(7), .6)
    sw, box = swirl(fx_ + 30, fy_ - 230, t, n=7, rx=330, ry=125, k=.85, speed=sp, t_in=a - .4, step=.05)
    o.append(sw)
    layout.prop("Дима и двадцать дел вокруг головы", camera.union([hero_box(), box]), text_ok=True)
    if t >= W(8):
        k = 1 + .25 * bump(t, W(8), .04, .2)
        o.append(fx.spring_in(text("20", 0, 0, 230 * k, fill="#f2c14e", stroke="#111", sw=14), fx_ + 290, fy_ + 200, t, W(8)))
        layout.add("text", (fx_ + 180, fy_ + 50, fx_ + 400, fy_ + 230), "20")
    o.append(fx.sweat(fx_ - 80, fy_ - 10, t, W(7), dur=1.4, k=1.0))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(8), 8)
    return view("".join(o), fx_ + 60 + dx, fy_ + 60 + dy, 1.12 + .08 * u, 0, t=t)


def lying(P, t, expr="stare73", roll=0.0, cover="chest", sit=0.0):
    hx, hy = P["a"]["hip"]
    return people.dima_bed(hx, hy, .66, expr, roll, sit, t=t, cover=cover)


def frame_s03(t):
    """«Письмо начальнику, оплатить свет»: Дима лёг и ворочается, над ним выскакивает облако с конвертом, на «свет» — с лампочкой."""
    a, b = T0("s03"), T1("s03")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    roll = .5 + .5 * math.sin(math.pi * ramp(t, a, b - a) * 2)
    f = lying(P, t, "stare73", roll=roll)
    hx, hy = f["head"]
    cx, cy = A["stand"][0] + 30, A["stand"][1]
    o.append(cat(cx, cy, .5, t, dict(look=(-.9, -.2), perk=.6, blink=1.0 if (t * 2) % 3 < .1 else 0)))
    o.append(f["svg"])
    u1, u2 = ramp(t, W(12) - .05, .3), ramp(t, W(14) - .05, .3)
    w1 = 8 * math.sin(t * 6)
    o.append(cloud(hx + 230, hy - 330 + w1, "mail", u1, 1.25, t, seed=1))
    o.append(cloud(hx + 560, hy - 260 - w1, "light", u2, 1.15, t, seed=2))
    layout.prop("облака с делами", (hx + 60, hy - 450, hx + 720, hy - 150))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(14), 6)
    return view("".join(o), 565 + 15 * uu + dx, 990 + dy, .98 + .05 * uu, 0, t=t)


def frame_s04(t):
    """«позвонить маме, и снова письмо»: облако с телефоном, на «снова письмо» конверт возвращается крупнее, Дима накрывает голову подушкой."""
    a, b = T0("s04"), T1("s04")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    again = W(19)
    cov = ramp(t, again, .35)
    f = lying(P, t, "wince" if t > again else "stare73", roll=.7, cover=.2 + .8 * cov)
    hx, hy = f["head"]
    cx, cy = A["stand"][0] + 30, A["stand"][1]
    o.append(cat(cx, cy, .5, t, dict(look=(-.9, -.3), perk=1.0, tilt=-8 * cov)))
    o.append(f["svg"])
    w1 = 8 * math.sin(t * 6)
    o.append(cloud(hx + 230, hy - 350 + w1, "mail", 1.0, 1.0, t, seed=1))
    o.append(cloud(hx + 540, hy - 300 - w1, "light", 1.0, .95, t, seed=2))
    o.append(cloud(hx + 760, hy - 470 + w1, "mom", ramp(t, W(16) - .05, .3), 1.1, t, seed=3))
    if t >= again - .05:
        k = 1.6 + .2 * bump(t, again, .04, .2)
        o.append(cloud(hx + 470, hy - 620, "mail", ramp(t, again - .05, .3), k, t, seed=4))
    layout.prop("облака с делами", (hx + 60, hy - 780, hx + 900, hy - 200))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, again, 9)
    return view("".join(o), 540 + 20 * uu + dx, 960 + dy, .98 + .05 * uu, 0, t=t)


# ───────────── почему ─────────────
def frame_s05(t):
    """«Знаешь, почему»: кот на одеяле поворачивается к Диме, над котом «?»; Дима сел и смотрит на кота."""
    a, b = T0("s05"), T1("s05")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    f = lying(P, t, "look_cat74", sit=1.0)
    turn = ease_io(ramp(t, a, .4))
    cx, cy = A["stand"][0] - 60, A["stand"][1]
    hop = bump(t, W(22), .05, .3)
    o.append(f["svg"])
    o.append(cat(cx + 90, cy - 30 * hop, .6, t, dict(look=(-.9 * (1 - turn) + .1, -.3), perk=1.0, smile=.7, tilt=10 * turn,
                                                          paw=.6 * ramp(t, W(22), .25), legs=.4 * hop)))
    o.append(fx.question(cx + 110, cy - 300, t, W(22), dur=2.0, k=1.0))
    layout.prop("кот и Дима", (A["hip"][0] - 260, cy - 420, cx + 260, FLR))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 20 * uu, 1060, 1.02 + .05 * uu, 0, t=t)


def frame_s06(t):
    """«не дают уснуть»: Дима сидит на краю кровати, смотрит в темноту, облачка висят над ним, кот рядом на одеяле."""
    a, b = T0("s06"), T1("s06")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P, 1.2)]
    f = sit_on_bed(P, t, 520, "stare73", k=.8, head_add=-.05 + .03 * math.sin(t * 3))
    fx_, fy_ = f["head"]
    o.append(cat(A["pillow"][0] + 60, A["mattress"] - 10, .5, t, dict(look=(.9, -.3), perk=.8, sleep=0)))
    o.append(f["svg"])
    sink = ramp(t, W(27), .4)
    for i, (dx_, dy_, kind) in enumerate(((-230, -260, "mail"), (60, -340, "mom"), (330, -230, "light"))):
        o.append(cloud(fx_ + dx_, fy_ + dy_ + 6 * math.sin(t * 3 + i) + 50 * sink, kind, 1.0, .95, t, seed=10 + i))
    o.append(fx.sweat(fx_ - 70, fy_ - 10, t, W(27), dur=1.0, k=1.0))
    layout.prop("облака над Димой", (fx_ - 380, fy_ - 460, fx_ + 480, fy_ - 100))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(27), 6)
    return view("".join(o), fx_ + 30 + dx, fy_ + 150 + dy, 1.0 + .06 * uu, 0, t=t)


def frame_s07(t):
    """«Голова держит их, чтобы не забыть»: Дима стоит у кровати и обеими руками держит над головой охапку облачков, качается."""
    a, b = T0("s07"), T1("s07")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    x = 640
    sway = math.sin(2 * math.pi * (t - a) / 1.1)
    probe = dstand(x, t, "strain", "d82_rest", k=.84)
    hx, hy = probe["head"]
    layout.REG["world"][:] = [q for q in layout.REG["world"] if q["kind"] != "hero"]
    top = hy - 160
    f = pose.reach(lambda arms: dstand(x + 14 * sway, t, "strain", "d82_rest", k=.84, arms=arms),
                   n=(hx + 200 + 20 * sway, top + 50), f=(hx - 175 + 20 * sway, top + 60))
    o.append(cat(A["pillow"][0] + 80, A["mattress"] - 10, .5, t, dict(look=(.8, -.6), perk=1.0, smile=.3, tail=10 * math.sin(t * 3))))
    o.append(f["svg"])
    hold = bump(t, W(29), .05, .3)
    for i, (dx_, dy_, kind) in enumerate(((-170, -20, "mail"), (160, -30, "light"), (-10, -150, "mom"), (-230, -170, "light"), (210, -180, "mail"))):
        o.append(cloud(hx + dx_ + 20 * sway, top + dy_ - 20 * hold, kind, 1.0, .8, t, seed=20 + i))
    layout.prop("Дима держит облака", camera.union([hero_box(), (hx - 330, top - 340, hx + 330, top + 60)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 10, 900, .86 + .04 * uu, 0, t=t)


def frame_s08(t):
    """«и напоминает снова и снова»: вставка — облако с конвертом крупно стучит Диме по макушке на каждом «снова», Дима морщится."""
    a, b = T0("s08"), T1("s08")
    P = room(t, "night")
    o = [P["svg"], night(P, 1.1)]
    x = 470
    knocks = [W(36), W(38)]
    kk = max(bump(t, q, .05, .22) for q in knocks)
    f = sit_on_bed(P, t, x, "wince" if kk > .1 else "stare73", k=.9, head_add=-.08 * kk)
    fx_, fy_ = f["head"]
    o.append(f["svg"])
    dn = max(bump(t, q - .08, .1, .2) for q in knocks)
    cyc = fy_ - 360 + 120 * dn
    o.append(cloud(fx_ + 40, cyc, "mail", ramp(t, a - .1, .25), 2.3, t, seed=31))
    for q in knocks:
        o.append(fx.exclaim(fx_ + 260, fy_ - 160, t, q, dur=.5, k=.8))
    layout.prop("облако с письмом", (fx_ - 230, cyc - 230, fx_ + 310, cyc + 230))
    dx, dy = fx.shake(t, knocks[0], 10)
    dx2, dy2 = fx.shake(t, knocks[1], 10)
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), fx_ + 30 + dx + dx2, fy_ - 60 + dy + dy2, 1.35 + .06 * uu, 0, t=t)


# ───────────── исследование ─────────────
def desk_scene(t, laptop=True):
    P = PL.study(t, tod="day", v=SV, laptop=laptop)
    return P


def at_desk(P, t, expr, hands=None, head_add=0.0, lean=0.0):
    cx_, cy_ = P["a"]["chair"]
    hip = cy_ - 10

    def mk(arms):
        kw = {"arms": arms} if arms else {}
        return people.dima82(cx_, hip, .78, expr, "sit_desk", t=t, feet=people.sit_kw(cx_, hip, .78)["feet"],
                             head_add=head_add, lean_add=lean, **kw)
    return pose.reach(mk, **hands) if hands else mk(None)


def frame_s09(t):
    """«Во Флориде мысли о незаконченном деле»: светлая комната, Дима-студент за ноутбуком печатает, над ним выскакивает облако с конвертом."""
    a, b = T0("s09"), T1("s09")
    P = desk_scene(t)
    A = P["a"]
    o = [P["svg"], P["fg"], chair(A["chair"][0], A["chair"][1], 1.0)]
    dx_, ty = A["desk"]
    tap = 8 * math.sin(t * 22)
    f = at_desk(P, t, "type73", hands={"n": (dx_ - 10, ty - 30 + tap), "f": (dx_ - 70, ty - 34 - tap)})
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(cloud(hx + 120, hy - 300 + 6 * math.sin(t * 4), "mail", ramp(t, W(43) - .1, .3), 1.2, t, seed=41))
    layout.prop("Дима за ноутбуком", camera.union([hero_box(), (dx_ - 300, ty - 300, dx_ + 300, FLR)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 20 * uu, 1060, 1.02 + .05 * uu, 0, t=t)


def frame_s10(t):
    """«мешали студентам работать»: Дима отвернулся от ноутбука к облаку, рука застыла над клавишами."""
    a, b = T0("s10"), T1("s10")
    P = desk_scene(t)
    A = P["a"]
    o = [P["svg"], P["fg"], chair(A["chair"][0], A["chair"][1], 1.0)]
    dx_, ty = A["desk"]
    up = ease_out(ramp(t, a, .35))
    f = at_desk(P, t, "glassy", hands={"n": (dx_ - 10, ty - 60 - 50 * up), "f": (dx_ - 80, ty - 34)}, head_add=-.18 * up)
    o.append(f["svg"])
    hx, hy = f["head"]
    for i, (ox, oy, kind) in enumerate(((-170, -300, "mail"), (130, -360, "mom"), (-20, -470, "light"))):
        o.append(cloud(hx + ox, hy + oy + 6 * math.sin(t * 4 + i), kind, ramp(t, a - .2 + .15 * i, .3), 1.0, t, seed=50 + i))
    o.append(fx.question(hx + 230, hy - 110, t, W(45), dur=1.5, k=.8))
    layout.prop("облака над студентом", (hx - 330, hy - 600, hx + 290, hy - 190))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(45), 6)
    return view("".join(o), hx + 60 + dx, hy + 180 + dy, 1.12 + .05 * uu, 0, t=t)


def sheet_list(cx, cy, k, t, rows, t0s, write=None, seed=0, rot=0.0):
    """Листок с делами: в каждой строке значок дела (конверт, лампочка, телефон) и маленький циферблат — время дела.
    rows — сколько строк видно, t0s — время появления каждой; write — (строка, u) рисуется сейчас."""
    o = [PR.paper(0, 0, 1.0, w=300, h=400, seed=seed, kind="blank")]
    for i in range(3):
        if i >= rows:
            break
        y = -120 + 115 * i
        u = clamp((t - t0s[i]) / .3) if t0s else 1.0
        if u <= 0:
            continue
        o.append(tf(ICON[KINDS[i]](.62, t, 70 + i), -80, y, u))
        o.append(line([(-20, y + 10), (-20 + 70 * u, y + 10)], 4, "#1d2448", seed=600 + i))
        cl = clamp((t - t0s[i] - .25) / .25) if t0s else 1.0
        if cl > 0:
            hh, mm = PR.clock_hm((9, 13, 19)[i], 0)
            o.append(tf(PR.clock(0, 0, 34, hh, mm, seed=80 + i), 95, y, cl))
    return tf("".join(o), cx, cy, k, rot)


def frame_s11(t):
    """«А когда они записывали, что и когда сделают»: Дима ручкой пишет на листке, на листке появляются дела и время."""
    a, b = T0("s11"), T1("s11")
    P = desk_scene(t, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"], chair(A["chair"][0], A["chair"][1], 1.0)]
    dx_, ty = A["desk"]
    t0s = [W(49), W(52), W(54)]
    sx, sy = dx_ - 20, ty - 14
    o.append(sheet_list(sx, sy, .62, t, 3, t0s, seed=3, rot=-4) if False else "")
    sx, sy = dx_ - 10, ty - 90
    o.append(sheet_list(sx, sy, .5, t, 3, t0s, seed=3, rot=-12))
    i = sum(1 for q in t0s if t >= q) - 1
    u_ = clamp((t - t0s[max(i, 0)]) / .3)
    pen_x = sx - 10 + 30 * u_ + 8 * max(i, 0)
    pen_y = sy - 60 + 58 * max(i, 0) + 4 * math.sin(t * 25)
    f = at_desk(P, t, "write", hands={"n": (pen_x, pen_y - 10)}, lean=.1)
    o.append(f["svg"])
    wx, wy = f["hold"]
    o.append(PR.pen(wx + 8, wy + 10, .9, rot=-25))
    hx, hy = f["head"]
    o.append(cloud(hx + 160, hy - 260, "mail", 1.0 - ramp(t, W(52), .3), 1.0, t, seed=61))
    layout.prop("листок с делами", (sx - 90, sy - 110, sx + 90, sy + 110))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), (hx + sx) / 2 + 20, (hy + sy) / 2 + 80, 1.22 + .06 * uu, 0, t=t)


def frame_s12(t):
    """«назойливые мысли почти пропадали»: облака над Димой лопаются одно за другим, Дима откидывается и улыбается, искры."""
    a, b = T0("s12"), T1("s12")
    P = desk_scene(t, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"], chair(A["chair"][0], A["chair"][1], 1.0)]
    dx_, ty = A["desk"]
    sx, sy = dx_ - 20, ty - 14
    paper = tf(sheet_list(0, 0, 1.0, t, 3, None, seed=3), sx, sy, .55)
    o.append(f'<g transform="translate({sx} {sy}) scale(1 .45) translate({-sx} {-sy})">{paper}</g>')
    calm = ramp(t, W(59), .4)
    f = at_desk(P, t, "relief" if calm > .3 else "focus", head_add=.12 * calm, lean=-.08 * calm)
    o.append(f["svg"])
    hx, hy = f["head"]
    pops = [W(56), W(57), W(58)]
    for i, (ox, oy, kind) in enumerate(((-170, -300, "mail"), (130, -360, "mom"), (-20, -470, "light"))):
        if t < pops[i]:
            o.append(cloud(hx + ox, hy + oy + 6 * math.sin(t * 4 + i), kind, 1.0, 1.0, t, seed=50 + i))
        else:
            o.append(fx.sparks(hx + ox, hy + oy, t, pops[i], dur=.6, k=.8, seed=i))
    o.append(cloud(hx + 40, hy - 400, "light", 1.0 - ramp(t, W(59), .25), .45, t, seed=58))
    o.append(fx.sparks(hx + 40, hy - 120, t, W(59), dur=1.0, k=1.0, seed=7))
    layout.prop("Дима за столом", camera.union([hero_box(), (hx - 330, hy - 600, hx + 290, hy - 190)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 60, hy + 200, 1.08 + .05 * uu, 0, t=t)


# ───────────── теперь ─────────────
def frame_s13(t):
    """«Поэтому теперь перед сном Дима пишет на листке»: вечер, Дима сидит на кровати и пишет на листке на колене, кот рядом смотрит."""
    a, b = T0("s13"), T1("s13")
    P = room(t, "evening")
    A = P["a"]
    o = [P["svg"], night(P, .6)]
    x = 470
    t0s = [W(65), W(66) + .1, W(67) + .1]
    probe = sit_on_bed(P, t, x, "write")
    hx, hy = probe["head"]
    layout.REG["world"][:] = [q for q in layout.REG["world"] if q["kind"] != "hero"]
    px, py = hx + 150, hy + 260
    wob = 6 * math.sin(t * 20)
    f = sit_on_bed(P, t, x, "write", hands={"n": (px + 10 + wob, py - 10), "f": (px - 60, py + 30)}, head_add=-.12)
    o.append(cat(A["pillow"][0] + 60, A["mattress"] - 10, .55, t, dict(look=(.9, .2), perk=1.0, smile=.6, tilt=6 * math.sin(t * 3))))
    o.append(f["svg"])
    o.append(sheet_list(px - 20, py + 10, .5, t, 3, t0s, seed=5, rot=-8))
    wx, wy = f["hold"]
    o.append(PR.pen(wx + 6, wy + 8, .8, rot=-30))
    o.append(fx.idea(hx + 160, hy - 150, t, W(60), dur=1.3, k=.9))
    layout.prop("Дима пишет листок", camera.union([hero_box(), (px - 100, py - 100, px + 60, py + 120)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 70, hy + 230, 1.12 + .06 * uu, 0, t=t)


def frame_s14(t):
    """«все дела и у каждого время»: вставка — листок крупно, ручка в руке дописывает дела, у каждого рисуется циферблат."""
    a, b = T0("s14"), T1("s14")
    o = [rect(-1400, -1400, 2600, 2900, "#e9dcc4"), PR.blanket(540, 1700, 3.0, w=520, h=110, seed=4, col="quilt", bump=.4)]
    t0s = [a - .5, W(69), W(72)]
    cx, cy, k = 540, 900, 2.0
    o.append(sheet_list(cx, cy, k, t, 3, t0s, seed=5, rot=-3))
    i = sum(1 for q in t0s if t >= q) - 1
    row_y = cy + (-120 + 115 * max(i, 0)) * k
    u = clamp((t - t0s[max(i, 0)]) / .5)
    tip = (cx + (-20 + 70 * u + 120 * (u > .5)) * k, row_y + 10 * k + 6 * math.sin(t * 25))
    o.append(write_hand(tip))
    layout.prop("листок с делами", (cx - 330, cy - 420, cx + 330, cy + 420))
    if t >= W(73):
        o.append(fx.sparks(cx + 200, cy + 250, t, W(73), dur=.8, k=1.0, seed=4))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 940, 1.0 + .06 * uu, -1.0 * uu, bg="#e9dcc4", t=t)


def write_hand(tip):
    """Рука с ручкой входит справа снизу, кончик ручки в tip."""
    tx, ty = tip
    o = shape(lib.band([(tx + 520, ty + 560), (tx + 210, ty + 190)], 170, 130), "#4f7bb0", "", w=5, seed=5101)
    o += shape(lib.band([(tx + 230, ty + 210), (tx + 90, ty + 70)], 120, 92), "#ecc4a2", "", w=5, seed=5102)
    o += PR.pen(tx + 40, ty + 40, 1.5, rot=-45)
    o += shape(ellipse_pts(tx + 80, ty + 74, 40, 34, 14), "#ecc4a2", "", w=4, seed=5103)
    return o


def stand_list(P, t, u=1.0):
    """Листок на тумбе."""
    sx, sy = P["a"]["stand"]
    paper = sheet_list(0, 0, 1.0, t, 3, None, seed=5)
    return f'<g transform="translate({sx + 20} {sy - 10}) scale(.62 .22)">{paper}</g>'


def frame_s15(t):
    """«Листок лежит на тумбочке, Дима спит»: ночь, листок на тумбе под лампой, Дима спит, zzz."""
    a, b = T0("s15"), T1("s15")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    o.append(stand_list(P, t))
    roll = .3 * (1 - ramp(t, W(78), .4))
    f = lying(P, t, "sleepy" if t < W(79) else "bliss", roll=roll)
    hx, hy = f["head"]
    o.append(f["svg"])
    o.append(cat(A["window"][0] + 110, A["window"][1] + 4, .4, t, dict(look=(.7, .5), perk=.6, smile=.5, tail=10 * math.sin(t * 3))))
    o.append(fx.zzz(hx + 60, hy - 170, t, W(79), k=1.1))
    sx, sy = A["stand"]
    o.append(PR.glow(sx + 30, sy - 10, 200, .4 * bump(t, W(74), .1, .6), "#fff1b0"))
    layout.prop("листок на тумбе", (sx - 110, sy - 60, sx + 130, sy + 40))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 10 * uu, 1100, .9 + .04 * uu, 0, t=t)


def frame_s16(t):
    """«а кот спит прямо на листке»: врезка — тумба крупно, кот запрыгивает и сворачивается клубком на листке (Дима спит за кадром слева)."""
    a, b = T0("s16"), T1("s16")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    o.append(stand_list(P, t))
    f = lying(P, t, "bliss", roll=0.0)
    hx, hy = f["head"]
    o.append(f["svg"])
    sx, sy = A["stand"]
    land = W(82)
    j = ease_io(ramp(t, a, land - a))
    if t < land + .15:
        x0, y0 = A["foot"][0] + 150, A["foot"][1] - 4
        x = x0 + (sx + 20 - x0) * j
        y = y0 + (sy - y0) * j - 200 * math.sin(math.pi * j)
        o.append(cat(x, y, .5, t, dict(look=(.8, .3), legs=1.0 if j < 1 else 0.0, perk=1.0, smile=.6)))
    else:
        sl = ramp(t, W(84), .4)
        o.append(CT.curl(sx + 20, sy - 4, .5, dict(sleep=sl, smile=.5, blink=sl), t))
        o.append(fx.zzz(sx - 40, sy - 160, t, W(85), k=.8))
    o.append(fx.zzz(hx + 60, hy - 170, t, a - 1.0, k=1.0))
    layout.prop("кот на листке", (sx - 130, sy - 200, sx + 150, sy + 40))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 960 - 20 * uu, 1060, 2.2 + .12 * uu, 0, t=t)


# ───────────── призыв ─────────────
def frame_s17(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает к нему."""
    return cta_code(t, T0("s17"), T1("s17"))


def frame_s17b(t):
    """«мешают уснуть дела на завтра»: ночь, Дима спокойно спит, кот клубком на листке приоткрывает глаз и смотрит на зрителя."""
    a, b = T0("s17b"), T1("s17b")
    P = room(t, "night")
    A = P["a"]
    o = [P["svg"], night(P)]
    o.append(stand_list(P, t))
    f = lying(P, t, "bliss", roll=0.0)
    hx, hy = f["head"]
    o.append(f["svg"])
    sx, sy = A["stand"]
    eye = bump(t, a + .4, .2, 1.0)
    o.append(CT.curl(sx + 20, sy - 4, .5, dict(sleep=1 - eye, smile=.6, look=(-.3, .3)), t))
    o.append(fx.zzz(hx + 60, hy - 170, t, a - 1.0, k=1.0))
    o.append(fx.heart(sx - 20, sy - 200, t, a + .5, dur=1.2, k=.8))
    layout.prop("кот на листке", (sx - 130, sy - 200, sx + 150, sy + 40))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 10 * uu, 1080, .9 + .04 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
