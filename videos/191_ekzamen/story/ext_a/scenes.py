"""Рилс 191 «УЧИЛ НЕДЕЛЮ, НА ЭКЗАМЕНЕ ПУСТО»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: аудитория — комната со столом кита днём (парта, окно с подоконником, где сидит кот), дом — та же комната вечером
(другой вариант), коридор у аудитории со скамьёй (два варианта: «наш» и чикагский). Голова пустая — облачко мысли без
ничего; тревога — грозовая туча, которая выталкивает билеты из облака памяти; страхи на листке — значки (сердце, капля,
пустое облачко), без мелкого текста."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from lib import ease_in  # noqa: E402
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402
from studio_props import speech, badges  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
EV = 4                        # аудитория: стол справа, окно справа, стул слева
HV = 2                        # дом вечером
CV, CV2 = 0, 1                # коридоры: наш и чикагский


# ───────────── общее ─────────────
def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def drop_hero():
    layout.REG["world"][:] = [q for q in layout.REG["world"] if q["kind"] != "hero"]


def ticket(x, y, k=1.0, rot=0.0, seed=0, kind="lines"):
    """Билет: листок с линиями (без букв), центр (x, y)."""
    return PR.paper(x, y, k, rot, w=120, h=160, seed=seed, kind=kind)


def ticket_stack(x, y, k=1.0, n=5, seed=0):
    """Веер билетов на столе (центр низа)."""
    o = []
    for i in range(n):
        o.append(f'<g transform="translate({x + (i - n / 2) * 22 * k:.1f} {y - 10 * k:.1f}) scale(1 .35)">{ticket(0, 0, k * .9, -14 + 7 * i, seed=seed + i)}</g>')
    return "".join(o)


def exam_room(t):
    P = PL.study(t, tod="day", v=EV, laptop=False)
    dx_, ty = P["a"]["desk"]
    P["svg"] += ticket_stack(dx_ + 120, ty - 4, 1.0, 4, seed=30)
    return P


def home_room(t):
    return PL.study(t, tod="evening", v=HV, laptop=False)


def evening(P):
    sx, sy = P["a"]["desk"]
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .14) + PR.glow(sx + 230, sy - 200, 420, .45, "#ffd58a")


def at_desk(P, t, expr, hands=None, head_add=0.0, lean=0.0, k=.78):
    cx_, cy_ = P["a"]["chair"]
    hip = cy_ - 10

    def mk(arms):
        kw = {"arms": arms} if arms else {}
        return people.dima82(cx_, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(cx_, hip, k)["feet"],
                             head_add=head_add, lean_add=lean, **kw)
    return pose.reach(mk, **hands) if hands else mk(None)


def sill_cat(P, t, st=None, k=.5):
    """Кот сидит на подоконнике аудитории."""
    wx, wy = P["a"]["window"]
    s = dict(look=(-.8, .2), perk=.6, smile=.4, tail=10 * math.sin(t * 3))
    s.update(st or {})
    return cat(wx - 10, wy + 6, k, t, s), (wx - 10 - 110 * k / .5, wy - 200 * k / .5, wx - 10 + 110 * k / .5, wy + 10)


def empty_cloud(x, y, u, k=1.0, seed=0):
    return PR.thought_cloud(x, y, k, w=260, h=170, u=u, seed=seed)


def memory_cloud(x, y, k, t, push=0.0, seed=0, grab=None):
    """Облако памяти с билетами; push 0…1 — туча вползает справа и выталкивает билеты влево и вниз.
    grab — (u, x, y): один билет уезжает к руке."""
    inner = []
    for i, (bx, by, r) in enumerate(((-70, -5, -10), (0, 10, 4), (70, -8, 12))):
        p = clamp(push * 1.6 - .3 * i)
        inner.append(ticket(bx - 150 * p, by + 140 * p * p, .55, r - 50 * p, seed=40 + i))
    o = PR.thought_cloud(x, y, k, w=300, h=200, seed=seed, inner="".join(inner))
    if push > 0:
        o += PR.storm(x + 320 * k * (1 - push) + 40 * k, y + 80 * k, 360 * k, 190 * k, seed=seed + 2, flash=.3 * bump(push, .9, .05, .2))
    return o


def bench_sit(P, t, x, expr, k=.8, hands=None, head_add=0.0, lean=0.0):
    """Дима сидит на скамье коридора; hands — цели рук."""
    _, sy = PR.bench_seat(x, FLR, .9)
    hip = sy - 40

    def mk(arms):
        kw = {"arms": arms} if arms else {}
        return people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(x, hip, k)["feet"], head_add=head_add,
                             lean_add=lean, **kw)
    return pose.reach(mk, **hands) if hands else mk(None)


def corridor(t, v=CV):
    return PL.corridor(t, tod="day", v=v, number="")


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Аудитория: Дима за партой с билетом, вздрагивает (в кадре 0 уже движется), над головой выскакивает пустое облако; кот на подоконнике."""
    P = exam_room(t)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    c, s = sill_cat(P, t, dict(look=(-.9, .1), perk=1.0, smile=.0, tilt=8 * math.sin(t * 5), legs=.4 * bump(t, .05, .05, .35)))
    o.append(c)
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    dx_, ty = A["desk"]
    jolt = bump(t, -.05, .05, .4)
    tr = 6 * math.sin(t * 30)
    f = at_desk(P, t, "panic82", hands={"n": (dx_ - 100 + tr, ty - 90 - 30 * jolt), "f": (dx_ - 170 - tr, ty - 80 - 30 * jolt)},
                head_add=.06 * jolt + .02 * math.sin(t * 9), lean=-.08 * jolt)
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    o.append(ticket(wx + 10, wy - 30 + tr, 1.25, -8 + 3 * math.sin(t * 20), seed=3))
    u = clamp((t + .35) / .35)
    cx, cy = hx + 330, hy - 170 + 8 * math.sin(t * 4)
    o.append(empty_cloud(cx, cy, u, 1.25, seed=1))
    o.append(fx.sweat(hx - 90, hy - 20, t, -.5, dur=9.0, k=1.0))
    o.append(fx.question(cx, cy + 10, t, -.3, dur=9.0, k=.9))
    if mark:
        layout.prop("Дима с билетом и пустое облако", camera.union([hero_box(), (cx - 180, cy - 120, cx + 180, cy + 110)]))
    return "".join(o)


