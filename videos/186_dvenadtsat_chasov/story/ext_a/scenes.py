"""Рилс 186 «12 ЧАСОВ ЗА НОУТБУКОМ» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только
из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места кита: комната со столом (ночь → вечер → день), «лаборатория» (та же комната другого варианта с монитором, доской
графика и столиком второго задания), кухня с окном. Дима целиком и в действии в каждом бытовом плане; кот — в хуке,
в «Знаешь, почему», в решении (провожает до кухни) и в призыве."""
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
SV = 0                        # комната Димы: окно справа, стол справа, стул слева, шкаф слева
LV = 2                        # «лаборатория»: тот же план комнаты, другие цвета
KV = 0                        # кухня: окно слева, стол справа
DK = .8                       # Дима сидя за столом


def HIPY(k):
    """Таз стоящего/идущего Димы на полу мест кита."""
    return FLR - (people.LEG_LEN - 12) * k - 6


def dstand(x, t, expr="proud82", pose_="d82_rest", k=.84, **kw):
    return stand(x, t, expr, pose_, k=k, fl=FLR, **kw)


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def dark(u, col="#1d2448"):
    """Затемнение комнаты своим слоем (класть до героев)."""
    return rect(-1400, -1400, 2600, 2900, col, u) if u > .005 else ""


# ───────────── стол, ноутбук, Дима за столом ─────────────
def room(t, tod="night", v=SV):
    return PL.study(t, tod=tod, v=v, laptop=False, lamp=1.0)


def laptop_at(P, t, k=.62, open_=1.0, screen="page", glow=.6, shake_=0.0, off=0.0):
    """Ноутбук на столе справа от Димы, повёрнут к нему (turn), ниже лица."""
    dx_, ty = P["a"]["desk"]
    x = dx_ + 30 + off + shake_ * math.sin(t * 70)
    return PR.laptop(x, ty - 8, k, open_=open_, screen=screen, t=t, turn=-.75, glow=glow), (x, ty - 8)


def keys_pt(P, k=.62):
    dx_, ty = P["a"]["desk"]
    return dx_ + 30 - 60 * k, ty - 8 - 45 * k


def sitter(t, P, expr="focus", head_add=0.0, lean=.1, n=None, f=None, k=DK):
    """Дима на стуле у стола; n, f — цели рук (иначе руки на клавиатуре)."""
    x, hip = P["a"]["hip"]
    feet = people.sit_kw(x, hip, k)["feet"]
    kx, ky = keys_pt(P)
    n = n or (kx + 30, ky)
    f = f or (kx - 40, ky - 6)
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add, lean_add=lean,
                                                 arms=arms), n=n, f=f)


def typing_hands(P, t, speed=1.0, amp=1.0):
    """Цели рук при печати: пальцы бегают по клавишам."""
    kx, ky = keys_pt(P)
    s = t * 26 * speed
    return ((kx + 30 + 14 * amp * math.sin(s), ky - 10 * amp * max(0, math.sin(s * 1.7))),
            (kx - 40 + 14 * amp * math.sin(s + 2), ky - 6 - 10 * amp * max(0, math.sin(s * 1.3 + 1))))


def desk_body(t, tod, expr="focus", head_add=0.0, lean=.1, hands=None, dim=0.0, lap=None, cat_st=None, cat_at=None, extra_front=""):
    """Комната со столом: возвращает (svg, P, f)."""
    P = room(t, tod)
    o = [P["svg"], P["fg"], dark(dim)]
    A = P["a"]
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    n, f_ = hands if hands else typing_hands(P, t)
    fig = sitter(t, P, expr, head_add, lean, n=n, f=f_)
    o.append(fig["svg"])
    lsvg, lpt = laptop_at(P, t, **(lap or {}))
    o.append(lsvg)
    layout.item("ноутбук", (lpt[0] - 130, lpt[1] - 260, lpt[0] + 130, lpt[1] + 12))
    if cat_st is not None:
        cx_, cy_ = cat_at or (A["desk"][0] + 250, A["desk_top"] - 4)
        o.append(cat(cx_, cy_, .42, t, cat_st))
    o.append(extra_front)
    return "".join(o), P, fig


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Ночь: Дима бешено печатает, голова клюёт и вздрагивает, ноутбук трясётся, кот на столе таращится на него."""
    nod = .5 + .5 * math.sin(t * 7)
    jerk = bump(t, HIT, .04, .3)
    body, P, f = desk_body(t, "night", expr="strain" if t > HIT else "sleepy", head_add=-.14 * nod * (1 - jerk) + .1 * jerk,
                           lean=.16 - .05 * jerk, hands=typing_hands(P_ROOM(t, "night"), t, 1.6, 1.4),
                           lap={"glow": 1.0, "shake_": 2.5, "screen": "lines"},
                           cat_st=dict(look=(-.9, -.2), perk=1.0, tilt=8 * math.sin(t * 4), tail=14 * math.sin(t * 6)))
    hx, hy = f["head"]
    body += fx.sweat(hx - 90, hy - 30, t, -1.0, dur=9.0, k=1.0)
    body += PR.glow(P["a"]["desk"][0], P["a"]["desk_top"] - 140, 260, .45, "#dde8ff")
    if mark:
        dx_, ty = P["a"]["desk"]
        layout.prop("Дима за ноутбуком", camera.union([hero_box(), (dx_ - 140, ty - 280, dx_ + 330, ty + 10)]))
    return body


def P_ROOM(t, tod):
    return room(t, tod)


def frame_s01(t):
    """ХУК: ночь, Дима бешено печатает, клюёт носом, вздрагивает на ударе; кот на столе."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, 610, 960, 1.28, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt), t, T0("s20"), T1("s20"), HIT, 610, 960, 1.28)


