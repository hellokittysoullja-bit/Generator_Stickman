"""Рилс 179 «ЭКРАНОМ ВНИЗ НЕ ПОМОГАЕТ»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана). Справка — studio/STUDIO.md.
Места кита: комната со столом вечером (боль) и днём (решение), прихожая (другая комната, зарядка)."""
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
SV = 0                        # вариант комнаты со столом: стол справа, стул слева, окно справа
INK2 = "#1d2448"


# ───────────── общие помощники ─────────────
def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def dstand(x, t, expr="proud82", pose_="d82_rest", k=.84, lift=0.0, **kw):
    """Дима стоя на полу мест кита (FLOOR 1500), lift — подскок."""
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


def night(P, u=1.0):
    """Ночь в комнате: тёмно-синий слой (до героев) и тёплое пятно лампы на столе."""
    dx, ty = P["a"]["desk"][0], P["a"]["desk_top"]
    return rect(-1400, -1400, 2600, 2900, "#1d2448", .42 * u) + PR.glow(dx + 230, ty - 160, 420, .55 * u, "#ffd58a")


def screen_glow(x, y, u=1.0):
    """Свет экрана ноутбука на лице и столе (голубой)."""
    return PR.glow(x, y, 360, .42 * u, "#a9d4ff")


def sit_dima(P, t, expr="focus", k=.74, arms=None, head_add=0.0, lean=.12, dx=0.0, drop=0.0):
    """Дима сидит на стуле комнаты со столом; drop — таз ещё выше сиденья (плюхается)."""
    cx_, cy_ = P["a"]["chair"]
    hip = cy_ - 10 - drop
    kw = {"arms": arms} if arms else {}
    return people.dima82(cx_ + dx, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(cx_ + dx, hip, k)["feet"],
                         head_add=head_add, lean_add=lean, **kw)


def typing_arms(P, t, fast=1.0):
    """Руки на клавиатуре ноутбука: кисти прыгают по клавишам (fast — скорость)."""
    lx, ty = P["a"]["desk"][0] + 40, P["a"]["desk_top"]
    ph = t * 14 * fast
    return {"n": ("ik", (lx - 30 + 26 * math.sin(ph), ty - 40 - 14 * abs(math.sin(ph * 1.3))), -1),
            "f": ("ik", (lx - 110 + 22 * math.sin(ph + 1.7), ty - 38 - 12 * abs(math.sin(ph * 1.1 + .5))), -1)}


def laptop_on(P, t, glow=1.0, lines=.6):
    """Ноутбук на столе со светящимся экраном (поверх того, что рисует место)."""
    lx, ty = P["a"]["desk"][0] + 40, P["a"]["desk_top"]
    return PR.laptop(lx, ty - 10, .7, open_=1.0, screen="page", lines=lines, t=t, seed=3, glow=glow)


def paper_tower(x, y, k, n=7, seed=0, fall=0.0):
    """Стопка листов курсовой; fall 0…1 — верхние листы съезжают и разлетаются."""
    o = PR.paper_stack(x, y, k, n=n, seed=seed, mess=.25 + .5 * fall)
    if fall > 0:
        for i in range(4):
            u = ease_out(clamp(fall * 1.3 - i * .1))
            o += PR.paper(x + (120 + 90 * i) * u * (1 if i % 2 else -1) * k, y - 60 * k + 260 * u * k, k, rot=(25 + 40 * i) * u,
                          w=120, h=160, seed=seed + 10 + i, kind="lines", sy=1 - .4 * u)
    return o


def calendar_wall(x, y, k, t, flip=0.0, crossed=0, circle=0.0, glow=0.0):
    """Настенный календарь-лист кита (сетка без цифр): flip — листается, glow — «тот же день» светится."""
    return PR.calendar(x, y, w=620 * k, h=700 * k, stamps=0.0, glow=glow, flip=flip, t=t, seed=4)


def moon_window(P, t):
    """Окно комнаты ночью: луна (поверх неба места)."""
    wx, wy = P["a"]["window"]
    return PR.moon(wx + 80, wy - 330, 40, 1.0)



def phone(x, y, k=1.0, rot=0.0, down=True, glow=0.0):
    """Телефон лежит на столе (вид сверху-сбоку); down — экраном вниз."""
    return PR.phone_flat(x, y, k, rot=rot, face_down=down, glow_=glow, seed=3)


