"""Рилс 189 «Рассказал всем, не начал»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: кухня днём (хук, друзья, хлопают), спальня (не хочется начинать), коридор университета (исследование в
Нью-Йорке), комната со столом (учебник, десять минут, неделя, кот спит на словах). Надписи на рисунке — только слова
фразы: «английский», «молодец!». Чисел на рисунке нет."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402
from studio_props import speech  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
KV = 2                        # вариант кухни
SV = 2                        # вариант комнаты со столом
BV = 2                        # вариант спальни
RED = "#e2453a"
GOLD = "#f2b632"
BOOK = "#3f74c4"              # обложка учебника английского

FRIENDS = (("pal", 600), ("girl", 735), ("cap", 870), ("bob", 1005), ("beard", 1140))   # пятеро друзей слева направо


# ───────────── помощники ─────────────
def dstand(x, t, expr="proud82", pose_="d82_rest", k=.84, lift=0.0, **kw):
    """Дима стоя на полу мест кита (FLOOR 1500), lift — подскок."""
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


def probe(draw):
    """Фигура без регистрации рамок (узнать, где голова, до настоящего рисования)."""
    nw, ns = len(layout.REG["world"]), len(layout.REG["screen"])
    f = draw()
    del layout.REG["world"][nw:], layout.REG["screen"][ns:]
    return f


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def talk(t, look=(.6, -.1), smile=.6):
    return {"brows": "up", "mouth": "talk", "open": .25 + .35 * abs(math.sin(t * 11)), "lid": .9, "look": look, "smile": smile}


def happy(look=(-.6, -.1), smile=.9):
    return {"brows": "up", "mouth": "smile", "smile": smile, "lid": .9, "look": look}


def mate(who, x, t, expr=None, k=.66, arms=None, flip=True, fl=FLR, lift=0.0):
    """Друг стоя (who — лицо из people.FACES), повёрнут к Диме (flip)."""
    sc = k * people.HEIGHT.get(who, 1.0)
    hip = fl - lift - (people.LEG_LEN - 12) * sc - 6
    feet = people.stand_kw(x, hip, k, who)["feet"]
    kw = {"arms": arms} if arms else {}
    return people.figure(who, x, hip, k, expr=expr or happy(), feet=feet, flip=flip, head_ang=.03 * math.sin(t * 3 + x), **kw)


def clap_arms(t, ph=0.0, on=1.0):
    """Руки хлопают перед грудью: ладони сходятся и расходятся."""
    g = 40 + 50 * abs(math.sin(t * 9 + ph)) * on
    return {"f": ("ik", (150 - g, -470), -1), "n": ("ik", (150 + g, -470), -1)}


def friends(t, n=5, expr_fn=None, clap=0.0, t_pop=None, k=.62):
    """Пятеро друзей справа, повёрнуты к Диме; t_pop — моменты выскакивания каждого."""
    o = []
    for i, (who, x) in enumerate(FRIENDS[:n]):
        if t_pop is not None and t < t_pop[i]:
            continue
        lift = 0.0
        if t_pop is not None:
            lift = 70 * bump(t, t_pop[i], .02, .22)
        e = expr_fn(i) if expr_fn else happy()
        arms = clap_arms(t, i * 1.3, clap) if clap > 0 else None
        f = mate(who, x, t, e, k=k, arms=arms, lift=lift)
        o.append(f["svg"])
    return "".join(o)


def textbook(x, y, k=1.0, rot=0.0, dust=0.0, web=0.0, t=0.0, seed=0):
    """Учебник стоит обложкой к зрителю (центр низа (x, y)), 220×300: флажок-полосы на обложке, без букв; пыль и паутина."""
    o = [blob(lib.rect_pts(-104, -296, 124, 8), "#000000", .16)]
    o.append(shape(lib.rect_pts(96, -292, 118, -6), "#f4efe2", "".join(line([(100, -270 + 26 * q), (114, -270 + 26 * q)], 1.6, "#c9bfa8",
                                                                                 seed=seed + 40 + q) for q in range(10)), w=3, seed=seed + 1))
    o.append(shape(lib.rect_pts(-110, -300, 100, 0), BOOK,
                   blob(lib.rect_pts(-110, -300, -84, 0), "#2c5598")
                   + shape(lib.rect_pts(-50, -230, 60, -150), "#ffffff",
                           blob(lib.rect_pts(-50, -230, 60, -203), RED) + blob(lib.rect_pts(-50, -177, 60, -150), RED)
                           + blob(lib.rect_pts(-50, -230, -6, -190), "#1f3f86"), w=3, seed=seed + 3)
                   + shape(ellipse_pts(5, -80, 34, 34, 16), "#ffd84a", "", w=3, seed=seed + 4), w=5, seed=seed + 2))
    if dust > 0:
        for q in range(18):
            px = -96 + (q * 53) % 190
            py = -290 + (q * 97) % 280
            o.append(blob(ellipse_pts(px, py, 5, 3, 6), "#e4ded2", .8 * dust))
        o.append(blob(lib.rect_pts(-110, -300, 100, 0), "#d9d3c6", .28 * dust))
        o.append(blob(lib.rect_pts(-110, -300, 118, -284), "#d9d3c6", .85 * dust))
    if web > 0:
        o.append(PR.cobweb(96, -296, .9, tremble=.5 * math.sin(t * 7), t=t, ang=135, seed=seed + 9))
    return tf("".join(o), x, y, k, rot)


def open_book(x, y, k=1.0, glow_=0.0, seed=0):
    """Раскрытый учебник на столе (центр дна корешка), строки-штрихи, без букв."""
    o = PR.glow(x, y - 70 * k, 190 * k, .5 * glow_, "#fff1b0") if glow_ > 0 else ""
    return o + PR.book_open(x, y, k, seed=seed, cover=BOOK)


def dust_cloud(x, y, t, t0, k=1.0, seed=0):
    u = ramp(t, t0, .7)
    return PR.dust_puff(x, y, k, u, seed=seed) if 0 < u < 1 else ""


def medal(x, y, k=1.0, rot=0.0, shine=0.0, seed=0):
    """Медаль на ленте (центр диска (x, y)), лента вверх к шее."""
    o = [shape([(-60, -230), (-18, -230), (14, -40), (-18, -30)], "#3f74c4", "", w=4, seed=seed + 1),
         shape([(60, -230), (18, -230), (-14, -40), (18, -30)], RED, "", w=4, seed=seed + 2),
         PR.glow(0, 0, 140, .6 * shine, "#fff1b0"),
         shape(ellipse_pts(0, 0, 62, 62, 24), GOLD, shape(ellipse_pts(0, 0, 42, 42, 20), "#ffd84a", "", w=2.6, seed=seed + 4), w=5, seed=seed + 3)]
    star = [(math.cos(math.radians(-90 + 36 * q)) * (26 if q % 2 == 0 else 11), math.sin(math.radians(-90 + 36 * q)) * (26 if q % 2 == 0 else 11))
            for q in range(10)]
    o.append(shape(star, "#f08a24", "", w=2.4, seed=seed + 5))
    return tf("".join(o), x, y, k, rot)


def week_cal(x, y, t, ticks_t, w=520, h=420, seed=0):
    """Календарь-лист: неделя клеток в ряд, галочки встают по ticks_t."""
    o = [shape(lib.rect_pts(x - w / 2, y - h / 2, x + w / 2, y + h / 2), "#ffffff",
               blob(lib.rect_pts(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 80), RED), w=5, seed=seed + 1)]
    for q in range(3):
        o.append(shape(ellipse_pts(x - w / 3 + q * w / 3, y - h / 2, 12, 16, 10), "#7a8494", "", w=3, seed=seed + 2 + q))
    cw = (w - 40) / 7
    for i in range(7):
        cx_ = x - w / 2 + 20 + cw * (i + .5)
        cy_ = y + 30
        o.append(shape(lib.rect_pts(cx_ - cw / 2 + 4, cy_ - 60, cx_ + cw / 2 - 4, cy_ + 60), "#f7f1e3", "", w=2.6, seed=seed + 10 + i))
        if t >= ticks_t[i]:
            u = ease_out(ramp(t, ticks_t[i], .18))
            o.append(PR.check_mark(cx_, cy_, 1.25, u, col="#3aa655", w=10, seed=seed + 20 + i))
    return "".join(o)


def down_arrow(x, y, u, k=1.0, seed=0):
    """Толстая красная стрелка вниз (меньше)."""
    if u <= .02:
        return ""
    pts = [(-34, -150), (34, -150), (34, 0), (80, 0), (0, 110), (-80, 0), (-34, 0)]
    return tf(shape(pts, RED, "", w=5, seed=seed), x, y - 60 * (1 - u), k * (.6 + .4 * u))


def zip_lips(x, y, k=1.0, u=1.0, seed=0):
    """Палец у губ — «тсс»: короткие дуги-волны рядом."""
    if u <= .02:
        return ""
    return "".join(line([(x + (40 + 22 * q) * k, y - (30 + 10 * q) * k), (x + (52 + 22 * q) * k, y), (x + (40 + 22 * q) * k, y + (30 + 10 * q) * k)],
                        5 * k, "#4f78b5", taper=.3, seed=seed + q, op=u) for q in range(3))


def kitchen(t, tod="day"):
    P = PL.kitchen(t, tod=tod, v=KV)
    return P, P["a"], [P["svg"], P["fg"]]


def study(t, tod="day", laptop=False):
    P = PL.study(t, tod=tod, v=SV, laptop=laptop)
    return P, P["a"], [P["svg"], P["fg"]]


def sit_dima(A, t, expr="focus", arms=None, n=None, f_=None, k=.8, head_add=0.0):
    """Дима на стуле у стола комнаты; n/f_ — цели рук (pose.reach)."""
    cx_, cy_ = A["chair"]
    hip = cy_ - 10
    feet = people.sit_kw(cx_, hip, k)["feet"]
    draw = (lambda arms: people.dima82(cx_, hip, k, expr, "sit_desk", t=t, feet=feet, arms=arms, head_add=head_add))
    if n is None and f_ is None:
        return people.dima82(cx_, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add)
    return pose.reach(draw, n=n, f=f_)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Кухня днём: Дима гордо раскинул руки и рассказывает, на столе пыльный закрытый учебник с паутиной, кот на столе чихает от пыли."""
    P, A, o = kitchen(t)
    tx, ty = A["table"][0], A["table_top"]
    bx = tx + 40
    o.append(textbook(bx, ty, 1.15, -4, dust=1.0, web=1.0, t=t, seed=10))
    o.append(dust_cloud(bx + 20, ty - 300, t, HIT - .05, 1.2, seed=11))
    sneeze = bump(t, HIT, .04, .3)
    o.append(cat(tx + 270, ty, .62, t, dict(look=(-.9, -.2), squint=sneeze, perk=1.0 - .5 * sneeze, tilt=-14 * sneeze + 4 * math.sin(t * 5),
                                            tail=18 * math.sin(t * 6))))
    u = ease_out(clamp((t + .3) / .5))                          # уже шагает в кадр 0
    x = tx - 420 + 90 * u
    lift = 26 * bump(t, HIT, .05, .25)
    f = dstand(x, t, "proud82", "d82_shrug", k=.92, lift=lift, head_add=.05 * math.sin(t * 7))
    o.append(f["svg"])
    hx, hy = f["head"]
    if mark:
        layout.prop("Дима и пыльный учебник", camera.union([hero_box(), (bx - 130, ty - 360, bx + 140, ty)]))
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима с раскинутыми руками рассказывает, на столе пыльный учебник, кот чихает."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 560, 780, .76, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt), t, T0("s20"), T1("s20"), HIT, 560, 780, .76)


