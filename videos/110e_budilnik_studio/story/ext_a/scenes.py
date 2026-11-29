"""Рилс 110e «Первый будильник» (пилот 4 студии): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время —
только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Все интерьеры — обставленные места кита (places): спальня v2, коридор аудитории, комната со столом, кухня с окном на улицу."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import alarm as AL  # noqa: E402
import places as PL  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
BV = 2                        # вариант спальни: окно справа от кровати, тумба и дверь справа


def room(t, tod="morning", **kw):
    """Спальня рилса и её якоря."""
    return PL.bedroom(t, tod=tod, v=BV, **kw)


def dusk(P, u=1.0):
    """Вечер: комната темнеет (лампа на тумбе уже горит), окно и лампа остаются тёплыми."""
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .32 * u) + PR.glow(P["a"]["stand"][0] - 50, P["a"]["stand"][1] - 360, 380, .55 * u, "#ffd58a")


def dstand(x, t, expr="proud82", pose_="d82_rest", k=.82, lift=0.0, **kw):
    """Дима стоя на полу мест кита (FLOOR 1500), lift — подскок."""
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


def HIPY(k):
    """Таз стоящего/идущего Димы на полу мест кита."""
    return FLR - (people.LEG_LEN - 12) * k - 6


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def ring_lines(cx, cy, size, t, amp=1.0):
    return AL.ring_marks(cx, cy, size, t=t, amp=amp)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Утро: будильник на тумбе звенит, Дима уже выпрыгнул из кровати и стоит (подскок), кот на подушке смотрит на будильник."""
    P = room(t, "morning")
    a = P["a"]
    o = [P["svg"], P["fg"]]
    sx, sy = a["stand"]
    ring = 1.0
    o.append(AL.alarm(sx, sy - 120, 120, hh=7, mm=0, ring=ring, t=t, uid="alh"))
    o.append(ring_lines(sx, sy - 120, 120, t))
    o.append(cat(a["pillow"][0] + 30, a["mattress"] - 18, .5, t, dict(look=(.9, -.3), perk=1.0, smile=.6, tilt=6 * math.sin(t * 4))))
    u = ease_out(clamp((t + .3) / .55))                         # уже летит из кровати в кадре 0
    x = 560 + 160 * u
    lift = 150 * math.sin(math.pi * clamp((t + .3) / .6)) + 30 * bump(t, HIT, .05, .25)
    f = dstand(x, t, "wow82", "d82_one", k=.8, lift=lift, head_add=.06 * math.sin(t * 9))
    o.append(f["svg"])
    o.append(fx.exclaim(f["head"][0] + 150, f["head"][1] - 120, t, -1.0, dur=9.0, k=.8))
    if mark:
        layout.prop("Дима с будильником", camera.union([hero_box(), (sx - 160, sy - 300, sx + 160, sy)]))
    return "".join(o)


def frame_s01(t):
    """ХУК: будильник звенит, Дима сразу вскочил с кровати, кот на подушке."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 580, 870, .92, 0, dx=dx, dy=dy)


def frame_s17(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0, камера разгоняется к первому кадру."""
    tt = t - T1("s17")
    return loop_view(hook_body(tt), t, T0("s17"), T1("s17"), HIT, 580, 870, .92)


def frame_s02(t):
    """«будильника»: Дима ладонью гасит будильник на тумбе, кот на подушке тянется лапой."""
    a, b = T0("s02"), T1("s02")
    P = room(t, "morning")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    sx, sy = A["stand"]
    hit = bump(t, W(5) + .1, .06, .25)
    size = 120
    off = t > W(5) + .12
    o.append(AL.alarm(sx, sy - 120, size, hh=7, mm=0, ring=0.0 if off else 1.0, t=t, press=hit, uid="al2"))
    if not off:
        o.append(ring_lines(sx, sy - 120, size, t))
    btn = (sx, sy - 120 - size + 12 * hit * size / 200)
    reach = ease_out(ramp(t, a - .1, W(5) + .1 - a + .1))
    tgt = (btn[0] - 160 * (1 - reach), btn[1] - 60 * (1 - reach))
    f = pose.reach(lambda arms: dstand(sx - 250, t, "proud82" if off else "rush82", "d82_rest", k=.84, arms=arms), n=tgt)
    o.append(f["svg"])
    if off:
        o.append(fx.sparks(sx, sy - 260, t, W(5) + .12, dur=.8, k=.8, seed=2))
    layout.prop("будильник", (sx - 150, sy - 290, sx + 150, sy))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(5) + .1, 7)
    return view("".join(o), 820 + dx, 800 + dy, 1.0 + .05 * u, 0, t=t)


