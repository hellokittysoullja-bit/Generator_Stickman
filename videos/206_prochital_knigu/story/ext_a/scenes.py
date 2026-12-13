"""Рилс 206 «КНИГА ЗА НЕДЕЛЮ, В ГОЛОВЕ НОЛЬ» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: комната со столом вечером (хук), улица с подругой, спальня, прихожая с зеркалом, «голова-шкаф» (метафора),
аудитория Сент-Луиса, кухня днём (решение), парк со скамейкой (призыв). Толстая книга — синяя, без букв, с закладками;
на экране только слова речи (надписи — в plan.py)."""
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
BOOK = "#3f6fb5"              # обложка книги
BOOK_SH = "#2d548f"
PAGE = "#fbf8f1"


# ───────────── общие помощники ─────────────
def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def probe(fn):
    """Рисует фигуру, не оставляя её рамки в реестре (для замера головы/рук)."""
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
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .24 * u)


def page_lines(x0, y0, x1, y1, n=5, seed=0, col="#cfc6b4"):
    o = ""
    for j in range(n):
        yy = y0 + (y1 - y0) * (j + .5) / n
        o += line([(x0, yy), (x1 - (30 if j == n - 1 else 0), yy)], 4, col, taper=0, wmin=1, seed=seed + j)
    return o


def tome(x, y, k=1.0, rot=0.0, seed=0, marks=3, col=BOOK):
    """Толстая закрытая книга обложкой к зрителю (центр): торец страниц справа и снизу, закладки сверху, круглая
    эмблема без букв."""
    o = ""
    for j in range(marks):                                     # закладки торчат сверху
        mx = -70 + 55 * j
        c = (RED, GOLD, "#5fae6e", "#b06ab3")[j % 4]
        o += shape([(mx - 12, -150, 1), (mx + 12, -150, 1), (mx + 12, -205 - 12 * (j % 2), 1), (mx, -192 - 12 * (j % 2), 1),
                    (mx - 12, -205 - 12 * (j % 2), 1)], c, "", w=3, seed=seed + 40 + j)
    o += shape([(-120, -160, 1), (150, -160, 1), (162, -146, 1), (162, 186, 1), (-108, 186, 1), (-120, 170, 1)], PAGE,
               "".join(line([(150, -140 + 20 * j), (150, 170)], 2, "#d9d0bd", taper=0, wmin=1, seed=seed + 60 + j) for j in range(0))
               + line([(152, -140), (152, 176)], 2.4, "#d9d0bd", taper=0, wmin=1, seed=seed + 61)
               + line([(-100, 178), (150, 178)], 2.4, "#d9d0bd", taper=0, wmin=1, seed=seed + 62), w=4, seed=seed + 1)
    o += shape(lib.rrect(-140, -175, 140, 170, 14), col, blob(lib.rect_pts(-140, -175, -104, 170), BOOK_SH, .9)
               + blob(lib.rect_pts(100, -175, 140, 170), BOOK_SH, .35), w=5, seed=seed + 2)
    o += line([(-98, -175), (-98, 170)], 3, "#1d2a48", taper=0, wmin=1, seed=seed + 3)
    o += shape(ellipse_pts(18, -20, 62, 62, 18), GOLD, shape(ellipse_pts(18, -20, 36, 36, 14), "#f7d77a", "", w=2.6, seed=seed + 5),
               w=4, seed=seed + 4)
    o += line([(-60, 100), (90, 100)], 6, GOLD, taper=0, wmin=1, seed=seed + 6)
    return tf(o, x, y, k, rot)


def spread(x, y, k=1.0, u=0.0, rot=0.0, seed=0, flipping=0.0):
    """Книга, которую захлопывают (центр низа корешка в (x, y)): u 0 — раскрыта (две страницы), 1 — закрыта (обложка
    лежит на левой половине). flipping 0…1 — на раскрытой книге переворачивается страница справа налево."""
    u = clamp(u)
    W_, H_ = 230, 300
    sh = 115 * u                                               # закрытая книга встаёт по центру
    o = ""
    o += shape(lib.rrect(-W_ - 18, -H_ - 8, W_ * (1 - u) + 18, 18, 14), BOOK, "", w=5, seed=seed + 1)     # задняя обложка
    o += shape(lib.rect_pts(-W_, -H_, 0, 0), PAGE, page_lines(-W_ + 30, -H_ + 40, -30, -30, 6, seed + 10), w=4, seed=seed + 2)
    c = math.cos(math.pi * u)
    if c > 0:
        o += shape([(0, -H_, 1), (W_ * c, -H_ + 14 * (1 - c), 1), (W_ * c, -14 * (1 - c), 1), (0, 0, 1)], PAGE,
                   page_lines(14, -H_ + 40, W_ * c - 20, -30, 6, seed + 20) if c > .3 else "", w=4, seed=seed + 3)
    else:
        o += shape([(0, -H_, 1), (W_ * c, -H_ + 14 * (1 + c), 1), (W_ * c, -14 * (1 + c), 1), (0, 0, 1)], BOOK,
                   blob(ellipse_pts(W_ * c / 2, -H_ / 2, 40 * -c, 40, 14), GOLD, .9) if c < -.4 else "", w=5, seed=seed + 4)
    if flipping > 0 and u < .05:
        fc = math.cos(math.pi * clamp(flipping))
        o += shape([(0, -H_, 1), (W_ * fc, -H_ - 20 * (1 - abs(fc)), 1), (W_ * fc, 20 * (1 - abs(fc)) - 6, 1), (0, 0, 1)], "#fffdf7",
                   "", w=3.4, seed=seed + 5)
    o += line([(0, -H_), (0, 0)], 4, "#9a8f78", taper=0, wmin=1, seed=seed + 6)
    return tf(f'<g transform="translate({sh:.1f} 0)">{o}</g>', x, y, k, rot)


