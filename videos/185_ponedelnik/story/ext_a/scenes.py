"""Рилс 185 «НОВАЯ ЖИЗНЬ УЖЕ СЕДЬМАЯ» — сцены (студия, формат 4, вид Н). Дима и кот; календарь, «новая жизнь с понедельника»."""
import math

from h4 import *  # noqa: F401,F403
from h4 import CT, PR, lib, people  # noqa: F401
from engine import camera, fx, layout, pose  # noqa: F401
import places as PL
import alarm as AL

HIT = stress(0, .3)
FL = PL.FLOOR
CX, CY, CWD, CHT = 610, 930, 460, 520        # календарь на стене прихожей: центр, ширина, высота
DX = 230                                      # где стоит Дима у календаря (лицом вправо)


def hip_of(k):
    return FL - (people.LEG_LEN - 12) * k - 6


def headband(hx, hy, k, slip=0.0):
    """Спортивная повязка на лбу (slip — сползла на глаз)."""
    r = 112 * k / .78
    y = -r * .62 + slip * r * .5
    return tf(line([(-r * .95, y + 10 + slip * 30), (0, y - 12), (r * .95, y + 10 - slip * 20)], 26 * k / .78, "#e2453a", taper=0, wmin=1, seed=9100)
              + line([(r * .9, y + 6), (r * 1.25, y + 40 + 10 * math.sin(slip * 3))], 12 * k / .78, "#e2453a", taper=.4, seed=9101), hx, hy, 1.0, 0)


def calendar(x, y, w, h, t, circle=0.0, crosses=0, paws=0, paw_new=None, sticker=0.0, flip=0.0, blank=False, seed=0):
    """Настенный календарь 7×5 без цифр. circle — красный круг на понедельнике (первая колонка, ряд 1) рисуется;
    crosses — красные крестики в первых клетках; paws — отпечатки лап; paw_new — время нового отпечатка; sticker — жёлтый
    стикер в середине недели (среда, ряд 2); flip 0…1 — лист перелистывается вверх (снизу виден чистый)."""
    o = []
    cw, ch = w / 7, (h - 90) / 5
    x0, y0 = x - w / 2, y - h / 2

    def sheet(cr, pw, circ, stk, fresh):
        g = [shape(lib.rect_pts(x0, y0, x0 + w, y0 + h), "#fbf6e6", "", w=5, seed=seed + 1)]
        g.append(shape(lib.rect_pts(x0, y0, x0 + w, y0 + 90), "#e2453a", "", w=4, seed=seed + 2))
        for i in range(1, 7):
            g.append(line([(x0 + cw * i, y0 + 90), (x0 + cw * i, y0 + h)], 2, "#c9c4b8", taper=0, wmin=1, seed=seed + 3 + i))
        for j in range(1, 5):
            g.append(line([(x0, y0 + 90 + ch * j), (x0 + w, y0 + 90 + ch * j)], 2, "#c9c4b8", taper=0, wmin=1, seed=seed + 12 + j))
        if fresh:
            return "".join(g)
        cells = [(c, r) for r in range(5) for c in range(7)]
        for q in range(cr):
            c, r = cells[q]
            cx, cy = x0 + cw * (c + .5), y0 + 90 + ch * (r + .5)
            g.append(line([(cx - 22, cy - 22), (cx + 22, cy + 22)], 7, "#d23a2f", seed=seed + 30 + q))
            g.append(line([(cx + 22, cy - 22), (cx - 22, cy + 22)], 7, "#d23a2f", seed=seed + 60 + q))
        for q in range(int(pw)):
            c, r = cells[q]
            cx, cy = x0 + cw * (c + .5), y0 + 90 + ch * (r + .5)
            kk = 1.0
            if paw_new is not None and q == int(pw) - 1:
                kk = 1 + .5 * bump(t, paw_new, .04, .2)
            g.append(tf(paw_print(), cx, cy, .55 * kk, 10 * math.sin(q * 3)))
        if circ > 0:
            cx, cy = x0 + cw * .5, y0 + 90 + ch * 1.5
            pts = [(cx + 34 * math.cos(a), cy + 30 * math.sin(a)) for a in [i * 2 * math.pi / 24 * circ - 1.2 for i in range(25)]]
            g.append(line(pts, 7, "#d23a2f", taper=0, wmin=1, seed=seed + 90))
        if stk > 0:
            cx, cy = x0 + cw * 2.5, y0 + 90 + ch * 2.5
            g.append(fx.spring_in(PR.sticky(0, 0, .55, rot=-8, col="yellow", seed=3), cx, cy, t, stk))
        return "".join(g)

    if flip > 0:
        o.append(sheet(0, 0, 0, 0, True))
        sy = math.cos(math.pi * clamp(flip) * .5)
        if sy > .03:
            o.append(f'<g transform="translate(0 {y0:.1f}) scale(1 {sy:.3f}) translate(0 {-y0:.1f})">{sheet(crosses, 0, circle, 0, False)}</g>')
    else:
        o.append(sheet(crosses, paws, circle, sticker, blank))
    for c in (-.3, .3):
        o.append(shape(ellipse_pts(x + c * w, y0, 12, 22, 8), "#9aa0aa", "", w=3, seed=seed + 95))
    return "".join(o)