# ───────────── боли ─────────────
def frame_s02(t):
    """«пяти друзьям, что учит английский»: кухня, Дима слева говорит, пятеро друзей выскакивают по одному, пузырь «английский»."""
    a, b = T0("s02"), T1("s02")
    P, A, o = kitchen(t)
    pops = [a + .05 + (W(4) - a) * q / 5 for q in range(5)]
    o.append(friends(t, t_pop=pops, expr_fn=lambda i: happy(look=(-.7, -.1), smile=.7)))
    f = dstand(300, t, "proud82", "d82_one", k=.84, head_add=.04 * math.sin(t * 8))
    o.append(f["svg"])
    hx, hy = f["head"]
    u = ease_out(ramp(t, W(6) - .1, .25))
    o.append(speech.bubble(hx + 200, hy - 230, 470, 190, u, "английский", tail=(-130, 80), size=66))
    layout.prop("пятеро друзей", (500, 820, 1220, FLR))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(6), 6)
    return view("".join(o), 720 - 30 * uu + dx, 800 + dy, .78 + .03 * uu, 0, t=t)


def frame_s03(t):
    """«и ни разу не открыл учебник»: ближе, Дима держит пыльный учебник с паутиной, дует на него, пыль облаком; кот отпрыгивает."""
    a, b = T0("s03"), T1("s03")
    P, A, o = kitchen(t)
    tx, ty = A["table"][0], A["table_top"]
    f0 = probe(lambda: dstand(tx - 220, t, "doubt", "d82_rest", k=1.0))
    hx, hy = f0["head"]
    bk = (hx + 250, hy + 470)
    f = pose.reach(lambda arms: dstand(tx - 220, t, "doubt" if t < W(11) else "awkward", "d82_rest", k=1.0, arms=arms),
                   n=(bk[0] - 100, bk[1] - 120), f=(bk[0] - 90, bk[1] - 200))
    o.append(f["svg"])
    o.append(textbook(bk[0], bk[1], 1.25, 6, dust=1.0 - .5 * ramp(t, W(11), .4), web=1.0, t=t, seed=30))
    o.append(dust_cloud(bk[0] + 20, bk[1] - 300, t, W(11), 1.6, seed=31))
    j = ease_out(ramp(t, W(12) - .1, .35))
    o.append(cat(tx + 300 + 120 * j, ty - 160 * math.sin(math.pi * j), .55, t,
                 dict(look=(-.9, -.3), perk=1.0, legs=1.0 if 0 < j < 1 else 0.0, tail=20 * math.sin(t * 6))))
    layout.prop("пыльный учебник", (bk[0] - 150, bk[1] - 390, bk[0] + 170, bk[1] + 10))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(11), 8)
    return view("".join(o), bk[0] - 120 + 20 * uu + dx, hy + 380 + dy, 1.25 + .06 * uu, 0, t=t)


