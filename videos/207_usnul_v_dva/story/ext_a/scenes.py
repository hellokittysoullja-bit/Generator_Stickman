"""Рилс 207 «ЛЁГ В 11, УСНУЛ В 2» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: спальня кита v1 ночью (окно с луной, тумба с лампой и будильником слева у изголовья), она же утром, лаборатория
сна Гарварда (две кровати, кот-учёный в очках), прихожая вечером (тумбочка у двери с зарядкой). Телефон — тёмный
корпус, экран светит синим на лицо; на экране без букв. Надписи и числа — только в plan.py (из речи)."""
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
import alarm as AL  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
BV = 1                        # спальня: кровать справа, изголовье и тумба с лампой слева, окно над кроватью
RED = "#e2453a"
GOLD = "#f2c14e"
BLUE = "#8fd0ff"              # свет экрана
SIT_HIP = (470.0, 1338.0)     # таз Димы, сидящего в кровати у изголовья
DK = .78
CLK = (140.0, 1110.0)         # будильник на тумбе (центр циферблата)
CLK_R = 74.0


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


def room(t, tod="night"):
    return PL.bedroom(t, tod=tod, v=BV)


def night(P, u=1.0):
    """Ночь без черноты: синяя тень и тёплый круг от лампы на тумбе."""
    sx, sy = P["a"]["stand"]
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .26 * u) + PR.glow(sx - 20, sy - 130, 420, .55 * u, "#ffd58a")


def bed_sit(t, expr, n=None, f=None, head_add=0.0, lean=-.12, k=DK, hip=SIT_HIP):
    """Дима сидит в кровати у изголовья, ноги вытянуты под одеялом вправо; n/f — цели рук."""
    x, y = hip
    sc = k * people.HEIGHT["dima"]
    feet = {"n": ((x + 500 * sc, y - 10 * sc), -85.0), "f": ((x + 470 * sc, y - 16 * sc), -85.0)}
    return pose.reach(lambda arms: people.dima82(x, y, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add,
                                                 lean_add=lean, arms=arms), n=n, f=f)


def bed_props(o, hip=SIT_HIP):
    """Подушка за спиной (до героя)."""
    o.append(PR.pillow(hip[0] - 120, hip[1] - 90, 1.45, seed=5))


def blanket_over(hip=SIT_HIP, bump=1.0):
    return PR.blanket(hip[0] + 300, hip[1] + 16, 1.0, w=700, h=140, seed=3, col="quilt", bump=bump)


def phone_back(x, y, k=1.0, rot=0.0, lit=1.0):
    """Телефон экраном к Диме: виден тёмный корпус, по краю — голубой ореол от экрана."""
    o = PR.glow(0, 0, 150, .55 * lit, BLUE)
    o += shape(lib.rrect(-44, -78, 44, 78, 14), "#2b2f3a", blob(lib.rrect(-30, -64, -12, 60, 6), "#ffffff", .08)
               + shape(ellipse_pts(20, -54, 9, 9, 8), "#1b1e26", "", w=2, seed=7), w=4, seed=1700)
    o += line([(-46, -70), (-46, 70)], 5, BLUE, taper=0, wmin=1, seed=1701, op=.8 * lit)
    return tf(o, x, y, k, rot)


def face_light(head, phone, u=1.0, t=0.0):
    """Синий свет экрана на лице: луч от телефона к лицу и пятно на лице."""
    hx, hy = head
    px, py = phone
    fl = u * (.85 + .15 * math.sin(t * 11))
    ang = math.degrees(math.atan2(hy - py, hx - px))
    d = math.hypot(hx - px, hy - py)
    return (PR.beam(px, py, ang, d + 120, 46, .45 * fl, 1.0, color=BLUE, core=False)
            + PR.glow(hx + 20, hy + 10, 170, .5 * fl, BLUE))


def clock_on_stand(t, hh=11.0, mm=0.0, ring=0.0, k=1.0, pop=0.0):
    x, y = CLK
    r = CLK_R * k * (1 + .18 * pop)
    return AL.shadow(x, y + 1.27 * CLK_R * k, r) + AL.alarm(x, y + 1.27 * CLK_R * k - 1.27 * r, r, hh, mm, ring, t, uid="st")


def moon_eyes(x, y, r, t, worry=0.0):
    """Луна с лицом (для «луна в окне растерянно»): глаза и рот на диске PR.moon."""
    o = PR.moon(x, y, r, halo=1.0)
    for s in (-1, 1):
        o += f'<circle cx="{x + s * r * .32:.1f}" cy="{y - r * .1:.1f}" r="{r * .09:.1f}" fill="#2a2f5c"/>'
        o += line([(x + s * r * .18, y - r * (.36 + .12 * worry)), (x + s * r * .46, y - r * (.3 - .1 * worry))], 3.2, "#2a2f5c",
                  taper=0, wmin=1, seed=33 + (s > 0))
    o += line([(x - r * .18, y + r * .32), (x, y + r * (.26 + .06 * math.sin(t * 6))), (x + r * .18, y + r * .32)], 3.2, "#2a2f5c",
              taper=0, wmin=1, seed=35)
    return o


def glasses(x, y, k):
    return things.cat_glasses(x, y, k)


def clipboard(x, y, k, rot=0.0, u=0.0):
    o = shape(lib.rrect(-60, -80, 60, 80, 8), "#a8774a", "", w=4, seed=9200)
    o += shape(lib.rect_pts(-48, -64, 48, 72), "#fbf8f1", "", w=3, seed=9201)
    o += shape(lib.rrect(-24, -92, 24, -70, 5), "#9aa0aa", "", w=3, seed=9202)
    for i in range(3):
        if u * 3 > i:
            o += PR.check_mark(-10, -36 + 34 * i, .5, clamp(u * 3 - i), seed=9210 + i)
    return tf(o, x, y, k, rot)


def sci_cat(x, y, k, t, st, board=True, ticks=0.0, write=0.0):
    """Кот-учёный: круглые очки, планшет в лапе."""
    o = cat(x, y, k, t, st)
    o += things.cat_glasses(x, y, k)
    if board:
        o += clipboard(x + 130 * k, y - 120 * k, k * 1.3, rot=-10 + 4 * math.sin(t * 9) * write, u=ticks)
    return o


# ───────────── хук: ночь, Дима в кровати с ярким телефоном ─────────────
def phone_hold(head):
    return head[0] + 150, head[1] + 150