def paw_print(col="#2a2d36"):
    o = blob(ellipse_pts(0, 14, 26, 22, 14), col)
    for a, d in ((-50, 34), (-17, 40), (17, 40), (50, 34)):
        o += blob(ellipse_pts(d * math.sin(math.radians(a)) * 1.1, -d * math.cos(math.radians(a)) + 4, 9, 11, 10), col)
    return o


def crumpled(x, y, k, seed=0):
    return PR.paper_ball(x, y, k, rot=seed * 40, seed=seed)


def leaf(x, y, k, rot, seed=0):
    """Сорванный лист календаря (красная шапка, сетка)."""
    g = (shape(lib.rect_pts(-80, -90, 80, 90), "#fbf6e6", shape(lib.rect_pts(-80, -90, 80, -60), "#e2453a", "", w=2, seed=seed + 1)
               + "".join(line([(-80 + 160 * i / 7, -60), (-80 + 160 * i / 7, 90)], 1.5, "#c9c4b8", taper=0, wmin=1, seed=seed + 2 + i) for i in range(1, 7)),
               w=4, seed=seed))
    return tf(g, x, y, k, rot)


def dumbbell(x, y, k=1.0, rot=0.0, seed=0):
    g = (shape(lib.rect_pts(-60, -9, 60, 9), "#9aa0aa", "", w=3, seed=seed)
         + shape(lib.rrect(-90, -36, -56, 36, 8), "#2a2d36", "", w=3, seed=seed + 1)
         + shape(lib.rrect(56, -36, 90, 36, 8), "#2a2d36", "", w=3, seed=seed + 2))
    return tf(g, x, y, k, rot)


def en_book(x, y, k=1.0, rot=0.0, open_=False, seed=0):
    """Книга английского: синяя обложка с флажком-полосами (без букв); open_ — раскрыта к зрителю."""
    if open_:
        return PR.book_back(x, y, k, rot=rot, cover="#4f7bb0")
    g = shape(lib.rrect(-70, -90, 70, 90, 8), "#4f7bb0",
              shape(lib.rect_pts(-40, -50, 40, 0), "#ffffff", line([(-40, -25), (40, -25)], 8, "#e2453a", taper=0, wmin=1, seed=seed + 2)
                    + line([(0, -50), (0, 0)], 8, "#e2453a", taper=0, wmin=1, seed=seed + 3), w=2, seed=seed + 1), w=4, seed=seed)
    return tf(g, x, y, k, rot)


def room(t, tod="morning", v=1):
    P = PL.bedroom(t, tod=tod, v=v, stand=False, door=False)
    return P, [P["svg"]]


def croom(t, tod="morning"):
    """Прихожая (место кита) — стена с календарём."""
    P = PL.hall(t, tod=tod, v=1)
    return P, [P["svg"]]


def wall_cal(t, **kw):
    PL._dec("календарь", (CX - CWD / 2, CY - CHT / 2, CX + CWD / 2, CY + CHT / 2))
    return calendar(CX, CY, CWD, CHT, t, **kw)


