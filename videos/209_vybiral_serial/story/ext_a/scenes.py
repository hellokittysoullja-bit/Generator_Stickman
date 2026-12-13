"""Рилс 209 «ЧАС ВЫБИРАЛ, НИЧЕГО НЕ ВКЛЮЧИЛ» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: гостиная вечером (диван слева, большой телевизор на тумбе справа), магазин в Калифорнии (улица с пальмами, зал
со столиками джема). Обложки на экране — цветные прямоугольники с картинками, без букв. Надписи и числа — только из речи
(«100», «24», «6»)."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
from studio_props import things  # noqa: E402
import places as PL  # noqa: E402
import room as RM  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
RED = "#e2453a"
GOLD = "#f2c14e"
BLUE = "#8fd0ff"
INKC = "#1d1d24"

# ───────────── общие помощники ─────────────


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def probe(fn):
    n0 = len(layout.REG["world"])
    f = fn()
    del layout.REG["world"][n0:]
    return f


def popu(t, t0, d=.28):
    if t < t0:
        return 0.0
    q = clamp((t - t0) / d)
    return ease_out(q) * (1 + .18 * math.sin(math.pi * q))


def dusk(u=1.0):
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .26 * u)


# ───────────── обложки сериалов (без букв) ─────────────
CPAL = [("#ff9a76", "#ffd36b", "#5a6fb0"), ("#7fc8ff", "#b5f0c9", "#2b5d8a"), ("#c79bff", "#ff9fd0", "#5b3a8a"),
        ("#8de1c0", "#fff09a", "#2f7a5a"), ("#ffb36b", "#ff7a8a", "#8a3a2a"), ("#5a6fb0", "#9fb3ff", "#fff3b0"),
        ("#3a3f5c", "#e2453a", "#ffd36b"), ("#f2c14e", "#ffffff", "#c0504d")]


def cover(x0, y0, x1, y1, i, lw=None):
    """Обложка сериала: своё небо, крупная картинка (горы и солнце, герой, звезда, планета, сердце, ракета), рамка тушью."""
    i = int(i) % 997
    a, b, c = CPAL[(i * 5 + 3) % len(CPAL)]
    w, h = x1 - x0, y1 - y0
    sw = lw if lw is not None else max(1.6, w * .03)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    st = f'stroke="{INKC}" stroke-width="{sw:.1f}" stroke-linejoin="round"'
    o = f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{a}"/>'
    o += f'<rect x="{x0:.1f}" y="{y0 + h * .62:.1f}" width="{w:.1f}" height="{h * .38:.1f}" fill="{b}"/>'
    kind = (i * 7 + 1) % 6
    if kind == 0:
        o += (f'<polygon points="{x0:.1f},{y0 + h * .7:.1f} {cx - w * .15:.1f},{y0 + h * .32:.1f} {cx + w * .05:.1f},{y0 + h * .55:.1f} '
              f'{cx + w * .25:.1f},{y0 + h * .28:.1f} {x1:.1f},{y0 + h * .7:.1f}" fill="{c}" {st}/>')
        o += f'<circle cx="{cx + w * .28:.1f}" cy="{y0 + h * .16:.1f}" r="{w * .1:.1f}" fill="#fff3b0" {st}/>'
    elif kind == 1:
        o += f'<path d="M{cx - w * .3:.1f} {y1:.1f} Q{cx:.1f} {cy - h * .02:.1f} {cx + w * .3:.1f} {y1:.1f} Z" fill="{c}" {st}/>'
        o += f'<circle cx="{cx:.1f}" cy="{cy - h * .1:.1f}" r="{w * .17:.1f}" fill="#f3cfae" {st}/>'
        o += f'<path d="M{cx - w * .17:.1f} {cy - h * .14:.1f} Q{cx:.1f} {cy - h * .34:.1f} {cx + w * .17:.1f} {cy - h * .14:.1f} Z" fill="#3a2418"/>'
    elif kind == 2:
        pts = " ".join(f"{cx + (w * (.32 if k % 2 == 0 else .14)) * math.sin(k * math.pi / 5):.1f},"
                       f"{cy - h * .05 - (w * (.32 if k % 2 == 0 else .14)) * math.cos(k * math.pi / 5):.1f}" for k in range(10))
        o += f'<polygon points="{pts}" fill="#fff3b0" {st}/>'
    elif kind == 3:
        o += f'<circle cx="{cx:.1f}" cy="{cy - h * .05:.1f}" r="{w * .22:.1f}" fill="{c}" {st}/>'
        o += (f'<ellipse cx="{cx:.1f}" cy="{cy - h * .05:.1f}" rx="{w * .38:.1f}" ry="{w * .09:.1f}" fill="none" {st} '
              f'transform="rotate(-18 {cx:.1f} {cy - h * .05:.1f})"/>')
    elif kind == 4:
        r = w * .14
        o += (f'<path d="M{cx:.1f} {cy + h * .16:.1f} C{cx - r * 3:.1f} {cy - h * .05:.1f} {cx - r:.1f} {cy - h * .3:.1f} {cx:.1f} {cy - h * .12:.1f} '
              f'C{cx + r:.1f} {cy - h * .3:.1f} {cx + r * 3:.1f} {cy - h * .05:.1f} {cx:.1f} {cy + h * .16:.1f} Z" fill="{RED}" {st}/>')
    else:
        o += (f'<path d="M{cx:.1f} {cy - h * .32:.1f} Q{cx + w * .16:.1f} {cy - h * .1:.1f} {cx + w * .12:.1f} {cy + h * .12:.1f} '
              f'L{cx - w * .12:.1f} {cy + h * .12:.1f} Q{cx - w * .16:.1f} {cy - h * .1:.1f} {cx:.1f} {cy - h * .32:.1f} Z" fill="#f4f2ee" {st}/>')
        o += f'<circle cx="{cx:.1f}" cy="{cy - h * .08:.1f}" r="{w * .06:.1f}" fill="{c}" {st}/>'
        o += f'<path d="M{cx - w * .08:.1f} {cy + h * .13:.1f} L{cx:.1f} {cy + h * .3:.1f} L{cx + w * .08:.1f} {cy + h * .13:.1f} Z" fill="#ff9a3c"/>'
    o += f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" {st}/>'
    return o


def grid(x0, y0, x1, y1, cols, rows, off=0, scroll=0.0, sel=None, gap=None, t=0.0):
    """Сетка обложек в окне (x0..x1 × y0..y1): scroll — сдвиг вверх в долях ряда; sel — номер выбранной ячейки (жёлтая рамка)."""
    cw = (x1 - x0) / cols
    g = gap if gap is not None else cw * .08
    chh = cw * 1.3
    o = ""
    fr, ip = math.modf(scroll)
    for r in range(-1, rows + 2):
        yy = y0 + g / 2 + (r - fr) * chh
        if yy > y1 or yy + chh < y0:
            continue
        for c in range(cols):
            xx = x0 + g / 2 + c * cw
            idx = (r + int(ip) + off) * cols + c
            o += cover(xx, yy, xx + cw - g, yy + chh - g, idx)
            if sel is not None and idx == sel:
                o += (f'<rect x="{xx - g * .4:.1f}" y="{yy - g * .4:.1f}" width="{cw - g * .2:.1f}" height="{chh - g * .2:.1f}" '
                      f'fill="none" stroke="#ffe14a" stroke-width="{max(4, cw * .07):.1f}" rx="{cw * .05:.1f}"/>')
    return o


def tv(cx, cy, w, h, inner, glow=1.0, legs=True, seed=0):
    """Телевизор: тёмная рамка, экран (inner — SVG в координатах мира, обрезан по экрану), ножки, голубое свечение."""
    x0, y0 = cx - w / 2, cy - h / 2
    o = PR.glow(cx, cy, max(w, h) * .9, .45 * glow, BLUE) if glow > 0 else ""
    if legs:
        for s_ in (-1, 1):
            o += shape([(cx + s_ * w * .3 - 14, cy + h / 2 + 10, 1), (cx + s_ * w * .3 + 14, cy + h / 2 + 10, 1),
                        (cx + s_ * w * .34 + 18, cy + h / 2 + 46, 1), (cx + s_ * w * .34 - 18, cy + h / 2 + 46, 1)], "#2b2f3a", "", w=3,
                       seed=seed + 5 + (s_ > 0))
    bz = max(14, w * .035)
    o += shape(lib.rrect(x0 - bz, y0 - bz, x0 + w + bz, y0 + h + bz, bz * .8), "#22252e",
               blob(lib.rrect(x0 - bz * .6, y0 + h + bz * .2, x0 + w + bz * .6, y0 + h + bz * .8, 4), "#3a3f4c", .9), w=4.5, seed=seed + 1)
    cid = lib.clip_rect(x0, y0, w, h, 6)
    o += f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#111522"/>'
    o += f'<g clip-path="url(#{cid})">{inner}</g>'
    o += blob([(x0, y0), (x0 + w * .35, y0), (x0 + w * .12, y0 + h), (x0, y0 + h)], "#ffffff", .06)
    return o


def remote(x, y, k=1.0, rot=0.0, lit=0.0):
    """Пульт: тёмный корпус, красная кнопка, крестик, кнопки; lit — вспышка ИК-светодиода."""
    o = shape(lib.rrect(-28, -96, 28, 96, 20), "#2b2f3a", blob(lib.rrect(-20, -84, -8, 80, 6), "#ffffff", .08), w=4, seed=9100)
    o += f'<circle cx="0" cy="-70" r="9" fill="{RED}"/>'
    o += f'<rect x="-6" y="-44" width="12" height="40" rx="3" fill="#9aa0aa"/><rect x="-20" y="-30" width="40" height="12" rx="3" fill="#9aa0aa"/>'
    for j in range(3):
        for s_ in (-1, 1):
            o += f'<circle cx="{s_ * 11}" cy="{14 + 22 * j}" r="6" fill="#6b7180"/>'
    if lit > 0:
        o += f'<circle cx="0" cy="-98" r="{8 + 10 * lit:.1f}" fill="#ff5a4a" opacity="{.8 * lit:.2f}"/>'
    return tf(o, x, y, k, rot)


# ───────────── гостиная ─────────────
SOFA_X, SK = 290.0, .74
SEAT = FLR - 310 * SK
TV_C = (850.0, 1000.0)
TV_W, TV_H = 400.0, 270.0
CAB = (850.0, FLR)            # тумба под телевизором


def living(t, tod="evening", v=0):
    """Гостиная: стена, окно со шторами, картина, полка, ковёр, торшер, диван слева, тумба справа (телевизор — отдельно)."""
    o = [PL.wall(PL._pick(PL.WALLS, 2 + v), PL._pick(PL.FLOORS, 2 + v), seed=330 + v)]
    o.append(PL.sky_window(-330, 1080, 360, 470, tod, t, 1.0, PL._pick(PL.CURTS, 1 + v), seed=9 + v))
    o.append(PL.picture(300, 640, 2 + v, seed=43 + v))
    o.append(PL.shelf(1180, 760, 240, 2 + v, seed=63 + v))
    o.append(PL.rug(500, FLR + 80, 560, PL._pick(PL.RUGS, 1 + v), seed=83 + v))
    o.append(RM.floor_lamp(-120, FLR, 1.0, mode="day", on=1.0 if tod in ("evening", "night") else 0.0))
    o.append(PR.houseplant(1250, FLR, .8, t=t, seed=5 + v))
    x, y = CAB
    cab = shape(lib.rrect(x - 240, y - 300, x + 240, y, 10), "#8a5a3a",
                blob(lib.rect_pts(x - 240, y - 300, x + 240, y - 280), "#a8774a")
                + line([(x, y - 270), (x, y - 20)], 3, "#5e3e28", taper=0, wmin=1, seed=341)
                + shape(ellipse_pts(x - 30, y - 150, 10, 10, 8), "#d8c3a0", "", w=2, seed=342)
                + shape(ellipse_pts(x + 30, y - 150, 10, 10, 8), "#d8c3a0", "", w=2, seed=343), w=4.5, seed=340)
    o.append(cab)
    PL._dec("тумба", (x - 240, y - 300, x + 240, y))
    sf = RM.sofa(SOFA_X, FLR, SK, mode="day", seed=2, col=("#4a6fa5", "#c0504d")[v % 2])
    o.append(sf["back"])
    if tod == "evening":
        o.append(dusk())
        o.append(PR.glow(-120, FLR - 820, 420, .5, "#ffd58a"))
    PL._dec("диван", (SOFA_X - 410 * SK, FLR - 640 * SK, SOFA_X + 410 * SK, FLR))
    return o, sf


def the_tv(inner, glow=1.0):
    cx, cy = TV_C
    o = tv(cx, cy, TV_W, TV_H, inner, glow, legs=True, seed=360)
    PL._dec("телевизор", (cx - TV_W / 2 - 16, cy - TV_H / 2 - 16, cx + TV_W / 2 + 16, cy + TV_H / 2 + 50))
    return o


def tv_box():
    cx, cy = TV_C
    return (cx - TV_W / 2 - 16, cy - TV_H / 2 - 16, cx + TV_W / 2 + 16, CAB[1])


def scr():
    cx, cy = TV_C
    return cx - TV_W / 2, cy - TV_H / 2, cx + TV_W / 2, cy + TV_H / 2


def sofa_dima(t, expr, n=None, f=None, x=300.0, k=.72, lean=0.0, head_add=0.0):
    hip = SEAT - 4
    feet = {"n": ((x + 230 * k, FLR - 10), 0.0), "f": ((x + 180 * k, FLR - 16), 0.0)}
    if n is None and f is None:
        return people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, lean_add=lean, head_add=head_add)
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, lean_add=lean, head_add=head_add, arms=arms),
                      n=n, f=f)


def tv_light(f, u=1.0, t=0.0):
    """Голубой свет экрана на лице Димы."""
    hx, hy = f["head"]
    fl = u * (.85 + .15 * math.sin(t * 13))
    return PR.glow(hx + 30, hy + 10, 170, .45 * fl, BLUE)


def flip_grid(t, rate=8.0, cols=3, rows=2):
    """Сетка на экране телевизора, перескакивает rate раз в секунду, рамка выбора бегает."""
    x0, y0, x1, y1 = scr()
    step = int(math.floor((t + 1.0) * rate))
    return grid(x0 + 6, y0 + 4, x1 - 6, y1, cols, rows, off=step * 2, sel=(step * 2) * cols + (step * 5) % (cols * rows))


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер, гостиная: Дима на краю дивана яростно жмёт пульт, на экране телевизора мелькает сетка обложек; кот рядом на
    диване водит головой за мельканием."""
    o, sf = living(t, "evening")
    o.append(the_tv(flip_grid(t, 9.0), 1.0 + .3 * math.sin(t * 20)))
    jab = .5 + .5 * math.sin(t * 28)
    hx, hy = probe(lambda: sofa_dima(t, "rush82"))["head"]
    rm = (hx + 160 + 10 * jab, hy + 200 - 8 * jab)
    f = sofa_dima(t, "rush82", n=(rm[0] + 6, rm[1] + 30), lean=.06, head_add=.06)
    o.append(f["svg"])
    o.append(remote(rm[0], rm[1], .95, rot=55 + 6 * jab, lit=jab))
    o.append(tv_light(f, 1.0, t))
    o.append(PR.speed_arcs(rm[0] + 70, rm[1] - 60, .8, .9, t, seed=7, n=3, ang=-30))
    o.append(sf["arm_r"])
    sw = math.sin(t * 9)
    o.append(cat(135, SEAT + 6, .58, t, dict(look=(.9, -.1 + .3 * sw), tilt=10 * sw, perk=1.0, smile=.0, squint=.3,
                                            tail=18 * math.sin(t * 7))))
    if mark:
        layout.prop("Дима с пультом и телевизор", camera.union([hero_box(), tv_box(), (50, SEAT - 240, 250, SEAT + 10)]))
    return "".join(o)