def frame_s04(t):
    """«Друзья хлопали, говорили «молодец»»: друзья хлопают, над ними пузырь «молодец!», Дима кланяется."""
    a, b = T0("s04"), T1("s04")
    P, A, o = kitchen(t)
    o.append(friends(t, clap=1.0 if t < W(16) + .3 else .4, expr_fn=lambda i: happy(look=(-.7, -.15), smile=1.0)))
    for i, (who, x) in enumerate(FRIENDS):
        if t > W(14) and i % 2 == 0:
            o.append(PR.sparkles(x - 130, 880, .7, bump(t, W(14) + .1 * i, .05, .5), t, seed=40 + i, n=4, r=60))
    bow = bump(t, W(15), .2, .6)
    f = dstand(300, t, "bliss", "d82_rest", k=.84, lean_add=.22 * bow)
    o.append(f["svg"])
    u = ease_out(ramp(t, W(16) - .1, .25))
    o.append(speech.bubble(830, 660, 440, 180, u, "молодец!", tail=(60, 90), size=70))
    layout.prop("друзья хлопают", (500, 820, 1220, FLR))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(16), 5)
    return view("".join(o), 720 + 30 * uu + dx, 960 + dy, .86 + .04 * uu, 0, t=t)


def frame_s05(t):
    """«и Диме было очень приятно»: ближе — Дима сияет и обнимает себя руками, сердечки; кот на табурете косится."""
    a, b = T0("s05"), T1("s05")
    P, A, o = kitchen(t)
    tx, ty = A["table"][0], A["table_top"]
    o.append(textbook(tx + 60, ty, 1.0, -4, dust=1.0, web=1.0, t=t, seed=50))
    f = dstand(360, t, "bliss", "d82_hold", k=.9, lift=14 * abs(math.sin(t * 4)))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.heart(hx + 150, hy - 120, t, a + .1, dur=1.6, k=1.0))
    o.append(fx.heart(hx - 130, hy - 60, t, W(20), dur=1.4, k=.8))
    o.append(fx.heart(hx + 40, hy - 230, t, W(21), dur=1.2, k=1.1))
    o.append(cat(tx + 280, ty, .6, t, dict(look=(-.9, -.1), smile=.0, squint=.5, tail=10 * math.sin(t * 3))))
    layout.prop("сияющий Дима", hero_box())
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 20 * uu, 1000, 1.0 + .06 * uu, 0, t=t)