# ═════════════ хук ═════════════
def hook_body(t):
    """Дима в повязке срывает лист календаря, лист летит; на полу гора смятых листов; кот на полу у горы."""
    P, o = croom(t, "morning")
    hit = HIT + .05
    torn = t > hit
    o.append(calendar(CX, CY, CWD, CHT, t, crosses=0 if torn else 5, circle=1.0 if torn else 0, seed=3))
    PL._dec("календарь", (CX - CWD / 2, CY - CHT / 2, CX + CWD / 2, CY + CHT / 2))
    for q in range(6):
        o.append(crumpled(60 + 70 * (q % 3) + 20 * (q // 3), FL - 30 - 50 * (q // 3), 1.3, seed=q + 1))
    k = .8
    tug = ease_out(ramp(t, hit - .25, .25))
    x = DX - 60 * (1 - ease_out(clamp((t + .4) / .7)))
    hand = (CX - CWD / 2 + 40 - 90 * ease_out(ramp(t, hit, .2)), CY - 120 + 60 * tug)
    f = pose.reach(lambda arms: stand(x, t, "rush82" if not torn else "laugh82", "d82_rest", k=k, fl=FL, arms=arms, flip=False, head_add=.05 * math.sin(t * 7)),
                   n=hand)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headband(hx, hy, k))
    if torn:
        s = t - hit
        o.append(leaf(hand[0] - 250 * s, hand[1] - 250 * s + 900 * s * s, .9, -200 * s, seed=40))
        o.append(PR.speed_arcs(hand[0] - 40, hand[1], 1.2, bump(t, hit, .04, .4), t, seed=4, n=3))
    else:
        o.append(leaf(hand[0] + 40, hand[1] + 10, .9, -6 * tug, seed=40))
    o.append(cat(930, FL, .55, t, dict(look=(-.8, -.5), perk=1.0, tail=22 * math.sin(t * 6), legs=bump(t, hit, .05, .3))))
    layout.prop("Дима и календарь", (x - 200, hy - 170, CX + CWD / 2, FL))
    return o


def frame_s01(t):
    """ХУК: Дима в повязке срывает лист календаря, лист летит; гора смятых листов на полу; кот подпрыгивает."""
    o = hook_body(t)
    dx, dy = shake(t, HIT + .05, 12)
    return hook_view("".join(o), t, HIT, 480, 900, 1.0, 0, dx=dx, dy=dy)


def frame_s02(t):
    """«начинает новую жизнь с понедельника»: Дима подпрыгивает с кулаком вверх, понедельник обведён, искры."""
    a, b = T0("s02"), T1("s02")
    P, o = croom(t, "morning")
    o.append(wall_cal(t, circle=ease_io(ramp(t, a, .4)), seed=3))
    k = .8
    j = math.sin(math.pi * clamp((t - W(6) + .25) / .5))
    f = people.dima82(DX, hip_of(k) - 120 * max(0, j), k, "laugh82", "x82_point", t=t, feet="stand", flip=False)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headband(hx, hy, k))
    o.append(fx.sparks(hx, hy - 200, t, W(6)))
    o.append(PR.sparkles(CX, CY, 1.6, bump(t, W(8), .05, .5), t, seed=9, n=5, r=260))
    o.append(cat(930, FL, .55, t, dict(look=(-.8, -.4), smile=.8, tail=18 * math.sin(t * 5))))
    layout.prop("Дима и календарь", (DX - 200, hy - 160, CX + CWD / 2, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 480, 950, .95 + .04 * u, 0, t=t)


def frame_s03(t):
    """«а к среде она снова старая»: Дима лежит на кровати с телефоном, повязка сползла; гантель под кроватью в паутине."""
    a, b = T0("s03"), T1("s03")
    P, o = room(t, "evening", 1)
    o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .18))
    bx, mat = P["a"]["bed"][0], P["a"]["mattress"]
    o.append(dumbbell(bx - 80, FL - 40, 1.0, seed=5))
    o.append(PR.cobweb(bx - 20, FL - 70, .8, tremble=.3, t=t, ang=-60, span=80, L=120, seed=6))
    f = people.dima_bed(bx + 60, mat + 10, .62, "sleepy" if t < W(13) else "upset", 0, .2, t=t, cover="none" if False else "chest")
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headband(hx, hy, .62, slip=ease_out(ramp(t, W(13), .3))))
    o.append(mini_phone(hx + 120, hy - 20, .7, rot=-20, screen="#8fb7ff"))
    o.append(PR.glow(hx + 120, hy - 20, 160, .5, "#bcd2ff"))
    o.append(cat(bx + 560, FL, .5, t, dict(look=(-.9, -.3), tilt=10, tail=10 * math.sin(t * 3))))
    o.append(fx.zzz(hx + 40, hy - 140, t, W(13) - .1))
    layout.prop("Дима на кровати", (bx - 420, hy - 140, bx + 560, FL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(13), 6)
    return view("".join(o), bx + 40 + dx, 1180 + dy, 1.2 + .06 * u, 0, t=t)


def frame_s04(t):
    """«Спорт, английский, подъём в шесть, и всё сразу»: Дима ловит гантель, книгу, будильник — и всё рушится на него."""
    a, b = T0("s04"), T1("s04")
    P, o = room(t, "morning", 3)
    k = .8
    fall = ease_in(ramp(t, W(22), .3)) if "ease_in" in globals() else ramp(t, W(22), .3) ** 2
    f = stand(460, t, "panic82" if t > W(21) else "strain", "d82_hold", k=k, fl=FL, head_add=.06 * math.sin(t * 8), lean_add=.1 * fall)
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headband(hx, hy, k))
    mx, my = f["hold"]
    stack = [(W(15), lambda x, y, r: dumbbell(x, y, 1.1, r, seed=11)), (W(16), lambda x, y, r: en_book(x, y, 1.0, r, seed=12)),
             (W(17), lambda x, y, r: AL.alarm(x, y, 70, hh=6, mm=0, ring=.6, t=t, rot=r, uid="a4"))]
    for q, (tq, fn) in enumerate(stack):
        if t < tq - .2:
            continue
        u = ease_out(ramp(t, tq - .2, .2))
        y_top = my - 60 - 110 * q
        x = mx + 20 + 8 * math.sin(t * 9 + q) + (1 - u) * 400
        y = y_top - (1 - u) * 300
        if fall > 0:
            x += (q - 1) * 160 * fall
            y += (FL - 60 - y_top) * fall
        o.append(fn(x, y, 10 * math.sin(t * 7 + q) + 90 * fall * (q - 1)))
    if fall > 0:
        o.append(PR.dust_puff(mx, FL - 20, 1.2, ramp(t, W(22) + .2, .5), seed=3))
    o.append(cat(860, FL, .55, t, dict(look=(-.8, -.5), perk=1.0, tail=20 * math.sin(t * 5))))
    layout.prop("Дима с вещами", (300, hy - 400, 760, FL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(22) + .2, 12)
    return view("".join(o), 560 + dx, 1020 + dy, 1.0 + .05 * u, 0, t=t)


def pile(cx, t):
    """Куча вещей на полу: гантель, книга, будильник, листы."""
    return (en_book(cx - 120, FL - 60, 1.1, 80, seed=21) + dumbbell(cx + 120, FL - 40, 1.2, 10, seed=22)
            + AL.alarm(cx + 10, FL - 150, 70, hh=6, mm=0, rot=-30, uid="a5") + crumpled(cx - 220, FL - 30, 1.2, seed=3)
            + crumpled(cx + 240, FL - 30, 1.2, seed=4))


def frame_s05(t):
    """«Знаешь, почему нас так тянет…»: Дима сидит на полу у кучи, чешет затылок; кот на куче наклоняет голову, «?»."""
    a, b = T0("s05"), T1("s05")
    P, o = room(t, "morning", 3)
    k = .72
    hip = FL - 120
    f = people.dima82(340, hip, k, "puzzled82", "sit_desk", t=t, feet=people.sit_kw(340, hip, k)["feet"])
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headband(hx, hy, k, slip=.4))
    o.append(pile(830, t))
    o.append(cat(840, FL - 200, .6, t, dict(look=(-.8, -.2), tilt=16, perk=1.0, smile=.6, tail=14 * math.sin(t * 3))))
    o.append(fx.question(840, FL - 520, t, a + .05, dur=1.5))
    layout.prop("кот на куче", (580, FL - 460, 1080, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620, 1160, 1.2 + .05 * u, 0, t=t)


def frame_s06(t):
    """«начинать именно с понедельника»: Дима маркером обводит понедельник на календаре, кот смотрит снизу."""
    a, b = T0("s06"), T1("s06")
    P, o = croom(t, "morning")
    circ = ease_io(ramp(t, a + .2, W(31) - a))
    cw, ch = CWD / 7, (CHT - 90) / 5
    cx0, cy0 = CX - CWD / 2 + cw * .5, CY - CHT / 2 + 90 + ch * 1.5
    ang = circ * 2 * math.pi - 1.2
    tip = (cx0 + 34 * math.cos(ang), cy0 + 30 * math.sin(ang))
    o.append(wall_cal(t, circle=circ, seed=3))
    k = .8
    f = pose.reach(lambda arms: stand(DX, t, "focus", "d82_rest", k=k, fl=FL, arms=arms, flip=False), n=(tip[0] + 20, tip[1] + 10))
    o.append(f["svg"])
    o.append(PR.marker(tip[0] + 30, tip[1] + 30, .9, rot=-40) if hasattr(PR, "marker") else "")
    hx, hy = f["head"]
    o.append(headband(hx, hy, k))
    o.append(cat(930, FL, .55, t, dict(look=(-.9, -.7), perk=1.0, tail=10 * math.sin(t * 3))))
    layout.prop("календарь", (CX - CWD / 2, CY - CHT / 2, CX + CWD / 2, CY + CHT / 2))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(31), 6)
    return view("".join(o), 480 + dx, 1000 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s07(t):
    """«Новая дата»: лист с крестиками перелистывается вверх, под ним чистый; Дима ведёт лист рукой."""
    a, b = T0("s07"), T1("s07")
    P, o = croom(t, "morning")
    fl_ = ease_io(ramp(t, a + .1, .5))
    o.append(wall_cal(t, crosses=9, circle=1.0, flip=fl_, seed=3))
    k = .8
    f = pose.reach(lambda arms: stand(DX, t, "wow82", "d82_rest", k=k, fl=FL, arms=arms, flip=False),
                   n=(CX + 60, CY + CHT / 2 - (CHT * fl_) - 20))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(headband(hx, hy, k))
    o.append(PR.sparkles(CX, CY + 60, 1.4, bump(t, a + .6, .05, .5), t, seed=12, n=5, r=220))
    o.append(cat(930, FL, .55, t, dict(look=(-.9, -.6), smile=.8, tail=16 * math.sin(t * 4))))
    layout.prop("календарь", (CX - CWD / 2, CY - CHT / 2, CX + CWD / 2, CY + CHT / 2))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 480, 1000, 1.0 + .05 * u, 0, t=t)