HOOK_CAM = (560, 1110, 1.06)


def frame_s01(t):
    """ХУК: Дима жмёт пульт, на экране мелькают обложки, кот следит головой."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── «выбирал сериал»: экран крупно ─────────────
def thumb_remote(x, y, k, t, press=0.0, rot=-8.0):
    """Пульт в кулаке снизу кадра, большой палец сверху на кнопке; press 0…1 — палец вдавливает, светодиод мигает."""
    o = remote(x, y, k, rot=rot, lit=press)
    o += people.hand_svg("dima", (x + 46 * k, y + 150 * k), (-.35, -1.0), k=1.25 * k, curl=(.85, .9, .9, .9), spread=.05,
                         thumb=.55 + .25 * press, seed=86)
    o += f'<circle cx="{x:.1f}" cy="{y - 40 * k:.1f}" r="{(10 + 14 * press) * k:.1f}" fill="#ffffff" opacity="{.5 * press:.2f}"/>'
    return o


def frame_s02(t):
    """«выбирал сериал»: вставка — телевизор крупно, сетка обложек перескакивает, рамка выбора прыгает; пульт в руке снизу,
    большой палец жмёт на каждом слове."""
    a, b = T0("s02"), T1("s02")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3458"), PR.glow(540, 900, 760, .5, BLUE)]
    gz = 1 + .07 * ease_io(ramp(t, a, b - a))
    cx, cy, w, h = 540.0, 900.0, 900.0 * gz, 600.0 * gz
    step = int(math.floor((t - a) * 7))
    inner = grid(cx - w / 2 + 10, cy - h / 2 + 8, cx + w / 2 - 10, cy + h / 2, 4, 2, off=step * 2, sel=step * 8 + (step * 3) % 8)
    o.append(tv(cx, cy, w, h, inner, 1.2, legs=False, seed=370))
    pr = max(bump(t, W(2), .03, .18), bump(t, W(3), .03, .18), bump(t, a + .55, .03, .18))
    o.append(thumb_remote(700, 1330, 2.2, t, pr))
    o.append(PR.speed_arcs(cx + w / 2 - 40, cy - h / 2 - 40, 1.0, .8, t, seed=3, n=3, ang=-45))
    layout.prop("экран с обложками", (cx - w / 2 - 30, cy - h / 2 - 30, cx + w / 2 + 30, cy + h / 2 + 30))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1000, 1.0 + .07 * u, 0, bg="#2d3458", t=t)


# ───────────── «уснул, так ничего и не включив» ─────────────
def frame_s03(t):
    """«а потом уснул, так ничего и не включив»: Дима на диване засыпает с пультом в руке (на «уснул» голова падает), на экране
    всё ещё сетка обложек; на «включив» пульт выскальзывает на диван; кот зевает и жмурится, zzz."""
    a, b = T0("s03"), T1("s03")
    o, sf = living(t, "evening")
    o.append(the_tv(grid(*scr()[:2], scr()[2], scr()[3], 3, 2, off=4, sel=13 + int(t * 2) % 2), .9))
    sl = ease_io(ramp(t, W(6) - .15, .45))
    ex = {"brows": "calm", "mouth": "o" if sl > .6 else "flat", "open": .25, "lid": .7 * (1 - sl), "look": (.3, .3), "bags": True}
    hx, hy = probe(lambda: sofa_dima(t, "calm82"))["head"]
    drop = ramp(t, W(11) - .05, .3) ** 2
    rm0 = (hx + 140, hy + 300)
    rm = (rm0[0] + 40 * drop, rm0[1] + 120 * drop)
    f = sofa_dima(t, ex, n=(rm0[0] + 10, rm0[1] + 30 + 20 * sl), lean=-.04 - .12 * sl, head_add=-.18 * sl)
    o.append(f["svg"])
    o.append(remote(rm[0], rm[1], .85, rot=70 + 40 * drop))
    o.append(tv_light(f, .8, t))
    o.append(sf["arm_r"])
    fhx, fhy = f["head"]
    o.append(fx.zzz(fhx + 60, fhy - 200, t, W(6), k=1.1))
    yawn = bump(t, a + .5, .35, .8)
    o.append(cat(135, SEAT + 6, .58, t, dict(look=(.5, .2), blink=.5 + .5 * yawn, tilt=-8 * yawn, perk=.2, smile=.0, sy=1 + .05 * yawn,
                                            tail=8 * math.sin(t * 2))))
    o.append(fx.zzz(150, SEAT - 290, t, a + 1.0, k=.6))
    o.append(fx.exclaim(rm[0] + 90, rm[1] - 120, t, W(11), dur=.9, k=.9))
    layout.prop("спящий Дима и телевизор", camera.union([hero_box(), tv_box()]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1120, 1.08 + .06 * u, 0, t=t)


# ───────────── «пролистал сто обложек» ─────────────
def frame_s04(t):
    """«Пролистал сто обложек»: вставка — экран крупно, бесконечная сетка обложек едет вверх; на «сто» над экраном выскакивает
    «100»."""
    a, b = T0("s04"), T1("s04")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3458"), PR.glow(540, 1000, 760, .5, BLUE)]
    cx, cy, w, h = 540.0, 1040.0 - 50 * ease_io(ramp(t, a, b - a)), 860.0, 560.0
    sc = (t - a) * 5.5
    inner = grid(cx - w / 2 + 10, cy - h / 2, cx + w / 2 - 10, cy + h / 2, 4, 2, off=20, scroll=sc)
    o.append(tv(cx, cy, w, h, inner, 1.1, legs=False, seed=380))
    o.append(PR.speed_arcs(cx + w / 2 + 40, cy, 1.1, .9, t, seed=4, n=3, ang=-90))
    o.append(fx.count_to(t, W(13), 100, 540, 610, 190))
    layout.prop("экран с лентой обложек", (cx - w / 2 - 30, cy - h / 2 - 30, cx + w / 2 + 30, cy + h / 2 + 30))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .06 * u, 0, bg="#2d3458", t=t)


# ───────────── «смотрел трейлеры» ─────────────
def trailer_screen(t, a, flash=0.0, x0=None, y0=None, x1=None, y1=None, play=True):
    """Трейлер на экране: сцена (горы, солнце, бегущая фигура), белый треугольник «плей», бегущая полоска."""
    if x0 is None:
        x0, y0, x1, y1 = scr()
    w, h = x1 - x0, y1 - y0
    o = cover(x0 - 10, y0 - 10, x1 + 10, y1 + 10, 5, lw=0)
    o += f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#000" opacity=".25"/>'
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = h * .2
    if play:
        o += (f'<polygon points="{cx - r * .7:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} {cx - r * .7:.1f},{cy + r:.1f}" fill="#ffffff" '
              f'stroke="{INKC}" stroke-width="{max(3, w * .008):.1f}" stroke-linejoin="round"/>')
    p = ((t - a) * .35) % 1
    o += f'<rect x="{x0 + w * .05:.1f}" y="{y1 - h * .09:.1f}" width="{w * .9:.1f}" height="{h * .035:.1f}" fill="#ffffff" opacity=".5"/>'
    o += f'<rect x="{x0 + w * .05:.1f}" y="{y1 - h * .09:.1f}" width="{w * .9 * p:.1f}" height="{h * .035:.1f}" fill="{RED}"/>'
    if flash > 0:
        o += f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#ffffff" opacity="{.7 * flash:.2f}"/>'
    return o


def frame_s05(t):
    """«смотрел трейлеры»: Дима на диване подался к экрану и щурится, на экране трейлер с «плей»; на «трейлеры» экран
    вспыхивает и меняет трейлер; кот прикрывает глаза."""
    a, b = T0("s05"), T1("s05")
    o, sf = living(t, "evening")
    fl = bump(t, W(16), .02, .25)
    o.append(the_tv(trailer_screen(t, a, fl), 1.2 + fl))
    hx, hy = probe(lambda: sofa_dima(t, "squint82"))["head"]
    rm = (hx + 170, hy + 230)
    lu = ease_io(ramp(t, a, b - a))
    f = sofa_dima(t, "squint82", n=(rm[0] + 6 + 40 * lu, rm[1] + 30 - 30 * lu), lean=.08 + .16 * lu, head_add=.1)
    o.append(f["svg"])
    o.append(remote(rm[0], rm[1], .9, rot=60, lit=bump(t, W(15), .02, .2)))
    o.append(tv_light(f, 1.0 + fl, t))
    o.append(sf["arm_r"])
    o.append(cat(135, SEAT + 6, .58, t, dict(look=(.9, -.2), squint=1.0, perk=.6, tilt=6, tail=12 * math.sin(t * 5))))
    layout.prop("Дима и трейлер", camera.union([hero_box(), tv_box()]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 625, 1080, 1.2 + .04 * u, 0, t=t)


# ───────────── «читал отзывы» ─────────────
def star_row(x, y, r, n_on, seed=0):
    o = ""
    for k in range(5):
        cx = x + k * r * 2.3
        pts = " ".join(f"{cx + (r if q % 2 == 0 else r * .45) * math.sin(q * math.pi / 5):.1f},"
                       f"{y - (r if q % 2 == 0 else r * .45) * math.cos(q * math.pi / 5):.1f}" for q in range(10))
        o += f'<polygon points="{pts}" fill="{GOLD if k < n_on else "#d6d8de"}" stroke="{INKC}" stroke-width="3" stroke-linejoin="round"/>'
    return o


def frame_s06(t):
    """«читал отзывы»: вставка — телефон в руке, на экране карточки отзывов: аватар-кружок и ряд звёзд (без букв); палец
    листает вверх на «читал» и «отзывы»."""
    a, b = T0("s06"), T1("s06")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3458"), PR.glow(540, 960, 700, .45, BLUE)]
    swipes = [W(17) - .05, W(18) - .05]
    mv = 0.0
    n = 0
    for q in swipes:
        if t >= q + .3:
            n += 1
        elif q <= t:
            mv = ease_io((t - q) / .3)
    px, py, k = 520.0, 1000.0 - 50 * ease_io(ramp(t, a, b - a)), 1.5
    x0, y0, x1, y1 = -134, -284, 134, 284
    cid = lib.clip_rect(x0, y0, x1 - x0, y1 - y0, 26)
    rows = ""
    rh = 150
    sc = (n + mv) * rh
    for j in range(-1, 7):
        yy = y0 + 20 + j * rh - sc + 2 * rh
        if yy > y1 or yy + rh < y0:
            continue
        rows += f'<rect x="{x0 + 14}" y="{yy:.1f}" width="{x1 - x0 - 28}" height="{rh - 18}" rx="14" fill="#ffffff" stroke="#c9ccd6" stroke-width="2"/>'
        rows += f'<circle cx="{x0 + 54}" cy="{yy + 40:.1f}" r="24" fill="{CPAL[j % 8][0]}" stroke="{INKC}" stroke-width="2.5"/>'
        rows += star_row(x0 + 104, yy + 42, 15, (5, 2, 4, 1, 3, 5, 2, 4)[j % 8])
        rows += f'<rect x="{x0 + 34}" y="{yy + 84:.1f}" width="{170 - 30 * (j % 3)}" height="10" rx="5" fill="#d6d8de"/>'
    ph = shape(lib.rrect(-150, -300, 150, 300, 40), "#2b2f3a", "", w=5, seed=4100)
    ph += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="26" fill="#eef1f7"/>'
    ph += f'<g clip-path="url(#{cid})">{rows}</g>'
    ph += blob(lib.rrect(-34, -276, 34, -264, 6), "#2b2f3a")
    o.append(tf(ph, px, py, k, -5))
    tipy = py + 150 * k - 200 * k * mv
    o.append(people.hand_svg("dima", (px + 250, tipy + 330), (-.5, -.9), k=2.6, curl=(.1, .55, .7, .8), spread=.1, thumb=.0, seed=88))
    o.append(PR.speed_arcs(px + 280, py - 100, 1.2, max(bump(t, q, .02, .3) for q in swipes), t, seed=9, n=3, ang=-90))
    o.append(fx.sparks(px - 260, py - 420, t, W(18), dur=.7, k=1.0, seed=3))
    layout.prop("телефон с отзывами", (px - 150 * k, py - 300 * k, px + 150 * k, py + 300 * k))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 980, 1.0 + .06 * u, 0, bg="#2d3458", t=t)


# ───────────── «Знаешь, почему…?» ─────────────
def frame_s07(t):
    """«Знаешь, почему от большого выбора так устаёшь?»: кот впереди на полу к зрителю, лапа вверх, «?» на «устаёшь»; за ним
    Дима на диване уставше трёт глаза с пультом, на экране та же сетка."""
    a, b = T0("s07"), T1("s07")
    o, sf = living(t, "evening")
    o.append(the_tv(grid(*scr(), 3, 2, off=9, sel=None), .8))
    hx, hy = probe(lambda: sofa_dima(t, "glassy"))["head"]
    f = sofa_dima(t, dict(people.EXPR["dima"]["glassy"], bags=True), n=(hx + 160, hy + 310), f=(hx + 60, hy + 40 + 10 * math.sin(t * 5)),
                  lean=-.1, head_add=-.06)
    o.append(f["svg"])
    o.append(remote(hx + 160, hy + 290, .85, rot=80))
    o.append(tv_light(f, .7, t))
    o.append(sf["arm_r"])
    up = ease_out(ramp(t, a + .05, .35))
    o.append(cat(780, FLR + 40, .95, t, dict(look=(-.05, -.1), perk=1.0, smile=.5, paw=.75 * up, tilt=-8 * bump(t, W(25), .05, .4),
                                            tail=14 * math.sin(t * 4))))
    o.append(fx.question(600, FLR - 430, t, W(25) - .1, dur=1.2, k=1.2))
    layout.prop("кот и Дима у телевизора", camera.union([hero_box(), (620, FLR - 380, 1010, FLR + 50)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1120, 1.08 + .05 * u, 0, t=t)


# ───────────── «чем больше вариантов…»: обложки окружают ─────────────
def frame_s08(t):
    """«Чем больше вариантов, тем страшнее выбрать не тот»: Дима стоит, из-за края летят обложки и кружат вокруг; на
    «страшнее» две огромные обложки встают по бокам, Дима застыл между ними, пот, на «тот» — «?»; кот выглядывает снизу."""
    a, b = T0("s08"), T1("s08")
    o, sf = living(t, "evening")
    x = 540
    exs = "panic82" if t > W(30) - .1 else "wow82"
    f = stand(x, t, exs, "d82_rest", k=.78, fl=FLR, head_add=.04 * math.sin(t * 7))
    o.append(f["svg"])
    hx, hy = f["head"]
    for j in range(9):
        t0 = W(27) - .2 + .08 * j
        u = ease_out(ramp(t, t0, .5))
        if u <= 0:
            continue
        ang = j * 2 * math.pi / 9 + .6 * (t - a)
        rr = 360 + 40 * math.sin(j * 1.7)
        tx, ty = hx + rr * math.cos(ang), hy + 260 + rr * .75 * math.sin(ang)
        sx, sy = 1400, 900
        cx_, cy_ = sx + (tx - sx) * u, sy + (ty - sy) * u
        fade = 1 - ramp(t, W(30) - .1, .25)
        if fade <= 0:
            continue
        w_ = 120
        o.append(f'<g opacity="{fade:.2f}" transform="rotate({-15 + 30 * math.sin(j + t * 3):.1f} {cx_:.1f} {cy_:.1f})">'
                 + cover(cx_ - w_ / 2, cy_ - w_ * .65, cx_ + w_ / 2, cy_ + w_ * .65, 30 + j) + '</g>')
    g = popu(t, W(30) - .05, .35)
    if g > 0:
        for s_, idx in ((-1, 41), (1, 44)):
            gx = x + 50 + s_ * 360
            gy = FLR - 470
            ww, hh = 300 * g, 420 * g
            o.append(f'<g transform="rotate({s_ * 6:.1f} {gx:.1f} {gy:.1f})">' + cover(gx - ww / 2, gy - hh / 2, gx + ww / 2, gy + hh / 2, idx) + '</g>')
        o.append(fx.sweat(hx - 80, hy - 20, t, W(30), dur=1.4, k=1.0))
    o.append(fx.question(hx + 40, hy - 230, t, W(33) - .1, dur=1.0, k=1.1))
    o.append(cat(980, FLR + 20, .6, t, dict(look=(-.8, -.4), perk=1.0, smile=.0, tilt=10 * math.sin(t * 3), tail=16 * math.sin(t * 6))))
    layout.prop("Дима между обложками", camera.union([hero_box(), (x + 50 - 520, FLR - 700, x + 50 + 520, FLR - 250)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(30), 8)
    return view("".join(o), 590 + dx, 1050 + dy, 1.02 + .06 * u, 0, t=t)


# ───────────── «и проще не выбрать вообще» ─────────────
def frame_s09(t):
    """«и проще не выбрать вообще»: на «выбрать» Дима валится назад на диван, руки в стороны, пульт отлетает; обложки осыпаются
    вниз и тают; кот рядом смотрит сочувственно."""
    a, b = T0("s09"), T1("s09")
    o, sf = living(t, "evening")
    o.append(the_tv(grid(*scr(), 3, 2, off=12, sel=None), .7))
    fall = ease_out(ramp(t, W(37) - .15, .35))
    hx, hy = probe(lambda: sofa_dima(t, "calm82"))["head"]
    ex = "slump" if fall > .5 else "wince"
    f = sofa_dima(t, ex, n=(hx + 200 - 60 * fall, hy + 120 + 120 * fall), f=(hx - 120, hy + 60 + 80 * fall), lean=-.28 * fall,
                  head_add=-.15 * fall)
    o.append(f["svg"])
    rx = hx + 220 + 120 * fall
    ry = hy + 140 - 200 * math.sin(math.pi * fall) + 520 * fall * fall
    o.append(remote(rx, min(ry, FLR - 20), .85, rot=60 + 420 * fall))
    o.append(tv_light(f, .7, t))
    o.append(sf["arm_r"])
    for j in range(6):
        t0 = a - .3 + .12 * j
        u = ramp(t, t0, 1.4)
        if u <= 0 or u >= 1:
            continue
        cx_ = 120 + 170 * j + 30 * math.sin(t * 3 + j)
        cy_ = 520 + 1000 * u
        o.append(f'<g opacity="{1 - u:.2f}" transform="rotate({40 * math.sin(t * 4 + j):.1f} {cx_:.1f} {cy_:.1f})">'
                 + cover(cx_ - 55, cy_ - 72, cx_ + 55, cy_ + 72, 50 + j) + '</g>')
    o.append(PR.speed_arcs(hx - 60, hy - 80, .9, bump(t, W(37), .05, .4), t, seed=12, n=3, ang=150))
    o.append(cat(800, FLR + 30, .62, t, dict(look=(-.8, -.3), blink=.4, perk=.2, smile=.0, tilt=-10, tail=6 * math.sin(t * 2))))
    layout.prop("Дима падает на диван", camera.union([hero_box(), tv_box()]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(37), 7)
    return view("".join(o), 560 + dx, 1120 + dy, 1.08 + .05 * u, 0, t=t)


# ───────────── магазин в Калифорнии ─────────────
APRON = "#3f9a6a"


def apron_svg():
    """Фартук продавца на коте (координаты рисунка кота: шея (836, 1150), туловище 744…928 × 1142…1296)."""
    o = shape([(782, 1176), (890, 1176), (912, 1300), (760, 1300)], APRON,
              blob([(760, 1268), (912, 1268), (912, 1300), (760, 1300)], "#2f7a52", .8)
              + shape(lib.rrect(808, 1222, 864, 1262, 6), "#58b884", "", w=3, seed=7702), w=4, seed=7701)
    o += line([(790, 1180), (812, 1150)], 4, "#2f7a52", taper=0, wmin=1, seed=7703)
    o += line([(882, 1180), (860, 1150)], 4, "#2f7a52", taper=0, wmin=1, seed=7704)
    return o


def seller(x, y, k, t, st=None):
    s = dict(st or {})
    s["wear_body"] = apron_svg()
    return cat(x, y, k, t, s)


def palm(x, y, k=1.0, t=0.0, seed=0):
    sw = 3 * math.sin(t * 1.5 + seed)
    o = shape([(-18, 0, 1), (18, 0, 1), (8, -520), (-8, -520)], "#a8774a",
              "".join(line([(-16, -60 * j), (16, -60 * j - 10)], 3, "#7a5232", taper=0, wmin=1, seed=seed + j) for j in range(1, 9)),
              w=4, seed=seed + 20)
    for j in range(6):
        ang = math.radians(-160 + 28 * j + sw)
        ex, ey = 230 * math.cos(ang), -520 + 230 * math.sin(ang) * .6 + 60
        mx, my = ex * .5, -520 + (ey + 520) * .5 - 50
        o += shape([(0, -520), (mx, my - 26), (ex, ey), (mx, my + 18)], "#4f9a4a", line([(0, -520), (mx, my - 4), (ex, ey)], 2.5, "#2f6a2e",
                                                                                         seed=seed + 40 + j), w=3.6, seed=seed + 30 + j)
    return tf(o, x, y, k)


def jar(x, y, k=1.0, col="#c0504d", seed=0):
    """Баночка джема: стекло, джем своего цвета, крышка в клетку (дно в (x, y))."""
    o = shape(lib.rrect(-34, -92, 34, 0, 14), col,
              blob(lib.rrect(-24, -80, -12, -10, 5), "#ffffff", .35) + blob(lib.rrect(-34, -28, 34, 0, 10), lib.mul(col, (.8, .8, .8)), .7),
              w=3.6, seed=8800 + seed)
    o += shape(lib.rrect(-40, -116, 40, -88, 6), "#f4f2ee",
               f'<rect x="-40" y="-116" width="16" height="14" fill="{RED}"/><rect x="-8" y="-116" width="16" height="14" fill="{RED}"/>'
               f'<rect x="24" y="-116" width="16" height="14" fill="{RED}"/><rect x="-24" y="-102" width="16" height="14" fill="{RED}"/>'
               f'<rect x="8" y="-102" width="16" height="14" fill="{RED}"/>', w=3.2, seed=8850 + seed)
    o += shape(lib.rrect(-22, -64, 22, -38, 4), "#fbf6e8", "", w=2.2, seed=8870 + seed)
    return tf(o, x, y, k)


JAMC = ["#c0504d", "#e88a2e", "#8a3a8a", "#f2c14e", "#d23a6a", "#6f3a2a", "#e2453a", "#7a4ab0", "#f08a6a", "#4a2a6a", "#d8a030", "#b0304a"]


def jam_table(x, y, w, n, k=1.0, t=0.0, seed=0, hide=(), jw=None):
    """Столик со скатертью: x — центр, y — пол; n баночек рядами пирамидкой. Возвращает (svg, точки баночек)."""
    top = y - 330 * k
    o = blob(ellipse_pts(x, y - 4, w / 2 + 40, 16, 16), "#8a7a66", .35)
    o += shape([(x - w / 2, top, 1), (x + w / 2, top, 1), (x + w / 2 + 14, y - 30, 1), (x - w / 2 - 14, y - 30, 1)], "#f4f2ee",
              "".join(f'<rect x="{x - w / 2 + 40 * q:.1f}" y="{top:.1f}" width="20" height="{y - 40 - top:.1f}" fill="#e2453a" opacity=".55"/>'
                      for q in range(int(w / 40) + 1) if q % 2 == 0), w=4.5, seed=seed + 900)
    rows = []
    left = n
    per = max(1, min(8, int((jw or w) / (74 * k))))
    while left > 0:
        m = min(per, left)
        rows.append(m)
        left -= m
        per = max(1, per - 1)
    pts = []
    for r, m in enumerate(rows):
        yy = top + 6 - r * 92 * k
        for c in range(m):
            xx = x + (c - (m - 1) / 2) * 74 * k
            pts.append((xx, yy))
    jars = ""
    for i, (xx, yy) in enumerate(reversed(pts)):
        if i in hide:
            continue
        jars += jar(xx, yy, .9 * k, JAMC[(i * 5 + seed) % len(JAMC)], seed=i + seed)
    return o + jars, list(reversed(pts))


def store(t, v=0):
    """Зал магазина: стена с полками товаров, пол плиткой, свет."""
    o = [rect(-1400, -1400, 2600, FLR, "#f1e3c6"), rect(-1400, FLR, 2600, 2900, "#d9d2c4")]
    for j in range(1, 7):
        o.append(line([(-1400, FLR + 60 * j + 8 * j * j), (2600, FLR + 60 * j + 8 * j * j)], 2.2, "#bfb6a6", taper=0, wmin=1, seed=500 + j, op=.8))
    o.append(line([(-1400, FLR), (2600, FLR)], 5, seed=511))
    for s in range(3):
        sy = 560 + 230 * s
        o.append(shape(lib.rect_pts(-300, sy, 1400, sy + 22), "#a8774a", "", w=3.4, seed=520 + s))
        for q in range(22):
            bx = -280 + 78 * q
            col = ("#e88a2e", "#4f7bb0", "#6f9a5a", "#c0504d", "#f2c14e", "#8a5aa0")[(q * 3 + s) % 6]
            hh = 90 + 30 * ((q + s) % 3)
            o.append(f'<rect x="{bx:.1f}" y="{sy - hh:.1f}" width="56" height="{hh}" rx="6" fill="{col}" stroke="{INKC}" stroke-width="3"/>')
    o.append(PR.glow(540, 500, 700, .35, "#fff1c0"))
    PL._dec("полки магазина", (-300, 330, 1400, 1020))
    return o


def shopper(who, x, k, t, expr="calm", n=None, f=None, flip=False, lean=0.0):
    hip = FLR - (people.LEG_LEN - 12) * k * people.HEIGHT.get(who, 1.0) - 6

    def mk(arms=None):
        kw = {"lean_add": lean}
        if arms:
            kw["arms"] = arms
        return people._fig82(who, x, hip, k, "rest", t, expr, "stand", flip, kw)
    if n is None and f is None:
        return mk()
    return pose.reach(mk, n=n, f=f)


def hand_basket(x, y, k=1.0, items=(), seed=0):
    """Корзинка магазина: (x, y) — верх ручки (место хвата); items — цвета баночек внутри."""
    o = line([(-70, 110), (-60, 0), (60, 0), (70, 110)], 9, "#a8282a", taper=0, wmin=1, seed=seed + 1)
    jars = "".join(jar(-36 + 36 * i, 150, .55, c, seed=seed + 20 + i) for i, c in enumerate(items))
    body = shape([(-110, 110, 1), (110, 110, 1), (90, 230, 1), (-90, 230, 1)], "#e2453a",
                 "".join(f'<rect x="{-90 + 30 * q}" y="140" width="16" height="22" rx="4" fill="#a8282a"/>' for q in range(7))
                 + "".join(f'<rect x="{-80 + 30 * q}" y="180" width="16" height="22" rx="4" fill="#a8282a"/>' for q in range(6)), w=4, seed=seed)
    return tf(jars + body + o, x, y, k)


def frame_s10(t):
    """«В магазине в Калифорнии»: солнечная улица, пальмы, фасад магазина с полосатым навесом и большой витриной (баночки на
    полках), кот в зелёном фартуке выходит из двери и машет; на «Калифорнии» солнце вспыхивает."""
    a, b = T0("s10"), T1("s10")
    o = [rect(-1400, -1400, 2600, 1400, "#8fd0ff"), rect(-1400, 1400, 2600, 2900, "#d9cfb8")]
    o.append(line([(-1400, 1400), (2600, 1400)], 5, seed=601))
    sun = 1 + .25 * bump(t, W(42), .05, .4)
    o.append(PR.glow(880, 420, 300 * sun, .6, "#fff3b0"))
    o.append(PR.sun(880, 420, 80 * sun, 1.0, t, seed=5))
    o.append(PR.cloud(250, 470, 260, 120, seed=3, anchor="bottom"))
    fx0, fx1 = 120, 980
    o.append(shape(lib.rect_pts(fx0, 640, fx1, 1400), "#f4e2c6", "", w=5, seed=602))
    o.append(shape([(fx0 - 30, 640, 1), (fx1 + 30, 640, 1), (fx1 + 10, 760, 1), (fx0 - 10, 760, 1)], "#ffffff",
                   "".join(f'<rect x="{fx0 - 30 + 70 * q}" y="640" width="35" height="120" fill="{RED}"/>' for q in range(14)), w=5, seed=603))
    wx0, wy0, wx1, wy1 = 170, 840, 600, 1250
    o.append(shape(lib.rect_pts(wx0, wy0, wx1, wy1), "#cfe8f5", "", w=5, seed=604))
    for s in range(2):
        sy = 1000 + 160 * s
        o.append(line([(wx0 + 10, sy), (wx1 - 10, sy)], 6, "#a8774a", taper=0, wmin=1, seed=605 + s))
        for q in range(5):
            o.append(jar(wx0 + 60 + 82 * q, sy - 4, .7, JAMC[(q + 3 * s) % 12], seed=610 + q + 10 * s))
    o.append(blob([(wx0, wy0), (wx0 + 120, wy0), (wx0 + 40, wy1), (wx0, wy1)], "#ffffff", .25))
    dx0 = 690
    o.append(shape(lib.rect_pts(dx0, 900, dx0 + 230, 1400), "#7a4a2e", shape(lib.rect_pts(dx0 + 30, 940, dx0 + 200, 1160), "#cfe8f5", "",
                                                                             w=3, seed=621), w=5, seed=620))
    o.append(palm(-20, 1420, 1.05, t, seed=630))
    o.append(palm(1080, 1430, 1.1, t, seed=650))
    walk = ease_out(ramp(t, a - .2, .7))
    o.append(seller(790 + 30 * walk, 1400, .75, t, dict(look=(-.5, -.2), perk=1.0, smile=.9, paw=.7 * walk,
                                                     tail=14 * math.sin(t * 4))))
    layout.prop("магазин", (fx0 - 30, 640, fx1 + 30, 1400))
    u = ease_io(ramp(t, a, b - a))
    zin = 1 - ease_out(ramp(t, a - .05, .4))
    return view("".join(o), 560, 1000, .98 + .12 * zin + .04 * u, 0, bg="#8fd0ff", t=t)


def frame_s11(t):
    """«учёные ставили столик с джемами»: зал магазина, учёная в халате с планшетом слева, кот-продавец в фартуке ставит
    баночки на столик со скатертью — баночки появляются одна за другой до «джемами»."""
    a, b = T0("s11"), T1("s11")
    o = store(t)
    n_on = int(clamp((t - W(44) + .1) / max(.1, W(47) - W(44) + .1)) * 6) + (1 if t > W(44) - .1 else 0)
    n_on = min(6, n_on)
    tb, pts = jam_table(560, FLR, 420, 6, 1.0, t, seed=2, hide=tuple(range(n_on, 6)))
    o.append(tb)
    if n_on < 6:
        nx, ny = pts[n_on]
        u = ramp(t, a, .4)
        o.append(PR.speed_arcs(nx + 80, ny - 60, .6, .7, t, seed=n_on, n=2, ang=0))
    f = probe(lambda: people.scientist82("a", 180, FLR - (people.LEG_LEN - 12) * .76 * people.HEIGHT["sci82a"] - 6, .76, "rest", t, "talk",
                                         "stand"))
    pr = pose.reach(lambda arms: people.scientist82("a", 180, FLR - (people.LEG_LEN - 12) * .76 * people.HEIGHT["sci82a"] - 6, .76, "rest",
                                                    t, "focus", "stand", arms=arms),
                    n=(f["head"][0] + 160, f["head"][1] + 300))
    o.append(pr["svg"])
    hx, hy = pr["hold"]
    o.append(tf(shape(lib.rrect(-60, -80, 60, 80, 8), "#a8774a", shape(lib.rect_pts(-48, -64, 48, 72), "#fbf8f1",
                                                                       PR.check_mark(-6, -10, .6, ramp(t, W(47), .4), seed=4), w=3, seed=9201),
                      w=4, seed=9200), hx + 20, hy - 40, 1.0, -12))
    cx_, cy_ = 880, FLR
    paw_t = pts[min(n_on, 5)]
    st = dict(look=(-.8, -.3), perk=1.0, smile=.8, tail=14 * math.sin(t * 4))
    st.update(pose.paw(cx_, cy_, .7, (paw_t[0] + 40, paw_t[1] - 60)))
    o.append(seller(cx_, cy_, .7, t, st))
    o.append(fx.sparks(560, FLR - 560, t, W(47), dur=.8, k=1.0, seed=6))
    layout.prop("столик с джемом", (560 - 220, FLR - 600, 560 + 220, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1080, 1.05 + .05 * u, 0, bg="#f1e3c6", t=t)


def frame_s12(t):
    """«то двадцать четыре вкуса, то шесть»: вставка — слева большой столик с 24 баночками (на «двадцать» выскакивает и
    вздрагивает, сверху «24»), справа маленький с 6 баночками (на «шесть» выскакивает, «24» уходит, сверху «6»)."""
    a, b = T0("s12"), T1("s12")
    o = [rect(-1400, -1400, 2600, FLR, "#f1e3c6"), rect(-1400, FLR, 2600, 2900, "#d9d2c4"), line([(-1400, FLR), (2600, FLR)], 5, seed=701)]
    o.append(PR.glow(540, 900, 700, .3, "#fff1c0"))
    g1 = 1.0 + .08 * bump(t, W(49), .05, .3)
    big, _ = jam_table(330, FLR, 600, 24, .78, t, seed=1)
    if g1 > 0:
        o.append(f'<g transform="translate(330 {FLR}) scale({g1:.3f}) translate(-330 {-FLR})">{big}</g>')
    g2 = popu(t, W(53) - .1, .35)
    small, _ = jam_table(860, FLR, 300, 6, .78, t, seed=5)
    if g2 > 0:
        o.append(f'<g transform="translate(860 {FLR}) scale({g2:.3f}) translate(-860 {-FLR})">{small}</g>')
    out24 = ramp(t, W(53) - .15, .2)
    if t < W(53) - .15 + .2:
        o.append(f'<g opacity="{1 - out24:.2f}">' + fx.count_to(t, W(49), 24, 330, 640, 200) + '</g>')
    o.append(fx.count_to(t, W(53), 6, 860, 760, 220))
    bx = []
    if g1 > 0:
        bx.append((330 - 300 * g1, FLR - 640 * g1, 330 + 300 * g1, FLR))
    if g2 > 0:
        bx.append((860 - 150 * g2, FLR - 520 * g2, 860 + 150 * g2, FLR))
    layout.prop("два столика с джемом", camera.union(bx) if bx else (20, FLR - 720, 1030, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1040, 1.0 + .05 * u, 0, bg="#f1e3c6", t=t)


CROWD = [("stud82", 170, False), ("elder82", 400, False), ("mom82", 690, True), ("cour82", 920, True)]


def frame_s13(t):
    """«У большого столика останавливались чаще»: за большим столиком с 24 баночками толпа разных покупателей (студентка,
    пожилой, женщина, курьер в кепке) разглядывает джем, корзинки пустые; на «чаще» они пожимают плечами, «?»."""
    a, b = T0("s13"), T1("s13")
    o = store(t)
    heads = []
    for i, (who, x, fl) in enumerate(CROWD):
        k = .7
        pr = probe(lambda: shopper(who, x, k, t, "ah", flip=fl))
        hx, hy = pr["head"]
        sg = -1 if fl else 1
        shrug = bump(t, W(58) + .05 * i, .1, .5)
        f = shopper(who, x, k, t, "ah" if t < W(58) else "calm", n=(hx + sg * 90, hy + 250 - 60 * shrug), flip=fl,
                    lean=.03 * math.sin(t * 2 + i))
        hold = f["hold"]
        o.append(f["svg"])
        o.append(hand_basket(hold[0], hold[1] - 10, .6, (), seed=40 + 10 * i))
        heads.append(f["head"])
    tb, pts = jam_table(545, FLR + 60, 820, 24, .8, t, seed=1, jw=560)
    o.append(tb)
    o.append(fx.question(heads[1][0] + 40, heads[1][1] - 200, t, W(58) - .1, dur=1.2, k=.9))
    o.append(fx.question(heads[2][0] - 20, heads[2][1] - 200, t, W(58) + .05, dur=1.1, k=.8))
    layout.prop("толпа у большого столика", (100, heads[0][1] - 120, 1000, FLR + 60))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 545, 1080, 1.02 + .05 * u, 0, bg="#f1e3c6", t=t)


def frame_s14(t):
    """«а покупали намного чаще у маленького»: маленький столик с 6 баночками, кот-продавец в фартуке за ним довольный; две
    покупательницы кладут джем в корзинки — на «покупали» и «маленького» баночка перелетает в корзинку, искры."""
    a, b = T0("s14"), T1("s14")
    o = store(t)
    taken = (1 if t > W(60) + .25 else 0) + (1 if t > W(64) + .25 else 0)
    tb, pts = jam_table(560, FLR, 460, 6, 1.0, t, seed=5, hide=tuple(range(6 - taken, 6)), jw=300)
    o.append(tb)
    o.append(seller(720, FLR - 330, .52, t, dict(look=(-.3, -.2), perk=1.0, smile=1.0, paw=.6 * bump(t, W(64), .1, .6),
                                                 tail=14 * math.sin(t * 4))))
    buyers = [("stud82", 150, False, W(60)), ("mom82", 930, True, W(64))]
    for i, (who, x, fl, tt) in enumerate(buyers):
        k = .78
        pr = probe(lambda: shopper(who, x, k, t, "smile", flip=fl))
        hx, hy = pr["head"]
        sg = -1 if fl else 1
        bk = (hx - sg * 40, hy + 360)
        jx, jy = pts[5 - i]
        mv = ramp(t, tt - .2, .45)
        if 0 < mv < 1:
            px, py = jx + (bk[0] - jx) * mv, jy + (bk[1] + 60 - jy) * mv - 140 * math.sin(math.pi * mv)
            reach = (px, py - 40)
        else:
            reach = (hx + sg * 220, hy + 300) if mv <= 0 else (hx + sg * 120, hy + 330)
        f = shopper(who, x, k, t, "smile" if mv > .5 else "focus", n=reach, f=(bk[0], bk[1]), flip=fl)
        o.append(f["svg"])
        hb = f["hold_f"]
        o.append(hand_basket(hb[0], hb[1] - 10, .62, (JAMC[(i * 3) % 12],) if mv >= 1 else (), seed=60 + 10 * i))
        if 0 < mv < 1:
            o.append(jar(px, py + 40, .8, JAMC[(5 - i) * 5 % 12], seed=90 + i))
        o.append(fx.sparks(hb[0], hb[1] + 40, t, tt + .25, dur=.8, k=.8, seed=10 + i))
    layout.prop("маленький столик и покупатели", (60, FLR - 950, 1060, FLR))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1100, 1.0 + .05 * u, 0, bg="#f1e3c6", t=t)


# ───────────── решение ─────────────
def fan3(x0, y0, x1, y1, u=1.0, first=0.0, sel=0):
    """Три обложки веером на экране; first 0…1 — первая раскрывается на весь экран."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + (y1 - y0) * .06
    h = (y1 - y0) * .72
    w = h * .72
    o = f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="#20264a"/>'
    for j in (2, 1, 0) if first > 0 else (0, 2, 1):
        ang = (-1 + j) * 14 * u
        dx = (-1 + j) * w * .62 * u
        idx = (11, 23, 35)[j]
        if j == 0 and first > 0:
            fw = w + ((x1 - x0) - w) * first
            fh = h + ((y1 - y0) - h) * first
            fx_ = cx + dx * (1 - first)
            fy_ = cy + ((y0 + y1) / 2 - cy) * first
            o += f'<g transform="rotate({ang * (1 - first):.1f} {fx_:.1f} {fy_:.1f})">' + cover(fx_ - fw / 2, fy_ - fh / 2, fx_ + fw / 2, fy_ + fh / 2, idx) + '</g>'
            continue
        o += (f'<g transform="rotate({ang:.1f} {cx + dx:.1f} {cy + h * .4:.1f})">' + cover(cx + dx - w / 2, cy - h / 2, cx + dx + w / 2, cy + h / 2, idx)
              + '</g>')
    if first <= 0 and sel is not None:
        pass
    return o


