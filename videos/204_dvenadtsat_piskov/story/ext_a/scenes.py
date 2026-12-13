"""Рилс 204 «12 ПИСКОВ ЗА ЧАС» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: комната со столом (вечер — боль, день — решение), рядом со столом тумба с ящиком (на ней сидит кот, в
ящик ложится телефон); коридор университета Флориды с пальмой и стол задания там же. Уведомления — круглые значки
без букв (конверт, чат, колокольчик, трубка); на экране только «×12» из речи."""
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
SV = 0                        # комната со столом: стол справа, стул слева, окно справа
LX = 30                       # ноутбук у середины стола
TB = (1040, FLR)              # тумба с ящиком справа от стола: низ по центру
TBW, TBH = 240, 380
RED = "#e2453a"


# ───────────── общие помощники ─────────────
def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def drop_hero():
    layout.REG["world"][:] = [q for q in layout.REG["world"] if q["kind"] != "hero"]


def glyph(kind, r):
    """Белый значок внутри круга радиуса r (центр 0,0), без букв."""
    s = r / 50.0
    if kind == "msg":           # конверт
        return (f'<rect x="{-28 * s:.1f}" y="{-19 * s:.1f}" width="{56 * s:.1f}" height="{38 * s:.1f}" rx="{4 * s:.1f}" fill="#fff" stroke="#111" stroke-width="{3 * s:.1f}"/>'
                f'<path d="M{-27 * s:.1f} {-17 * s:.1f} L0 {4 * s:.1f} L{27 * s:.1f} {-17 * s:.1f}" fill="none" stroke="#111" stroke-width="{3.4 * s:.1f}"/>')
    if kind == "chat":          # пузырь чата
        return (f'<path d="M{-28 * s:.1f} {-20 * s:.1f} h{56 * s:.1f} v{32 * s:.1f} h{-34 * s:.1f} l{-14 * s:.1f} {12 * s:.1f} v{-12 * s:.1f} h{-8 * s:.1f} Z" '
                f'fill="#fff" stroke="#111" stroke-width="{3 * s:.1f}" stroke-linejoin="round"/>'
                + "".join(f'<circle cx="{(-14 + 14 * i) * s:.1f}" cy="{-4 * s:.1f}" r="{4 * s:.1f}" fill="#111"/>' for i in range(3)))
    if kind == "bell":          # колокольчик
        return (f'<path d="M{-22 * s:.1f} {14 * s:.1f} q{4 * s:.1f} {-6 * s:.1f} {4 * s:.1f} {-20 * s:.1f} q0 {-20 * s:.1f} {18 * s:.1f} {-20 * s:.1f} '
                f'q{18 * s:.1f} 0 {18 * s:.1f} {20 * s:.1f} q0 {14 * s:.1f} {4 * s:.1f} {20 * s:.1f} Z" fill="#fff" stroke="#111" stroke-width="{3 * s:.1f}"/>'
                f'<circle cx="0" cy="{20 * s:.1f}" r="{6 * s:.1f}" fill="#fff" stroke="#111" stroke-width="{3 * s:.1f}"/>')
    if kind == "call":          # трубка
        return (f'<path d="M{-22 * s:.1f} {-20 * s:.1f} q{-6 * s:.1f} {26 * s:.1f} {22 * s:.1f} {42 * s:.1f} l{10 * s:.1f} {-10 * s:.1f} l{-12 * s:.1f} {-10 * s:.1f} '
                f'l{-6 * s:.1f} {6 * s:.1f} q{-12 * s:.1f} {-8 * s:.1f} {-16 * s:.1f} {-20 * s:.1f} l{6 * s:.1f} {-6 * s:.1f} l{-8 * s:.1f} {-12 * s:.1f} Z" '
                f'fill="#fff" stroke="#111" stroke-width="{3 * s:.1f}" stroke-linejoin="round"/>')
    if kind == "heart":
        return (f'<path d="M0 {20 * s:.1f} C{-34 * s:.1f} {-2 * s:.1f} {-20 * s:.1f} {-30 * s:.1f} 0 {-12 * s:.1f} C{20 * s:.1f} {-30 * s:.1f} {34 * s:.1f} {-2 * s:.1f} 0 {20 * s:.1f} Z" '
                f'fill="#fff" stroke="#111" stroke-width="{3 * s:.1f}"/>')
    return ""


KINDS = (("msg", "#4f7bb0"), ("chat", "#2f9a4a"), ("bell", "#f2a33a"), ("call", RED), ("heart", "#d0508a"))


def notif(x, y, r, i, u=1.0, dot=False):
    """Значок уведомления: цветной круг с белым значком (i — вид по кругу); u — выскок (0…1, с перелётом)."""
    if u <= .01:
        return ""
    kind, col = KINDS[i % len(KINDS)]
    o = f'<circle cx="0" cy="0" r="{r:.1f}" fill="{col}" stroke="#111" stroke-width="{max(3.0, r * .09):.1f}"/>' + glyph(kind, r * .78)
    if dot:
        o += f'<circle cx="{r * .72:.1f}" cy="{-r * .72:.1f}" r="{r * .3:.1f}" fill="{RED}" stroke="#111" stroke-width="{max(2.5, r * .06):.1f}"/>'
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({u:.3f})">{o}</g>'


def popu(t, t0, d=.28):
    """Выскок с перелётом 0 → 1.15 → 1."""
    if t < t0:
        return 0.0
    q = clamp((t - t0) / d)
    return ease_out(q) * (1 + .18 * math.sin(math.pi * q))


def buzz_arcs(x, y, r, t, amp=1.0, col="#e2453a"):
    """Дуги вибрации по бокам (( )) — мигают."""
    if amp <= .02:
        return ""
    o = []
    for side in (-1, 1):
        for j in range(2):
            rr = r + 34 * j
            op = amp * (.85 - .3 * j) * (.55 + .45 * math.sin(t * 40 + j))
            sweep = 1 if side > 0 else 0
            o.append(f'<path d="M{x + side * rr * .55:.1f} {y - rr * .8:.1f} A{rr:.1f} {rr:.1f} 0 0 {sweep} {x + side * rr * .55:.1f} {y + rr * .8:.1f}" '
                     f'fill="none" stroke="{col}" stroke-width="9" stroke-linecap="round" opacity="{max(0.0, op):.2f}"/>')
    return "".join(o)