def frame_s08(t):
    """«будто стирает прошлые провалы»: Дима огромным ластиком стирает красные крестики, кот сдувает крошки."""
    a, b = T0("s08"), T1("s08")
    P, o = croom(t, "morning")
    er = ease_io(ramp(t, a + .1, b - a - .3))
    left = int(round(9 * (1 - er)))
    o.append(wall_cal(t, crosses=left, seed=3))
    cw, ch = CWD / 7, (CHT - 90) / 5
    cells = [(c, r) for r in range(5) for c in range(7)]
    c, r = cells[max(0, min(8, 8 - left))]
    ex = CX - CWD / 2 + cw * (c + .5) + 20 * math.sin(t * 20)
    ey = CY - CHT / 2 + 90 + ch * (r + .5)
    k = .8
    f = pose.reach(lambda arms: stand(DX, t, "relief", "d82_rest", k=k, fl=FL, arms=arms, flip=False), n=(ex + 40, ey + 40))
    o.append(f["svg"])
    o.append(tf(shape(lib.rrect(-70, -36, 70, 36, 12), "#f4a6b4", shape(lib.rect_pts(-70, 6, 70, 36), "#4f7bb0", "", w=2, seed=3), w=4, seed=2),
                ex + 20, ey + 10, 1.0, -20))
    for q in range(5):
        s_ = ((t * 1.7 + q * .2) % 1)
        o.append(blob(ellipse_pts(ex + 20 + 40 * s_ * (q - 2), ey + 60 + 300 * s_ * s_, 6, 4, 6), "#f4a6b4", 1 - s_))
    hx, hy = f["head"]
    o.append(headband(hx, hy, k))
    o.append(cat(930, FL, .55, t, dict(look=(-.9, -.7), smile=1.0, tail=16 * math.sin(t * 4))))
    layout.prop("календарь", (CX - CWD / 2, CY - CHT / 2, CX + CWD / 2, CY + CHT / 2))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(35), 5)
    return view("".join(o), 480 + dx, 1000 + dy, 1.0 + .05 * u, 0, t=t)