def frame_s15(t):
    """«Поэтому теперь Дима выбирает из трёх сериалов»: та же гостиная, лампочка-идея на «Поэтому»; на экране вместо сетки
    на «трёх» встают три обложки веером; Дима показывает на них пультом, кот рядом поднимает уши."""
    a, b = T0("s15"), T1("s15")
    o, sf = living(t, "evening", v=0)
    u3 = popu(t, W(70) - .15, .35)
    x0, y0, x1, y1 = scr()
    inner = fan3(x0, y0, x1, y1, u3) if u3 > 0 else grid(x0, y0, x1, y1, 3, 2, off=5)
    o.append(the_tv(inner, 1.0))
    hx, hy = probe(lambda: sofa_dima(t, "resolve"))["head"]
    rm = (hx + 220, hy + 160)
    f = sofa_dima(t, "resolve" if t < W(70) else "sure82", n=(rm[0] + 6, rm[1] + 30), lean=.06, head_add=.04)
    o.append(f["svg"])
    o.append(remote(rm[0], rm[1], .95, rot=60, lit=bump(t, W(70), .02, .25)))
    o.append(tv_light(f, .8, t))
    o.append(sf["arm_r"])
    fhx, fhy = f["head"]
    o.append(fx.idea(fhx - 20, fhy - 240, t, W(65), dur=1.6, k=1.0))
    o.append(cat(135, SEAT + 6, .58, t, dict(look=(.9, -.3), perk=1.0, smile=.8, legs=.3 * bump(t, W(70), .05, .3), tail=16 * math.sin(t * 4))))
    layout.prop("Дима и три обложки", camera.union([hero_box(), tv_box()]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 545, 1110, 1.06 + .05 * u, 0, t=t)


def frame_s16(t):
    """«а если не решил за пять минут, включает первый»: вставка — экран крупно, три обложки веером, справа снизу секундомер, на
    «пять» на нём встаёт сектор в пять минут; на «включает» палец жмёт пульт, на «первый» первая обложка раскрывается на
    весь экран, «плей»."""
    a, b = T0("s16"), T1("s16")
    o = [rect(-1400, -1400, 2600, 2900, "#2d3458"), PR.glow(540, 880, 760, .5, BLUE)]
    gz = 1 + .06 * ease_io(ramp(t, a, b - a))
    cx, cy, w, h = 540.0, 860.0, 900.0 * gz, 600.0 * gz
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    first = ease_io(ramp(t, W(80) - .1, .4))
    inner = fan3(x0, y0, x1, y1, 1.0, first)
    if first >= 1:
        inner += trailer_screen(t, W(80), bump(t, W(80) + .3, .02, .2), x0, y0, x1, y1)
    o.append(tv(cx, cy, w, h, inner, 1.2, legs=False, seed=390))
    sw = popu(t, W(77) - .15, .3)
    if sw > 0:
        o.append(tf(PR.stopwatch(0, 0, 1.0, hand_a=30 * ramp(t, W(77), .4), sector_a=30.0, click=bump(t, W(77), .03, .2), t=t, seed=3),
                    880, 1330, .95 * sw))
    pr = max(bump(t, W(79), .03, .2), bump(t, W(80), .03, .2))
    o.append(thumb_remote(380, 1480, 1.5, t, pr, rot=8))
    o.append(fx.sparks(cx, cy - h / 2 - 40, t, W(80) + .2, dur=.8, k=1.3, seed=8))
    layout.prop("экран с тремя обложками", (x0 - 30, y0 - 30, x1 + 30, y1 + 30))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1000, 1.0 + .06 * u, 0, bg="#2d3458", t=t)


