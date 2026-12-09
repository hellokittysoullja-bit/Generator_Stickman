"""Рилс 192 «ДВА ЧАСА НАД ПУСТЫМ СЛАЙДОМ» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время —
только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: комната со столом (вечер — боль, день — решение), коридор университета (Стэнфорд: сидя и на ходу), зал с
беговой дорожкой у пустой стены. Дима целиком и в действии в каждом бытовом плане; кот — в хуке, в «Знаешь, почему», в
решении (шагает рядом в пиджаке, как начальник) и в призыве. Пустой слайд — белая страница на экране ноутбука, на ней
только курсор; заголовок — тёмная полоса без букв; готовые слайды — график и картинка без букв."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402
import costume  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
SV = 0                        # комната Димы: стол справа, стул слева, окно справа
CV = 1                        # коридор университета (без таблички номера)
DK = .8                       # Дима сидя за столом
LT = -.75                     # поворот ноутбука к Диме


def HIPY(k):
    """Таз стоящего/идущего Димы на полу мест кита."""
    return FLR - (people.LEG_LEN - 12) * k - 6


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def drop_hero():
    layout.REG["world"][:] = [q for q in layout.REG["world"] if q["kind"] != "hero"]


# ───────────── слайд на экране ноутбука ─────────────
def screen_box():
    """Экран PR.laptop (open_=1) в его локальных координатах: (x0, y0, x1, y1)."""
    dy = PR._lid_dir(1.0)
    hinge = -200 * .45
    top = hinge + 300 * dy
    return -222, top + 16 * (-dy), 222, hinge - 10


def slide_inner(title=0.0, full=0.0, cur=True, t=0.0, pulse=0.0):
    """Содержимое экрана (локальные координаты ноутбука): белый слайд; title 0..1 — тёмная полоса заголовка растёт слева;
    full 0..1 — график и картинка проявляются; cur — мигающий курсор (на «мигает» толще: pulse)."""
    x0, y0, x1, y1 = screen_box()
    w, h = x1 - x0, y1 - y0
    o = [f'<rect x="{x0}" y="{y0:.1f}" width="{w}" height="{h:.1f}" fill="#FDFCF7"/>']
    tx0, ty0 = x0 + 40, y0 + h * .14
    if title > 0:
        o.append(f'<rect x="{tx0}" y="{ty0:.1f}" width="{(w - 80) * .78 * title:.1f}" height="{h * .13:.1f}" rx="6" fill="#1d2448"/>')
    if full > 0:
        op = f'opacity="{full:.2f}"'
        base = y1 - 26
        for i, (hh, col) in enumerate(((.30, "#4f7bb0"), (.46, "#f2c14e"), (.62, "#2f9a4a"))):
            bx = x0 + 52 + i * 52
            o.append(f'<rect x="{bx}" y="{base - h * hh * full:.1f}" width="38" height="{h * hh * full:.1f}" fill="{col}" stroke="#111" stroke-width="3" {op}/>')
        o.append(f'<line x1="{x0 + 40}" y1="{base}" x2="{x0 + 210}" y2="{base}" stroke="#111" stroke-width="4" {op}/>')
        px0, py0, px1, py1 = x0 + 240, y0 + h * .36, x1 - 34, y1 - 24
        o.append(f'<rect x="{px0}" y="{py0:.1f}" width="{px1 - px0}" height="{py1 - py0:.1f}" fill="#bfe3f5" stroke="#111" stroke-width="3" {op}/>')
        o.append(f'<path d="M{px0} {py1:.1f} L{px0 + 50} {py0 + 40:.1f} L{px0 + 95} {py1:.1f} Z" fill="#6f9a5a" stroke="#111" stroke-width="3" {op}/>')
        o.append(f'<path d="M{px0 + 60} {py1:.1f} L{px0 + 120} {py0 + 20:.1f} L{px1} {py1:.1f} Z" fill="#8fbf6f" stroke="#111" stroke-width="3" {op}/>')
        o.append(f'<circle cx="{px1 - 26}" cy="{py0 + 26:.1f}" r="15" fill="#f2c14e" stroke="#111" stroke-width="3" {op}/>')
    if cur and (t * 1.6) % 1 < .6:
        cx = tx0 + ((w - 80) * .78 * title + 14 if title > 0 else 10)
        cy = ty0 + h * .065
        o.append(f'<rect x="{cx - 3 - 2 * pulse:.1f}" y="{cy - 22 - 6 * pulse:.1f}" width="{6 + 4 * pulse:.1f}" height="{44 + 12 * pulse:.1f}" fill="#2B2F38"/>')
    return "".join(o)


def laptop_slide(x, y, k, t, title=0.0, full=0.0, cur=True, turn=LT, glow=.6, pulse=0.0):
    """Ноутбук (низ корпуса (x, y)) со слайдом на экране; turn — поворот к Диме, как у PR.laptop."""
    o = PR.laptop(0, 0, 1.0, open_=1.0, screen="page", t=t, turn=0.0, glow=glow)
    o += slide_inner(title, full, cur, t, pulse)
    if abs(turn) > .001:
        sxk = 1 - .42 * abs(turn)
        o = f'<g transform="matrix({sxk:.4f} {-.16 * turn:.4f} 0 1 0 0)">{o}</g>'
    return tf(o, x, y, k)


def mini_slide(k=1.0, seed=0):
    """Маленький пустой слайд (для облачка мысли): белый лист с серой шапкой и курсором."""
    o = shape(lib.rrect(-70 * k, -48 * k, 70 * k, 48 * k, 6 * k), "#FDFCF7", "", w=3.5, seed=8300 + seed)
    o += blob(lib.rrect(-60 * k, -38 * k, 60 * k, -22 * k, 4 * k), "#d7dae2")
    o += f'<rect x="{-50 * k:.1f}" y="{-10 * k:.1f}" width="{5 * k:.1f}" height="{22 * k:.1f}" fill="#2B2F38"/>'
    return o


# ───────────── комната со столом, Дима за столом ─────────────
def room(t, tod="evening", v=SV):
    return PL.study(t, tod=tod, v=v, laptop=False, lamp=1.0)


def lap_pt(P, off=0.0):
    dx_, ty = P["a"]["desk"]
    return dx_ + 30 + off, ty - 8


def keys_pt(P, k=.62):
    x, y = lap_pt(P)
    return x - 60 * k, y - 45 * k


def sitter(t, P, expr="focus", head_add=0.0, lean=.1, n=None, f=None, k=DK, dxh=0.0):
    """Дима на стуле у стола; n, f — цели рук (иначе руки на клавиатуре)."""
    x, hip = P["a"]["hip"]
    x += dxh
    feet = people.sit_kw(x, hip, k)["feet"]
    kx, ky = keys_pt(P)
    n = n or (kx + 30, ky)
    f = f or (kx - 40, ky - 6)
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add, lean_add=lean,
                                                 arms=arms), n=n, f=f)


def head_of(t, P, expr="focus", head_add=0.0, lean=.1, dxh=0.0):
    """Голова Димы за столом (пробная фигура, рамки не остаются)."""
    f = sitter(t, P, expr, head_add, lean, dxh=dxh)
    drop_hero()
    return f["head"]


def desk_body(t, tod="evening", expr="focus", head_add=0.0, lean=.1, hands=None, slide=None, cat_st=None, cat_at=None, cat_k=.5,
              dxh=0.0, front=""):
    """Комната со столом: возвращает (svg, P, f). slide — аргументы laptop_slide (title, full, cur, pulse)."""
    P = room(t, tod)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    o.append(chair(A["chair"][0] + dxh, A["chair"][1], 1.0))
    n, f_ = hands if hands else (None, None)
    fig = sitter(t, P, expr, head_add, lean, n=n, f=f_, dxh=dxh)
    o.append(fig["svg"])
    lx, ly = lap_pt(P)
    o.append(laptop_slide(lx, ly, .62, t, **(slide or {})))
    layout.item("ноутбук", (lx - 130, ly - 260, lx + 130, ly + 12))
    if cat_st is not None:
        cx_, cy_ = cat_at or (A["desk"][0] + 250, A["desk_top"] - 4)
        o.append(cat(cx_, cy_, cat_k, t, cat_st))
    o.append(front)
    return "".join(o), P, fig


def desk_prop(P, name="Дима за ноутбуком"):
    dx_, ty = P["a"]["desk"]
    layout.prop(name, camera.union([hero_box(), (dx_ - 140, ty - 280, dx_ + 330, ty + 10)]))


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер: Дима подпёр щёку и уставился в пустой слайд, пальцы другой руки барабанят по столу, голова клонится и
    вздрагивает; кот на столе машет хвостом и таращится на Диму."""
    P = room(t, "evening")
    jerk = bump(t, HIT, .04, .3)
    sag = .5 + .5 * math.sin(t * 4.5)
    hx, hy = head_of(t, P, "glassy", -.06 * sag, .14)
    kx, ky = keys_pt(P)
    drum = 14 * max(0.0, math.sin(t * 30))
    body, P, f = desk_body(t, "evening", expr="stare73" if t > HIT else "glassy", head_add=-.06 * sag * (1 - jerk) + .06 * jerk, lean=.14,
                           hands=((kx + 10, ky - 6 - drum), (hx + 40, hy + 85)),
                           slide={"glow": 1.0, "cur": True},
                           cat_st=dict(look=(-.9, -.2), perk=1.0, tilt=8 * math.sin(t * 4), tail=22 * math.sin(t * 6), legs=.4 * jerk),
                           cat_k=.55)
    hx, hy = f["head"]
    body += fx.sweat(hx - 90, hy - 30, t, -1.0, dur=9.0, k=1.0)
    body += PR.glow(lap_pt(P)[0], P["a"]["desk_top"] - 140, 260, .45, "#dde8ff")
    if mark:
        desk_prop(P)
    return body