def jit(t, amp):
    """Дрожь телефона от вибрации (x, y, поворот)."""
    return amp * 6 * math.sin(t * 71), amp * 4 * abs(math.sin(t * 53)), amp * 5 * math.sin(t * 61)


def desk_phone(x, y, k=1.1, t=0.0, buzz=0.0, glow=0.0, icon=None):
    """Телефон стоит на столе экраном к зрителю (прислонён); (x, y) — точка стола под ним; buzz — дрожит и
    подпрыгивает, glow — экран горит, icon — номер значка на экране."""
    jx, jy, jr = jit(t, buzz)
    kk = .5 * k
    cy = y - 124 * kk
    scr = PR.mix("#1c2233", "#3b5a9a", clamp(glow))
    inner = notif(0, -10, 40, icon, 1.0, dot=True) if icon is not None else ""
    o = blob(ellipse_pts(x + 20 * kk, y - 2, 90 * kk, 12, 12), "#1a1d24", .25)
    o += mini_phone(x + jx, cy - jy, kk, -6 + jr, scr, inner)
    if glow > .05:
        o = PR.glow(x, cy, 200 * kk, .45 * glow, "#bcd8ff") + o
    return o + buzz_arcs(x + jx, cy - jy, 150 * kk, t, buzz)


def big_phone(x, y, k, rot=0.0, screen="#2d3770", inner="", lit=0.0):
    """Телефон экраном к зрителю (вставки): mini_phone + свечение."""
    o = mini_phone(x, y, k, rot, screen, inner)
    if lit > .01:
        o = PR.glow(x, y, 260 * k, .5 * lit, "#bcd8ff") + o
    return o


def spread_notifs(cx, cy, t, t0, n, rx, ry, r, seed=0, rot=0.0):
    """n значков разом по эллипсу вокруг (cx, cy), выскакивают на t0 с разбросом 0,05 с."""
    o = []
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        u = popu(t, t0 + .02 * ((i * 7 + seed) % 5))
        bob = 6 * math.sin(t * 5 + i)
        o.append(notif(cx + rx * math.cos(a), cy + ry * math.sin(a) + bob, r, i + seed, u))
    return "".join(o)


def float_notifs(x, y, t, times, r=52, seed=0, rise=170.0, life=1.1):
    """Значки поднимаются над телефоном и тают (каждый — свой писк в times)."""
    o = []
    for j, tq in enumerate(times):
        if t < tq or t > tq + life:
            continue
        q = (t - tq) / life
        u = popu(t, tq) * (1 - clamp((q - .75) / .25))
        sx = -20 - ((j * 53 + seed) % 4) * 50
        o.append(notif(x + sx, y - 60 - rise * ease_out(q), r, j + seed, u))
    return "".join(o)


# ───────────── комната со столом и тумбой ─────────────
def tumba(x, y, t, out=0.0, inner="", seed=0):
    """Тумба с двумя ящиками (низ по центру (x, y)); верхний ящик выдвигается (out), inner — что в нём."""
    x0, x1, y0 = x - TBW / 2, x + TBW / 2, y - TBH
    o = [blob(ellipse_pts(x, y, TBW * .6, 14, 14), "#1a1d24", .25)]
    o.append(shape(lib.rect_pts(x0, y0, x1, y), "#b07a48", blob(lib.rect_pts(x1 - 26, y0, x1, y), "#8a5a32"), w=5, seed=880 + seed))
    o.append(shape(lib.rect_pts(x0 - 12, y0 - 18, x1 + 12, y0 + 4), "#c48d58", "", w=4.5, seed=883 + seed))
    o.append(PR.drawer(x, y - 90, w=TBW - 50, h=110, out=0.0, seed=4))
    o.append(PR.drawer(x, y0 + 100, w=TBW - 50, h=110, out=out, seed=5, inner=inner))
    PL._dec("тумба с ящиком", (x0 - 12, y0 - 18, x1 + 12, y))
    return "".join(o)


def drawer_inner_phone():
    return PR.phone_flat(0, 0, .7, rot=10, face_down=True, seed=9)


def room(t, tod="evening"):
    P = PL.study(t, tod=tod, v=SV, laptop=False, lamp=1.0)
    P["a"] = dict(P["a"])
    P["a"]["chair"] = (P["a"]["chair"][0] - 10, P["a"]["chair"][1])
    o = [P["svg"]]
    if tod == "evening":
        o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .2))
        o.append(PR.glow(P["a"]["desk"][0] + 230, P["a"]["desk_top"] - 160, 420, .5, "#ffd58a"))
    else:
        o.append(P["fg"])
    o.append(chair(P["a"]["chair"][0], P["a"]["chair"][1], 1.0))
    return P, P["a"], o


def PHX(A):
    """Место телефона на столе: справа от ноутбука, у тумбы с котом."""
    return A["desk"][0] + 250, A["desk_top"] - 4


def laptop_on(A, t, glow=.8, lines=.6, checks=0.0):
    lx, ty = A["desk"][0] + LX, A["desk_top"]
    o = PR.laptop(lx, ty - 10, .62, open_=1.0, screen="page", lines=lines, t=t, seed=3, glow=glow)
    if checks > 0:
        for i in range(3):
            u = clamp(checks * 3 - i)
            if u > 0:
                o += PR.check_mark(lx - 30 + 40 * i, ty - 120 - 10 * (i % 2), .9, u, seed=40 + i)
    return o


def keys(A):
    lx, ty = A["desk"][0] + LX, A["desk_top"]
    return lx - 40, ty - 34


def typing(A, t, fast=1.0):
    kx, ky = keys(A)
    ph = t * 14 * fast
    return ((kx + 10 + 22 * math.sin(ph), ky - 10 * abs(math.sin(ph * 1.3))),
            (kx - 70 + 20 * math.sin(ph + 1.7), ky - 2 - 9 * abs(math.sin(ph * 1.1 + .5))))


def sitter(A, t, expr="focus", n=None, f=None, k=.8, head_add=0.0, lean=.12, dx=0.0, drop=0.0):
    """Дима на стуле у стола; n, f — цели рук (ближней, дальней)."""
    cx_, cy_ = A["chair"]
    x, hip = cx_ + dx, cy_ - 10 - drop
    feet = people.sit_kw(x, hip, k)["feet"]
    tn, tf_ = typing(A, t)
    n = n or tn
    f = f or tf_
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add, lean_add=lean, arms=arms),
                      n=n, f=f)