# ───────────── боли ─────────────
def press_hand(bx, by, u):
    """Рука снизу справа жмёт кнопку (u 0 — у края, 1 — палец на кнопке): рукав, кисть, палец."""
    sx, sy = 1300, 80
    tx, ty = sx + (bx - sx) * u, sy + (by - sy) * u
    o = shape(lib.band([(sx + 260, sy - 300), (tx + 150, ty - 120)], 170, 130), "#4f7bb0", "", w=5, seed=5101)
    o += shape(lib.band([(tx + 170, ty - 150), (tx + 20, ty - 20)], 120, 80), "#ecc4a2", "", w=5, seed=5102)
    o += shape(ellipse_pts(tx + 8, ty - 8, 40, 46, 14), "#f7ddd0", "", w=4, seed=5103)
    return o


def corridor_extra(P, t, v=1):
    """Обстановка коридора гуще: листки на доске, плакаты, вешалка с куртками, второе окно, урна, ещё растение."""
    A = P["a"]
    bx, by = A["board"]
    o = []
    for i, (dx, dy, c, r) in enumerate(((-110, -60, "yellow", -6), (-20, -70, "pink", 4), (80, -50, "blue", -3), (-80, 40, "green", 5),
                                        (30, 50, "yellow", -4), (120, 40, "pink", 7))):
        o.append(PR.sticky(bx + dx, by + dy, 1.0, rot=r, col=c, seed=40 + i, mark="lines" if i % 2 else "star"))
    m = -1 if v % 2 else 1
    for i, (x, y, kind) in enumerate(((540 + 640 * m, 820, "sun"), (540 - 650 * m, 520, "tree"), (540 + 40 * m, 560, "heart"))):
        o.append(PR.wall_sketch(x, y, 1.1, rot=(-4, 3, -2)[i], seed=70 + i, kind=kind))
        layout.add("decor", (x - 90, y - 70, x + 90, y + 70), "плакат")
    o.append(PR.coat_rack(540 + 820 * m, 700, .8, coat=2, t=t, seed=5))
    layout.add("decor", (540 + 820 * m - 200, 650, 540 + 820 * m + 200, 1100), "вешалка")
    o.append(shape(lib.rrect(540 - 40 * m - 60, FLR - 150, 540 - 40 * m + 60, FLR, 12), "#6f9a5a",
                   line([(540 - 40 * m - 60, FLR - 130), (540 - 40 * m + 60, FLR - 130)], 3, seed=91), w=4, seed=90))
    o.append(PR.houseplant(540 - 820 * m, FLR, .9, t=t, seed=9))
    for k in range(5):                                         # ряд крючков-номерков на стене
        o.append(shape(ellipse_pts(540 - 120 * m + 50 * k * m, 1060, 10, 10, 8), "#a8774a", "", w=2.6, seed=95 + k))
    return "".join(o)


def kitchen_extra(P, t):
    """Кухня гуще: магниты-стикеры и рисунок на стене, полотенце, ваза с фруктами, тостер, ещё кружки на полке."""
    A = P["a"]
    tx, ty = A["table"]
    o = [PR.wall_sketch(tx + 330, 330, 1.0, rot=4, seed=81, kind="sun"), PR.photo_frame(tx - 120, 330, .9, seed=82)]
    for i, (dx, c) in enumerate(((-260, "yellow"), (-190, "pink"), (-120, "blue"))):
        o.append(PR.sticky(tx + dx + 460, 1080 + 18 * (i % 2), .8, rot=(-5, 4, -2)[i], col=c, seed=83 + i))
    o.append(shape(ellipse_pts(tx - 160, ty - 26, 80, 26, 16), "#f0d9a8", "".join(
        blob(ellipse_pts(tx - 200 + 40 * k, ty - 52, 26, 24, 12), ("#e2453a", "#f2c14e", "#6f9a5a")[k]) for k in range(3)), w=3.4, seed=88))
    o.append(shape(lib.rrect(tx + 230, 1190, tx + 300, 1300, 10), "#e2453a", "".join(
        line([(tx + 232, 1210 + 25 * k), (tx + 298, 1210 + 25 * k)], 3, "#f7f1e3", taper=0, wmin=1, seed=89 + k) for k in range(3)),
                   w=3.4, seed=92))
    for k in range(3):
        o.append(PR.cup_plain(tx + 230 + 60 * k, 940, .5))
    layout.add("decor", (tx - 260, ty - 90, tx + 320, 1300), "мелочи на столе")
    return "".join(o)