def search_screen(t, t0):
    n = int(clamp((t - t0) / .6) * 6)
    dots = "".join(f'<rect x="{-150 + 22 * i}" y="-62" width="14" height="26" fill="#1d2448"/>' for i in range(n))
    return ('<rect x="-210" y="-140" width="420" height="280" fill="#ffffff"/>'
            '<rect x="-180" y="-80" width="360" height="60" rx="30" fill="#f1f1f1" stroke="#9aa0aa" stroke-width="4"/>'
            '<circle cx="150" cy="-52" r="14" fill="none" stroke="#4f7bb0" stroke-width="6"/><path d="M160 -42 l14 14" stroke="#4f7bb0" stroke-width="6"/>'
            + dots + '<rect x="-180" y="10" width="300" height="16" fill="#dfe6ee"/><rect x="-180" y="44" width="240" height="16" fill="#dfe6ee"/>'
            '<rect x="-180" y="78" width="280" height="16" fill="#dfe6ee"/>')


def frame_s09(t):
    """«В Америке заметили»: Дима за столом с ноутбуком, строка поиска; кот в очках сидит на столе."""
    a, b = T0("s09"), T1("s09")
    P = PL.study(t, tod="day", v=0, laptop=False)
    o = [P["svg"]]
    dx_, ty = P["a"]["desk"][0], P["a"]["desk_top"]
    hx_, hy_ = P["a"]["hip"]
    k = .7
    lx, ly = dx_ + 20, ty - 10
    f = pose.reach(lambda arms: people.dima82(hx_, hy_, k, "focus", "sit_desk", t=t, feet=people.sit_kw(hx_, hy_, k)["feet"], arms=arms),
                   n=(lx - 60, ly - 20), f=(lx + 20, ly - 24))
    o.append(f["svg"])
    o.append(PR.laptop(lx, ly, .75, open_=1.0, screen="dark", t=t, seed=2))
    o.append(tf(search_screen(t, W(40) - .2), lx, ly - 245 * .75 / .62 * .62, .75))
    st = dict(look=(-.6, .2), smile=.7, tail=14 * math.sin(t * 3))
    o.append(cat(dx_ + 250, ty - 20, .45, t, st))
    for sx in (-1, 1):
        o.append(shape(ellipse_pts(dx_ + 250 + sx * 17 * .45 / .45 * .45 * 2, ty - 20 - 145, 16, 12, 10), "none", "", w=3, seed=70 + sx))
    layout.prop("ноутбук", (lx - 200, ly - 260, lx + 200, ly + 20))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), dx_ - 60, 1100, 1.3 + .05 * u, 0, t=t)


def graph(x, y, w, h, t, peaks, seed=0):
    """График на стене: оси и линия; peaks — [(доля x, высота 0…1, время)] пики встают на своё время."""
    o = [shape(lib.rect_pts(x - w / 2, y - h / 2, x + w / 2, y + h / 2), "#ffffff", "", w=5, seed=seed)]
    o.append(line([(x - w / 2 + 40, y - h / 2 + 30), (x - w / 2 + 40, y + h / 2 - 40), (x + w / 2 - 30, y + h / 2 - 40)], 5, "#1d2448", seed=seed + 1))
    base = y + h / 2 - 90
    pts = []
    n = 40
    for i in range(n + 1):
        u = i / n
        yy = base - 20 * math.sin(u * 17 + seed)
        for px, hh, tq in peaks:
            g = ramp(t, tq - .1, .3)
            yy -= (h - 200) * hh * ease_out(g) * math.exp(-((u - px) / .035) ** 2)
        pts.append((x - w / 2 + 60 + (w - 110) * u, yy))
    o.append(line(pts, 8, "#e2453a", taper=0, wmin=1, seed=seed + 2))
    return "".join(o)