def eve_study(t, laptop=False):
    """Комната со столом вечером после работы (тёплая лампа), без ноутбука места — свой поверх."""
    P = PL.study(t, tod="evening", v=SV, laptop=laptop, lamp=1.0)
    return P, P["a"], [P["svg"], rect(-1400, -1400, 2600, 2900, "#2a2f5c", .22), PR.glow(P["a"]["desk"][0] + 230, P["a"]["desk_top"] - 160, 420, .5, "#ffd58a")]


def day_study(t, laptop=False):
    P = PL.study(t, tod="day", v=SV, laptop=laptop)
    return P, P["a"], [P["svg"], P["fg"]]


def PHX(A):
    """Место телефона на столе: слева от ноутбука, у руки Димы (не за его спиной)."""
    return A["desk"][0] - 115, A["desk_top"] - 8


LX = 90                       # ноутбук в этом рилсе правее (слева на столе место телефону)


def laptop_on(P, t, glow=1.0, lines=.6):
    """Ноутбук на столе со светящимся экраном, правее середины стола."""
    lx, ty = P["a"]["desk"][0] + LX, P["a"]["desk_top"]
    return PR.laptop(lx, ty - 10, .62, open_=1.0, screen="page", lines=lines, t=t, seed=3, glow=glow)


def typing_arms(P, t, fast=1.0):
    """Руки на клавиатуре ноутбука (правее середины стола)."""
    lx, ty = P["a"]["desk"][0] + LX, P["a"]["desk_top"]
    ph = t * 14 * fast
    return {"n": ("ik", (lx - 30 + 22 * math.sin(ph), ty - 36 - 12 * abs(math.sin(ph * 1.3))), -1),
            "f": ("ik", (lx - 100 + 20 * math.sin(ph + 1.7), ty - 34 - 10 * abs(math.sin(ph * 1.1 + .5))), -1)}