def frame_s03(t):
    """«переставлял его пять раз»: вставка — будильник крупно на тумбе у подушки, палец жмёт кнопку пять раз, «×5» сбоку на «пять»."""
    a, b = T0("s03"), T1("s03")
    presses = [a + .12 + (W(11) - a - .1) * q / 4 for q in range(5)]
    n = sum(1 for q in presses if t >= q)
    pr = max((bump(t, q, .05, .12) for q in presses), default=0.0)
    bg = "#3b3552"
    o = [PL.wall("#5a5480", "#6b5a4a", seed=300)]
    o.append(PL.sky_window(200, 760, 380, 480, "night", t, curt=.55, curt_col="#8a5aa0", seed=31))
    o.append(PL.picture(930, 360, 1, seed=33))
    o.append(PL.shelf(980, 760, 260, 2, seed=34))
    o.append(PR.table_lamp(860, 1260, .9, on=1.0, seed=7, table=False))
    o.append(rect(-1400, -1400, 2600, 2900, "#1d2448", .35))
    o.append(PR.glow(540, 900, 700, .3, "#8fb7ff"))
    o.append(PR.pillow(200, 1500, 3.2, seed=1))
    o.append(PR.blanket(260, 1700, 2.2, w=520, h=110, seed=4, col="quilt", bump=.6))
    o.append(shape(lib.rrect(380, 1260, 1000, 1900, 16), "#a8774a", blob(lib.rect_pts(380, 1420, 1000, 1436), "#8a6038"), w=5, seed=620))
    o.append(PR.book_closed(880, 1260, 1.1))
    o.append(AL.alarm(640, 1030, 420, hh=7, mm=5 * n, ring=0.0 if pr > .2 else .7, t=t, press=pr, uid="al3"))
    if pr < .2:
        o.append(ring_lines(640, 1030, 420, t, .8))
    bx, by = 640, 1030 - 420 + 12 * pr * 420 / 200 - 30
    near = .82 + .18 * pr
    o.append(press_hand(bx, by, near if t > a + .05 else ramp(t, a - .1, .15)))
    layout.prop("будильник", (640 - 300, 1030 - 470, 640 + 300, 1030 + 330))
    if t >= W(10):
        k = 1 + .25 * bump(t, W(10), .04, .2)
        o.append(fx.spring_in(text("×5", 0, 0, 200 * k, fill="#e2453a", stroke="#111", sw=14), 900, 470, t, W(10)))
        layout.add("text", (790, 320, 1010, 490), "×5")
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(10), 10)
    return view("".join(o), 560 + dx, 1000 + dy, 1.0 + .06 * u, 0, bg=bg, t=t)


def frame_s04(t):
    """«опаздывал на пары»: коридор аудитории, дверь закрыта, Дима подбегает к ней и застывает, капля пота."""
    a, b = T0("s04"), T1("s04")
    P = PL.corridor(t, tod="day", v=1, ajar=0.0, number="")
    A = P["a"]
    o = [P["svg"], P["fg"], corridor_extra(P, t)]
    dx_ = A["door"][0]
    stop = W(14)
    u = ease_out(ramp(t, a - .3, stop - a + .3))
    x = dx_ + 520 - 380 * u
    if t < stop:
        f = people.dima82_run(x, HIPY(.8), .8, (t * 2.2) % 1, t=t, flip=True, boot=False, sandwich=False)
    else:
        f = dstand(x, t, "panic82", "d82_hold", k=.84, flip=True, head_add=.05 * math.sin(t * 14))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 70, hy - 20, t, stop, dur=1.2, k=1.2))
    o.append(fx.exclaim(hx + 20, hy - 220, t, stop + .05, dur=1.0, k=.9))
    layout.prop("дверь аудитории закрыта", (dx_ - 236, FLR - 1110, dx_ + 236, FLR))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, stop, 9)
    return view("".join(o), dx_ + 200 + dx, 1000 + dy, 1.0 + .05 * uu, 0, t=t)


