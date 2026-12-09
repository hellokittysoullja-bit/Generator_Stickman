"""Рилс 190 «ПОЧТА СОРОК РАЗ В ДЕНЬ» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только
из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: комната со столом (день → утро → вечер, светлая и тёплая), «офис опыта» (та же комната другого варианта с
полосой недели на стене). Дима целиком и в действии в каждом бытовом плане; кот — в хуке, в «Знаешь, почему», в решении
(спит на мышке) и в призыве."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402
from studio_props import screen, paper  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
SV = 0                        # комната Димы: окно справа, стол справа, стул слева
OV = 2                        # «офис опыта»: тот же план комнаты, другие цвета
DK = .8                       # Дима сидя за столом
RED_ = "#e2453a"


def ease_in(u):
    u = clamp(u)
    return u * u


def HIPY(k):
    return FLR - (people.LEG_LEN - 12) * k - 6


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def dark(u, col="#1d2448"):
    return rect(-1400, -1400, 2600, 2900, col, u) if u > .005 else ""


# ───────────── стол, ноутбук, Дима за столом ─────────────
def room(t, tod="day", v=SV):
    return PL.study(t, tod=tod, v=v, laptop=False, lamp=1.0)


def laptop_at(P, t, k=.62, open_=1.0, screen_="page", glow=.5, shake_=0.0):
    dx_, ty = P["a"]["desk"]
    x = dx_ + 30 + shake_ * math.sin(t * 70)
    return PR.laptop(x, ty - 8, k, open_=open_, screen=screen_, t=t, turn=-.75, glow=glow), (x, ty - 8)


def keys_pt(P, k=.62):
    dx_, ty = P["a"]["desk"]
    return dx_ + 30 - 60 * k, ty - 8 - 45 * k


def sitter(t, P, expr="focus", head_add=0.0, lean=.1, n=None, f=None, k=DK):
    x, hip = P["a"]["hip"]
    feet = people.sit_kw(x, hip, k)["feet"]
    kx, ky = keys_pt(P)
    n = n or (kx + 30, ky)
    f = f or (kx - 40, ky - 6)
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add, lean_add=lean,
                                                 arms=arms), n=n, f=f)


def typing_hands(P, t, speed=1.0, amp=1.0):
    kx, ky = keys_pt(P)
    s = t * 26 * speed
    return ((kx + 30 + 14 * amp * math.sin(s), ky - 10 * amp * max(0, math.sin(s * 1.7))),
            (kx - 40 + 14 * amp * math.sin(s + 2), ky - 6 - 10 * amp * max(0, math.sin(s * 1.3 + 1))))


def mouse(x, y, k=1.0, click=0.0):
    """Компьютерная мышь на столе: (x, y) — низ, кнопка проседает на click."""
    o = shape(ellipse_pts(x, y - 26 * k, 62 * k, 30 * k, 18), "#eef0f4", "", w=4, seed=1901)
    o += line([(x, y - 54 * k + 4 * click), (x, y - 30 * k)], 3, "#9aa0aa", taper=0, wmin=1, seed=1902)
    o += line([(x - 90 * k, y - 50 * k), (x - 60 * k, y - 34 * k)], 3, "#5b606b", taper=0, wmin=1, seed=1903)
    return o


def desk_body(t, tod="day", expr="focus", head_add=0.0, lean=.1, hands=None, dim=0.0, lap=None, cat_st=None, cat_at=None,
              extra_back="", extra_front="", v=SV, mouse_click=0.0):
    """Комната со столом: возвращает (svg, P, f)."""
    P = room(t, tod, v)
    o = [P["svg"], P["fg"], dark(dim), extra_back]
    A = P["a"]
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    n, f_ = hands if hands else typing_hands(P, t)
    fig = sitter(t, P, expr, head_add, lean, n=n, f=f_)
    o.append(fig["svg"])
    lsvg, lpt = laptop_at(P, t, **(lap or {}))
    o.append(lsvg)
    o.append(mouse(A["desk"][0] + 190, A["desk_top"] - 2, 1.0, mouse_click))
    layout.item("ноутбук", (lpt[0] - 130, lpt[1] - 260, lpt[0] + 130, lpt[1] + 12))
    if cat_st is not None:
        cx_, cy_ = cat_at or (A["desk"][0] + 250, A["desk_top"] - 4)
        o.append(cat(cx_, cy_, .42, t, cat_st))
    o.append(extra_front)
    return "".join(o), P, fig


def env_icon(x, y, k, t, t0, dot=1.0, open_u=0.0):
    """Конверт письма выскакивает пружинкой в t0 (до t0 его нет)."""
    if t < t0:
        return ""
    return fx.spring_in(screen.envelope(0, 0, k, open_u=open_u, dot=dot), x, y, t, t0)


def desk_box(P):
    dx_, ty = P["a"]["desk"]
    return (dx_ - 140, ty - 280, dx_ + 330, ty + 10)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """День: Дима жмёт и жмёт на ноутбук, над ноутбуком выскакивают конверты один за другим, на столе пустой лист письма;
    кот на столе таращится на Диму."""
    P = room(t, "day")
    kx, ky = keys_pt(P)
    tap = abs(math.sin(t * 11))
    jerk = bump(t, HIT, .04, .3)
    dx_, ty = P["a"]["desk"]
    lx = dx_ - 230
    back = PR.letter(lx, ty - 6, .75, rot=-8, write=0.0, seed=4)
    body, P, f = desk_body(t, "day", expr="strain" if t > HIT else "focus", head_add=.06 * jerk, lean=.18 - .05 * jerk,
                           hands=((kx + 30, ky - 22 * tap), (kx - 40, ky - 6)),
                           lap={"glow": 1.0, "shake_": 2.0, "screen_": "lines"}, mouse_click=tap,
                           cat_st=dict(look=(-.9, -.2), perk=1.0, tilt=8 * math.sin(t * 4), tail=14 * math.sin(t * 6)),
                           extra_back=back)
    # конверты над ноутбуком — по одному каждые 0,28 с (кадр 0 — уже два)
    pops = [-.6 + .28 * q for q in range(12)]
    pos = [(dx_ + 60, ty - 400), (dx_ + 230, ty - 440), (dx_ + 140, ty - 490), (dx_ + 320, ty - 370), (dx_ + 50, ty - 500)]
    shown = [q for q in pops if t >= q][-4:]
    for i, q in enumerate(shown):
        x, y = pos[int(round((q + .6) / .28)) % len(pos)]
        body += env_icon(x, y, .42, t, q)
    hx, hy = f["head"]
    body += fx.sweat(hx - 90, hy - 30, t, -1.0, dur=9.0, k=1.0)
    if mark:
        layout.prop("Дима за ноутбуком", camera.union([hero_box(), desk_box(P)]))
    return body


def frame_s01(t):
    """ХУК: Дима жмёт на ноутбук, конверты выскакивают, кот таращится."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 600, 1000, 1.18, 0, dx=dx, dy=dy)