def blank_page(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(lib.rect_pts(-60, -80, 60, 80), "#ffffff", "", w=3.4, seed=seed)
    return tf(o, x, y, k, rot)


def fly_pages(t, t0, x0, y0, n=5, dx=1.0, k=1.0, d=1.1, spread_=1.0, up=1.0):
    """Пустые страницы вылетают из точки (голова) веером: dx — направление по x (±1)."""
    o = ""
    for j in range(n):
        tj = t0 + .09 * j
        if t < tj:
            continue
        u = (t - tj) / d
        if u >= 1:
            continue
        a = (-.9 + .45 * j / max(1, n - 1) * 2) * spread_
        vx, vy = dx * (380 + 90 * (j % 3)), (-420 + 260 * a) * up
        px, py = x0 + vx * u, y0 + vy * u + 260 * u * u
        o += f'<g opacity="{1 - u ** 3:.3f}">{blank_page(px, py, k * (.5 + .6 * u), dx * (120 * u + 25 * j), seed=900 + j)}</g>'
    return o


def empty_cloud(x, y, t, t0, k=1.0, w=300, h=200, seed=6):
    """Пустое облачко мысли над головой (кружок-«ноль» бледный внутри)."""
    u = popu(t, t0, .3)
    if u <= 0:
        return ""
    wob = 1 + .03 * math.sin(t * 7)
    return PR.thought_cloud(x, y, k * wob, w=w, h=h, u=u, seed=seed, dots=1)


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


def prof_cat(x, y, k, t, st, board=True, write=0.0, ticks=0.0):
    """Кот-профессор: круглые очки, планшет в лапе."""
    o = cat(x, y, k, t, st)
    o += things.cat_glasses(x, y, k)
    if board:
        o += clipboard(x + 130 * k, y - 120 * k, k * 1.3, rot=-10 + 4 * math.sin(t * 9) * write, u=ticks)
    return o


def nod(t, a, f=6.0, amp=7.0):
    """Кивок кота (наклон головы, °)."""
    return amp * max(0.0, math.sin((t - a) * f)) if t >= a else 0.0


# ───────────── хук: комната со столом вечером ─────────────
STUDY_V = 0
S_HIP = (380.0, 1250.0)       # таз Димы на стуле (якорь study v0)
S_K = .86


def study_room(t, tod="evening"):
    P = PL.study(t, tod=tod, v=STUDY_V, laptop=False)
    o = [P["svg"]]
    if tod == "evening":
        o.append(dusk(.8))
        o.append(PR.glow(760, 880, 520, .45, "#ffd58a"))
    return P, o


def hook_slam(t):
    """Ход захлопывания: в кадре 0 книга уже закрывается, захлопнута на ударе."""
    return ease_io(clamp((t + .4) / (HIT + .4)))


def hook_body(t, mark=True):
    """Вечер, комната со столом: Дима на стуле гордо захлопывает толстую книгу (пыль, искры), над головой выскакивает
    пустое облачко; кот на столе подскакивает."""
    P, o = study_room(t)
    u = hook_slam(t)
    bx, by = 700.0, 1150.0 - 40 * bump(t, HIT, .02, .25)
    kb = .8
    right = bx + kb * (230 * math.cos(math.pi * u) + 115 * u)
    left = bx + kb * (-230 + 115 * u)
    hx, hy = S_HIP
    expr = "proud82" if t < W(2) else "puzzled82"
    f = pose.reach(lambda arms: people.dima82(hx, hy, S_K, expr, "sit_desk", t=t, feet=people.sit_kw(hx, hy, S_K)["feet"],
                                              lean_add=.06, head_add=.04 - .05 * bump(t, HIT, .03, .3), arms=arms),
                   n=(max(left + 60, right - 20), by - 60), f=(left + 30, by - 120))
    o.append(f["svg"])
    o.append(spread(bx, by, kb, u, rot=-4 + 6 * u, seed=1))
    if t >= HIT:
        q = clamp((t - HIT) / .7)
        o.append(f'<g opacity="{1 - q:.3f}">{PR.puff_cloud(bx - 120 - 120 * q, by - 140, .7 + .6 * q, 1.0, seed=3)}'
                 f'{PR.puff_cloud(bx + 120 + 120 * q, by - 120, .6 + .5 * q, 1.0, seed=4)}</g>')
    o.append(fx.sparks(bx, by - 160, t, HIT, dur=.8, k=1.1, seed=5))
    hhx, hhy = f["head"]
    o.append(empty_cloud(hhx + 250, hhy - 150, t, W(2) - .05, k=1.0, w=300, h=190))
    o.append(fx.question(hhx + 250, hhy - 160, t, W(2) + .15, dur=9.0, k=.9))
    jump = bump(t, HIT, .04, .3)
    o.append(cat(860, 1170 - 80 * jump, .62, t, dict(look=(-.8, -.3), perk=1.0, legs=.6 * jump, tail=20 * math.sin(t * 7), smile=0.0)))
    if mark:
        layout.prop("Дима с книгой", camera.union([hero_box(), (left - 20, by - 300 * kb, max(left + 230 * kb, right) + 20, by + 20)]))
    return "".join(o)


HOOK_CAM = (590, 1010, 1.06)


def frame_s01(t):
    """ХУК: Дима захлопывает толстую книгу, пыль и искры, пустое облачко над головой, кот подскакивает."""
    dx, dy = shake(t, HIT, 9)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── «за неделю»: книга встаёт на полку ─────────────
def spine(x, y, w, h, col, seed=0, tilt=0.0):
    o = shape(lib.rrect(-w / 2, -h, w / 2, 0, 6), col, blob(lib.rect_pts(-w / 2, -h * .82, w / 2, -h * .76), "#ffffff", .35)
              + blob(lib.rect_pts(-w / 2, -h * .2, w / 2, -h * .14), "#ffffff", .35), w=4, seed=seed)
    return tf(o, x, y, 1.0, tilt)


def frame_s02(t):
    """«за неделю»: вставка — рука ставит толстую книгу на полку рядом с другими, пыль, закладки торчат."""
    a, b = T0("s02"), T1("s02")
    o = [rect(-1400, -1400, 2600, 2900, "#e9dcc4"), PR.glow(540, 1000, 700, .3, "#fff1c8")]
    o.append(shape(lib.rect_pts(-200, 1240, 1300, 1290), "#9b6c42", blob(lib.rect_pts(-200, 1274, 1300, 1290), "#6e4a2c", .7), w=5, seed=20))
    cols = ["#c0504d", "#e0a33a", "#5f9a6e", "#8a6fb5", "#4f78b5", "#d9c9a8", "#c0504d"]
    xs = [40, 110, 170, 245]
    for j, xx in enumerate(xs):
        o.append(spine(xx, 1240, 60 + 8 * (j % 2), 380 + 40 * (j % 3), cols[j], seed=30 + j, tilt=0))
    for j, xx in enumerate([900, 975, 1050]):
        o.append(spine(xx, 1240, 64, 400 + 30 * (j % 2), cols[j + 3], seed=40 + j, tilt=-4 if j == 0 else 0))
    land = ease_out(ramp(t, a - .1, W(4) - a + .25))
    bx = 900 - 330 * land
    by = 1240 - 300 * 1.25 - 40 * (1 - land) + 30 * bump(t, W(4) + .15, .03, .2)
    o.append(tome(bx, by + 375 - 375, 1.25, rot=8 * (1 - land), seed=7, marks=4))
    hand_x = bx + 175
    o.append(people.hand_svg("dima", (hand_x + 250, by + 60), (-.95, -.1), k=2.3, curl=(.1, .1, .15, .2), spread=.15, thumb=.3, seed=81))
    if t >= W(4):
        q = clamp((t - W(4) - .1) / .6)
        o.append(f'<g opacity="{1 - q:.3f}">{PR.puff_cloud(bx - 220 - 80 * q, 1200, .7 + .5 * q, 1.0, seed=8)}'
                 f'{PR.puff_cloud(bx + 220 + 80 * q, 1210, .6 + .5 * q, 1.0, seed=9)}</g>')
    o.append(fx.sparks(bx, by - 260, t, W(4) + .1, dur=.7, k=1.0, seed=6))
    o.append(PR.speed_arcs(bx + 260, by, 1.0, 1 - land, t, seed=7, n=3, ang=0))
    layout.prop("толстая книга", (bx - 180, by - 260, bx + 210, by + 240))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1000, 1.0 + .06 * u, 0, bg="#e9dcc4", t=t)