def arm_to(P, t, tx, ty, other=None):
    """Ближняя рука к точке на столе, дальняя на клавиатуре."""
    lx, dty = P["a"]["desk"][0] + LX, P["a"]["desk_top"]
    return {"n": ("ik", (tx, ty), -1), "f": ("ik", other or (lx - 100, dty - 36), -1)}


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер: Дима за столом с размаху шлёпает телефон экраном вниз (рука уже летит в кадре 0), кот на столе подпрыгивает."""
    P, A, o = eve_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(laptop_on(P, t, glow=.6, lines=0))
    px, py = PHX(A)
    u = lib.ease_in(clamp((t + .3) / .4)) if t < HIT else 1.0
    slap = bump(t, HIT, .04, .25)
    hy_ = py - 110 * (1 - u) - 6 + 8 * slap
    hx_ = px + 120 * (1 - u)
    f = sit_dima(P, t, "squint82", k=.8, arms=arm_to(P, t, hx_ + 10, hy_), head_add=-.04, lean=.2)
    o.append(f["svg"])
    o.append(phone(hx_, hy_ + 10 if u < 1 else py, 1.1, rot=-8 + 20 * (1 - u), down=u > .6))
    o.append(people.hand_svg("dima", (hx_ + 50, hy_ - 4), (-1, .15), k=.62, curl=(.1, .1, .12, .15), spread=.25, thumb=.2, seed=73))
    o.append(fx.sparks(px, py - 30, t, HIT, dur=.6, k=.8, seed=1))
    o.append(cat(dx_ + 300, ty - 6 - 40 * bump(t, HIT, .05, .35), .5, t, dict(look=(-.9, .2), perk=1.0, tilt=5 * math.sin(t * 5),
                                                                          legs=.5 * bump(t, HIT, .05, .3))))
    if mark:
        layout.prop("Дима с телефоном", camera.union([hero_box(), (px - 120, py - 300, dx_ + 230, ty)]))
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима шлёпает телефон экраном вниз, кот подпрыгивает."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 610, 1030, 1.25, 0, dx=dx, dy=dy)


def frame_s22(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    tt = t - T1("s22")
    return loop_view(hook_body(tt, mark=False), t, T0("s22"), T1("s22"), HIT, 610, 1030, 1.25)


def table_insert(o, col="#a8774a"):
    """Вставка: столешница крупно (дерево) и стена."""
    o.append(PL.wall("#e8d9b8", "#b98a5a", seed=500))
    o.append(shape(lib.rect_pts(-400, 1050, 1500, 1900), col, "".join(
        line([(-400, 1150 + 120 * j), (1500, 1160 + 120 * j)], 3, "#8a6038", taper=0, wmin=1, seed=520 + j) for j in range(6)), w=5, seed=510))


def frame_s02(t):
    """«экраном вниз»: вставка — ладонь прижимает телефон экраном вниз к столу, телефон подпрыгивает."""
    a, b = T0("s02"), T1("s02")
    o = []
    table_insert(o)
    hit = bump(t, W(4), .04, .2)
    o.append(phone(540, 1250 - 20 * hit, 3.2, rot=-6, down=True))
    o.append(people.hand_svg("dima", (760, 1120 + 10 * hit), (-.9, .25), k=1.7, curl=(.1, .1, .12, .15), spread=.25, thumb=.2, seed=71))
    o.append(shape(lib.band([(1300, 900), (790, 1110)], 230, 170), "#d9a43a", "", w=5, seed=72))
    layout.prop("телефон экраном вниз", (180, 1080, 900, 1420))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(4), 8)
    return view("".join(o), 540 + dx, 1080 + dy, 1.0 + .06 * u, 0, t=t)


def frame_s03(t):
    """«а за час так и не начал отчёт»: Дима перед пустой страницей, стрелки часов прыгают на час, «ЗА ЧАС», телефон лежит."""
    a, b = T0("s03"), T1("s03")
    P, A, o = eve_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    hours = 7 + clamp((t - a) / max(.1, W(7) + .4 - a))
    o.append(PR.clock(dx_ - 60, 560, 110, *PR.clock_hm(hours, (hours % 1) * 60), seed=4))
    o.append(laptop_on(P, t, glow=.6, lines=0))
    px, py = PHX(A)
    drum = math.sin(t * 18)
    f = sit_dima(P, t, "upset", k=.8, arms=arm_to(P, t, px + 120 + 10 * drum, ty - 30 - 8 * abs(drum)), head_add=-.1, lean=.1)
    o.append(f["svg"])
    o.append(phone(px, py, 1.1, rot=-8, down=True))
    hx, hy = f["head"]
    if t >= W(7):
        o.append(fx.spring_in(text("ЗА ЧАС", 0, 0, 100, fill="#FFD23F", stroke="#111", sw=12), dx_ + 120, 400, t, W(7)))
        layout.add("text", (dx_ - 50, 340, dx_ + 290, 440), "ЗА ЧАС")
    o.append(fx.sweat(hx - 80, hy - 10, t, W(11), dur=1.2, k=1.1))
    layout.prop("часы и ноутбук", (dx_ - 200, 440, dx_ + 280, ty + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 950, 1.1 + .05 * u, 0, t=t)


def frame_s05(t):
    """«молчал, но рука всё равно тянулась проверить»: вставка — телефон молчит, рука ползёт к нему пальцами, на «проверить» почти хватает."""
    a, b = T0("s05"), T1("s05")
    o = []
    table_insert(o)
    o.append(phone(420, 1250, 3.2, rot=-6, down=True))
    u = ease_io(ramp(t, W(16), W(20) - W(16) + .2))
    tw = .5 + .5 * math.sin(t * 9)
    wx, wy = 1240 - 520 * u, 1260 - 40 * u
    o.append(shape(lib.band([(1500, 1340), (wx + 60, wy + 20)], 230, 170), "#d9a43a", "", w=5, seed=82))
    o.append(people.hand_svg("dima", (wx, wy), (-1, -.1), k=1.7, curl=(.3 + .2 * tw, .35, .4, .45 - .2 * tw), spread=.3, thumb=.4, seed=81))
    if t >= W(20):
        o.append(fx.exclaim(760, 900, t, W(20), dur=1.0, k=1.0))
    layout.prop("телефон", (80, 1080, 760, 1420))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1080, 1.0 + .06 * uu, 0, t=t)


def frame_s06(t):
    """«Знаешь, почему телефон мешает»: днём кот на столе поднимает лапу к зрителю, Дима рядом удивлён «?»."""
    a, b = T0("s06"), T1("s06")
    P, A, o = day_study(t, laptop=True)
    dx_, ty = A["desk"][0], A["desk_top"]
    px, py = PHX(A)
    o.append(phone(px + 40, py, 1.0, rot=-8, down=True))
    cx, cy = dx_ + 300, ty - 4
    paw = ramp(t, W(22) - .15, .25)
    o.append(cat(cx, cy, .62, t, dict(look=(.1, .2), smile=.7, perk=1.0, paw=paw, tilt=6 * paw)))
    f = dstand(300, t, "puzzled82", "d82_shrug", k=.84)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.question(hx + 40, hy - 230, t, W(22), dur=1.6, k=1.0))
    layout.prop("кот на столе", (cx - 110, cy - 250, cx + 150, cy))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(22), 6)
    return view("".join(o), 640 + dx, 1000 + dy, .97 + .04 * u, 0, t=t)


def frame_s07(t):
    """«даже когда он молчит?»: ближе — кот кладёт лапу на телефон экраном вниз, Дима сидит и смотрит."""
    a, b = T0("s07"), T1("s07")
    P, A, o = day_study(t, laptop=True)
    dx_, ty = A["desk"][0], A["desk_top"]
    px, py = PHX(A)
    f = sit_dima(P, t, "look82", k=.78, head_add=.05)
    o.append(f["svg"])
    o.append(phone(px + 60, py, 1.1, rot=-8, down=True))
    cx, cy = px + 260, ty - 4
    st = dict(look=(-.8, .5), smile=.4, perk=1.0)
    st.update(pose.paw(cx, cy, .58, (px + 90, py - 14 + 10 * bump(t, W(28), .05, .2))))
    o.append(cat(cx, cy, .58, t, st))
    layout.prop("телефон под лапой", (px - 80, py - 60, px + 200, py + 40))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), px + 60, ty - 100, 1.45 + .06 * u, 0, t=t)


def frame_s08(t):
    """«Часть внимания всё время уходит»: вечер, от головы Димы к телефону бежит пунктир-ручеёк, Дима тускнеет и сползает."""
    a, b = T0("s08"), T1("s08")
    P, A, o = eve_study(t)
    o.append(laptop_on(P, t, glow=.6, lines=0))
    px, py = PHX(A)
    f = sit_dima(P, t, "sleepy", k=.8, arms=typing_arms(P, t, .3), head_add=-.06 - .06 * ramp(t, a, b - a), lean=.15)
    o.append(f["svg"])
    o.append(phone(px, py, 1.1, rot=-8, down=True, glow=.3 + .3 * math.sin(t * 6) ** 2))
    hx, hy = f["head"]
    n = 9
    for i in range(n):
        q = ((t - a) * 1.6 + i / n) % 1
        x = hx + (px - hx) * q
        y = hy - 170 + (py - 40 - hy + 170) * q - 160 * math.sin(math.pi * q)
        x = hx - 60 + (px - hx + 60) * q
        o.append(blob(ellipse_pts(x, y, 14, 14, 10), "#FFD23F", .95) + line([(x - 14, y), (x + 14, y)], 0.1, seed=900 + i))
    layout.prop("внимание к телефону", (min(hx, px) - 60, hy - 220, max(hx, px) + 120, py + 40))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), (hx + px) / 2, hy + 220, 1.3 + .05 * u, 0, t=t)


def frame_s09(t):
    """«чтобы не взять его в руки»: рука Димы дёргается к телефону и отдёргивается назад, пот, кот следит."""
    a, b = T0("s09"), T1("s09")
    P, A, o = eve_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(laptop_on(P, t, glow=.6, lines=0))
    px, py = PHX(A)
    g = .5 + .5 * math.sin((t - a) * 7)
    jerk = bump(t, W(38), .03, .2)
    tx = px + 170 - 150 * g * (1 - jerk)
    f = sit_dima(P, t, "strain", k=.8, arms=arm_to(P, t, tx, ty - 40 - 30 * jerk), head_add=.04 * math.sin(t * 13))
    o.append(f["svg"])
    o.append(phone(px, py, 1.1, rot=-8, down=True))
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 80, hy - 10, t, a, dur=1.4, k=1.2))
    o.append(cat(dx_ + 300, ty - 4, .5, t, dict(look=(-.9, .3), perk=1.0)))
    layout.prop("рука и телефон", (px - 120, ty - 200, px + 260, ty + 30))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(38), 7)
    return view("".join(o), 600 + dx, 980 + dy, 1.15 + .05 * u, 0, t=t)


def task_sheet(x, y, k, checks=0, u=0.0):
    """Листок с задачами (лежит на столе): чекбоксы, галочки ставятся по checks."""
    return PR.checklist(x, y, k, rot=-4, checks=checks, u=u, seed=5, sy=.55)


def frame_s10(t):
    """«В Техасе студенты решали задачи»: днём Дима решает задачи на листке ручкой, «ТЕХАС» над окном."""
    a, b = T0("s10"), T1("s10")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(task_sheet(dx_ - 60, ty - 12, 1.5))
    ph = t * 8
    f = sit_dima(P, t, "focus", k=.8, arms=arm_to(P, t, dx_ - 80 + 18 * math.sin(ph), ty - 26, other=(dx_ - 160, ty - 22)))
    o.append(f["svg"])
    wx, wy = f["wrist"]["n"]
    o.append(PR.pen(wx + 16, wy - 10, 1.2, rot=-150))
    if t >= W(43):
        o.append(fx.spring_in(text("ТЕХАС", 0, 0, 100, fill="#FFD23F", stroke="#111", sw=12), A["window"][0], 420, t, W(43)))
        layout.add("text", (A["window"][0] - 170, 360, A["window"][0] + 170, 460), "ТЕХАС")
    o.append(cat(dx_ + 260, FLR, .55, t, dict(look=(-.7, -.6), smile=.4, tail=12 * math.sin(t * 3))))
    layout.prop("листок с задачами", (dx_ - 200, ty - 80, dx_ + 80, ty + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620, 980, 1.08 + .05 * u, 0, t=t)


def frame_s11(t):
    """«а телефон лежал на столе»: ближе — телефон на столе рядом с листком, Дима решает и косится."""
    a, b = T0("s11"), T1("s11")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(task_sheet(dx_ - 60, ty - 12, 1.5))
    o.append(phone(dx_ + 150, ty - 8 - 16 * bump(t, W(51), .04, .2), 1.2, rot=10, down=True))
    f = sit_dima(P, t, "look82", k=.8, arms=arm_to(P, t, dx_ - 80, ty - 26, other=(dx_ - 160, ty - 22)), head_add=.06)
    o.append(f["svg"])
    layout.prop("телефон на столе", (dx_ + 40, ty - 70, dx_ + 270, ty + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 60, ty - 140, 1.4 + .05 * u, 0, t=t)


def wall_shelf(x, y, w=300):
    """Полочка на стене прихожей."""
    o = shape(lib.rect_pts(x - w / 2, y, x + w / 2, y + 22), "#a8774a", "", w=3.4, seed=150)
    for s_ in (-1, 1):
        o += shape([(x + s_ * w * .33, y + 22, 1), (x + s_ * w * .33 + 8 * s_, y + 22, 1), (x + s_ * w * .33, y + 80, 1)], "#6e4a2c", "", w=3, seed=151 + s_)
    return o


SHX, SHY = 500.0, 1060.0      # полка для телефона в прихожей (мир)


def hall_room(t, tod="day"):
    P = PL.hall(t, tod=tod, v=0)
    return P, P["a"], [P["svg"], wall_shelf(SHX, SHY)]


def phone_up(x, y, k=1.0, glow=0.0, charge=None):
    """Телефон стоит на полке у стены (вид спереди), charge — молния заряда на экране."""
    inner = ""
    if charge is not None:
        inner = shape([(5, -60, 1), (-25, 5, 1), (0, 5, 1), (-8, 60, 1), (25, -10, 1), (0, -10, 1)], "#7ad06a", "", w=3, seed=161)
    return mini_phone(x, y, k, screen="#2f3a55" if charge is None else "#1f2a3d", inner=inner) + (PR.glow(x, y, 160, glow, "#a9ffb0") if glow else "")


def frame_s12(t):
    """«в сумке или в другой комнате»: прихожая, Дима кладёт телефон на полку и отходит к двери, кот смотрит."""
    a, b = T0("s12"), T1("s12")
    P, A, o = hall_room(t)
    put = W(55)
    u = ease_out(ramp(t, put + .2, b - put))
    if t < put + .2:
        tgt = (SHX + 20, SHY - 80 + 40 * ease_out(ramp(t, a, put + .2 - a)))
        f = pose.reach(lambda arms: dstand(SHX + 260, t, "calm82", "d82_rest", k=.86, flip=True, arms=arms), n=tgt)
        hx, hy = f["wrist"]["n"]
        ph = (hx - 10, hy - 40)
    else:
        f = dstand(SHX + 260 + 120 * u, t, "proud82", "d82_rest", k=.86)
        ph = (SHX + 20, SHY - 80)
    o.append(phone_up(ph[0], ph[1], .7))
    o.append(f["svg"])
    o.append(cat(SHX - 200, FLR - 160, .5, t, dict(look=(.6, -.6), smile=.4)))
    layout.prop("телефон на полке", (SHX - 160, SHY - 180, SHX + 160, SHY + 80))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), SHX + 180, 1000, 1.0 + .05 * uu, 0, t=t)


def frame_s13(t):
    """«Лучше всех справились»: днём Дима один за столом, галочки на листке ставятся одна за другой, искры, кот рядом."""
    a, b = T0("s13"), T1("s13")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    marks = [a + .2 + .4 * q for q in range(4)]
    n = sum(1 for q in marks if t >= q)
    o.append(task_sheet(dx_ - 60, ty - 12, 1.5, checks=n, u=ramp(t, marks[min(n, 3)] - .2, .2) if n < 4 else 0.0))
    ph = t * 10
    f = sit_dima(P, t, "proud82", k=.8, arms=arm_to(P, t, dx_ - 60 + 20 * math.sin(ph), ty - 26, other=(dx_ - 160, ty - 22)))
    o.append(f["svg"])
    o.append(fx.sparks(dx_ - 60, ty - 120, t, W(60), dur=.9, k=1.0, seed=6))
    o.append(cat(dx_ + 300, ty - 4, .52, t, dict(look=(-.8, .3), smile=.9, tail=14 * math.sin(t * 4))))
    layout.prop("листок с галочками", (dx_ - 200, ty - 120, dx_ + 80, ty + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 960, 1.15 + .05 * u, 0, t=t)


def frame_s14(t):
    """«у кого телефон был в другой комнате»: прихожая, телефон один на полке, Дима выглядывает из двери и кивает, кот у полки."""
    a, b = T0("s14"), T1("s14")
    P, A, o = hall_room(t)
    o.append(phone_up(SHX + 20, SHY - 80, .7))
    f = dstand(SHX + 400, t, "calm_smile", "d82_shrug", k=.86, flip=True, head_add=.04 * math.sin(t * 6))
    o.append(f["svg"])
    o.append(fx.spring_in(PR.check_mark(0, 0, 1.2), SHX + 20, SHY - 250, t, W(68)))
    o.append(cat(SHX - 200, FLR - 160, .5, t, dict(look=(.5, -.7), smile=.6)))
    layout.prop("телефон на полке", (SHX - 160, SHY - 180, SHX + 160, SHY + 80))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), SHX + 230, 980, 1.12 + .05 * u, 0, t=t)


def frame_s15(t):
    """«хотя сами они разницы не замечали»: Дима у стола пожимает плечами, «?», кот наклоняет голову."""
    a, b = T0("s15"), T1("s15")
    P, A, o = day_study(t, laptop=True)
    dx_, ty = A["desk"][0], A["desk_top"]
    sh = bump(t, W(72), .1, .5)
    f = dstand(330, t, "puzzled82", ("d82_rest", "d82_shrug"), k=.88, u=clamp(.2 + sh))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.question(hx + 60, hy - 230, t, W(72), dur=1.6, k=1.0))
    o.append(cat(dx_ + 120, ty - 4, .58, t, dict(look=(-.8, -.2), smile=.4, tilt=14 * ramp(t, W(72), .3))))
    layout.prop("стол", (dx_ - 300, ty - 260, dx_ + 300, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1000, 1.02 + .05 * u, 0, t=t)


def frame_s16(t):
    """«Поэтому теперь, когда Дима садится за отчёт»: Дима плюхается на стул, ноутбук светит, лампочка-идея, кот запрыгивает на стол."""
    a, b = T0("s16"), T1("s16")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(laptop_on(P, t, glow=.5, lines=0))
    sit = a + .35
    drop = 160 * (1 - ease_out(ramp(t, a - .1, .45)))
    f = sit_dima(P, t, "sure82", k=.8, arms=typing_arms(P, t, .8) if t > sit + .2 else None, drop=drop)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.idea(hx, hy - 230, t, W(76), dur=1.6, k=.9))
    jump = ramp(t, W(80), .4)
    o.append(cat(dx_ + 250, ty - 4 + (FLR - ty + 4) * (1 - ease_out(jump)) - 120 * math.sin(math.pi * jump), .52, t,
                 dict(look=(-.8, .2), smile=.8, legs=.5 * math.sin(math.pi * jump))))
    layout.prop("ноутбук", (dx_ - 220, ty - 240, dx_ + 280, ty + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620, 990, 1.08 + .05 * u, 0, t=t)


def frame_s17(t):
    """«телефон заряжается в коридоре»: прихожая, Дима втыкает зарядку в розетку, телефон на полке загорается молнией."""
    a, b = T0("s17"), T1("s17")
    P, A, o = hall_room(t)
    plug = W(83)
    sx_, sy_ = SHX + 200, SHY + 140                          # розетка под полкой
    o.append(shape(lib.rrect(sx_ - 40, sy_ - 50, sx_ + 40, sy_ + 50, 10), "#f3f0e8", blob(ellipse_pts(sx_ - 12, sy_, 6, 9, 8), "#555") +
                   blob(ellipse_pts(sx_ + 12, sy_, 6, 9, 8), "#555"), w=3.4, seed=170))
    on = t >= plug
    cu = ease_out(ramp(t, a, plug - a))
    cx_, cy_ = sx_ + 120 * (1 - cu), sy_ + 60 * (1 - cu)
    o.append(PR.cable([(SHX + 20, SHY - 30), (SHX + 60, SHY + 80), (cx_ - 40, cy_ + 50), (cx_, cy_)], w=8, seed=3))
    o.append(PR.charger(cx_, cy_, 1.2, rot=-90))
    o.append(phone_up(SHX + 20, SHY - 80, .7, glow=.5 * ramp(t, plug, .3), charge=True if on else None))
    f = pose.reach(lambda arms: dstand(SHX + 420, t, "focus" if not on else "proud82", "d82_rest", k=.86, flip=True, arms=arms),
                   n=(cx_ + 30, cy_ - 10))
    o.append(f["svg"])
    o.append(fx.sparks(SHX + 20, SHY - 150, t, plug, dur=.8, k=.9, seed=8))
    o.append(cat(SHX - 200, FLR - 160, .5, t, dict(look=(.6, -.5), smile=.6, perk=1.0)))
    layout.prop("телефон на зарядке", (SHX - 160, SHY - 180, SHX + 260, SHY + 200))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), SHX + 200, 1020, 1.1 + .05 * u, 0, t=t)


def frame_s18(t):
    """«Отчёт сдан до обеда, а кот сторожит зарядку»: прихожая днём, Дима с ноутбуком под мышкой довольный, кот гордо сидит на полке у телефона."""
    a, b = T0("s18"), T1("s18")
    P, A, o = hall_room(t, "day")
    o.append(phone_up(SHX + 50, SHY - 80, .7, glow=.3, charge=True))
    o.append(PR.cable([(SHX + 50, SHY - 30), (SHX + 90, SHY + 80), (SHX + 200, SHY + 140)], w=8, seed=3))
    st = dict(look=(.7, .3), smile=.9, perk=1.0, cross=ramp(t, W(91), .3), squint=.3)
    o.append(cat(SHX - 80, SHY, .5, t, st))
    f = dstand(SHX + 480, t, "laugh82", ("d82_rest", "d82_shrug"), k=.86, flip=True, u=.5 + .5 * bump(t, W(87), .1, .5))
    o.append(f["svg"])
    o.append(fx.sparks(f["head"][0], f["head"][1] - 200, t, W(87), dur=.9, k=1.0, seed=9))
    layout.prop("кот сторожит зарядку", (SHX - 190, SHY - 230, SHX + 160, SHY + 30))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), SHX + 260, 980, 1.08 + .05 * u, 0, t=t)


def frame_s20(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима и кот."""
    return cta_code(t, T0("s20"), T1("s20"))


def frame_s21(t):
    """«если телефон тоже ворует у тебя рабочий день»: днём Дима работает без телефона, кот на столе показывает лапой на зрителя."""
    a, b = T0("s21"), T1("s21")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(laptop_on(P, t, glow=.3, lines=0))
    f = sit_dima(P, t, "calm_smile", k=.78, arms=typing_arms(P, t, .6))
    o.append(f["svg"])
    o.append(cat(dx_ + 300, ty - 4, .6, t, dict(look=(0, .2), smile=1.0, perk=1.0, paw=ramp(t, a + .2, .3), paw_dx=.3)))
    layout.prop("кот на столе", (dx_ + 110, ty - 260, dx_ + 400, ty))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 1000, 1.08 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