# ───────────── вопрос кота ─────────────
def frame_s06(t):
    """«Знаешь, почему после этого»: кот на столе поднимает лапу, над ним «?», Дима оборачивается к нему."""
    a, b = T0("s06"), T1("s06")
    P, A, o = kitchen(t)
    tx, ty = A["table"][0], A["table_top"]
    cxp, cyp = tx + 120, ty
    st = dict(look=(-.9, -.3), perk=1.0, smile=.6, tail=14 * math.sin(t * 4))
    st.update(pose.paw(cxp, cyp, .75, (cxp - 60, cyp - 440)) if t > W(22) + .1 else {})
    o.append(cat(cxp, cyp, .75, t, st))
    o.append(fx.question(cxp + 30, cyp - 520, t, W(23), dur=1.4, k=1.3))
    turn = t > W(22) + .25
    f = dstand(tx - 380, t, "puzzled82" if turn else "bliss", "d82_rest", k=.86, flip=not turn)
    o.append(f["svg"])
    layout.prop("кот с вопросом", (cxp - 170, cyp - 600, cxp + 250, cyp + 10))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(23), 6)
    return view("".join(o), tx - 120 + dx, 1000 + dy, 1.0 + .06 * uu, 0, t=t)


def frame_s07(t):
    """«совсем не хочется начинать?»: спальня, Дима плюхается на кровать, учебник на тумбе, он отворачивается от него, кот на кровати."""
    a, b = T0("s07"), T1("s07")
    P = PL.bedroom(t, tod="day", v=BV)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    sx, sy = A["stand"]
    o.append(textbook(sx - 20, sy, .8, 3, dust=1.0, web=1.0, t=t, seed=70))
    drop = ease_out(ramp(t, a, .35))
    hx, hy = A["hip"]
    f = people.dima_bed(hx, hy - 90 * (1 - drop), .66, t=t, expr="glum")
    o.append(f["svg"])
    o.append(fx.sweat(hx - 250, hy - 260, t, W(28), dur=1.2, k=1.0))
    layout.prop("учебник на тумбе", (sx - 140, sy - 260, sx + 120, sy))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, a + .3, 7)
    return view("".join(o), 540 + 30 * uu + dx, 1060 + dy, .92 + .05 * uu, 0, t=t)