# ───────────── улица: не смог пересказать ─────────────
STREET_FL = 1400.0


def street_bg(t, tod="day"):
    P = PL.street(t, tod=tod, v=1)
    return P, [P["svg"]]


def friend(x, t, expr="calm", k=1.0, flip=True, fl=STREET_FL, **kw):
    hip = fl - (people.LEG_LEN - 12) * k - 6
    return people.townsman82("student", x, hip, k, "rest", t=t, expr=expr, feet="stand", flip=flip, **kw)


def frame_s03(t):
    """«а через день не смог пересказать ни одной мысли»: улица; подруга спрашивает «?», Дима открывает рот — из головы
    вылетают пустые страницы, облачко пустое, капля пота."""
    a, b = T0("s03"), T1("s03")
    P, o = street_bg(t)
    lean = .06 * bump(t, W(7), .1, .6)
    fr = friend(840, t, "talk" if t < W(9) else "ah", k=1.0, lean_add=-lean)
    o.append(fr["svg"])
    fhx, fhy = fr["head"]
    o.append(fx.question(fhx - 40, fhy - 210, t, W(7) - .1, dur=9.0, k=1.0))
    gesture = ease_out(ramp(t, W(9), .3))
    dhx = 270
    pr = probe(lambda: stand(dhx, t, "calm82", "d82_rest", k=1.0, fl=STREET_FL))
    hx, hy = pr["head"]
    f = pose.reach(lambda arms: stand(dhx, t, "wow82" if t < W(10) else "panic82", "d82_rest", k=1.0, fl=STREET_FL, arms=arms,
                                      head_add=-.04 * gesture),
                   n=(hx + 110 + 30 * math.sin(t * 9) * gesture, hy + 430 - 140 * gesture))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fly_pages(t, W(10) - .1, hx - 20, hy - 40, n=6, dx=-1.0, k=1.0, spread_=.8, up=.15))
    o.append(empty_cloud(hx + 220, hy - 60, t, W(11) - .05, k=.8, w=280, h=170, seed=8))
    o.append(fx.sweat(hx + 120, hy - 60, t, W(12), dur=1.0, k=1.1))
    layout.prop("Дима и подруга", camera.union([hero_box(), (fhx - 170, fhy - 160, fhx + 170, fhy + 700)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(12), 6)
    return view("".join(o), 550 + dx, 420 + dy, 1.0 + .04 * u, 0, t=t)


# ───────────── вставка: каждая страница знакома ─────────────
def frame_s04(t):
    """«Каждая страница казалась знакомой»: книга крупно, рука листает, над каждой перевёрнутой страницей — галочка."""
    a, b = T0("s04"), T1("s04")
    o = [rect(-1400, -1400, 2600, 2900, "#d9e6d2"), PR.glow(540, 1050, 760, .35, "#ffffff")]
    o.append(shape(lib.rect_pts(-200, 1300, 1300, 2400), "#b98a5a", "", w=5, seed=50))
    flips = [a + .1 + (W(17) + .2 - a) * j / 4 for j in range(5)]
    fl = 0.0
    for q in flips:
        if q <= t < q + .32:
            fl = (t - q) / .32
    bx, by = 540, 1330
    o.append(spread(bx, by, 2.1, 0.0, seed=11, flipping=fl))
    n = sum(1 for q in flips if t >= q + .3)
    for j in range(5):
        cx = 170 + 185 * j
        if j < n:
            s = popu(t, flips[j] + .3, .25)
            o.append(PR.check_mark(cx, 600, 1.8 * s, 1.0, col="#3aa655", seed=60 + j))
        else:
            o.append(shape(ellipse_pts(cx, 600, 46, 46, 16), "#ffffff", "", w=3, seed=70 + j).replace('stroke-opacity', 'stroke-opacity')
                     if False else f'<circle cx="{cx}" cy="600" r="44" fill="#ffffff" fill-opacity=".55" stroke="#9fb39a" stroke-width="5"/>')
    o.append(fx.sparks(170 + 185 * min(4, max(0, n - 1)), 600, t, W(17), dur=.8, k=1.0, seed=3))
    ang = math.pi * fl
    hx = bx + 2.1 * 230 * math.cos(ang) * (1 if fl > 0 else 1)
    o.append(people.hand_svg("dima", (max(hx, bx + 2.1 * 200) + 230, by - 2.1 * 120), (-.9, .2), k=2.4,
                             curl=(.15, .1, .15, .2), spread=.15, thumb=.3, seed=84))
    layout.prop("книга", (bx - 2.1 * 250, by - 2.1 * 310, bx + 2.1 * 250, by + 30))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 980, 1.0 + .05 * u, 0, bg="#d9e6d2", t=t)


# ───────────── спальня: сказать нечего / почему вылетает ─────────────
def bedroom(t, tod="evening"):
    P = PL.bedroom(t, tod=tod, v=2)
    o = [P["svg"]]
    if tod == "evening":
        o.append(dusk(.7))
        o.append(PR.glow(1010, 1000, 420, .5, "#ffd58a"))
    o.append(P["fg"])
    return P, o


BED_HIP = (560.0, 1330.0)


def bed_dima(t, expr, n=None, f=None, k=.85, head_add=0.0, lean=0.0):
    x, hip = BED_HIP
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(x, hip, k)["feet"],
                                                 head_add=head_add, lean_add=lean, arms=arms), n=n, f=f)


