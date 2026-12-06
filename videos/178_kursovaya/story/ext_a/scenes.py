"""Рилс 178 «КУРСОВАЯ ЗА НОЧЬ»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана). Справка — studio/STUDIO.md.
Места кита: комната со столом (ночь — боль, день — решение), спальня (каждую неделю «успею»), коридор (Канада, сдача)."""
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


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Ночь: Дима плюхается на стул за стол (уже падает в кадре 0), ноутбук светит, стопка листов, кот на столе таращится."""
    P = PL.study(t, tod="night", v=SV, laptop=False, lamp=1.0)
    A = P["a"]
    o = [P["svg"], night(P)]
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(laptop_on(P, t, glow=1.0, lines=.3))
    o.append(screen_glow(dx_ + 40, ty - 160))
    o.append(paper_tower(dx_ - 210, ty - 4, .9, n=4, seed=11))
    u = ease_out(clamp((t + .25) / .45))                   # в кадре 0 уже падает на стул
    drop = 120 * (1 - u) - 18 * bump(t, HIT, .05, .25)
    f = sit_dima(P, t, "panic82", k=.8, arms=typing_arms(P, t, 1.6), head_add=.05 * math.sin(t * 15), lean=.18, drop=drop)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 80, hy - 10, t, -0.5, dur=9.0, k=1.1))
    o.append(cat(dx_ + 250, ty - 6, .48, t, dict(look=(-.9, -.1), perk=1.0, smile=0.0, tilt=5 * math.sin(t * 5),
                                                    legs=.3 * bump(t, HIT, .05, .3))))
    if mark:
        layout.prop("Дима с ноутбуком", camera.union([hero_box(), (dx_ - 150, ty - 260, dx_ + 230, ty)]))
    return "".join(o)


def frame_s01(t):
    """ХУК: ночь, Дима плюхается за стол и колотит по клавишам, кот на столе таращится."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 610, 1030, 1.25, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0, камера разгоняется к первому кадру."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, 610, 1030, 1.25)


def frame_s02(t):
    """«за ночь до сдачи»: ближе — Дима колотит по клавишам, луна в окне, лампа, листы летят со стопки, пот."""
    a, b = T0("s02"), T1("s02")
    P = PL.study(t, tod="night", v=SV, laptop=False, lamp=1.0)
    A = P["a"]
    o = [P["svg"], night(P)]
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(laptop_on(P, t, glow=1.0, lines=.3))
    o.append(screen_glow(dx_ + 40, ty - 160))
    o.append(paper_tower(dx_ + 240, ty - 4, .9, n=6, seed=21, fall=.35 * ramp(t, W(5), .5)))
    f = sit_dima(P, t, "strain", k=.8, arms=typing_arms(P, t, 2.0), head_add=.04 * math.sin(t * 17), lean=.2)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 80, hy - 10, t, a, dur=1.0, k=1.2))
    o.append(fx.exclaim(hx + 60, hy - 230, t, W(7), dur=1.0, k=.9))
    layout.prop("ноутбук ночью", (dx_ - 200, ty - 240, dx_ + 280, ty + 20))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(5), 8)
    return view("".join(o), (hx + dx_) / 2 + 20 + dx, hy + 170 + dy, 1.45 + .06 * u, 0, t=t)


def frame_s03(t):
    """«хотя начать собирался месяц назад»: день, Дима стоит у настенного календаря, машет рукой «успею», кот на шкафу."""
    a, b = T0("s03"), T1("s03")
    P = PL.study(t, tod="day", v=SV, laptop=True)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    cx_, cy_ = 300, 800
    o.append(calendar_wall(cx_, cy_, .7, t, flip=0.0))
    wave = math.sin((t - a) * 9) * ramp(t, a, .3)
    f = pose.reach(lambda arms: dstand(620, t, "laugh82", "d82_rest", k=.84, flip=True, arms=arms),
                   n=(560 + 60 * wave, 760 + 30 * wave))
    o.append(f["svg"])
    o.append(cat(A["window"][0] + 210, FLR, .62, t, dict(look=(-.8, -.3), smile=.3, tail=14 * math.sin(t * 3))))
    hx, hy = f["head"]
    o.append(fx.spring_in(text("МЕСЯЦ НАЗАД", 0, 0, 74, fill="#FFD23F", stroke="#111", sw=10), cx_ + 10, cy_ + 330, t, W(11)))
    layout.add("text", (cx_ - 230, cy_ + 270, cx_ + 250, cy_ + 360), "МЕСЯЦ НАЗАД")
    layout.prop("календарь", (cx_ - 220, cy_ - 250, cx_ + 220, cy_ + 250))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520 + 20 * u, 1000, 1.0 + .05 * u, 0, t=t)