def frame_s21(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s21")
    return loop_view(hook_body(tt), t, T0("s21"), T1("s21"), HIT, 600, 1000, 1.18)


# ───────────── боли ─────────────
def mail_screen(t, t_new=None, rows=4, empty_u=0.0):
    """Экран почты (центр 0,0, 620×400): синяя полоса, строки писем серыми полосами без слов."""
    o = rect(-310, -200, 310, -130, "#5b8fd0")
    for i in range(rows):
        y0 = -110 + 70 * i
        o += shape(lib.rect_pts(-290, y0, 290, y0 + 56), "#ffffff", "", w=2.4, seed=1910 + i)
        o += blob(lib.rrect(-270, y0 + 14, -120 - 30 * (i % 2), y0 + 28, 6), "#9aa3b4")
        o += blob(lib.rrect(-90, y0 + 22, 200 - 40 * (i % 3), y0 + 34, 6), "#d3d8e2")
    return o


def frame_s02(t):
    """«сорок раз в день»: вставка — ноутбук анфас с почтой, палец Димы жмёт «обновить» снова и снова, круговая стрелка
    крутится; на «сорок» сбоку выскакивает «40»."""
    a, b = T0("s02"), T1("s02")
    o = [PL.wall("#f3e3c4", "#c99a6a", seed=210)]
    o.append(PL.sky_window(880, 640, 300, 380, "day", t, curt=.8, curt_col="#e0a050", seed=21))
    o.append(rect(-1400, 1230, 2600, 2900, "#b9824e"))
    o.append(line([(-1400, 1230), (2600, 1230)], 5, seed=22))
    o.append(PR.mug(150, 1300, 1.4, col="red", coffee=True, steam=.6, t=t, seed=3))
    taps = [a + .05 + .22 * q for q in range(8)]
    pr = max(bump(t, q, .03, .12) for q in taps)
    spin = (t - a) * 900
    inner = mail_screen(t)
    inner += tf(f'<path d="M-30 -10 A32 32 0 1 1 -8 26" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/>'
                f'<path d="M-44 -26 L-26 -6 L-50 2 Z" fill="#ffffff"/>', 250, -166, .9, spin)
    o.append(screen.laptop_front(540, 1330, 1.0, inner, glow=.6))
    # рука Димы снизу справа, палец на тачпаде
    tx, ty = 600, 1300 - 26 * pr
    o.append(shape(lib.band([(tx + 560, ty + 460), (tx + 150, ty + 70)], 170, 130), "#d9a441", "", w=5, seed=5201))
    o.append(shape(lib.band([(tx + 170, ty + 80), (tx + 30, ty + 10)], 120, 84), "#ecc4a2", "", w=5, seed=5202))
    o.append(shape(lib.band([(tx + 40, ty + 14), (tx - 10, ty - 6)], 36, 30), "#f2d2b6", "", w=4, seed=5203))
    if t >= W(3):
        k40 = 1 + .25 * bump(t, W(3), .04, .2)
        o.append(fx.spring_in(text("40", 0, 0, 220 * k40, fill=RED_, stroke="#111", sw=16), 800, 760, t, W(3)))
        layout.add("text", (680, 610, 920, 830), "40")
    layout.prop("ноутбук с почтой", (540 - 400, 1330 - 480, 540 + 400, 1360))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(3), 10)
    return view("".join(o), 540 + dx, 1010 + dy, 1.0 + .08 * u, -1.0 * u, bg="#f3e3c4", t=t)