def frame_s08(t):
    """«Похвала за планы уже даёт чувство»: кухня, друг вешает Диме медаль на шею, искры, Дима выпячивает грудь."""
    a, b = T0("s08"), T1("s08")
    P, A, o = kitchen(t)
    put = W(34)
    f0 = probe(lambda: dstand(380, t, "proud82", "d82_rest", k=.9))
    hx, hy = f0["head"]
    neck = (hx, hy + 150)
    u = ease_in(ramp(t, a + .1, put - a - .1)) if "ease_in" in globals() else ramp(t, a + .1, put - a - .1) ** 2
    mp = (neck[0] + 420 * (1 - u), neck[1] - 520 * (1 - u))
    ff = mate("girl", 800, t, happy(look=(-.8, -.1), smile=1.0), k=.7)
    o.append(ff["svg"])
    f = dstand(380, t, "proud82" if t >= put else "bliss", "d82_rest", k=.9, lean_add=-.08 * ramp(t, put, .3))
    o.append(f["svg"])
    if t < put:
        o.append(medal(mp[0], mp[1] + 170, .85, 25 * (1 - u), seed=80))
    else:
        sw = 6 * math.sin((t - put) * 9) * math.exp(-(t - put) * 2)
        o.append(medal(neck[0], neck[1] + 170, .85, sw, shine=bump(t, put, .05, .6), seed=80))
        o.append(fx.sparks(neck[0], neck[1] + 170, t, put, dur=.9, k=1.1, seed=8))
    layout.prop("медаль", (neck[0] - 70, neck[1] - 60, neck[0] + 70, neck[1] + 240))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, put, 6)
    return view("".join(o), 540 + dx, hy + 520 + dy, 1.05 + .06 * uu, 0, t=t)


def frame_s09(t):
    """«будто дело почти сделано»: Дима сидит с медалью, руки за головой, над ним пузырь с большой зелёной галочкой над учебником."""
    a, b = T0("s09"), T1("s09")
    P, A, o = study(t)
    dkx, ty = A["desk"]
    o.append(textbook(dkx + 80, ty, .9, -3, dust=1.0, web=1.0, t=t, seed=90))
    f = sit_dima(A, t, "smug", k=.86)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(medal(hx + 10, hy + 330, .6, 3 * math.sin(t * 2), seed=91))
    bx, by = hx + 330, hy - 330
    u = ease_out(ramp(t, a + .05, .3))
    if u > .02:
        o.append(PR.speech_bubble(bx, by, 460, 320, u, seed=92, tail=(-200, 140)))
        o.append(PR.check_mark(bx, by, 4.2 * u, ease_out(ramp(t, W(38), .35)), col="#3aa655", w=13, seed=93))
    layout.prop("галочка «почти сделано»", (bx - 230, by - 160, bx + 230, by + 160))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(39), 6)
    return view("".join(o), hx + 140 + dx, hy + 260 + dy, 1.12 + .05 * uu, 0, t=t)