def frame_s04(t):
    """«Каждую неделю»: спальня, Дима лежит на кровати с телефоном и машет ногой, календарь над кроватью листается."""
    a, b = T0("s04"), T1("s04")
    P = PL.bedroom(t, tod="day", v=1)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    cx_, cy_ = A["bed"][0] - 40, 760
    flips = [a + .15 + .45 * q for q in range(4)]
    fl = max((ramp(t, q, .3) if t < q + .3 else 0.0) for q in flips)
    o.append(calendar_wall(cx_, cy_, .55, t, flip=fl))
    f = people.dima_bed(*A["hip"], .66, "calm_smile", roll=.0, sit=.0, t=t, cover=.0)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(mini_phone(hx + 120, hy - 120, .7, rot=-15 + 4 * math.sin(t * 3), screen="#8fb7ff"))
    o.append(cat(A["bed"][0] + 360, FLR, .55, t, dict(look=(-.6, -.6), smile=.2, tail=10 * math.sin(t * 4))))
    layout.prop("календарь", (cx_ - 180, cy_ - 200, cx_ + 180, cy_ + 200))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), A["bed"][0] + 30, 1080, 1.05 + .05 * u, 0, t=t)


def frame_s05(t):
    """«работы там дня на три»: вставка — календарь крупно, рука с маркером обводит три клетки, «ДНЯ НА ТРИ» сбоку."""
    a, b = T0("s05"), T1("s05")
    o = [PL.wall("#e8d9b8", "#b98a5a", seed=500)]
    o.append(PL.picture(900, 300, 2, seed=51))
    cx_, cy_, k = 520, 980, 1.25
    o.append(PR.calendar(cx_, cy_, w=620 * k, h=700 * k, t=t, seed=6))
    cw, ch = (620 * k - 60 * k) / 7, (700 * k - 180 * k) / 5
    gx0, gy0 = cx_ - 310 * k + 30 * k, cy_ - 350 * k + 150 * k
    r0 = gy0 + ch * 2
    x0, x1 = gx0 + cw * 1, gx0 + cw * 4
    u = ease_io(ramp(t, a + .1, W(21) - a))
    pts = []
    n = max(2, int(48 * u))
    for q in range(n):
        ang = -math.pi / 2 + 2 * math.pi * q / 47
        pts.append(((x0 + x1) / 2 + (x1 - x0) / 2 * 1.08 * math.cos(ang), r0 + ch / 2 + ch * .7 * math.sin(ang)))
    o.append(line(pts, 12, "#e2453a", taper=.1, wmin=.7, seed=505))
    tip = pts[-1]
    o.append(people.hand_svg("dima", (tip[0] + 90, tip[1] + 120), (-.6, -.8), k=.9, curl=(.6, .6, .7, .7), thumb=.6, seed=77))
    o.append(PR.pen(tip[0] + 20, tip[1] + 30, 1.6, rot=-35))
    if t >= W(20):
        o.append(fx.spring_in(text("ДНЯ НА ТРИ", 0, 0, 120, fill="#FFD23F", stroke="#111", sw=12), 540, 1480, t, W(20)))
        layout.add("text", (200, 1400, 880, 1520), "ДНЯ НА ТРИ")
    layout.prop("календарь", (cx_ - 400, cy_ - 450, cx_ + 400, cy_ + 450))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1060, 1.0 + .06 * uu, 0, t=t)


def day_study(t, cat_st=None, cat_dx=0.0):
    """Комната со столом днём + кот на столе (возвращает место, слои, точку кота)."""
    P = PL.study(t, tod="day", v=SV, laptop=True)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    return P, A, o