def frame_s03(t):
    """«а важное письмо так и не написал»: ближе — на столе крупно пустой лист письма с ручкой, Дима смотрит на него и
    отодвигает рукой к краю, тянется обратно к ноутбуку; на «не написал» — пот."""
    a, b = T0("s03"), T1("s03")
    P = room(t, "day")
    A = P["a"]
    dx_, ty = A["desk"]
    push = ease_io(ramp(t, W(11), W(13) - W(11) + .2))
    lx = dx_ + 200 + 40 * push
    letter = PR.letter(lx, ty - 6, .75, rot=8 - 4 * push, write=0.0, seed=4)
    letter += PR.pen(lx + 70, ty - 30, .7, rot=-70, seed=2)
    kx, ky = keys_pt(P)
    hand = (kx + 30, ky)
    body, P, f = desk_body(t, "day", expr="downcast" if t > W(12) else "squint82", head_add=-.08, lean=.2,
                           hands=(hand, (kx - 40, ky - 6)), lap={"glow": .8, "screen_": "lines"}, extra_front=letter)
    hx, hy = f["head"]
    body += fx.sweat(hx - 80, hy - 30, t, W(13), dur=1.2, k=1.0)
    layout.prop("пустой лист письма", (lx - 110, ty - 210, lx + 110, ty + 10))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(13), 7)
    return view(body, A["hip"][0] + 300 + 20 * u + dx, A["hip"][1] - 200 + dy, 1.42 + .06 * u, 0, t=t)


