"""Рилс 180 «Полгода до одного звонка»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: спальня вечером (хук, кот), кухня утром (мысль «точно позвоню», звонок), прихожая, комната со столом,
коридор офиса (исследование: прививка). Числа на экране — только из речи: «9» (девять)."""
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
BV = 3                        # вариант спальни
KV = 1                        # вариант кухни
SV = 2                        # вариант комнаты со столом
RED = "#e2453a"


# ───────────── помощники ─────────────
def dstand(x, t, expr="proud82", pose_="d82_rest", k=.84, lift=0.0, **kw):
    """Дима стоя на полу мест кита (FLOOR 1500), lift — подскок."""
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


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


def dusk(u=1.0):
    """Вечер: комната темнее, лампа тёплая."""
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .26 * u)


def cheek_dima(x, t, expr="upset", k=.84, flip=False, phone=True, lift=0.0, scr=0.0, hold_n=None):
    """Дима держится ладонью за щёку (ближняя рука к щеке), в дальней руке телефон экраном к нему."""
    f0 = probe(lambda: dstand(x, t, expr, "d82_rest", k=k, flip=flip, lift=lift))
    hx, hy = f0["head"]
    s = -1 if flip else 1
    q = k / .84
    jaw = (hx - s * 20 * q, hy + 95 * q) if hold_n is None else hold_n
    ph = (hx + s * 120 * q, hy + 260 * q) if phone else None
    f = pose.reach(lambda arms: dstand(x, t, expr, "d82_rest", k=k, flip=flip, lift=lift, arms=arms), f=jaw, n=ph)
    o = f["svg"]
    if phone:
        px, py = f["hold"]
        o += mini_phone(px + s * 10 * q, py - 40 * q, .9 * q, rot=-12 * s, screen="#9fd0ff" if scr > 0 else "#2f3a55",
                        inner=phone_call_icon(scr))
    return f, o


def phone_call_icon(u):
    """Экран телефона: зелёная трубка (кнопка вызова), без надписей."""
    if u <= 0:
        return ""
    return (shape(ellipse_pts(0, 40, 44, 44, 16), "#5fbf6a", "", w=3, seed=771)
            + shape([(-22, 30), (-14, 22), (-4, 32), (-10, 40), (2, 52), (10, 46), (20, 56), (12, 64), (-6, 58), (-20, 44)], "#ffffff", "",
                    w=2.4, seed=772))


def bolts(x, y, t, k=1.0, u=1.0, seed=0):
    """Молнии боли вокруг точки: красные зигзаги дёргаются."""
    if u <= .02:
        return ""
    o = []
    for i, ang in enumerate((-60, -20, 25, 65)):
        a = math.radians(ang + 8 * math.sin(t * 23 + i))
        r0, r1 = 70 * k, (150 + 25 * math.sin(t * 17 + i * 2)) * k * u
        pts = []
        for q in range(4):
            r = r0 + (r1 - r0) * q / 3
            side = (12 * k) * (1 if q % 2 else -1)
            pts.append((x + math.cos(a) * r - math.sin(a) * side, y + math.sin(a) * r + math.cos(a) * side))
        o.append(line(pts, 9 * k, RED, taper=.2, seed=seed + i))
    return "".join(o)


def tooth(x, y, s=1.0, pulse=0.0, sad=True, seed=0):
    """Большой коренной зуб (центр коронки (x, y)), розовый от боли по pulse, грустное лицо."""
    k = s * (1 + .06 * pulse)
    pts = [(-120, -110), (-60, -150), (0, -120), (60, -150), (120, -110), (130, -10), (100, 60), (90, 210), (55, 230), (30, 120),
           (0, 90), (-30, 120), (-55, 230), (-90, 210), (-100, 60), (-130, -10)]
    pts = [(x + px * k, y + py * k) for px, py in pts]
    col = lib.mix("#ffffff", "#ffc2c2", min(1.0, .3 + .7 * pulse)) if hasattr(lib, "mix") else ("#ffd6d6" if pulse > .3 else "#ffffff")
    inner = blob(ellipse_pts(x - 50 * k, y - 70 * k, 30 * k, 18 * k, 10), "#ffffff", .8)
    face = (shape(ellipse_pts(x - 40 * k, y - 20 * k, 9 * k, 12 * k, 8), INK, "", w=2, seed=seed + 3)
            + shape(ellipse_pts(x + 40 * k, y - 20 * k, 9 * k, 12 * k, 8), INK, "", w=2, seed=seed + 4))
    face += line([(x - 30 * k, y + 40 * k), (x, y + 25 * k), (x + 30 * k, y + 40 * k)] if sad else
                 [(x - 30 * k, y + 25 * k), (x, y + 40 * k), (x + 30 * k, y + 25 * k)], 5 * k, seed=seed + 5)
    return shape(pts, col, inner, w=6, seed=seed + 1) + face