def hook_body(t, mark=True):
    """Ночь, спальня: Дима сидит в кровати у изголовья, яркий телефон у лица (синий свет на лице), палец листает; на тумбе
    будильник показывает 11; кот на одеяле щурится от света и прикрывает глаза лапой."""
    P = room(t, "night")
    o = [P["svg"], night(P)]
    bed_props(o)
    pr = probe(lambda: bed_sit(t, "screen74"))
    hx, hy = pr["head"]
    scr = math.sin(t * 9)
    ph = (hx + 165 + 6 * scr, hy + 175 - 10 * bump(t, HIT, .03, .25))
    f = bed_sit(t, dict(people.EXPR["dima"]["screen74"], bags=True), n=(ph[0] + 10, ph[1] + 40), f=(ph[0] - 20, ph[1] + 50),
                head_add=.05)
    o.append(f["svg"])
    o.append(blanket_over())
    o.append(phone_back(ph[0], ph[1], .95, rot=-24 + 4 * scr, lit=1.0))
    o.append(face_light(f["head"], ph, 1.0 + .5 * bump(t, HIT, .02, .3), t))
    o.append(clock_on_stand(t, 11, 0, 0, pop=bump(t, W(3), .03, .25)))
    sh = ease_out(clamp((t + .3) / .5))
    o.append(cat(790, 1240, .55, t, dict(look=(-.9, -.35), squint=1.0, perk=.4, paw=.75 * sh, paw_dx=-.4, tilt=-8 * sh,
                                         tail=18 * math.sin(t * 6))))
    if mark:
        cb = (130, 1240 - 220, 790 + 140, 1250)
        layout.prop("Дима с телефоном и будильник", camera.union([hero_box(), cb, (CLK[0] - 100, CLK[1] - 110, CLK[0] + 100, 1200)]))
    return "".join(o)


HOOK_CAM = (470, 1135, 1.33)