HOOK_CAM = (640, 955, 1.3)


def frame_s01(t):
    """ХУК: вечер, Дима подпёр щёку перед пустым слайдом, пальцы барабанят; кот на столе."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── боль ─────────────
def frame_s02(t):
    """«смотрел на пустой слайд»: по пояс — Дима, голова на ладони, медленно моргает и клонится к пустому экрану."""
    a, b = T0("s02"), T1("s02")
    P = room(t, "evening")
    sink = ease_io(ramp(t, a, b - a))
    hx, hy = head_of(t, P, "sleepy", -.1 * sink, .14 + .06 * sink)
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "evening", expr="sleepy" if t < W(5) else "glassy", head_add=-.1 * sink, lean=.14 + .06 * sink,
                           hands=((kx + 20, ky - 4), (hx + 40, hy + 85)), slide={"glow": 1.0, "pulse": bump(t, W(5), .05, .4)})
    hx, hy = f["head"]
    body += PR.glow(lap_pt(P)[0], P["a"]["desk_top"] - 140, 300, .5, "#dde8ff")
    desk_prop(P, "Дима и пустой слайд")
    dx, dy = fx.shake(t, W(5), 5)
    lx, ly = lap_pt(P)
    return view(body, (hx + lx) / 2 + 20 + dx, hy + 95 + dy, 1.75 + .1 * sink, 0, t=t)


def typing_hand(tip, t):
    """Рука Димы входит справа снизу (рукав худи), пальцы на клавишах в tip."""
    tx, ty = tip
    o = shape(lib.band([(tx + 620, ty + 420), (tx + 150, ty + 60)], 170, 130), "#d9a441", "", w=5, seed=5201)
    o += shape(lib.band([(tx + 170, ty + 80), (tx + 30, ty + 10)], 120, 84), "#ecc4a2", "", w=5, seed=5202)
    for i in range(3):
        fx_ = tx + 10 - 34 * i
        fy_ = ty + 6 - 10 * max(0.0, math.sin(t * 28 + i * 2))
        o += shape(lib.band([(fx_ + 40, fy_ + 14), (fx_ - 4, fy_ - 4)], 30, 24), "#f2d2b6", "", w=3.5, seed=5203 + i)
    return o


def frame_s03(t):
    """«а придумал только заголовок»: вставка — ноутбук крупно, рука Димы печатает, на «заголовок» встаёт тёмная полоса
    заголовка, остальной слайд пустой; Дима сбоку роняет плечи."""
    a, b = T0("s03"), T1("s03")
    o = [PL.wall("#e9d6b8", "#8a6038", seed=310)]
    o.append(PL.sky_window(900, 640, 300, 380, "evening", t, curt=.6, curt_col="#c96f4a", seed=33))
    o.append(rect(-1400, 1180, 2600, 2900, "#a8774a"))
    o.append(line([(-1400, 1180), (2600, 1180)], 5, seed=34))
    o.append(PR.table_lamp(140, 1180, 1.1, on=1.0, seed=8, table=False))
    o.append(PR.glow(540, 900, 600, .35, "#ffe9c0"))
    title = ease_out(ramp(t, W(8), W(10) - W(8) + .2))
    hit = bump(t, W(10), .05, .4)
    o.append(laptop_slide(540, 1330, 1.75, t, title=title, cur=True, turn=0.0, glow=.8))
    x0, y0, x1, y1 = screen_box()
    if t >= W(10):
        o.append(PR.glow(540, 1330 + (y0 + (y1 - y0) * .2) * 1.75, 330, .5 * hit, "#fff1b0"))
    tip = (540 + 60 + 40 * math.sin(t * 9) * (t < W(10) + .3), 1330 - 40)
    o.append(typing_hand(tip, t if t < W(10) + .3 else 0.0))
    layout.prop("ноутбук с заголовком", (540 - 430, 1330 - 700, 540 + 430, 1360))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(10), 8)
    return view("".join(o), 540 + dx, 1040 + dy, 1.0 + .08 * u, -1.0 * u, bg="#e9d6b8", t=t)


def frame_s04(t):
    """«Кофе остыл, курсор мигает»: Дима отпивает из кружки и морщится (пара нет), курсор на слайде мигает толще на
    «мигает»; кот на столе принюхивается к кружке."""
    a, b = T0("s04"), T1("s04")
    P = room(t, "evening")
    sip = ease_out(ramp(t, a, .35)) * (1 - ease_io(ramp(t, W(13), .35)))
    cold = t >= W(12)
    hx, hy = head_of(t, P, "focus", .04, .06)
    kx, ky = keys_pt(P)
    tgt = (hx + 95 - 30 * sip, hy + 150 - 70 * sip)
    body, P, f = desk_body(t, "evening", expr="wince" if cold and t < W(13) + .4 else "glassy", head_add=.04, lean=.06,
                           hands=(tgt, (kx - 30, ky - 4)), slide={"glow": 1.0, "pulse": bump(t, W(14), .05, .5)},
                           cat_st=dict(look=(-.9, .1), perk=1.0, smile=.0, tail=10 * math.sin(t * 4)), cat_k=.5)
    hx, hy = f["head"]
    mx, my = f.get("hold") or f["wrist"]["n"]
    body += PR.mug(mx + 14, my + 34, 1.1, col="red", coffee=True, steam=0.0, t=t, seed=4)
    layout.item("кружка", (mx - 40, my - 20, mx + 70, my + 50))
    if cold:
        body += fx.sweat(hx - 80, hy - 20, t, W(12), dur=1.2, k=1.0)
    desk_prop(P, "Дима с кружкой у ноутбука")
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(12), 6)
    return view(body, 640 + 20 * u + dx, 1020 + dy, 1.32 + .05 * u, 0, t=t)


def frame_s05(t):
    """«а идей всё нет»: Дима роняет голову на руки у ноутбука, кот на столе тянет к нему лапу."""
    a, b = T0("s05"), T1("s05")
    P = room(t, "evening")
    drop = ease_out(ramp(t, a + .05, .3)) * .6 + .4 * ease_out(ramp(t, W(18) - .1, .25))
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "evening", expr="wince", head_add=-.22 * drop, lean=.1 + .32 * drop,
                           hands=((kx - 40, ky + 4), (kx - 110, ky + 2)), slide={"glow": 1.0})
    hx, hy = f["head"]
    A = P["a"]
    cx, cy = A["desk"][0] + 250, A["desk_top"] - 4
    st = dict(look=(-.9, .2), perk=.8, smile=.0, tail=14 * math.sin(t * 3))
    st.update(pose.paw(cx, cy, .5, (cx - 150, cy - 120 - 20 * math.sin(t * 8))))
    body += cat(cx, cy, .5, t, st)
    body += fx.sweat(hx - 70, hy - 40, t, W(18), dur=1.2, k=1.0)
    desk_prop(P, "Дима уронил голову")
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(18), 8)
    return view(body, 660 + dx, 1050 + dy, 1.25 + .05 * u, 0, t=t)


def frame_s06(t):
    """«Знаешь, почему сидя идеи не приходят?»: кот на столе встаёт к зрителю, «?» над котом; Дима поднимает голову к коту."""
    a, b = T0("s06"), T1("s06")
    P = room(t, "evening")
    up = ease_out(ramp(t, a + .1, .4))
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "evening", expr="look_cat74" if up > .5 else "wince", head_add=-.22 * (1 - up) + .08 * up,
                           lean=.42 - .3 * up, hands=((kx - 40, ky + 4), (kx - 110, ky + 2)), slide={"glow": .8})
    A = P["a"]
    cx, cy = A["desk"][0] + 230, A["desk_top"] - 4
    hop = bump(t, W(20), .05, .3)
    st = dict(look=(-.1, 0.0), perk=1.0, smile=.8, tilt=8 * ease_io(ramp(t, W(20), .3)), legs=.4 * hop,
              tail=16 * math.sin(t * 4))
    body += cat(cx, cy - 30 * hop, .62, t, st)
    body += fx.question(cx + 20, cy - 330, t, W(20), dur=2.2, k=1.0)
    layout.prop("кот и Дима", camera.union([hero_box(), (cx - 160, cy - 420, cx + 160, cy)]))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 700 + 20 * u, 1020, 1.25 + .06 * u, 0, t=t)


def frame_s07(t):
    """«Когда долго сидишь над одним и тем же»: Дима сползает на стуле, часы на стене крутят стрелки, пот; кот зевает."""
    a, b = T0("s07"), T1("s07")
    P = room(t, "evening")
    slide_ = ease_io(ramp(t, a, b - a))
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "evening", expr="glassy", head_add=-.1 * slide_, lean=-.08 * slide_,
                           hands=((kx + 20, ky - 2), (kx - 60, ky + 2)), slide={"glow": .8},
                           cat_st=dict(look=(-.7, -.2), squint=.5 + .5 * slide_, smile=.2, tail=8 * math.sin(t * 2)), cat_k=.5)
    hx, hy = f["head"]
    minutes = 60 * 2 * ramp(t, a, b - a)
    hh, mm = PR.clock_hm(6 + int(minutes // 60), int(minutes % 60))
    body += PR.clock(300, 640, 95, hh, mm, seed=6)
    body += PR.speed_arcs(300, 640, 1.0, .8, t, seed=7, n=3)
    PL._dec("часы", (200, 540, 400, 740))
    body += fx.sweat(hx - 80, hy - 20, t, W(27), dur=1.5, k=1.0)
    layout.prop("Дима и часы", camera.union([hero_box(), (200, 540, 400, 740)]))
    dx, dy = fx.shake(t, W(27), 5)
    return view(body, 540 + dx, 1000 + dy, 1.02 + .05 * slide_, 0, t=t)


def ring(cx, cy, t, n=5, rx=260, ry=90, k=.8, speed=2.2, t_in=-.3):
    """Облачка с одним и тем же пустым слайдом бегут по одному кругу над головой. Возвращает (svg, рамка)."""
    items = []
    for i in range(n):
        ang = t * speed + 2 * math.pi * i / n
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        depth = .82 + .18 * math.sin(ang)
        u = clamp((t - t_in - .06 * i) / .3)
        items.append((math.sin(ang), PR.thought_cloud(x, y, k * depth, w=210, h=150, u=u, seed=i * 7 + 3, inner=mini_slide(1.0, i))))
    items.sort(key=lambda q: q[0])
    box = (cx - rx - 120 * k, cy - ry - 100 * k, cx + rx + 120 * k, cy + ry + 100 * k)
    return "".join(s for _, s in items), box


def frame_s08(t):
    """«мысли ходят по одному кругу»: над головой Димы облачка с одним и тем же пустым слайдом бегут по кругу, Дима
    крутит головой за ними."""
    a, b = T0("s08"), T1("s08")
    P = room(t, "evening")
    kx, ky = keys_pt(P)
    spin = 2.2 + 2.0 * ramp(t, W(34), .6)
    body, P, f = desk_body(t, "evening", expr="glassy", head_add=.08 * math.sin(t * spin), lean=0.0,
                           hands=((kx + 20, ky - 2), (kx - 60, ky + 2)), slide={"glow": .8})
    hx, hy = f["head"]
    sw, box = ring(hx + 20, hy - 250, t, speed=spin, t_in=a - .4)
    body += sw
    layout.prop("Дима и мысли по кругу", camera.union([hero_box(), box]), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(37), 6)
    return view(body, hx + 120 + dx, hy + 160 + dy, 1.2 + .06 * u, 0, t=t)


# ───────────── исследование: Стэнфорд ─────────────
def hall(t):
    return PL.corridor(t, tod="day", v=CV, number="")


def glasses(x, y, k):
    """Очки учёного на коте: (x, y) — переносица кота."""
    o = shape(ellipse_pts(x - 26 * k, y, 24 * k, 18 * k, 10), "none", "", w=4, seed=91)
    o += shape(ellipse_pts(x + 26 * k, y, 24 * k, 18 * k, 10), "none", "", w=4, seed=92)
    return o


def bulb(x, y, k, on, t, seed=0, pop=0.0):
    return PR.idea_bulb(x, y, k * (1 + .3 * pop), on=on, t=t, seed=seed, rays=on > .7)


def frame_s09(t):
    """«В Стэнфорде люди придумывали идеи то сидя»: светлый коридор университета, Дима сидит на стуле с блокнотом и
    грызёт ручку, над ним одна тусклая лампочка; кот в очках учёного смотрит на него."""
    a, b = T0("s09"), T1("s09")
    P = hall(t)
    o = [P["svg"]]
    x, k = 380, .82
    cy_ = FLR - 240
    o.append(chair(x, cy_, 1.0))
    hip = cy_ - 10
    feet = people.sit_kw(x, hip, k)["feet"]
    probe = people.dima82(x, hip, k, "focus", "sit_desk", t=t, feet=feet)
    hx, hy = probe["head"]
    drop_hero()
    chew = 8 * math.sin(t * 9)
    f = pose.reach(lambda arms: people.dima82(x, hip, k, "focus", "sit_desk", t=t, feet=feet, arms=arms),
                   n=(hx + 110, hy + 150 + chew), f=(hx + 120, hy + 300))
    o.append(f["svg"])
    nx, ny = f["wrist"]["f"]
    o.append(PR.paper(nx + 30, ny - 10, .45, w=300, h=400, seed=7, kind="blank"))
    wx, wy = f["wrist"]["n"]
    o.append(PR.pen(wx + 10, wy - 20, .8, rot=-40))
    dim = .25 + .2 * bump(t, W(44), .05, .4)
    o.append(bulb(hx + 10, hy - 230, 1.0, dim, t, seed=1, pop=bump(t, W(44), .05, .3)))
    cx, cy = 820, FLR
    o.append(cat(cx, cy, .6, t, dict(look=(-.9, -.3), perk=1.0, smile=.5, tail=12 * math.sin(t * 3))))
    o.append(glasses(cx - 12, cy - 230 * .6, 1.0))
    layout.prop("Дима сидя и лампочка", camera.union([hero_box(), (hx - 120, hy - 380, hx + 140, hy - 120)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(39), 6)
    return view("".join(o), 600 + 20 * u + dx, 1050 + dy, 1.08 + .05 * u, 0, t=t)


def walker(x, k, ph, t, expr="proud82", phone_at=None, lift=0.0, fl=FLR):
    """Идущий вправо Дима; phone_at(head) -> цель ближней руки (телефон), иначе руки машут. Возвращает фигуру."""
    y = fl - (people.LEG_LEN - 12) * k - 6 - lift
    wk = people.walk_kw(x, y, k, ph, "dima", stride=210.0, lift=50.0)
    sw = math.sin(2 * math.pi * ph)
    base = {"f": ("ang", .18 + .3 * sw, .25), "n": ("ang", -.1 - .3 * sw, .25)}

    def mk(arms):
        return people.dima82(wk["hip"][0], wk["hip"][1], k, expr, "d82_rest", t=t, feet=wk["feet"], arms=arms, lean_add=.04)
    if phone_at is None:
        return mk(base)
    probe = mk(base)
    drop_hero()
    return pose.reach(mk, n=phone_at(probe["head"]), base=base)


def frame_s10(t):
    """«то на ходу»: Дима встал со стула и шагает, над головой вспыхивает лампочка; кот-учёный поворачивается за ним."""
    a, b = T0("s10"), T1("s10")
    P = hall(t)
    o = [P["svg"], chair(260, FLR - 240, 1.0)]
    k = .82
    ph = (t - a) * 1.7
    x = 420 + 150 * (t - a)
    f = walker(x, k, ph, t, "wow82")
    o.append(f["svg"])
    hx, hy = f["head"]
    on = .25 + .75 * ramp(t, W(47) - .05, .15)
    o.append(bulb(hx + 10, hy - 230, 1.0, on, t, seed=1, pop=bump(t, W(47), .05, .3)))
    cx, cy = 860, FLR
    o.append(cat(cx, cy, .6, t, dict(look=(-.9, -.4), perk=1.0, smile=1.0, tail=16 * math.sin(t * 4))))
    o.append(glasses(cx - 12, cy - 230 * .6, 1.0))
    layout.prop("Дима на ходу и лампочка", camera.union([hero_box(), (hx - 120, hy - 380, hx + 140, hy - 120)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600 + 30 * u, 1050, 1.1 + .04 * u, 0, t=t)


def frame_s11(t):
    """«На ходу идей было заметно больше»: Дима шагает по коридору, над головой одна за другой вспыхивают лампочки и
    летят за ним; кот в очках шагает рядом."""
    a, b = T0("s11"), T1("s11")
    P = hall(t)
    o = [P["svg"]]
    k = .82
    ph = (t - a) * 1.7
    x = 250 + 170 * (t - a)
    f = walker(x, k, ph, t, "laugh82")
    o.append(f["svg"])
    hx, hy = f["head"]
    pops = [a + .1 + (W(53) - a) * q / 5 for q in range(6)]
    spots = ((10, -240), (-150, -200), (160, -330), (-60, -390), (-250, -320), (120, -470))
    for i, tq in enumerate(pops):
        if t < tq:
            continue
        sx, sy = spots[i]
        o.append(bulb(hx + sx - 60 * (t - tq), hy + sy + 6 * math.sin(t * 4 + i), .85, 1.0, t, seed=i + 2, pop=bump(t, tq, .04, .25)))
    cx = x + 330
    o.append(cat(cx, FLR, .55, t, dict(look=(-.4, -.6), smile=1.0, walk=ph * 2, tail=20 * math.sin(t * 5))))
    o.append(glasses(cx - 10, FLR - 230 * .55, .92))
    o.append(fx.sparks(hx, hy - 300, t, W(52), dur=.8, k=1.0, seed=3))
    layout.prop("Дима и лампочки", camera.union([hero_box(), (hx - 320, hy - 560, hx + 260, hy - 120)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 80, 1000, 1.0 + .04 * u, 0, t=t)


def treadmill(x, t, run=1.0):
    """Беговая дорожка на полу: лента (x−330…x+330), поручни и пульт спереди справа; полоски ленты бегут влево."""
    FL = FLR
    o = [blob(ellipse_pts(x, FL, 360, 20, 14), "#1a1d24", .3)]
    o.append(shape(lib.rrect(x - 340, FL - 90, x + 340, FL - 20, 30), "#3a3f49", "", w=5, seed=40))
    off = (t * 420 * run) % 90
    stripes = "".join(line([(x - 320 + q * 90 - off, FL - 84), (x - 320 + q * 90 - off, FL - 70)], 4, "#6b7280", taper=0, wmin=1, seed=41 + q)
                      for q in range(8) if x - 320 < x - 320 + q * 90 - off < x + 320)
    o.append(shape(lib.rrect(x - 330, FL - 100, x + 330, FL - 76, 12), "#2a2d36", stripes, w=4, seed=42))
    o.append(line([(x + 300, FL - 90), (x + 360, FL - 560)], 16, "#9aa0aa", taper=0, wmin=1, seed=43))
    o.append(line([(x + 360, FL - 560), (x + 140, FL - 560)], 14, "#9aa0aa", taper=0, wmin=1, seed=44))
    o.append(shape(lib.rrect(x + 280, FL - 640, x + 440, FL - 540, 14), "#4f7bb0",
                   shape(lib.rrect(x + 300, FL - 625, x + 420, FL - 575, 8), "#9fe3a8", "", w=2, seed=46), w=4, seed=45))
    PL._dec("беговая дорожка", (x - 340, FL - 640, x + 440, FL))
    return "".join(o)


def frame_s12(t):
    """«даже когда шагали на дорожке лицом к стене»: Дима шагает по дорожке носом к пустой стене, лампочки всё равно
    вспыхивают одна за другой; кот-учёный сидит сзади и кивает."""
    a, b = T0("s12"), T1("s12")
    o = [PL.wall("#e3eef0", "#c9c4b8", seed=320)]
    o.append(PR.window(-120, 860, 300, 420, mode="day", t=t, seed=9, curtain=False))
    o.append(PR.houseplant(-40, FLR, .8, t=t, seed=2))
    wx0 = 900
    o.append(shape(lib.rect_pts(wx0, 200, wx0 + 700, FLR), "#f3ead8", blob(lib.rect_pts(wx0, 200, wx0 + 40, FLR), "#d9ccb2"), w=5, seed=321))
    PL._dec("стена", (wx0, 200, wx0 + 700, FLR))
    tx = 520
    o.append(treadmill(tx, t))
    k = .8
    ph = (t - a) * 1.6
    f = walker(tx - 40, k, ph, t, "focus", lift=90)
    o.append(f["svg"])
    hx, hy = f["head"]
    pops = [W(56), W(58), W(59), W(61)]
    spots = ((-40, -240), (-200, -190), (120, -330), (-130, -400))
    for i, tq in enumerate(pops):
        if t < tq:
            continue
        sx, sy = spots[i]
        o.append(bulb(hx + sx, hy + sy + 6 * math.sin(t * 4 + i), .85, 1.0, t, seed=i + 2, pop=bump(t, tq, .04, .25)))
    cx = 240
    o.append(cat(cx, FLR, .55, t, dict(look=(.9, -.4), perk=1.0, smile=.8, tilt=6 * math.sin(t * 5), tail=14 * math.sin(t * 3))))
    o.append(glasses(cx + 12, FLR - 230 * .55, .92))
    layout.prop("Дима на дорожке у стены", camera.union([hero_box(), (tx - 340, FLR - 640, wx0 + 60, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(61), 6)
    return view("".join(o), 560 + dx, 1050 + dy, 1.05 + .05 * u, 0, t=t)


# ───────────── теперь ─────────────
def frame_s13(t):
    """«Поэтому теперь, когда Дима застрял»: днём дома Дима за столом перед пустым слайдом, лампочка-идея; на «застрял»
    отталкивается от стола и откатывается на стуле; кот на столе встаёт."""
    a, b = T0("s13"), T1("s13")
    back = ease_out(ramp(t, W(66), .35))
    P = room(t, "day")
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "day", expr="wow82" if back > .2 else "glassy", head_add=.05 * back, lean=.1 - .2 * back,
                           hands=((kx + 20 - 40 * back, ky - 4), (kx - 60 - 60 * back, ky)), slide={"glow": .5},
                           cat_st=dict(look=(-.9, -.3), perk=1.0, smile=.8 * back, tail=16 * math.sin(t * 4)), cat_k=.5,
                           dxh=-120 * back)
    hx, hy = f["head"]
    body += fx.idea(hx + 20, hy - 230, t, a + .05, dur=1.6, k=1.0)
    desk_prop(P, "Дима у стола")
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(66), 7)
    return view(body, 600 + dx, 1030 + dy, 1.2 + .05 * u, 0, t=t)


def phone_near(dx, dy):
    return lambda head: (head[0] + dx, head[1] + dy)


def talk_phone(x, y, k, rot=0.0, lit=0.0):
    """Телефон в руке: экран светится, на экране микрофон (диктовка)."""
    inner = (f'<rect x="-60" y="-112" width="120" height="224" fill="#2d3770"/>'
             f'<circle cx="0" cy="0" r="{44 + 10 * lit:.1f}" fill="#e2453a" stroke="#111" stroke-width="4"/>'
             '<rect x="-14" y="-28" width="28" height="44" rx="14" fill="#ffffff"/>'
             '<path d="M-24 4 q24 30 48 0" stroke="#ffffff" stroke-width="6" fill="none"/>'
             '<line x1="0" y1="34" x2="0" y2="46" stroke="#ffffff" stroke-width="6"/>')
    return mini_phone(x, y, k, rot, "#2d3770", inner)


def frame_s14(t):
    """«он ходит по комнате»: днём Дима шагает по комнате с телефоном у груди, кот на подоконнике провожает его взглядом."""
    a, b = T0("s14"), T1("s14")
    P = room(t, "day")
    o = [P["svg"], P["fg"], chair(P["a"]["chair"][0], P["a"]["chair"][1], 1.0)]
    lx, ly = lap_pt(P)
    o.append(laptop_slide(lx, ly, .62, t, cur=True, glow=.4))
    k = .82
    ph = (t - a) * 1.6
    x = 160 + 220 * (t - a)
    f = walker(x, k, ph, t, "proud82", phone_at=phone_near(90, 150))
    o.append(f["svg"])
    wx, wy = f["wrist"]["n"]
    o.append(talk_phone(wx + 20, wy - 30, .5, rot=-10, lit=bump(t, W(68), .05, .4)))
    layout.item("телефон", (wx - 20, wy - 100, wx + 60, wy + 40))
    wn = P["a"]["window"]
    cx, cy = wn[0] + 60, wn[1] + 235
    o.append(cat(cx, cy, .45, t, dict(look=(-.9 + .6 * ramp(t, a, b - a), .2), perk=1.0, smile=.7, tail=12 * math.sin(t * 3))))
    layout.prop("Дима ходит по комнате", hero_box())
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 40 * u, 1040, 1.0 + .04 * u, 0, t=t)


def frame_s15(t):
    """«и надиктовывает идеи в телефон»: по пояс, Дима на ходу говорит в телефон у рта, от рта к телефону летят
    маленькие лампочки и дуги звука."""
    a, b = T0("s15"), T1("s15")
    P = room(t, "day")
    o = [P["svg"], P["fg"]]
    k = .9
    ph = (t - a) * 1.4
    x = 420 + 90 * (t - a)
    f = walker(x, k, ph, t, "laugh82", phone_at=phone_near(150, 40))
    o.append(f["svg"])
    hx, hy = f["head"]
    wx, wy = f["wrist"]["n"]
    px, py = wx + 30, wy - 60
    o.append(talk_phone(px, py, .55, rot=-14, lit=.5 + .5 * math.sin(t * 9)))
    layout.item("телефон", (px - 45, py - 75, px + 45, py + 75))
    for i in range(3):
        q = ((t - a) * 1.4 + i / 3) % 1.0
        bx = hx + 80 + (px - hx - 80) * q
        by = hy + 30 + (py - 60 - hy - 30) * q - 60 * math.sin(math.pi * q)
        o.append(bulb(bx, by, .45 * (1 - .4 * q), 1.0, t, seed=10 + i))
    for i in range(2):
        r = 40 + 30 * (((t * 2) + i * .5) % 1.0)
        o.append(f'<path d="M{hx + 70:.0f} {hy + 20 - r:.0f} a{r:.0f} {r:.0f} 0 0 1 0 {2 * r:.0f}" stroke="#e2453a" stroke-width="5" fill="none" opacity=".6"/>')
    o.append(fx.sparks(px, py - 120, t, W(75), dur=.7, k=.8, seed=5))
    layout.prop("Дима диктует в телефон", camera.union([hero_box(), (px - 60, py - 90, px + 60, py + 90)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(75), 5)
    return view("".join(o), hx + 60 + dx, hy + 260 + dy, 1.55 + .06 * u, 0, t=t)


def frame_s16(t):
    """«Слайды готовы»: днём Дима стоит у стола и показывает рукой на ноутбук, на экране слайд с графиком и картинкой,
    искры; кот на столе гордо сидит рядом."""
    a, b = T0("s16"), T1("s16")
    P = room(t, "day")
    A = P["a"]
    o = [P["svg"], P["fg"], chair(A["chair"][0] - 160, A["chair"][1], 1.0)]
    lx, ly = lap_pt(P)
    full = ease_out(ramp(t, a - .2, .45))
    o.append(laptop_slide(lx, ly, .72, t, title=1.0, full=full, cur=False, turn=-.35, glow=.6))
    layout.item("ноутбук", (lx - 150, ly - 290, lx + 150, ly + 12))
    k = .82
    f = pose.reach(lambda arms: stand(360, t, "proud82", "d82_rest", k=k, fl=FLR, arms=arms),
                   n=(lx - 150, ly - 190 + 10 * math.sin(t * 6)))
    o.append(f["svg"])
    o.append(cat(A["desk"][0] + 260, A["desk_top"] - 4, .5, t, dict(look=(-.6, -.3), smile=1.0, tail=18 * math.sin(t * 4),
                                                                      perk=1.0)))
    o.append(fx.sparks(lx, ly - 330, t, W(77), dur=1.0, k=1.1, seed=4))
    layout.prop("Дима и готовые слайды", camera.union([hero_box(), (lx - 150, ly - 290, lx + 150, ly + 12)]), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(77), 6)
    return view("".join(o), 600 + dx, 1040 + dy, 1.12 + .05 * u, 0, t=t)


def boss_cat(x, k, t, ph, look=(.3, -.6), extra=None):
    """Кот в пиджаке с галстуком важно шагает, задрав нос."""
    st = dict(look=look, smile=.8, walk=ph * 2, tail=20 * math.sin(t * 4), perk=1.0)
    st.update(extra or {})
    return cat(x, FLR, k, t, costume.dress(st, "anchor"))


def frame_s17(t):
    """«а кот вышагивает рядом с Димой, как начальник»: днём Дима ходит с телефоном, кот в пиджаке и галстуке важно шагает
    впереди, задрав нос; на «начальник» — искры."""
    a, b = T0("s17"), T1("s17")
    P = room(t, "day")
    o = [P["svg"], P["fg"]]
    k = .8
    ph = (t - a) * 1.5
    x = 180 + 120 * (t - a)
    f = walker(x, k, ph, t, "laugh82", phone_at=phone_near(150, 40))
    o.append(f["svg"])
    wx, wy = f["wrist"]["n"]
    o.append(talk_phone(wx + 30, wy - 60, .5, rot=-14, lit=.5))
    cx = x + 400
    hop = bump(t, W(85), .05, .3)
    o.append(boss_cat(cx, .68, t, ph, extra=dict(legs=.3 * hop)))
    o.append(fx.sparks(cx, FLR - 330, t, W(85), dur=.8, k=1.0, seed=6))
    layout.prop("Дима и кот-начальник", camera.union([hero_box(), (cx - 200, FLR - 330, cx + 200, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), x + 240, 1060, 1.05 + .04 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает к нему."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«часами сидишь и ждёшь идею»: Дима с телефоном шагает по комнате, кот в галстуке останавливается и смотрит на
    зрителя, «СТАРТ» в углу."""
    a, b = T0("s19"), T1("s19")
    P = room(t, "day")
    o = [P["svg"], P["fg"]]
    k = .8
    ph = (t - a) * 1.5
    x = 220 + 110 * (t - a)
    f = walker(x, k, ph, t, "proud82", phone_at=phone_near(150, 40))
    o.append(f["svg"])
    wx, wy = f["wrist"]["n"]
    o.append(talk_phone(wx + 30, wy - 60, .5, rot=-14, lit=.5))
    cx = 820
    stop = ramp(t, a + .3, .3)
    o.append(boss_cat(cx, .7, t, ph * (1 - stop), look=(.3 * (1 - stop), -.6 * (1 - stop)),
                      extra=dict(paw=.6 * ramp(t, W(94), .3))))
    o.append(fx.idea(x + 20, FLR - 720, t, W(94), dur=1.2, k=.9))
    layout.prop("Дима и кот", camera.union([hero_box(), (cx - 200, FLR - 330, cx + 200, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 580, 1060, 1.02 + .04 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