def frame_s06(t):
    """«Знаешь, почему мы всегда»: день, кот на столе поднимает лапу к зрителю, Дима рядом стоит удивлённый, «?»."""
    a, b = T0("s06"), T1("s06")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    cx, cy = dx_ - 150, ty - 4
    paw = ramp(t, W(24) - .15, .25)
    o.append(cat(cx, cy, .62, t, dict(look=(.1, .2), smile=.7, perk=1.0, paw=paw, tilt=6 * paw)))
    f = dstand(300, t, "puzzled82", "d82_shrug", k=.86, flip=False)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.question(hx + 40, hy - 230, t, W(24), dur=1.6, k=1.0))
    layout.prop("кот на столе", (cx - 110, cy - 250, cx + 150, cy))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(24), 6)
    return view("".join(o), 560 + dx, 1000 + dy, 1.02 + .05 * u, 0, t=t)


def frame_s07(t):
    """«что успеем? Мы представляем»: ближе — Дима пожимает плечами с улыбкой «успею», над головой выскакивает облако."""
    a, b = T0("s07"), T1("s07")
    P, A, o = day_study(t)
    sh = bump(t, W(29), .1, .4)
    f = dstand(470, t, "calm_smile", ("d82_rest", "d82_shrug"), k=.92, u=clamp(.3 + sh), head_add=-.05 * sh)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(PR.thought_cloud(hx + 230, hy - 260, 1.0, 300, 190, ramp(t, W(30), .3), seed=7))
    o.append(cat(830, FLR, .55, t, dict(look=(-.9, -.4), smile=.2, squint=.4)))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 80, hy + 400, 1.35 + .05 * u, 0, t=t)


def dream_road(u, t):
    """Мечта в облаке: ровная дорожка листов к флажку финиша (u — сколько дорожки нарисовано)."""
    o = ""
    for i in range(5):
        q = clamp(u * 5 - i)
        if q > 0:
            o += tf(PR.paper(0, 0, .5, w=120, h=160, seed=60 + i, kind="blank", sy=.45), -150 + 70 * i, 40 - 18 * i, q)
    if u > .8:
        o += line([(200, 20), (200, -110)], 6, seed=70) + shape([(200, -110, 1), (280, -85, 1), (200, -60, 1)], "#6f9a5a", "", w=3, seed=71)
    return o


def frame_s08(t):
    """«как всё пойдёт гладко»: Дима откинулся на стуле и мечтает, в облаке ровная дорожка листов к флажку, сердечко."""
    a, b = T0("s08"), T1("s08")
    P, A, o = day_study(t)
    f = sit_dima(P, t, "calm_smile", k=.78, lean=-.15, head_add=-.08 + .04 * math.sin(t * 3))
    o.append(f["svg"])
    hx, hy = f["head"]
    road = dream_road(ease_out(ramp(t, a, W(35) - a + .2)), t)
    o.append(PR.thought_cloud(hx + 300, hy - 260, 1.3, 380, 240, 1.0, seed=7, inner=road))
    o.append(fx.heart(hx + 120, hy - 110, t, W(35), dur=1.2, k=.8))
    o.append(cat(A["desk"][0] + 220, A["desk_top"] - 4, .5, t, dict(look=(-.8, -.2), smile=.5, tail=12 * math.sin(t * 3))))
    layout.prop("облако мечты", (hx + 50, hy - 420, hx + 550, hy - 100))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 220, hy + 260, 1.15 + .05 * u, 0, t=t)


def frame_s09(t):
    """«и забываем, что так почти не бывает»: облако лопается, стопка листов рушится со стола, Дима вскакивает в панике, пот."""
    a, b = T0("s09"), T1("s09")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    fall = ramp(t, W(40) - .3, .7)
    o.append(paper_tower(dx_ - 230, ty - 4, 1.0, n=8, seed=31, fall=fall))
    pop_u = ramp(t, a, .25)
    f = dstand(330, t, "panic82", "d82_hold", k=.86, head_add=.05 * math.sin(t * 14), lift=20 * bump(t, W(41), .05, .25))
    o.append(f["svg"])
    hx, hy = f["head"]
    if pop_u < 1:
        o.append(PR.thought_cloud(hx + 300, hy - 260, 1.3 * (1 + .3 * pop_u), 380, 240, 1 - pop_u, seed=7))
    o.append(fx.sweat(hx - 80, hy - 10, t, W(39), dur=1.2, k=1.2))
    o.append(fx.exclaim(hx + 60, hy - 230, t, W(41), dur=1.0, k=.9))
    o.append(cat(dx_ + 220, ty - 4, .5, t, dict(look=(-.9, .3), perk=1.0, legs=.4 * bump(t, W(41), .05, .3))))
    layout.prop("стопка листов", (dx_ - 400, ty - 300, dx_ + 100, ty + 300))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(41), 9)
    return view("".join(o), 560 + dx, 1000 + dy, 1.0 + .05 * u, 0, t=t)