HOOK_CAM = (560, 930, 1.18)


def frame_s01(t):
    """ХУК: Дима за партой с билетом, над головой пустое облако."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s19(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0, камера разгоняется к первому кадру."""
    tt = t - T1("s19")
    return loop_view(hook_body(tt, mark=False), t, T0("s19"), T1("s19"), HIT, *HOOK_CAM)


# ───────────── боль ─────────────
def frame_s02(t):
    """«учил билеты семь дней»: вечер дома, Дима за столом листает стопку билетов, «7» выскакивает на «семь»."""
    a, b = T0("s02"), T1("s02")
    P = home_room(t)
    A = P["a"]
    o = [P["svg"], evening(P), chair(A["chair"][0], A["chair"][1], 1.0)]
    dx_, ty = A["desk"]
    o.append(ticket_stack(dx_ - 40, ty - 4, 1.4, 6, seed=50))
    flip = ((t - a) * 3.0) % 1.0
    f = at_desk(P, t, "focus", hands={"n": (dx_ - 120 + 40 * flip, ty - 130 - 30 * math.sin(math.pi * flip)), "f": (dx_ - 170, ty - 120)})
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    o.append(ticket(wx + 10, wy - 25, 1.2, -10 + 30 * flip, seed=7))
    o.append(fx.spring_in(text("7", 0, 0, 250 * (1 + .25 * bump(t, W(3), .04, .2)), fill="#f2c14e", stroke="#111", sw=14), hx + 330, hy + 80, t, W(3)))
    layout.add("text", (hx + 230, hy - 60, hx + 430, hy + 180), "7")
    layout.prop("Дима с билетами", camera.union([hero_box(), (dx_ - 200, ty - 200, dx_ + 100, ty + 20)]), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 100, hy + 260, 1.12 + .06 * uu, 0, t=t)