# ───────────── боли ─────────────
def frame_s02(t):
    """«ноутбуком двенадцать часов»: ночь, Дима откидывается, тянет руки вверх и зевает; кот зевает тоже; zzz."""
    a, b = T0("s02"), T1("s02")
    P = room(t, "night")
    up = ease_out(ramp(t, a - .1, W(4) - a + .1))
    hx0, hy0 = P["a"]["hip"]
    n = (hx0 + 150 + 170 * up, hy0 - 330 - 300 * up)
    f_ = (hx0 + 20 - 170 * up, hy0 - 320 - 300 * up)
    body, P, f = desk_body(t, "night", expr="sleepy", head_add=.18 * up, lean=.1 - .2 * up, hands=(n, f_),
                           lap={"glow": 1.0, "screen": "page"},
                           cat_st=dict(look=(-.6, -.3), squint=up, smile=.2, tail=10 * math.sin(t * 3)))
    hx, hy = f["head"]
    body += fx.zzz(hx + 120, hy - 140, t, W(4), k=1.1)
    layout.prop("Дима за ноутбуком", camera.union([hero_box(), (P["a"]["desk"][0] - 140, P["a"]["desk_top"] - 280,
                                                                 P["a"]["desk"][0] + 330, P["a"]["desk_top"] + 10)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(4), 6)
    return view(body, 600 + 20 * u + dx, 1000 + dy, 1.12 + .05 * u, 0, t=t)


def list_screen(n_done, pulse=0.0):
    """Экран ноутбука вставки: список из двенадцати строк-клеток (серые полосы), отмечены первые n_done."""
    o = []
    for i in range(12):
        col, row = i % 2, i // 2
        x0, y0 = -190 + 200 * col, -250 + 38 * row
        done = i < n_done
        o.append(shape(lib.rect_pts(x0, y0, x0 + 26, y0 + 26), "#ffffff" if not done else "#dff3d6", "", w=2.6, seed=900 + i))
        o.append(blob(lib.rrect(x0 + 40, y0 + 6, x0 + 160 - 30 * ((i * 7) % 3), y0 + 20, 6), "#c9ccd6"))
        if done:
            k = 1 + .3 * pulse
            o.append(PR.check_mark(x0 + 13, y0 + 12, .32 * k, u=1.0, col="#3c9a4a", seed=920 + i))
    return "".join(o)


def frame_s03(t):
    """«а сделал работы часа на два»: вставка — ноутбук крупно, список из двенадцати клеток, рука Димы на тачпаде; отмечены
    только две, на «два» они вспыхивают, остальные пустые."""
    a, b = T0("s03"), T1("s03")
    o = [PL.wall("#3e4470", "#6b5a4a", seed=310)]
    o.append(PL.sky_window(860, 700, 300, 380, "night", t, curt=.6, curt_col="#5a4a8a", seed=33))
    o.append(rect(-1400, 1180, 2600, 2900, "#8a6038"))
    o.append(line([(-1400, 1180), (2600, 1180)], 5, seed=34))
    o.append(PR.mug(170, 1250, 1.6, col="blue", coffee=True, steam=.3, t=t, seed=3))
    o.append(PR.glow(540, 900, 600, .35, "#dde8ff"))
    o.append(PR.laptop(540, 1330, 1.75, open_=1.0, screen="page", t=t))
    pul = bump(t, W(11), .05, .4)
    n_done = 1 if t < W(8) else 2
    o.append(tf(list_screen(n_done, pul), 540, 1150, 1.75 / 1.0 * .62, 0))
    o.append(PR.glow(540, 960, 220, .5 * pul, "#bff0b0"))
    # рука Димы на тачпаде: рукав худи справа снизу, палец двигает курсор
    tx, ty = 540 + 30 * math.sin(t * 3), 1330 - 30
    o.append(shape(lib.band([(tx + 620, ty + 420), (tx + 150, ty + 60)], 170, 130), "#d9a441", "", w=5, seed=5201))
    o.append(shape(lib.band([(tx + 170, ty + 80), (tx + 30, ty + 10)], 120, 84), "#ecc4a2", "", w=5, seed=5202))
    o.append(shape(lib.band([(tx + 40, ty + 14), (tx - 10, ty - 6)], 36, 30), "#f2d2b6", "", w=4, seed=5203))
    layout.prop("ноутбук со списком", (540 - 430, 1330 - 600, 540 + 430, 1360))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(11), 10)
    return view("".join(o), 540 + dx, 1020 + dy, 1.0 + .1 * u, -1.0 * u, bg="#3e4470", t=t)


def frame_s04(t):
    """«К вечеру он читал одну строчку по пять раз»: вечер, ближе — Дима щурится в экран, голова ходит по строке и
    возвращается к началу (пять раз), палец ведёт по экрану; «×5» сбоку на «пять»."""
    a, b = T0("s04"), T1("s04")
    P = room(t, "evening")
    reads = [a + .15 + (W(19) - a - .2) * q / 4 for q in range(5)]
    ph = 0.0
    for q in reads:
        if t >= q:
            ph = clamp((t - q) / max(.2, (W(19) - a - .2) / 4))
    kx, ky = keys_pt(P)
    sx, sy = P["a"]["desk"][0] + 30, P["a"]["desk_top"] - 150
    finger = (sx - 70 + 110 * ph, sy + 10)
    body, P, f = desk_body(t, "evening", expr="squint82", head_add=.05 * math.sin(math.pi * ph), lean=.18 + .04 * ph,
                           hands=(finger, (kx - 40, ky - 6)), dim=.12, lap={"glow": .8, "screen": "lines"})
    body += PR.glow(sx, sy, 160, .25 + .25 * bump(t, reads[-1], .05, .3), "#fff3a0")
    if t >= W(19):
        body += fx.spring_in(text("×5", 0, 0, 190 * (1 + .25 * bump(t, W(19), .04, .2)), fill="#e2453a", stroke="#111", sw=14),
                             P["a"]["desk"][0] + 300, 700, t, W(19))
        layout.add("text", (P["a"]["desk"][0] + 200, 600, P["a"]["desk"][0] + 400, 780), "×5")
    hx, hy = f["head"]
    body += fx.sweat(hx - 80, hy - 20, t, W(19), dur=1.0, k=1.0)
    layout.prop("Дима и ноутбук", camera.union([hero_box(), (sx - 140, sy - 130, sx + 140, sy + 150)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(19), 8)
    return view(body, P["a"]["hip"][0] + 210 + 30 * u + dx, P["a"]["hip"][1] - 230 + dy, 1.5 + .08 * u, 0, t=t)


def frame_s05(t):
    """«Знаешь, почему»: кот прыгает с пола на стол, садится и смотрит на зрителя, над ним «?»; Дима сник за ноутбуком."""
    a, b = T0("s05"), T1("s05")
    P = room(t, "evening")
    dx_, ty = P["a"]["desk"]
    tl = a + .45
    j = ease_io(ramp(t, a - .05, tl - a + .05))
    x0, y0 = dx_ + 420, FLR
    x1, y1 = dx_ + 250, ty - 4
    cx_ = x0 + (x1 - x0) * j
    cy_ = y0 + (y1 - y0) * j - 260 * math.sin(math.pi * j)
    st = dict(look=(-.9, -.2) if j < 1 else (0, .05), legs=1.0 if 0 < j < 1 else 0.0, perk=1.0, smile=.5 * ramp(t, tl, .2),
              tilt=8 * ramp(t, W(22), .2), tail=14 * math.sin(t * 4))
    body, P, f = desk_body(t, "evening", expr="sleepy", head_add=-.18, lean=.22, hands=typing_hands(P, t, .4, .5), dim=.15,
                           lap={"glow": .7, "screen": "lines"}, cat_st=st, cat_at=(cx_, cy_))
    if t > tl:
        body += PR.dust_puff(x1, y1, .5, ramp(t, tl, .4), seed=5)
    body += fx.question(x1 + 30, y1 - 300, t, W(22), dur=1.6, k=1.1)
    layout.prop("кот на столе", (x1 - 90, y1 - 180, x1 + 110, y1 + 6))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, tl, 7)
    return view(body, 640 + 30 * u + dx, 1010 + dy, 1.1 + .06 * u, 0, t=t)


def frame_s06(t):
    """«голова к вечеру выключается»: ночь, Дима роняет голову на руки, лампочка над головой гаснет; zzz."""
    a, b = T0("s06"), T1("s06")
    P = room(t, "night")
    drop = ease_in_out_safe(ramp(t, W(27), W(28) - W(27) + .2))
    kx, ky = keys_pt(P)
    body, P, f = desk_body(t, "night", expr="sleepy", head_add=-.1 - .3 * drop, lean=.15 + .35 * drop,
                           hands=((kx - 10, ky - 20 * drop), (kx - 70, ky - 10)), lap={"glow": .9, "screen": "lines", "off": 110})
    hx, hy = f["head"]
    on = 1.0 - ramp(t, W(28) - .1, .35)
    flick = 1.0 if on > .99 else on * (.5 + .5 * math.sin(t * 60))
    bx, by = hx + 40, hy - 260
    body += PR.idea_bulb(bx, by, 1.1, on=flick, t=t, seed=3, rays=on > .5)
    layout.item("лампочка", (bx - 70, by - 110, bx + 70, by + 90))
    body += fx.zzz(hx + 140, hy - 100, t, W(28) + .2, k=1.0)
    layout.prop("Дима за ноутбуком", camera.union([hero_box(), (P["a"]["desk"][0] - 140, P["a"]["desk_top"] - 280,
                                                                 P["a"]["desk"][0] + 330, P["a"]["desk_top"] + 10)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(28), 8)
    return view(body, 600 + dx, 950 + dy, 1.12 + .07 * u, 0, t=t)


def ease_in_out_safe(u):
    return ease_io(clamp(u))


# ───────────── механизм ─────────────
def paper_stack(x, y, n, seed=0):
    """Стопка одинаковых листов на столе (n листов)."""
    o = []
    for i in range(n):
        dx = 6 * math.sin(i * 1.7 + seed)
        o.append(shape(lib.rect_pts(x - 70 + dx, y - 8 - 9 * i, x + 70 + dx, y - 9 * i), "#fbfaf4",
                       line([(x - 50 + dx, y - 4 - 9 * i), (x + 40 + dx, y - 4 - 9 * i)], 2, "#c9ccd6", taper=0, wmin=1, seed=seed + i),
                       w=2.4, seed=seed + 30 + i))
    return "".join(o)


def frame_s07(t):
    """«Когда долго делаешь одно и то же»: день, Дима печатает одинаково, рядом растёт стопка одинаковых листов."""
    a, b = T0("s07"), T1("s07")
    P = room(t, "day")
    beats = [a + .2 + .32 * q for q in range(int((b - a - .2) / .32) + 1)]
    n = 3 + sum(1 for q in beats if t >= q)
    tired = ramp(t, a, b - a)
    body, P, f = desk_body(t, "day", expr="calm82" if tired < .5 else "sleepy", head_add=-.1 * tired, lean=.12,
                           hands=typing_hands(P, t, .9, 1.0), lap={"glow": .4, "screen": "lines"})
    dx_, ty = P["a"]["desk"]
    sx_ = dx_ + 250
    body += paper_stack(sx_, ty - 4, n, seed=40)
    last = max([q for q in beats if t >= q], default=a)
    body += PR.dust_puff(sx_, ty - 10 - 9 * n, .25, ramp(t, last, .25), seed=6)
    layout.prop("стопка одинаковых листов", (sx_ - 90, ty - 30 - 9 * n, sx_ + 90, ty + 4))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 620 + 30 * u, 1000, 1.12 + .06 * u, 0, t=t)


def lamp_scene(t, dim_u, close=False):
    """Комната вечером: настольная лампа на столе тускнеет (dim_u 0 — светит, 1 — почти погасла), комната темнеет."""
    P = room(t, "evening")
    dx_, ty = P["a"]["desk"]
    lx, ly = dx_ + 230, ty - 2
    on = 1.0 - .85 * dim_u
    pre = PR.lamp_desk(lx, ly, 1.0, on=on, tilt=-10, seed=4)
    pre += PR.glow(lx - 60, ly - 200, 420 * (1 - .6 * dim_u), .55 * on, "#ffd58a")
    body, P, f = desk_body(t, "evening", expr="calm82", head_add=-.04, lean=.12, hands=typing_hands(P, t, .7, .8),
                           dim=.1 + .38 * dim_u, lap={"glow": .9, "screen": "lines"}, extra_front=pre)
    layout.prop("настольная лампа", (lx - 130, ly - 330, lx + 90, ly + 10))
    return body, P, f


def frame_s08(t):
    """«внимание тихо гаснет»: лампа на столе тускнеет на «гаснет», комната темнеет; Дима не замечает и печатает."""
    a, b = T0("s08"), T1("s08")
    du = ease_io(ramp(t, W(37), W(38) - W(37) + .5)) * .7
    body, P, f = lamp_scene(t, du)
    u = ease_io(ramp(t, a, b - a))
    return view(body, 680 + 20 * u, 990, 1.14 + .05 * u, 0, t=t)


def frame_s08b(t):
    """«и ты этого не замечаешь»: ближе — лампа почти погасла, Дима в полутьме печатает с пустым лицом; кот на полу
    поворачивает к нему голову и настораживает уши."""
    a, b = T0("s08b"), T1("s08b")
    du = .7 + .25 * ramp(t, a, b - a)
    body, P, f = lamp_scene(t, du, close=True)
    cx_ = P["a"]["desk"][0] + 250
    body += cat(cx_, FLR, .5, t, dict(look=(-.8, -.6 * ramp(t, W(41), .3)), perk=ramp(t, W(41), .3), tail=12 * math.sin(t * 3)))
    hx, hy = f["head"]
    body += fx.question(hx + 120, hy - 160, t, W(42), dur=1.2, k=.8)
    u = ease_io(ramp(t, a, b - a))
    return view(body, P["a"]["hip"][0] + 260 + 20 * u, P["a"]["hip"][1] - 160, 1.35 + .06 * u, 0, t=t)


# ───────────── исследование ─────────────
MON = (790, 1150)             # монитор лаборатории: низ подставки на столе


def monitor(x, y, k, t, dot=True, glow=.6):
    """Монитор опыта: на экране точка ходит слева направо по линии (задание «следить»), без надписей."""
    o = [shape(lib.rect_pts(x - 20 * k, y - 120 * k, x + 20 * k, y), "#5b606b", "", w=3, seed=811)]
    o.append(shape(ellipse_pts(x, y - 4, 90 * k, 14 * k, 14), "#6e727c", "", w=3, seed=812))
    o.append(shape(lib.rrect(x - 230 * k, y - 430 * k, x + 230 * k, y - 110 * k, 14 * k), "#2a2d36", "", w=4, seed=813))
    sx0, sy0, sx1, sy1 = x - 205 * k, y - 405 * k, x + 205 * k, y - 135 * k
    o.append(shape(lib.rect_pts(sx0, sy0, sx1, sy1), "#e9f0f7", "", w=2.4, seed=814))
    my = (sy0 + sy1) / 2
    o.append(line([(sx0 + 30 * k, my), (sx1 - 30 * k, my)], 4 * k, "#9aa3b4", taper=0, wmin=1, seed=815))
    if dot:
        u = .5 + .5 * math.sin(t * 2.6)
        o.append(blob(ellipse_pts(sx0 + 30 * k + (sx1 - sx0 - 60 * k) * u, my, 16 * k, 16 * k, 12), "#e2453a"))
    o.append(PR.glow(x, my, 260 * k, .3 * glow, "#dde8ff"))
    return "".join(o)


def graph_board(x, y, t, red_u=0.0, green_u=0.0, red_op=1.0):
    """Доска на стене: оси графика; красная линия падает (red_u — сколько нарисовано), зелёная держится ровно (green_u)."""
    o = [shape(lib.rect_pts(x - 230, y - 170, x + 230, y + 170), "#fbfaf4", "", w=5, seed=830)]
    o.append(line([(x - 190, y - 140), (x - 190, y + 130), (x + 200, y + 130)], 5, seed=831))
    pts_r = [(x - 180 + 370 * q, y - 110 + 220 * (q ** 1.3)) for q in [i / 12 for i in range(13)]]
    pts_g = [(x - 180 + 370 * q, y - 110 + 20 * q + 8 * math.sin(q * 9)) for q in [i / 12 for i in range(13)]]
    if red_u > .01:
        m = max(2, int(13 * red_u))
        o.append(line(pts_r[:m], 8, "#e2453a", taper=0, wmin=1, seed=832, op=red_op))
    if green_u > .01:
        m = max(2, int(13 * green_u))
        o.append(line(pts_g[:m], 8, "#3c9a4a", taper=0, wmin=1, seed=833))
    return "".join(o)


def side_table(x, t, press=0.0, lit=0.0):
    """Столик второго задания слева: большая круглая кнопка (её жмут, когда переключаются)."""
    o = [PR.desk(x, FLR - 300, w=260, depth=60, leg_h=300, seed=33)]
    by = FLR - 300 - 30 + 10 * press
    o.append(shape(lib.rrect(x - 80, FLR - 330, x + 80, FLR - 300, 8), "#6e727c", "", w=3.4, seed=840))
    o.append(shape(ellipse_pts(x, by, 54, 22, 16), "#3c9a4a" if lit > .5 else "#e2453a", "", w=4, seed=841))
    if lit > .01:
        o.append(PR.glow(x, by - 20, 160, .5 * lit, "#bff0b0"))
    return "".join(o)


def lab(t, red_u=0.0, green_u=0.0, red_op=1.0, press=0.0, lit=0.0, expr="focus", head_add=0.0, lean=.12, hands=None, look_side=False):
    """«Лаборатория»: комната со столом (другие цвета) — монитор опыта, доска графика на стене, столик с кнопкой слева."""
    P = room(t, "day", v=LV)
    A = P["a"]
    o = [P["svg"], P["fg"], rect(-1400, -1400, 2600, 2900, "#dfe9f2", .25)]
    o.append(graph_board(1040, 640, t, red_u, green_u, red_op))
    ah, am = PR.clock_hm(10, 0)
    o.append(PR.clock(420, 470, 70, ah, am, seed=9))
    o.append(side_table(A["chair"][0] - 300, t, press, lit))
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    mx, my = A["desk"][0] + 60, A["desk_top"]
    if hands is None:
        hands = ((mx - 120, my - 20), (mx - 180, my - 16))
    fig = sitter(t, P, expr, head_add, lean, n=hands[0], f=hands[1])
    o.append(fig["svg"])
    o.append(monitor(mx, my, .8, t))
    layout.item("монитор", (mx - 190, my - 350, mx + 190, my))
    return "".join(o), P, fig, (mx, my)


def frame_s09(t):
    """«В Иллинойсе люди час следили за экраном»: лаборатория, Дима-участник смотрит на точку на мониторе; часы на «час»."""
    a, b = T0("s09"), T1("s09")
    body, P, f, (mx, my) = lab(t, expr="focus", head_add=.03 * math.sin(t * 2.6), lean=.1)
    body += PR.glow(420, 470, 150, .6 * bump(t, W(47), .05, .6), "#ffe9a8")
    body += fx.sparks(420, 470, t, W(47), dur=.8, k=.7, seed=2)
    layout.prop("монитор опыта", (mx - 190, my - 350, mx + 190, my))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 640 + 30 * u, 960, 1.0 + .06 * u, 0, t=t)


def frame_s10(t):
    """«и внимание падало»: на доске красная линия ползёт вниз, Дима клюёт носом у монитора."""
    a, b = T0("s10"), T1("s10")
    ru = ease_io(ramp(t, a, W(53) - a + .3))
    body, P, f, (mx, my) = lab(t, red_u=ru, expr="sleepy", head_add=-.08 - .1 * ru, lean=.16)
    hx, hy = f["head"]
    body += fx.zzz(hx + 110, hy - 120, t, W(53), k=.9)
    layout.prop("график падает", (1040 - 230, 640 - 170, 1040 + 230, 640 + 170))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(53), 7)
    return view(body, 760 + 40 * u + dx, 900 + dy, 1.0 + .06 * u, 0, t=t)


def frame_s11(t):
    """«кто пару раз ненадолго переключался»: Дима тянется к столику слева и жмёт кнопку два раза, кнопка вспыхивает."""
    a, b = T0("s11"), T1("s11")
    presses = (W(58) + .05, W(60) + .1)
    pr = max(bump(t, q, .05, .2) for q in presses)
    lit = max(bump(t, q, .05, .5) for q in presses)
    P = room(t, "day", v=LV)
    bx = P["a"]["chair"][0] - 300
    btn = (bx, FLR - 330 + 10 * pr)
    body, P, f, (mx, my) = lab(t, red_u=1.0, red_op=.35, press=pr, lit=lit, expr="sure82", lean=-.05,
                               hands=(btn, (mx_of(P) - 180, my_of(P) - 16)))
    for q in presses:
        body += fx.sparks(bx, FLR - 380, t, q, dur=.6, k=.7, seed=int(q * 10))
    layout.prop("кнопка второго задания", (bx - 140, FLR - 360, bx + 140, FLR))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, presses[0], 6)
    return view(body, 430 + 40 * u + dx, 1000 + dy, 1.05 + .05 * u, 0, t=t)