def clipboard(x, y, k, rot=0.0):
    """Планшет с листом опроса (без текста: три пустые строки-чекбокса)."""
    o = shape(lib.rrect(-90, -120, 90, 120, 10), "#a8774a", "", w=4, seed=801)
    o += shape(lib.rect_pts(-74, -96, 74, 108), "#fbf8f1", "".join(
        shape(lib.rect_pts(-60, -60 + 50 * j, -36, -36 + 50 * j), "#ffffff", "", w=2.6, seed=810 + j) for j in range(3)), w=3, seed=802)
    o += shape(lib.rrect(-34, -132, 34, -104, 6), "#8a8f99", "", w=3, seed=803)
    return tf(o, x, y, k, rot)


def frame_s10(t):
    """«В Канаде студентов спросили»: коридор университета, кот на скамье с планшетом спрашивает, Дима отвечает."""
    a, b = T0("s10"), T1("s10")
    P = PL.corridor(t, tod="day", v=1, number="")
    A = P["a"]
    o = [P["svg"]]
    bx, by = A["bench"]
    st = dict(look=(.8, -.2), smile=.6, perk=1.0)
    st.update(pose.paw(bx + 40, by - 230, .62, (bx + 170, by - 470)))
    o.append(cat(bx + 40, by - 230, .62, t, st))
    o.append(clipboard(bx + 180, by - 470 + 6 * math.sin(t * 6), .9, rot=-8))
    f = dstand(bx + 520, t, "sure82", "x82_talk", k=.86, flip=True)
    o.append(f["svg"])
    hx, hy = f["head"]
    if t >= W(44):
        o.append(fx.spring_in(text("КАНАДА", 0, 0, 90, fill="#FFD23F", stroke="#111", sw=10), bx + 20, 470, t, W(44)))
        layout.add("text", (bx - 150, 410, bx + 190, 500), "КАНАДА")
    layout.prop("кот с планшетом", (bx - 120, by - 600, bx + 280, by - 220))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), bx + 300, 1000, 1.05 + .05 * u, 0, t=t)


def frame_s11(t):
    """«когда они допишут диплом»: Дима уверенно держит папку ДИПЛОМ и показывает на неё, кот смотрит."""
    a, b = T0("s11"), T1("s11")
    P = PL.corridor(t, tod="day", v=1, number="")
    A = P["a"]
    o = [P["svg"]]
    bx, by = A["bench"]
    f = dstand(bx + 300, t, "proud82", "d82_hold", k=.92, flip=False)
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["hold"]
    from studio_props import paper as SP
    o.append(SP.folder(wx + 20, wy + 10 - 20 * bump(t, W(50), .05, .3), 1.0, label="ДИПЛОМ", rot=-4))
    o.append(fx.sparks(wx + 20, wy - 80, t, W(50), dur=.8, k=.9))
    o.append(cat(bx - 120, by - 230, .55, t, dict(look=(.8, -.3), smile=.5)))
    layout.prop("папка ДИПЛОМ", (wx - 160, wy - 140, wx + 200, wy + 140), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 40, hy + 360, 1.2 + .05 * u, 0, t=t)


def board_bars(t, g_u, r_u, x0=200, y0=560, w=700):
    """Доска на стене: две полосы — зелёная «обещали» и красная «на самом деле» (растут по g_u, r_u)."""
    o = shape(lib.rrect(x0 - 40, y0 - 60, x0 + w + 40, y0 + 380, 18), "#f7f4ea", "", w=6, seed=900)
    o += shape(lib.rect_pts(x0 - 52, y0 - 72, x0 + w + 52, y0 - 56), "#8a6038", "", w=3, seed=901)
    gw = 300 * ease_out(clamp(g_u))
    rw = 450 * ease_out(clamp(r_u))
    if gw > 4:
        o += shape(lib.rrect(x0, y0 + 40, x0 + gw, y0 + 130, 12), "#6f9a5a", "", w=4, seed=902)
    if rw > 4:
        o += shape(lib.rrect(x0, y0 + 190, x0 + rw, y0 + 280, 12), "#e2453a", "", w=4, seed=903)
    return o