def frame_s10(t):
    """«поиск слова «диета» подскакивает»: на стене график, линия прыгает вверх; Дима показывает рукой; слово «ДИЕТА» над пиком."""
    a, b = T0("s10"), T1("s10")
    P = PL.study(t, tod="day", v=1, laptop=False)
    o = [P["svg"]]
    gx, gy, gw, gh = 420, 820, 640, 520
    o.append(graph(gx, gy, gw, gh, t, [(.2, .9, W(45))]))
    PL._dec("график", (gx - gw / 2, gy - gh / 2, gx + gw / 2, gy + gh / 2))
    o.append(word_print(t, W(44), gx - 110, gy - gh / 2 - 30, 80, "ДИЕТА"))
    k = .8
    f = pose.reach(lambda arms: stand(880, t, "wow82", "d82_rest", k=k, fl=FL, arms=arms, flip=True), n=(gx + gw / 2 - 20, gy - 40))
    o.append(f["svg"])
    o.append(cat(80, FL, .55, t, dict(look=(.8, -.7), perk=1.0, tail=16 * math.sin(t * 4))))
    layout.prop("график", (gx - gw / 2, gy - gh / 2, gx + gw / 2, gy + gh / 2), text_ok=True)
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(45), 7)
    return view("".join(o), 600 + dx, 1000 + dy, .92 + .04 * u, 0, t=t)


def frame_s11(t):
    """«в понедельник и в начале месяца»: на графике встают ещё пики; кот на стуле лапой тычет в пик, Дима кивает."""
    a, b = T0("s11"), T1("s11")
    P = PL.study(t, tod="day", v=1, laptop=False)
    o = [P["svg"]]
    gx, gy, gw, gh = 420, 820, 640, 520
    o.append(graph(gx, gy, gw, gh, t, [(.2, .9, a - 1), (.45, .8, W(47)), (.7, .85, W(50)), (.9, .75, W(51))]))
    PL._dec("график", (gx - gw / 2, gy - gh / 2, gx + gw / 2, gy + gh / 2))
    k = .8
    f = stand(880, t, "proud82", "x82_point", k=k, fl=FL, flip=True, head_add=.06 * math.sin(t * 6))
    o.append(f["svg"])
    tgt = (gx - gw / 2 + 60 + (gw - 110) * (.45 if t < W(50) else .7), gy - 60)
    st = dict(look=(.5, -.8), perk=1.0, smile=.8, tail=16 * math.sin(t * 4))
    st.update(pose.paw(600, FL - 300 * .9 + 40, .6, tgt))
    o.append(PR.stool(600, FL - 300 * .9, .9, seed=2))
    o.append(cat(600, FL - 300 * .9 + 40, .6, t, st))
    o.append(PR.sparkles(*tgt, 1.0, max(bump(t, W(47), .05, .4), bump(t, W(50), .05, .4)), t, seed=8, n=4, r=100))
    layout.prop("график", (gx - gw / 2, gy - gh / 2, gx + gw / 2, gy + gh / 2))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1000, .95 + .05 * u, 0, t=t)


def scroll(x, y_top, length, t, tear=0.0, seed=0):
    """Свиток плана: верх в руках (x, y_top), полотно вниз длиной length со строками и квадратиками; tear — разрыв посередине."""
    o = []
    w = 300
    segs = [(y_top, y_top + length)] if tear <= 0 else [(y_top, y_top + length * .45), (y_top + length * .55 + 200 * tear, y_top + length + 200 * tear)]
    for i, (a_, b_) in enumerate(segs):
        dxx = (i * 60 * tear)
        rows = "".join(shape(lib.rect_pts(x - w / 2 + 30 + dxx, yy, x - w / 2 + 60 + dxx, yy + 30), "#ffffff", "", w=2, seed=seed + 10 + q)
                       + line([(x - w / 2 + 80 + dxx, yy + 15), (x + w / 2 - 40 + dxx, yy + 15)], 5, "#9aa0aa", taper=0, wmin=1, seed=seed + 40 + q)
                       for q, yy in enumerate(range(int(a_ + 40), int(b_ - 40), 70)))
        o.append(shape([(x - w / 2 + dxx, a_), (x + w / 2 + dxx, a_), (x + w / 2 + dxx + 10 * i, b_, 1), (x - w / 2 + dxx - 10 * i, b_, 1)], "#fbf6e6", rows,
                       w=4, seed=seed + i))
    o.append(shape(ellipse_pts(x, y_top, w / 2 + 20, 22, 14), "#e3c48f", "", w=4, seed=seed + 5))
    return "".join(o)