def frame_s05(t):
    """«а потом весь день был разбитым»: Дима за столом клюёт носом над ноутбуком, над головой zzz (крупно)."""
    a, b = T0("s05"), T1("s05")
    P = PL.study(t, tod="day", v=0)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    cx_, cy_ = A["chair"]
    o.append(chair(cx_, cy_, 1.0))
    hip = cy_ - 10
    nod = .5 + .5 * math.sin(2 * math.pi * (t - a) / 1.1)
    drop = bump(t, W(20), .1, .5)
    f = people.dima82(cx_, hip, .72, "sleepy", "sit_desk", t=t, feet=people.sit_kw(cx_, hip, .72)["feet"],
                      head_add=-.12 - .22 * nod - .2 * drop, lean_add=.12 + .08 * nod)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.zzz(hx + 120, hy - 40, t, a + .1, k=1.5))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), cx_ + 180, hy + 260, 1.35 + .13 * uu, 0, t=t)


# ───────────── решение ─────────────
def frame_s06(t):
    """«Вот что я поменял»: вечер в спальне, Дима держит будильник и думает, на «поменял» — лампочка-идея; кот в ногах кровати."""
    a, b = T0("s06"), T1("s06")
    P = room(t, "evening")
    A = P["a"]
    o = [P["svg"], dusk(P)]
    o.append(cat(A["pillow"][0] + 30, A["mattress"] - 18, .5, t, dict(look=(.8, -.4), perk=ramp(t, W(24), .2), smile=.5, tail=12 * math.sin(t * 3))))
    idea_t = W(24)
    f = dstand(790, t, "puzzled82" if t < idea_t else "proud82", "d82_hold", k=.84, head_add=.08 * math.sin(t * 2.5) - .1 * (t >= idea_t))
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(AL.alarm(mx + 10, my + 40, 110, hh=7, mm=0, ring=0.0, t=t, rot=-8 + 6 * math.sin(t * 3), uid="al6"))
    layout.item("будильник в руках", (mx - 100, my - 80, mx + 120, my + 160))
    hx, hy = f["head"]
    o.append(fx.idea(hx + 10, hy - 230, t, idea_t, dur=1.6, k=1.1))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, idea_t, 6)
    return view("".join(o), 640 + dx, 960 + dy, 1.0 + .13 * uu, 0, t=t)


STOOL = (1200, FLR - 300 * .9)       # табурет у двери (v2: дверь справа, x 1300)


def alarm_on_stool(t, ring=0.0, press=0.0, uid="als"):
    sx, sy = STOOL
    o = PR.stool(sx, sy, .9, seed=7)
    o += AL.alarm(sx, sy - 100, 100, hh=7, mm=0, ring=ring, t=t, press=press, uid=uid)
    if ring > .2 and press < .2:
        o += ring_lines(sx, sy - 100, 100, t, ring)
    return o


def frame_s07(t):
    """«Будильник стоит у двери, а не у кровати»: вечер, Дима рукой ставит будильник на табурет у двери; на «двери» — встал."""
    a, b = T0("s07"), T1("s07")
    P = room(t, "evening")
    A = P["a"]
    o = [P["svg"], dusk(P)]
    sx, sy = STOOL
    o.append(PR.stool(sx, sy, .9, seed=7))
    put = W(28)
    u = ease_io(ramp(t, a, put - a))
    ax, ay = sx - 200 + 200 * u, sy - 330 + 230 * u - 80 * math.sin(math.pi * u)
    o.append(AL.alarm(ax, ay, 100, hh=7, mm=0, ring=0.0, t=t, rot=-10 * (1 - u), uid="al7"))
    o.append(fx.spring_in(PR.dust_puff(0, 0, .5, ramp(t, put, .4), seed=3), sx, sy - 10, t, put))
    tgt = (ax - 70, ay - 60) if t < put + .5 else (ax - 120 - 80 * ramp(t, put + .5, .4), ay + 40)
    f = pose.reach(lambda arms: dstand(sx - 420, t, "focus" if t < put else "proud82", "d82_rest", k=.84, arms=arms), n=tgt)
    o.append(f["svg"])
    layout.prop("будильник у двери", (sx - 260, sy - 420, sx + 140, sy + 300))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, put, 7)
    return view("".join(o), 1060 + dx, 980 + dy, 1.08 + .13 * uu, 0, t=t)