def frame_s01(t):
    """ХУК: ночь, Дима в кровати с ярким телефоном у лица, будильник 11, кот щурится."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── «уснул в два ночи»: будильник крупно ─────────────
def frame_s02(t):
    """«уснул в два ночи»: вставка — будильник на тумбе крупно, за ним окно с луной; на «два» стрелки сразу на 2, будильник
    подпрыгивает, «!»."""
    a, b = T0("s02"), T1("s02")
    o = [PL.wall("#cfc6e6", "#9a8a78", seed=210), rect(-1400, -1400, 2600, 2900, "#2a2f5c", .25)]
    o.append(PR.window(560, 900, 760, 760, mode="night", t=t, seed=4, curtain=True))
    o.append(moon_eyes(760, 360, 70, t, worry=ramp(t, W(7), .3)))
    o.append(PR.glow(300, 1200, 500, .5, "#ffd58a"))
    o.append(shape(lib.rrect(-100, 1240, 1180, 1300, 10), "#a8774a", "", w=5, seed=211))
    o.append(shape(lib.rect_pts(-100, 1300, 1180, 2400), "#8a6038", "", w=5, seed=212))
    o.append(PR.table_lamp(170, 1240, 1.1, on=1.0, seed=7, table=False))
    jumped = t >= W(7)
    hop = bump(t, W(7), .03, .3)
    cx, cy, r = 600.0, 1240 - 1.27 * 260 - 60 * hop, 260.0
    o.append(AL.shadow(cx, 1240, r))
    o.append(AL.alarm(cx, cy, r * (1 + .08 * hop), 2.0 if jumped else 11.0, 0.0, .5 * hop, t, uid="big"))
    o.append(fx.exclaim(cx + 330, cy - 330, t, W(7), dur=1.2, k=1.3))
    o.append(PR.zzz(cx - 330, cy - 300, 1.2, t, u=1 - ramp(t, W(7), .2)))
    layout.prop("будильник", (cx - 320, cy - 370, cx + 320, 1240))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(7), 10)
    return view("".join(o), 560 + dx, 960 + dy, 1.0 + .06 * u, 0, bg="#cfc6e6", t=t)


# ───────────── «одно видео, потом ещё одно»: лента в телефоне ─────────────
VCOLS = [("#ff9a76", "#ffd36b"), ("#7fc8ff", "#b5f0c9"), ("#c79bff", "#ff9fd0"), ("#8de1c0", "#fff09a"), ("#ffb36b", "#ff7a8a")]


def video_card(x0, y0, x1, y1, i, t):
    """Карточка-видео без текста: своё небо и фигура, большой треугольник «играть», полоска прогресса."""
    c0, c1 = VCOLS[i % len(VCOLS)]
    w, h = x1 - x0, y1 - y0
    o = rect(x0, y0, x1, y1, c0)
    o += rect(x0, y0 + h * .55, x1, y1, c1)
    kind = i % 3
    cx, cy = (x0 + x1) / 2, y0 + h * .55
    if kind == 0:
        o += shape([(x0, cy, 1), (cx - w * .15, y0 + h * .3, 1), (cx + w * .05, cy - h * .05, 1), (cx + w * .28, y0 + h * .25, 1), (x1, cy, 1)],
                   "#5a6fb0", "", w=3, seed=4000 + i)
        o += shape(ellipse_pts(cx + w * .25, y0 + h * .15, 34, 34, 14), "#fff3b0", "", w=3, seed=4010 + i)
    elif kind == 1:
        o += shape(ellipse_pts(cx, cy - 10, w * .22, w * .22, 18), "#ffffff", shape(ellipse_pts(cx, cy - 10, w * .1, w * .1, 14), "#e2453a",
                                                                                     "", w=3, seed=4020 + i), w=3, seed=4021 + i)
    else:
        for j in range(3):
            o += shape(ellipse_pts(cx - w * .25 + w * .25 * j, cy - 20 + 30 * math.sin(t * 6 + j), 40, 40, 14), ("#ffffff", "#2b2f3a", "#f2c14e")[j],
                       "", w=3, seed=4030 + i + j)
    o += shape([(cx - 40, cy + h * .18 - 50, 1), (cx + 50, cy + h * .18, 1), (cx - 40, cy + h * .18 + 50, 1)], "#ffffff", "", w=4, seed=4040 + i)
    o += rect(x0 + 30, y1 - 40, x1 - 30, y1 - 30, "#ffffff", .5)
    o += rect(x0 + 30, y1 - 40, x0 + 30 + (w - 60) * ((t * .4 + .3 * i) % 1), y1 - 30, "#e2453a")
    return o


def frame_s03(t):
    """«Сначала одно видео, потом ещё одно»: вставка — телефон крупно в ладони, большой палец смахивает карточку-видео
    вверх на «одно» и на «ещё одно»; вокруг ночь, свет экрана."""
    a, b = T0("s03"), T1("s03")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3770"), PR.glow(540, 900, 760, .5, BLUE)]
    for j in range(12):
        o.append(PR.star4(80 + 90 * j, 300 + 140 * ((j * 7) % 5), 8 + 4 * (j % 3), .5 + .5 * math.sin(t * 3 + j)))
    swipes = [W(10) - .05, W(13) - .05]
    n = sum(1 for q in swipes if t >= q + .3)
    mv = 0.0
    for q in swipes:
        if q <= t < q + .3:
            mv = ease_io((t - q) / .3)
    px, py, k = 540.0, 980.0, 1.45
    x0, y0, x1, y1 = -134, -284, 134, 284
    cid = lib.clip_rect(x0, y0, x1 - x0, y1 - y0, 30)
    hgt = y1 - y0
    cards = video_card(x0, y0 - mv * hgt, x1, y1 - mv * hgt, n, t) + video_card(x0, y1 - mv * hgt, x1, y1 + hgt - mv * hgt, n + 1, t)
    ph = shape(lib.rrect(-150, -300, 150, 300, 40), "#2b2f3a", "", w=5, seed=4100)
    ph += f'<g clip-path="url(#{cid})">{cards}</g>'
    ph += blob(lib.rrect(-34, -276, 34, -264, 6), "#2b2f3a")
    o.append(tf(ph, px, py, k, -4))
    sw = max((bump(t, q, .02, .3) for q in swipes), default=0.0)
    tipy = py + 200 * k - 260 * k * mv
    o.append(people.hand_svg("dima", (px + 230, tipy + 330), (-.5, -.9), k=2.6, curl=(.1, .55, .7, .8), spread=.1, thumb=.0, seed=86))
    o.append(PR.speed_arcs(px + 250, py - 120, 1.2, sw, t, seed=7, n=3, ang=-90))
    o.append(fx.sparks(px, py - 460, t, W(13), dur=.7, k=1.1, seed=5))
    layout.prop("телефон с видео", (px - 150 * k, py - 300 * k, px + 150 * k, py + 300 * k))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 980, 1.0 + .06 * u, 0, bg="#2d3770", t=t)


# ───────────── утро: голова как ватная ─────────────
def cotton(x, y, k, t, u=1.0):
    """Облако ваты вокруг головы: кольцо белых пушистых клубов, медленно клубятся (лицо открыто)."""
    if u <= 0:
        return ""
    o = ""
    n = 10
    for j in range(n):
        a_ = j * 2 * math.pi / n + .25 * math.sin(t * 1.3 + j)
        if math.sin(a_) > .55:                       # снизу (у шеи) клубов нет
            continue
        rr = 175 * k * u
        cx, cy = x + rr * math.cos(a_), y - 10 * k + rr * .85 * math.sin(a_)
        r = (62 + 12 * math.sin(t * 2 + j)) * k * u
        o += shape(ellipse_pts(cx, cy, r, r * .9, 14), "#ffffff",
                   blob(ellipse_pts(cx + r * .2, cy + r * .3, r * .7, r * .45, 12), "#e3e6ee", .9), w=3.5, seed=60 + j)
    return o


def frame_s04(t):
    """«а утром голова как ватная»: утро, на тумбе звенит будильник, Дима сидит в кровати с мешками под глазами, голову
    окутывает облако ваты, zzz; на «ватная» облако разбухает; кот на одеяле зевает-жмурится."""
    a, b = T0("s04"), T1("s04")
    P = room(t, "morning")
    o = [P["svg"]]
    bed_props(o)
    sway = math.sin(t * 2.2)
    pr = probe(lambda: bed_sit(t, "calm82"))
    hx0, hy0 = pr["head"]
    f = bed_sit(t, {"brows": "tired", "mouth": "tired", "lid": .28, "look": (.2, .2), "bags": True},
                n=(hx0 + 230, hy0 + 330), f=(hx0 + 170, hy0 + 340), head_add=-.1 + .04 * sway, lean=-.05 + .03 * sway)
    o.append(P["fg"])
    o.append(f["svg"])
    o.append(blanket_over())
    ring = 1.0 - ramp(t, W(19) + .2, .3)
    o.append(clock_on_stand(t, 7, 0, ring))
    o.append(AL.ring_marks(CLK[0], CLK[1] + 1.27 * CLK_R - 1.27 * CLK_R, CLK_R, t, amp=ring))
    hx, hy = f["head"]
    cu = popu(t, W(17) - .1, .35) * (1 + .35 * bump(t, W(19), .05, .35))
    o.append(cotton(hx, hy, 1.0, t, cu))
    o.append(fx.zzz(hx + 170, hy - 240, t, W(16), k=1.0))
    o.append(cat(830, 1240, .55, t, dict(look=(-.8, -.2), blink=.8, smile=.0, perk=.3, tilt=12 * math.sin(t * 1.5))))
    layout.prop("Дима в облаке ваты", camera.union([hero_box(), (hx - 280, hy - 260, hx + 280, hy + 200)]), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(19), 6)
    return view("".join(o), 500 + dx, 1100 + dy, 1.25 + .06 * u, 0, t=t)


# ───────────── почему: кот к зрителю ─────────────
def frame_s05(t):
    """«Знаешь, почему после экрана сон не идёт?»: ночь, кот впереди к зрителю, лапа вверх, «?»; за ним Дима в кровати
    с ярким телефоном."""
    a, b = T0("s05"), T1("s05")
    P = room(t, "night")
    o = [P["svg"], night(P)]
    bed_props(o)
    pr = probe(lambda: bed_sit(t, "screen74"))
    hx, hy = pr["head"]
    ph = (hx + 165, hy + 175)
    f = bed_sit(t, dict(people.EXPR["dima"]["screen74"], bags=True), n=(ph[0] + 10, ph[1] + 40), f=(ph[0] - 20, ph[1] + 50), head_add=.05)
    o.append(f["svg"])
    o.append(blanket_over())
    o.append(phone_back(ph[0], ph[1], .95, rot=-22, lit=1.0))
    o.append(face_light(f["head"], ph, 1.0, t))
    o.append(clock_on_stand(t, 11, 30))
    jump = bump(t, W(20), .05, .3)
    st = dict(look=(0, .05), perk=1.0, smile=.4, tilt=8 * math.sin(math.pi * ramp(t, W(21), .6)), paw=.75 * ease_out(ramp(t, W(20), .3)),
              legs=.5 * jump, tail=16 * math.sin(t * 5))
    o.append(cat(840, 1560 - 60 * jump, 1.0, t, st))
    o.append(fx.question(900, 1090, t, W(21) - .1, dur=9.0, k=1.3))
    layout.prop("кот и Дима", camera.union([hero_box(), (690, 1170, 1070, 1570)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1180, 1.0 + .06 * u, 0, t=t)


# ───────────── яркий экран говорит телу ─────────────
def frame_s06(t):
    """«Яркий экран перед сном говорит телу»: ближе, на «Яркий» телефон вспыхивает, синий луч на лицо, глаза Димы
    распахиваются; на «телу» по телу пробегает голубое сияние."""
    a, b = T0("s06"), T1("s06")
    P = room(t, "night")
    o = [P["svg"], night(P, 1.2)]
    bed_props(o)
    pr = probe(lambda: bed_sit(t, "screen74"))
    hx, hy = pr["head"]
    fl = popu(t, W(27) - .05, .3)
    ph = (hx + 170, hy + 170)
    ex = "screen74" if t < W(27) else {"brows": "up", "mouth": "flat", "lid": 1.0, "look": (.5, .5), "bags": True}
    f = bed_sit(t, ex, n=(ph[0] + 10, ph[1] + 40), f=(ph[0] - 20, ph[1] + 50), head_add=.05 - .04 * fl)
    o.append(f["svg"])
    o.append(blanket_over())
    o.append(PR.glow(ph[0], ph[1], 360, .7 * fl, BLUE))
    o.append(phone_back(ph[0], ph[1], .95 * (1 + .1 * bump(t, W(27), .03, .25)), rot=-22, lit=1.0 + fl))
    o.append(face_light(f["head"], ph, 1.0 + fl, t))
    bx = hero_box()
    sh = ramp(t, W(31) - .1, .7)
    if 0 < sh < 1:
        yy = bx[3] - (bx[3] - bx[1]) * sh
        o.append(PR.glow((bx[0] + bx[2]) / 2, yy, 260, .6 * math.sin(math.pi * sh), BLUE, ry=70))
    o.append(fx.exclaim(f["head"][0] - 150, f["head"][1] - 180, t, W(27), dur=1.0, k=.9))
    o.append(cat(860, 1240, .55, t, dict(look=(-.9, -.3), squint=1.0, perk=.6, paw=.7, paw_dx=-.4, tail=14 * math.sin(t * 5))))
    layout.prop("Дима и экран", camera.union([hero_box(), (ph[0] - 60, ph[1] - 90, ph[0] + 60, ph[1] + 90)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 120, hy + 260, 1.45 + .08 * u, 0, t=t)


# ───────────── что ещё день: солнце из телефона ─────────────
def frame_s07(t):
    """«что ещё день, и сон откладывается»: из телефона в комнату поднимается солнце, комната светлеет, луна в окне
    растерянно с «?»; на «откладывается» облачко сна с Z улетает за край."""
    a, b = T0("s07"), T1("s07")
    P = room(t, "night")
    A = P["a"]
    day = ease_io(ramp(t, a, W(35) - a + .3))
    o = [P["svg"], night(P, 1 - .7 * day)]
    o.append(rect(-1400, -1400, 2600, 2900, "#fff1b0", .22 * day))
    wx, wy = A["window"]
    o.append(moon_eyes(wx + 110, wy - 360, 50, t, worry=day))
    o.append(fx.question(wx + 200, wy - 440, t, W(34), dur=9.0, k=.8))
    bed_props(o)
    pr = probe(lambda: bed_sit(t, "screen74"))
    hx, hy = pr["head"]
    ph = (hx + 165, hy + 175)
    f = bed_sit(t, {"brows": "up", "mouth": "flat", "lid": 1.0, "look": (.6, -.6), "bags": True}, n=(ph[0] + 10, ph[1] + 40),
                f=(ph[0] - 20, ph[1] + 50), head_add=.02)
    o.append(f["svg"])
    o.append(blanket_over())
    o.append(phone_back(ph[0], ph[1], .95, rot=-22, lit=1.0))
    sx_, sy_ = ph[0] + 140 * day, ph[1] - 420 * day
    o.append(PR.glow(sx_, sy_, 300, .8 * day, "#fff1b0"))
    o.append(PR.sun(sx_, sy_, 30 + 110 * day, rays=day, t=t, seed=2))
    o.append(clock_on_stand(t, 11, 50))
    away = ramp(t, W(38) - .1, .9)
    if t > W(36) - .1:
        cu = popu(t, W(36) - .1, .3)
        cxz, cyz = hx - 170 - 700 * away * away, hy - 280 - 120 * away
        o.append(PR.thought_cloud(cxz, cyz, .9 * cu, w=260, h=170, u=1.0, seed=8, dots=0, inner=PR.zzz(0, 10, 1.0, t)))
        o.append(PR.speed_arcs(cxz + 180, cyz, 1.0, away * (1 - away) * 4, t, seed=9, n=3, ang=0))
    o.append(cat(860, 1240, .55, t, dict(look=(-.6, -.8), perk=1.0, smile=.0, tilt=10 * day, tail=14 * math.sin(t * 5))))
    layout.prop("солнце из телефона", camera.union([hero_box(), (sx_ - 120, sy_ - 120, sx_ + 120, sy_ + 120)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1080, 1.08 + .05 * u, 0, t=t)


# ───────────── Гарвард: лаборатория сна ─────────────
LAB_FL = FLR
BEDS = ((250.0, LAB_FL), (800.0, LAB_FL))
BK = .9


def lab_room(t, tod="night"):
    """Лаборатория сна: светлая кафельная стена, окно, датчик на стойке между кроватями, две кровати."""
    o = [PL.wall("#e3edf2", "#b7c3c9", seed=520)]
    for j in range(-3, 14):
        o.append(line([(j * 110, 300), (j * 110, LAB_FL)], 2, "#cad8df", taper=0, wmin=1, seed=530 + j, op=.7))
    o.append(PL.sky_window(575, 760, 300, 340, tod, t, 1.0, "#8a9fb5", seed=5))
    o.append(shape(lib.rect_pts(560, 900, 590, LAB_FL), "#9aa0aa", "", w=4, seed=540))
    o.append(shape(lib.rrect(500, 860, 650, 960, 12), "#2b2f3a", line([(520, 920), (545, 890), (565, 930), (585, 880), (610, 915), (630, 905)],
                                                                        4, "#5fe08a", taper=0, wmin=1, seed=541), w=4, seed=542))
    if tod == "night":
        o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .2))
    o.append(PL.rug(560, LAB_FL + 90, 560, ("#7fa7c9", "#5f87ad"), seed=77))
    for (x, y) in BEDS:
        o.append(PR.bed(x + 120 * BK, y, BK, seed=int(x)))
        o.append(shape(ellipse_pts(x + 330, LAB_FL + 10, 44, 13, 12), "#e2453a", "", w=3, seed=int(x) + 3))
    return o


def sleeper(i, t, expr, hold=None, lean=-.12, head_add=0.0):
    """Испытуемый в кровати лаборатории: 0 — парень в зелёной футболке (с планшетом), 1 — девушка (с книгой)."""
    x, y = BEDS[i]
    who = ("stud82", "mom82")[i]
    k = .72
    hip = (x - 60, y - 118 * BK - 6)
    sc = k * people.HEIGHT.get(who, 1.0)
    feet = {"n": ((hip[0] + 500 * sc, hip[1] - 10 * sc), -85.0), "f": ((hip[0] + 470 * sc, hip[1] - 16 * sc), -85.0)}
    kw = {"lean_add": lean, "head_add": head_add}

    def mk(arms):
        kk = dict(kw)
        if arms:
            kk["arms"] = arms
        return people._fig82(who, hip[0], hip[1], k, "sit_desk", t, expr, feet, False, kk)
    if hold:
        f = pose.reach(mk, n=hold[0], f=hold[1])
    else:
        f = mk(None)
    return f, hip


def lab_pillow(i):
    x, y = BEDS[i]
    return PR.pillow(x - 170, y - 118 * BK - 90, 1.25, seed=30 + i)


def lab_blanket(i, bump=1.0):
    x, y = BEDS[i]
    return PR.blanket(x + 150, y - 118 * BK + 10, 1.0, w=560, h=130, seed=40 + i, col=("quilt", "quilt")[i], bump=bump)


def tablet(x, y, k=1.0, rot=0.0, lit=1.0):
    o = PR.glow(0, 0, 200, .6 * lit, BLUE)
    o += shape(lib.rrect(-80, -110, 80, 110, 14), "#2b2f3a", "", w=4, seed=1800)
    o += line([(-82, -100), (-82, 100)], 6, BLUE, taper=0, wmin=1, seed=1801, op=.8 * lit)
    return tf(o, x, y, k, rot)


def lab_scene(t, i_focus=None, tod="night", tab_expr="focus", book_expr="focus", tab_open=1.0, book_sleep=0.0, flip_book=0.0):
    """Обе кровати с испытуемыми. Возвращает (список svg, головы [h0, h1], точки предметов)."""
    o = lab_room(t, tod)
    heads, items = [], []
    for i in range(2):
        o.append(lab_pillow(i))
        pr = probe(lambda: sleeper(i, t, "calm")[0])
        hx, hy = pr["head"]
        if i == 0:
            it = (hx + 140, hy + 170)
            ex = tab_expr
            f, hip = sleeper(i, t, ex, hold=((it[0] + 20, it[1] + 50), (it[0] - 20, it[1] + 60)), head_add=.04)
        else:
            it = (hx + 140 + 40 * book_sleep, hy + 190 + 80 * book_sleep)
            ex = book_expr
            f, hip = sleeper(i, t, ex, hold=((it[0] + 30, it[1] + 30), (it[0] - 30, it[1] + 40)), head_add=.04 - .14 * book_sleep,
                             lean=-.12 - .08 * book_sleep)
        o.append(f["svg"])
        o.append(lab_blanket(i))
        if i == 0:
            o.append(tablet(it[0], it[1], .62, rot=-20, lit=tab_open))
            o.append(PR.beam(it[0], it[1], math.degrees(math.atan2(f["head"][1] - it[1], f["head"][0] - it[0])), 260, 50, .4 * tab_open,
                             1.0, color=BLUE, core=False))
            o.append(PR.glow(f["head"][0] + 20, f["head"][1], 150, .45 * tab_open, BLUE))
        else:
            o.append(PR.book_back(it[0], it[1] + 40, .75, rot=-10 - 50 * book_sleep, cover="#c0504d"))
            o.append(PR.glow(it[0], it[1], 220, .35, "#ffd58a"))
        heads.append(f["head"])
        items.append(it)
    return o, heads, items


def frame_s08(t):
    """«В Гарварде люди перед сном читали»: лаборатория сна, две кровати; парень с планшетом и девушка с книгой; кот-учёный
    в очках на полу между кроватями пишет в планшете."""
    a, b = T0("s08"), T1("s08")
    o, heads, items = lab_scene(t)
    o.append(sci_cat(575, LAB_FL + 30, .62, t, dict(look=(-.2, -.6), perk=1.0, smile=.5, tail=14 * math.sin(t * 4)), write=1.0,
                     ticks=ramp(t, W(41), 1.0)))
    o.append(fx.spring_in(PR.star4(575, 560, 26, 1.0), 575, 560, t, W(40)))
    layout.prop("лаборатория сна", (40, 820, 1090, LAB_FL + 40))
    u = ease_io(ramp(t, a, b - a))
    zin = 1 - ease_out(ramp(t, a - .05, .45))
    return view("".join(o), 600, 1020, .98 + .1 * zin + .04 * u, 0, t=t)


def frame_s09(t):
    """«либо с яркого экрана»: ближе левая кровать, парень с ярким планшетом, на «яркого» планшет вспыхивает."""
    a, b = T0("s09"), T1("s09")
    fl = popu(t, W(47) - .05, .3)
    o, heads, items = lab_scene(t, tab_open=1.0 + 1.2 * fl)
    o.append(PR.glow(items[0][0], items[0][1], 320, .6 * fl, BLUE))
    o.append(fx.sparks(items[0][0], items[0][1] - 150, t, W(47), dur=.7, k=1.0, seed=3))
    hx, hy = heads[0]
    layout.prop("парень с планшетом", (hx - 200, hy - 160, items[0][0] + 160, LAB_FL - 80))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 140, hy + 200, 1.7 + .08 * u, 0, t=t)


def frame_s10(t):
    """«либо бумажную книгу»: правая кровать, девушка с бумажной книгой, тёплый свет; на «бумажную» книга раскрывается
    шире, сердечко."""
    a, b = T0("s10"), T1("s10")
    o, heads, items = lab_scene(t)
    hx, hy = heads[1]
    o.append(fx.heart(hx + 170, hy - 140, t, W(50), dur=1.2, k=.8))
    o.append(fx.sparks(items[1][0], items[1][1] - 120, t, W(50), dur=.7, k=.8, seed=4))
    layout.prop("девушка с книгой", (hx - 200, hy - 160, items[1][0] + 180, LAB_FL - 80))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 130, hy + 200, 1.7 + .08 * u, 0, t=t)


def open_eyes(x, y, k, t):
    """Два широко открытых глаза — «не спится»."""
    o = ""
    for s in (-1, 1):
        o += shape(ellipse_pts(x + s * 44 * k, y, 38 * k, 30 * k, 16), "#ffffff",
                   f'<circle cx="{x + s * 44 * k + 6 * math.sin(t * 3):.1f}" cy="{y:.1f}" r="{13 * k:.1f}" fill="#1c1622"/>', w=4, seed=1900 + (s > 0))
    return o


def frame_s11(t):
    """«С экраном они засыпали дольше»: обе кровати ночью; над парнем с планшетом — часы и открытые глаза, у девушки книга
    легла, глаза закрыты, над ней zzz."""
    a, b = T0("s11"), T1("s11")
    sl = ease_io(ramp(t, a + .1, .6))
    o, heads, items = lab_scene(t, tab_expr={"brows": "up", "mouth": "flat", "lid": 1.0, "look": (.5, .5)},
                                book_expr={"brows": "calm", "mouth": "smile", "lid": 1 - sl, "look": (.3, .4)}, book_sleep=sl)
    h0, h1 = heads
    s = popu(t, W(53) - .05, .3)
    if s > 0:
        o.append(PR.clock(h0[0] - 20, h0[1] - 250, 70 * s, *PR.clock_hm(1, 40 + 20 * ramp(t, W(55), .5)), seed=11))
        o.append(open_eyes(h0[0] + 140, h0[1] - 250, s, t))
    o.append(fx.zzz(h1[0] + 60, h1[1] - 170, t, a + .3, k=1.1))
    o.append(fx.sweat(h0[0] - 90, h0[1] - 40, t, W(56), dur=1.0, k=.9))
    o.append(sci_cat(575, LAB_FL + 30, .55, t, dict(look=(-.6, -.6), perk=1.0, smile=.3, tail=14 * math.sin(t * 4)), write=1.0,
                     ticks=ramp(t, W(55), .8)))
    layout.prop("две кровати", (40, h0[1] - 340, 1090, LAB_FL - 60))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(56), 5)
    return view("".join(o), 600 + dx, 1020 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s12(t):
    """«а утром были более сонными»: утро в лаборатории; парень после планшета зевает и клюёт носом в облаке ваты, девушка
    бодро потягивается с книгой; кот-учёный ставит галочку."""
    a, b = T0("s12"), T1("s12")
    nod = .5 + .5 * math.sin((t - a) * 5)
    o, heads, items = lab_scene(t, tod="morning", tab_open=0.0,
                                tab_expr={"brows": "sad", "mouth": "o" if t > W(61) - .2 else "flat", "open": .5, "lid": .25, "look": (.2, .3)},
                                book_expr="smile")
    h0, h1 = heads
    o.append(cotton(h0[0], h0[1], .75, t, popu(t, a - .4, .3) * (1 + .3 * bump(t, W(61), .05, .3))))
    o.append(fx.zzz(h0[0] + 120, h0[1] - 200, t, a, k=.9))
    o.append(fx.sparks(h1[0], h1[1] - 170, t, W(59), dur=.9, k=1.0, seed=6))
    o.append(sci_cat(575, LAB_FL + 30, .62, t, dict(look=(-.7, -.5), perk=1.0, smile=.6, tilt=6 * nod, tail=14 * math.sin(t * 4)),
                     write=1.0, ticks=ramp(t, W(59), 1.0)))
    layout.prop("две кровати утром", (40, h0[1] - 300, 1090, LAB_FL - 60))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1020, 1.02 + .05 * u, 0, t=t)


# ───────────── решение: прихожая, телефон на зарядку ─────────────
HALL_V = 0                     # прихожая: вешалка и зеркало слева, входная дверь справа
TUMB = (520.0, FLR)            # тумбочка у двери: низ по центру


def hall_tumb(t, k=1.0):
    """Тумбочка с ящиком и розеткой на стене над ней. Возвращает (svg, верх крышки, центр розетки)."""
    x, y = TUMB
    top = y - 360 * k
    o = shape(lib.rrect(x - 140 * k, top, x + 140 * k, y, 10), "#a8774a",
              blob(lib.rect_pts(x - 140 * k, top + 150 * k, x + 140 * k, top + 160 * k), "#8a6038")
              + shape(ellipse_pts(x, top + 230 * k, 16 * k, 10 * k, 10), "#e8d9b8", "", w=3, seed=1501), w=4, seed=1500)
    sx, sy = x + 90 * k, top - 130 * k
    o += shape(lib.rrect(sx - 38 * k, sy - 38 * k, sx + 38 * k, sy + 38 * k, 10), "#f7f1e3", "", w=4, seed=1502)
    for s_ in (-1, 1):
        o += f'<circle cx="{sx + s_ * 13 * k:.1f}" cy="{sy:.1f}" r="{6 * k:.1f}" fill="#1c1622"/>'
    return o, top, (sx, sy)


def frame_s13(t):
    """«Поэтому теперь Дима ставит»: прихожая вечером, Дима у тумбочки возле входной двери держит телефон, на «Поэтому»
    лампочка-идея, на «ставит» кладёт телефон на тумбочку; кот у двери смотрит."""
    a, b = T0("s13"), T1("s13")
    P = PL.hall(t, tod="evening", v=HALL_V)
    o = [P["svg"], rect(-1400, -1400, 2600, 2900, "#2a2f5c", .16), PR.glow(520, 760, 520, .35, "#ffd58a")]
    tb, top, sock = hall_tumb(t)
    o.append(tb)
    x = 200
    pr = probe(lambda: stand(x, t, "calm82", "d82_rest", k=.84, fl=FLR))
    hx, hy = pr["head"]
    put = ease_io(ramp(t, W(65) - .1, .5))
    p0 = (hx + 170, hy + 330)
    p1 = (TUMB[0] - 30, top - 26)
    ph = (p0[0] + (p1[0] - p0[0]) * put, p0[1] + (p1[1] - p0[1]) * put)
    f = pose.reach(lambda arms: stand(x, t, "resolve" if t > W(62) + .15 else "calm82", "d82_rest", k=.84, fl=FLR, arms=arms,
                                      lean_add=.06 * put),
                   n=(ph[0] - 10, ph[1] + 30))
    o.append(f["svg"])
    o.append(phone_back(ph[0], ph[1], .8, rot=-15 + 105 * put, lit=1 - .7 * put))
    fhx, fhy = f["head"]
    o.append(fx.idea(fhx + 10, fhy - 230, t, W(62), dur=1.6, k=1.0))
    o.append(cat(900, FLR, .6, t, dict(look=(-.8, -.4), perk=1.0, smile=.6, tail=16 * math.sin(t * 4),
                                       legs=.3 * bump(t, W(65), .05, .3))))
    layout.prop("Дима и тумбочка", camera.union([hero_box(), (TUMB[0] - 140, top - 170, TUMB[0] + 140, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 1000, 1.0 + .05 * u, 0, t=t)


def frame_s14(t):
    """«телефон на зарядку в коридоре»: вставка сверху — на крышке тумбочки телефон экраном вниз, рука вставляет в него
    штекер зарядки; на «зарядку» зелёная молния; кот кладёт лапу на край."""
    a, b = T0("s14"), T1("s14")
    o = [rect(-1400, -1400, 2600, 2900, "#b98a5a"), PR.glow(540, 960, 760, .3, "#ffe6b0")]
    for j in range(6):
        o.append(line([(-200, 500 + 260 * j), (1300, 520 + 260 * j)], 3, "#a07248", taper=0, wmin=1, seed=1520 + j, op=.8))
    plug = ease_io(ramp(t, a - .1, W(68) - a + .15))
    px, py = 470.0, 980.0
    ph = shape(lib.rrect(-300, -150, 300, 150, 46), "#2b2f3a",
               blob(lib.rrect(-270, -120, -120, 120, 30), "#ffffff", .06)
               + shape(lib.rrect(-250, -100, -150, 0, 24), "#1b1e26", f'<circle cx="-222" cy="-72" r="18" fill="#3a4050"/>'
                       f'<circle cx="-178" cy="-28" r="18" fill="#3a4050"/>', w=3, seed=1531), w=5, seed=1530)
    o.append(tf(ph, px, py, 1.0, -6))
    gap = 220 * (1 - plug)
    tipx = px + 300 + gap
    o.append(line([(tipx + 120, py - 4), (tipx + 330, py - 40), (1300, py - 140)], 14, "#f7f1e3", taper=0, wmin=1, seed=1532))
    o.append(shape(lib.rrect(tipx, py - 32, tipx + 130, py + 22, 12), "#f7f1e3", "", w=4, seed=1533))
    o.append(people.hand_svg("dima", (tipx + 70, py - 70), (-.95, .2), k=2.4, curl=(.45, .55, .65, .7), spread=.1, thumb=.45, seed=87))
    s = popu(t, W(68), .3)
    if s > 0:
        o.append(PR.glow(px, py - 330, 240, .6 * s, "#b5f5a5"))
        bolt = [(20, -120, 1), (-50, 10, 1), (0, 10, 1), (-30, 120, 1), (70, -30, 1), (16, -30, 1)]
        o.append(tf(shape(bolt, "#5fe08a", "", w=5, seed=1534), px, py - 330, 1.3 * s))
    o.append(fx.sparks(px, py - 330, t, W(70), dur=.8, k=1.0, seed=8))
    paw = ease_out(ramp(t, W(70) - .3, .3))
    o.append(cat(150, 1560 - 120 * paw, 1.0, t, dict(look=(.8, -.3), perk=1.0, smile=.7, paw=.6 * paw, tail=14 * math.sin(t * 4))))
    layout.prop("телефон на зарядке", (px - 310, py - 460, tipx + 140, py + 160))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1000, 1.0 + .05 * u, 0, bg="#b98a5a", t=t)


# ───────────── в кровать с бумажной книгой ─────────────
def evening(P):
    sx, sy = P["a"]["stand"]
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .2) + PR.glow(sx - 20, sy - 130, 560, .7, "#ffd58a")


def reader(t, expr, book_u=1.0, low=0.0, head_add=0.05, lean=-.12, flip=0.0):
    """Дима сидит в кровати и держит раскрытую бумажную книгу; low 0…1 — книга опускается на грудь/живот."""
    pr = probe(lambda: bed_sit(t, "calm82"))
    hx, hy = pr["head"]
    bk = (hx + 150 + 20 * low, hy + 200 + 140 * low)
    f = bed_sit(t, expr, n=(bk[0] + 50, bk[1] + 30), f=(bk[0] - 40, bk[1] + 40), head_add=head_add, lean=lean)
    return f, bk


def frame_s15(t):
    """«и берёт в кровать бумажную книгу»: спальня, тёплая лампа; Дима сидит в кровати, раскрывает книгу (на «берёт» книга
    поднимается к лицу), кот на «кровать» запрыгивает на одеяло."""
    a, b = T0("s15"), T1("s15")
    P = room(t, "evening")
    o = [P["svg"], evening(P)]
    bed_props(o)
    up = ease_out(ramp(t, W(72) - .1, .4))
    f, bk = reader(t, "calm_smile", low=.6 * (1 - up))
    o.append(f["svg"])
    o.append(blanket_over())
    o.append(PR.book_back(bk[0], bk[1] + 30, .95, rot=-12, cover="#c0504d"))
    o.append(PR.glow(bk[0], bk[1], 200, .35 * up, "#ffd58a"))
    o.append(clock_on_stand(t, 11, 0))
    land = W(74)
    j = ease_io(ramp(t, a, land - a))
    x = 1180 + (850 - 1180) * j
    y = FLR + (1240 - FLR) * j - 220 * math.sin(math.pi * j)
    o.append(cat(x, y, .55, t, dict(look=(-.8, -.2), legs=1.0 if j < 1 else 0.0, perk=1.0, smile=.7, tail=16 * math.sin(t * 4))))
    o.append(fx.sparks(bk[0], bk[1] - 180, t, W(76), dur=.8, k=.9, seed=5))
    layout.prop("Дима с книгой", camera.union([hero_box(), (bk[0] - 120, bk[1] - 120, bk[0] + 120, bk[1] + 120)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1110, 1.2 + .05 * u, 0, t=t)


def frame_s16(t):
    """«Пара страниц, и Дима спит»: Дима листает (страница переворачивается на «страниц»), веки тяжелеют, на «спит» книга
    ложится на грудь, голова на подушку, zzz; кот на одеяле смотрит."""
    a, b = T0("s16"), T1("s16")
    P = room(t, "evening")
    o = [P["svg"], evening(P)]
    bed_props(o)
    sl = ease_io(ramp(t, W(80) - .1, .6))
    ex = {"brows": "calm", "mouth": "smile" if sl > .5 else "flat", "lid": .8 * (1 - sl), "look": (.4, .5)}
    f, bk = reader(t, ex, low=sl, head_add=.05 - .2 * sl, lean=-.12 - .1 * sl)
    o.append(f["svg"])
    o.append(blanket_over())
    if sl < .5:
        o.append(PR.book_back(bk[0], bk[1] + 30, .95, rot=-12 - 40 * sl, cover="#c0504d"))
    else:
        o.append(PR.book_open(bk[0] - 10, bk[1] + 70, .95, rot=-8, cover="#c0504d"))
    fl = ramp(t, W(78) - .1, .3)
    if 0 < fl < 1:
        o.append(PR.speed_arcs(bk[0] + 120, bk[1] - 40, .8, 1.0, t, seed=4, n=3, ang=0))
    hx, hy = f["head"]
    o.append(fx.zzz(hx + 120, hy - 180, t, W(81) - .1, k=1.1))
    o.append(clock_on_stand(t, 11, 20))
    o.append(cat(850, 1240, .55, t, dict(look=(-.8, -.3), perk=.8, smile=.6, blink=sl * .6, tail=12 * math.sin(t * 3))))
    layout.prop("Дима засыпает с книгой", camera.union([hero_box(), (bk[0] - 120, bk[1] - 120, bk[0] + 120, bk[1] + 120)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1110, 1.2 + .06 * u, 0, t=t)


def sleeping(t, P, o):
    """Дима спит в кровати, книга на груди. Возвращает (f, книга)."""
    bed_props(o)
    ex = {"brows": "calm", "mouth": "smile", "lid": 0.0, "look": (.3, .4)}
    f, bk = reader(t, ex, low=1.0, head_add=-.15, lean=-.22)
    o.append(f["svg"])
    o.append(blanket_over())
    return f, bk


def frame_s17(t):
    """«а кот спит прямо на книге»: ближе; кот перешагивает к Диме и сворачивается клубком на книге у него на груди, на
    «книге» закрывает глаза, сердечко."""
    a, b = T0("s17"), T1("s17")
    P = room(t, "evening")
    o = [P["svg"], evening(P)]
    f, bk = sleeping(t, P, o)
    o.append(PR.book_open(bk[0] - 10, bk[1] + 70, .95, rot=-8, cover="#c0504d"))
    hx, hy = f["head"]
    o.append(fx.zzz(hx + 110, hy - 170, t, a - 1.0, k=1.0))
    curl_t = W(84)
    if t < curl_t:
        j = ease_io(ramp(t, a, curl_t - a))
        x = 850 + (bk[0] + 10 - 850) * j
        y = 1240 + (bk[1] + 20 - 1240) * j - 90 * math.sin(math.pi * j)
        o.append(cat(x, y, .5, t, dict(look=(-.7, .3), walk=(t * 2) % 1, perk=.8, smile=.6, tail=12 * math.sin(t * 3))))
    else:
        sl = ramp(t, W(86), .4)
        o.append(CT.curl(bk[0] + 10, bk[1] + 30, .45, dict(sleep=sl, smile=.6, blink=sl), t))
        o.append(fx.zzz(bk[0] - 40, bk[1] - 110, t, W(87) - .1, k=.7))
        o.append(fx.heart(bk[0] + 120, bk[1] - 150, t, W(87), dur=1.2, k=.7))
    layout.prop("кот на книге", camera.union([hero_box(), (bk[0] - 150, bk[1] - 150, bk[0] + 150, bk[1] + 80)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), bk[0] - 80, bk[1] - 60, 1.55 + .08 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если ты тоже засыпаешь только под утро»: ночь, лампа погашена, луна в окне; Дима спит с книгой, кот на книге
    открывает глаз, поднимает голову и подмигивает зрителю."""
    a, b = T0("s19"), T1("s19")
    P = room(t, "night")
    o = [P["svg"], night(P, .8)]
    wx, wy = P["a"]["window"]
    o.append(moon_eyes(wx + 110, wy - 360, 50, t, worry=0.0))
    f, bk = sleeping(t, P, o)
    o.append(PR.book_open(bk[0] - 10, bk[1] + 70, .95, rot=-8, cover="#c0504d"))
    hx, hy = f["head"]
    o.append(fx.zzz(hx + 110, hy - 170, t, a - 1.0, k=1.0))
    wake = ramp(t, W(93) - .1, .3)
    o.append(CT.curl(bk[0] + 10, bk[1] + 30, .45, dict(sleep=1 - wake, smile=.8, blink=1 - wake, look=(.3, .3)), t))
    o.append(fx.heart(bk[0] + 120, bk[1] - 150, t, W(96) - .2, dur=1.2, k=.7))
    o.append(clock_on_stand(t, 11, 30))
    layout.prop("Дима и кот на книге", camera.union([hero_box(), (bk[0] - 150, bk[1] - 150, bk[0] + 150, bk[1] + 80)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 500, 1120, 1.25 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