# ───────────── исследование ─────────────
def frame_s10(t):
    """«В Нью-Йорке студенты рассказывали о своих учебных планах»: коридор университета, Дима с книгой рассказывает студентке."""
    a, b = T0("s10"), T1("s10")
    P = PL.corridor(t, tod="day", v=1, ajar=0.0, number="")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dx_ = A["door"][0]
    ff = mate("stud82", dx_ - 40, t, {"brows": "up", "mouth": "smile", "smile": .5, "lid": .9, "look": (-.8, -.1)}, k=.82)
    o.append(ff["svg"])
    u = ease_out(ramp(t, a - .2, .6))
    x = dx_ - 620 + 180 * u
    if u < 1:
        f = people.dima82_walk(x, FLR - (people.LEG_LEN - 12) * .86 - 6, .86, (t * 1.8) % 1, t=t, expr="cheerful", mug=False)
    else:
        f = dstand(x, t, "proud82", "d82_rest", k=.86)
    o.append(f["svg"])
    hx, hy = f["head"]
    bu = ease_out(ramp(t, W(43), .25))
    if bu > .02:
        o.append(PR.speech_bubble(hx + 210, hy - 220, 360, 230, bu, seed=100, tail=(-110, 90)))
        o.append(tf(PR.book_open(0, 0, 1.0, seed=101, cover=BOOK) + PR.check_mark(110, -120, 1.2, 1.0, col="#3aa655", w=8, seed=102),
                    hx + 210, hy - 160, bu * .95))
    layout.prop("студентка слушает", camera.union([hero_box(), (dx_ - 200, 900, dx_ + 120, FLR)]))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(43), 5)
    return view("".join(o), dx_ - 300 + 30 * uu + dx, 1000 + dy, .98 + .05 * uu, 0, t=t)


def frame_s11(t):
    """«и их кто-то выслушивал»: ближе — студентка кивает, ладонь у уха, Дима продолжает рассказывать."""
    a, b = T0("s11"), T1("s11")
    P = PL.corridor(t, tod="day", v=1, ajar=0.0, number="")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dx_ = A["door"][0]
    nod = .08 * math.sin(t * 9)
    f0 = probe(lambda: mate("stud82", dx_ - 60, t, k=.92))
    shx, shy = f0["head"]
    ff = mate("stud82", dx_ - 60, t, {"brows": "up", "mouth": "smile", "smile": .6, "lid": .8 + .2 * math.sin(t * 9), "look": (-.8, .1)}, k=.92)
    o.append(ff["svg"])
    f = dstand(dx_ - 600, t, "cheerful", "d82_rest", k=.92, head_add=nod * .3)
    o.append(f["svg"])
    hx, hy = f["head"]
    for q in range(3):                                           # волны речи от Димы к уху студентки
        ph = ((t - a) * 1.6 + q / 3) % 1
        r = 60 + 140 * ph
        o.append(line([(hx + 110 + r, hy - 50 - r * .4), (hx + 130 + r, hy), (hx + 110 + r, hy + 50 + r * .4)], 7, "#4f78b5", taper=.3,
                      seed=111 + q, op=1 - ph))
    o.append(fx.sparks(shx - 60, shy - 120, t, W(51), dur=.8, k=.8, seed=11))
    layout.prop("студентка слушает", (dx_ - 260, shy - 200, dx_ + 140, FLR))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 330 + 20 * uu, hy + 420, 1.12 + .05 * uu, 0, t=t)


def frame_s12(t):
    """«Потом они занимались этими делами меньше»: за столом Дима с медалью зевает над учебником, красная стрелка вниз."""
    a, b = T0("s12"), T1("s12")
    P, A, o = study(t, tod="evening")
    o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .12))
    dkx, ty = A["desk"]
    o.append(open_book(dkx - 20, ty - 4, 1.1, seed=120))
    f = sit_dima(A, t, "sleepy", k=.86, head_add=.06 * math.sin(t * 2))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(medal(hx + 10, hy + 330, .6, 2 * math.sin(t * 2), seed=121))
    o.append(fx.zzz(hx + 120, hy - 160, t, a + .2, k=.9))
    o.append(down_arrow(dkx + 250, ty - 420, ease_out(ramp(t, W(57) - .1, .3)), 1.3, seed=122))
    layout.prop("стрелка вниз", (dkx + 140, ty - 660, dkx + 360, ty - 260))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(57), 6)
    return view("".join(o), dkx - 60 + dx, ty - 140 + dy, 1.12 + .05 * uu, 0, t=t)