def frame_s03(t):
    """«а на экзамене в голове пусто»: аудитория, Дима переворачивает билет, на «пусто» над ним пустое облако и «?»."""
    a, b = T0("s03"), T1("s03")
    P = exam_room(t)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    c, _ = sill_cat(P, t, dict(look=(-.9, .1), perk=.8))
    o.append(c)
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    dx_, ty = A["desk"]
    turn = ease_io(ramp(t, W(6), .35))
    empty = W(10)
    f = at_desk(P, t, "glassy" if t >= empty else "focus", hands={"n": (dx_ - 100, ty - 90), "f": (dx_ - 170, ty - 80)},
                head_add=-.06 * ramp(t, empty, .3))
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    sx = 1 - 2 * turn if turn < .5 else 2 * turn - 1
    o.append(f'<g transform="translate({wx + 10:.1f} {wy - 30:.1f}) scale({max(.05, abs(sx)):.3f} 1) translate({-(wx + 10):.1f} {-(wy - 30):.1f})">'
             f'{ticket(wx + 10, wy - 30, 1.25, -8, seed=3)}</g>')
    cx, cy = hx + 330, hy - 190 + 6 * math.sin(t * 4)
    o.append(empty_cloud(cx, cy, ramp(t, empty - .05, .3), 1.4, seed=2))
    o.append(fx.question(cx, cy + 10, t, empty + .1, dur=2.0, k=1.0))
    layout.prop("Дима и пустое облако", camera.union([hero_box(), (cx - 200, cy - 140, cx + 200, cy + 120)]))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, empty, 8)
    return view("".join(o), hx + 120 + dx, hy + 150 + dy, 1.05 + .07 * uu, 0, t=t)


def frame_s04(t):
    """«Руки потеют, сердце стучит»: крупно по пояс, билет в руках, капли пота с рук, сердце на груди бьётся."""
    a, b = T0("s04"), T1("s04")
    P = exam_room(t)
    A = P["a"]
    o = [P["svg"], P["fg"], chair(A["chair"][0], A["chair"][1], 1.0)]
    dx_, ty = A["desk"]
    tr = 5 * math.sin(t * 28)
    f = at_desk(P, t, "scared", hands={"n": (dx_ - 100 + tr, ty - 80), "f": (dx_ - 170 - tr, ty - 70)}, head_add=.02 * math.sin(t * 8))
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    o.append(ticket(wx + 10, wy - 30 + tr, 1.25, -8, seed=3))
    for i, q in enumerate((W(12), W(12) + .45, W(12) + .9, W(16))):
        o.append(fx.sweat(wx - 40 + 50 * (i % 2), wy + 20 + 10 * i, t, q, dur=.9, k=.9))
    beats = [W(13), W(14), W(14) + .45, W(16) + .2, W(17) + .1]
    beat = max(bump(t, q, .05, .22) for q in beats)
    hcx, hcy = hx + 90, hy + 190
    o.append(PR.heart(hcx, hcy, 1.1 * ramp(t, W(13) - .1, .2), beat=beat, seed=4) if t >= W(13) - .1 else "")
    layout.prop("Дима с билетом", camera.union([hero_box(), (wx - 80, wy - 140, wx + 100, wy + 80)]))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(13), 5)
    return view("".join(o), hx + 60 + dx, hy + 220 + dy, 1.55 + .07 * uu, 0, t=t)


