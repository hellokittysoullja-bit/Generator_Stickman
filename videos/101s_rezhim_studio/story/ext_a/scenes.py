"""Рилс 101s «режим ожидания» (студия): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, layout, motion, pose, fx  # noqa: E402,F401
import places as PL  # noqa: E402
import alarm as AL  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR
CUR = ["s01"]
_view = view


def view(body, cx, cy, s, rot=0.0, t=0.0, **kw):
    """Камера плана + свой проезд: панорама ±40 px, наезд +10 %, поворот до 1,2° (направление чередуется по планам)."""
    sid = CUR[0]
    a, b = T0(sid), T1(sid)
    u = ease_io(ramp(t, a, b - a))
    sg = 1 if int(sid[1:]) % 2 else -1
    return _view(body, cx + sg * 80 * (u - .5), cy - 30 * u, s * (1 + .10 * u), rot + sg * 1.2 * (u - .5), t=t, **kw)


def dark(op=.28):
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", op)


def sit(P, t, expr="calm82", k=.8, arms=None, lean=.1, head_add=0.0, dx=0):
    x, hip = P["a"]["hip"]
    x += dx
    kw = {"arms": arms} if arms else {}
    return people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(x, hip, k)["feet"], lean_add=lean,
                         head_add=head_add, **kw)


def sit_reach(P, t, expr, target, k=.8, lean=.1, dx=0):
    return pose.reach(lambda arms: sit(P, t, expr, k, arms=arms, lean=lean, dx=dx), n=target)


def clock_at(x, y, r, h, m, t=0.0, wob=0.0, seed=1):
    ah, am = PR.clock_hm(h, m)
    return tf(PR.clock(0, 0, r, ah, am, seed=seed), x, y, 1.0, wob)


def trash_bin(x, y, k, bite=0.0, seed=0):
    """Мусорка-пасть: дно по центру (x, y); bite 0…1 — крышка распахнута, зубы."""
    w0, w1, h = 150 * k, 190 * k, 380 * k
    inner = "".join(line([(x - w1 + 40 * k + i * 70 * k, y - h + 30 * k), (x - w0 + 30 * k + i * 55 * k, y - 20 * k)], 4,
                         "#5d6670", seed=seed + i) for i in range(5))
    o = shape([(x - w0, y, 1), (x + w0, y, 1), (x + w1, y - h, 1), (x - w1, y - h, 1)], "#8d97a3", inner, w=6, seed=seed + 10)
    mouth = 40 * k + 120 * k * bite
    o += shape(ellipse_pts(x, y - h, w1, 26 * k + mouth * .3, 18), "#2b2f36", "", w=6, seed=seed + 11)
    for i in range(5):
        tx = x - w1 + 50 * k + i * 70 * k
        o += shape([(tx - 18 * k, y - h - 6, 1), (tx + 18 * k, y - h - 6, 1), (tx, y - h + 34 * k * (.4 + bite), 1)], "#ffffff", "",
                   w=3, seed=seed + 20 + i)
    o += shape(ellipse_pts(x + w1 * .9, y - h - 60 * k - 80 * k * bite, 40 * k, w1 * .95, 18, rot=-20 + 25 * bite), "#a3adb8", "",
               w=6, seed=seed + 30)
    return o


def red_ring(cx, cy, rx, ry, u, seed=0):
    if u <= 0:
        return ""
    n = max(3, int(40 * min(1.0, u)))
    pts = [(cx + rx * math.cos(-1.9 + 6.6 * i / 39), cy + ry * math.sin(-1.9 + 6.6 * i / 39)) for i in range(n)]
    return line(pts, 10, "#e2453a", taper=.3, seed=seed)


def note_clock(x, y, k, seed=0):
    """Жёлтый стикер с нарисованными часами на шести (без цифр)."""
    o = shape(lib.rect_pts(x - 120 * k, y - 120 * k, x + 120 * k, y + 120 * k), "#ffe27a", "", w=5, seed=seed)
    return o + clock_at(x, y, 80 * k, 6, 0, seed=seed + 1)


def guard_cap(x, y, k):
    """Фуражка постового (центр низа козырька)."""
    o = shape([(x - 90 * k, y), (x + 90 * k, y), (x + 70 * k, y - 70 * k), (x - 70 * k, y - 70 * k)], "#2f4f8a", "", w=5, seed=771)
    o += shape(ellipse_pts(x + 30 * k, y + 8 * k, 100 * k, 18 * k, 14), "#1d2448", "", w=4, seed=772)
    o += shape(ellipse_pts(x, y - 40 * k, 16 * k, 16 * k, 10), "#f2c94c", "", w=3, seed=773)
    return o


# ───────────── хук ─────────────
def hook_body(t, ring=0.0):
    P = PL.study(t, tod="morning", v=2)
    o = [P["svg"], P["fg"]]
    x = 330 - 70 * (1 - ease_out(clamp((t + .3) / .5)))
    f = stand(x, t, "panic82", "d82_hold", k=.8, fl=FLR, head_add=.04)
    hx, hy = f["head"]
    wob = 10 * math.sin(t * 18)
    spin = 360 * 3 * ease_out(clamp(t / .9))
    ah, am = PR.clock_hm(6, 0)
    ck = (x + 420, hy + 250)
    clk = tf(PR.clock(0, 0, 175, ah + spin / 12, am + spin, seed=4), ck[0], ck[1], 1.0, wob)
    o.append(f["svg"])
    o.append(clk)
    jump = 90 * bump(t, W(2), .08, .35)
    o.append(cat(850, FLR - jump, .85, t, dict(look=(-.8, -.4), perk=1.0, legs=jump / 90, smile=0.0)))
    o.append(fx.sweat(hx + 70, hy - 60, t, 0.0) if hasattr(fx, "sweat") else "")
    fb = next(b["box"] for b in layout.REG["world"] if b["kind"] == "hero")
    layout.prop("Дима с часами", camera.union([fb, (ck[0] - 175, ck[1] - 175, ck[0] + 175, ck[1] + 175)]))
    return "".join(o)


def frame_s01(t):
    """ХУК: Дима влетает с часами в руках, стрелки крутятся к шести, кот подпрыгивает на «шесть»."""
    dx, dy = fx.shake(t, W(2), 8)
    dx += 30 * math.sin(t * 5.5)
    dy += 14 * math.sin(t * 7.3)
    return hook_view(hook_body(t), t, HIT, 540, 850, .9, 0, dx=dx, dy=dy)


def frame_s02(t):
    """«съедает мне весь день»: мусорка-пасть глотает солнце-день, Дима на «весь» выхватывает его."""
    a, b = T0("s02"), T1("s02")
    P = PL.kitchen(t, tod="day", v=1)
    o = [P["svg"], P["fg"]]
    grab = W(8)
    bx, by = 760, FLR
    bite = .5 + .5 * math.sin(t * 14) if t < grab else ease_out(1 - ramp(t, grab, .3))
    o.append(trash_bin(bx, by, 1.15, bite, seed=50))
    sink = ease_io(ramp(t, a - .1, grab - a))
    sun_in = (bx, by - 520 + 140 * sink)
    pull = ease_out(ramp(t, grab, .25))
    hand_t = (bx - 60 - 60 * pull, by - 560 - 240 * pull)
    f = pose.reach(lambda arms: stand(360 + 60 * (1 - pull), t, "rush82" if t < grab else "proud82", "d82_rest", k=.8, fl=FLR,
                                      arms=arms), n=hand_t)
    sx, sy = (sun_in if t < grab else (f["wrist"]["n"][0] + 30, f["wrist"]["n"][1] - 60))
    o.append(PR.sun(sx, sy, 90, 1.0 if t > W(9) else .5, t, seed=3))
    o.append(f["svg"])
    o.append(fx.spring_in(PR.sparkles(0, 0, 1.3, 1.0, t, seed=5, n=5, r=140), sx, sy, t, W(9)))
    o.append(cat(1000, FLR, .7, t, dict(look=(-.8, -.3), perk=1.0, smile=ramp(t, W(9), .2))))
    layout.prop("мусорка с солнцем", (bx - 220, by - 640, bx + 220, by))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, grab, 9)
    return view("".join(o), 640 + dx, 840 + dy, .9 + .04 * u, 0, t=t)


def frame_s03(t):
    """«Раньше, если вечером дело»: утро, Дима показывает на стикер с часами на шесть, на «вечером» его обводит красным."""
    a, b = T0("s03"), T1("s03")
    P = PL.bedroom(t, tod="morning", v=3, curt=1.0)
    o = [P["svg"], P["fg"]]
    nx, ny = 300, 820
    o.append(fx.spring_in(note_clock(0, 0, 1.35, seed=80), nx, ny, t, a - .05))
    o.append(red_ring(nx, ny, 230, 220, ramp(t, W(12), .35), seed=81))
    f = pose.reach(lambda arms: stand(600, t, "puzzled82", "d82_rest", k=.8, fl=FLR, arms=arms),
                   n=(nx + 190 + 20 * bump(t, W(12), .05, .2), ny + 40))
    o.append(f["svg"])
    o.append(cat(900, FLR, .7, t, dict(look=(-.9, -.4), tilt=8 * ramp(t, W(12), .2))))
    o.append(fx.question(f["head"][0] + 60, f["head"][1] - 220, t, W(13)))
    layout.prop("стикер «шесть»", (nx - 230, ny - 220, nx + 230, ny + 220))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 - 30 * u, 1000, 1.0 + .06 * u, 0, t=t)


def frame_s04(t):
    """«я с утра не мог начать ничего»: палец висит над клавишей, на «ничего» лоб падает на стол."""
    a, b = T0("s04"), T1("s04")
    P = PL.study(t, tod="morning", v=0)
    o = [P["svg"], P["fg"]]
    drop = ease_out(ramp(t, W(20) - .05, .2))
    dx_, dy_ = P["a"]["desk"]
    hover = (dx_ + 20, P["a"]["desk_top"] - 40 - 14 * math.sin(t * 9) * (1 - drop))
    f = sit_reach(P, t, "strain" if drop < .5 else "upset", hover, k=.85, lean=.1 + .5 * drop)
    o.append(f["svg"])
    o.append(fx.zzz(dx_ + 120, P["a"]["desk_top"] - 330, t, W(16)))
    o.append(fx.sweat(f["head"][0] + 90, f["head"][1] - 60, t, W(20)))
    layout.prop("ноутбук", (dx_ - 180, P["a"]["desk_top"] - 230, dx_ + 260, P["a"]["desk_top"]))
    sx, sy = fx.shake(t, W(20), 10)
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 160 + sx, 1000 + sy, 1.25 + .06 * u, 0, t=t)


def frame_s05(t):
    """«Смотрел на часы»: часы на стене крупно, снизу выглядывают глаза Димы, часы вздрагивают на «часы»."""
    a, b = T0("s05"), T1("s05")
    P = PL.study(t, tod="morning", v=1)
    o = [P["svg"], P["fg"]]
    cx, cy = 720, 720
    wob = 6 * bump(t, W(23), .05, .3)
    o.append(clock_at(cx, cy, 230, 8, 50, wob=wob * math.sin(t * 40), seed=7))
    lean = 30 * ease_out(ramp(t, a, .3))
    f = stand(310 + lean, t, "look82", "d82_look_up", k=.8, fl=FLR)
    o.append(f["svg"])
    o.append(fx.exclaim(cx + 300, cy - 230, t, W(23)))
    layout.prop("часы", (cx - 230, cy - 230, cx + 230, cy + 230))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1000, 1.0 + .06 * u, 0, t=t)


def frame_s06(t):
    """«каждые десять минут»: циферблат на весь кадр, минутная стрелка прыгает на «каждые» и «десять», «10 МИН» сбоку."""
    a, b = T0("s06"), T1("s06")
    o = [rect(-1400, -1400, 2600, 2900, "#33416b"), PR.glow(540, 900, 650, .35, "#8fb7ff")]
    j1, j2 = W(24), W(25)
    m = 50 + 10 * ease_out(ramp(t, j1, .12)) + 10 * ease_out(ramp(t, j2, .12))
    cx, cy = 520, 980
    k = 1 + .05 * (bump(t, j1, .04, .2) + bump(t, j2, .04, .2))
    o.append(tf(clock_at(0, 0, 380, 8 + m / 60, m, seed=8), cx, cy, k, 0))
    if t >= j2:
        o.append(text("10 МИН", 540, 470, 150 * (1 + .25 * bump(t, j2, .04, .2)), fill="#ffd84a", stroke="#111", sw=12))
    o.append(cat(900, 1480, .55, t, dict(look=(-.6, -.6), perk=1.0, paw=.5 * bump(t, j1, .05, .3))))
    layout.prop("часы", (cx - 380, cy - 380, cx + 380, cy + 380))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, j2, 7)
    return view("".join(o), 540 + dx, 960 + dy, 1.0 + .05 * u, 0, bg="#33416b", t=t)


def frame_s07(t):
    """«будто охраняю их»: Дима на карауле у часов с фонариком, кот зевает."""
    a, b = T0("s07"), T1("s07")
    P = PL.study(t, tod="morning", v=1)
    o = [P["svg"], P["fg"], dark(.18)]
    o.append(clock_at(560, 760, 200, 9, 0, seed=7))
    up = ease_out(ramp(t, a - .1, .25))
    f = stand(300, t, "squint82", "d82_hold", k=.8, fl=FLR)
    wx, wy = f["hold"]
    on = ramp(t, W(28), .1)
    o.append(PR.beam(wx + 50, wy, -40, 600, 22, on))
    o.append(f["svg"])
    o.append(PR.flashlight(wx + 10, wy, 1.4, -40, on))
    o.append(cat(880, FLR, .75, t, dict(look=(-.4, -.3), smile=0.0, squint=.8, tilt=-6 * up)))
    o.append(fx.zzz(950, 1120, t, W(28)))
    layout.prop("часы", (360, 560, 760, 960))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1010, 1.0 + .06 * u, 0, t=t)


def frame_s08(t):
    """«А в итоге всё равно»: стрелки срываются и несутся, Дима в поту."""
    a, b = T0("s08"), T1("s08")
    P = PL.study(t, tod="evening", v=2)
    o = [P["svg"], dark(.3), PR.glow(560, 760, 400, .5)]
    sp = ramp(t, W(33) - .1, b - W(33)) ** 1.6
    o.append(clock_at(740, 660, 220, 15 + 3 * sp, 60 * 3 * sp, wob=4 * math.sin(t * 30) * sp, seed=9))
    o.append(PR.speed_arcs(740, 660, 1.4, 1.0) if sp > 0 else "")
    f = stand(330, t, "panic82", "d82_shrug", k=.8, fl=FLR, head_add=.05)
    o.append(f["svg"])
    o.append(fx.sweat(f["head"][0] + 80, f["head"][1] - 40, t, a + .1))
    o.append(cat(870, FLR, .7, t, dict(look=(-.6, -.8), perk=1.0, smile=0.0)))
    layout.prop("часы", (520, 440, 960, 880))
    sx, sy = fx.shake(t, W(33), 8)
    return view("".join(o), 580 + sx, 1010 + sy, 1.02, 0, t=t)


def frame_s09(t):
    """«выбегал впритык»: прихожая, дверь распахивается, Дима вылетает с курткой."""
    a, b = T0("s09"), T1("s09")
    P = PL.hall(t, tod="evening", v=0, ajar=ease_out(ramp(t, a - .05, .2)))
    o = [P["svg"], dark(.2)]
    ph = (t - a) * 1.8
    x = 380 + 420 * ease_in(ramp(t, a, b - a)) if "ease_in" in globals() else 380 + 420 * ramp(t, a, b - a) ** 2
    y = FLR - (people.LEG_LEN - 12) * .8 - 6
    o.append(people.dima82_run(x, y, .8, ph, t=t, boot=False, socks=None, sandwich=False)["svg"])
    o.append(PR.speed_arcs(x - 180, y - 200, 1.0, 1.0))
    o.append(fx.sweat(x + 60, y - 620, t, a))
    o.append(cat(180, FLR, .7, t, dict(look=(.9, -.2), perk=1.0, smile=0.0)))
    layout.prop("дверь", (P["a"]["door"][0] - 236, FLR - 960, P["a"]["door"][0] + 236, FLR))
    return view("".join(o), 600, 1020, .98 + .05 * ramp(t, a, b - a), 0, t=t)


def frame_s10(t):
    """«и опаздывал»: улица, автобус уходит, Дима бежит следом, табло часов 18:07 вспыхивает."""
    a, b = T0("s10"), T1("s10")
    P = PL.street(t, tod="evening", v=1, bus_u=.15 + .6 * ease_in_out(ramp(t, a, b - a)) if "ease_in_out" in globals()
                  else .15 + .6 * ease_io(ramp(t, a, b - a)))
    o = [P["svg"]]
    y = 1400 - (people.LEG_LEN - 12) * .8 - 6
    x = 260 + 120 * ramp(t, a, b - a)
    o.append(people.dima82_run(x, y, .8, (t - a) * 1.8, t=t, boot=False, socks=None, sandwich=False, expr="panic82")["svg"])
    hx = x + 40
    o.append(fx.sweat(hx + 60, y - 620, t, a))
    o.append(PR.dust_puff(x - 120, 1390, 1.0, ramp(t, a, .4)) if hasattr(PR, "dust_puff") else "")
    o.append(fx.exclaim(x + 200, y - 700, t, W(38)))
    layout.prop("автобус", (300, 950, 1100, 1300))
    sx, sy = fx.shake(t, W(38), 9)
    return view("".join(o), 600 + sx, 1000 + sy, 1.0, 0, t=t)


def change_desk(t, v=2, tod="day"):
    P = PL.study(t, tod=tod, v=v)
    return P, [P["svg"], P["fg"]]


def frame_s11(t):
    """«Вот что я поменял»: Дима встаёт у стола, над головой лампочка-идея, будильник на столе выскакивает."""
    a, b = T0("s11"), T1("s11")
    P, o = change_desk(t, v=2)
    dx_, ty = P["a"]["desk"]
    o.append(fx.spring_in(AL.alarm(0, 0, 130, hh=7, mm=0, ring=0.0, t=t, uid="a11"), dx_ - 160, ty - 120, t, W(42) - .1))
    f = stand(dx_ + 30 - 470, t, "proud82", "x82_point", k=.8, fl=FLR)
    o.append(f["svg"])
    o.append(fx.idea(f["head"][0], f["head"][1] - 230, t, W(42)))
    o.append(cat(dx_ + 260, ty, .55, t, dict(look=(-.8, -.2), smile=ramp(t, W(42), .2), perk=1.0)))
    layout.prop("будильник", (dx_ - 300, ty - 260, dx_ - 20, ty))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 1010, 1.0 + .05 * u, 0, t=t)


def frame_s12(t):
    """«Ставлю будильник на время выхода»: будильник крупно, рука крутит головку, стрелка звонка встаёт."""
    a, b = T0("s12"), T1("s12")
    o = [rect(-1400, -1400, 2600, 2900, "#f0dfb8"), PR.glow(560, 900, 600, .3)]
    o.append(shape(lib.rrect(-200, 1330, 1300, 2000, 16), "#a8774a", "", w=5, seed=620))
    turn = ease_io(ramp(t, W(43), W(46) - W(43) + .2))
    pr = bump(t, W(43), .05, .15) + bump(t, W(46), .05, .15)
    cx, cy, size = 560, 1000, 380
    o.append(AL.alarm(cx, cy, size, hh=6, mm=0, ring=0.0, t=t, press=min(1.0, pr), rot=-4 * pr, uid="a12"))
    # стрелка звонка (красная) встаёт на шесть
    ang = math.radians(-150 + 330 * turn)
    o.append(line([(cx, cy), (cx + size * .62 * math.sin(ang), cy - size * .62 * math.cos(ang))], 12, "#e2453a", taper=.3, seed=91))
    bx, by = cx + size * .95, cy - size * .55
    sx, sy = 1300, 1500
    near = ease_out(ramp(t, a - .1, .25))
    tx, ty = sx + (bx - sx) * near, sy + (by - sy) * near
    wig = 10 * math.sin(t * 22) * turn * (1 - turn) * 4
    o.append(shape(lib.band([(sx + 200, sy + 400), (tx + 30, ty + 50)], 170, 120), "#4f7bb0", "", w=5, seed=5101))
    o.append(shape(lib.band([(tx + 120, ty + 180), (tx + 10, ty + 10 + wig)], 110, 70), "#ecc4a2", "", w=5, seed=5102))
    o.append(shape(ellipse_pts(tx, ty + wig, 46, 54, 14), "#f7ddd0", "", w=4, seed=5103))
    o.append(fx.sparks(cx, cy - size - 60, t, W(46)))
    layout.prop("будильник", (cx - size, cy - size * 1.15, cx + size, cy + size * .9))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 980, 1.0 + .05 * u, 0, bg="#f0dfb8", t=t)


def frame_s13(t):
    """«и часы караулит он, а не я»: будильник в фуражке стоит на посту, Дима на «не я» отворачивается к ноутбуку."""
    a, b = T0("s13"), T1("s13")
    P, o = change_desk(t, v=0)
    dx_, ty = P["a"]["desk"]
    ax, ay = dx_ + 210, ty - 140
    sal = bump(t, W(50), .06, .35)
    o.append(AL.alarm(ax, ay, 150, hh=7, mm=0, ring=0.0, t=t, rot=-8 * sal, uid="a13"))
    o.append(fx.spring_in(guard_cap(ax, ay - 150, 1.0), 0, 0, t, W(50) - .1))
    turn = ease_io(ramp(t, W(53) - .1, .3))
    f = sit(P, t, "calm_smile" if turn > .5 else "look82", k=.8, lean=.1 + .1 * turn)
    o.append(f["svg"])
    o.append(cat(830, FLR, .5, t, dict(look=(.6, -.6), smile=.6, perk=1.0, tail=20 * math.sin(t * 4))))
    o.append(fx.sparks(ax, ay - 230, t, W(50)))
    layout.prop("будильник на посту", (ax - 160, ay - 240, ax + 160, ay + 140))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 60, 1060, 1.2 + .06 * u, 0, t=t)


def frame_s14(t):
    """«До звонка делаю одно дело»: Дима печатает, на «дело» над ноутбуком выскакивает галочка."""
    a, b = T0("s14"), T1("s14")
    P, o = change_desk(t, v=0)
    dx_, ty = P["a"]["desk"]
    tap = 12 * abs(math.sin(t * 16)) if t > W(57) - .1 else 0
    f = sit_reach(P, t, "focus", (dx_ + 10, ty - 30 - tap), k=.8, lean=.15)
    o.append(f["svg"])
    o.append(AL.alarm(dx_ + 210, ty - 110, 110, hh=7, mm=0, ring=0.0, t=t, uid="a14"))
    o.append(PR.check_mark(dx_ + 60, ty - 330, 2.0, ramp(t, W(59), .25), seed=3))
    o.append(fx.sparks(dx_ + 60, ty - 330, t, W(59)))
    o.append(cat(830, FLR, .5, t, dict(look=(.6, -.6), smile=.5)))
    layout.prop("ноутбук", (dx_ - 150, ty - 230, dx_ + 230, ty))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 60, 1060, 1.2 + .05 * u, 0, t=t)


def frame_s15(t):
    """«кот сидит рядом»: кот прыгает на стол и садится рядом с Димой, сердечко."""
    a, b = T0("s15"), T1("s15")
    P, o = change_desk(t, v=0)
    dx_, ty = P["a"]["desk"]
    f = sit_reach(P, t, "calm_smile", (dx_ + 10, ty - 30 - 10 * abs(math.sin(t * 14))), k=.8, lean=.15)
    o.append(f["svg"])
    o.append(AL.alarm(dx_ + 210, ty - 110, 110, hh=7, mm=0, ring=0.0, t=t, uid="a15"))
    land = ease_out(ramp(t, a, .35))
    cy = FLR - 120 * math.sin(math.pi * land) if land < 1 else FLR
    cx_ = 1000 - 190 * land
    o.append(cat(cx_, cy, .62, t, dict(look=(-.9, -.4), smile=1.0, legs=1 - land)))
    o.append(fx.heart(cx_ + 40, FLR - 330, t, a + .35))
    layout.prop("кот рядом", (cx_ - 100, FLR - 240, cx_ + 150, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 60, 1060, 1.2 + .05 * u, 0, t=t)


def frame_s16(t):
    """ПРИЗЫВ: поле комментария, «КОТ» крупно с первого кадра, Дима и кот."""
    return cta_code(t, T0("s16"), T1("s16"))


def frame_s17(t):
    """«тоже съедает тебе целый день»: будильник звенит, Дима берёт куртку вовремя, кот доволен."""
    a, b = T0("s17"), T1("s17")
    P = PL.hall(t, tod="evening", v=1)
    o = [P["svg"], dark(.15)]
    ring = ramp(t, a, .1)
    o.append(AL.alarm(930, 1210, 120, hh=6, mm=0, ring=ring, t=t, uid="a17"))
    rx, ry = P["a"]["rack"]
    take = ease_io(ramp(t, W(69) - .1, .4))
    f = pose.reach(lambda arms: stand(470 - 30 * take, t, "proud82", "d82_rest", k=.8, fl=FLR, arms=arms),
                   n=(rx - 120 - 60 * take, ry + 160 + 160 * take))
    o.append(f["svg"])
    o.append(cat(230, FLR, .7, t, dict(look=(.9, -.3), smile=1.0, perk=1.0)))
    o.append(fx.sparks(930, 1030, t, W(72)))
    o.append(PR.speed_arcs(930, 1150, 1.1, ring))
    o.append(PR.sparkles(930, 1150, 1.4, ring, t, seed=9, n=6, r=170))
    o.append(fx.exclaim(1000, 980, t, a + .05))
    layout.prop("будильник", (800, 1060, 1060, 1300))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1020, 1.0 + .05 * u, 0, t=t)


def frame_s18(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    sw = 1.6
    body = hook_body(t) + PR.speed_arcs(330, 900, 1.3, 1.0) + PR.sparkles(760, 820, 1.5, 1.0, t, seed=21, n=6, r=200)
    return loop_view(body, t, T0("s18"), T1("s18"), HIT, 540 + 70 * sw * math.sin(t * 13), 850 + 30 * sw * math.sin(t * 17), .9)


def frame(sid, t):
    lib.DEFS.clear()
    CUR[0] = sid
    return globals()["frame_" + sid](t)