def frame_s08(t):
    """«Чтобы выключить, приходится встать»: утро, будильник у двери звенит, Дима идёт от кровати и на «встать» жмёт кнопку."""
    a, b = T0("s08"), T1("s08")
    P = room(t, "morning")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    sx, sy = STOOL
    press = W(36)
    hit = bump(t, press, .06, .25)
    off = t > press + .1
    o.append(alarm_on_stool(t, ring=0.0 if off else 1.0, press=hit, uid="al8"))
    o.append(cat(A["pillow"][0] + 30, A["mattress"] - 18, .5, t, dict(look=(.9, -.1), smile=.5 + .5 * off, tail=10 * math.sin(t * 3))))
    arrive = W(35)
    u = ease_io(ramp(t, a, arrive - a))
    x = 700 + (sx - 360 - 700) * u
    if t < arrive:
        f = people.dima82_walk(x, HIPY(.82), .82, (t * 1.6) % 1, t=t, expr="sleepy", mug=False)
    else:
        btn = (sx, sy - 100 - 100 + 12 * hit * 100 / 200)
        f = pose.reach(lambda arms: dstand(sx - 360, t, "squint82" if not off else "proud82", "d82_rest", k=.82, arms=arms), n=btn)
    o.append(f["svg"])
    if off:
        o.append(fx.sparks(sx, sy - 260, t, press + .1, dur=.8, k=.8, seed=4))
    layout.prop("будильник у двери", (sx - 150, sy - 260, sx + 150, sy + 300))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, press, 8)
    return view("".join(o), 960 + dx, 980 + dy, 1.0 + .13 * uu, 0, t=t)


def frame_s09(t):
    """«Шторы открыты с вечера»: вечер, Дима у окна рукой тянет правую штору, шторы раздвигаются за кистью."""
    a, b = T0("s09"), T1("s09")
    cu = ease_io(ramp(t, a + .05, W(40) - a + .1))
    P = room(t, "evening", curt=.12 + .88 * cu)
    A = P["a"]
    o = [P["svg"], dusk(P)]
    wx, wy = A["window"]
    edge = wx + 200 * .85 * (.12 + .88 * cu)
    f = pose.reach(lambda arms: dstand(wx - 150 + 120 * cu, t, "calm82" if cu < .9 else "proud82", "d82_rest", k=.84, arms=arms),
                   n=(edge + 10, wy - 280))
    o.append(f["svg"])
    o.append(cat(A["pillow"][0] + 30, A["mattress"] - 18, .5, t, dict(look=(.8, -.5), smile=.6, tail=12 * math.sin(t * 3))))
    o.append(PR.sparkles(wx, wy - 300, 1.3, bump(t, W(40), .05, .5), t, seed=61, n=4, r=200))
    layout.prop("окно со шторами", (wx - 280, wy - 550, wx + 280, wy + 26))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(38), 6)
    return view("".join(o), wx + dx, 960 + dy, 1.12 + .13 * uu, 0, t=t)


def frame_s10(t):
    """«и свет будит вместе со звонком»: утро, солнце заливает комнату, будильник у двери звенит, Дима садится в кровати и щурится."""
    a, b = T0("s10"), T1("s10")
    sun = ease_io(ramp(t, W(42) - .2, .6))
    P = room(t, "morning", sun=.15 + .85 * sun)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    ring = 1.0 if t > W(44) else 0.0
    o.append(alarm_on_stool(t, ring=ring, uid="al10"))
    sit = ease_out(ramp(t, W(45), .45))
    f = people.dima_bed(*A["hip"], .62, expr="squint82" if sun > .5 else "sleepy", sit=sit, t=t)
    o.append(f["svg"])
    o.append(cat(900, FLR, .55, t, dict(look=(-.8, -.3), smile=.8, perk=ring, tail=10 * math.sin(t * 3))))
    o.append(PR.sparkles(A["window"][0], A["window"][1] - 260, 1.8, bump(t, W(42), .05, .6), t, seed=71, n=6, r=240))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(46), 8)
    return view("".join(o), 650 + dx, 1100 + dy, .85 + .13 * uu, 0, t=t)