def frame_s12(t):
    """«Только огромный план с чистого листа»: Дима разворачивает свиток плана до пола и дальше, кот путается в конце."""
    a, b = T0("s12"), T1("s12")
    P, o = room(t, "day", 3)
    k = .8
    un = ease_out(ramp(t, a + .05, .7))
    f0 = stand(380, t, "proud82", "d82_rest", k=k, fl=FL)
    hx, hy = f0["head"]
    f = pose.reach(lambda arms: stand(380, t, "proud82", "d82_rest", k=k, fl=FL, arms=arms), n=(760 - 150, hy + 70), f=(760 - 130, hy + 90))
    sx, sy = 760, hy + 60
    o.append(f["svg"])
    o.append(scroll(sx, sy, 100 + (FL - sy - 40) * un, t, seed=7))
    if un > .8:
        o.append(shape([(sx - 150, FL - 40), (sx + 150, FL - 40), (sx + 420, FL - 10), (sx + 100, FL)], "#fbf6e6", "", w=4, seed=9))
    o.append(headband(hx, hy, k))
    o.append(cat(sx + 260, FL, .5, t, dict(look=(-.7, -.6), perk=1.0, tilt=12, tail=20 * math.sin(t * 5))))
    layout.prop("свиток плана", (sx - 170, sy - 30, sx + 170, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 1000, 1.0 + .05 * u, 0, t=t)


def frame_s13(t):
    """«ломается за пару дней»: свиток рвётся пополам, нижняя часть падает; Дима грустит с обрывком; кот отпрыгивает."""
    a, b = T0("s13"), T1("s13")
    P, o = room(t, "evening", 3)
    o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", .15))
    k = .8
    tr = ease_out(ramp(t, W(58), .3))
    f0 = stand(380, t, "upset" if tr > .3 else "proud82", "d82_rest", k=k, fl=FL)
    hx, hy = f0["head"]
    f = pose.reach(lambda arms: stand(380, t, "upset" if tr > .3 else "proud82", "d82_rest", k=k, fl=FL, arms=arms), n=(760 - 150, hy + 70), f=(760 - 130, hy + 90))
    sx, sy = 760, hy + 60
    o.append(f["svg"])
    o.append(scroll(sx, sy, FL - sy - 40, t, tear=tr, seed=7))
    o.append(headband(hx, hy, k, slip=tr))
    if tr > 0:
        o.append(PR.crack(sx, sy + (FL - sy) * .5, 1.0) if hasattr(PR, "crack") else "")
    o.append(cat(sx + 270, FL - 120 * math.sin(math.pi * ramp(t, W(58), .35)), .55, t, dict(look=(-.7, -.4), perk=1.0, legs=1.0 if 0 < ramp(t, W(58), .35) < 1 else 0,
                                                                                       tail=20 * math.sin(t * 5))))
    o.append(fx.sweat(hx + 70, hy - 60, t, W(58)))
    layout.prop("свиток плана", (sx - 170, sy - 30, sx + 230, FL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(58), 10)
    return view("".join(o), 640 + dx, 1000 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s14(t):
    """«Поэтому теперь Дима начинает с любой отметки»: Дима клеит стикер в середину недели, лампочка-идея; кот кивает."""
    a, b = T0("s14"), T1("s14")
    P, o = croom(t, "day")
    cw, ch = CWD / 7, (CHT - 90) / 5
    sx_, sy_ = CX - CWD / 2 + cw * 2.5, CY - CHT / 2 + 90 + ch * 2.5
    o.append(wall_cal(t, sticker=W(67), seed=3))
    k = .8
    stuck = t > W(67)
    f = pose.reach(lambda arms: stand(DX, t, "proud82", "d82_rest", k=k, fl=FL, arms=arms, flip=False),
                   n=(sx_ - 20, sy_ + 20) if t < W(67) + .4 else (DX + 260, 1000))
    o.append(f["svg"])
    if not stuck:
        wx, wy = f["wrist"]["n"] if isinstance(f["wrist"], dict) else f["wrist"]
        o.append(PR.sticky(wx - 30, wy - 20, .55, rot=-8, col="yellow", seed=3))
    hx, hy = f["head"]
    o.append(fx.idea(hx, hy - 250, t, a + .1))
    o.append(cat(930, FL, .55, t, dict(look=(-.9, -.6), smile=1.0, tilt=8 * math.sin(t * 6), tail=16 * math.sin(t * 4))))
    layout.prop("календарь", (CX - CWD / 2, CY - CHT / 2, CX + CWD / 2, CY + CHT / 2))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(67), 6)
    return view("".join(o), 480 + dx, 1000 + dy, 1.0 + .05 * u, 0, t=t)


def frame_s15(t):
    """«даже «после обеда», и с одного дела»: кухня, Дима доел обед, берёт одну книгу; кот отпихивает гантель."""
    a, b = T0("s15"), T1("s15")
    P = PL.kitchen(t, tod="day", v=1)
    o = [P["svg"]]
    tab, ty = P["a"]["table"], P["a"]["table_top"]
    o.append(shape(ellipse_pts(tab[0] + 120, ty - 16, 80, 16, 16), "#ffffff", "", w=3, seed=5))
    o.append(PR.cutlet_fork(tab[0] + 120, ty - 24, .6) if hasattr(PR, "cutlet_fork") else "")
    k = .8
    grab = ease_io(ramp(t, W(72), .4))
    bxy = (tab[0] - 60 + 0 * grab, ty - 60 - 160 * grab)
    f = pose.reach(lambda arms: stand(tab[0] - 330, t, "proud82", "d82_rest", k=k, fl=FL, arms=arms), n=(bxy[0] - 20, bxy[1] + 30))
    o.append(f["svg"])
    o.append(en_book(bxy[0], bxy[1], .8, -10 + 10 * grab, seed=4))
    hx, hy = f["head"]
    o.append(fx.idea(hx, hy - 250, t, W(74)))
    push = ease_out(ramp(t, W(74), .4))
    o.append(dumbbell(tab[0] + 300 + 260 * push, FL - 40, 1.0, 120 * push, seed=6))
    st = dict(look=(.6, .4), smile=.8, tail=20 * math.sin(t * 5))
    st.update(pose.paw(tab[0] + 120, FL, .55, (tab[0] + 220 + 200 * push, FL - 50)))
    o.append(cat(tab[0] + 120 + 120 * push, FL, .55, t, st))
    layout.prop("Дима с книгой", (tab[0] - 520, hy - 160, tab[0] + 80, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), tab[0] - 80, 1000, 1.0 + .05 * u, 0, t=t)


def frame_s16(t):
    """«Две минуты английского каждый день, уже месяц»: Дима сидит на кровати с книгой, рядом секундомер; кот рядом."""
    a, b = T0("s16"), T1("s16")
    P, o = room(t, "morning", 3)
    bx, mat = P["a"]["bed"][0], P["a"]["mattress"]
    k = .72
    hip = mat - 10
    f = people.dima82(bx - 80, hip, k, "calm_smile", "d82_hold", t=t, feet=people.sit_kw(bx - 80, hip, k)["feet"])
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(en_book(mx + 40, my + 90, .85, open_=True))
    o.append(PR.stopwatch(bx + 470, mat - 140, .9, hand_a=360 * ramp(t, a, 2.0), click=bump(t, W(76), .05, .3), t=t))
    o.append(cat(bx + 250, mat - 4, .5, t, dict(look=(-.8, -.2), smile=1.0, tail=14 * math.sin(t * 3))))
    o.append(fx.sparks(mx, my - 260, t, W(82)))
    layout.prop("Дима с книгой", (bx - 260, f["head"][1] - 150, bx + 560, FL))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), bx + 120, 1150, 1.2 + .05 * u, 0, t=t)