def mx_of(P):
    return P["a"]["desk"][0] + 60


def my_of(P):
    return P["a"]["desk_top"]


def frame_s12(t):
    """«на другое задание, оно держалось до конца»: Дима снова у монитора, бодрый; зелёная линия идёт ровно до конца, искры."""
    a, b = T0("s12"), T1("s12")
    gu = ease_io(ramp(t, a, W(68) - a))
    body, P, f, (mx, my) = lab(t, red_u=1.0, red_op=.3, green_u=gu, expr="proud82", head_add=.04, lean=.04)
    body += fx.sparks(1040 + 190, 640 - 100, t, W(68) - .1, dur=.9, k=.9, seed=7)
    layout.prop("график держится", (1040 - 230, 640 - 170, 1040 + 230, 640 + 170))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(66), 6)
    return view(body, 800 + 20 * u + dx, 920 + dy, 1.0 + .05 * u, 0, t=t)


# ───────────── решение ─────────────
def frame_s13(t):
    """«Поэтому теперь Дима каждые сорок минут встаёт»: день, Дима печатает, на «сорок» — «40 МИНУТ», на «встаёт» встал и
    тянется; кот на полу смотрит и машет хвостом."""
    a, b = T0("s13"), T1("s13")
    P = room(t, "day")
    A = P["a"]
    up = t >= W(75)
    if not up:
        body, P, f = desk_body(t, "day", expr="focus", hands=typing_hands(P, t, .8, .9), lap={"glow": .3, "screen": "lines"})
    else:
        o = [P["svg"], P["fg"]]
        o.append(chair(A["chair"][0] - 60, A["chair"][1], 1.0))
        lsvg, lpt = laptop_at(P, t, glow=.3, screen="lines")
        o.append(lsvg)
        s = ease_out(ramp(t, W(75), .35))
        hx0 = A["chair"][0] + 60
        f = pose.reach(lambda arms: dstand(hx0, t, "relief", "d82_rest", k=.84, arms=arms),
                       n=(hx0 + 120 + 200 * s, HIPY(.84) - 420 - 380 * s), f=(hx0 - 60 - 160 * s, HIPY(.84) - 420 - 360 * s))
        o.append(f["svg"])
        o.append(PR.dust_puff(A["chair"][0], FLR, .5, ramp(t, W(75), .4), seed=3))
        body = "".join(o)
    body += cat(A["desk"][0] + 290, FLR, .55, t, dict(look=(-.9, -.3), perk=1.0, smile=.6 * up, tail=16 * math.sin(t * 5)))
    layout.prop("Дима встаёт", hero_box())
    body += fx.count_to(t, W(73), 40, A["desk"][0] + 110, 760, 105, unit=" МИНУТ")
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(75), 7)
    return view(body, 640 + 20 * u + dx, 1000 + dy, .98 + .05 * u, 0, t=t)