def frame_s12(t):
    """«В среднем они управились»: доска с двумя полосами, Дима у доски рисует их маркером, кот на скамье."""
    a, b = T0("s12"), T1("s12")
    P = PL.corridor(t, tod="day", v=2, number="")
    o = [P["svg"]]
    g_u, r_u = ramp(t, a + .1, .6), ramp(t, W(54) - .1, 1.2)
    o.append(board_bars(t, g_u, r_u))
    rw = 450 * ease_out(clamp(r_u))
    f = pose.reach(lambda arms: dstand(730, t, "focus", "d82_rest", k=.82, flip=True, arms=arms), n=(200 + max(rw, 300 * ease_out(g_u)) + 10, 820))
    o.append(f["svg"])
    o.append(cat(130, FLR, .5, t, dict(look=(.6, -.6), smile=.3, tail=10 * math.sin(t * 4))))
    layout.prop("доска с полосами", (160, 500, 940, 940))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1000, .94 + .03 * u, 0, t=t)


def frame_s13(t):
    """«в полтора раза позже, чем обещали себе»: красная полоса перерастает зелёную вдвое, штамп ПОЗЖЕ, Дима хватается за голову."""
    a, b = T0("s13"), T1("s13")
    P = PL.corridor(t, tod="day", v=2, number="")
    o = [P["svg"]]
    o.append(board_bars(t, 1.0, 1.0 + 0 * t))
    o.append(fx.stamp(t, W(60), "ПОЗЖЕ", 420, 690, 80))
    layout.add("text", (270, 640, 570, 740), "ПОЗЖЕ")
    f = dstand(820, t, "scared", "d82_hold", k=.88, flip=True, head_add=.05 * math.sin(t * 12))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx + 70, hy - 10, t, W(60), dur=1.2, k=1.1))
    layout.prop("доска с полосами", (160, 500, 940, 940), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(60), 8)
    return view("".join(o), 600 + dx, 920 + dy, 1.12 + .05 * u, 0, t=t)


def frame_s14(t):
    """«Поэтому теперь Дима умножает свою оценку на два»: день, Дима за столом пишет на листке, «×2» выскакивает, кот трогает лапой."""
    a, b = T0("s14"), T1("s14")
    P, A, o = day_study(t)
    dx_, ty = A["desk"][0], A["desk_top"]
    ph = t * 6
    f = sit_dima(P, t, "focus", k=.78, arms={"n": ("ik", (dx_ - 170 + 14 * math.sin(ph), ty - 30), -1),
                                            "f": ("ik", (dx_ - 230, ty - 26), -1)})
    o.append(f["svg"])
    o.append(PR.paper(dx_ - 160, ty - 14, 1.0, w=150, h=200, seed=41, kind="blank", sy=.4))
    st = dict(look=(-.7, .4), smile=.8, perk=1.0)
    st.update(pose.paw(dx_ + 200, ty - 4, .55, (dx_ + 20, ty - 360)))
    o.append(cat(dx_ + 200, ty - 4, .55, t, st))
    if t >= W(71):
        o.append(fx.spring_in(text("×2", 0, 0, 220, fill="#e2453a", stroke="#111", sw=14), dx_ + 10, ty - 380, t, W(71)))
        layout.add("text", (dx_ - 120, ty - 520, dx_ + 140, ty - 330), "×2")
    hx, hy = f["head"]
    o.append(fx.idea(hx, hy - 230, t, W(67), dur=1.4, k=.9))
    layout.prop("стол со знаком ×2", (dx_ - 250, ty - 520, dx_ + 300, ty + 20), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1000, 1.08 + .05 * u, 0, t=t)