# ───────────── итог ─────────────
def popcorn(x, y, k=1.0, t=0.0, hop=0.0):
    """Ведёрко попкорна в красно-белую полоску (дно в (x, y)), сверху горка зёрен; hop — зёрна подпрыгивают."""
    o = shape([(-70, -170, 1), (70, -170, 1), (52, 0, 1), (-52, 0, 1)], "#ffffff",
              "".join(f'<polygon points="{-70 + 28 * q},-170 {-56 + 28 * q},-170 {-42 + 22.4 * q * .9 - 6},0 {-52 + 20.8 * q},0" fill="{RED}"/>'
                      for q in range(0, 6, 2)), w=4, seed=7900)
    for j in range(9):
        bx = -60 + 15 * j
        by = -180 - 18 * math.sin(j * 1.3) - 40 * hop * math.sin(j * 2.1 + 1) ** 2
        o += shape(ellipse_pts(bx, by, 22, 18, 10), "#fff6d8", blob(ellipse_pts(bx + 6, by + 5, 10, 7, 8), "#f2c14e", .6), w=2.6, seed=7910 + j)
    return tf(o, x, y, k)


def watching(t, wave=0.0, turn=0.0):
    """Дима и кот на диване смотрят сериал: Дима с попкорном, кот рядом (справа) смотрит на экран; turn — кот к зрителю."""
    o, sf = living(t, "evening", v=0)
    x0, y0, x1, y1 = scr()
    o.append(the_tv(trailer_screen(t, 0.0, 0.0, x0, y0, x1, y1, play=False), .9))
    hx, hy = probe(lambda: sofa_dima(t, "calm_smile", x=330))["head"]
    pc = (hx + 120, hy + 330)
    f = sofa_dima(t, "calm_smile", n=(pc[0] + 20, pc[1] - 160 + 30 * math.sin(t * 3)), f=(pc[0] - 40, pc[1] - 80), x=330, lean=-.08, head_add=.02)
    o.append(f["svg"])
    o.append(popcorn(pc[0], pc[1], .9, t, bump(t, W(82), .05, .4)))
    o.append(tv_light(f, .6, t))
    o.append(sf["arm_r"])
    st = dict(look=(.9 - 1.0 * turn, -.2 + .1 * turn), perk=1.0, smile=.9, tail=14 * math.sin(t * 3), paw=.8 * wave, tilt=8 * turn * math.sin(t * 8))
    o.append(cat(135, SEAT + 6, .6, t, st))
    return o, f