def frame_s13(t):
    """«чем те, кто промолчал»: Дима прижал палец к губам (тсс) и второй рукой раскрывает учебник, искры над страницами."""
    a, b = T0("s13"), T1("s13")
    P, A, o = study(t)
    dkx, ty = A["desk"]
    f0 = probe(lambda: dstand(dkx - 330, t, "focus_smile", "d82_rest", k=.88))
    hx, hy = f0["head"]
    lips = (hx + 50, hy + 75)
    bk = (dkx - 10, ty - 4)
    f = pose.reach(lambda arms: dstand(dkx - 330, t, "focus_smile", "d82_rest", k=.88, arms=arms), f=lips, n=(bk[0] - 40, bk[1] - 60))
    o.append(open_book(bk[0], bk[1], 1.2, glow_=ramp(t, W(61) - .2, .4), seed=130))
    o.append(f["svg"])
    o.append(zip_lips(lips[0] + 20, lips[1], 1.0, ease_out(ramp(t, a + .1, .3)), seed=131))
    o.append(fx.sparks(bk[0], bk[1] - 120, t, W(61), dur=.9, k=1.0, seed=13))
    layout.prop("открытый учебник", (bk[0] - 140, bk[1] - 170, bk[0] + 140, bk[1] + 10))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dkx - 160 + 20 * uu, 1000, 1.0 + .05 * uu, 0, t=t)


# ───────────── решение ─────────────
def frame_s14(t):
    """«Поэтому теперь Дима молчит о планах»: кухня, телефон на столе светится, Дима переворачивает его экраном вниз, палец у губ, лампочка."""
    a, b = T0("s14"), T1("s14")
    P, A, o = kitchen(t)
    tx, ty = A["table"][0], A["table_top"]
    put = W(65)
    ph = (tx - 40, ty - 10)
    f0 = probe(lambda: dstand(tx - 330, t, "focus_smile", "d82_rest", k=.9))
    hx, hy = f0["head"]
    lips = (hx + 50, hy + 75)
    if t < put:
        f = pose.reach(lambda arms: dstand(tx - 330, t, "focus", "d82_rest", k=.9, arms=arms), n=(ph[0] - 20, ph[1] - 40))
        o.append(mini_phone(ph[0], ph[1] - 120, .85, rot=60 * ramp(t, put - .4, .4), screen="#9fd0ff"))
        o.append(fx.exclaim(ph[0] + 60, ph[1] - 330, t, a + .05, dur=.9, k=.8))
    else:
        f = pose.reach(lambda arms: dstand(tx - 330, t, "focus_smile", "d82_rest", k=.9, arms=arms), f=lips)
        o.append(PR.phone_flat(ph[0], ph[1], .9, face_down=True))
        o.append(zip_lips(lips[0] + 20, lips[1], 1.0, ease_out(ramp(t, put, .3)), seed=141))
    o.append(f["svg"])
    o.append(fx.idea(hx + 20, hy - 220, t, W(63), dur=1.6, k=1.0))
    o.append(cat(tx + 230, ty, .6, t, dict(look=(-.9, -.3), perk=1.0, smile=.8, tail=14 * math.sin(t * 4))))
    layout.prop("телефон", (ph[0] - 100, ph[1] - 260, ph[0] + 100, ph[1] + 10))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, put, 6)
    return view("".join(o), tx - 100 + dx, 1000 + dy, 1.0 + .05 * uu, 0, t=t)


def frame_s15(t):
    """«и сначала делает первые десять минут»: комната со столом, Дима садится и раскрывает учебник, таймер на столе крутится, кот рядом."""
    a, b = T0("s15"), T1("s15")
    P, A, o = study(t, tod="morning")
    dkx, ty = A["desk"]
    bk = (dkx - 40, ty - 4)
    tm = (dkx + 190, ty - 6)
    wind = ease_out(ramp(t, W(72) - .1, .35))
    o.append(PR.tomato_timer(tm[0], tm[1] - 80, .8, ring=.3 * bump(t, W(72), .05, .4), t=t, seed=150))
    o.append(open_book(bk[0], bk[1], 1.15, glow_=wind, seed=151))
    f = sit_dima(A, t, "focus", n=(bk[0] - 60, bk[1] - 50), f_=(bk[0] - 120, bk[1] - 40), k=.86)
    o.append(f["svg"])
    o.append(cat(dkx + 330, ty, .52, t, dict(look=(-.9, -.2), perk=1.0, smile=.8, tail=12 * math.sin(t * 3),
                                             paw=.6 * bump(t, W(70), .1, .5))))
    o.append(fx.sparks(tm[0], tm[1] - 150, t, W(72), dur=.8, k=.9, seed=15))
    layout.prop("учебник и таймер", (bk[0] - 140, ty - 260, tm[0] + 110, ty))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(72), 5)
    return view("".join(o), dkx - 40 + 20 * uu + dx, ty - 160 + dy, 1.1 + .05 * uu, 0, t=t)