def frame_s11(t):
    """«А кот садится на подушку»: Дима уже встал у кровати, кот прыгает с пола по дуге на подушку, пыль."""
    a, b = T0("s11"), T1("s11")
    P = room(t, "morning")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    tl = W(51)
    px, py = A["pillow"][0] + 30, A["mattress"] - 18
    j = ease_io(ramp(t, W(48) - .2, tl - W(48) + .2))
    x = 760 + (px - 760) * j
    y = FLR + (py - FLR) * j - 260 * math.sin(math.pi * j)
    o.append(cat(x, y, .5, t, dict(look=(-.8, -.2), legs=1.0 if 0 < j < 1 else 0.0, perk=1.0, smile=.8 * ramp(t, tl, .2),
                                  tail=14 * math.sin(t * 5))))
    if t > tl:
        o.append(PR.dust_puff(px, py, .7, ramp(t, tl, .4), seed=5))
    f = dstand(940, t, "surprise" if t < tl else "laugh82", "d82_rest", k=.84, flip=True)
    o.append(f["svg"])
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, tl, 9)
    return view("".join(o), 600 + dx, 980 + dy, 1.0 + .13 * uu, 0, t=t)


def frame_s12(t):
    """«и обратно лечь уже некуда»: кот улёгся клубком на подушке и довольно жмурится, Дима разводит руками и смеётся."""
    a, b = T0("s12"), T1("s12")
    P = room(t, "morning")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    px, py = A["pillow"][0] + 50, A["mattress"] - 14
    o.append(CT.curl(px, py, .55, dict(squint=1.0, smile=1.0, tail=8 * math.sin(t * 2)), t))
    o.append(fx.heart(px - 10, py - 220, t, W(55), dur=1.2, k=.9))
    sh = ease_out(ramp(t, W(53), .3))
    f = dstand(700, t, "laugh82" if sh > .5 else "calm82", "d82_shrug" if sh > .5 else "d82_rest", k=.86, flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.question(hx - 120, hy - 200, t, W(54), dur=1.2, k=.8))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 940, 1.1 + .08 * uu, 0, t=t)


def frame_s13(t):
    """ПРИЗЫВ: утренняя спальня за полем комментария, «КОТ» крупно с первого кадра, Дима показывает на слово, кот прыгает к нему."""
    a, b = T0("s13"), T1("s13")
    word = SH["kot"]["text"]
    size = 300.0
    P = room(t, "morning")
    o = [P["svg"], P["fg"], rect(-1400, -1400, 2600, 2900, "#fff6e0", .25)]
    box = (f'<rect x="-460" y="-200" width="920" height="400" rx="40" fill="#ffffff" stroke="#111" stroke-width="7"/>'
           + '<path d="M-260 196 l-40 90 l120 -90 z" fill="#ffffff" stroke="#111" stroke-width="7" stroke-linejoin="round"/>'
           + '<rect x="-456" y="150" width="912" height="40" fill="#ffffff"/>'
           + plain("комментарий", -400, -130, 40, fill="#9aa0aa"))
    o.append(tf(box, 540, 470, 1.0, -1.5))
    o.append(PR.glow(540, 580, 460, .5, "#ffe9a8"))
    o.append(word_print(t, a - .45, 540, 480 + size * .36, size, word))
    o.append(PR.sparkles(540, 600, 2.4, bump(t, a + .02, .05, .5), t, seed=91, n=6, r=400))
    k = .59
    hip = FLR - (people.LEG_LEN - 12) * k - 6
    f = people.dima82(330, hip, k, "proud82", "d82_one", t=t, feet="stand", head_add=.05 * math.sin(t * 3))
    o.append(f["svg"])
    j = ease_io(ramp(t, a + .15, .4))
    x = 1180 + (640 - 1180) * j
    y = FLR - 260 * math.sin(math.pi * j)
    o.append(cat(x, y, .9, t, dict(look=(-.7, -.4), legs=1.0 - j if j < 1 else 0.0, smile=1.0 if j >= 1 else .4, tail=10 * math.sin(t * 3))))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, a + .05, 8)
    return view("".join(o), 540 + dx, 1000 + dy, 1.0 + .13 * u, 0, t=t)