def head_of(A, t, **kw):
    n0 = len(layout.REG["world"])
    f = sitter(A, t, **kw)
    del layout.REG["world"][n0:]
    return f["head"]


def cat_on_tumba(t, st, k=.5, hop=0.0):
    x, y = TB
    return cat(x - 10, y - TBH - 14 - 60 * hop, k, t, st)


def cat_box(k=.5):
    x, y = TB
    yy = y - TBH - 14
    return (x - 10 - 154 * k, yy - 387 * k, x - 10 + 232 * k, yy)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер: Дима печатает, телефон у локтя пищит, подпрыгивает, над ним выскакивают значки; Дима вздрагивает и
    отдёргивает руки; кот на тумбе подскакивает."""
    P, A, o = room(t, "evening")
    o.append(tumba(*TB, t))
    o.append(laptop_on(A, t, glow=.7, lines=.6))
    px, py = PHX(A)
    jump = bump(t, HIT, .04, .3)
    flinch = clamp((t + .25) / .35)
    kx, ky = keys(A)
    hx, hy = head_of(A, t, expr="surprise")
    n = (kx - 20 - 60 * flinch, ky - 60 - 120 * flinch)
    f_ = (kx - 90 - 30 * flinch, ky - 30 - 90 * flinch)
    fig = sitter(A, t, "surprise" if t > -0.1 else "focus", n=n, f=f_, head_add=.05 * flinch, lean=.02 - .12 * flinch, drop=12 * jump)
    o.append(fig["svg"])
    o.append(desk_phone(px, py, 1.25, t, buzz=1.0, glow=.9, icon=1))
    o.append(float_notifs(px, py - 40, t, (-.9, -.45, 0.0, .35, .7, 1.05, 1.4), r=50, seed=0))
    cst = dict(look=(-.9, .2), perk=1.0, tilt=6 * math.sin(t * 5), legs=.6 * jump, tail=22 * math.sin(t * 7), smile=0.0)
    o.append(cat_on_tumba(t, cst, k=.58, hop=jump))
    if mark:
        layout.prop("Дима с телефоном", camera.union([hero_box(), (px - 140, py - 330, px + 140, py + 40)]))
    return "".join(o)


HOOK_CAM = (700, 990, 1.24)


def frame_s01(t):
    """ХУК: телефон пищит и прыгает, Дима вздрагивает, кот подскакивает."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── боль ─────────────
def table_bg(col="#a8774a", wall="#e9d6b8"):
    o = [PL.wall(wall, "#8a6038", seed=310)]
    o.append(rect(-1400, 1180, 2600, 2900, col))
    o.append(line([(-1400, 1180), (2600, 1180)], 5, seed=34))
    return "".join(o)


def lock_screen(n_cards, t, t0s=None, big=None):
    """Экран телефона (локальные координаты mini_phone, экран −60…60 × −112…112): карточки-уведомления значками."""
    o = []
    for i in range(n_cards):
        u = 1.0 if not t0s else popu(t, t0s[i])
        if u <= 0:
            continue
        yy = -80 + 52 * i
        o.append(f'<g transform="translate(0 {yy}) scale({u:.3f})"><rect x="-52" y="-22" width="104" height="44" rx="10" fill="#f6f3ea" stroke="#111" stroke-width="2.5"/></g>')
        o.append(notif(-30, yy, 15 * u, i))
    if big:
        o.append(big)
    return "".join(o)


def frame_s02(t):
    """«час, а телефон пискнул двенадцать раз»: телефон крупно на столе дрожит, на «двенадцать» разом выскакивают 12
    значков по кругу, сбоку «×12»; рука Димы на клавиатуре внизу справа."""
    a, b = T0("s02"), T1("s02")
    o = [table_bg()]
    o.append(PR.glow(540, 1100, 700, .3, "#ffe9c0"))
    buzz = .3 + .7 * clamp((t - W(7) + .05) / .1)
    jx, jy, jr = jit(t, buzz)
    px, py = 400 + jx, 1150 - jy
    pulses = [W(6) + .05, W(7)]
    inner = lock_screen(4, t, [a + .05, a + .2, pulses[0], pulses[1]])
    o.append(big_phone(px, py, 2.4, -6 + jr, "#2d3770", inner, lit=1.0))
    o.append(buzz_arcs(px, py, 360, t, buzz))
    o.append(spread_notifs(px, py - 20, t, W(8), 12, 330, 450, 60, seed=1, rot=-.3))
    o.append(fx.sparks(px, py - 400, t, W(8), dur=.9, k=1.0, seed=2))
    hit = bump(t, W(8), .05, .3)
    if t >= W(8):
        o.append(text("×12", 870, 1180, 160 * (1 + .25 * hit), fill="#FFD23F"))
    layout.prop("телефон", (px - 200, py - 340, px + 200, py + 340))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(8), 9)
    return view("".join(o), 540 + dx, 1110 + dy, 1.0 + .07 * u, -1.0 * u, bg="#e9d6b8", t=t)


