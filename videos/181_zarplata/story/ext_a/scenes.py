"""Рилс 181 «Зарплата в понедельник, ноль в пятницу»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: прихожая вечером (хук, кошелёк), комната со столом (зарплата, куча денег, телефон), кухня (траты, пятница,
копилка), спальня (вопрос кота), коридор (конверт, исследование). Чисел на экране нет: «ноль» — крестом, не цифрой."""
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
FLR = PL.FLOOR
SV = 1                        # вариант комнаты со столом
KV = 2                        # вариант кухни
RED = "#e2453a"
GOLD = "#f2c14e"
GREEN = "#7fbf6a"


# ───────────── помощники ─────────────
def dstand(x, t, expr="proud82", pose_="d82_rest", k=.84, lift=0.0, **kw):
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


def HIPY(k):
    return FLR - (people.LEG_LEN - 12) * k - 6


def probe(draw):
    nw, ns = len(layout.REG["world"]), len(layout.REG["screen"])
    f = draw()
    del layout.REG["world"][nw:], layout.REG["screen"][ns:]
    return f


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def dusk(u=1.0):
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .24 * u)


def coin(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(ellipse_pts(0, 0, 34, 34, 18), GOLD, shape(ellipse_pts(0, 0, 22, 22, 14), "#f7d77a", "", w=2.4, seed=seed + 2)
              + blob(ellipse_pts(-10, -12, 7, 5, 8), "#ffffff", .7), w=4, seed=seed + 1)
    return tf(o, x, y, k, rot)


def bill(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(lib.rect_pts(-80, -40, 80, 40), GREEN, shape(ellipse_pts(0, 0, 22, 22, 12), "#a8d996", "", w=2.4, seed=seed + 2)
              + line([(-64, -26), (-40, -26)], 3, "#4f8a44", seed=seed + 3) + line([(40, 26), (64, 26)], 3, "#4f8a44", seed=seed + 4), w=4, seed=seed + 1)
    return tf(o, x, y, k, rot)


def wallet(x, y, k=1.0, rot=0.0, cash=0.0, seed=0):
    """Раскрытый кошелёк (центр); cash 0…1 — купюры торчат из отделения."""
    o = ""
    if cash > 0:
        for q in range(3):
            o += bill(-40 + 40 * q, -60 - 30 * cash, .8, -12 + 12 * q, seed=seed + 20 + q)
    o += shape(lib.rrect(-130, -70, 130, 80, 18), "#8a5a3c", shape(lib.rrect(-120, -40, 120, 70, 12), "#a8774a", "", w=3, seed=seed + 2)
               + line([(0, -66), (0, 76)], 4, "#5e3a24", seed=seed + 3), w=5, seed=seed + 1)
    return tf(o, x, y, k, rot)


def bank_card(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(lib.rrect(-170, -105, 170, 105, 18), "#4f78b5", blob(lib.rect_pts(-170, -60, 170, -30), "#1d2448", .8)
              + shape(lib.rrect(-130, -10, -70, 34, 6), GOLD, "", w=2.6, seed=seed + 2)
              + "".join(blob(ellipse_pts(-120 + 40 * q, 70, 12, 6, 8), "#c8dcea", .9) for q in range(6)), w=5, seed=seed + 1)
    return tf(o, x, y, k, rot)


def box_parcel(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(lib.rect_pts(-110, -80, 110, 80), "#c99a62", blob(lib.rect_pts(-20, -80, 20, 80), "#e3c08a", .9)
              + line([(-110, -40), (110, -40)], 3, "#8a6038", seed=seed + 2), w=5, seed=seed + 1)
    return tf(o, x, y, k, rot)


def play_phone(x, y, k=1.0, rot=0.0):
    inner = shape([(-22, -30, 1), (30, 0, 1), (-22, 30, 1)], RED, "", w=3, seed=811)
    return mini_phone(x, y, k, rot, screen="#ffe0d0", inner=inner)


def envelope(x, y, k=1.0, rot=0.0, seal=0.0, fat=0.0, seed=0):
    """Запечатанный конверт (центр): клапан закрыт; seal 0…1 — красная печать шлёпается; fat — толще (денег больше)."""
    h = 120 + 30 * fat
    o = shape(lib.rect_pts(-180, -h, 180, h), "#f3e2c0", line([(-180, -h), (0, 10), (180, -h)], 4, seed=seed + 2)
              + line([(-180, h), (-40, 0)], 3, "#c8b08a", seed=seed + 3) + line([(180, h), (40, 0)], 3, "#c8b08a", seed=seed + 4),
              w=5, seed=seed + 1)
    if seal > 0:
        s_ = 1 + .5 * (1 - seal)
        o += tf(shape(ellipse_pts(0, 0, 46, 42, 16), "#c0392b", shape(ellipse_pts(0, 0, 26, 24, 12), "#e2453a", "", w=2.4, seed=seed + 6),
                      w=4, seed=seed + 5), 0, 10, s_)
    return tf(o, x, y, k, rot)


def piggy(x, y, k=1.0, rot=0.0, seed=0):
    """Розовая копилка (низ ножек в (x, y)), щель сверху."""
    o = shape(ellipse_pts(0, -130, 170, 120, 22), "#f4a9b8", blob(ellipse_pts(-60, -190, 50, 26, 12), "#ffffff", .5)
              + shape(lib.rrect(-40, -246, 40, -234, 6), "#7a3a4a", "", w=2, seed=seed + 2), w=5, seed=seed + 1)
    o += shape(ellipse_pts(172, -130, 34, 40, 14), "#f08ea2", blob(ellipse_pts(166, -142, 6, 8, 6), "#7a3a4a")
               + blob(ellipse_pts(180, -118, 6, 8, 6), "#7a3a4a"), w=4, seed=seed + 3)
    o += shape([(80, -230), (110, -290), (130, -220)], "#f08ea2", "", w=4, seed=seed + 4)
    o += shape(ellipse_pts(110, -160, 9, 11, 8), INK, "", w=2, seed=seed + 5)
    for q, lx in enumerate((-100, -40, 50, 110)):
        o += shape(lib.rrect(lx - 22, -40, lx + 22, 0, 8), "#f08ea2", "", w=4, seed=seed + 6 + q)
    return tf(o, x, y, k, rot)


def jar(x, y, k=1.0, fill=0.0, seed=0):
    """Стеклянная банка (дно в (x, y)), монеты внутри по fill."""
    o = shape(lib.rrect(-120, -300, 120, 0, 30), "#e8f4fb", "", w=5, seed=seed + 1)
    n = int(fill * 9)
    for q in range(n):
        o += coin(-60 + 60 * (q % 3), -40 - 50 * (q // 3), .9, 10 * q, seed=seed + 10 + q)
    o += shape(lib.rect_pts(-100, -340, 100, -300), "#bfc6d0", "", w=4, seed=seed + 2)
    o += blob(lib.rect_pts(-90, -280, -70, -40), "#ffffff", .6)
    return tf(o, x, y, k)


def flying_coin(t, t0, x0, y0, x1, y1, d=.5, seed=0):
    """Монета летит дугой из (x0, y0) в (x1, y1) после t0."""
    if t < t0:
        return ""
    u = min(1.0, (t - t0) / d)
    x = x0 + (x1 - x0) * u
    y = y0 + (y1 - y0) * u - 220 * math.sin(math.pi * u)
    return coin(x, y, 1.0 - .3 * u, 400 * u, seed=seed) if u < 1 else ""


def wallet_dima(x, t, expr, k, cash=0.0, shake_=0.0, flip=False, lift=0.0, up=False):
    """Дима держит кошелёк перед собой (ближняя рука), дальняя рука по умолчанию."""
    f0 = probe(lambda: dstand(x, t, expr, "d82_rest", k=k, flip=flip, lift=lift))
    hx, hy = f0["head"]
    q = k / .84
    s = -1 if flip else 1
    tgt = (hx + s * 210 * q + shake_ * 18 * math.sin(t * 40), hy + (230 if up else 300) * q)
    f = pose.reach(lambda arms: dstand(x, t, expr, "d82_rest", k=k, flip=flip, lift=lift, arms=arms), n=tgt)
    wx, wy = f["hold"]
    return f, wallet(wx + s * 20 * q, wy - 10 * q, (1.15 if up else .8) * q, (180 if up else 0) + s * 8 * math.sin(t * 40) * shake_, cash=cash)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Прихожая вечером: Дима трясёт пустой кошелёк вверх дном, из него вылетает только пылинка; кот у двери смотрит."""
    P = PL.hall(t, "evening", v=1)
    A = P["a"]
    o = [P["svg"], dusk()]
    o.append(cat(A["door"][0] + 30, FLR, .78, t, dict(look=(.8, -.5), perk=1.0, tilt=10 * math.sin(t * 5), smile=0.0)))
    u = ease_out(clamp((t + .3) / .5))
    x = 520 + 120 * u
    lift = 25 * bump(t, HIT, .05, .25)
    f, w = wallet_dima(x, t, "panic82", .92, shake_=1.0, lift=lift, up=True)
    o += [f["svg"], w]
    wx, wy = f["hold"]
    for q in range(3):                                         # пыль сыплется из пустого кошелька
        ph = ((t + .3) * 1.5 + q / 3) % 1
        o.append(blob(ellipse_pts(wx + 30 + 30 * q - 30, wy + 90 + 300 * ph, 14, 14, 8), "#8a909a", 1 - ph))
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 70, hy - 20, t, -1.0, dur=9.0, k=1.1))
    if mark:
        layout.prop("Дима с пустым кошельком", hero_box())
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима трясёт пустой кошелёк, кот смотрит."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 620, 600, .93, 0, dx=dx, dy=dy)


def frame_s21(t):
    """ПЕТЛЯ: кадр хука."""
    tt = t - T1("s21")
    return loop_view(hook_body(tt), t, T0("s21"), T1("s21"), HIT, 620, 600, .93)


# ───────────── боли ─────────────
def frame_s02(t):
    """«получил зарплату в понедельник»: утро, Дима радостно поднимает веер купюр, купюры выскакивают по одной, искры."""
    a, b = T0("s02"), T1("s02")
    P = PL.study(t, tod="morning", v=SV)
    o = [P["svg"], P["fg"]]
    f0 = probe(lambda: dstand(480, t, "laugh82", "d82_rest", k=.86))
    hx, hy = f0["head"]
    tgt = (hx + 200, hy + 150 + 20 * math.sin(t * 6))
    f = pose.reach(lambda arms: dstand(480, t, "laugh82", "d82_rest", k=.86, lift=20 * bump(t, W(2), .08, .3), arms=arms), n=tgt)
    o.append(f["svg"])
    px, py = f["hold"]
    for q in range(5):
        u = ramp(t, a + .05 + .1 * q, .15)
        if u > 0:
            o.append(bill(px + 10, py - 60, .9 * u, -50 + 25 * q, seed=200 + q))
    o.append(fx.sparks(px, py - 120, t, W(2), dur=1.0, k=1.1, seed=2))
    layout.prop("веер купюр", (px - 140, py - 200, px + 160, py + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + dx0(t), 720, 1.05 + .05 * u, 0, t=t)


def dx0(t):
    return 0.0


def frame_s03(t):
    """«а к пятнице на карте ноль»: вставка — карта крупно, на «ноль» красный крест; Дима рядом хватается за голову (по пояс)."""
    a, b = T0("s03"), T1("s03")
    o = [PL.wall("#e9d8c4", "#b88a62", seed=303), rect(-1400, -1400, 2600, 2900, "#1d2448", .1)]
    o.append(PL.picture(860, 420, 2, seed=31))
    o.append(bank_card(700, 760, 1.6, -6 + 3 * math.sin(t * 3), seed=30))
    o.append(fx.strike(t, W(10), 470, 600, 930, 930, w=22, seed=3))
    o.append(fx.strike(t, W(10) + .1, 930, 600, 470, 930, w=22, seed=4))
    f0 = probe(lambda: dstand(250, t, "panic82", "d82_rest", k=1.05))
    hx, hy = f0["head"]
    f = pose.reach(lambda arms: dstand(250, t, "panic82" if t > W(9) else "surprise", "d82_rest", k=1.05, arms=arms),
                   f=(hx - 60, hy - 60), n=(hx + 60, hy - 90))
    o.append(f["svg"])
    o.append(fx.exclaim(hx + 160, hy - 160, t, W(10), dur=1.0, k=1.1))
    layout.prop("карта", (420, 560, 980, 960))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(10), 10)
    return view("".join(o), 560 + dx, 780 + dy, 1.0 + .08 * u, 0, t=t)


def frame_s04(t):
    """«Кофе, доставка, подписка, ещё доставка»: кухня, Дима с кошельком; на каждое слово монета вылетает, рядом выскакивает трата."""
    a, b = T0("s04"), T1("s04")
    P = PL.kitchen(t, tod="day", v=KV)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    tx, ty = A["table"][0], A["table_top"]
    f, w = wallet_dima(tx - 330, t, "puzzled82", .86)
    o += [f["svg"], w]
    wx, wy = f["hold"]
    items = [(W(11), lambda: PR.coffee_mug(tx - 120, ty, 1.0, col="white", fill=1.0, steam=1.0, t=t)),
             (W(12), lambda: box_parcel(tx + 60, ty - 80, .8, -4, seed=410)),
             (W(13), lambda: play_phone(tx + 220, ty - 130, .9, 8)),
             (W(15), lambda: box_parcel(tx + 60, ty - 230, .7, 6, seed=420))]
    for q, (tw, fn) in enumerate(items):
        if t >= tw:
            o.append(fx.spring_in(fn(), 0, 0, t, tw))
        o.append(flying_coin(t, tw, wx + 20, wy - 40, wx + 300 + 60 * q, wy - 500, seed=430 + q))
    layout.prop("траты на столе", (tx - 200, ty - 330, tx + 320, ty + 10))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(15), 6)
    return view("".join(o), tx - 60 + dx, 930 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s06(t):
    """«и непонятно, куда всё делось»: прихожая, Дима разводит руками, в руке пустой кошелёк; вопросы над головой."""
    a, b = T0("s06"), T1("s06")
    P = PL.hall(t, "evening", v=1)
    o = [P["svg"], dusk(.6)]
    sh = ease_out(ramp(t, W(17), .3))
    stp = ease_io(ramp(t, a, 1.3))                            # шаг вперёд к зрителю перед «куда»
    f = dstand(450 + 90 * stp, t, "puzzled82" if sh > .5 else "upset", "d82_shrug" if sh > .5 else "d82_rest", k=1.0)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.question(hx - 150, hy - 200, t, W(17), dur=2.0, k=1.1))
    o.append(fx.question(hx + 190, hy - 230, t, W(19), dur=1.6, k=1.0))
    wx, wy = f.get("hold", (hx + 230, hy + 420))
    o.append(wallet(wx + 30, wy - 20, .9, 10 * math.sin(t * 4), seed=60))
    layout.prop("пустой кошелёк", (wx - 100, wy - 100, wx + 160, wy + 60))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(20), 7)
    return view("".join(o), 560 + dx, hy + 380 + dy, 1.12 + .06 * u, 0, t=t)


# ───────────── вопрос кота и механизм ─────────────
def frame_s07(t):
    """«Знаешь, почему…»: вечер, кот на кровати поднимает лапу, «?», Дима сидит рядом и поворачивается к коту."""
    a, b = T0("s07"), T1("s07")
    P = PL.bedroom(t, tod="evening", v=0)
    A = P["a"]
    o = [P["svg"], dusk()]
    cxp, cyp = A["pillow"][0] + 380, A["mattress"] - 18
    st = dict(look=(-.9, -.3), perk=1.0, smile=.6, tail=14 * math.sin(t * 4))
    if t > W(21):
        st.update(pose.paw(cxp, cyp, .72, (cxp - 40, cyp - 420)))
    o.append(cat(cxp, cyp, .72, t, st))
    o.append(fx.question(cxp + 20, cyp - 470, t, W(22), dur=2.0, k=1.2))
    k = .78
    hip = A["mattress"] + 10
    f = people.dima82(cxp - 380, hip, k, "puzzled82", "d82_rest", t=t, feet=people.sit_kw(cxp - 380, hip, k)["feet"],
                      head_add=.05 * math.sin(t * 3))
    o.append(f["svg"])
    layout.prop("кот с вопросом", (cxp - 160, cyp - 560, cxp + 240, cyp + 10))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(22), 6)
    return view("".join(o), cxp - 160 + dx, 1000 + dy, 1.1 + .06 * uu, 0, t=t)


def frame_s08(t):
    """«деньги на одной карте утекают незаметно»: Дима держит большую карту, снизу из неё капают монеты одна за другой."""
    a, b = T0("s08"), T1("s08")
    P = PL.study(t, tod="day", v=SV)
    o = [P["svg"], P["fg"]]
    f0 = probe(lambda: dstand(400, t, "calm82", "d82_rest", k=.88))
    hx, hy = f0["head"]
    f = pose.reach(lambda arms: dstand(400, t, "calm82", "d82_rest", k=.88, arms=arms), n=(hx + 230, hy + 230))
    o.append(f["svg"])
    cx, cy = f["hold"][0] + 120, f["hold"][1] - 20
    o.append(bank_card(cx, cy, 1.0, -8, seed=80))
    for q in range(4):
        ph = ((t - a) * 1.6 + q / 4) % 1
        o.append(coin(cx + 60 - 30 * q, cy + 110 + 520 * ph * ph, .8, 200 * ph, seed=81 + q))
    o.append(fx.sweat(cx + 160, cy - 80, t, W(27), dur=1.0, k=.9))
    layout.prop("карта с монетами", (cx - 180, cy - 120, cx + 180, cy + 640))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 580 + 20 * uu, 900, 1.02 + .05 * uu, 0, t=t)


def money_pile(x, y, k=1.0, seed=0):
    """Куча монет и купюр на столе (низ в (x, y))."""
    o = []
    for q in range(16):
        r = q // 5
        o.append(coin(x - 160 + 80 * (q % 5) + 40 * r, y - 30 - 50 * r, k, 17 * q, seed=seed + q))
    for q in range(5):
        o.append(bill(x - 120 + 70 * q, y - 150 - 25 * (q % 2), .8 * k, -20 + 10 * q, seed=seed + 40 + q))
    return "".join(o)


def frame_s09(t):
    """«Когда все деньги в одной куче»: на столе большая куча денег вырастает, Дима стоит рядом и смотрит на неё."""
    a, b = T0("s09"), T1("s09")
    P = PL.study(t, tod="day", v=SV, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dkx, ty = A["desk"]
    gu = .7 + .3 * ease_out(ramp(t, a, W(34) - a))
    o.append(tf(money_pile(0, 0, 1.0, seed=90), dkx + 60, ty, gu))
    f = dstand(dkx - 320, t, "wow82", "x82_point", k=.86)
    o.append(f["svg"])
    o.append(fx.sparks(dkx + 60, ty - 200, t, W(34), dur=.8, k=1.0, seed=9))
    layout.prop("куча денег", (dkx - 160, ty - 230, dkx + 300, ty))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(34), 6)
    return view("".join(o), dkx - 100 + dx, 950 + dy, 1.0 + .06 * uu, 0, t=t)


def frame_s10(t):
    """«каждая трата кажется маленькой»: Дима за столом берёт из кучи одну монету двумя пальцами, разглядывает — крошечная."""
    a, b = T0("s10"), T1("s10")
    P = PL.study(t, tod="day", v=SV, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dkx, ty = A["desk"]
    o.append(tf(money_pile(0, 0, 1.0, seed=90), dkx + 60, ty, 1.0))
    u = ease_io(ramp(t, a + .1, .6))
    tgt = (dkx - 40 - 120 * u, ty - 60 - 260 * u)
    f = pose.reach(lambda arms: dstand(dkx - 360, t, "squint82", "d82_rest", k=.92, arms=arms), n=tgt)
    o.append(f["svg"])
    px, py = f["hold"]
    o.append(coin(px + 20, py - 20, .45, 0, seed=101))
    o.append(fx.question(px + 40, py - 140, t, W(38), dur=1.2, k=.8))
    layout.prop("куча денег", (dkx - 160, ty - 230, dkx + 300, ty))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dkx - 180 + 30 * uu, ty - 250, 1.25 + .08 * uu, 0, t=t)


# ───────────── исследование ─────────────
def hard_hat(f, k):
    """Рабочая каска на голове Димы."""
    hx, hy = f["head"]
    q = k / .84
    return shape([(hx - 110 * q, hy - 60 * q), (hx - 100 * q, hy - 150 * q), (hx, hy - 200 * q), (hx + 100 * q, hy - 150 * q),
                  (hx + 115 * q, hy - 60 * q)], GOLD, line([(hx, hy - 200 * q), (hx, hy - 70 * q)], 4, "#c8962a", seed=113), w=5, seed=112) \
        + shape(lib.rrect(hx - 140 * q, hy - 75 * q, hx + 150 * q, hy - 50 * q, 10), "#e0aa36", "", w=4, seed=114)


def frame_s11(t):
    """«В Индии рабочим часть зарплаты выдавали»: коридор, Дима в рабочей каске ловит влетающий конверт."""
    a, b = T0("s11"), T1("s11")
    P = PL.corridor(t, tod="day", v=1, number="")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    x = A["door"][0] - 330
    f0 = probe(lambda: dstand(x, t, "wow82", "d82_rest", k=.88))
    hx, hy = f0["head"]
    catch = (hx + 200, hy + 220)
    f = pose.reach(lambda arms: dstand(x, t, "wow82", "d82_rest", k=.88, arms=arms), n=catch)
    o.append(f["svg"])
    o.append(hard_hat(f, .88))
    px, py = f["hold"]
    o.append(fx.card_in(envelope(0, 0, .7, -8, seed=110), t, a + .05, px + 60, py - 40, side="right"))
    layout.prop("конверт", (px - 80, py - 140, px + 200, py + 60))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), x + 220 + 30 * uu, 930, 1.0 + .05 * uu, 0, t=t)


def frame_s12(t):
    """«в отдельном запечатанном конверте»: вставка — конверт крупно в руках Димы, на «запечатанном» шлёпается красная печать."""
    a, b = T0("s12"), T1("s12")
    o = [PL.wall("#dfe9e0", "#c9c4b8", stripes=False, seed=312)]
    seal = ease_out(ramp(t, W(47), .2))
    o.append(envelope(560, 820, 1.7, -4 + 2 * math.sin(t * 2), seal=seal, seed=120))
    f0 = probe(lambda: dstand(160, t, "focus", "d82_rest", k=1.1))
    hx, hy = f0["head"]
    f = pose.reach(lambda arms: dstand(160, t, "focus" if t < W(47) else "proud82", "d82_rest", k=1.1, arms=arms), n=(300, 900))
    o.append(f["svg"])
    o.append(fx.sparks(560, 830, t, W(47), dur=.8, k=1.2, seed=12))
    layout.prop("конверт", (250, 590, 870, 1060))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(47), 9)
    return view("".join(o), 520 + dx, 900 + dy, 1.0 + .06 * uu, 0, t=t)


def frame_s13(t):
    """«Деньги из конверта они тратили реже»: прихожая, Дима кладёт конверт на полку и уходит мимо, конверт остаётся."""
    a, b = T0("s13"), T1("s13")
    P = PL.hall(t, "day", v=0)
    o = [P["svg"]]
    shx, shy = 960, 1000
    put = a + .7
    u = ease_io(ramp(t, a, put - a))
    ex, ey = shx - 220 + 220 * u, shy - 140 + 80 * u
    o.append(envelope(ex, ey - 40, .5, -6 * (1 - u), seal=1.0, seed=130))
    if t < put + .3:
        f = pose.reach(lambda arms: dstand(shx - 470, t, "calm82", "d82_rest", k=.86, arms=arms), n=(ex - 60, ey - 30))
    else:
        w = ramp(t, put + .3, b - put)
        f = people.dima82_walk(shx - 470 - 280 * w, HIPY(.86), .86, (t * 1.8) % 1, t=t, expr="proud82", mug=False, flip=True)
    o.append(f["svg"])
    o.append(fx.sparks(shx, shy - 120, t, W(54), dur=.8, k=.8, seed=13))
    layout.prop("конверт на полке", (shx - 120, shy - 160, shx + 120, shy))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), shx - 330 - 40 * uu, 950, 1.0 + .05 * uu, 0, t=t)


def frame_s14(t):
    """«и в итоге откладывали больше»: стол, стопка конвертов растёт, Дима рядом с довольным видом, искры на «больше»."""
    a, b = T0("s14"), T1("s14")
    P = PL.study(t, tod="evening", v=SV, laptop=False)
    A = P["a"]
    o = [P["svg"], dusk(.4)]
    dkx, ty = A["desk"]
    n = 1 + int(4 * ramp(t, a, W(59) - a + .05))
    for q in range(n):
        o.append(envelope(dkx + 60, ty - 30 - 46 * q, .55, (-4, 3, -2, 5, -3)[q], seal=1.0, seed=140 + 3 * q))
    f = dstand(dkx - 330, t, "proud82", "x82_show", k=.86)
    o.append(f["svg"])
    o.append(fx.sparks(dkx + 60, ty - 300, t, W(59), dur=1.0, k=1.1, seed=14))
    layout.prop("стопка конвертов", (dkx - 50, ty - 300, dkx + 170, ty))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(59), 6)
    return view("".join(o), dkx - 120 + dx, 950 + dy, 1.0 + .06 * uu, 0, t=t)


# ───────────── решение ─────────────
def frame_s15(t):
    """«Поэтому теперь в день зарплаты»: Дима за столом берёт телефон, лампочка-идея; кот на столе."""
    a, b = T0("s15"), T1("s15")
    P = PL.study(t, tod="morning", v=SV)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dkx, ty = A["desk"]
    cx_, cy_ = A["chair"]
    o.append(chair(cx_, cy_, 1.0))
    lift = ease_out(ramp(t, W(61), .4))
    ph = (dkx - 60 * (1 if cx_ < dkx else -1) * lift, ty - 30 - 160 * lift)
    hip = cy_ - 10
    f = pose.reach(lambda arms: people.dima82(cx_, hip, .78, "proud82", "sit_desk", t=t, feet=people.sit_kw(cx_, hip, .78)["feet"], arms=arms),
                   n=ph)
    o.append(f["svg"])
    px, py = f["hold"]
    o.append(mini_phone(px, py - 40, .7, rot=-10, screen="#9fd0ff"))
    hx, hy = f["head"]
    o.append(fx.idea(hx + 30, hy - 200, t, W(61), dur=1.6, k=1.0))
    o.append(cat(dkx + (200 if cx_ < dkx else -200), ty, .5, t, dict(look=(-.9 if cx_ < dkx else .9, -.2), smile=.8, perk=1.0, tail=12 * math.sin(t * 3))))
    layout.prop("телефон", (px - 80, py - 160, px + 80, py + 60))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), (cx_ + dkx) / 2 + 20 * uu, ty - 120, 1.12 + .05 * uu, 0, t=t)


def frame_s16(t):
    """«сразу переводит часть на отдельный счёт «Не трогать»»: вставка — телефон крупно в руке, монеты из него летят в банку
    с надписью «НЕ ТРОГАТЬ» (надпись появляется на «Не трогать»)."""
    a, b = T0("s16"), T1("s16")
    o = [rect(-1400, -1400, 2600, 2900, "#cfe3d4")]
    for j in range(10):
        o.append(line([(-1400, 300 + 180 * j), (2600, 290 + 180 * j)], 3, "#b9d3c0", taper=0, wmin=1, seed=1600 + j, op=.6))
    o.append(mini_phone(330, 820, 2.6, rot=-6, screen="#9fd0ff",
                        inner=shape(lib.rrect(-44, -60, 44, -4, 8), "#4f78b5", "", w=2, seed=161) + shape(lib.rrect(-44, 8, 44, 64, 8), GOLD, "", w=2, seed=162)))
    o.append(shape(lib.band([(-200, 1500), (230, 1060)], 150, 110), "#d9a441", "", w=5, seed=163))
    o.append(shape(ellipse_pts(250, 1040, 80, 70, 14), "#ecc4a2", "", w=5, seed=164))
    tr = W(67)
    o.append(jar(800, 1220, 1.4, fill=ramp(t, tr, b - tr - .3), seed=170))
    for q in range(5):
        o.append(flying_coin(t, tr + .25 * q, 380, 700, 800, 860, d=.45, seed=180 + q))
    if t >= W(72):
        o.append(fx.spring_in(text("НЕ ТРОГАТЬ", 0, 0, 74, fill="#ffffff", stroke="#111", sw=10), 800, 1060, t, W(72)))
        layout.add("text", (590, 1000, 1010, 1080), "НЕ ТРОГАТЬ")
    layout.prop("банка", (630, 690, 970, 1230), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 940, 1.0 + .05 * uu, 0, t=t)


def kitchen_fri(t):
    P = PL.kitchen(t, tod="morning", v=KV)
    return P, P["a"], [P["svg"], P["fg"]]


def frame_s17(t):
    """«В пятницу на карте ещё есть деньги»: кухня, Дима с кошельком, на «деньги» из него выглядывают купюры, искры."""
    a, b = T0("s17"), T1("s17")
    P, A, o = kitchen_fri(t)
    tx, ty = A["table"][0], A["table_top"]
    o.append(piggy(tx + 120, ty, .5, seed=171))
    cash = ease_out(ramp(t, W(80) - .3, .4))
    stp = ease_io(ramp(t, a, 1.3))                            # подходит к столу
    f, w = wallet_dima(tx - 390 + 70 * stp, t, "laugh82" if cash > .5 else "calm82", .88, cash=cash)
    o += [f["svg"], w]
    wx, wy = f["hold"]
    o.append(fx.sparks(wx + 30, wy - 120, t, W(80), dur=1.0, k=1.0, seed=17))
    layout.prop("кошелёк с деньгами", (wx - 130, wy - 200, wx + 170, wy + 80))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(80), 6)
    return view("".join(o), tx - 100 + dx, 930 + dy, 1.0 + .05 * uu, 0, t=t)


def frame_s18(t):
    """«а кот сидит на копилке»: ближе — кот запрыгивает на розовую копилку на столе и садится, Дима рядом смеётся."""
    a, b = T0("s18"), T1("s18")
    P, A, o = kitchen_fri(t)
    tx, ty = A["table"][0], A["table_top"]
    px_ = tx + 120
    o.append(piggy(px_, ty, .6, seed=171))
    land = W(84)
    j = ease_io(ramp(t, a, land - a))
    top = ty - 150
    o.append(cat(px_ + 260 * (1 - j), top + (ty - top) * (1 - j) - 160 * math.sin(math.pi * j), .55, t,
                 dict(legs=1.0 if 0 < j < 1 else 0.0, look=(-.7, -.2), smile=1.0 if j >= 1 else .5, perk=1.0, tail=14 * math.sin(t * 4))))
    f = dstand(tx - 300, t, "laugh82", "d82_rest", k=.88)
    o.append(f["svg"])
    o.append(fx.heart(px_, top - 330, t, land + .1, dur=1.2, k=1.0))
    layout.prop("кот на копилке", (px_ - 110, top - 220, px_ + 130, ty))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, land, 7)
    return view("".join(o), tx - 60 + 20 * uu + dx, ty - 260 + dy, 1.15 + .015 * uu, 0, t=t)


def frame_s19(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно с первого кадра, Дима показывает, кот прыгает к нему."""
    return cta_code(t, T0("s19"), T1("s19"))


def frame_s20(t):
    """«зарплата исчезает за неделю»: кухня, Дима бросает монету в копилку, кот сидит рядом на столе."""
    a, b = T0("s20"), T1("s20")
    P, A, o = kitchen_fri(t)
    tx, ty = A["table"][0], A["table_top"]
    px_ = tx + 60
    o.append(piggy(px_, ty, .55, seed=171))
    slot = (px_, ty - .55 * 240)
    f = pose.reach(lambda arms: dstand(tx - 300, t, "proud82", "d82_rest", k=.88, arms=arms), n=(slot[0] - 40, slot[1] - 120))
    o.append(f["svg"])
    drop = a + .5
    cy = slot[1] - 110 + 100 * ease_in(ramp(t, drop, .3)) if "ease_in" in globals() else slot[1] - 110 + 100 * ramp(t, drop, .3)
    if t < drop + .3:
        o.append(coin(slot[0], cy, .6, 90, seed=201))
    o.append(fx.sparks(slot[0], slot[1] - 40, t, drop + .3, dur=.8, k=.8, seed=20))
    o.append(cat(px_ + 230, ty, .5, t, dict(look=(-.8, -.3), smile=1.0, tail=14 * math.sin(t * 4))))
    layout.prop("копилка", (px_ - 110, ty - 170, px_ + 130, ty))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), tx - 60 + 20 * uu, 930, 1.0 + .05 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