def frame_s17(t):
    """«Сериал идёт, а кот смотрит его вместе с Димой»: вечер, сериал идёт на экране, Дима с попкорном расслабленно на
    диване; на «кот» кот рядом поворачивает голову к экрану, сердечко."""
    a, b = T0("s17"), T1("s17")
    o, f = watching(t)
    o.append(fx.heart(140, SEAT - 340, t, W(85), dur=1.3, k=.8))
    o.append(fx.sparks(TV_C[0], TV_C[1] - 200, t, W(82), dur=.8, k=1.0, seed=4))
    layout.prop("Дима, кот и сериал", camera.union([hero_box(), tv_box()]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1110, 1.06 + .06 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если ты тоже теряешь вечер на выбор»: Дима с попкорном смотрит сериал, кот поворачивается к зрителю и машет лапой."""
    a, b = T0("s19"), T1("s19")
    turn = ease_io(ramp(t, a, .35))
    wave = ease_out(ramp(t, W(95) - .2, .3)) * (.7 + .3 * math.sin(t * 12))
    o, f = watching(t, wave=wave, turn=turn)
    o.append(fx.heart(140, SEAT - 340, t, W(98) - .1, dur=1.2, k=.8))
    layout.prop("Дима и кот у сериала", camera.union([hero_box(), tv_box()]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 520, 1120, 1.12 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