def frame_s05(t):
    """«одна мысль: «Я завалю»»: Дима хватается за голову, пузырь «Я завалю» выскакивает."""
    a, b = T0("s05"), T1("s05")
    P = exam_room(t)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    c, _ = sill_cat(P, t, dict(look=(-.9, .1), perk=1.0, smile=0.0))
    o.append(c)
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    dx_, ty = A["desk"]
    o.append(ticket(dx_ - 80, ty - 6, 1.0, 0, seed=3, kind="lines") if False else "")
    probe = at_desk(P, t, "panic82")
    hx, hy = probe["head"]
    drop_hero()
    grab = ease_out(ramp(t, W(19), .3))
    sway = 8 * math.sin(t * 7)
    f = at_desk(P, t, "panic82", hands={"n": (dx_ - 120 + sway, ty - 40),
                                         "f": (hx - 20 + (dx_ - 210 - hx + 20) * (1 - grab) + sway, hy - 110 + (ty - 140 - hy + 110) * (1 - grab))},
                head_add=.05 * math.sin(t * 7))
    o.append(f["svg"])
    o.append(f'<g transform="translate({dx_ - 60} {ty - 6}) scale(1 .35)">{ticket(0, 0, 1.2, 6, seed=3)}</g>')
    hx, hy = f["head"]
    k = 1 + .15 * bump(t, W(21), .04, .2)
    bx, by = hx + 190, hy - 300
    o.append(tf(speech.bubble(0, 0, 520, 230, ramp(t, W(20) - .1, .3), "Я завалю", tail=(-120, 110), size=80), bx, by, k))
    layout.add("text", (bx - 260, by - 115, bx + 260, by + 115), "Я завалю")
    layout.prop("Дима и мысль", camera.union([hero_box(), (bx - 260, by - 115, bx + 260, by + 115)]), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(21), 9)
    return view("".join(o), hx + 150 + dx, hy + 130 + dy, 1.0 + .06 * uu, 0, t=t)


# ───────────── почему ─────────────
def frame_s06(t):
    """«Знаешь, почему»: коридор, Дима на скамье поник, кот рядом поднимает лапу, «?» над котом."""
    a, b = T0("s06"), T1("s06")
    P = corridor(t)
    A = P["a"]
    o = [P["svg"]]
    bx, _ = A["bench"]
    _, sy = PR.bench_seat(bx, FLR, .9)
    f = bench_sit(P, t, bx + 40, "upset", head_add=-.08 + .02 * math.sin(t * 3))
    o.append(f["svg"])
    cx, cy = bx - 170, sy + 40
    hop = bump(t, W(22), .05, .3)
    o.append(cat(cx, cy - 30 * hop, .6, t, dict(look=(.8, -.3), perk=1.0, smile=.6, tilt=8, paw=.7 * ramp(t, W(22), .25), legs=.4 * hop)))
    o.append(fx.question(cx + 10, cy - 330, t, W(22), dur=2.2, k=1.0))
    layout.prop("Дима и кот на скамье", camera.union([hero_box(), (cx - 130, cy - 300, cx + 130, cy)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), bx + 60 + 10 * uu, 1100, 1.08 + .06 * uu, 0, t=t)


def frame_s07(t):
    """«Тревога занимает ту самую память»: Дима стоит, над ним облако с билетами, грозовая туча вползает и выталкивает билеты."""
    a, b = T0("s07"), T1("s07")
    P = corridor(t)
    A = P["a"]
    o = [P["svg"]]
    bx, _ = A["bench"]
    o.append(cat(bx + 60, FLR - 200, .5, t, dict(look=(.8, -.6), perk=1.0, smile=.0, tail=10 * math.sin(t * 3))))
    push = ease_io(ramp(t, W(28), .9))
    f = stand(560, t, "scared" if push > .3 else "puzzled82", "d82_look_up", k=.84, fl=FLR, head_add=.04 * math.sin(t * 5))
    o.append(f["svg"])
    hx, hy = f["head"]
    cx_, cy_ = hx + 90, hy - 330
    o.append(memory_cloud(cx_, cy_, 1.4, t, push=push, seed=5))
    o.append(fx.sweat(hx - 80, hy - 10, t, W(28) + .3, dur=1.2, k=1.0))
    layout.prop("Дима и облако памяти", camera.union([hero_box(), (cx_ - 280, cy_ - 200, cx_ + 330, cy_ + 180)]))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(28), 6)
    return view("".join(o), hx + 30 + dx, hy + 260 + dy, .95 + .05 * uu, 0, t=t)