def kitchen(t, tod="day"):
    return PL.kitchen(t, tod=tod, v=KV)


def frame_s14(t):
    """«наливает воду и смотрит в окно»: кухня, Дима у стола наклоняет кувшин, вода льётся в стакан; на «окно» он
    поворачивается к окну со стаканом, за окном солнце, искры; кот на табурете."""
    a, b = T0("s14"), T1("s14")
    P = kitchen(t, "day")
    A = P["a"]
    tx, ty = A["table"]
    o = [P["svg"], P["fg"]]
    stx, sty = A["stool"]
    o.append(cat(stx, sty, .42, t, dict(look=(.8, -.4), smile=.8, tail=12 * math.sin(t * 3))))
    turn = t >= W(79)
    gx, gy = tx - 120, ty - 8
    fill = clamp(ramp(t, a + .2, W(78) - a))
    if not turn:
        pour = ease_out(ramp(t, a, .35))
        f = dstand(tx + 230, t, "calm_smile", "d82_mug", k=.84, flip=True)
        o.append(f["svg"])
        hx_, hy_ = f["hold"]
        gx, gy = max(hx_ - 150, tx - 200), ty - 8
        o.append(PR.glass(gx, gy, 1.2, fill=fill, t=t, splash=.6 * pour * (fill < 1)))
        o.append(tf(PR.jug(0, 0, 1.0, fill=.8 - .3 * fill), hx_ - 10, hy_ + 60, 1.0, -55 * pour))
        if pour > .5 and fill < 1:
            o.append(line([(hx_ - 110, hy_ + 10), (gx + 4, gy - 80)], 7, "#8fc6ee", taper=0, wmin=1, seed=850))
        layout.prop("кувшин и стакан", (gx - 80, hy_ - 120, hx_ + 100, gy + 10))
    else:
        wx, wy = A["window"]
        s = ease_out(ramp(t, W(79), .4))
        f = dstand(wx + 330 - 60 * s, t, "proud82", "d82_mug", k=.84, flip=True)
        o.append(f["svg"])
        hx_, hy_ = f["hold"]
        o.append(PR.glass(hx_ - 8, hy_ + 40, 1.1, fill=1.0, t=t))
        o.append(PR.glow(wx, wy - 230, 300, .5 * bump(t, W(81), .05, .8), "#fff1b0"))
        o.append(fx.sparks(wx, wy - 260, t, W(81), dur=.9, k=1.0, seed=9))
        layout.prop("окно", (wx - 240, wy - 500, wx + 240, wy + 26))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(79), 6)
    return view("".join(o), (640 if not turn else 470) + 20 * u + dx, 980 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s16(t):
    """«Работа сделана к шести»: вечер, Дима рукой закрывает ноутбук, часы на стене 6:00 вспыхивают на «шести»."""
    a, b = T0("s16"), T1("s16")
    P = room(t, "evening")
    A = P["a"]
    dx_, ty = A["desk"]
    cl = ease_io(ramp(t, a + .1, W(83) - a + .1))
    lid = PR.laptop_pts(dx_ + 30, ty - 8, .62, open_=1.0 - cl, turn=-.75)["lid_top"]
    o = [P["svg"], dark(.15)]
    clx, cly = dx_ - 60, 560
    ah, am = PR.clock_hm(6, 0)
    o.append(PR.glow(clx, cly, 220, .6 * bump(t, W(85), .05, .7), "#ffe9a8"))
    o.append(PR.clock(clx, cly, 80 * (1 + .2 * bump(t, W(85), .05, .3)), ah, am, seed=5))
    o.append(fx.sparks(clx, cly, t, W(85), dur=.9, k=.9, seed=5))
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    fig = sitter(t, P, "proud82" if cl > .9 else "focus", .04, .06, n=(lid[0] - 10, lid[1] + 10))
    o.append(fig["svg"])
    lsvg, lpt = laptop_at(P, t, open_=1.0 - cl, glow=.5 * (1 - cl), screen="lines")
    o.append(lsvg)
    o.append(cat(dx_ + 250, ty - 4, .42, t, dict(look=(-.8, -.3), smile=1.0 * (cl > .9), tail=14 * math.sin(t * 4))))
    layout.prop("часы 6:00", (clx - 100, cly - 100, clx + 100, cly + 100))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(85), 7)
    return view("".join(o), 620 + 20 * u + dx, 960 + dy, 1.08 + .05 * u, 0, t=t)