def frame_s05(t):
    """«а сказать было нечего»: спальня вечером, Дима на краю кровати с закрытой книгой на коленях, пустое облачко;
    на «нечего» разводит руками; кот на кровати смотрит."""
    a, b = T0("s05"), T1("s05")
    P, o = bedroom(t)
    x, hip = BED_HIP
    sh = ease_out(ramp(t, W(20), .3))
    pr = probe(lambda: bed_dima(t, "calm82"))
    hx, hy = pr["head"]
    lap = (x + 150, hip - 40)
    f = bed_dima(t, "doubt" if t > W(20) else "glassy", n=(lap[0] + 40 + 170 * sh, lap[1] - 60 - 160 * sh),
                 f=(lap[0] - 80 - 200 * sh, lap[1] - 60 - 160 * sh), head_add=-.02)
    o.append(tome(lap[0] + 10, lap[1] - 40 + 30 * sh, .55, rot=-70 + 10 * sh, seed=21, marks=3))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(empty_cloud(hx + 220, hy - 190, t, a + .05, k=1.0, w=320, h=200, seed=9))
    o.append(fx.question(hx + 220, hy - 200, t, W(21) - .1, dur=9.0, k=.8))
    o.append(cat(250, 1350, .6, t, dict(look=(.8, -.4), perk=.7, tail=12 * math.sin(t * 4), smile=0.0)))
    layout.prop("Дима с книгой", camera.union([hero_box(), (hx + 60, hy - 300, hx + 380, hy - 80)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1010, 1.05 + .05 * u, 0, t=t)


def frame_s06(t):
    """«Знаешь, почему прочитанное так быстро вылетает?»: кот впереди к зрителю с «?»; за ним Дима на кровати, из головы
    в окно вылетают страницы."""
    a, b = T0("s06"), T1("s06")
    P, o = bedroom(t)
    x, hip = BED_HIP
    f = bed_dima(t, "glassy", n=(x + 190, hip - 90), f=(x + 120, hip - 80), head_add=.04)
    o.append(tome(x + 160, hip - 120, .5, rot=-75, seed=22, marks=3))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fly_pages(t, a + .1, hx - 30, hy - 60, n=4, dx=1.0, k=.9, d=1.2))
    o.append(fly_pages(t, W(26), hx - 30, hy - 60, n=7, dx=1.0, k=1.0, d=1.0, spread_=1.2))
    jump = bump(t, W(22), .05, .3)
    st = dict(look=(0, .05), perk=1.0, smile=.4, tilt=8 * math.sin(math.pi * ramp(t, W(23), .6)), paw=.7 * ease_out(ramp(t, W(22), .3)),
              legs=.5 * jump, tail=16 * math.sin(t * 5))
    o.append(cat(230, 1560 - 60 * jump, 1.0, t, st))
    o.append(fx.question(300, 1080, t, W(23) - .1, dur=9.0, k=1.3))
    layout.prop("кот и Дима", camera.union([hero_box(), (70, 1170, 470, 1570)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1080, 1.0 + .06 * u, 0, t=t)


# ───────────── прихожая: знакомое кажется выученным ─────────────
def frame_s07(t):
    """«Знакомое кажется выученным»: прихожая, Дима у зеркала гордо держит книгу у груди, над головой вспыхивает
    золотая галочка; кот у двери."""
    a, b = T0("s07"), T1("s07")
    P = PL.hall(t, tod="day", v=1)
    o = [P["svg"]]
    pr = probe(lambda: stand(560, t, "proud82", "d82_rest", k=.86, fl=FLR))
    hx, hy = pr["head"]
    bx, by = hx + 70, hy + 400
    f = pose.reach(lambda arms: stand(560, t, "proud82" if t < W(30) else "laugh82", "d82_rest", k=.86, fl=FLR, arms=arms,
                                      head_add=.05),
                   n=(bx + 100, by + 90), f=(bx - 90, by + 110))
    o.append(f["svg"])
    o.append(tome(bx, by, .72, rot=-6 + 4 * math.sin(t * 3), seed=31, marks=3))
    hx, hy = f["head"]
    s = popu(t, W(30) - .05, .3)
    if s > 0:
        o.append(PR.glow(hx, hy - 260, 200, .8 * s, "#ffe08a"))
        o.append(PR.check_mark(hx, hy - 260, 2.2 * s, 1.0, col=GOLD, seed=33))
    o.append(fx.sparks(hx, hy - 260, t, W(30), dur=.9, k=1.1, seed=7))
    o.append(cat(930, FLR, .55, t, dict(look=(-.8, -.4), perk=.8, smile=.2, tail=14 * math.sin(t * 5))))
    layout.prop("Дима с книгой", camera.union([hero_box(), (bx - 120, by - 150, bx + 120, by + 150)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 590, 960, 1.0 + .05 * u, 0, t=t)


# ───────────── голова-шкаф: достать не пробовал ─────────────
def head_cabinet(x, y, k, t, tug=0.0, shake_=0.0):
    """Шкаф в форме головы Димы (низ по центру): кожа, вихры сверху, ухо сбоку; стеклянная дверца, за ней толстая книга;
    на дверце висит замок."""
    o = ""
    hair = [(-260, -820), (-220, -960, 1), (-150, -880), (-90, -1010, 1), (-10, -900), (60, -1020, 1), (120, -890), (200, -980, 1),
            (250, -840), (280, -760, 1)]
    o += shape([(-280, -700)] + hair + [(290, -700, 1)], "#6b3f22", "", w=5, seed=1201)
    o += shape([(-280, 0, 1), (-290, -560), (-250, -760), (-120, -860), (60, -870), (220, -800), (290, -600), (285, 0, 1)], "#ecc4a2",
               blob(lib.rect_pts(200, -800, 300, 0), "#d9a985", .6), w=6, seed=1202)
    o += shape([(-280, -520), (-350, -480), (-360, -380), (-290, -340, 1)], "#ecc4a2", "", w=5, seed=1203)        # ухо
    o += shape([(-240, -150, 1), (250, -150, 1), (250, 0, 1), (-240, 0, 1)], "#9b6c42", "", w=5, seed=1204)           # цоколь
    dx = 8 * math.sin(t * 40) * tug
    door = lib.rrect(-190 + dx, -680, 200 + dx, -200, 20)
    o += shape(door, "#cfe6f2", blob(lib.rect_pts(-190 + dx, -680, -100 + dx, -200), "#ffffff", .45), w=6, seed=1205)
    o += tome(10 + dx, -440, .9, rot=-4, seed=1210, marks=3)
    o += shape(door, "none", "", w=6, seed=1206).replace('fill="none"', 'fill="#e6f4fb" fill-opacity=".25"')
    o += shape(lib.rrect(150 + dx, -470, 175 + dx, -380, 8), "#9aa0aa", "", w=4, seed=1207)                          # ручка
    o += things.padlock(160 + dx + 6 * math.sin(t * 50) * shake_, -330, .42, state="red", shake_=shake_, t=t)
    return tf(o, x, y, k)


def frame_s08(t):
    """«но достать это из головы ты ни разу не пробовал»: голова-шкаф, книга за стеклом; Дима тянет ручку дверцы, дверца
    дёргается, замок трясётся, капля пота."""
    a, b = T0("s08"), T1("s08")
    o = [rect(-1400, -1400, 2600, 2900, "#e8dff2"), PR.glow(640, 900, 700, .35, "#ffffff")]
    o.append(rect(-1400, FLR, 2600, 2900, "#c9b9a0"))
    o.append(line([(-1400, FLR), (2600, FLR)], 5, seed=12))
    cx, ck = 700.0, 1.0
    tug = ramp(t, W(32), .2) * (1 - .5 * ramp(t, W(38) + .3, .4))
    o.append(head_cabinet(cx, FLR, ck, t, tug=tug, shake_=bump(t, W(38), .03, .4) + .4 * tug))
    handle = (cx + 162 * ck, FLR - 425 * ck)
    pull = 14 * math.sin(t * 40) * tug
    f = pose.reach(lambda arms: stand(250, t, "strain" if t > W(32) else "focus", "d82_rest", k=.84, fl=FLR, arms=arms,
                                      lean_add=-.08 * tug),
                   n=(handle[0] - 20 + pull, handle[1] + 10))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx + 110, hy - 50, t, W(38), dur=1.2, k=1.1))
    o.append(fx.exclaim(handle[0] + 60, handle[1] - 220, t, W(38), dur=1.0, k=1.0))
    o.append(cat(1020, FLR, .5, t, dict(look=(-.9, -.4), perk=1.0, tilt=10, tail=12 * math.sin(t * 5))))
    layout.prop("голова-шкаф", (cx - 360 * ck, FLR - 1020 * ck, cx + 300 * ck, FLR))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(38), 6)
    return view("".join(o), 620 + dx, 980 + dy, .98 + .06 * u, 0, bg="#e8dff2", t=t)


# ───────────── Сент-Луис: аудитория ─────────────
SYM = ("sun", "fish", "tree", "house")


def symbol(kind, x, y, k=1.0, seed=0):
    if kind == "sun":
        o = shape(ellipse_pts(0, 0, 36, 36, 16), GOLD, "", w=4, seed=seed)
        for j in range(8):
            a_ = j * math.pi / 4
            o += line([(48 * math.cos(a_), 48 * math.sin(a_)), (66 * math.cos(a_), 66 * math.sin(a_))], 6, "#e0a33a", taper=0, wmin=1, seed=seed + j)
    elif kind == "fish":
        o = shape([(-50, 0), (-10, -32), (30, -10, 1), (60, -34, 1), (56, 0), (60, 34, 1), (30, 10, 1), (-10, 32)], "#5fa8d3",
                  blob(ellipse_pts(-28, -6, 6, 6, 8), INK), w=4, seed=seed)
    elif kind == "tree":
        o = shape(lib.rect_pts(-10, 10, 10, 60), "#8a5a3a", "", w=4, seed=seed) + shape(ellipse_pts(0, -14, 44, 42, 14), "#5fae6e", "", w=4, seed=seed + 1)
    else:
        o = shape([(-44, 54, 1), (-44, -4, 1), (0, -46, 1), (44, -4, 1), (44, 54, 1)], "#e07a5f",
                  shape(lib.rect_pts(-12, 20, 12, 54), "#8a5a3a", "", w=3, seed=seed + 1), w=4, seed=seed)
    return tf(o, x, y, k)


def word_card(x, y, k, kind, back=False, rot=0.0, seed=0):
    """Карточка слова: лицом — картинка-символ, рубашкой — синяя с узором."""
    if back:
        o = shape(lib.rrect(-80, -100, 80, 100, 12), "#4f78b5", shape(lib.rrect(-60, -80, 60, 80, 10), "#6a92cf", "", w=3, seed=seed + 1),
                  w=4, seed=seed)
    else:
        o = shape(lib.rrect(-80, -100, 80, 100, 12), "#fffdf6", symbol(kind, 0, 0, 1.0, seed + 5), w=4, seed=seed)
    return tf(o, x, y, k, rot)


def classroom(t):
    """Аудитория: стена, большая зелёная доска с карточками, окно, пол."""
    o = [PL.wall("#e6dccb", "#b48a5e", seed=500)]
    o.append(PL.sky_window(-180, 900, 300, 420, "day", t, 1.0, "#8a6fb5", seed=5))
    o.append(shape(lib.rrect(120, 360, 1080, 900, 14), "#2f5d4a", blob(lib.rect_pts(120, 860, 1080, 900), "#24483a", .8), w=7, seed=501))
    o.append(shape(lib.rect_pts(110, 900, 1090, 930), "#9b6c42", "", w=5, seed=502))
    o.append(PR.houseplant(1300, FLR, .8, t=t, seed=4))
    return o


def student(x, t, expr="focus", k=.62, flip=False, hip=None, arms=None, kind="student", seed_dx=0):
    hip = hip if hip is not None else FLR - 250
    kw = {"arms": arms} if arms else {}
    return people.townsman82(kind, x, hip, k, "sit_desk", t=t, expr=expr, feet="sit", flip=flip, **kw)


def school_desk(x, y, w=300, seed=0):
    o = shape(lib.rect_pts(x - w / 2, y, x + w / 2, y + 26), "#b98a5a", "", w=4, seed=seed)
    o += shape(lib.rect_pts(x - w / 2 + 20, y + 26, x + w / 2 - 20, y + 220), "#a07248", "", w=4, seed=seed + 1)
    return o


def frame_s09(t):
    """«В Сент-Луисе студенты учили слова на суахили»: аудитория, карточки-символы влетают на доску; за партами
    студенты; кот-профессор в очках указкой стучит по карточке."""
    a, b = T0("s09"), T1("s09")
    o = classroom(t)
    for j, kind in enumerate(SYM):
        t0 = a + .05 + .12 * j
        u = ease_out(ramp(t, t0, .35))
        if u <= 0:
            continue
        cx, cy = 260 + 200 * j, 620
        o.append(word_card(cx + (1 - u) * 700, cy - (1 - u) * 150, 1.0 * (1 + .25 * bump(t, W(45) + .08 * j, .03, .2)), kind,
                           rot=(1 - u) * 40, seed=520 + 10 * j))
    for j, (sx, ex_) in enumerate(((330, "focus"), (720, "calm"))):
        o.append(school_desk(sx + 110, 1250, 300, seed=530 + j))
        fg = student(sx, t, ex_, k=.62, flip=False, hip=1270)
        o.append(fg["svg"])
    tap = bump(t, W(45), .04, .25)
    o.append(prof_cat(1010, FLR, .85, t, dict(look=(-.7, -.3), perk=1.0, smile=.5, paw=.8, paw_dx=-.6,
                                                tail=14 * math.sin(t * 4)), board=False))
    o.append(line([(990, FLR - 300), (860 - 40 * tap, 760 + 30 * tap)], 7, "#6e4a2c", taper=0, wmin=1, seed=540))
    layout.prop("доска с карточками", (140, 470, 1060, 780))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620, 1020, .98 + .05 * u, 0, t=t)


def bulb(x, y, k, t, t0, on=1.0, seed=0):
    s = popu(t, t0, .25)
    if s <= 0:
        return ""
    return PR.idea_bulb(x, y, k * s, on=on, t=t, seed=seed)


def frame_s10(t):
    """«одни перечитывали, другие проверяли себя»: две группы за партами: слева читают раскрытые книги, справа
    карточки рубашкой вверх — студенты вспоминают, лампочка."""
    a, b = T0("s10"), T1("s10")
    o = classroom(t)
    for j, kind in enumerate(SYM):
        o.append(word_card(260 + 200 * j, 620, 1.0, kind, seed=520 + 10 * j))
    o.append(line([(540, 980), (540, FLR)], 8, "#9b6c42", taper=0, wmin=1, seed=550))
    L = ramp(t, W(49) - .1, .3)
    R = ramp(t, W(50) - .1, .3)
    for j, sx in enumerate((110, 340)):
        o.append(school_desk(sx + 100, 1250, 240, seed=560 + j))
        fg = student(sx, t, "calm" if j else "focus", k=.52, hip=1290)
        o.append(fg["svg"])
        hx, hy = fg["head"]
        o.append(spread(sx + 110, 1250, .55, 0.0, seed=570 + j, flipping=(t * 1.6 + .4 * j) % 1 if L > 0 else 0))
        if L > 0:
            o.append(fx.zzz(hx + 30, hy - 120, t, W(49) + .2 * j, dur=0.0, k=.6))
    for j, sx in enumerate((640, 870)):
        o.append(school_desk(sx + 100, 1250, 240, seed=580 + j))
        fg = student(sx, t, "wow" if t > W(51) else "focus", k=.52, hip=1290)
        o.append(fg["svg"])
        hx, hy = fg["head"]
        for q in range(2):
            o.append(word_card(sx + 70 + 70 * q, 1236 - 40 * R * bump(t, W(51) + .15 * q, .04, .3), .45, SYM[q], back=True, rot=-8 + 16 * q,
                               seed=590 + 10 * j + q))
        o.append(bulb(hx + 10, hy - 170, .9, t, W(51) + .12 * j, seed=600 + j))
    o.append(PR.glow(270, 1150, 320, .3 * L, "#fff6c8"))
    o.append(PR.glow(810, 1150, 320, .3 * R, "#d8f5ff"))
    layout.prop("две группы", (120, 960, 1080, 1480))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1080, 1.02 + .05 * u, 0, t=t)