def frame_s17(t):
    """«а кот ставит отметки лапой»: календарь в отпечатках лап, кот на табурете ставит новый; Дима с книгой улыбается."""
    a, b = T0("s17"), T1("s17")
    P, o = croom(t, "day")
    pn = W(85) + .1
    o.append(wall_cal(t, paws=34 + (1 if t > pn else 0), paw_new=pn, seed=3))
    cw, ch = CWD / 7, (CHT - 90) / 5
    cells = [(c, r) for r in range(5) for c in range(7)]
    c, r = cells[29]
    tgt = (CX - CWD / 2 + cw * (c + .5), CY - CHT / 2 + 90 + ch * (r + .5))
    o.append(PR.stool(940, FL - 300, 1.0, seed=2))
    st = dict(look=(-.8, -.3), perk=1.0, smile=1.0, tail=16 * math.sin(t * 4))
    tap = bump(t, pn, .08, .25)
    c2, r2 = cells[34]
    tgt = (CX - CWD / 2 + cw * (c2 + .5), CY - CHT / 2 + 90 + ch * (r2 + .5))
    st.update(pose.paw(940, FL - 270, .6, (tgt[0] + 60 * (1 - tap), tgt[1])))
    o.append(cat(940, FL - 270, .6, t, st))
    k = .8
    f = stand(DX, t, "laugh82", "d82_hold", k=k, fl=FL, flip=False)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(en_book(mx + 30, my + 90, .8, open_=True))
    o.append(PR.sparkles(*tgt, 1.0, bump(t, pn, .05, .4), t, seed=5, n=4, r=90))
    layout.prop("календарь", (CX - CWD / 2, CY - CHT / 2, CX + CWD / 2, CY + CHT / 2))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, pn, 6)
    return view("".join(o), 520 + dx, 1000 + dy, .95 + .05 * u, 0, t=t)


def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима слева, кот прыгает к нему."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«ждёшь понедельника, чтобы начать»: Дима с книгой и кот у календаря в лапках; кот лапой вверх."""
    a, b = T0("s19"), T1("s19")
    P, o = croom(t, "day")
    o.append(wall_cal(t, paws=30, seed=3))
    k = .8
    f = stand(DX, t, "proud82", "d82_hold", k=k, fl=FL, flip=False)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(en_book(mx + 30, my + 90, .8, open_=True))
    o.append(cat(940, FL, .58, t, dict(look=(-.3, -.8), smile=1.0, paw=1.0, tail=16 * math.sin(t * 4))))
    o.append(PR.sparkles(940, FL - 400, 1.2, bump(t, W(94), .05, .5), t, seed=7, n=4, r=160))
    layout.prop("кот и календарь", (CX - CWD / 2, CY - CHT / 2, 1080, FL))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(94), 5)
    return view("".join(o), 540 + dx, 1000 + dy, .95 + .05 * u, 0, t=t)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    o = hook_body(0.0)
    return loop_view("".join(o), t, T0("s20"), T1("s20"), HIT, 480, 900, 1.0)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