def frame_s04(t):
    """«Открыл, ничего нового, закрыл»: Дима откидывает крышку ноутбука, на «ничего нового» пожимает плечами (пустой
    экран почты), на «закрыл» захлопывает крышку."""
    a, b = T0("s04"), T1("s04")
    op = ease_out(ramp(t, a - .05, .3)) * (1 - ease_in(ramp(t, W(17) - .05, .2)))
    P = room(t, "day")
    lid = PR.laptop_pts(P["a"]["desk"][0] + 30, P["a"]["desk_top"] - 8, .62, open_=max(.02, op), turn=-.75)["lid_top"]
    shrug = bump(t, W(15) + .1, .2, .5)
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "day", expr="calm82" if t < W(17) else "downcast", head_add=.04 * shrug, lean=.1,
                           hands=((lid[0] - 6, lid[1] + 12) if (t < W(14) + .3 or t > W(17) - .3) else (kx + 30, ky - 40 * shrug),
                                  (kx - 40, ky - 6 - 30 * shrug)),
                           lap={"open_": max(.02, op), "glow": .6 * op, "screen_": "page"})
    if W(15) <= t < W(17):
        body += fx.question(P["a"]["desk"][0] + 60, P["a"]["desk_top"] - 380, t, W(15), dur=1.4, k=.8)
    body += PR.dust_puff(lid[0], P["a"]["desk_top"] - 20, .35, ramp(t, W(17) + .1, .3), seed=7)
    layout.prop("Дима и ноутбук", camera.union([hero_box(), desk_box(P)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(17) + .12, 8)
    return view(body, 600 + 20 * u + dx, 1000 + dy, 1.12 + .05 * u, 0, t=t)


def frame_s05(t):
    """«и через пять минут опять открыл»: часы на стене, минутная стрелка прыгает на «пять», Дима барабанит пальцами по
    закрытому ноутбуку и на «опять открыл» снова откидывает крышку."""
    a, b = T0("s05"), T1("s05")
    P = room(t, "day")
    A = P["a"]
    jump = ease_out(ramp(t, W(20), .25))
    clx, cly = A["desk"][0] - 140, 560
    ah, am = PR.clock_hm(3, 10 + 5 * jump)
    clock = PR.glow(clx, cly, 200, .5 * bump(t, W(20), .05, .5), "#ffe9a8") + PR.clock(clx, cly, 80 * (1 + .15 * bump(t, W(20), .05, .3)), ah, am, seed=5)
    op = ease_out(ramp(t, W(22) + .1, .3))
    lid = PR.laptop_pts(A["desk"][0] + 30, A["desk_top"] - 8, .62, open_=max(.02, op), turn=-.75)["lid_top"]
    kx, ky = keys_pt(P)
    drum = 12 * abs(math.sin(t * 14))
    hands = ((kx + 30, ky - drum), (kx - 40, ky - 6)) if t < W(22) else ((lid[0] - 6, lid[1] + 12), (kx - 40, ky - 6))
    body, P, f = desk_body(t, "day", expr="squint82", head_add=.04 * math.sin(t * 3), lean=.12, hands=hands,
                           lap={"open_": max(.02, op), "glow": .7 * op, "screen_": "page"}, extra_back=clock)
    layout.prop("часы и Дима", camera.union([hero_box(), (clx - 100, cly - 100, clx + 100, cly + 100)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(23), 6)
    return view(body, 600 + 20 * u + dx, 960 + dy, 1.06 + .05 * u, 0, t=t)


def frame_s06(t):
    """«Знаешь, почему так тянет проверять?»: кот прыгает с пола на стол, садится и смотрит на зрителя, над ним «?»;
    Дима тянется к ноутбуку."""
    a, b = T0("s06"), T1("s06")
    P = room(t, "day")
    dx_, ty = P["a"]["desk"]
    tl = a + .45
    j = ease_io(ramp(t, a - .05, tl - a + .05))
    x0, y0 = dx_ + 420, FLR
    x1, y1 = dx_ + 270, ty - 4
    cx_ = x0 + (x1 - x0) * j
    cy_ = y0 + (y1 - y0) * j - 260 * math.sin(math.pi * j)
    st = dict(look=(-.9, -.2) if j < 1 else (0, .05), legs=1.0 if 0 < j < 1 else 0.0, perk=1.0, smile=.5 * ramp(t, tl, .2),
              tilt=8 * ramp(t, W(25), .2), tail=14 * math.sin(t * 4))
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "day", expr="focus", head_add=.03, lean=.24, hands=((kx + 40, ky - 10), (kx - 30, ky - 6)),
                           lap={"glow": .8, "screen_": "page"}, cat_st=st, cat_at=(cx_, cy_))
    if t > tl:
        body += PR.dust_puff(x1, y1, .5, ramp(t, tl, .4), seed=5)
    body += fx.question(x1 + 30, y1 - 300, t, W(25), dur=1.6, k=1.1)
    layout.prop("кот на столе", (x1 - 90, y1 - 180, x1 + 110, y1 + 6))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, tl, 7)
    return view(body, 650 + 30 * u + dx, 1000 + dy, 1.1 + .06 * u, 0, t=t)


def frame_s07(t):
    """«Вдруг там что-то срочное»: над Димой облако мысли с конвертом и красным «!», Дима подаётся к экрану."""
    a, b = T0("s07"), T1("s07")
    lean = .14 + .12 * ease_io(ramp(t, a, W(32) - a))
    P = room(t, "day")
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "day", expr="scared", head_add=.04, lean=lean, hands=((kx + 30, ky - 8), (kx - 40, ky - 6)),
                           lap={"glow": .8, "screen_": "page"},
                           cat_st=dict(look=(-.9, -.3), perk=1.0, tail=10 * math.sin(t * 4)), cat_at=(P["a"]["desk"][0] + 280, FLR))
    hx, hy = f["head"]
    cu = fx.spring(t, a + .05) if t > a + .05 else 0.0
    inner = screen.envelope(0, 10, .38, dot=0.0)
    if t >= W(32):
        inner += fx.spring_in(text("!", 0, 0, 130, fill=RED_, stroke="#111", sw=12), 70, -40, t, W(32))
    body += PR.thought_cloud(hx + 170, hy - 300, 1.15, w=300, h=200, u=cu, seed=6, inner=inner)
    layout.prop("облако со срочным письмом", (hx + 0, hy - 420, hx + 340, hy - 180))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(32), 7)
    return view(body, 600 + 20 * u + dx, 960 + dy, 1.08 + .05 * u, 0, t=t)