def frame_s08(t):
    """«которой нужно вспоминать ответ»: ближе, Дима тянется к билету в облаке, туча накрывает, билет выскальзывает вниз."""
    a, b = T0("s08"), T1("s08")
    P = corridor(t)
    o = [P["svg"]]
    probe = stand(560, t, "strain", "d82_rest", k=.84, fl=FLR)
    hx, hy = probe["head"]
    drop_hero()
    cx_, cy_ = hx + 260, hy - 300
    slip = ease_in(ramp(t, W(35), .5))
    tx, ty = cx_ + 60 - 30 * slip, cy_ + 20 + 700 * slip
    reach = ease_out(ramp(t, a, .5))
    f = pose.reach(lambda arms: stand(560, t, "strain", "d82_rest", k=.84, fl=FLR, arms=arms),
                   f=(hx + 80 + (tx - hx - 80) * reach * (1 - slip), hy - 60 + (ty + 60 - hy) * reach * (1 - slip)))
    o.append(f["svg"])
    o.append(memory_cloud(cx_, cy_, 1.5, t, push=1.0, seed=5))
    o.append(ticket(tx, ty, .9, 20 * slip + 6 * math.sin(t * 8), seed=41))
    layout.prop("Дима и облако с тучей", camera.union([hero_box(), (cx_ - 260, cy_ - 200, cx_ + 330, cy_ + 180)]))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(35), 6)
    return view("".join(o), hx + 150 + dx, hy + 60 + dy, 1.12 + .05 * uu, 0, t=t)


