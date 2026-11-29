"""Рилс 110d «Первый будильник» (пилот 3 студии): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана)."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import alarm as AL  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
NIGHT_WALL = "#4a4f7a"
DAY_WALL = "#f1e4c6"
SUN = "#fff1b0"


# ═════════════ помощники сцены ═════════════
def lerp(a, b, u):
    return a + (b - a) * u


def hip_of(k):
    return RFL - (people.LEG_LEN - 12) * k - 6


def hero_box():
    return next((b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero"), None)


def curtain(x0, y0, x1, y1, col="#d86a4a", seed=0):
    """Штора-полотнище со складками: прямоугольник x0…x1, низ y1."""
    inner = "".join(line([(x0 + (x1 - x0) * q, y0 + 10), (x0 + (x1 - x0) * q + 6, y1 - 10)], 3, lib.mul(col, (.78, .78, .78)),
                         seed=seed + i) for i, q in enumerate((.3, .6, .85)))
    return shape(lib.rect_pts(x0, y0, x1, y1), col, inner, w=4, seed=seed + 9)


def nightstand(x, y=RFL, k=1.0, seed=0):
    """Тумба у кровати: низ по центру (x, y), 220×300·k; верх — y − 300·k."""
    o = shape(lib.rect_pts(x - 110 * k, y - 300 * k, x + 110 * k, y), "#a8774a",
              line([(x - 96 * k, y - 160 * k), (x + 96 * k, y - 160 * k)], 3, "#7c5532", seed=seed + 1)
              + blob(ellipse_pts(x, y - 230 * k, 18 * k, 10 * k, 8), "#6b432b", .9)
              + blob(ellipse_pts(x, y - 90 * k, 18 * k, 10 * k, 8), "#6b432b", .9), w=5, seed=seed + 2)
    return o


def finger_hand(tip, d=(-.55, -1.0), k=1.6, sleeve="#d9a441", seed=5100):
    """Рука из-за края кадра: рукав и кисть с вытянутым указательным пальцем; tip — где запястье, d — куда пальцы."""
    n = math.hypot(*d)
    dx, dy = d[0] / n, d[1] / n
    wx, wy = tip
    back = (wx - dx * 900, wy - dy * 900)
    o = shape(lib.band([back, (wx - dx * 30, wy - dy * 30)], 190 * k / 1.6, 150 * k / 1.6), sleeve, "", w=5, seed=seed)
    o += people.hand_svg("dima", (wx, wy), (dx, dy), k=k, curl=(0.0, .85, .9, .9), spread=.05, thumb=.5, seed=seed + 1)
    return o


def bedroom(t, wall=DAY_WALL, mode="day", sun=0.0, curt=1.0, win=(560, 1080, 420, 600)):
    """Спальня: стена, окно со шторами (curt 0 — закрыты, 1 — открыты), свет из окна."""
    o = [plain_room(t, wall=wall)]
    WX, WY, WW, WH = win
    o.append(PR.window(WX, WY, WW, WH, mode=mode, t=t, seed=3, curtain=False))
    if sun > 0:
        o.append(PR.glow(WX, WY - WH * .5, 700, .55 * sun, SUN))
    e = (WW / 2 - 30) * curt
    o.append(curtain(WX - WW / 2 - 40 - e * .6, WY - WH - 20, WX - 10 - e, WY + 20, seed=10))
    o.append(curtain(WX + 10 + e, WY - WH - 20, WX + WW / 2 + 40 + e * .6, WY + 20, seed=20))
    return o


def door_wall(x, k=1.0, ajar=0.0, seed=0):
    return PR.door(x, RFL, k, ajar, seed=seed)


# ═════════════ ХУК ═════════════
ST_X, ST_K = 790, 1.0
AL_SIZE = 235


def alarm_xy():
    seat = RFL - 300 * ST_K
    cy = seat - AL.FOOT_Y * AL_SIZE / 200 + 6
    return ST_X, cy


def hook_body(t):
    """Будильник звенит крупно на табурете, Дима влетает слева и с первого звонка жмёт кнопку; кот на кровати смотрит."""
    o = [plain_room(t, wall="#e8d3ae")]
    o.append(PR.window(260, 1000, 380, 520, mode="day", t=t, seed=4, curtain=True))
    o.append(PR.glow(260, 700, 500, .5, SUN))
    o.append(PR.bed(-200, RFL, 1.3, seed=2))
    o.append(PR.stool(ST_X, RFL - 300 * ST_K, ST_K, seed=5))
    cx, cy = alarm_xy()
    press = bump(t, HIT, .05, .25)
    ring = 1.0 if t < HIT else max(0.0, 1 - ramp(t, HIT, .08))
    o.append(AL.alarm(cx, cy, AL_SIZE, hh=7, mm=0, ring=ring, t=t, press=press, uid="hk"))
    if ring > .05:
        o.append(AL.ring_marks(cx, cy, AL_SIZE, t=t, amp=ring, seed=7))
    btn = (cx, cy - AL_SIZE + 12 * press * AL_SIZE / 200)
    x = 330 - 100 * (1 - ease_out(clamp((t + .3) / .55)))            # в кадре 0 Дима уже летит к будильнику
    u = ease_out(clamp((t + .1) / (HIT + .1)))
    tgt = (lerp(x + 220, btn[0], u), lerp(btn[1] - 260, btn[1], u))
    f = pose.reach(lambda arms: stand(x, t, "rush82" if t < HIT else "proud82", "d82_rest", k=.74, arms=arms, head_add=.04), n=tgt)
    o.append(f["svg"])
    o.append(cat(1010, RFL, .62, t, dict(look=(-.9, -.4), perk=1.0, smile=.6 * ramp(t, HIT, .2),
                                       legs=.6 * bump(t, HIT, .04, .3), tail=14 * math.sin(t * 6))))
    o.append(PR.sparkles(cx, cy - AL_SIZE * .6, 1.5, bump(t, HIT, .05, .5), t, seed=11, n=6, r=200))
    hb = hero_box() or (x - 200, 400, x + 200, RFL)
    layout.prop("Дима с будильником", camera.union([hb, (cx - AL_SIZE * 1.3, cy + AL.TOP_Y * AL_SIZE / 200, cx + AL_SIZE * 1.3, RFL)]))
    return "".join(o)


def frame_s01(t):
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 580, 900, 1.06, 0, dx=dx, dy=dy)


def frame_s02(t):
    """«с первого будильника»: Дима потягивается у окна, руки вверх; солнце; кот подпрыгивает от радости."""
    a, b = T0("s02"), T1("s02")
    o = bedroom(t, sun=.6 + .5 * ramp(t, W(5), .4), win=(540, 1040, 460, 620))
    o.append(PR.sparkles(540, 640, 1.6, bump(t, W(5), .05, .6), t, seed=21, n=6, r=260))
    s = ease_out(ramp(t, a - .1, .45))
    x = 400
    f = pose.reach(lambda arms: stand(x, t, "laugh82" if s > .6 else "proud82", "d82_rest", k=.72, arms=arms, head_add=-.06 * s),
                   n=(x + 110 + 30 * s, 720 - 170 * s), f=(x - 80 - 20 * s, 720 - 170 * s))
    o.append(f["svg"])
    hop = PR.hop(t, W(4), 120, .4)
    o.append(cat(800, RFL + hop, .9, t, dict(look=(-.7, -.3), smile=1.0, perk=1.0, legs=1.0 if hop < -2 else 0.0, tail=16 * math.sin(t * 6))))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(5), 7)
    return view("".join(o), 560 + dx, 900 + dy, 1.05 + .05 * u, 0, t=t)


# ═════════════ БОЛИ ═════════════
def frame_s03(t):
    """БОЛЬ 1 «переставлял его пять раз»: будильник крупно у подушки, палец пять раз жмёт кнопку, ×N сбоку (не на циферблате)."""
    a, b = T0("s03"), T1("s03")
    presses = [a + .15 + (W(11) - a - .15) * q / 4 for q in range(5)]
    n = sum(1 for q in presses if t >= q)
    pr = max((bump(t, q, .05, .12) for q in presses), default=0.0)
    o = [rect(-1400, -1400, 2600, 3300, "#3b3552")]
    o.append(PR.glow(540, 900, 700, .3, "#8fb7ff"))
    o.append(PR.pillow(160, 1500, 3.2, seed=1))
    o.append(shape(lib.rrect(360, 1260, 1000, 1900, 16), "#a8774a", "", w=5, seed=620))
    cx, cy, size = 640, 1030, 420
    o.append(AL.alarm(cx, cy, size, hh=7, mm=5 * n, ring=0.0 if pr > .2 else .6, t=t, press=pr, uid="al3"))
    by = cy - size + 12 * pr * size / 200
    near = (.9 + .1 * pr) if t > a + .05 else ramp(t, a - .1, .15)
    tip = (lerp(1300, cx + 150, near), lerp(1900, by - 40 + 120, near))
    o.append(finger_hand(tip, d=(-.75, -1.0), k=2.0))
    if t >= W(10):                                   # число только из речи: «×5» на слове «пять», без бегущего счётчика
        o.append(fx.spring_in(text("×5", 0, 0, 210, fill="#e2453a", stroke="#111", sw=14), 230, 600, t, W(10)))
    o.append(PR.z_mark(190, 880, 1.6, ramp(t, a + .2, .4)))
    layout.prop("будильник", (cx - size * .75, cy + AL.TOP_Y * size / 200, cx + size * .75, cy + AL.FOOT_Y * size / 200))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, presses[-1], 10)
    return view("".join(o), 560 + dx, 1000 + dy, 1.0 + .06 * u, 0, bg="#3b3552", t=t)


def frame_s04(t):
    """БОЛЬ 2 «опаздывал на пары»: закрытая дверь аудитории крупно, Дима добегает и дёргает ручку — заперто."""
    a, b = T0("s04"), T1("s04")
    o = [plain_room(t, wall="#c9d3dc", floor="#8d8f98")]
    DX, DK = 640, 1.15
    jig = 6 * math.sin(t * 60) * bump(t, W(14), .03, .35)
    o.append(tf(door_wall(0, DK, 0.0, seed=4), DX + jig, 0))
    arr = W(13)
    k = .82
    if t < arr:
        u = clamp((t - a + .25) / (arr - a + .25))
        x = lerp(80, 330, u)
        f = people.dima82_run(x, hip_of(k), k, (t * 2.6) % 1.0, t=t, expr="rush82", boot=False, sandwich=False, socks=None)
    else:
        hx, hy = DX + 150 * DK + jig, RFL - 470 * DK
        f = pose.reach(lambda arms: stand(380, t, "panic82", "d82_rest", k=k, arms=arms, head_add=.05), n=(hx - 10, hy + 8))
    o.append(f["svg"])
    if t > W(14):
        hd = f.get("head", (400, 600))
        o.append(PR.sweat(hd[0] + 70, hd[1] - 40, 1.4))
        o.append(PR.clink(DX + 150 * DK, RFL - 470 * DK, 1.4, ramp(t, W(14), .3), seed=3))
    o.append(cat(980, RFL, .6, t, dict(look=(-.8, -.3), perk=.4, tail=-6)))
    layout.prop("дверь аудитории", (DX - 236 * DK, RFL - 960 * DK, DX + 236 * DK, RFL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(14), 9)
    return view("".join(o), 560 + dx, 980 + dy, 1.0 + .06 * u, 0, t=t)


def frame_s05(t):
    """БОЛЬ 3 «весь день был разбитым»: за партой Дима клюёт носом, голова падает на «разбитым», Z вылетают."""
    a, b = T0("s05"), T1("s05")
    o = desk_room(t, mode="day")
    o.append(PR.book_open(700, DESK_Y - 30, 1.6, seed=3))
    nod = .5 + .5 * math.sin((t - a) * 7)
    drop = ease_out(ramp(t, W(20), .25))
    f = dima_desk(t, expr="sleepy", head_add=-.08 * nod * (1 - drop) - .22 * drop, lean=.1 + .1 * nod * (1 - drop) + .3 * drop)
    o.append(f["svg"])
    hx, hy = f["head"]
    for j in range(3):
        o.append(PR.z_mark(hx + 90 + 50 * j, hy - 80 - 60 * j, .8 + .25 * j, ramp(t, a + .2 + .25 * j, .3)))
    o.append(PR.mug(820, DESK_Y - 30, 1.2, col="blue", coffee=True, steam=.4, t=t))
    layout.prop("Дима за партой", (230, 560, 960, DESK_Y + 40))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(20), 9)
    return view("".join(o), 520 + dx, 840 + dy, 1.5 + .06 * u, 0, t=t)


# ═════════════ РЕШЕНИЕ ═════════════
BED_X, BED_K = 160, 1.5
NS_X = 640


def frame_s06(t):
    """«Вот что я поменял»: Дима снимает будильник с тумбы у кровати и поднимает его к груди; кот смотрит снизу."""
    a, b = T0("s06"), T1("s06")
    o = bedroom(t, sun=.3, win=(300, 1000, 380, 520))
    o.append(PR.bed(-250, RFL, BED_K, seed=2))
    NX = 760
    o.append(nightstand(NX, RFL, 1.0, seed=30))
    top = RFL - 300
    size = 130
    lift = ease_io(ramp(t, W(21) + .2, .5))
    rest = (NX, top - AL.FOOT_Y * size / 200 + 4)
    up = (NX - 120, top - 330)
    ax, ay = lerp(rest[0], up[0], lift), lerp(rest[1], up[1], lift)
    f0 = pose.reach(lambda arms: stand(420, t, "sure82", "d82_rest", k=.8, arms=arms), n=(ax - 10, ay + 20))
    o.append(f0["svg"])
    o.append(AL.alarm(ax, ay, size, hh=7, mm=0, ring=0.0, t=t, rot=-8 * lift, uid="s6"))
    o.append(fx.spring_in(PR.sparkles(0, 0, 1.2, 1.0, t, seed=6, n=5, r=150), ax, ay - 60, t, W(24)))
    o.append(cat(120, RFL, .7, t, dict(look=(.8, -.6), perk=1.0, smile=.5, tail=12 * math.sin(t * 4), tilt=8 * bump(t, W(22), .1, .4))))
    layout.prop("будильник в руке", (ax - 170, ay - 180, ax + 170, ay + 160))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1020, 1.08 + .05 * u, 0, t=t)


DOOR_X = 980


def frame_s07(t):
    """«Будильник стоит у двери, а не у кровати»: Дима ставит будильник на табурет у двери; пунктир от тумбы к двери; тумба зачёркнута."""
    a, b = T0("s07"), T1("s07")
    o = [plain_room(t, wall=DAY_WALL)]
    o.append(PR.bed(-420, RFL, 1.3, seed=2))
    o.append(nightstand(-60, RFL, .9, seed=31))
    o.append(door_wall(DOOR_X, 1.0, 0.0, seed=7))
    sk = .8
    seat = RFL - 300 * sk
    o.append(PR.stool(DOOR_X - 330, seat, sk, seed=8))
    size = 130
    put = ease_io(ramp(t, W(26), W(28) - W(26)))
    rest = (DOOR_X - 330, seat - AL.FOOT_Y * size / 200 + 4)
    hand_tgt = (lerp(DOOR_X - 520, rest[0] + 40, put), lerp(seat - 420, rest[1] - 40, put))
    f = pose.reach(lambda arms: stand(420, t, "proud82", "d82_rest", k=.82, arms=arms), n=hand_tgt)
    w = f["wrist"]["n"] if isinstance(f.get("wrist"), dict) else hand_tgt
    ax, ay = (rest if put >= 1 else (w[0] - 20, w[1] + 70))
    o.append(AL.alarm(ax, ay, size, hh=7, mm=0, ring=0.0, t=t, uid="s7"))
    o.append(f["svg"])
    o.append(PR.dash_path([(-60, RFL - 330), (200, RFL - 620), (DOOR_X - 330, seat - 300)], u=ramp(t, a + .1, W(28) - a), w=8, col="#e2453a", seed=4))
    o.append(fx.strike(t, W(32), -170, RFL - 320, 50, RFL - 40))
    o.append(fx.strike(t, W(32) + .08, 50, RFL - 320, -170, RFL - 40))
    o.append(PR.sparkles(rest[0], rest[1] - 80, 1.3, bump(t, W(28), .05, .5), t, seed=17, n=5, r=160))
    o.append(cat(DOOR_X + 260, RFL, .55, t, dict(look=(-.8, -.2), smile=.6, tail=10 * math.sin(t * 3))))
    layout.prop("будильник у двери", (DOOR_X - 330 - 160, rest[1] - 160, DOOR_X + 236, RFL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(28), 7)
    return view("".join(o), 520 + 80 * u + dx, 1040 + dy, .9, 0, t=t)


def frame_s08(t):
    """«Чтобы выключить, приходится встать»: будильник звенит у двери, Дима в пижаме дошёл от кровати и жмёт кнопку пальцем."""
    a, b = T0("s08"), T1("s08")
    o = [plain_room(t, wall=DAY_WALL)]
    o.append(door_wall(900, 1.0, 0.0, seed=7))
    sk = 1.0
    seat = RFL - 300 * sk
    o.append(PR.stool(720, seat, sk, seed=8))
    size = 210
    cx, cy = 720, seat - AL.FOOT_Y * size / 200 + 6
    hit = bump(t, W(36), .06, .25)
    ring = 1.0 - ramp(t, W(36), .1)
    o.append(AL.alarm(cx, cy, size, hh=7, mm=0, ring=ring, t=t, press=hit, uid="pr"))
    if ring > .05:
        o.append(AL.ring_marks(cx, cy, size, t=t, amp=ring, seed=9))
    btn = (cx, cy - size + 12 * hit * size / 200)
    walk = ease_io(ramp(t, a, W(35) - a))
    x = lerp(180, 300, walk)
    tgt = (lerp(x + 120, btn[0], ramp(t, W(35) - .2, .35)), lerp(1050, btn[1], ramp(t, W(35) - .2, .35)))
    f = pose.reach(lambda arms: stand(x, t, "sleepy" if t < W(36) else "proud82", "d82_rest", k=.78, arms=arms), n=tgt)
    o.append(f["svg"])
    o.append(fx.spring_in(PR.sparkles(0, 0, 1.2, 1.0, t, seed=3, n=5, r=140), cx, cy - size * .5, t, W(36)))
    o.append(cat(1010, RFL, .55, t, dict(look=(-.8, -.3), perk=1.0, tail=10 * math.sin(t * 4))))
    layout.prop("будильник", (cx - size * .75, cy + AL.TOP_Y * size / 200, cx + size * .75, RFL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(36), 8)
    return view("".join(o), 560 + dx, 1010 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s09(t):
    """«Шторы открыты с вечера»: вечер, Дима тянет правую штору, кисть держит её край, штора едет за рукой."""
    a, b = T0("s09"), T1("s09")
    o = [plain_room(t, wall="#5b5f8a")]
    WX, WY, WW, WH = 620, 1060, 420, 560
    o.append(PR.window(WX, WY, WW, WH, mode="evening", t=t, curtain=False))
    u = ease_io(ramp(t, W(37) - .1, .8))
    edge = WX + 10 + (WW / 2 - 40) * u
    o.append(curtain(WX - WW / 2 - 40, WY - WH - 20, WX - 10, WY + 20, seed=10))
    o.append(curtain(edge, WY - WH - 20, edge + 240 - 40 * u, WY + 20, seed=20))
    f = pose.reach(lambda arms: stand(330 + 60 * u, t, "calm82", "d82_rest", k=.85, arms=arms), n=(edge + 14, WY - WH * .55))
    o.append(f["svg"])
    o.append(PR.sparkles(WX, WY - WH * .6, 1.3, bump(t, W(40), .05, .5), t, seed=61, n=4, r=200))
    o.append(cat(930, RFL, .55, t, dict(look=(-.7, -.5), perk=1.0, tail=12 * math.sin(t * 4))))
    layout.prop("окно со шторой", (WX - WW / 2 - 40, WY - WH - 20, edge + 260, WY + 20))
    dx, dy = shake(t, W(38), 6)
    return view("".join(o), 560 + dx, 1020 + dy, 1.02 + .04 * ease_io(ramp(t, a, b - a)), 0, t=t)


def frame_s10(t):
    """«и свет будит вместе со звонком»: утро, солнце заливает кровать, будильник звенит у двери, Дима садится и щурится."""
    a, b = T0("s10"), T1("s10")
    sun = ease_io(ramp(t, W(42) - .2, .6))
    o = bedroom(t, mode="day", sun=.4 + .9 * sun, win=(420, 980, 420, 560))
    bk = 1.5
    o.append(PR.bed(420, RFL, bk, seed=2))
    sit = ease_out(ramp(t, W(46) - .5, .45))
    f = people.dima_bed(470, RFL - 126 * bk, .62, "squint82" if sun > .5 else "sleepy", 0.0, sit, t=t, cover="chest")
    o.append(f["svg"])
    o.append(PR.stool(880, RFL - 300 * .7, .7, seed=8))
    size = 120
    cy = RFL - 300 * .7 - AL.FOOT_Y * size / 200 + 4
    ring = 1.0 if t > W(44) else 0.0
    o.append(AL.alarm(880, cy, size, hh=7, mm=0, ring=ring, t=t, uid="s10"))
    if ring:
        o.append(AL.ring_marks(880, cy, size, t=t, amp=1.0, seed=3))
    o.append(PR.beam(420, 700, 70, 900, 30, .5 * sun, color=SUN))
    o.append(PR.sparkles(420, 720, 2.0, bump(t, W(42), .05, .6), t, seed=71, n=6, r=260))
    layout.prop("кровать в солнце", (420 - 290 * bk, RFL - 330 * bk, 420 + 290 * bk, RFL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(46), 8)
    return view("".join(o), 470 + dx, 1170 + dy, 1.02 + .05 * u, 0, t=t)


def frame_s11(t):
    """«А кот садится на подушку»: Дима уже встал у кровати, кот прыгает с пола по дуге на подушку, пыль на приземлении."""
    a, b = T0("s11"), T1("s11")
    o = bedroom(t, mode="day", sun=1.0, win=(560, 980, 400, 520))
    bk = 1.5
    BX = 430
    o.append(PR.bed(BX, RFL, bk, seed=2))
    mat = RFL - 118 * bk
    PX = BX - 150 * bk
    o.append(PR.pillow(PX, mat - 10, 1.6, seed=4))
    o.append(PR.blanket(BX + 120, mat + 6, 1.0, w=520, h=90, seed=5))
    tl = W(51)
    j = ease_io(ramp(t, W(48) - .2, tl - W(48) + .2))
    x = lerp(860, PX + 10, j)
    y = lerp(RFL, mat - 30, j) - 300 * math.sin(math.pi * j)
    o.append(cat(x, y, .62, t, dict(look=(-.8, -.2), legs=1.0 if 0 < j < 1 else 0.0, perk=1.0, smile=.8 * ramp(t, tl, .2),
                                    tail=14 * math.sin(t * 5))))
    if t > tl:
        o.append(PR.dust_puff(PX + 20, mat - 20, .8, ramp(t, tl, .4), seed=5))
    f = stand(930, t, "puzzled82", "d82_rest", k=.85, flip=True)
    o.append(f["svg"])
    layout.prop("кот и подушка", (PX - 220, mat - 360, PX + 220, mat + 40))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, tl, 9)
    return view("".join(o), 560 + dx, 1030 + dy, .98 + .04 * u, 0, t=t)


def frame_s12(t):
    """«и обратно лечь уже некуда»: подушка крупно, кот развалился на ней и довольно жмурится; Дима сбоку разводит руками."""
    a, b = T0("s12"), T1("s12")
    o = [rect(-1400, -1400, 2600, 3300, "#f3dcae")]
    o.append(PR.glow(420, 700, 700, .6, SUN))
    o.append(shape(lib.rrect(-300, 1180, 1400, 1700, 30), "#e9eef6", line([(-300, 1260), (1400, 1250)], 3, "#c3cbd8", seed=3), w=5, seed=800))
    o.append(PR.pillow(400, 1200, 4.0, seed=4))
    sp = ease_out(ramp(t, W(53), .35))
    o.append(cat(400, 1180, 1.25, t, dict(look=(.5, .3), smile=1.0, squint=.6 + .4 * sp, sx=1 + .12 * sp, sy=1 - .08 * sp, tail=18 * math.sin(t * 4),
                                          paw=.5 * sp)))
    f = pose.reach(lambda arms: stand(820, t, "puzzled82", "d82_rest", k=.9, flip=True, arms=arms),
                   n=(lerp(880, 960, sp), lerp(1000, 840, sp)), f=(lerp(740, 640, sp), lerp(1000, 840, sp)))
    o.append(f["svg"])
    o.append(PR.question_mark(980, 620, 1.0, ramp(t, W(54), .3)))
    layout.prop("кот на подушке", (110, 700, 700, 1330))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(56), 6)
    return view("".join(o), 560 + dx, 1000 + dy, 1.0 + .05 * u, 0, bg="#f3dcae", t=t)


# ═════════════ ПРИЗЫВ ═════════════
def frame_s13(t):
    return cta_code(t, T0("s13"), T1("s13"))


def frame_s14(t):
    """«вставать с первого раза и успевать к первой паре»: дверь аудитории открыта, Дима входит вовремя, кот у двери машет хвостом."""
    a, b = T0("s14"), T1("s14")
    o = [plain_room(t, wall="#c9d3dc", floor="#8d8f98")]
    DX, DK = 700, 1.1
    op = ease_io(ramp(t, a - .1, .5))
    from studio_props import door as SD
    o.append(tf(SD.door_ajar(0, 0, .15 + .75 * op), DX, RFL, 2.1))
    o.append(PR.glow(DX, RFL - 560, 380, .5 * op, SUN))
    k = .82
    ph = ((t - a) * 1.6) % 1.0
    x = lerp(160, 470, ease_io(ramp(t, a, b - a)))
    f = people.dima82_walk(x, hip_of(k), k, ph, t=t, expr="proud82", mug=False)
    o.append(f["svg"])
    o.append(cat(1000, RFL, .6, t, dict(look=(-.8, -.3), smile=1.0, perk=1.0, tail=16 * math.sin(t * 5), legs=.6 * bump(t, W(69), .05, .3))))
    o.append(PR.sparkles(DX, RFL - 700, 1.6, bump(t, W(69), .05, .6), t, seed=41, n=6, r=260))
    layout.prop("открытая дверь аудитории", (DX - 336, RFL - 1092, DX + 336, RFL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1000, 1.0 + .05 * u, 0, t=t)


# ═════════════ ИТОГ ═════════════
KW = "#f4e2bf"


def frame_s15(t):
    """«Сегодня в восемь я уже пил кофе»: кухня, часы на 8:00 вспыхивают на «восемь», Дима за столом с кружкой кофе, кот на подоконнике."""
    a, b = T0("s15"), T1("s15")
    o = [plain_room(t, wall=KW, floor="#c79a6a")]
    o.append(PR.window(800, 1000, 420, 520, mode="day", t=t, seed=6, curtain=True))
    o.append(PR.glow(800, 700, 520, .5, SUN))
    ah, am = PR.clock_hm(8, 0)
    o.append(PR.clock(270, 640, 95 * (1 + .12 * bump(t, W(73), .05, .3)), ah, am, seed=3))
    o.append(PR.sparkles(270, 640, 1.4, bump(t, W(73), .05, .5), t, seed=95, n=5, r=170))
    ty = RFL - 330
    k = .62
    hip = ty + 20
    f = people.dima82(330, hip, k, "proud82", "d82_mug", t=t, feet=people.sit_kw(330, hip, k)["feet"], head_add=-.04 + .03 * math.sin(t * 2))
    o.append(PR.stool(330, hip + 40, .62, seed=1))
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.4, col="red", coffee=True, steam=1.0, t=t))
    layout.item("кофе", (mx - 60, my - 40, mx + 100, my + 120))
    o.append(PR.desk(600, ty, w=520, depth=90, leg_h=320, seed=9))
    o.append(cat(860, 1000, .5, t, dict(look=(-.8, .2), smile=.8, tail=10 * math.sin(t * 3))))
    layout.prop("Дима с кофе", (180, ty - 420, 620, RFL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(73), 8)
    return view("".join(o), 520 + dx, 1100 + dy, 1.3 + .06 * u, 0, t=t)


def frame_s16(t):
    """«а не бежал на остановку»: Дима с кружкой у окна; за окном автобус уезжает без него; Дима улыбается."""
    a, b = T0("s16"), T1("s16")
    o = [plain_room(t, wall=KW, floor="#c79a6a")]
    WX, WY, WW, WH = 660, 1080, 640, 600
    o.append(PR.window(WX, WY, WW, WH, mode="day", t=t, seed=6, far=True, curtain=False))
    bu = ease_io(ramp(t, W(80) - .3, 1.2))
    cid = "s16win"
    o.append(f'<clipPath id="{cid}"><rect x="{WX - WW / 2 + 18}" y="{WY - WH + 18}" width="{WW - 36}" height="{WH - 36}"/></clipPath>')
    o.append(f'<g clip-path="url(#{cid})">{tf(PR.bus(0, 0, .45, u=bu, seed=2), lerp(WX - 60, WX + 520, bu), WY - 60)}</g>')
    k = .82
    f = people.dima82(260, hip_of(k), k, "laugh82" if t > W(81) else "proud82", "d82_mug", t=t, feet="stand", head_add=-.05)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.5, col="red", coffee=True, steam=1.0, t=t))
    o.append(cat(WX - 210, WY + 8, .5, t, dict(look=(.6, -.2), smile=1.0, tail=12 * math.sin(t * 3))))
    layout.prop("окно с автобусом", (WX - WW / 2, WY - WH, WX + WW / 2, WY + 20))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(80), 7)
    return view("".join(o), 540 + dx, 1000 + dy, 1.12 + .06 * u, 0, t=t)


def frame_s17(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    return loop_view(hook_body(.34 * (t - T1("s17"))), t, T0("s17"), T1("s17"), HIT, 580, 900, 1.06)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