def frame_s08(t):
    """«проверка на секунду успокаивает»: Дима щёлкает мышью, облако лопается, он выдыхает и откидывается, улыбается."""
    a, b = T0("s08"), T1("s08")
    rel = ease_io(ramp(t, W(35), W(36) - W(35) + .3))
    P = room(t, "day")
    A = P["a"]
    mx, my = A["desk"][0] + 190, A["desk_top"] - 30
    clk = bump(t, a + .15, .04, .15)
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "day", expr="relief" if rel > .3 else "focus", head_add=.06 * rel, lean=.18 - .22 * rel,
                           hands=((mx - 10, my) if rel < .5 else (kx + 30, ky), (kx - 40, ky - 6)), mouse_click=clk,
                           lap={"glow": .7, "screen_": "page"})
    hx, hy = f["head"]
    if t < a + .35:
        body += PR.thought_cloud(hx + 170, hy - 300, 1.15 * (1 - ramp(t, a + .15, .2)), w=300, h=200, u=1.0, seed=6,
                                 inner=screen.envelope(0, 10, .38, dot=0.0))
    body += PR.puff_cloud(hx + 170, hy - 300, 1.0, ramp(t, a + .15, .4), seed=4)
    body += fx.sparks(hx + 60, hy - 160, t, W(36), dur=.8, k=.8, seed=3)
    layout.prop("Дима выдыхает", camera.union([hero_box(), desk_box(P)]))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 600 + 20 * u, 980, 1.1 + .05 * u, 0, t=t)


def frame_s09(t):
    """«а потом тревога возвращается»: ближе, комната чуть темнее, тучка снова наползает на Диму, он ёрзает и потеет,
    рука сама тянется к мыши."""
    a, b = T0("s09"), T1("s09")
    P = room(t, "day")
    A = P["a"]
    back = ease_out(ramp(t, a, W(40) - a + .2))
    mx, my = A["desk"][0] + 190, A["desk_top"] - 30
    kx, ky = keys_pt(P)
    reach = ease_io(ramp(t, W(39), .5))
    fid = 6 * math.sin(t * 9)
    body, P, f = desk_body(t, "day", expr="wince", head_add=-.04 + .02 * math.sin(t * 9), lean=.12 + .1 * reach,
                           hands=((kx + 30 + (mx - kx - 40) * reach, ky + (my - ky) * reach + fid), (kx - 40, ky - 6)),
                           dim=.12 * back, lap={"glow": .7, "screen_": "page"})
    hx, hy = f["head"]
    sx = 1100 - (1100 - hx - 30) * back
    body += PR.storm(sx, hy - 170, w=380, h=190, seed=9, flash=.6 * bump(t, W(40), .04, .3))
    body += fx.sweat(hx - 80, hy - 20, t, W(40), dur=1.4, k=1.1)
    layout.prop("тучка над Димой", (sx - 200, hy - 380, sx + 200, hy - 160))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(40), 8)
    return view(body, A["hip"][0] + 220 + 20 * u + dx, A["hip"][1] - 260 + dy, 1.45 + .06 * u, 0, t=t)


# ───────────── исследование ─────────────
def week_strip(x, y, crossed=0, t=0.0, t_cross=None):
    """Полоса недели на стене: семь пустых клеток без надписей; первые crossed зачёркнуты красным."""
    o = [shape(lib.rect_pts(x - 330, y - 70, x + 330, y + 70), "#fbfaf4", "", w=5, seed=1950)]
    for i in range(7):
        cx_ = x - 270 + 90 * i
        o.append(shape(lib.rect_pts(cx_ - 36, y - 40, cx_ + 36, y + 40), "#ffffff", "", w=3, seed=1951 + i))
        if i < crossed:
            u = 1.0 if t_cross is None else clamp(ramp(t, t_cross[i], .12))
            if u > .01:
                o.append(line([(cx_ - 26, y - 28), (cx_ - 26 + 52 * u, y - 28 + 56 * u)], 7, RED_, taper=0, wmin=1, seed=1960 + i))
    return "".join(o)


def office(t, crossed=0, t_cross=None, **kw):
    """«Офис опыта»: светлая комната со столом другого варианта, полоса недели на стене над столом."""
    back = week_strip(560, 520, crossed, t, t_cross)
    return desk_body(t, "day", v=OV, extra_back=back, **kw)