# ───────────── исследование ─────────────
def frame_s09(t):
    """«В Чикаго студенты перед экзаменом»: другой коридор, Дима-студент садится на скамью и достаёт листок, над ним тучка."""
    a, b = T0("s09"), T1("s09")
    P = corridor(t, CV2)
    A = P["a"]
    o = [P["svg"]]
    bx, _ = A["bench"]
    sheet_u = ramp(t, W(38) - .1, .3)
    f = bench_sit(P, t, bx - 40, "puzzled82", hands={"n": (bx + 160, 1080 + 40 * (1 - sheet_u)), "f": (bx + 100, 1110)})
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    o.append(tf(PR.paper(0, 0, 1.0, -8, w=150, h=200, seed=60, kind="blank"), wx + 20, wy - 40, sheet_u))
    o.append(PR.storm(hx + 30, hy - 170 + 6 * math.sin(t * 4), 300, 160, sx=ramp(t, a - .2, .3), sy=ramp(t, a - .2, .3), seed=61))
    layout.prop("студент с листком", camera.union([hero_box(), (hx - 150, hy - 340, hx + 200, hy - 170)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), bx + 20, 1060, 1.05 + .06 * uu, 0, t=t)


def fear_sheet(cx, cy, k, t, t0s, seed=0, rot=0.0):
    """Листок страхов: в каждой строке значок страха (сердце, капля пота, пустое облачко) и линия-запись."""
    o = [PR.paper(0, 0, 1.0, w=300, h=400, seed=seed, kind="blank")]
    for i in range(3):
        y = -120 + 115 * i
        u = clamp((t - t0s[i]) / .3) if t0s else 1.0
        if u <= 0:
            continue
        icon = (PR.heart(0, 0, .45, seed=70) if i == 0 else
                PR.sweat(0, 0, .9) if i == 1 else PR.thought_cloud(0, 0, .3, w=200, h=140, seed=71))
        o.append(tf(icon, -90, y, u))
        o.append(line([(-30, y + 10), (-30 + 140 * u, y + 10)], 4, "#1d2448", seed=600 + i))
    return tf("".join(o), cx, cy, k, rot)


def frame_s10(t):
    """«десять минут писали на листке, чего боятся»: ближе, Дима пишет на листке на колене, «10», тучка уходит в листок."""
    a, b = T0("s10"), T1("s10")
    P = corridor(t, CV2)
    A = P["a"]
    o = [P["svg"]]
    bx, _ = A["bench"]
    t0s = [W(43), W(45), W(46) + .1]
    probe = bench_sit(P, t, bx - 40, "write")
    hx, hy = probe["head"]
    drop_hero()
    px, py = hx + 150, hy + 270
    wob = 6 * math.sin(t * 20)
    f = bench_sit(P, t, bx - 40, "write", hands={"n": (px + 20 + wob, py - 10), "f": (px - 60, py + 30)}, head_add=-.12)
    o.append(f["svg"])
    o.append(fear_sheet(px - 10, py + 10, .5, t, t0s, seed=5, rot=-8))
    wx, wy = f["hold"]
    o.append(PR.pen(wx + 6, wy + 8, .8, rot=-30))
    go = ease_in(ramp(t, W(46), .7))
    s_ = 1 - .85 * go
    o.append(PR.storm(hx + 30 + (px - hx - 30) * go, hy - 170 + (py - hy + 130) * go, 300, 160, sx=s_, sy=s_, seed=61))
    if t >= W(41):
        o.append(fx.spring_in(text("10", 0, 0, 200 * (1 + .25 * bump(t, W(41), .04, .2)), fill="#f2c14e", stroke="#111", sw=12),
                              hx - 230, hy - 120, t, W(41)))
        layout.add("text", (hx - 350, hy - 220, hx - 110, hy - 20), "10")
    o.append(fx.sparks(px, py, t, W(47) + .1, dur=.8, k=.9, seed=3))
    layout.prop("листок страхов", (px - 100, py - 100, px + 90, py + 120))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 40, hy + 180, 1.35 + .06 * uu, 0, t=t)