# ───────────── через неделю: календарь ─────────────
def tear_sheet(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(lib.rrect(-200, -150, 200, 230, 8), "#fffdf6", "", w=4, seed=6000 + seed % 7)
    for j in range(3):
        o += line([(-140, -60 + 90 * j), (140, -60 + 90 * j)], 5, "#d8cfbd", taper=0, wmin=1, seed=6010 + j)
    o += shape(ellipse_pts(0, 40, 70, 70, 16), "#f4e9d0", "", w=3, seed=6020 + seed % 5)
    return tf(o, x, y, k, rot)


def tear_calendar(x, y, t, times, k=1.0):
    n_off = sum(1 for q in times if t >= q)
    left = max(0.0, 1.0 - n_off / max(1, len(times)) * .7)
    o = [shape(lib.rrect(-230, -290, 230, 260, 14), "#c9b28a", "", w=4, seed=6100)]
    o.append(shape(lib.rrect(-230, -290, 230, -180, 14), "#d8453a", "", w=4, seed=6101))
    for j in (-90, 90):
        o.append(shape(ellipse_pts(j, -290, 12, 18, 10), "#9aa0aa", "", w=3, seed=6102 + (j > 0)))
    for j in range(int(2 + 4 * left)):
        o.append(blob(lib.rect_pts(-196, 222 + 5 * j, 196, 227 + 5 * j), "#e6dcc6"))
    o.append(tear_sheet(0, -10, seed=n_off))
    for j, q in enumerate(times):
        u = (t - q) / .5
        if 0 <= u < 1:
            fx_ = (160 + 90 * (j % 3)) * u * (1 if j % 2 else -1)
            fy = -10 - 260 * u + 900 * u * u
            o.append(f'<g opacity="{1 - u:.3f}">{tear_sheet(fx_, fy, 1 - .3 * u, (40 if j % 2 else -40) * u, seed=j)}</g>')
    return tf("".join(o), x, y, k)


def frame_s11(t):
    """«Через неделю»: вставка — отрывной календарь крупно, листки слетают один за другим; кот-профессор смотрит."""
    a, b = T0("s11"), T1("s11")
    o = [PL.wall("#e6dccb", "#b48a5e", seed=510), PR.glow(540, 900, 700, .3, "#ffffff")]
    times = [a + (b - a - .15) * j / 6 for j in range(7)]
    o.append(tear_calendar(560, 900, t, times, 1.35))
    o.append(prof_cat(930, 1520, .7, t, dict(look=(-.6, -.8), perk=1.0, smile=.2, tail=12 * math.sin(t * 4)), board=False))
    layout.prop("календарь", (560 - 310, 900 - 390, 560 + 310, 900 + 350))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 580, 1000, 1.0 + .06 * u, 0, t=t)