def frame_s15(t):
    """«и начинает в тот же день с одной страницы»: Дима пишет за ноутбуком, клетка календаря светится, выскакивает один лист."""
    a, b = T0("s15"), T1("s15")
    P = PL.study(t, tod="day", v=SV, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(calendar_wall(dx_ - 40, 620, .5, t, glow=ramp(t, W(74), .4)))
    o.append(laptop_on(P, t, glow=.4, lines=.0))
    f = sit_dima(P, t, "calm_smile", k=.78, arms=typing_arms(P, t, .8))
    o.append(f["svg"])
    if t >= W(79):
        o.append(fx.spring_in(PR.paper(0, 0, 1.4, w=150, h=200, seed=42, kind="lines"), dx_ + 260, ty - 200, t, W(79)))
    o.append(cat(dx_ + 280, FLR, .55, t, dict(look=(-.8, -.6), smile=.8, tail=14 * math.sin(t * 3))))
    layout.prop("ноутбук и календарь", (dx_ - 250, 400, dx_ + 300, ty + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 980, 1.05 + .05 * u, 0, t=t)


def coursework(x, y, k, rot=0.0):
    """Сшитая курсовая: синяя обложка, белый срез листов, чёрная пружина слева."""
    o = shape(lib.rect_pts(-120, -160, 130, 160), "#fbf8f1", "", w=3, seed=850)
    o += shape(lib.rect_pts(-130, -170, 120, 150), "#4f7bb0", blob(lib.rect_pts(-60, -110, 70, -70), "#f7f1e3"), w=4.4, seed=851)
    for j in range(9):
        o += shape(ellipse_pts(-130, -150 + 34 * j, 12, 8, 8), "#2a2d36", "", w=2, seed=860 + j)
    return tf(o, x, y, k, rot)


def frame_s16(t):
    """«Курсовая сдана без бессонной ночи»: коридор утром, Дима выходит из аудитории и поднимает курсовую, искры."""
    a, b = T0("s16"), T1("s16")
    P = PL.corridor(t, tod="morning", v=0, ajar=.8, number="")
    A = P["a"]
    o = [P["svg"]]
    dxd = A["door"][0]
    up = ease_out(ramp(t, a, .4))
    f = pose.reach(lambda arms: dstand(dxd - 330, t, "laugh82", "d82_rest", k=.88, arms=arms), n=(dxd - 110, 760 - 80 * up))
    o.append(f["svg"])
    wx, wy = f["wrist"]["n"]
    o.append(coursework(wx + 100, wy - 90, .85, rot=8 * math.sin(t * 5)))
    o.append(fx.sparks(wx, wy - 200, t, W(82), dur=1.0, k=1.1, seed=4))
    o.append(cat(dxd - 640, FLR, .55, t, dict(look=(.8, -.5), smile=1.0, legs=.4 * bump(t, W(82), .05, .3))))
    layout.prop("курсовая", (wx - 140, wy - 300, wx + 160, wy + 60))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dxd - 360, 1000, 1.05 + .05 * u, 0, t=t)


def frame_s17(t):
    """«а кот спит на распечатке»: днём кот клубком спит на стопке листов на столе, Дима с кружкой улыбается рядом, zzz."""
    a, b = T0("s17"), T1("s17")
    P = PL.study(t, tod="day", v=SV, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(PR.paper_stack(dx_ + 20, ty - 4, 1.4, n=6, seed=51, mess=.15))
    o.append(CT.curl(dx_ + 20, ty - 30, .62, dict(sleep=1.0), t))
    o.append(fx.zzz(dx_ - 40, ty - 200, t, a + .1, k=1.0))
    f = dstand(dx_ - 380, t, "calm_smile", "d82_mug", k=.86)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.2, col="red", coffee=True, steam=1.0, t=t))
    layout.item("кружка", (mx - 60, my - 40, mx + 90, my + 110))
    layout.prop("кот на распечатке", (dx_ - 180, ty - 200, dx_ + 220, ty + 10))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 160, 980, 1.12 + .05 * u, 0, t=t)


def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима и кот."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если ты тоже всегда думаешь, что успеешь»: день, Дима за столом спокойно пишет, кот на столе показывает лапой на зрителя."""
    a, b = T0("s19"), T1("s19")
    P = PL.study(t, tod="day", v=SV, laptop=False)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    dx_, ty = A["desk"][0], A["desk_top"]
    o.append(laptop_on(P, t, glow=.3, lines=0))
    f = sit_dima(P, t, "calm_smile", k=.78, arms=typing_arms(P, t, .6))
    o.append(f["svg"])
    st = dict(look=(0, .2), smile=1.0, perk=1.0, paw=ramp(t, a + .2, .3), paw_dx=.3)
    o.append(cat(dx_ + 250, ty - 4, .6, t, st))
    layout.prop("кот на столе", (dx_ + 110, ty - 260, dx_ + 400, ty))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 1000, 1.08 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