def frame_s03(t):
    """«Он даже не брал его»: Дима упрямо печатает, глядя в ноутбук, телефон у локтя пищит и прыгает, Дима косится,
    пот; кот на тумбе смотрит на телефон."""
    a, b = T0("s03"), T1("s03")
    P, A, o = room(t, "evening")
    o.append(tumba(*TB, t))
    o.append(laptop_on(A, t, glow=.7, lines=.7))
    px, py = PHX(A)
    beeps = (a + .05, W(13), W(14) + .1)
    buzz = max(bump(t, q, .03, .45) for q in beeps)
    tn, tf_ = typing(A, t, 1.3)
    fig = sitter(A, t, "squint82", n=tn, f=tf_, head_add=-.03, lean=.16)
    o.append(fig["svg"])
    hx, hy = fig["head"]
    o.append(desk_phone(px, py, 1.1, t, buzz=buzz, glow=.4 + .5 * buzz))
    o.append(float_notifs(px, py - 40, t, beeps, r=48, seed=2))
    o.append(fx.sweat(hx - 70, hy - 40, t, W(13), dur=1.0, k=1.0))
    o.append(cat_on_tumba(t, dict(look=(-.9, .3), perk=1.0, smile=0.0, tail=14 * math.sin(t * 4))))
    layout.prop("Дима и телефон", camera.union([hero_box(), (px - 120, py - 260, px + 120, py + 40)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 690 - 20 * u, 1010, 1.38 + .05 * u, 0, t=t)


def frame_s04(t):
    """«а к концу часа не сделал и половины»: по пояс — Дима держит перед собой лист дел, отмечена одна галочка из
    четырёх; на «половины» лист вздрагивает, Дима морщится, пот; часы на стене."""
    a, b = T0("s04"), T1("s04")
    P, A, o = room(t, "evening")
    o.append(laptop_on(A, t, glow=.5, lines=.7))
    hh, mm = PR.clock_hm(7, 0)
    o.append(PR.clock(150, 700, 90, hh, mm, seed=6))
    raise_ = ease_out(ramp(t, a, .35))
    shk = bump(t, W(22), .04, .35)
    hx, hy = head_of(A, t, expr="wince")
    sx, sy = hx + 210, hy + 330 - 140 * raise_
    fig = sitter(A, t, "wince" if t > W(20) else "glassy", n=(sx - 20, sy + 60), f=(sx + 120, sy + 40), head_add=-.04, lean=.05)
    o.append(fig["svg"])
    hx, hy = fig["head"]
    rot = -6 + 5 * math.sin(t * 30) * shk
    o.append(PR.checklist(sx + 50, sy - 60, 2.3, rot=rot, checks=1, seed=7))
    o.append(fx.sweat(hx - 80, hy - 30, t, W(20), dur=1.6, k=1.1))
    layout.prop("лист дел", (sx + 50 - 165, sy - 60 - 220, sx + 50 + 165, sy - 60 + 220))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(22), 7)
    return view("".join(o), (hx + sx) / 2 + 40 + dx, hy + 220 + dy, 1.7 + .08 * u, 0, t=t)


def frame_s05(t):
    """«Знаешь, почему даже»: кот на тумбе встаёт к зрителю, «?» над ним; Дима поворачивается к коту."""
    a, b = T0("s05"), T1("s05")
    P, A, o = room(t, "evening")
    o.append(tumba(*TB, t))
    o.append(laptop_on(A, t, glow=.6, lines=.7))
    px, py = PHX(A)
    o.append(desk_phone(px, py, 1.1, t, buzz=0.0, glow=.6, icon=0))
    kx, ky = keys(A)
    fig = sitter(A, t, "look_cat74", n=(kx - 30, ky + 4), f=(kx - 100, ky + 2), head_add=.04, lean=-.04)
    o.append(fig["svg"])
    hop = bump(t, W(24), .05, .3)
    st = dict(look=(-.1, 0.0), perk=1.0, smile=.8, tilt=8 * ease_io(ramp(t, W(24), .3)), legs=.4 * hop, tail=16 * math.sin(t * 4))
    o.append(cat_on_tumba(t, st, k=.74, hop=hop * .5))
    cx0, cy0, cx1, cy1 = cat_box(.74)
    o.append(fx.question((cx0 + cx1) / 2, cy0 - 90, t, W(24) - .1, dur=2.0, k=1.0))
    layout.prop("кот и Дима", camera.union([hero_box(), cat_box(.74)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 760 + 20 * u, 1010, 1.16 + .05 * u, 0, t=t)


def paw_in(tip, t, seed=0):
    """Чёрная лапа кота входит справа снизу, подушечки у tip."""
    tx, ty = tip
    o = shape(lib.band([(tx + 700, ty + 560), (tx + 380, ty + 280), (tx + 70, ty + 50)], 250, 190), "#23242b", "", w=5, seed=6100 + seed)
    o += shape(ellipse_pts(tx + 20, ty + 10, 112, 90, 18), "#23242b", "", w=5, seed=6102 + seed)
    for i in range(4):
        o += blob(ellipse_pts(tx - 62 + 38 * i, ty - 30 + 10 * abs(i - 1.5), 17, 14, 10), "#f2a7b5")
    o += blob(ellipse_pts(tx + 2, ty + 26, 40, 28, 14), "#f2a7b5")
    return o


def frame_s06(t):
    """«непрочитанное сообщение сбивает?»: вставка — телефон экраном вверх, крупный конверт с красной точкой пульсирует;
    лапа кота входит справа и тычет в экран."""
    a, b = T0("s06"), T1("s06")
    o = [table_bg("#9b6c42", "#dfe6e9")]
    o.append(PR.glow(520, 1060, 650, .3, "#cfe3ff"))
    pulse = .5 + .5 * math.sin(t * 9)
    hit = bump(t, W(27), .05, .35)
    inner = notif(0, -10, 44 + 4 * hit, 0, 1.0) + f'<circle cx="34" cy="-44" r="{14 + 4 * pulse + 6 * hit:.1f}" fill="{RED}" stroke="#111" stroke-width="3"/>'
    px, py = 470, 1110
    gl = bump(t, W(28), .03, .25)
    o.append(big_phone(px + 8 * gl * math.sin(t * 60), py, 2.6, -5, "#2d3770", inner, lit=.6 + .4 * pulse))
    poke = ease_out(ramp(t, a + .3, .4)) - .3 * bump(t, W(28), .04, .2)
    tip = (px + 120 + 380 * (1 - poke), py + 40 + 300 * (1 - poke))
    o.append(paw_in(tip, t))
    layout.prop("телефон", (px - 200, py - 340, px + 200, py + 340))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(28), 8)
    return view("".join(o), 540 + dx, 1080 + dy, 1.0 + .08 * u, .8 * u, bg="#dfe6e9", t=t)


def pie(x, y, r, a0, a1, col="#FFD23F"):
    p0 = (x + r * math.cos(a0), y + r * math.sin(a0))
    p1 = (x + r * math.cos(a1), y + r * math.sin(a1))
    big = 1 if (a1 - a0) > math.pi else 0
    return (f'<path d="M{x:.1f} {y:.1f} L{p0[0]:.1f} {p0[1]:.1f} A{r:.1f} {r:.1f} 0 {big} 1 {p1[0]:.1f} {p1[1]:.1f} Z" '
            f'fill="{col}" stroke="#111" stroke-width="5" stroke-linejoin="round"/>')


SEG = math.pi / 3                 # шар внимания — шесть долек, улетает одна (снизу справа, к телефону)


def attention_ball(x, y, k, gone=0.0, t=0.0):
    """Светящийся шар внимания из шести долек над головой; gone — одной дольки (снизу справа) нет."""
    r = 80 * k
    o = PR.glow(x, y, 170 * k, .55, "#fff1a8")
    for i in range(6):
        if gone > 0 and i == 0:
            continue
        o += pie(x, y, r, i * SEG, (i + 1) * SEG, ("#FFD23F", "#ffe066")[i % 2])
    return o


def slice_svg(x, y, k, rot=0.0):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">{pie(0, 0, 80 * k, 0, SEG)}</g>'


def frame_s07(t):
    """«Писк забирает кусочек внимания»: над головой Димы светящийся шар; на «Писк» телефон пищит, на «кусочек» кусок
    отрывается и по дуге улетает в телефон, экран вспыхивает."""
    a, b = T0("s07"), T1("s07")
    P, A, o = room(t, "evening")
    o.append(tumba(*TB, t))
    o.append(laptop_on(A, t, glow=.6, lines=.7))
    px, py = PHX(A)
    buzz = bump(t, W(29), .03, .5)
    fly = ease_io(ramp(t, W(31), .55))
    land = bump(t, W(31) + .55, .03, .35)
    hx, hy = head_of(A, t, expr="puzzled82")
    bx, by = hx + 20, hy - 270
    fig = sitter(A, t, "puzzled82" if t < W(31) else "glance73", head_add=.06 * fly, lean=.1)
    o.append(fig["svg"])
    o.append(desk_phone(px, py, 1.1, t, buzz=buzz, glow=.3 + .7 * max(buzz, land)))
    o.append(attention_ball(bx, by, 1.2, gone=1.0 if t >= W(31) else 0.0, t=t))
    if t >= W(31):
        sx = bx + 30 + (px - bx - 30) * fly
        sy = by + (py - 60 - by) * fly - 220 * math.sin(math.pi * fly)
        if fly < 1:
            o.append(slice_svg(sx, sy, 1.2 * (1 - .4 * fly), rot=200 * fly))
            o.append(PR.speed_arcs(sx - 40, sy, .8, .8, t, seed=7, n=3))
    o.append(fx.sparks(px, py - 60, t, W(31) + .5, dur=.7, k=.8, seed=4))
    o.append(cat_on_tumba(t, dict(look=(-.9, -.6 + .9 * fly), perk=1.0, smile=0.0, tail=14 * math.sin(t * 4))))
    layout.prop("Дима и шар внимания", camera.union([hero_box(), (bx - 120, by - 120, bx + 120, by + 120), (px - 100, py - 80, px + 100, py + 30)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 650, 980, 1.15 + .05 * u, 0, t=t)


def cloud(x, y, k, inner=""):
    pts = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        rr = 1.0 + .12 * math.sin(i * 2.3)
        pts.append((x + 210 * k * rr * math.cos(a), y + 135 * k * rr * math.sin(a)))
    o = shape(pts, "#ffffff", "", w=5, seed=8800)
    o += shape(ellipse_pts(x - 150 * k, y + 170 * k, 34 * k, 26 * k, 12), "#ffffff", "", w=4, seed=8801)
    o += shape(ellipse_pts(x - 200 * k, y + 230 * k, 18 * k, 14 * k, 10), "#ffffff", "", w=3.5, seed=8802)
    return o + inner


def frame_s08(t):
    """«и мысль уже не про дело, а про телефон»: облачко мысли над Димой: в нём ноутбук, на «телефон» облачко дёргается
    и в нём уже телефон со значком; Дима косится на телефон на столе."""
    a, b = T0("s08"), T1("s08")
    P, A, o = room(t, "evening")
    o.append(tumba(*TB, t))
    o.append(laptop_on(A, t, glow=.6, lines=.7))
    px, py = PHX(A)
    sw = t >= W(41)
    gl = bump(t, W(41), .03, .3)
    o.append(desk_phone(px, py, 1.1, t, buzz=.0, glow=.3 + .6 * gl, icon=1 if sw else None))
    hx, hy = head_of(A, t, expr="glance73")
    fig = sitter(A, t, "side_eye" if t >= W(38) else "focus", head_add=-.04 * ramp(t, W(38), .3), lean=.12)
    o.append(fig["svg"])
    hx, hy = fig["head"]
    cx, cy = hx + 170, hy - 330
    if sw:
        inner = big_phone(cx, cy, .62, -8, "#2d3770", notif(0, -10, 34, 1, 1.0, dot=True), lit=.6)
    else:
        inner = PR.laptop(cx, cy + 70, .5, open_=1.0, screen="page", lines=.8, t=t, seed=5, glow=.4)
    o.append(tf(cloud(0, 0, 1.0, tf(inner, -cx, -cy)), cx + 14 * gl * math.sin(t * 70), cy, 1.0 + .08 * gl))
    o.append(cat_on_tumba(t, dict(look=(-.9, -.4), perk=.6, smile=.2, tail=10 * math.sin(t * 3))))
    layout.prop("Дима и мысль", camera.union([hero_box(), (cx - 220, cy - 150, cx + 220, cy + 150)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(41), 6)
    return view("".join(o), 520 + dx, 930 + dy, 1.32 + .06 * u, 0, t=t)


# ───────────── исследование: Флорида ─────────────
def palm(x, y, k, t):
    """Пальма в кадке (знак Флориды)."""
    o = [shape(lib.rect_pts(x - 70 * k, y - 140 * k, x + 70 * k, y), "#c96f4a", blob(lib.rect_pts(x + 30 * k, y - 140 * k, x + 70 * k, y), "#a5553a"),
               w=5, seed=9100)]
    top = (x + 30 * k, y - 640 * k)
    o.append(line([(x, y - 140 * k), (x + 8 * k, y - 380 * k), top], 34 * k, "#8a6038", taper=.3, wmin=.5, seed=9101))
    for i in range(6):
        a = math.radians(-170 + i * 36 + 4 * math.sin(t * 2 + i))
        L = 260 * k
        ex, ey = top[0] + L * math.cos(a), top[1] + L * math.sin(a) * .6 + 60 * k
        mx, my = top[0] + L * .55 * math.cos(a), top[1] + L * .55 * math.sin(a) * .6 - 30 * k
        o.append(shape([top, (mx, my - 30 * k), (ex, ey), (mx, my + 20 * k)], ("#4f9a4a", "#3f8a3e")[i % 2], "", w=4, seed=9110 + i))
    PL._dec("пальма", (x - 270 * k, top[1] - 200 * k, x + 290 * k, y))
    return "".join(o)


def glasses(x, y, k):
    o = ""
    for s in (-1, 1):
        o += f'<circle cx="{x + s * 30 * k:.1f}" cy="{y:.1f}" r="{24 * k:.1f}" fill="#ffffff" fill-opacity=".25" stroke="#111" stroke-width="{6 * k:.1f}"/>'
    o += f'<line x1="{x - 6 * k:.1f}" y1="{y:.1f}" x2="{x + 6 * k:.1f}" y2="{y:.1f}" stroke="#111" stroke-width="{6 * k:.1f}"/>'
    return o


def clipboard(x, y, k, rot=0.0, u=0.0):
    o = shape(lib.rrect(-60, -80, 60, 80, 8), "#a8774a", "", w=4, seed=9200)
    o += shape(lib.rect_pts(-48, -64, 48, 72), "#fbf8f1", "", w=3, seed=9201)
    o += shape(lib.rrect(-24, -92, 24, -70, 5), "#9aa0aa", "", w=3, seed=9202)
    for i in range(3):
        if u * 3 > i:
            o += PR.check_mark(-10, -36 + 34 * i, .5, clamp(u * 3 - i), seed=9210 + i)
    return tf(o, x, y, k, rot)


def sci_cat(x, y, k, t, st, write=0.0):
    """Кот-учёный: очки и планшет в лапе."""
    o = cat(x, y, k, t, st)
    o += glasses(x - 12 * k / .6, y - 230 * k, k / .6)
    o += clipboard(x + 120 * k, y - 120 * k, k * 1.3, rot=-10 + 3 * math.sin(t * 9) * write)
    return o


def uni(t):
    P = PL.corridor(t, tod="day", v=1, number="")
    return P, P["a"], [P["svg"]]


def frame_s09(t):
    """«В Университете штата Флорида людям»: коридор университета, пальма в кадке; Дима входит с листом задания,
    кот-учёный в очках с планшетом поворачивается к нему."""
    a, b = T0("s09"), T1("s09")
    P, A, o = uni(t)
    o.append(palm(1060, FLR, 1.0, t))
    k = .84
    ph = (t - a) * 1.6
    x = 250 + 170 * (t - a)
    y = FLR - (people.LEG_LEN - 12) * k - 6
    wk = people.walk_kw(x, y, k, ph, "dima", stride=210.0, lift=50.0)
    sw = math.sin(2 * math.pi * ph)
    f = people.dima82(wk["hip"][0], wk["hip"][1], k, "wow82", "d82_rest", t=t, feet=wk["feet"],
                      arms={"f": ("ang", .18 + .3 * sw, .25), "n": ("ik", (wk["hip"][0] + 170, wk["hip"][1] - 120), -1)}, lean_add=.04)
    o.append(f["svg"])
    wx, wy = f["wrist"]["n"]
    o.append(PR.paper(wx + 50, wy - 40, 1.4, rot=-12, w=120, h=160, seed=3, kind="lines"))
    cx = 820
    turn = ease_out(ramp(t, W(45), .3))
    o.append(sci_cat(cx, FLR, .8, t, dict(look=(-.9 * turn, -.3), perk=1.0, smile=.7, tail=14 * math.sin(t * 4), legs=.3 * bump(t, W(45), .05, .3))))
    o.append(fx.sparks(1080, FLR - 700, t, W(45), dur=.8, k=.9, seed=5))
    layout.prop("Дима в университете", camera.union([hero_box(), (cx - 160, FLR - 300, cx + 200, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 30 * u, 1020, 1.08 + .04 * u, 0, t=t)


LAB_DESK = (620, FLR - 330)


def lab(t):
    """Коридор университета со столом задания: стол, стул, пальма."""
    P, A, o = uni(t)
    o.append(palm(1060, FLR, .9, t))
    dx_, ty = LAB_DESK
    o.append(PR.desk(dx_, ty, w=560, depth=100, leg_h=320, seed=21))
    o.append(chair(330, FLR - 240, 1.0))
    A2 = {"desk": LAB_DESK, "desk_top": ty, "chair": (330, FLR - 240)}
    return A2, o


def lab_sitter(A2, t, expr, n=None, f=None, head_add=0.0, lean=.12):
    sx, sy = A2["desk"][0] - 20, A2["desk_top"] - 10
    return sitter(A2, t, expr, n=n or (sx + 40 + 12 * math.sin(t * 16), sy - 10), f=f or (sx - 70, sy - 2), head_add=head_add, lean=lean)


def frame_s10(t):
    """«во время задания приходили сообщения и звонки»: Дима пишет за столом, телефон рядом: на «сообщения» вылетают
    конверты, на «звонки» экран зелёный и звонит волнами; кот-учёный в очках у стола записывает."""
    a, b = T0("s10"), T1("s10")
    A2, o = lab(t)
    dx_, ty = LAB_DESK
    o.append(PR.paper(dx_ - 10, ty - 8, 1.0, rot=-4, w=200, h=150, seed=4, kind="lines", sy=.5))
    fig = lab_sitter(A2, t, "focus" if t < W(51) else "nervous")
    o.append(fig["svg"])
    px, py = dx_ + 170, ty - 10
    call = t >= W(53)
    buzz = max(bump(t, W(51), .03, .4), bump(t, W(52), .03, .4), .8 * call)
    o.append(desk_phone(px, py, 1.1, t, buzz=buzz, glow=.4 + .6 * buzz))
    o.append(float_notifs(px, py - 40, t, (W(51), W(51) + .2, W(52)), r=50, seed=0))
    if call:
        o.append(notif(px, py - 190, 58 * (1 + .15 * math.sin(t * 20)), 3, popu(t, W(53))))
    cx = 990
    o.append(sci_cat(cx, FLR, .8, t, dict(look=(-.8, .1), perk=1.0, smile=.2, tail=12 * math.sin(t * 4)), write=1.0))
    layout.prop("Дима и телефон", camera.union([hero_box(), (px - 120, py - 260, px + 120, py + 30)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 1080, 1.08 + .05 * u, 0, t=t)


def frame_s11(t):
    """«Они не отвечали, но ошибок всё равно»: Дима ладонью отодвигает пищащий телефон, мотает головой и пишет дальше;
    кот-учёный ставит отметки в планшете."""
    a, b = T0("s11"), T1("s11")
    A2, o = lab(t)
    dx_, ty = LAB_DESK
    o.append(PR.paper(dx_ - 10, ty - 8, 1.0, rot=-4, w=200, h=150, seed=4, kind="lines", sy=.5))
    push = ease_io(ramp(t, a + .1, .5)) * (1 - ease_io(ramp(t, W(56) + .2, .4)))
    slide = ease_out(ramp(t, a + .3, .4))
    px, py = dx_ + 140 + 90 * slide, ty - 10
    buzz = .7 * (1 - slide) + .5 * bump(t, W(57), .03, .4)
    sx, sy = A2["desk"][0] - 20, A2["desk_top"] - 10
    n = (px - 70, py - 30) if push > .05 else (sx + 40 + 12 * math.sin(t * 16), sy - 10)
    shake_h = .05 * math.sin(t * 22) * bump(t, W(56), .05, .5)
    fig = lab_sitter(A2, t, "hmph81", n=n, head_add=shake_h)
    o.append(fig["svg"])
    o.append(desk_phone(px, py, 1.1, t, buzz=buzz, glow=.3 + .5 * buzz))
    cx = 990
    o.append(sci_cat(cx, FLR, .8, t, dict(look=(-.8, .3), perk=.8, smile=.0, tail=12 * math.sin(t * 4)), write=1.0))
    if t >= W(58):
        o.append(fx.question(cx + 40, FLR - 420, t, W(58), dur=1.0, k=.8))
    layout.prop("Дима отодвигает телефон", camera.union([hero_box(), (px - 120, py - 200, px + 120, py + 30)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 660, 1080, 1.1 + .05 * u, 0, t=t)


def cross(x, y, k, u):
    if u <= 0:
        return ""
    s = 1 + .3 * math.sin(math.pi * clamp(u))
    o = line([(-40, -40), (40, 40)], 16, RED, taper=.2, wmin=.6, seed=31) + line([(40, -40), (-40, 40)], 16, RED, taper=.2, wmin=.6, seed=32)
    return tf(o, x, y, k * s * min(1.0, u * 1.5))


def frame_s12(t):
    """«стало заметно больше»: вставка — лист задания крупно, рука Димы с ручкой; красные крестики выскакивают один за
    другим у строк."""
    a, b = T0("s12"), T1("s12")
    o = [table_bg("#c9c4b8", "#dfe6e9")]
    o.append(PR.paper(540, 1080, 4.2, rot=-3, w=180, h=230, seed=12, kind="lines"))
    rows = [790, 900, 1010, 1120, 1230]
    times = [a + .1, W(62), W(62) + .2, W(63), W(63) + .2]
    for i, (yy, tq) in enumerate(zip(rows, times)):
        o.append(cross(250 + 18 * (i % 2), yy, 1.0, ramp(t, tq, .2)))
    px, py = 700 + 30 * math.sin(t * 7), 1240 + 10 * math.sin(t * 11)
    o.append(PR.pen(px + 90, py + 100, 2.2, rot=35, seed=3))
    o.append(people.hand_svg("dima", (px + 230, py + 250), (-.68, -.73), k=2.4, curl=(.55, .6, .7, .75), spread=.1, thumb=.6, seed=81))
    layout.prop("лист с ошибками", (540 - 400, 1080 - 520, 540 + 400, 1080 + 500))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(62), 8)
    return view("".join(o), 540 + dx, 1050 + dy, 1.0 + .06 * u, .8 * u, bg="#dfe6e9", t=t)


# ───────────── теперь ─────────────
def frame_s13(t):
    """«Поэтому теперь, когда Дима работает»: днём дома Дима садится к столу (плюхается), лампочка-идея; телефон у
    локтя; кот на тумбе машет хвостом."""
    a, b = T0("s13"), T1("s13")
    P, A, o = room(t, "day")
    o.append(tumba(*TB, t))
    o.append(laptop_on(A, t, glow=.5, lines=.5))
    px, py = PHX(A)
    o.append(desk_phone(px, py, 1.1, t, buzz=.0, glow=.0))
    drop = 120 * (1 - ease_out(ramp(t, a, .4)))
    kx, ky = keys(A)
    fig = sitter(A, t, "resolve", n=(kx - 10, ky - 40 * (drop > 1)), f=(kx - 90, ky), drop=drop, lean=.05)
    o.append(fig["svg"])
    hx, hy = fig["head"]
    o.append(fx.idea(hx + 20, hy - 230, t, W(64), dur=1.6, k=1.0))
    o.append(cat_on_tumba(t, dict(look=(-.9, -.3), perk=1.0, smile=.8, tail=20 * math.sin(t * 5))))
    layout.prop("Дима у стола", camera.union([hero_box(), (px - 100, py - 100, px + 100, py + 30)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 1000, 1.12 + .05 * u, 0, t=t)


def speaker(on, slash=0.0):
    o = ('<path d="M-36 -16 h18 l26 -24 v80 l-26 -24 h-18 Z" fill="#ffffff" stroke="#111" stroke-width="4" stroke-linejoin="round"/>')
    if on:
        o += ('<path d="M20 -18 q14 18 0 36" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>'
              '<path d="M32 -32 q26 32 0 64" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round"/>')
    if slash > 0:
        o += f'<line x1="-44" y1="-44" x2="{-44 + 92 * slash:.1f}" y2="{-44 + 92 * slash:.1f}" stroke="{RED}" stroke-width="12" stroke-linecap="round"/>'
    return o


def frame_s14(t):
    """«он выключает звук»: вставка — телефон крупно, на экране большой значок звука; палец Димы жмёт на «выключает»,
    на «звук» значок перечёркивается красным, искры."""
    a, b = T0("s14"), T1("s14")
    o = [table_bg("#b88a5a", "#f3ead8")]
    o.append(PR.glow(540, 1050, 700, .35, "#fff3c4"))
    press = bump(t, W(70), .06, .3)
    slash = ease_out(ramp(t, W(71), .2))
    inner = f'<g transform="translate(0 -10) scale({1.25 - .08 * press:.3f})">{speaker(slash < .5, slash)}</g>'
    px, py = 470, 1110
    o.append(big_phone(px, py, 2.6, -4, "#3b4a7a" if slash < .5 else "#2d3355", inner, lit=.7))
    reach = ease_out(ramp(t, a, .35))
    tipx, tipy = px + 20 + 400 * (1 - reach), py - 10 + 22 * press + 300 * (1 - reach)
    o.append(people.hand_svg("dima", (tipx + 330, tipy + 360), (-.68, -.73), k=2.6, curl=(0.0, 1.0, 1.0, 1.0), spread=.0, thumb=.95, seed=83, show_thumb=False))
    o.append(fx.sparks(px, py - 380, t, W(71), dur=.8, k=1.0, seed=6))
    layout.prop("телефон", (px - 200, py - 340, px + 200, py + 340))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(70), 6)
    return view("".join(o), 540 + dx, 1090 + dy, 1.0 + .07 * u, -.8 * u, bg="#f3ead8", t=t)


def frame_s15(t):
    """«и кладёт телефон в ящик стола»: Дима встал у тумбы, выдвигает ящик, кладёт телефон и на «ящик» задвигает; кот
    на тумбе свешивает голову и смотрит в ящик."""
    a, b = T0("s15"), T1("s15")
    P, A, o = room(t, "day")
    o.append(laptop_on(A, t, glow=.4, lines=.5))
    out = ease_out(ramp(t, a + .05, .3)) * (1 - ease_io(ramp(t, W(76), .3)))
    drop_ = ramp(t, W(73) + .15, .45)
    inside = t >= W(73) + .5
    o.append(tumba(*TB, t, out=out, inner=drawer_inner_phone() if inside else ""))
    dsx, dsy = PR.drawer_slot(TB[0], TB[1] - TBH + 100, TBW - 50, 110, out)
    hold = (dsx - 20, dsy - 120 * (1 - drop_) - 10)
    k = .84
    fig = pose.reach(lambda arms: stand(720, t, "focus_smile", "d82_rest", k=k, fl=FLR, arms=arms, lean_add=.22),
                     n=hold if not inside else (dsx - 60, dsy - 10))
    o.append(fig["svg"])
    if not inside:
        o.append(PR.phone_flat(hold[0] + 10, hold[1], .8, rot=10, face_down=True, seed=9))
    o.append(cat_on_tumba(t, dict(look=(-.4, .9), perk=1.0, smile=.6, tilt=-10, tail=16 * math.sin(t * 4))))
    o.append(fx.sparks(TB[0], TB[1] - TBH + 80, t, W(76) + .25, dur=.6, k=.7, seed=8))
    layout.prop("Дима и тумба с ящиком", camera.union([hero_box(), (TB[0] - TBW / 2, TB[1] - TBH, TB[0] + TBW / 2, TB[1]), cat_box()]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 820, 1010, 1.0 + .04 * u, 0, t=t)


def frame_s16(t):
    """«Час прошёл, дело сделано»: Дима за столом потягивается руками вверх, на экране ноутбука встают три галочки,
    искры; кот на тумбе довольно щурится."""
    a, b = T0("s16"), T1("s16")
    P, A, o = room(t, "day")
    o.append(tumba(*TB, t))
    checks = ramp(t, W(80) - .1, .5)
    o.append(laptop_on(A, t, glow=.6, lines=.4, checks=checks))
    up = ease_out(ramp(t, W(79), .4))
    hx, hy = head_of(A, t, expr="bliss")
    kx, ky = keys(A)
    n = (kx - 20 + (hx + 120 - kx) * up, ky + (hy - 260 - ky) * up)
    f_ = (kx - 90 + (hx - 60 - kx + 90) * up, ky + (hy - 250 - ky) * up)
    fig = sitter(A, t, "bliss" if up > .3 else "focus_smile", n=n, f=f_, head_add=.06 * up, lean=.04 - .12 * up)
    o.append(fig["svg"])
    o.append(fx.sparks(A["desk"][0] + LX, A["desk_top"] - 150, t, W(81), dur=1.0, k=1.0, seed=9))
    o.append(cat_on_tumba(t, dict(look=(-.8, -.2), perk=.8, smile=1.0, squint=.6, tail=18 * math.sin(t * 4))))
    layout.prop("Дима и готовое дело", camera.union([hero_box(), (A["desk"][0] + LX - 170, A["desk_top"] - 230, A["desk"][0] + LX + 170, A["desk_top"])]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 680, 980, 1.1 + .05 * u, 0, t=t)


def sleep_scene(t, a, b, eye=0.0, wave=0.0, expr="focus_smile"):
    P, A, o = room(t, "day")
    o.append(tumba(*TB, t))
    o.append(laptop_on(A, t, glow=.5, lines=.7, checks=1.0))
    tn, tf_ = typing(A, t, .8)
    fig = sitter(A, t, expr, n=tn, f=tf_, head_add=.02, lean=.1)
    o.append(fig["svg"])
    x, y = TB
    st = dict(eye=eye, breath=1.3, turn=.3 * eye)
    o.append(CT.curl(x - 10, y - TBH - 14, .5, st, t))
    return P, A, o, fig


def frame_s17(t):
    """«а кот спит на ящике с телефоном»: кот клубком спит на тумбе с ящиком, Z поднимаются; Дима печатает и
    улыбается."""
    a, b = T0("s17"), T1("s17")
    P, A, o, fig = sleep_scene(t, a, b)
    x, y = TB
    o.append(fx.zzz(x - 60, y - TBH - 200, t, W(84) - .1, dur=0.0, k=1.0))
    o.append(fx.heart(x + 80, y - TBH - 160, t, W(86), dur=1.0, k=.7))
    layout.prop("кот спит на тумбе", (x - 260, y - TBH - 140, x + 240, y))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 760 + 60 * u, 1080, 1.05 + .08 * u, 0, t=t)


def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если телефон тоже съедает твои рабочие часы»: Дима за столом работает и оборачивается к зрителю, кот на тумбе
    приоткрывает глаз; «СТАРТ» в углу."""
    a, b = T0("s19"), T1("s19")
    eye = ease_out(ramp(t, W(93), .3))
    P, A, o, fig = sleep_scene(t, a, b, eye=eye, expr="smile_cam" if t > W(94) else "focus_smile")
    x, y = TB
    o.append(fx.zzz(x - 60, y - TBH - 200, t, a - 1.0, dur=0.0, k=.8) if eye < .5 else "")
    o.append(fx.heart(x + 60, y - TBH - 160, t, W(94), dur=1.2, k=.8))
    layout.prop("Дима и кот на тумбе", camera.union([hero_box(), (x - 260, y - TBH - 140, x + 240, y)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 720, 1080, 1.0 + .04 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