def frame_s17(t):
    """«а кот провожает его до кухни»: вечерняя кухня, кот идёт впереди с поднятым хвостом, Дима за ним, оба к столу."""
    a, b = T0("s17"), T1("s17")
    P = kitchen(t, "evening")
    A = P["a"]
    o = [P["svg"], P["fg"], dark(.12), PR.glow(A["table"][0], 900, 500, .3, "#ffd58a")]
    u = ease_io(ramp(t, a - .2, b - a + .2))
    cx_ = 1080 - 520 * u
    o.append(cat(cx_, FLR, .55, t, dict(sx=-1, walk=(t * 2.2) % 1, look=(-.6, -.2), smile=.8, tail=20 + 10 * math.sin(t * 5))))
    x = 1380 - 520 * u
    f = people.dima82_walk(x, HIPY(.82), .82, (t * 1.5) % 1, t=t, expr="laugh82", mug=False, flip=True)
    o.append(f["svg"])
    o.append(fx.heart(cx_ - 30, FLR - 330, t, W(88), dur=1.2, k=.8))
    layout.prop("кот ведёт Диму", camera.union([hero_box(), (cx_ - 160, FLR - 260, cx_ + 120, FLR)]))
    return view("".join(o), 900 - 160 * u, 980, .95 + .04 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно с первого кадра; Дима слева, кот прыгает к нему."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«сидишь целый день, а сделано мало»: день, Дима устало за ноутбуком, кот на столе тянет лапой его за рукав, Дима
    оборачивается и улыбается."""
    a, b = T0("s19"), T1("s19")
    P = room(t, "day")
    A = P["a"]
    dx_, ty = A["desk"]
    turn = ramp(t, W(100), .3)
    body, P, f = desk_body(t, "day", expr="sleepy" if turn < .5 else "calm_smile", head_add=-.1 + .14 * turn, lean=.15 - .12 * turn,
                           hands=typing_hands(P, t, .5, .6), lap={"glow": .3, "screen": "lines"})
    el = f.get("elbow", {}).get("n") if isinstance(f.get("elbow"), dict) else None
    tgt = el or (A["hip"][0] + 150, A["hip"][1] - 200)
    cx_, cy_ = dx_ + 210, ty - 4
    st = dict(look=(-.9, -.1), smile=.7, tail=14 * math.sin(t * 4))
    st.update(pose.paw(cx_, cy_, .42, (tgt[0] + 40, tgt[1] - 10 + 12 * math.sin(t * 9)), side="l"))
    body += cat(cx_, cy_, .42, t, st)
    body += fx.heart(cx_ - 20, cy_ - 230, t, W(102), dur=1.0, k=.8)
    layout.prop("Дима и кот", camera.union([hero_box(), (cx_ - 100, cy_ - 180, cx_ + 110, cy_ + 6)]))
    u = ease_io(ramp(t, a, b - a))
    return view(body, 600 + 20 * u, 1010, 1.12 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