def frame_s14(t):
    """«вставать с первого раза и успевать к первой паре»: коридор, дверь аудитории открыта, Дима спокойно входит вовремя, кот рядом."""
    a, b = T0("s14"), T1("s14")
    P = PL.corridor(t, tod="morning", v=1, ajar=ease_io(ramp(t, a, .6)), number="")
    A = P["a"]
    o = [P["svg"], P["fg"], corridor_extra(P, t)]
    dx_ = A["door"][0]
    u = ease_io(ramp(t, a, b - a))
    x = dx_ + 560 - 380 * u
    f = people.dima82_walk(x, HIPY(.82), .82, (t * 1.4) % 1, t=t, expr="proud82", mug=False, flip=True)
    o.append(f["svg"])
    o.append(cat(x + 300, FLR, .5, t, dict(walk=(t * 1.4) % 1, look=(-.8, -.2), smile=1.0, tail=12 * math.sin(t * 4))))
    o.append(fx.sparks(dx_, FLR - 700, t, W(69), dur=.9, k=1.1, seed=8))
    layout.prop("дверь аудитории открыта", (dx_ - 236, FLR - 1110, dx_ + 236, FLR))
    return view("".join(o), dx_ + 230 + 60 * u, 1000, 1.0 + .09 * u, 0, t=t)


# ───────────── итог ─────────────
KV = 0                       # кухня: окно слева (x 280), стол справа, табурет у окна


def frame_s15(t):
    """«Сегодня в восемь я уже пил кофе»: кухня утром, Дима на табурете с кружкой кофе в руке (пар), часы 8:00 вспыхивают; кот на подоконнике."""
    a, b = T0("s15"), T1("s15")
    P = PL.kitchen(t, tod="morning", v=KV)
    A = P["a"]
    o = [P["svg"], P["fg"], kitchen_extra(P, t)]
    clx, cly = A["clock"]
    o.append(PR.glow(clx, cly, 200, .5 * bump(t, W(73), .05, .6), "#ffe9a8"))
    ah, am = PR.clock_hm(8, 0)
    o.append(PR.clock(clx, cly, 80 * (1 + .18 * bump(t, W(73), .05, .3)), ah, am, seed=3))
    o.append(fx.sparks(clx, cly, t, W(73), dur=.9, k=.9, seed=5))
    wx, wy = A["window"]
    o.append(cat(wx + 120, wy, .45, t, dict(look=(.6, .3), smile=.9, tail=10 * math.sin(t * 3))))
    stx, sty = A["stool"]
    k = .7
    hip = sty - 40
    f = people.dima82(stx, hip, k, "proud82", "d82_mug", t=t, feet=people.sit_kw(stx, hip, k)["feet"], head_add=-.04 + .04 * math.sin(t * 2))
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.3, col="red", coffee=True, steam=1.0, t=t))
    o.append(fx.steam(mx + 10, my - 40, t, a))
    layout.item("кофе", (mx - 60, my - 40, mx + 90, my + 110))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(73), 8)
    return view("".join(o), 560 + dx, 1060 + dy, 1.02 + .13 * uu, 0, t=t)


def frame_s16(t):
    """«а не бежал на остановку»: Дима с кружкой стоит у окна, за окном уезжает автобус; Дима улыбается, искры."""
    a, b = T0("s16"), T1("s16")
    bu = ease_io(ramp(t, W(80) - .4, 1.3))
    P = PL.kitchen(t, tod="morning", v=KV, bus_u=bu)
    A = P["a"]
    o = [P["svg"], P["fg"], kitchen_extra(P, t)]
    wx, wy = A["window"]
    f = dstand(wx + 330, t, "laugh82", "d82_mug", k=.84, flip=True)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx - 10, my + 30, 1.3, col="red", coffee=True, steam=1.0, t=t))
    o.append(fx.sparks(wx, wy - 250, t, W(80), dur=.9, k=1.0, seed=9))
    o.append(cat(wx - 130, wy, .45, t, dict(look=(.8, -.1), smile=1.0, tail=12 * math.sin(t * 3))))
    layout.prop("окно с автобусом", (wx - 295, wy - 520, wx + 295, wy + 26))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(80), 7)
    return view("".join(o), wx + 200 + dx, 1000 + dy, 1.08 + .05 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