# ───────────── результат: у проверявших больше ─────────────
def frame_s12(t):
    """«те, кто проверял себя, помнили гораздо больше»: у группы проверки над головами вспыхивают лампочки и звёзды,
    у перечитывавших — одна тусклая; кот-профессор ставит галочки."""
    a, b = T0("s12"), T1("s12")
    o = classroom(t)
    for j, kind in enumerate(SYM):
        o.append(word_card(260 + 200 * j, 620, 1.0, kind, seed=520 + 10 * j))
    o.append(line([(540, 980), (540, FLR)], 8, "#9b6c42", taper=0, wmin=1, seed=550))
    heads = []
    for j, sx in enumerate((110, 340)):
        o.append(school_desk(sx + 100, 1250, 240, seed=560 + j))
        fg = student(sx, t, "calm", k=.52, hip=1290)
        o.append(fg["svg"])
        o.append(spread(sx + 110, 1250, .55, 0.0, seed=570 + j))
        heads.append(fg["head"])
    hx, hy = heads[0]
    o.append(bulb((heads[0][0] + heads[1][0]) / 2, hy - 210, .8, t, a + .1, on=.25, seed=610))
    for j, sx in enumerate((640, 870)):
        o.append(school_desk(sx + 100, 1250, 240, seed=580 + j))
        fg = student(sx, t, "proud" if t > W(59) else "smile", k=.52, hip=1290)
        o.append(fg["svg"])
        hx, hy = fg["head"]
        for q in range(2):
            o.append(word_card(sx + 70 + 70 * q, 1236, .45, SYM[q + 2 * j], rot=-8 + 16 * q, seed=620 + 10 * j + q))
        for q in range(3):
            bx_ = hx - 90 + 90 * q
            o.append(bulb(bx_, hy - 190 - 50 * (q == 1), .7, t, W(59) + .12 * q + .1 * j, seed=630 + 10 * j + q))
        for q in range(3):
            st0 = W(60) + .1 * q + .15 * j
            s = popu(t, st0, .25)
            if s > 0:
                o.append(PR.star4(hx - 120 + 120 * q, hy - 330 + 20 * (q % 2), 30 * s, 1.0))
    o.append(fx.sparks(800, 820, t, W(61), dur=.9, k=1.3, seed=8))
    o.append(prof_cat(980, FLR + 40, .6, t, dict(look=(-.6, -.4), perk=1.0, smile=.8, tail=14 * math.sin(t * 4)),
                      write=1.0, ticks=ramp(t, W(59), 1.0)))
    layout.prop("группы и лампочки", (120, 760, 1080, 1480))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 1060, 1.04 + .05 * u, 0, t=t)