def frame_s10(t):
    """«В Ванкувере взрослые неделю проверяли почту»: светлый офис, Дима-участник за ноутбуком, на «неделю» полоса недели
    вспыхивает; кот сидит на подоконнике."""
    a, b = T0("s10"), T1("s10")
    body, P, f = office(t, expr="focus", hands=typing_hands(room(t, "day", OV), t, .7, .8), lap={"glow": .5, "screen_": "page"},
                        cat_st=dict(look=(-.8, .1), tail=10 * math.sin(t * 3)), cat_at=(P_cat(t)))
    body += PR.glow(560, 520, 380, .45 * bump(t, W(44), .05, .6), "#ffe9a8")
    body += fx.sparks(560, 430, t, W(44), dur=.8, k=.8, seed=4)
    layout.prop("Дима в офисе", camera.union([hero_box(), (230, 450, 890, 590)]))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 560 + 30 * u, 960, .98 + .06 * u, 0, t=t)


def P_cat(t):
    P = room(t, "day", OV)
    return (P["a"]["desk"][0] - 520, FLR)


def frame_s11(t):
    """«только три раза в день»: над ноутбуком три конверта появляются по одному, на «три» — «3» сбоку; Дима кивает."""
    a, b = T0("s11"), T1("s11")
    body, P, f = office(t, expr="calm_smile", head_add=.04 * math.sin(t * 5), lap={"glow": .5, "screen_": "page"},
                        hands=typing_hands(room(t, "day", OV), t, .5, .6))
    dx_, ty = P["a"]["desk"]
    pops = [a + .05, a + .25, W(48)]
    for i, q in enumerate(pops):
        body += env_icon(dx_ - 120 + 150 * i, ty - 400, .42, t, q, dot=1.0 if i == 2 else 0.0)
    if t >= W(48):
        body += fx.spring_in(text("3", 0, 0, 200 * (1 + .25 * bump(t, W(48), .04, .2)), fill=RED_, stroke="#111", sw=16),
                             dx_ + 300, ty - 620, t, W(48))
        layout.add("text", (dx_ + 220, ty - 720, dx_ + 380, ty - 520), "3")
    layout.prop("три письма", (dx_ - 200, ty - 480, dx_ + 240, ty - 320))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(48), 7)
    return view(body, 640 + 20 * u + dx, 940 + dy, 1.05 + .05 * u, 0, t=t)


def frame_s12(t):
    """«И к концу недели»: клетки недели зачёркиваются одна за другой до последней; Дима спокойно печатает."""
    a, b = T0("s12"), T1("s12")
    tc = [a + .02 + (W(55) - a + .1) * i / 6 for i in range(7)]
    body, P, f = office(t, crossed=7, t_cross=tc, expr="calm82", hands=typing_hands(room(t, "day", OV), t, .6, .7),
                        lap={"glow": .5, "screen_": "lines"})
    body += PR.glow(560 + 270, 520, 140, .5 * bump(t, tc[-1], .05, .4), "#ffe9a8")
    layout.prop("неделя на стене", (230, 450, 890, 590))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 560, 860 + 20 * u, 1.0 + .06 * u, 0, t=t)


def frame_s13(t):
    """«напряжения у них было заметно меньше»: Дима откидывается на стуле, тянется и улыбается; тучка над ним тает до
    облачка и исчезает, на «меньше» — искры."""
    a, b = T0("s13"), T1("s13")
    melt = ease_io(ramp(t, a, W(61) - a))
    up = ease_out(ramp(t, W(59), .5))
    P = room(t, "day", OV)
    hx0, hy0 = P["a"]["hip"]
    n = (hx0 + 150 + 150 * up, hy0 - 330 - 280 * up)
    f_ = (hx0 + 20 - 150 * up, hy0 - 320 - 280 * up)
    body, P, f = office(t, crossed=7, expr="relief" if up > .3 else "calm82", head_add=.1 * up, lean=.08 - .16 * up,
                        hands=(n, f_) if up > .02 else None, lap={"glow": .4, "screen_": "lines"})
    hx, hy = f["head"]
    k = 1 - melt
    if k > .05:
        body += PR.storm(hx + 30, hy - 190, w=380 * k, h=190 * k, seed=9)
    body += fx.sparks(hx + 30, hy - 230, t, W(61), dur=.9, k=1.0, seed=8)
    layout.prop("Дима выдохнул", camera.union([hero_box(), desk_box(P)]))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 600 + 20 * u, 980, 1.06 + .05 * u, 0, t=t)


# ───────────── решение ─────────────
def clock_scene_hm(t, a, slots):
    """Часы по слотам [(t0, h, m)] — стрелки прыгают в t0 с пружинкой."""
    h, m, t0 = slots[0][1], slots[0][2], slots[0][0]
    for s in slots:
        if t >= s[0]:
            t0, h, m = s
    return h, m, t0