def sticky_big(x, y, w, rot, lines_, us, size=86, seed=0):
    """Большой жёлтый стикер (центр (x, y)): строки печатными буквами, us — проявление каждой строки."""
    h = w
    o = [blob(lib.rect_pts(-w / 2 + 14, -h / 2 + 18, w / 2 + 14, h / 2 + 18), "#000000", .18)]
    o.append(shape(lib.rect_pts(-w / 2, -h / 2, w / 2, h / 2), "#ffe46b",
                   blob(lib.rect_pts(-w / 2, -h / 2, w / 2, -h / 2 + 50), "#f6d34a"), w=5, seed=seed + 1))
    n = len(lines_)
    for j, (ln, u) in enumerate(zip(lines_, us)):
        if u <= 0:
            continue
        yy = -h / 2 + 140 + j * (h - 200) / max(1, n - 1) if n > 1 else 20
        o.append(plain(ln, -w / 2 + 50, yy + 30, size * (1 + .15 * (1 - u)), fill="#1d2448", op=min(1.0, u * 1.5)))
    return tf("".join(o), x, y, 1.0, rot)


def syringe(x, y, k=1.0, rot=0.0, push=0.0, seed=0):
    """Шприц (центр корпуса), игла вправо; push 0…1 — поршень вдавлен."""
    o = shape(lib.rrect(-150, -40, 150, 40, 14), "#dff1ff", blob(lib.rect_pts(-140, -30, 40 - 120 * push, 30), "#8fd0ff", .8)
              + "".join(line([(-90 + 40 * q, -40), (-90 + 40 * q, -14)], 3, seed=seed + q) for q in range(5)), w=5, seed=seed + 10)
    o += shape(lib.rect_pts(150, -14, 190, 14), "#bfc6d0", "", w=4, seed=seed + 11)
    o += line([(190, 0), (300, 0)], 5, "#7a8494", taper=.8, seed=seed + 12)
    px = -150 - 110 * (1 - push)
    o += shape(lib.rect_pts(px, -12, -150 + 30, 12), "#bfc6d0", "", w=4, seed=seed + 13)
    o += shape(lib.rrect(px - 20, -60, px + 6, 60, 8), "#7a8494", "", w=4, seed=seed + 14)
    o += shape(lib.rect_pts(-170, -70, -150, 70), "#bfc6d0", "", w=4, seed=seed + 15)
    return tf(o, x, y, k, rot)