def frame_s16(t):
    """«Учебник открыт уже неделю подряд»: Дима за столом читает, на стене календарь недели — галочки встают одна за другой."""
    a, b = T0("s16"), T1("s16")
    P, A, o = study(t)
    dkx, ty = A["desk"]
    ticks = [a + .1 + (WE(78) - a - .2) * q / 6 for q in range(7)]
    o.append(week_cal(dkx + 20, 640, t, ticks, seed=160))
    bk = (dkx - 40, ty - 4)
    o.append(open_book(bk[0], bk[1], 1.15, seed=161))
    f = sit_dima(A, t, "focus_smile", n=(bk[0] - 60, bk[1] - 50), f_=(bk[0] - 120, bk[1] - 40), k=.86, head_add=.03 * math.sin(t * 2))
    o.append(f["svg"])
    o.append(fx.sparks(dkx + 20, 640, t, ticks[-1], dur=.9, k=1.1, seed=16))
    layout.prop("календарь недели", (dkx - 240, 430, dkx + 280, 850))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dkx - 60 + 20 * uu, 940, 1.0 + .05 * uu, 0, t=t)


def frame_s17(t):
    """«а кот спит прямо на новых словах»: кот клубком на раскрытом учебнике, zzz; Дима улыбается и гладит его."""
    a, b = T0("s17"), T1("s17")
    P, A, o = study(t, tod="evening")
    o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .1))
    dkx, ty = A["desk"]
    o.append(PR.glow(dkx, ty - 200, 420, .45, "#ffd58a"))
    bk = (dkx + 40, ty - 4)
    o.append(open_book(bk[0], bk[1], 1.6, seed=170))
    o.append(CT.curl(bk[0] - 10, bk[1] - 30, .85, dict(breath=1.2, squint=.0), t))
    o.append(fx.zzz(bk[0] + 120, bk[1] - 260, t, W(81) - .1, k=1.0))
    f = sit_dima(A, t, "calm_smile", n=(bk[0] - 170 + 20 * math.sin(t * 4), bk[1] - 150), k=.86)
    o.append(f["svg"])
    layout.prop("кот спит на учебнике", (bk[0] - 180, bk[1] - 200, bk[0] + 200, bk[1] + 10))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dkx - 40 + 20 * uu, ty - 150, 1.12 + .06 * uu, 0, t=t)


def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно с первого кадра, Дима слева, кот прыгает к нему."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«сначала рассказываешь, а потом не начинаешь»: Дима за столом читает учебник, палец у губ, кот рядом машет лапой, СТАРТ в углу."""
    a, b = T0("s19"), T1("s19")
    P, A, o = study(t, tod="day")
    dkx, ty = A["desk"]
    bk = (dkx - 40, ty - 4)
    o.append(open_book(bk[0], bk[1], 1.15, glow_=.6, seed=190))
    f0 = probe(lambda: sit_dima(A, t, "focus_smile", k=.86))
    hx, hy = f0["head"]
    lips = (hx + 50, hy + 75)
    f = sit_dima(A, t, "focus_smile", n=(bk[0] - 60, bk[1] - 50), f_=lips, k=.86)
    o.append(f["svg"])
    o.append(zip_lips(lips[0] + 20, lips[1], 1.0, 1.0, seed=191))
    o.append(cat(dkx + 260, ty, .6, t, dict(look=(-.9, -.3), perk=1.0, smile=1.0, tail=14 * math.sin(t * 4),
                                            paw=.7 * bump(t, W(96), .1, .5))))
    o.append(fx.exclaim(dkx + 290, ty - 330, t, W(96), dur=1.0, k=.9))
    layout.prop("открытый учебник", (bk[0] - 140, bk[1] - 170, bk[0] + 140, bk[1] + 10))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dkx - 20 + 20 * uu, ty - 170, 1.05 + .05 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