def frame_s14(t):
    """«Поэтому теперь Дима открывает почту утром»: утро, Дима с кружкой в руке, на «теперь» лампочка-идея, на «утром»
    открывает ноутбук, часы на стене утренние; кот на столе потягивается."""
    a, b = T0("s14"), T1("s14")
    P = room(t, "morning")
    A = P["a"]
    op = ease_out(ramp(t, W(66), .3))
    lid = PR.laptop_pts(A["desk"][0] + 30, A["desk_top"] - 8, .62, open_=max(.02, op), turn=-.75)["lid_top"]
    clx, cly = A["desk"][0] - 140, 560
    ah, am = PR.clock_hm(8, 0)
    clock = PR.glow(clx, cly, 200, .5 * bump(t, W(67), .05, .5), "#ffe9a8") + PR.clock(clx, cly, 80, ah, am, seed=5)
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "morning", expr="proud82", head_add=.04, lean=.08,
                           hands=((lid[0] - 6, lid[1] + 12) if t > W(65) else (kx + 30, ky - 30), (kx - 60, ky - 40)),
                           lap={"open_": max(.02, op), "glow": .6 * op, "screen_": "page"}, extra_back=clock,
                           cat_st=dict(look=(-.8, -.2), smile=.8, squint=.5, tail=16 * math.sin(t * 4)))
    mx, my = f["hold"] if "hold" in f else (kx - 60, ky - 40)
    hx, hy = f["head"]
    body += fx.idea(hx + 170, hy - 200, t, W(63), dur=1.4, k=1.0)
    layout.prop("Дима утром у ноутбука", camera.union([hero_box(), desk_box(P)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(67), 6)
    return view(body, 600 + 20 * u + dx, 980 + dy, 1.06 + .05 * u, 0, t=t)


def frame_s15(t):
    """«в обед и вечером»: стрелки часов прыгают на «обед» и «вечером», небо за окном меняется (день → вечер), Дима на
    каждом слове щёлкает мышью и открывает почту, конверт выскакивает над ноутбуком."""
    a, b = T0("s15"), T1("s15")
    eve = t >= W(71)
    tod = "evening" if eve else "day"
    P = room(t, tod)
    A = P["a"]
    clx, cly = A["desk"][0] - 140, 560
    h, m, t0 = clock_scene_hm(t, a, [(a - 1, 13, 0), (W(71), 19, 0)])
    ah, am = PR.clock_hm(h, m)
    clock = PR.glow(clx, cly, 200, .5 * bump(t, max(t0, a), .05, .5), "#ffe9a8")
    clock += PR.clock(clx, cly, 80 * (1 + .15 * bump(t, max(t0, a), .05, .3)), ah, am, seed=5)
    mx, my = A["desk"][0] + 190, A["desk_top"] - 30
    clk = max(bump(t, W(69), .04, .15), bump(t, W(71), .04, .15))
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, tod, expr="calm_smile", head_add=.03, lean=.12, hands=((mx - 10, my + 4 * clk), (kx - 40, ky - 6)),
                           dim=.1 if eve else 0.0, mouse_click=clk, lap={"glow": .7, "screen_": "page"}, extra_back=clock)
    dx_, ty = A["desk"]
    body += env_icon(dx_ + 30, ty - 420, .42, t, W(69) if not eve else W(71), dot=0.0, open_u=ramp(t, (W(69) if not eve else W(71)) + .2, .3))
    layout.prop("часы и почта", camera.union([hero_box(), (clx - 100, cly - 100, clx + 100, cly + 100), desk_box(P)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(71) if eve else W(69), 6)
    return view(body, 600 + 20 * u + dx, 960 + dy, 1.04 + .04 * u, 0, t=t)


def frame_s16(t):
    """«а между ними пишет своё письмо»: день, почта закрыта, Дима сосредоточенно печатает, на экране растут строки
    письма; рядом на столе кот смотрит в экран."""
    a, b = T0("s16"), T1("s16")
    P = room(t, "day")
    body, P, f = desk_body(t, "day", expr="focus", head_add=.02, lean=.14, hands=typing_hands(P, t, 1.0, 1.0),
                           lap={"glow": .5, "screen_": "lines"},
                           cat_st=dict(look=(-.8, -.1), perk=1.0, smile=.5, tail=12 * math.sin(t * 3)), cat_at=(P["a"]["desk"][0] + 330, FLR))
    dx_, ty = P["a"]["desk"]
    # лист письма растёт строками над ноутбуком (что печатает Дима)
    wr = ease_io(ramp(t, a + .1, b - a - .2))
    body += PR.glow(dx_ + 260, ty - 440, 240, .3, "#fff3c0")
    body += PR.letter(dx_ + 260, ty - 330, .8, rot=6, write=wr, seed=8)
    layout.prop("письмо пишется", (dx_ + 160, ty - 560, dx_ + 360, ty - 320))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 620 + 20 * u, 980, 1.08 + .05 * u, 0, t=t)


def frame_s17(t):
    """«Почта закрыта, письмо отправлено»: Дима жмёт клавишу, из ноутбука вылетает бумажный самолётик и улетает в окно,
    искры; Дима вскидывает руку."""
    a, b = T0("s17"), T1("s17")
    P = room(t, "day")
    A = P["a"]
    dx_, ty = A["desk"]
    send = W(80) + .1
    fly = ease_in(ramp(t, send, .9))
    kx, ky = keys_pt(P)
    win = t > send + .2
    pr = bump(t, W(79), .04, .15) + bump(t, send - .05, .04, .15)
    hands = ((kx + 30, ky + 6 * pr), (kx - 40, ky - 6)) if not win else ((A["hip"][0] + 200, A["hip"][1] - 640), (kx - 40, ky - 6))
    body, P, f = desk_body(t, "day", expr="laugh82" if win else "focus", head_add=.06 * win, lean=.12 - .1 * win, hands=hands,
                           lap={"glow": .7, "screen_": "lines"})
    if t >= send - .05:
        px = dx_ + 30 + 330 * fly
        py = ty - 300 - 380 * fly
        body += paper.paper_plane(px, py, .9 + .3 * fly, -18)
        body += fx.sparks(dx_ + 30, ty - 300, t, send, dur=.8, k=.9, seed=11)
        layout.item("самолётик-письмо", (px - 140, py - 120, px + 140, py + 120))
    layout.prop("Дима жмёт отправить", camera.union([hero_box(), desk_box(P)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, send, 7)
    return view(body, 640 + 20 * u + dx, 960 + dy, 1.06 + .04 * u, 0, t=t)


def frame_s18(t):
    """«а кот спит на мышке»: ближе, кот свернулся клубком на мышке у ноутбука, zzz; Дима улыбается и гладит его."""
    a, b = T0("s18"), T1("s18")
    P = room(t, "evening")
    A = P["a"]
    dx_, ty = A["desk"]
    cx_, cy_ = dx_ + 170, ty - 2
    pet = 10 * math.sin(t * 4)
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "evening", expr="calm_smile", head_add=.05, lean=.16, dim=.08,
                           hands=((cx_ - 30 + pet, cy_ - 120), (kx - 40, ky - 6)), lap={"glow": .3, "screen_": "page"})
    body += PR.glow(cx_, cy_ - 80, 300, .35, "#ffd58a")
    body += CT.curl(cx_, cy_, .5, dict(breath=1.0, squint=0.0), t)
    body += fx.zzz(cx_ + 80, cy_ - 200, t, W(84), k=.9)
    body += fx.heart(A["hip"][0] + 120, A["hip"][1] - 560, t, W(86), dur=1.0, k=.8)
    layout.prop("кот спит на мышке", (cx_ - 140, cy_ - 150, cx_ + 140, cy_ + 6))
    u = ease_io(ramp(t, a, b - a))
    return view(body, A["hip"][0] + 280 + 20 * u, A["hip"][1] - 220, 1.4 + .06 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s19(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно с первого кадра; Дима слева, кот прыгает к нему."""
    return cta_code(t, T0("s19"), T1("s19"))


def frame_s20(t):
    """«тоже проверяешь почту каждые пять минут»: день, Дима тянется к мыши, кот на столе кладёт лапу ему на руку; Дима
    оборачивается и улыбается."""
    a, b = T0("s20"), T1("s20")
    P = room(t, "day")
    A = P["a"]
    dx_, ty = A["desk"]
    turn = ramp(t, W(94), .3)
    mx, my = dx_ + 190, ty - 30
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "day", expr="focus" if turn < .5 else "calm_smile", head_add=.04 * turn, lean=.18 - .08 * turn,
                           hands=((mx - 10, my), (kx - 40, ky - 6)), lap={"glow": .5, "screen_": "page"})
    cx_, cy_ = dx_ + 310, ty - 4
    st = dict(look=(-.9, -.1), smile=.7, tail=14 * math.sin(t * 4))
    st.update(pose.paw(cx_, cy_, .42, (mx + 20, my - 10 + 6 * math.sin(t * 9)), side="l"))
    body += cat(cx_, cy_, .42, t, st)
    body += fx.heart(cx_ - 20, cy_ - 230, t, W(96), dur=1.0, k=.8)
    layout.prop("Дима и кот", camera.union([hero_box(), (cx_ - 100, cy_ - 180, cx_ + 110, cy_ + 6)]))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 620 + 20 * u, 1000, 1.1 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