def plaster(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(lib.rrect(-110, -36, 110, 36, 30), "#f2c9a0", shape(lib.rrect(-40, -26, 40, 26, 8), "#fbe6cf", "", w=2.4, seed=seed + 2)
              + "".join(blob(ellipse_pts(-80 + 160 * (q % 2), -14 + 28 * (q // 2), 4, 4, 6), "#c99a70") for q in range(4)), w=4, seed=seed + 1)
    return tf(o, x, y, k, rot)


def blank_clock(x, y, r, t, wob=0.0, seed=0):
    """Часы без стрелок (когда — не назначено)."""
    o = shape(ellipse_pts(x, y, r + 14, r + 14, 26), "#4f78b5", shape(ellipse_pts(x, y, r, r, 26), "#f7f1e3", "", w=3, seed=seed + 2),
              w=5, seed=seed + 1)
    for q in range(12):
        a = q * math.pi / 6
        o += line([(x + math.cos(a) * r * .82, y + math.sin(a) * r * .82), (x + math.cos(a) * r * .94, y + math.sin(a) * r * .94)],
                  4, seed=seed + 10 + q)
    return tf(o, 0, 0, 1.0, wob)


def clock9(x, y, r, t, flash=0.0, seed=0):
    """Часы ровно на девяти (часовая влево, минутная вверх)."""
    o = PR.glow(x, y, r * 2.2, .55 * flash, "#ffe9a8")
    o += shape(ellipse_pts(x, y, r + 14, r + 14, 26), "#4f78b5", shape(ellipse_pts(x, y, r, r, 26), "#f7f1e3", "", w=3, seed=seed + 2),
               w=5, seed=seed + 1)
    o += line([(x, y), (x - r * .55, y)], 9, seed=seed + 3) + line([(x, y), (x, y - r * .8)], 6, seed=seed + 4)
    o += shape(ellipse_pts(x, y, 9, 9, 8), INK, "", w=2, seed=seed + 5)
    return o


def call_waves(x, y, t, t0, k=1.0, side=1):
    """Дуги гудков от телефона: расходятся волнами после t0."""
    if t < t0:
        return ""
    o = []
    for q in range(3):
        ph = ((t - t0) * 1.4 + q / 3) % 1
        r = (40 + 120 * ph) * k
        a0, a1 = -50, 50
        pts = [(x + side * math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r) for a in range(a0, a1 + 1, 20)]
        o.append(line(pts, 7 * k, "#4f78b5", taper=.3, seed=900 + q, op=1 - ph))
    return "".join(o)


def bedroom(t, tod="evening"):
    return PL.bedroom(t, tod=tod, v=BV)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер, спальня: Дима держится за щёку (молнии боли), в другой руке телефон, качается от боли; кот на кровати смотрит."""
    P = bedroom(t, "evening")
    A = P["a"]
    o = [P["svg"], dusk()]
    o.append(PR.glow(A["stand"][0] - 50, A["stand"][1] - 60, 380, .5, "#ffd58a"))
    o.append(cat(A["pillow"][0] + 90, A["mattress"] - 18, .78, t, dict(look=(.8, -.5), perk=1.0, smile=.0, tilt=8 * math.sin(t * 5))))
    u = ease_out(clamp((t + .3) / .5))                          # уже входит в кадр 0
    x = 560 + 150 * u + 8 * math.sin(t * 9)
    lift = 30 * bump(t, HIT, .05, .25)
    f, svg = cheek_dima(x, t, "upset", k=.92, lift=lift, scr=1.0)
    o.append(svg)
    hx, hy = f["head"]
    o.append(bolts(hx + 70, hy + 70, t, 1.25, .6 + .4 * bump(t, HIT, .05, .4), seed=10))
    if mark:
        layout.prop("Дима с больным зубом и телефоном", hero_box())
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима держится за щёку, зуб ноет, в руке телефон; кот на кровати смотрит."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 640, 610, .95, 0, dx=dx, dy=dy)


def frame_s19(t):
    """ПЕТЛЯ: кадр хука."""
    tt = t - T1("s19")
    return loop_view(hook_body(tt), t, T0("s19"), T1("s19"), HIT, 640, 610, .95)


# ───────────── боли ─────────────
def frame_s02(t):
    """«полгода собирается записаться к зубному»: Дима у настенного календаря, листы срываются один за другим, он чешет затылок."""
    a, b = T0("s02"), T1("s02")
    P = PL.hall(t, "evening", v=1)
    o = [P["svg"], dusk(.6)]
    cx, cy = 760, 860
    flips = [a + .1 + (W(5) - a) * q / 5 for q in range(6)]
    n = sum(1 for q in flips if t >= q)
    o.append(PR.calendar(cx, cy, 360, 420, t=t, seed=40 + n))
    for q in flips:                                              # сорванный лист летит вниз
        if q <= t < q + .6:
            u = (t - q) / .6
            o.append(tf(shape(lib.rect_pts(-150, -170, 150, 170), "#f7f1e3", line([(-110, -120), (110, -120)], 4, RED, seed=7), w=4, seed=8),
                        cx + 260 * u, cy + 520 * u * u, .7 - .3 * u, 40 * u))
    f0 = probe(lambda: dstand(380, t, "puzzled82", "d82_rest", k=.86))
    hx, hy = f0["head"]
    f = pose.reach(lambda arms: dstand(380, t, "puzzled82", "d82_rest", k=.86, arms=arms),
                   n=(hx - 70 + 15 * math.sin(t * 14), hy - 60))
    o.append(f["svg"])
    o.append(fx.sweat(hx - 80, hy - 30, t, a + .2, dur=1.6, k=1.0))
    layout.prop("календарь", (cx - 190, cy - 230, cx + 190, cy + 230))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(5), 7)
    return view("".join(o), 500 + 30 * u + dx, 730 + dy, 1.08 + .05 * u, 0, t=t)


def frame_s03(t):
    """«а зуб ноет каждый вечер»: вставка — огромный зуб пульсирует, молнии боли; Дима рядом держится за щёку (по пояс)."""
    a, b = T0("s03"), T1("s03")
    o = [PL.wall("#3d3a63", "#5b4a5a", seed=303), rect(-1400, -1400, 2600, 2900, "#1d2448", .25)]
    o.append(PL.sky_window(260, 760, 300, 380, "night", t, curt=.6, curt_col="#8a5aa0", seed=31))
    o.append(PR.glow(620, 900, 600, .35, "#ffb0b0"))
    beats = [W(8), W(9), W(10)]
    pulse = max(bump(t, q, .05, .3) for q in beats)
    o.append(tooth(700, 820, 1.55, pulse, seed=40))
    o.append(bolts(700, 820, t, 2.0, .7 + .3 * pulse, seed=50))
    f, svg = cheek_dima(260, t, "upset", k=1.05, phone=False)
    o.append(svg)
    layout.prop("зуб", (700 - 220, 820 - 260, 700 + 220, 820 + 380))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(8), 9)
    return view("".join(o), 540 + dx, 900 + dy, 1.0 + .08 * u, 0, t=t)


def frame_s04(t):
    """«Каждое утро он думает: «Сегодня точно позвоню»»: кухня, Дима с кружкой смотрит на телефон в руке, пузырь «точно позвоню»."""
    a, b = T0("s04"), T1("s04")
    P = PL.kitchen(t, tod="morning", v=KV)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    x = A["table"][0] - 330
    f = pose.reach(lambda arms: dstand(x, t, "calm_smile", "d82_mug", k=.88, arms=arms), n=None)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.3, col="blue", coffee=True, steam=1.0, t=t))
    hx, hy = f["head"]
    u = ease_out(ramp(t, a + .15, .3))
    o.append(speech.bubble(hx + 250, hy - 180, 440, 230, u, "точно\nпозвоню", tail=(-120, 90), size=64))
    o.append(mini_phone(A["table"][0] + 40, A["table_top"] - 130, .9, rot=8))
    layout.prop("телефон на столе", (A["table"][0] - 40, A["table_top"] - 260, A["table"][0] + 120, A["table_top"]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), x + 190 + 30 * uu, hy + 330, 1.2 + .06 * uu, 0, t=t)


def frame_s05(t):
    """«и не звонит»: прихожая, Дима кладёт телефон экраном вниз на обувницу и разворачивается к двери."""
    a, b = T0("s05"), T1("s05")
    P = PL.hall(t, "morning", v=0)
    A = P["a"]
    o = [P["svg"]]
    rx = A["rack"][0]
    put = W(19)
    u = ease_io(ramp(t, a, put - a))
    ph = (rx - 40 + 60 * u, FLR - 230 + 40 * u - 60 * math.sin(math.pi * u))
    o.append(PR.phone_flat(ph[0], FLR - 180, .9, face_down=True) if t > put else mini_phone(ph[0], ph[1], .8, rot=70 * u))
    if t <= put:
        f = pose.reach(lambda arms: dstand(rx + 240, t, "calm82", "d82_rest", k=.86, flip=True, arms=arms), n=(ph[0] + 30, ph[1]))
    else:
        w = ramp(t, put, b - put)
        f = people.dima82_walk(rx + 240 + 260 * w, HIPY(.86), .86, (t * 1.8) % 1, t=t, expr="calm82", mug=False)
    o.append(f["svg"])
    o.append(fx.strike(t, put + .05, ph[0] - 70, FLR - 260, ph[0] + 70, FLR - 120, w=12))
    layout.prop("телефон экраном вниз", (ph[0] - 80, FLR - 260, ph[0] + 80, FLR - 120))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, put, 7)
    return view("".join(o), rx + 330 + 80 * uu + dx, 990 + dy, 1.05, 0, t=t)


# ───────────── вопрос кота ─────────────
def frame_s06(t):
    """«Знаешь, почему…»: вечер, кот на кровати поднимает лапу, над ним «?»; Дима сидит рядом и поворачивается к коту."""
    a, b = T0("s06"), T1("s06")
    P = bedroom(t, "evening")
    A = P["a"]
    o = [P["svg"], dusk()]
    cxp, cyp = A["pillow"][0] + 380, A["mattress"] - 18
    st = dict(look=(-.9, -.3), perk=1.0, smile=.6, tail=14 * math.sin(t * 4))
    st.update(pose.paw(cxp, cyp, .72, (cxp - 40, cyp - 420)) if t > W(21) else {})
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


def frame_s07(t):
    """«почти никогда не случается»: Дима стоит, над ним пузырь «точно позвоню» — на «случается» лопается брызгами; кот машет хвостом."""
    a, b = T0("s07"), T1("s07")
    P = bedroom(t, "evening")
    A = P["a"]
    o = [P["svg"], dusk()]
    o.append(cat(A["pillow"][0] + 90, A["mattress"] - 18, .62, t, dict(look=(.9, -.6), smile=.4, tail=22 * math.sin(t * 6))))
    pop_t = W(28)
    f = dstand(700, t, "calm_smile" if t < pop_t else "surprise", "d82_rest", k=.86, flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    if t < pop_t:
        o.append(speech.bubble(hx - 60, hy - 260, 440, 230, 1.0 + .06 * math.sin(t * 8), "точно\nпозвоню", tail=(40, 100), size=64))
    else:
        u = ramp(t, pop_t, .4)
        for q in range(8):
            ang = q * math.pi / 4
            r = 60 + 200 * u
            o.append(line([(hx - 60 + math.cos(ang) * r, hy - 260 + math.sin(ang) * r),
                           (hx - 60 + math.cos(ang) * (r + 50), hy - 260 + math.sin(ang) * (r + 50))], 8, "#ffffff", seed=70 + q, op=1 - u))
        o.append(fx.exclaim(hx + 60, hy - 200, t, pop_t, dur=1.0, k=.9))
    layout.prop("пузырь мысли", (hx - 290, hy - 380, hx + 170, hy - 140), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, pop_t, 9)
    return view("".join(o), 560 + 20 * uu + dx, 960 + dy, 1.0 + .05 * uu, 0, t=t)


def frame_s08(t):
    """«В этом плане нет главного: когда именно»: комната со столом, на стене часы без стрелок и пустой календарь, Дима
    разводит руками, на «когда» — вопросы над часами."""
    a, b = T0("s08"), T1("s08")
    P = PL.study(t, tod="day", v=SV)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    o.append(blank_clock(300, 520, 120, t, wob=3 * math.sin(t * 6), seed=80))
    o.append(PR.calendar(760, 560, 300, 340, t=t, seed=81))
    o.append(fx.question(300, 330, t, W(34), dur=1.6, k=1.1))
    o.append(fx.question(760, 330, t, W(34) + .15, dur=1.5, k=1.1))
    sh = ease_out(ramp(t, W(32), .3))
    f = dstand(530, t, "puzzled82", "d82_shrug" if sh > .5 else "d82_rest", k=.84)
    o.append(f["svg"])
    layout.prop("часы без стрелок и пустой календарь", (160, 380, 920, 740))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(34), 7)
    return view("".join(o), 540 + dx, 900 + dy, 1.0 + .05 * uu, 0, t=t)


# ───────────── исследование ─────────────
def poster(x, y, t, seed=0):
    """Плакат в коридоре офиса: шприц и сердечко, без надписей."""
    o = shape(lib.rect_pts(x - 170, y - 220, x + 170, y + 220), "#ffffff", "", w=5, seed=seed + 1)
    o += syringe(x, y - 40, .7, -30, seed=seed + 10)
    o += PR.heart(x + 70, y + 120, .6) if hasattr(PR, "heart") else ""
    return o


def frame_s09(t):
    """«В американской компании людям предложили прививку»: коридор офиса, на стене плакат со шприцем, Дима подходит и смотрит."""
    a, b = T0("s09"), T1("s09")
    P = PL.corridor(t, tod="day", v=0, ajar=0.0, number="")
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dx_ = A["door"][0]
    o.append(fx.spring_in(poster(0, 0, t, seed=90), dx_ - 430, 800, t, a - .05))
    u = ease_out(ramp(t, a - .2, W(40) - a))
    x = dx_ - 60 - 200 * u
    if u < 1:
        f = people.dima82_walk(x, HIPY(.84), .84, (t * 1.8) % 1, t=t, expr="calm82", mug=False, flip=True)
    else:
        f = dstand(x, t, "wow82", "x82_point", k=.84, flip=True)
    o.append(f["svg"])
    layout.prop("плакат со шприцем", (dx_ - 600, 580, dx_ - 260, 1020))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(41), 7)
    return view("".join(o), dx_ - 300 + dx, 960 + dy, 1.0 + .06 * uu, 0, t=t)


def frame_s10(t):
    """«прививку от гриппа»: ближе — Дима закатывает рукав, рядом шприц крупно, пластырь прилипает (по пояс)."""
    a, b = T0("s10"), T1("s10")
    P = PL.corridor(t, tod="day", v=0, ajar=0.0, number="")
    o = [P["svg"], P["fg"], rect(-1400, -1400, 2600, 2900, "#fff6e0", .25)]
    f = dstand(330, t, "focus" if t < W(43) else "proud82", "d82_one", k=1.0)
    o.append(f["svg"])
    push = ease_io(ramp(t, a + .2, .6))
    o.append(syringe(760, 700, 1.4, -20, push, seed=100))
    if t > W(43):
        o.append(fx.spring_in(plaster(0, 0, 1.4, -15, seed=110), 760, 980, t, W(43)))
    layout.prop("шприц", (500, 560, 1040, 860))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 900, 1.05 + .06 * uu, 0, t=t)


def frame_s11(t):
    """«Те, кого попросили записать день и час»: Дима за столом пишет ручкой в листке, строки появляются на «день» и «час»."""
    a, b = T0("s11"), T1("s11")
    P = PL.study(t, tod="day", v=SV, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dkx, ty = A["desk"]
    cx_, cy_ = A["chair"]
    o.append(chair(cx_, cy_, 1.0))
    sheet_x = dkx - 40
    o.append(shape(lib.rect_pts(sheet_x - 120, ty - 30, sheet_x + 120, ty - 6), "#ffffff", "", w=3, seed=111))
    pen_u = (t * 3) % 1
    pen = (sheet_x - 80 + 160 * pen_u, ty - 26)
    hip = cy_ - 10
    f = pose.reach(lambda arms: people.dima82(cx_, hip, .78, "focus", "sit_desk", t=t, feet=people.sit_kw(cx_, hip, .78)["feet"], arms=arms),
                   n=pen)
    o.append(f["svg"])
    o.append(PR.pen(pen[0], pen[1] - 30, .8) if hasattr(PR, "pen") else "")
    for j, wi in enumerate((48, 50)):
        if t > W(wi):
            o.append(line([(sheet_x - 100, ty - 24 + 0 * j), (sheet_x - 100 + 90 * ramp(t, W(wi), .3) + 100 * j, ty - 24)], 4, "#1d2448", seed=112 + j))
    o.append(fx.sparks(sheet_x, ty - 120, t, W(50), dur=.8, k=.8, seed=12))
    layout.prop("листок на столе", (sheet_x - 140, ty - 90, sheet_x + 140, ty + 10))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dkx - 120 + 30 * uu, ty - 80, 1.25 + .06 * uu, 0, t=t)


def frame_s12(t):
    """«приходили заметно чаще»: коридор, дверь кабинета открывается, Дима бодро входит, искры."""
    a, b = T0("s12"), T1("s12")
    P = PL.corridor(t, tod="day", v=0, ajar=ease_io(ramp(t, a, .5)), number="")
    A = P["a"]
    o = [P["svg"], P["fg"], poster(A["door"][0] - 430, 800, t, seed=90)]
    dx_ = A["door"][0]
    u = ease_io(ramp(t, a, b - a))
    f = people.dima82_walk(dx_ - 380 + 260 * u, HIPY(.84), .84, (t * 1.6) % 1, t=t, expr="proud82", mug=False)
    o.append(f["svg"])
    o.append(fx.sparks(dx_, FLR - 800, t, W(53), dur=.9, k=1.1, seed=13))
    layout.prop("открытая дверь кабинета", (dx_ - 236, FLR - 960, dx_ + 236, FLR))
    dx, dy = fx.shake(t, W(53), 6)
    return view("".join(o), dx_ - 200 + 60 * u + dx, 980 + dy, 1.0 + .05 * u, 0, t=t)


# ───────────── решение ─────────────
def frame_s13(t):
    """«Поэтому теперь Дима пишет на стикере»: Дима за столом отрывает жёлтый стикер, на «теперь» — лампочка-идея; кот на столе."""
    a, b = T0("s13"), T1("s13")
    P = PL.study(t, tod="morning", v=SV, laptop=True)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dkx, ty = A["desk"]
    cx_, cy_ = A["chair"]
    o.append(chair(cx_, cy_, 1.0))
    pad = (dkx + 30, ty - 20)
    o.append(shape(lib.rect_pts(pad[0] - 70, pad[1] - 30, pad[0] + 70, pad[1]), "#ffe46b", "", w=3.4, seed=131))
    lift = ease_out(ramp(t, W(58), .4))
    note = (pad[0] - 60 * lift, pad[1] - 40 - 120 * lift)
    hip = cy_ - 10
    f = pose.reach(lambda arms: people.dima82(cx_, hip, .78, "proud82", "sit_desk", t=t, feet=people.sit_kw(cx_, hip, .78)["feet"], arms=arms),
                   n=note)
    o.append(f["svg"])
    o.append(tf(shape(lib.rect_pts(-70, -70, 70, 70), "#ffe46b", "", w=3.4, seed=132), note[0], note[1] - 40, 1.0, -10 * lift))
    hx, hy = f["head"]
    o.append(fx.idea(hx + 30, hy - 200, t, W(56), dur=1.6, k=1.0))
    o.append(cat(dkx + 200, ty, .5, t, dict(look=(-.9, -.2), smile=.8, perk=1.0, tail=12 * math.sin(t * 3))))
    layout.prop("стикер", (note[0] - 80, note[1] - 120, note[0] + 80, note[1] + 40))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), dkx - 60 + 20 * uu, ty - 120, 1.15 + .05 * uu, 0, t=t)


def frame_s14(t):
    """«Вторник, девять утра, звоню в клинику»: вставка — стикер крупно, слова появляются по голосу, рука Димы с ручкой."""
    a, b = T0("s14"), T1("s14")
    o = [rect(-1400, -1400, 2600, 2900, "#c9a27a")]
    for j in range(14):
        o.append(line([(-1400, 300 + 140 * j), (2600, 280 + 140 * j)], 3, "#b38b64", taper=0, wmin=1, seed=1400 + j, op=.6))
    us = [ramp(t, W(61), .2), ramp(t, W(62), .2), ramp(t, W(64), .2)]
    uk = ramp(t, W(66), .2)
    o.append(sticky_big(540, 900, 760, -3, ["ВТОРНИК,", "9 УТРА,", "ЗВОНЮ", "В КЛИНИКУ"], us + [uk], size=92, seed=140))
    j = max(i for i, u in enumerate([1] + us + [uk]) if u > 0)
    py = 900 - 380 + 190 + (max(j, 1) - 1) * 187
    px = 220 + 520 * ((t * 2.5) % 1)
    o.append(shape(lib.band([(px + 600, py + 520), (px + 60, py + 60)], 110, 70), "#4f7bb0", "", w=5, seed=141))
    o.append(shape(ellipse_pts(px + 40, py + 40, 60, 54, 14), "#ecc4a2", "", w=5, seed=142))
    o.append(tf(shape(lib.rect_pts(-12, -150, 12, 0), "#e2453a", "", w=4, seed=143) + line([(0, 0), (0, 30)], 6, seed=144), px, py, 1.0, 25))
    layout.prop("стикер", (160, 520, 920, 1280), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(62), 5)
    return view("".join(o), 540 + dx, 960 + dy, 1.0 + .06 * uu, 0, t=t)


STK = (330, 820)              # стикер на стене кухни между часами и окном


def kitchen_s(t, flash=0.0):
    """Кухня утра вторника: стикер на холодильнике (дверь шкафа), часы на девяти поверх обычных."""
    P = PL.kitchen(t, tod="morning", v=KV)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    clx, cly = A["clock"]
    o.append(clock9(clx, cly, 84, t, flash, seed=150))
    o.append(tf(shape(lib.rect_pts(-80, -80, 80, 80), "#ffe46b", "".join(line([(-50, -30 + 30 * q), (50, -30 + 30 * q)], 4, "#1d2448", seed=151 + q)
                                                                      for q in range(3)), w=3.4, seed=150), STK[0], STK[1], 1.0, 5))
    return P, A, o


def frame_s15(t):
    """«Во вторник в девять он набрал номер»: кухня, часы на девяти вспыхивают, Дима у стола берёт телефон и жмёт вызов, кот прыгает на стол."""
    a, b = T0("s15"), T1("s15")
    P, A, o = kitchen_s(t, bump(t, W(70), .05, .6))
    tx, ty = A["table"][0], A["table_top"]
    dial = W(72)
    j = ease_io(ramp(t, a + .1, .5))
    o.append(cat(tx + 260 - 160 * j, ty - 300 * math.sin(math.pi * j) + (FLR - ty) * (1 - j), .5, t,
                 dict(legs=1.0 if 0 < j < 1 else 0.0, look=(-.8, -.3), perk=1.0, smile=.7, tail=14 * math.sin(t * 4))))
    f0 = probe(lambda: dstand(tx - 260, t, "focus", "d82_rest", k=.88))
    hx, hy = f0["head"]
    ph = (hx + 150, hy + 230)
    f = pose.reach(lambda arms: dstand(tx - 260, t, "focus" if t < dial else "proud82", "d82_rest", k=.88, arms=arms), n=ph)
    o.append(f["svg"])
    px, py = f["hold"]
    o.append(mini_phone(px, py - 40, 1.0, rot=-8, screen="#9fd0ff", inner=phone_call_icon(1.0)))
    o.append(fx.sparks(px, py - 60, t, dial, dur=.7, k=.7, seed=15))
    clx, cly = A["clock"]
    o.append(fx.sparks(clx, cly, t, W(70), dur=.8, k=.9, seed=16))
    layout.prop("часы на девяти", (clx - 100, cly - 100, clx + 100, cly + 100))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, dial, 6)
    return view("".join(o), tx - 60 + dx, 900 + dy, .95 + .05 * uu, 0, t=t)


def frame_s16(t):
    """«а кот сидел рядом и слушал гудки»: ближе — Дима с телефоном у уха, кот на столе рядом, уши торчком, дуги гудков."""
    a, b = T0("s16"), T1("s16")
    P, A, o = kitchen_s(t)
    tx, ty = A["table"][0], A["table_top"]
    f0 = probe(lambda: dstand(tx - 200, t, "calm_smile", "d82_rest", k=.9))
    hx, hy = f0["head"]
    ear = (hx - 40, hy + 30)
    f = pose.reach(lambda arms: dstand(tx - 200, t, "calm_smile", "d82_rest", k=.9, arms=arms), f=ear)
    o.append(f["svg"])
    px, py = f["hold_f"]
    o.append(mini_phone(px - 10, py - 30, .75, rot=-15))
    o.append(call_waves(ear[0] - 80, ear[1], t, a + .1, 1.0, side=-1))
    cx = tx + 140
    perk = .6 + .4 * bump(t, W(79), .1, .5)
    o.append(cat(cx, ty, .6, t, dict(look=(-.9, -.4), perk=perk, tilt=8 * math.sin(t * 2), smile=.6, tail=10 * math.sin(t * 3))))
    o.append(call_waves(cx - 40, ty - 240, t, W(79), .7, side=-1))
    layout.prop("кот слушает гудки", (cx - 100, ty - 240, cx + 140, ty))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), tx - 50 + 20 * uu, hy + 360, 1.2 + .06 * uu, 0, t=t)


def frame_s17(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно с первого кадра, Дима показывает, кот прыгает к нему."""
    return cta_code(t, T0("s17"), T1("s17"))


def frame_s18(t):
    """«звонок, который ты откладываешь месяцами»: кухня, Дима показывает на стикер с телефоном в руке, кот рядом довольный."""
    a, b = T0("s18"), T1("s18")
    P, A, o = kitchen_s(t)
    tx, ty = A["table"][0], A["table_top"]
    sx, sy = STK
    f = pose.reach(lambda arms: dstand(sx - 260, t, "proud82", "d82_rest", k=.86, arms=arms), n=(sx - 70, sy + 30))
    o.append(f["svg"])
    o.append(cat(tx + 200, ty, .55, t, dict(look=(-.8, -.3), smile=1.0, tail=14 * math.sin(t * 4), paw=.5 * bump(t, W(88), .1, .5))))
    o.append(fx.sparks(sx, sy, t, W(88), dur=.9, k=1.0, seed=18))
    layout.prop("стикер", (sx - 90, sy - 90, sx + 90, sy + 90))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), sx + 90 + 30 * uu, 940, .98 + .05 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