# ───────────── решение: кухня днём ─────────────
def kitchen(t):
    P = PL.kitchen(t, tod="day", v=2)
    return P, P["a"], [P["svg"]]


K_HIP = (330.0, 1220.0)


def kitchen_dima(t, expr, n=None, f=None, k=.86, head_add=0.0, lean=0.0):
    x, hip = K_HIP
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(x, hip, k)["feet"],
                                                 head_add=head_add, lean_add=lean, arms=arms), n=n, f=f)


def frame_s13(t):
    """«Поэтому теперь после главы»: кухня днём; Дима за столом читает раскрытую книгу, на «Поэтому» лампочка-идея,
    на «главы» дочитал страницу; кот на столе ждёт."""
    a, b = T0("s13"), T1("s13")
    P, A, o = kitchen(t)
    tx, ty = A["table"]
    bx, by = tx - 70, ty - 4
    fl = ramp(t, W(65) - .1, .35)
    o.append(spread(bx, by, .62, 0.0, seed=41, flipping=fl if fl < 1 else 0))
    f = kitchen_dima(t, "focus" if t < W(62) + .2 else "resolve", n=(bx + 120, by - 40), f=(bx - 120, by - 40), lean=.08)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.idea(hx + 10, hy - 230, t, W(62), dur=1.6, k=1.0))
    o.append(cat(820, ty, .58, t, dict(look=(-.7, -.2), perk=1.0, smile=.6, tail=14 * math.sin(t * 4))))
    layout.prop("Дима с книгой", camera.union([hero_box(), (bx - 160, by - 200, bx + 160, by)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 590, 1000, 1.06 + .05 * u, 0, t=t)


def frame_s14(t):
    """«Дима закрывает книгу»: вставка — руки захлопывают книгу на столе, хлоп, пыль; лапа кота у края."""
    a, b = T0("s14"), T1("s14")
    o = [rect(-1400, -1400, 2600, 2900, "#f3e6cf"), PR.glow(540, 1000, 700, .35, "#fff6dc")]
    o.append(shape(lib.rect_pts(-300, 1200, 1400, 2400), "#c9a47a", "", w=5, seed=70))
    u = ease_io(ramp(t, a - .25, W(67) - a + .25))
    bx, by = 430, 1260
    k = 1.9
    o.append(spread(bx, by, k, u, seed=71))
    right = bx + k * (230 * math.cos(math.pi * u) + 115 * u)
    o.append(people.hand_svg("dima", (right + 40, by - 260 - 120 * math.sin(math.pi * u)), (-.85, .4), k=2.4,
                             curl=(.1, .1, .1, .15), spread=.1, thumb=.3, seed=85))
    if t >= W(67):
        q = clamp((t - W(67)) / .6)
        o.append(f'<g opacity="{1 - q:.3f}">{PR.puff_cloud(bx - 260 - 120 * q, by - 80, .9 + .5 * q, 1.0, seed=72)}'
                 f'{PR.puff_cloud(bx + 330 + 120 * q, by - 60, .8 + .5 * q, 1.0, seed=73)}</g>')
    o.append(fx.sparks(bx + 100, by - 420, t, W(67), dur=.8, k=1.2, seed=9))
    layout.prop("книга", (bx - k * 250, by - k * 310, bx + k * 250, by + 30))
    dx, dy = fx.shake(t, W(67), 8)
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540 + dx, 1020 + dy, 1.0 + .05 * uu, 0, bg="#f3e6cf", t=t)


def talk_icons(t, t0, x, y, k=1.0):
    """Мысли из рассказа — картинками (звезда, лампочка, сердце) поднимаются от руки."""
    o = ""
    for j in range(3):
        tj = t0 + .35 * j
        if t < tj:
            continue
        u = ((t - tj) % 1.05) / 1.05
        px, py = x + 70 * j - 60 + 30 * math.sin(t * 3 + j), y - 260 * u
        op = math.sin(math.pi * u)
        if j == 0:
            ic = PR.star4(px, py, 26 * k, 1.0)
        elif j == 1:
            ic = PR.idea_bulb(px, py, .45 * k, on=1.0, t=t, seed=700, rays=False)
        else:
            ic = fx.heart(px, py, t, -10, dur=0.0, k=.6 * k) if False else PR.star4(px, py, 18 * k, 1.0)
        o += f'<g opacity="{op:.3f}">{ic}</g>'
    return o


def frame_s15(t):
    """«и пересказывает её коту»: кухня; книга закрыта под ладонью, Дима рассказывает и жестикулирует, мысли-картинки
    поднимаются; кот в очках на столе слушает, уши торчком."""
    a, b = T0("s15"), T1("s15")
    P, A, o = kitchen(t)
    tx, ty = A["table"]
    bx, by = tx - 90, ty - 6
    o.append(tome(bx, by - 30, .5, rot=-88, seed=42, marks=3))
    g = math.sin(t * 7)
    pr = probe(lambda: kitchen_dima(t, "calm82"))
    hx, hy = pr["head"]
    f = kitchen_dima(t, "laugh82" if t > W(72) else "calm82", n=(hx + 230 + 40 * g, hy + 120 - 50 * g), f=(bx - 40, by - 40),
                     head_add=.04, lean=.04)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(talk_icons(t, W(70), hx + 220, hy - 40, 1.0))
    o.append(prof_cat(800, ty, .62, t, dict(look=(-.8, -.1), perk=1.0, smile=.5, tilt=nod(t, W(72)), tail=16 * math.sin(t * 4)),
                      board=False))
    layout.prop("Дима и кот", camera.union([hero_box(), (650, ty - 260, 960, ty)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 590, 990, 1.08 + .05 * u, 0, t=t)


def frame_s16(t):
    """«Что забыл, подглядывает»: крупно — Дима приоткрывает книгу у подбородка и одним глазом подглядывает внутрь,
    из щели свет."""
    a, b = T0("s16"), T1("s16")
    P, A, o = kitchen(t)
    x, hip = K_HIP
    tx, ty = A["table"]
    pr = probe(lambda: kitchen_dima(t, "calm82"))
    hx, hy = pr["head"]
    peek = ease_out(ramp(t, W(75) - .15, .3))
    bx, by = hx + 200, hy + 300
    f = kitchen_dima(t, "side_eye" if t > W(75) - .1 else "puzzled82", n=(bx + 120, by - 20), f=(bx - 110, by - 20),
                     head_add=.08 * peek, lean=.06 * peek)
    o.append(f["svg"])
    o.append(spread(bx, by + 60, .75, 1.0 - .35 * peek, rot=-10, seed=43))
    if peek > 0:
        o.append(PR.glow(bx, by - 30, 160, .7 * peek, "#fff3b0"))
    o.append(fx.question(f["head"][0] + 160, f["head"][1] - 200, t, a + .05, dur=.9, k=.8))
    o.append(prof_cat(880, ty, .6, t, dict(look=(-.8, -.3), perk=.8, squint=.3 * peek, smile=.4, tail=12 * math.sin(t * 4)), board=False))
    layout.prop("Дима с книгой", camera.union([hero_box(), (bx - 190, by - 160, bx + 190, by + 80)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), (hx + bx) / 2 + 60, hy + 230, 1.55 + .06 * u, 0, t=t)


def frame_s17(t):
    """«а кот слушает, как профессор»: кот в очках на столе кивает и ставит галочки на планшете; Дима рассказывает,
    радуется."""
    a, b = T0("s17"), T1("s17")
    P, A, o = kitchen(t)
    tx, ty = A["table"]
    o.append(tome(tx - 90, ty - 30, .5, rot=-88, seed=42, marks=3))
    g = math.sin(t * 6)
    pr = probe(lambda: kitchen_dima(t, "calm82"))
    hx, hy = pr["head"]
    f = kitchen_dima(t, "laugh82", n=(hx + 220 + 40 * g, hy + 140 - 40 * g), f=(tx - 130, ty - 40), head_add=.03)
    o.append(f["svg"])
    o.append(prof_cat(790, ty, .72, t, dict(look=(-.7, .1), perk=1.0, smile=.7, tilt=nod(t, W(78), 7.0, 8.0), tail=18 * math.sin(t * 4)),
                      write=1.0, ticks=ramp(t, W(78), .9)))
    o.append(fx.sparks(790, ty - 330, t, W(80), dur=.8, k=1.0, seed=11))
    layout.prop("кот-профессор и Дима", camera.union([hero_box(), (650, ty - 300, 1000, ty)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 980, 1.08 + .05 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def bench(x, y, k=1.0, seed=0):
    o = shape(lib.rect_pts(x - 330 * k, y - 210 * k, x + 330 * k, y - 180 * k), "#9b6c42", "", w=4, seed=seed)
    o += shape(lib.rect_pts(x - 330 * k, y - 330 * k, x + 330 * k, y - 300 * k), "#9b6c42", "", w=4, seed=seed + 1)
    o += shape(lib.rect_pts(x - 330 * k, y - 270 * k, x + 330 * k, y - 240 * k), "#9b6c42", "", w=4, seed=seed + 2)
    for s in (-1, 1):
        o += shape(lib.rect_pts(x + s * 290 * k - 14, y - 180 * k, x + s * 290 * k + 14, y), "#4a4f5c", "", w=4, seed=seed + 3 + (s > 0))
    return o


def frame_s19(t):
    """«если ты тоже читаешь и тут же всё забываешь»: парк, Дима на скамейке бодро пересказывает подруге главу, она
    слушает с интересом; книга закрыта рядом; кот на скамейке машет лапой; «СТАРТ» в углу."""
    a, b = T0("s19"), T1("s19")
    P, o = street_bg(t, "day")
    by_ = STREET_FL
    o.append(bench(560, by_, 1.0, seed=80))
    seat = by_ - 200
    g = math.sin(t * 7)
    dx_, fk = 230, .74
    pr = probe(lambda: people.dima82(dx_, seat - 10, fk, "laugh82", "sit_desk", t=t, feet=people.sit_kw(dx_, seat - 10, fk)["feet"]))
    hx, hy = pr["head"]
    f = pose.reach(lambda arms: people.dima82(dx_, seat - 10, fk, "laugh82", "sit_desk", t=t, feet=people.sit_kw(dx_, seat - 10, fk)["feet"],
                                              arms=arms, head_add=.03),
                   n=(hx + 190 + 40 * g, hy + 210 - 50 * g))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(talk_icons(t, a + .1, hx + 200, hy - 30, 1.0))
    lean = ease_out(ramp(t, W(86), .4))
    fr = people.townsman82("student", 930, seat - 10, fk, "sit_desk", t=t, expr="wow" if t > W(86) else "smile", feet="sit", flip=True,
                           lean_add=.12 * lean)
    o.append(fr["svg"])
    o.append(tome(600, seat - 70, .42, rot=-86, seed=44, marks=3))
    wave = ease_out(ramp(t, W(90) - .2, .3))
    o.append(cat(170, seat + 20, .55, t, dict(look=(.6, -.2), perk=1.0, smile=1.0, paw=.8 * wave, tail=16 * math.sin(t * 5))))
    o.append(fx.heart(fr["head"][0], fr["head"][1] - 200, t, W(91) - .1, dur=1.2, k=.8))
    layout.prop("Дима и подруга на скамейке", camera.union([hero_box(), (800, seat - 470, 1060, seat + 200)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 590, 1000, 1.05 + .04 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