def frame_s11(t):
    """«И сдавали лучше»: аудитория, Дима у парты отдаёт билет, зелёная галочка и искры."""
    a, b = T0("s11"), T1("s11")
    P = exam_room(t)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dx_, ty = A["desk"]
    give = ease_out(ramp(t, a, .4))
    f = pose.reach(lambda arms: stand(380, t, "proud82", "d82_rest", k=.84, fl=FLR, arms=arms), n=(dx_ - 120 + 80 * give, ty - 60))
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    o.append(ticket(wx + 20, wy - 10, 1.1, 10, seed=3))
    o.append(badges.check_stamp(wx + 140, wy - 170, ramp(t, W(50) - .05, .3), t))
    o.append(fx.sparks(wx + 140, wy - 170, t, W(50), dur=.9, k=1.2, seed=5))
    layout.prop("Дима отдаёт билет", camera.union([hero_box(), (wx - 60, wy - 280, wx + 260, wy + 90)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1020, 1.0 + .05 * uu, 0, t=t)


def frame_s12(t):
    """«чем те, кто просто сидел и ждал»: коридор, Дима просто ждёт на скамье, нога дёргается, туча растёт."""
    a, b = T0("s12"), T1("s12")
    P = corridor(t)
    A = P["a"]
    o = [P["svg"]]
    bx, _ = A["bench"]
    f = bench_sit(P, t, bx, "stare73", head_add=.03 * math.sin(t * 2), hands={"n": (bx + 160, 1270 + 8 * math.sin(t * 24)), "f": (bx + 110, 1280)})
    o.append(f["svg"])
    hx, hy = f["head"]
    grow = .6 + .5 * ramp(t, a, b - a) + .15 * bump(t, W(57), .05, .3)
    o.append(PR.storm(hx + 20, hy - 160, 340, 180, sx=grow, sy=grow, seed=62, flash=bump(t, W(57), .05, .3)))
    o.append(fx.sweat(hx - 80, hy - 10, t, W(55), dur=1.2, k=1.0))
    layout.prop("Дима ждёт под тучей", camera.union([hero_box(), (hx - 230, hy - 330, hx + 260, hy - 150)]))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(57), 6)
    return view("".join(o), bx + 120 + dx, 1080 + dy, 1.08 + .06 * uu, 0, t=t)


# ───────────── теперь ─────────────
def frame_s13(t):
    """«Поэтому теперь перед экзаменом»: коридор, Дима на скамье достаёт листок и ручку, лампочка-идея, кот рядом."""
    a, b = T0("s13"), T1("s13")
    P = corridor(t)
    A = P["a"]
    o = [P["svg"]]
    bx, _ = A["bench"]
    _, sy = PR.bench_seat(bx, FLR, .9)
    up = ease_out(ramp(t, a, .4))
    f = bench_sit(P, t, bx + 40, "calm_smile", hands={"n": (bx + 230, 1190 - 40 * up), "f": (bx + 170, 1210 - 30 * up)})
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    o.append(PR.paper(wx + 40, wy - 30, .9, -6, w=150, h=200, seed=63, kind="blank"))
    o.append(PR.pen(wx - 30, wy - 30, .7, rot=-30))
    cx, cy = bx - 170, sy + 40
    o.append(cat(cx, cy, .6, t, dict(look=(.8, -.2), perk=1.0, smile=1.0, tail=12 * math.sin(t * 3), paw=.5 * bump(t, W(58), .1, .6))))
    o.append(fx.idea(hx + 20, hy - 220, t, W(58), dur=1.4, k=1.0))
    layout.prop("Дима с листком и кот", camera.union([hero_box(), (cx - 130, cy - 300, cx + 130, cy)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), bx + 70, 1100, 1.1 + .06 * uu, 0, t=t)


def write_hand(tip):
    """Рука с ручкой входит справа снизу, кончик ручки в tip."""
    tx, ty = tip
    o = shape(lib.band([(tx + 520, ty + 560), (tx + 210, ty + 190)], 170, 130), "#4f7bb0", "", w=5, seed=5101)
    o += shape(lib.band([(tx + 230, ty + 210), (tx + 90, ty + 70)], 120, 92), "#ecc4a2", "", w=5, seed=5102)
    o += PR.pen(tx + 40, ty + 40, 1.5, rot=-45)
    o += shape(ellipse_pts(tx + 80, ty + 74, 40, 34, 14), "#ecc4a2", "", w=4, seed=5103)
    return o


def frame_s14(t):
    """«Дима выписывает все страхи на листок»: вставка — листок крупно, рука пишет, в строках значки страхов; кот кладёт лапу на край."""
    a, b = T0("s14"), T1("s14")
    o = [rect(-1400, -1400, 2600, 2900, "#e8dfcf")]
    t0s = [a - .4, W(64), W(65)]
    cx, cy, k = 540, 920, 2.0
    o.append(fear_sheet(cx, cy, k, t, t0s, seed=6, rot=-3))
    i = sum(1 for q in t0s if t >= q) - 1
    row_y = cy + (-120 + 115 * max(i, 0)) * k
    u = clamp((t - t0s[max(i, 0)]) / .5)
    tip = (cx + (-30 + 140 * u) * k, row_y + 10 * k + 6 * math.sin(t * 25))
    o.append(write_hand(tip))
    layout.prop("листок страхов", (cx - 330, cy - 420, cx + 330, cy + 420))
    o.append(fx.sparks(cx - 120, cy + 330, t, W(67), dur=.8, k=1.0, seed=4))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 960, 1.0 + .06 * uu, -1.0 * uu, bg="#e8dfcf", t=t)


def frame_s15(t):
    """«Листок в кармане, Дима спокойно рассказывает билет»: аудитория, Дима прячет листок в карман и рассказывает с билетом в руке."""
    a, b = T0("s15"), T1("s15")
    P = exam_room(t)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    c, _ = sill_cat(P, t, dict(look=(-.9, .2), smile=.8, perk=.8))
    o.append(c)
    talk = t >= W(71)
    if not talk:
        f = stand(400, t, "calm_smile", "d82_pocket", k=.86, fl=FLR)
        o.append(f["svg"])
    else:
        f = stand(400, t, "calm_smile", "x82_show", k=.86, fl=FLR, head_add=.03 * math.sin(t * 6))
        o.append(f["svg"])
        wx, wy = f["hold"]
        o.append(ticket(wx + 10, wy - 30, 1.1, 8, seed=3))
        o.append(fx.sparks(f["head"][0] + 220, f["head"][1] - 40, t, W(73), dur=.9, k=1.0, seed=6))
    hx, hy = f["head"]
    if not talk:
        put = ease_in(ramp(t, a, W(70) + .2 - a))
        px, py = hx + 160 - 120 * put, hy + 330 + 260 * put
        o.append(tf(PR.paper(0, 0, 1.0, -20, w=150, h=200, seed=63, kind="blank"), px, py, 1 - .7 * put))
    layout.prop("Дима рассказывает билет", camera.union([hero_box(), (hx - 100, hy - 100, hx + 300, hy + 400)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1020, 1.02 + .06 * uu, 0, t=t)


def frame_s16(t):
    """«а кот подмигивает ему с подоконника»: ближе к окну, кот на подоконнике подмигивает, Дима улыбается коту."""
    a, b = T0("s16"), T1("s16")
    P = exam_room(t)
    o = [P["svg"], P["fg"]]
    wink = bump(t, W(77), .08, .5)
    c, cb = sill_cat(P, t, dict(look=(-.8, .3), smile=1.0, perk=1.0, blink_R=wink, tilt=-8 * wink), k=.62)
    o.append(c)
    f = stand(320, t, "calm_smile", "x82_show", k=.86, fl=FLR, head_add=.04 * wink)
    o.append(f["svg"])
    wx, wy = f["hold"]
    o.append(ticket(wx + 10, wy - 30, 1.1, 8, seed=3))
    o.append(fx.heart(cb[0] + 60, cb[1] - 60, t, W(78), dur=1.2, k=.9))
    layout.prop("кот на подоконнике и Дима", camera.union([hero_box(), cb]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600 + 20 * uu, 960, 1.12 + .07 * uu, 0, t=t)


# ───────────── призыв ─────────────
def frame_s17(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает к нему."""
    return cta_code(t, T0("s17"), T1("s17"))


def frame_s18(t):
    """«на экзамене пропадает всё, что учил»: аудитория, Дима спокойно рассказывает, кот на подоконнике машет хвостом."""
    a, b = T0("s18"), T1("s18")
    P = exam_room(t)
    o = [P["svg"], P["fg"]]
    c, cb = sill_cat(P, t, dict(look=(-.6, .4), smile=1.0, perk=.8, tail=16 * math.sin(t * 4)), k=.55)
    o.append(c)
    gest = bump(t, W(89), .1, .5)
    f = stand(400, t, "calm_smile", "x82_show", k=.86, fl=FLR, head_add=.03 * math.sin(t * 5) + .04 * gest)
    o.append(f["svg"])
    wx, wy = f["hold"]
    o.append(ticket(wx + 10, wy - 30, 1.1, 8 - 6 * gest, seed=3))
    o.append(fx.sparks(f["head"][0] + 200, f["head"][1] - 60, t, W(89), dur=.9, k=1.0, seed=8))
    layout.prop("Дима и кот", camera.union([hero_box(), cb]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 580, 1000, 1.0 + .05 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
