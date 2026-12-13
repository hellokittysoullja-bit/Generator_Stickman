"""Рилс 208 «ПЯТЬ ДЕЛ, НОЛЬ ГОТОВО» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика.
Время — только из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: офис open space (большие окна с городом, растения, перегородки, коллеги разные за мониторами на фоне, часы на
стене), стол Димы с пятью делами (конверт-письмо, синяя папка-отчёт, телефон-звонок, ноутбук, лист с ручкой);
лаборатория Миннесотского университета (человек другой внешности решает головоломку, кот-учёный в очках).
Надписи и числа — только в plan.py (из речи); на рисунках без букв."""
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

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол (1500)
RED = "#e2453a"
GREEN = "#3fae5a"
GOLD = "#f2c14e"
TY = FLR - 330                # передний край крышки стола Димы
DESK = (790.0, TY)            # центр переднего края
DW = 740.0
CHAIR = (330.0, FLR - 240)
DK = .8
# места дел на столе (x, низ): 0 конверт, 1 папка, 2 ноутбук, 3 телефон, 4 лист с ручкой
SLOTS = [(545.0, TY - 40), (655.0, TY - 44), (770.0, TY - 36), (880.0, TY - 44), (985.0, TY - 40)]
CAT_DESK = (1085.0, TY - 50)  # кот на краю стола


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


def city_window(x0, y0, x1, y1, t, seed=0):
    """Окно офиса: небо, дома города, рама с переплётом."""
    o = rect(x0, y0, x1, y1, "#bfe3f5")
    o += rect(x0, y0 + (y1 - y0) * .55, x1, y1, "#d8eef8")
    cl = x0 + ((t * 18 + seed * 70) % (x1 - x0 + 200)) - 100
    o += blob(ellipse_pts(cl, y0 + 70, 70, 22, 12), "#ffffff", .9)
    xs = x0 - 20
    j = 0
    while xs < x1:
        w = 60 + 25 * ((seed + j * 3) % 3)
        h = 120 + 70 * ((seed * 5 + j * 7) % 4)
        col = ("#8fa8c4", "#a5b7cf", "#7d97b5", "#b3c3d6")[(seed + j) % 4]
        o += shape(lib.rect_pts(xs, y1 - h, min(xs + w, x1 + 10), y1 + 4), col, "".join(
            rect(xs + 10 + 18 * c, y1 - h + 16 + 26 * r, xs + 20 + 18 * c, y1 - h + 30 + 26 * r, "#e8f3fb", .8)
            for r in range(int(h // 26) - 1) for c in range(int((min(xs + w, x1) - xs - 14) // 18))), w=2.5, seed=300 + seed * 20 + j)
        xs += w + 6
        j += 1
    cid = lib.clip_rect(x0, y0, x1 - x0, y1 - y0, 0)
    o = f'<g clip-path="url(#{cid})">{o}</g>'
    o += shape(lib.rect_pts(x0 - 14, y0 - 14, x1 + 14, y0 + 2), "#eef1f3", "", w=4, seed=310 + seed)
    o += shape(lib.rect_pts(x0 - 14, y1 - 2, x1 + 14, y1 + 16), "#eef1f3", "", w=4, seed=311 + seed)
    for xx in (x0 - 14, (x0 + x1) / 2 - 7, x1 - 2):
        o += shape(lib.rect_pts(xx, y0 - 10, xx + 16, y1 + 10), "#eef1f3", "", w=3.5, seed=312 + seed + int(xx) % 7)
    return o


def colleague(who, x, hip, k, t, expr="focus", flip=False, seed=0, type_=1.0):
    """Коллега на фоне: сидит за перегородкой, печатает (руки к клавиатуре)."""
    sc = k * people.HEIGHT.get(who, 1.0)
    feet = people.sit_kw(x, hip, k)["feet"]
    s = -1 if flip else 1
    ph = t * 11 + seed
    n = (x + s * 230 * sc + 14 * math.sin(ph) * type_, hip - 120 * sc - 8 * abs(math.sin(ph * 1.3)) * type_)
    f_ = (x + s * 170 * sc + 12 * math.sin(ph + 1.7) * type_, hip - 110 * sc)

    def mk(arms):
        kk = {"lean_add": .08}
        if arms:
            kk["arms"] = arms
        return people._fig82(who, x, hip, k, "sit_desk", t, expr, feet, flip, kk)
    return probe(lambda: pose.reach(mk, n=n, f=f_))


def monitor_back(x, y, k=1.0, col="#3a3f4b"):
    """Монитор коллеги задом к нам (на перегородке): корпус и ножка."""
    o = shape(lib.rrect(-90, -130, 90, 0, 10), col, blob(lib.rrect(-70, -110, 70, -20, 8), "#ffffff", .06), w=4, seed=520 + int(x) % 50)
    o += shape(lib.rect_pts(-12, 0, 12, 40), "#2b2f3a", "", w=3, seed=521)
    o += shape(lib.rrect(-50, 36, 50, 48, 5), "#2b2f3a", "", w=3, seed=522)
    return tf(o, x, y, k)


def monitor_front(x, y, k=1.0, glow=.6, t=0.0, seed=0):
    """Монитор коллеги к нам: экран светится, строки-полоски без букв."""
    o = shape(lib.rrect(-95, -140, 95, 0, 10), "#2b2f3a", "", w=4, seed=540 + seed)
    o += shape(lib.rrect(-80, -126, 80, -14, 6), PR.mix("#2d3770", "#9fd0ff", glow), "".join(
        rect(-64, -110 + 18 * i, -64 + 60 + 50 * ((i * 3 + seed) % 3), -102 + 18 * i, "#ffffff", .55) for i in range(5)), w=2.5, seed=541 + seed)
    o += shape(lib.rect_pts(-12, 0, 12, 40), "#2b2f3a", "", w=3, seed=542 + seed)
    o += shape(lib.rrect(-50, 36, 50, 48, 5), "#2b2f3a", "", w=3, seed=543 + seed)
    return tf(o, x, y, k)


PART_Y = 990                 # верх перегородки дальнего ряда


def office(t, colleagues=True, clock_hm=(10, 10), clock_pop=0.0, dim=0.0):
    """Open space: окна с городом, растения, часы, дальний ряд столов с коллегами за перегородкой, пол-ковролин."""
    o = [PL.wall("#e6ece6", "#8f9ca6", seed=501)]
    for i, (x0, x1) in enumerate(((-560, -120), (-60, 380), (480, 920), (1140, 1580))):
        o.append(city_window(x0, 260, x1, 860, t, seed=i))
    cx, cy = 1030.0, 420.0
    ah, am = PR.clock_hm(*clock_hm)
    o.append(PR.clock(cx, cy, 80 * (1 + .3 * clock_pop), ah, am, seed=3, rim="#2b2f3a"))
    # подвесные лампы
    for lx in (-200, 300, 900, 1400):
        o.append(line([(lx, -400), (lx, 150)], 3, "#2b2f3a", taper=0, wmin=1, seed=560 + lx % 9))
        o.append(shape([(lx - 70, 200, 1), (lx - 30, 150, 1), (lx + 30, 150, 1), (lx + 70, 200, 1)], "#2b2f3a", "", w=3.5, seed=561))
        o.append(PR.glow(lx, 230, 160, .35, "#fff3c4"))
    # полка с папками и цветком справа от часов
    o.append(shape(lib.rect_pts(1600, 600, 1900, 620), "#a8774a", "", w=3.5, seed=570))
    for j in range(6):
        o.append(shape(lib.rect_pts(1610 + 36 * j, 510 + 8 * (j % 2), 1642 + 36 * j, 600), ("#c96f4a", "#4f7bb0", "#6f9a5a", "#f2c14e")[j % 4],
                       "", w=3, seed=571 + j))
    # дальний ряд: коллеги за столами, мониторы, перегородка
    if colleagues:
        cols = (("subj82", -280, False, "focus"), ("mom82", 60, False, "calm"), ("stud82", 1020, True, "focus"), ("elder82", 1400, True, "calm"))
        for i, (who, x, fl, ex) in enumerate(cols):
            f = colleague(who, x, PART_Y + 120, .44, t, ex, flip=fl, seed=i * 2.1)
            o.append(f["svg"])
            mx = x + (-1 if fl else 1) * 200
            o.append(monitor_front(mx, PART_Y - 6, .9, .6, t, seed=i) if fl else monitor_back(mx + 40, PART_Y - 6, .9))
    o.append(shape(lib.rect_pts(-1400, PART_Y, 2600, PART_Y + 26), "#c9d2d6", "", w=4, seed=580))
    o.append(shape(lib.rect_pts(-1400, PART_Y + 26, 2600, FLR - 60), "#9fb3a8", "".join(
        line([(x, PART_Y + 40), (x, FLR - 70)], 2, "#8aa094", taper=0, wmin=1, seed=581 + i, op=.8) for i, x in enumerate(range(-1300, 2600, 260))),
        w=4, seed=582))
    o.append(PR.houseplant(-40, FLR, 1.0, t=t, seed=1))
    o.append(PR.houseplant(1240, FLR, 1.1, t=t, seed=2))
    o.append(shape(lib.rect_pts(1110, FLR - 520, 1180, FLR), "#d4dbe0", blob(lib.rrect(1116, FLR - 510, 1174, FLR - 430, 10), "#8fd0ff", .8), w=4,
                   seed=590))   # кулер
    if dim:
        o.append(rect(-1400, -1400, 2600, 2900, "#2a2f5c", dim))
    return o


def desk_front():
    """Стол Димы (перед героем): крышка и ножки."""
    return PR.desk(DESK[0], TY, w=DW, depth=110, leg_h=320, seed=21)


def office_chair(x, y):
    o = shape(lib.rrect(-110, -20, 110, 14, 10), "#3a3f4b", "", w=4, seed=600)
    o += shape(lib.rect_pts(-12, 14, 12, 160), "#2b2f3a", "", w=3, seed=601)
    o += line([(-110, 200), (0, 160), (110, 200)], 8, "#2b2f3a", taper=0, wmin=1, seed=602)
    for s_ in (-1, 0, 1):
        o += f'<circle cx="{s_ * 110}" cy="212" r="14" fill="#1c1e24"/>'
    o += shape(lib.rrect(-120, -330, -80, -10, 14), "#3a3f4b", "", w=4, seed=603)
    return tf(o, x, y)


# ───────────── пять дел ─────────────
def envelope(x, y, k=1.0, out=.5, rot=0.0, seed=0):
    """Конверт стоя (низ по центру (x, y)); out — письмо наполовину выехало."""
    o = shape(lib.rect_pts(-62, -150 - 70 * out, 62, -40), "#fbf8f1", "".join(
        line([(-44, -134 - 70 * out + 18 * i), (40, -134 - 70 * out + 18 * i)], 3, "#9aa6b8", taper=0, wmin=1, seed=640 + i + seed) for i in range(4)),
        w=3.4, seed=630 + seed)
    o += shape(lib.rect_pts(-80, -110, 80, 0), "#f0dca8", blob([(-80, -110), (0, -50), (80, -110), (80, 0), (-80, 0)], "#e6cc8e", .9)
               + line([(-80, 0), (0, -58), (80, 0)], 3, "#b8964e", taper=0, wmin=1, seed=650 + seed), w=4, seed=631 + seed)
    o += shape([(-80, -110, 1), (80, -110, 1), (0, -130 - 40 * out, 1)], "#f6e4b8", "", w=3.4, seed=632 + seed)
    o += f'<circle cx="0" cy="-58" r="12" fill="{RED}" stroke="#111" stroke-width="3"/>'
    return tf(o, x, y, k, rot)


def folder(x, y, k=1.0, open_=.5, rot=0.0, col="#4f7bb0", check=0.0, papers=1.0, seed=0):
    """Папка-отчёт стоя: задняя стенка, листы торчат (papers — сколько), передняя обложка приоткрыта на open_."""
    o = shape([(-75, -190, 1), (-20, -190, 1), (-8, -206, 1), (40, -206, 1), (50, -190, 1), (75, -190, 1), (75, 0, 1), (-75, 0, 1)],
              PR.mix(col, "#000000", .15), "", w=4, seed=660 + seed)
    for i in range(3):
        if papers * 3 > i:
            o += shape(lib.rect_pts(-62 + 6 * i, -178 + 10 * i, 58 - 4 * i, -10), "#fbf8f1", "".join(
                line([(-48 + 6 * i, -160 + 10 * i + 16 * j), (40 - 4 * i, -160 + 10 * i + 16 * j)], 2.6, "#9aa6b8", taper=0, wmin=1,
                     seed=670 + j + seed) for j in range(3)), w=3, seed=661 + i + seed)
    sk = -open_ * 0.55
    front = shape(lib.rect_pts(-75, -170, 75, 0), col, blob(lib.rect_pts(-75, -40, 75, 0), PR.mix(col, "#000000", .2), .7), w=4, seed=664 + seed)
    o += f'<g transform="matrix(1 0 {sk:.3f} {1 - .35 * open_:.3f} 0 0)">{front}</g>'
    if check > 0:
        o += f'<circle cx="0" cy="-90" r="{58 * min(1, check * 1.2):.1f}" fill="#e7f6ea" stroke="{GREEN}" stroke-width="7"/>'
        o += PR.check_mark(0, -90, 1.1, clamp(check * 1.3 - .2), col=GREEN, seed=665 + seed)
    return tf(o, x, y, k, rot)


def call_icon(r):
    return (f'<circle cx="0" cy="0" r="{r:.1f}" fill="{GREEN}" stroke="#111" stroke-width="3"/>'
            f'<path d="M{-r * .4:.1f} {-r * .35:.1f} q{-r * .1:.1f} {r * .5:.1f} {r * .42:.1f} {r * .78:.1f} l{r * .2:.1f} {-r * .2:.1f} '
            f'l{-r * .22:.1f} {-r * .2:.1f} l{-r * .12:.1f} {r * .1:.1f} q{-r * .2:.1f} {-r * .15:.1f} {-r * .3:.1f} {-r * .36:.1f} '
            f'l{r * .1:.1f} {-r * .12:.1f} l{-r * .16:.1f} {-r * .22:.1f} Z" fill="#fff" stroke="#111" stroke-width="2"/>')


def ring_arcs(x, y, r, t, amp=1.0, col=GREEN):
    if amp <= .02:
        return ""
    o = []
    for side in (-1, 1):
        for j in range(2):
            rr = r + 30 * j
            op = amp * (.85 - .3 * j) * (.55 + .45 * math.sin(t * 40 + j))
            sweep = 1 if side > 0 else 0
            o.append(f'<path d="M{x + side * rr * .55:.1f} {y - rr * .8:.1f} A{rr:.1f} {rr:.1f} 0 0 {sweep} {x + side * rr * .55:.1f} {y + rr * .8:.1f}" '
                     f'fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" opacity="{max(0.0, op):.2f}"/>')
    return "".join(o)


def phone(x, y, k=1.0, ring=1.0, t=0.0, rot=0.0):
    """Телефон стоя на столе (низ (x, y)), экран со звонком, вибрирует."""
    jx = 5 * ring * math.sin(t * 70)
    cy = y - 128 * .55 * k
    o = mini_phone(x + jx, cy, .55 * k, rot + 4 * ring * math.sin(t * 55), "#2d3770", call_icon(40))
    return o + ring_arcs(x + jx, cy, 95 * k, t, ring)


def laptop(x, y, k=1.0, open_=.6, t=0.0, glow=.5):
    return PR.laptop(x, y, .52 * k, open_=open_, screen="page", lines=.5, t=t, seed=4, glow=glow)


def sheet_pen(x, y, k=1.0, write=.5, rot=0.0):
    """Лист договора на подставке, исписан наполовину, ручка рядом."""
    o = PR.letter(0, -95, 1.0, rot=0, w=150, h=190, write=write, seed=6)
    o += PR.pen(70, -40, .8, rot=-35)
    return tf(o, x, y, k, rot)


def bar(x, y, w, u=0.0, k=1.0, op=1.0):
    """Пустая полоска прогресса (без текста); u — заполнено."""
    if op <= .01:
        return ""
    o = shape(lib.rrect(-w / 2, -14, w / 2, 14, 12), "#ffffff", (rect(-w / 2, -14, -w / 2 + w * u, 14, GREEN) if u > 0 else ""), w=3.5, seed=690)
    return f'<g opacity="{op:.2f}">{tf(o, x, y, k)}</g>'


def deals(t, skip=(), hold=None, shake_=0.0, open_=None, ring=.6, folder_kw=None):
    """Пять дел на столе. skip — какие не рисовать (их рисует рука); open_ — степень «наполовину» (0…1)."""
    o = []
    op = open_ if open_ is not None else 1.0
    wob = [shake_ * 3 * math.sin(t * 23 + i * 1.7) for i in range(5)]
    if 0 not in skip:
        o.append(envelope(SLOTS[0][0], SLOTS[0][1], .95, out=.5 * op, rot=-6 + wob[0]))
    if 1 not in skip:
        o.append(folder(SLOTS[1][0], SLOTS[1][1], .9, open_=.5 * op, rot=4 + wob[1], **(folder_kw or {})))
    if 2 not in skip:
        o.append(laptop(SLOTS[2][0], SLOTS[2][1], 1.0, open_=.55 + .2 * (1 - op)))
    if 3 not in skip:
        o.append(phone(SLOTS[3][0], SLOTS[3][1], 1.0, ring=ring, t=t))
    if 4 not in skip:
        o.append(sheet_pen(SLOTS[4][0], SLOTS[4][1], .9, write=.5 * op, rot=5 + wob[4]))
    return o


def sitter(t, expr="focus", n=None, f=None, k=DK, head_add=0.0, lean=.12, dx=0.0, drop=0.0):
    """Дима на офисном стуле у стола; n, f — цели рук (ближней, дальней)."""
    x, hip = CHAIR[0] + dx, CHAIR[1] - 10 - drop
    feet = people.sit_kw(x, hip, k)["feet"]
    n = n or (SLOTS[2][0] - 60, TY - 40)
    f = f or (SLOTS[2][0] - 140, TY - 30)
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add, lean_add=lean, arms=arms),
                      n=n, f=f)


def head_at(t, **kw):
    return probe(lambda: sitter(t, **kw))["head"]


def cat_desk(t, st, k=.5, hop=0.0, dx=0.0):
    x, y = CAT_DESK
    return cat(x + dx, y - 70 * hop, k, t, st)


# ───────────── Дима за столом лицом к нам ─────────────
YB = 1000.0                   # задний край крышки (за ним Дима)
YF = 1110.0                   # передний край крышки
DX0, DX1 = 70.0, 1150.0       # края стола
FX = 470.0                    # Дима стоит за столом по центру-слева
FK = .9
# места дел на крышке (низ предмета): 0 конверт, 1 папка, 2 ноутбук, 3 телефон, 4 лист с ручкой
FSLOT = [(215.0, 1080.0), (385.0, 1090.0), (600.0, 1084.0), (790.0, 1090.0), (960.0, 1080.0)]
FCAT = (1080.0, 1060.0)


def desk_top():
    """Крышка стола (видна сверху) — рисуется ДО Димы: он стоит за ней."""
    o = shape([(DX0 + 40, YB, 1), (DX1 - 40, YB, 1), (DX1, YF, 1), (DX0, YF, 1)], "#b98a5a",
              "".join(line([(DX0 + 80, YB + 25 + 28 * i), (DX1 - 90, YB + 22 + 28 * i)], 2.5, "#a07248", taper=0, wmin=1, seed=700 + i, op=.7)
                      for i in range(3)), w=4.5, seed=701)
    return o


def desk_panel():
    """Передняя стенка стола до пола (закрывает ноги Димы) — рисуется ПОСЛЕ Димы."""
    o = shape(lib.rect_pts(DX0, YF, DX1, YF + 34), "#a8774a", "", w=4.5, seed=702)
    o += shape(lib.rect_pts(DX0 + 20, YF + 34, DX1 - 20, FLR - 10), "#8a6038", blob(lib.rect_pts(DX0 + 20, YF + 34, DX1 - 20, YF + 80), "#6f4c2c", .5)
               + shape(lib.rrect(DX1 - 330, YF + 90, DX1 - 70, YF + 200, 10), "#9a6c42", line([(DX1 - 240, YF + 145), (DX1 - 160, YF + 145)], 7,
                                                                                         "#d8c3a0", taper=0, wmin=1, seed=705), w=3.5, seed=704),
               w=4.5, seed=703)
    return o


def clip_parts(svg, hands, r=150.0):
    """Дима за столом: всё выше заднего края крышки + кисти и предплечья (круги вокруг точек hands) поверх крышки."""
    c1 = lib.clip_rect(-2000, -2000, 5000, YB + 2000)
    c2 = lib.uid()
    circ = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}"/>' for (x, y, rr) in hands)
    lib.DEFS.append(f'<clipPath id="{c2}">{circ}</clipPath>')
    return f'<g clip-path="url(#{c1})">{svg}</g>', f'<g clip-path="url(#{c2})">{svg}</g>'


def front_dima(t, expr, n, f, x=FX, k=FK, lean=0.0, head_add=0.0, pose_="d82_rest", **kw):
    """Дима стоит за столом лицом к нам, руки к целям n (ближняя) и f (дальняя). Возвращает (f, верх, руки)."""
    fig = pose.reach(lambda arms: stand(x, t, expr, pose_, k=k, fl=FLR, arms=arms, lean_add=lean, head_add=head_add, **kw), n=n, f=f)
    hands = [(fig[h][0], fig[h][1], 62.0 * k) for h in ("hold", "hold_f")]
    top, front = clip_parts(fig["svg"], hands)
    return fig, top, front


def front_scene(t, expr="calm82", n=None, f=None, skip=(), shake_=0.0, ring=.6, cat_st=None, cat_hop=0.0, held="", lean=0.0,
                head_add=0.0, after="", clock_hm=(10, 5), clock_pop=0.0, open_=None, folder_kw=None):
    """Офис, стол лицом к нам, Дима за столом, пять дел на крышке, кот на краю стола."""
    o = office(t, clock_hm=clock_hm, clock_pop=clock_pop)
    o.append(desk_top())
    n = n or (FSLOT[2][0] - 60, YB + 40)
    f = f or (FSLOT[2][0] + 60, YB + 40)
    fig, top, front = front_dima(t, expr, n, f, lean=lean, head_add=head_add)
    o.append(top)
    o += fdeals(t, skip=skip, shake_=shake_, ring=ring, open_=open_, folder_kw=folder_kw)
    o.append(held)
    o.append(front)
    o.append(desk_panel())
    o.append(after)
    st = dict(look=(-.6, -.2), perk=.8, smile=.3, tail=14 * math.sin(t * 4))
    st.update(cat_st or {})
    o.append(cat(FCAT[0], FCAT[1] - 80 * cat_hop, .6, t, st))
    return o, fig


def fdeals(t, skip=(), shake_=0.0, ring=.6, open_=None, folder_kw=None, k=1.15):
    o = []
    op = open_ if open_ is not None else 1.0
    wob = [shake_ * 4 * math.sin(t * 23 + i * 1.7) for i in range(5)]
    hop = [shake_ * 10 * abs(math.sin(t * 9 + i * 1.3)) for i in range(5)]
    S = FSLOT
    if 0 not in skip:
        o.append(envelope(S[0][0], S[0][1] - hop[0], k, out=.5 * op, rot=-6 + wob[0]))
    if 1 not in skip:
        o.append(folder(S[1][0], S[1][1] - hop[1], k * .95, open_=.5 * op, rot=4 + wob[1], **(folder_kw or {})))
    if 2 not in skip:
        o.append(laptop(S[2][0], S[2][1], k * 1.1, open_=.55 + .2 * (1 - op), t=t))
    if 3 not in skip:
        o.append(phone(S[3][0], S[3][1] - hop[3], k * 1.05, ring=ring, t=t))
    if 4 not in skip:
        o.append(sheet_pen(S[4][0], S[4][1] - hop[4], k * .95, write=.5 * op, rot=5 + wob[4]))
    return o


# ───────────── хук и петля ─────────────
GRABS = [(-.6, 0), (-.25, 1), (.1, 3), (.45, 0), (.8, 4), (1.15, 1), (1.5, 2), (1.85, 3)]   # (время, дело)


def grab_target(t):
    """Куда тянется рука в хуке: дела по очереди (время, номер), перелёт за 0,12 с."""
    cur = GRABS[0]
    prev = GRABS[0]
    for g in GRABS:
        if t >= g[0]:
            prev, cur = cur, g
    u = ease_out(clamp((t - cur[0]) / .12))
    p0, p1 = FSLOT[prev[1]], FSLOT[cur[1]]
    return (p0[0] + (p1[0] - p0[0]) * u, p0[1] - 190 + (p1[1] - p0[1]) * u), cur[1], u


def hook_body(t, mark=True):
    """Open space, утро: Дима за столом лицом к нам мечется — руки хватают то конверт, то папку, то телефон; дела
    подпрыгивают; кот на краю стола вертит головой за рукой."""
    (tx, ty), which, u = grab_target(t)
    other = FSLOT[(which + 2) % 5]
    lk = clamp((tx - FCAT[0]) / 500, -1, 1)
    o, fig = front_scene(t, {"brows": "up", "mouth": "o", "open": .5, "lid": 1.0, "look": (clamp((tx - FX) / 400, -1, 1), .4), "hair": 8},
                         n=(tx, ty), f=(other[0], other[1] - 190), shake_=1.0, ring=1.0, lean=.04 * math.sin(t * 7),
                         head_add=.06 * math.sin(t * 9),
                         after=PR.speed_arcs(tx + 30, ty - 90, .9, 1.0 - u, t, seed=3, n=3, ang=-70),
                         cat_st=dict(look=(lk, -.1), perk=1.0, tilt=-14 * lk, smile=0.0, tail=20 * math.sin(t * 7)),
                         cat_hop=bump(t, HIT, .04, .3))
    o.append(fx.sweat(fig["head"][0] - 100, fig["head"][1] - 40, t, -.4, dur=2.0, k=.9))
    if mark:
        layout.prop("Дима и пять дел", camera.union([hero_box(), (FSLOT[0][0] - 100, YB - 200, FCAT[0] + 150, YF + 40)]))
    return "".join(o)


HOOK_CAM = (600, 790, 1.04)


def frame_s01(t):
    """ХУК: Дима мечется между пятью делами, кот вертит головой."""
    dx, dy = shake(t, HIT, 8)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── к обеду ни одного ─────────────
def bars(t, t0, fill=0.0, red=0.0):
    """Пустые полоски прогресса над пятью делами (выскакивают на t0 по очереди)."""
    o = []
    for i, (x, y) in enumerate(FSLOT):
        u = popu(t, t0 + .06 * i)
        if u <= 0:
            continue
        bx, by = x, YF + 90
        o.append(tf(bar(0, 0, 150, fill), bx, by, u))
        if red > 0:
            o.append(tf(shape(lib.rrect(-80, -20, 80, 20, 14), "none", "", w=0, seed=1), bx, by, u))
            o.append(f'<rect x="{bx - 79:.1f}" y="{by - 18:.1f}" width="158" height="36" rx="14" fill="none" stroke="{RED}" '
                     f'stroke-width="6" opacity="{red * (.6 + .4 * math.sin(t * 18)):.2f}"/>')
    return "".join(o)


def frame_s02(t):
    """«за утро, а к обеду не закончил ни одного»: часы на стене прыгают на 12 на «обеду», над пятью делами выскакивают
    пустые полоски прогресса, на «ни одного» они мигают красным; Дима разводит руками, кот прижимает уши."""
    a, b = T0("s02"), T1("s02")
    noon = t >= W(8)
    hm = (12, 0) if noon else (10, 5 + 60 * ramp(t, a, W(8) - a))
    shr = ease_out(ramp(t, W(9) - .2, .35))
    n = (FSLOT[2][0] + 20 + 160 * shr, FSLOT[2][1] - 190 - 140 * shr)
    f = (FSLOT[1][0] - 20 - 120 * shr, FSLOT[1][1] - 190 - 140 * shr)
    o, fig = front_scene(t, {"brows": "worry", "mouth": "o", "open": .35 * shr, "lid": 1.0, "look": (.5, -.6)}, n=n, f=f,
                         clock_hm=hm, clock_pop=bump(t, W(8), .03, .35),
                         cat_st=dict(look=(-.8, -.4), perk=.2, smile=0.0, tilt=10, tail=10 * math.sin(t * 3)))
    o.append(bars(t, W(10) - .1, 0.0, red=ramp(t, W(12), .2)))
    o.append(fx.exclaim(1030 + 120, 300, t, W(8), dur=1.0, k=.9))
    o.append(fx.question(fig["head"][0] + 20, fig["head"][1] - 230, t, W(12), dur=2.0, k=1.0))
    layout.prop("Дима и пять пустых дел", camera.union([hero_box(), (FSLOT[0][0] - 100, FSLOT[0][1] - 330, FCAT[0] + 120, YF)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(12), 6)
    return view("".join(o), 630 + dx, 780 + dy, .96 + .04 * u, 0, t=t)


# ───────────── нарезка: письмо, отчёт, звонок ─────────────
def desk_bg(o, col="#c9965f"):
    """Вставка: крышка стола сверху, доски."""
    o.append(rect(-1400, -1400, 2600, 2900, col))
    for j in range(9):
        o.append(line([(-200, 260 + 200 * j), (1300, 280 + 200 * j)], 3, "#b0804c", taper=0, wmin=1, seed=1520 + j, op=.8))


def grab_hand(x, y, k=2.6, side=1, curl=.6, seed=86):
    """Кисть Димы хватает сверху-справа (side 1) или слева (−1): (x, y) — где пальцы."""
    return people.hand_svg("dima", (x + side * 150 * k / 2.6, y - 120 * k / 2.6), (-side * .75, .65), k=k, curl=(curl, curl + .05, curl + .1, curl + .15),
                           spread=.1, thumb=.5, seed=seed)


def frame_s03(t):
    """«Письмо»: вставка — на столе конверт крупно; на «Письмо» рука влетает справа, хватает конверт и рвёт вверх, письмо
    наполовину выезжает."""
    a, b = T0("s03"), T1("s03")
    o = []
    desk_bg(o)
    o.append(PR.paper(260, 1250, 1.6, rot=-12, w=200, h=150, seed=4, kind="lines", sy=.6))
    o.append(PR.pen(860, 1380, 1.6, rot=60))
    g = W(13)
    inn = ease_out(ramp(t, a, g - a))
    lift = ease_out(ramp(t, g, .35))
    ex, ey = 540.0, 1200 - 200 * lift
    o.append(blob(ellipse_pts(540, 1230, 300 * (1 - .3 * lift), 36, 14), "#6f4c2c", .3))
    o.append(envelope(ex, ey, 3.2, out=.3 + .5 * lift, rot=-4 + 10 * lift))
    hx = 1300 + (ex + 200 - 1300) * inn
    hy = 300 + (ey - 300 - 300) * inn
    o.append(grab_hand(hx, hy, 3.0, 1, curl=.35 + .4 * lift))
    o.append(PR.speed_arcs(ex + 300, ey - 520, 1.3, 1 - inn, t, seed=5, n=3, ang=-40))
    o.append(fx.sparks(ex, ey - 560, t, g, dur=.6, k=1.1, seed=2))
    layout.prop("конверт", (ex - 260, ey - 560, ex + 260, ey + 10))
    return view("".join(o), 540, 960, 1.0 + .05 * ease_io(ramp(t, a, b - a)), 0, bg="#c9965f", t=t)


def frame_s04(t):
    """«отчёт, звонок»: Дима ближе; на «отчёт» хватает синюю папку и поднимает, на «звонок» бросает её и хватает
    звонящий телефон, поднимает к уху; «!»."""
    a, b = T0("s04"), T1("s04")
    g1, g2 = W(14), W(15)
    hx0, hy0 = FSLOT[1][0], FSLOT[1][1] - 200
    held = ""
    skip = ()
    if t < g2:
        up = ease_out(ramp(t, g1 - .1, .25))
        n = (hx0 + 40 * up, hy0 - 150 * up)
        skip = (1,)
        held = folder(n[0], n[1] + 220, 1.1, open_=.5, rot=8 * up)
    else:
        q = ease_out(ramp(t, g2, .25))
        p0 = (FSLOT[3][0], FSLOT[3][1] - 160)
        hd = head_of_front(t)
        p1 = (hd[0] + 230, hd[1] + 170)
        n = (p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q)
        skip = (3,)
        held = phone(n[0] + 10, n[1] + 150, 1.15, ring=1.0, t=t, rot=-10 * q)
    f = (FSLOT[2][0] - 60, FSLOT[2][1] - 180)
    o, fig = front_scene(t, {"brows": "up", "mouth": "o", "open": .4, "lid": 1.0, "look": (.6, .2), "hair": 8}, n=n, f=f, skip=skip,
                         held=held, ring=0.0, shake_=.6, cat_st=dict(look=(-.2 if t < g2 else .1, -.3), perk=1.0, smile=0.0, tilt=-10))
    o.append(fx.exclaim(fig["head"][0] + 230, fig["head"][1] - 160, t, g2, dur=1.0, k=1.0))
    o.append(PR.speed_arcs(n[0] + 40, n[1] - 60, .9, 1 - ramp(t, g2, .3) if t >= g2 else 1 - ramp(t, g1, .3), t, seed=6, n=3, ang=-80))
    layout.prop("Дима с делом в руке", camera.union([hero_box(), (n[0] - 120, n[1] - 120, n[0] + 160, n[1] + 240)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, g2, 6)
    return view("".join(o), 560 + dx, 840 + dy, 1.12 + .05 * u, 0, t=t)


def head_of_front(t):
    return probe(lambda: front_dima(t, "calm82", (FSLOT[2][0] - 60, YB - 100), (FSLOT[2][0] + 60, YB - 100))[0])["head"]


def flying_papers(cx, cy, t, t0, n=4, k=1.0, seed=0):
    """Листы вылетают веером из точки и кувыркаются."""
    if t < t0:
        return ""
    q = t - t0
    o = []
    for i in range(n):
        ang = -math.pi / 7 + (i - (n - 1) / 2) * .3
        v = 900 + 120 * ((i * 7 + seed) % 3)
        x = cx + math.cos(ang) * v * q * k
        y = cy + math.sin(ang) * v * q * k + 900 * q * q
        o.append(PR.paper(x, y, .9 * k, rot=(i * 37 + 400 * q * (1 if i % 2 else -1)) % 360, w=110, h=140, seed=seed + i, kind="lines"))
    return "".join(o)


def frame_s05(t):
    """«снова письмо, и опять отчёт»: общий план; на «письмо» Дима снова хватает конверт, на «отчёт» бросает его и рвёт
    папку — листы веером летят; кот крутит головой."""
    a, b = T0("s05"), T1("s05")
    g1, g2 = W(17), W(20)
    if t < g2 - .2:
        up = ease_out(ramp(t, g1 - .15, .25))
        n = (FSLOT[0][0] + 20, FSLOT[0][1] - 200 - 120 * up)
        skip = (0,)
        held = envelope(n[0] + 10, n[1] + 200, 1.2, out=.5, rot=-10 * up)
    else:
        up = ease_out(ramp(t, g2 - .2, .25))
        n = (FSLOT[1][0] + 20, FSLOT[1][1] - 200 - 60 * up)
        skip = (1,)
        held = folder(n[0], n[1] + 220, 1.1, open_=.9, rot=-12 * up, papers=.3)
    f = (FSLOT[2][0] + 40, FSLOT[2][1] - 180)
    lk = -.9 if t < g2 - .2 else -.6
    o, fig = front_scene(t, {"brows": "worry", "mouth": "pressed", "lid": 1.0, "look": (-.5, .3), "hair": 8}, n=n, f=f, skip=skip, held=held,
                         shake_=.5, ring=.4, cat_st=dict(look=(lk, -.2), perk=1.0, tilt=12 * math.sin(t * 6), smile=0.0))
    o.append(flying_papers(FSLOT[1][0] + 120, FSLOT[1][1] - 300, t, g2, n=4, k=1.1, seed=11))
    o.append(fx.sweat(fig["head"][0] - 100, fig["head"][1] - 40, t, a, dur=2.0, k=.9))
    layout.prop("Дима мечется", camera.union([hero_box(), (FSLOT[0][0] - 120, YB - 300, FCAT[0] + 140, YF)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, g2, 6)
    return view("".join(o), 600 + dx, 800 + dy, 1.0 + .05 * u, 0, t=t)


# ───────────── думать заново: шестерёнки ─────────────
def gear(x, y, r, n, rot, col, seed=0):
    pts = []
    for i in range(n * 4):
        a_ = math.radians(rot) + i * math.pi * 2 / (n * 4)
        rr = r if (i % 4) in (0, 1) else r * .78
        pts.append((x + rr * math.cos(a_), y + rr * math.sin(a_), 1))
    return shape(pts, col, shape(ellipse_pts(x, y, r * .3, r * .3, 12), "#fbf8f1", "", w=3, seed=seed + 1), w=4, seed=seed)


def think_gears(x, y, t, a, stop, start, fast, k=1.0):
    """Две шестерёнки и лампочка в облаке над головой: крутятся → на stop останавливаются и сереют → на start снова
    раскручиваются с нуля, на fast быстрее."""
    if t < stop:
        ang = (t - a) * 220
        c1, c2, on = "#f2a33a", "#6fa0d8", .8
    elif t < start:
        ang = (stop - a) * 220
        c1, c2, on = "#a9aab0", "#8c8e96", 0.0
    else:
        q = t - start
        sp = 40 + 260 * clamp(q / max(.1, fast - start))
        ang = (stop - a) * 220 + 40 * q * q + sp * q * .5
        grey = clamp(1 - q / .6)
        c1 = PR.mix("#f2a33a", "#a9aab0", grey)
        c2 = PR.mix("#6fa0d8", "#8c8e96", grey)
        on = .3 * clamp(q / .5) + .7 * ramp(t, fast, .4) * (.6 + .4 * math.sin(t * 20))
    inner = gear(-60, 20, 70, 8, ang, c1, seed=1100) + gear(55, -10, 50, 7, -ang * 1.4 + 12, c2, seed=1110)
    inner += PR.idea_bulb(30, -90, .55, on=on, t=t, rays=on > .5)
    return PR.thought_cloud(x, y, k, w=330, h=240, u=1.0, seed=8, dots=1, inner=inner)


def frame_s06(t):
    """«И каждый раз приходилось начинать думать заново»: Дима по пояс за столом, над головой облако с шестерёнками и
    лампочкой; на «приходилось» всё гаснет и останавливается, на «начинать» шестерёнки со скрипом раскручиваются с
    нуля, на «заново» быстрее, капля пота."""
    a, b = T0("s06"), T1("s06")
    hd = head_of_front(t)
    rub = math.sin(t * 6)
    n = (FSLOT[2][0] - 60, YB - 90 - 8 * rub)
    o, fig = front_scene(t, "strain" if t > W(24) else "focus", n=n, f=(FSLOT[2][0] + 60, YB - 90), ring=.3)
    hx, hy = fig["head"]
    o.append(think_gears(hx + 40, hy - 330, t, a, W(24), W(25), W(27), k=1.25))
    o.append(fx.sweat(hx - 110, hy - 40, t, W(27), dur=1.2, k=1.0))
    layout.prop("шестерёнки над головой", (hx - 220, hy - 500, hx + 280, hy + 150))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), hx + 40, hy + 120, 1.45 + .06 * u, 0, t=t)


# ───────────── почему: кот к зрителю ─────────────
def frame_s07(t):
    """«Знаешь, почему прыгать между делами так тяжело?»: кот впереди на краю стола к зрителю, лапа вверх, «?»; на
    «прыгать» кот перепрыгивает с телефона на лист и обратно; за ним Дима растерянно держится за голову."""
    a, b = T0("s07"), T1("s07")
    hd = head_of_front(t)
    o, fig = front_scene(t, "puzzled82", n=(hd[0] + 160, hd[1] - 70), f=(FSLOT[2][0] + 40, YB - 100), ring=.2, cat_st={"look": (0, 0)})
    o.pop()                                   # кот стола — рисуем крупного своего
    j = ramp(t, W(30), .7)
    hop = math.sin(math.pi * clamp(j * 2 % 1)) if 0 < j < 1 else 0.0
    side = 1 if (0 < j < .5) else 0
    x = 900 - 140 * side * (1 if j < .5 else 0)
    st = dict(look=(0, .05), perk=1.0, smile=.4, tilt=8 * math.sin(math.pi * ramp(t, W(29), .6)), paw=.75 * ease_out(ramp(t, W(28), .3)),
              legs=.6 * hop, tail=16 * math.sin(t * 5))
    o.append(cat(x, 1110 - 120 * hop, .95, t, st))
    o.append(fx.question(960, 640, t, W(29) - .1, dur=9.0, k=1.3))
    layout.prop("кот и Дима", camera.union([hero_box(), (x - 160, 1110 - 380, x + 220, 1120)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 860, 1.08 + .05 * u, 0, t=t)


# ───────────── бросаешь на середине ─────────────
def frame_s08(t):
    """«Когда бросаешь дело на середине»: Дима держит папку с половиной листов; на «бросаешь» бросает её — папка шлёпается
    на стол, листы наполовину высыпаются; на «середине» он уже тянется к телефону."""
    a, b = T0("s08"), T1("s08")
    g = W(36)
    hd = head_of_front(t)
    if t < g:
        n = (FSLOT[1][0] + 60, hd[1] + 220)
        held = folder(n[0], n[1] + 220, 1.15, open_=.8, papers=.5)
        skip = (1,)
    else:
        q = ease_io(ramp(t, g, .3))
        n = (FSLOT[1][0] + 60 + (FSLOT[3][0] - 40 - FSLOT[1][0] - 60) * ease_io(ramp(t, W(38), .4)), hd[1] + 220 + 60 * q)
        fall = ease_in(ramp(t, g, .28)) if "ease_in" in globals() else ramp(t, g, .28) ** 2
        fy = hd[1] + 440 + (FSLOT[1][1] - hd[1] - 440) * fall
        held = folder(FSLOT[1][0] + 40, fy, 1.15, open_=.9, papers=.5, rot=-18 * fall)
        skip = (1,)
    o, fig = front_scene(t, "rush82" if t > W(38) else "focus", n=n, f=(FSLOT[2][0] + 60, YB - 90), skip=skip, held=held, ring=.7,
                         cat_st=dict(look=(-.7, .2), perk=1.0, smile=.0, legs=.5 * bump(t, W(39), .03, .3)))
    o.append(flying_papers(FSLOT[1][0] + 40, FSLOT[1][1] - 160, t, W(39) - .1, n=2, k=.8, seed=21))
    o.append(fx.exclaim(FSLOT[1][0] + 40, FSLOT[1][1] - 460, t, W(39), dur=1.0, k=.8))
    layout.prop("Дима бросает папку", camera.union([hero_box(), (FSLOT[0][0] - 100, YB - 260, FSLOT[3][0] + 100, YF)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(39), 7)
    return view("".join(o), 560 + dx, 830 + dy, 1.1 + .05 * u, 0, t=t)


# ───────────── нити внимания ─────────────
def thread(x0, y0, x1, y1, w, u, t, seed=0, flick=0.0):
    """Светящаяся нить внимания от головы к делу; u — дорастание (0…1), w — толщина."""
    if u <= .01:
        return ""
    mx, my = (x0 + x1) / 2, min(y0, y1) - 160
    pts = []
    n = 24
    for i in range(int(n * u) + 1):
        q = i / n
        x = (1 - q) ** 2 * x0 + 2 * (1 - q) * q * mx + q * q * x1
        y = (1 - q) ** 2 * y0 + 2 * (1 - q) * q * my + q * q * y1 + 6 * math.sin(t * 7 + q * 9 + seed)
        pts.append((x, y))
    if len(pts) < 2:
        return ""
    op = 1.0 - flick * (.5 + .5 * math.sin(t * 40))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="#ffd36b" stroke-width="{w * 3:.1f}" stroke-linecap="round" opacity="{.25 * op:.2f}"/>'
            f'<path d="{d}" fill="none" stroke="#ffb02e" stroke-width="{w:.1f}" stroke-linecap="round" opacity="{.95 * op:.2f}"/>'
            f'<path d="{d}" fill="none" stroke="#fff6d0" stroke-width="{max(1.5, w * .35):.1f}" stroke-linecap="round" opacity="{op:.2f}"/>')


def frame_s09(t):
    """«кусочек внимания остаётся на нём»: Дима печатает на ноутбуке (новое дело); на «кусочек» от его головы к
    брошенным делам тянутся толстые светящиеся нити, к ноутбуку — тонкая; на «нём» тонкая мигает, Дима морщится."""
    a, b = T0("s09"), T1("s09")
    ph = t * 14
    n = (FSLOT[2][0] - 40 + 18 * math.sin(ph), YB - 90 - 10 * abs(math.sin(ph * 1.3)))
    f = (FSLOT[2][0] + 70 + 16 * math.sin(ph + 1.7), YB - 90)
    o, fig = front_scene(t, "strain", n=n, f=f, ring=.3, cat_st=dict(look=(-.6, -.6), perk=1.0, smile=.0))
    hx, hy = fig["head"]
    grow = ease_out(ramp(t, W(40) - .1, .6))
    pulse = 1 + .3 * bump(t, W(41), .05, .4)
    for i in (0, 1, 3, 4):
        x1, y1 = FSLOT[i][0], FSLOT[i][1] - 200
        o.append(thread(hx, hy - 120, x1, y1, 13 * pulse, grow, t, seed=i))
        if grow > .95:
            o.append(PR.glow(x1, y1, 90, .5, "#ffd36b"))
    o.append(thread(hx, hy - 120, FSLOT[2][0], FSLOT[2][1] - 170, 3.5, grow, t, seed=7, flick=ramp(t, W(44) - .1, .2)))
    o.append(fx.sweat(hx - 110, hy - 40, t, W(44), dur=1.2, k=1.0))
    layout.prop("нити внимания", camera.union([hero_box(), (FSLOT[0][0] - 100, hy - 300, FSLOT[4][0] + 100, YF)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 820, 1.0 + .05 * u, 0, t=t)


# ───────────── Миннесота: лаборатория ─────────────
LTY = FLR - 330                # крышка стола лаборатории
LDESK = (640.0, LTY)
LCHAIR = (300.0, FLR - 240)


def lab_room(t):
    """Лаборатория университета: светлая стена в плитку, окно, белая доска с фигурами без букв, полка с колбами."""
    o = [PL.wall("#e3edf2", "#b7c3c9", seed=820)]
    for j in range(-3, 14):
        o.append(line([(j * 110, 200), (j * 110, FLR)], 2, "#cad8df", taper=0, wmin=1, seed=830 + j, op=.7))
    o.append(PL.sky_window(-120, 900, 360, 480, "day", t, 1.0, "#8a9fb5", seed=5))
    o.append(shape(lib.rect_pts(560, 380, 1100, 760), "#fbfdff", "".join([
        shape([(640, 650, 1), (720, 470, 1), (800, 650, 1)], "none", "", w=4, seed=841),
        shape(ellipse_pts(900, 560, 60, 60, 16), "none", "", w=4, seed=842),
        line([(980, 640), (1060, 470)], 4, "#e2453a", taper=0, wmin=1, seed=843)]), w=5, seed=840))
    o.append(shape(lib.rect_pts(560, 760, 1100, 780), "#9aa0aa", "", w=4, seed=844))
    o.append(shape(lib.rect_pts(140, 560, 440, 580), "#9aa0aa", "", w=3.5, seed=850))
    for j, (col, h) in enumerate((("#8fd0ff", 90), ("#b5f0c9", 120), ("#ffd36b", 80), ("#ff9fd0", 110))):
        x = 170 + 70 * j
        o.append(shape([(x - 18, 560 - h, 1), (x + 18, 560 - h, 1), (x + 30, 560, 1), (x - 30, 560, 1)], "#fbfdff",
                       blob(lib.rect_pts(x - 26, 560 - h * .45, x + 26, 560), col, .9), w=3.5, seed=851 + j))
    o.append(PR.houseplant(1120, FLR, .9, t=t, seed=4))
    o.append(PR.desk(LDESK[0], LTY, w=640, depth=100, leg_h=320, seed=31))
    o.append(office_chair(LCHAIR[0] - 20, LCHAIR[1] + 24))
    return o


def subj_box(fg):
    hx, hy = fg["head"]
    return (LCHAIR[0] - 170, hy - 140, LDESK[0] - 20, FLR)


def subject(t, expr="focus", n=None, f=None, head_add=0.0, lean=.12):
    """Испытуемая: девушка в розовом свитере (не Дима), сидит у стола лаборатории."""
    x, hip = LCHAIR[0], LCHAIR[1] - 10
    k = .82
    feet = people.sit_kw(x, hip, k)["feet"]
    n = n or (LDESK[0] - 60, LTY - 30)
    f = f or (LDESK[0] - 150, LTY - 24)

    def mk(arms):
        kk = {"lean_add": lean, "head_add": head_add}
        if arms:
            kk["arms"] = arms
        return people._fig82("stud82", x, hip, k, "sit_desk", t, expr, feet, False, kk)
    return pose.reach(mk, n=n, f=f)


TRI = [("#e2453a", 0), ("#4f7bb0", 90), ("#f2c14e", 180), ("#6f9a5a", 270)]


def puzzle(x, y, k, done=.5, t=0.0):
    """Головоломка-танграм на листе: из четырёх треугольников собран квадрат на done."""
    o = shape(lib.rect_pts(-120, -20, 120, 20), "#fbf8f1", "", w=3, seed=900)
    o = PR.paper(0, 0, 1.0, w=260, h=180, kind="blank", sy=.45, seed=901)
    for i, (col, rot) in enumerate(TRI):
        placed = done * 4 > i
        if placed:
            tri = tf(shape([(0, 0, 1), (-44, -44, 1), (44, -44, 1)], col, "", w=3, seed=910 + i), 0, -14, 1.0, rot)
            o += f'<g transform="translate(0 -4) scale(1 .45)">{tri}</g>'
        else:
            o += tf(shape([(0, 0, 1), (-30, -30, 1), (30, -30, 1)], col, "", w=3, seed=910 + i), 150 + 30 * i, -10 + 6 * i, .8, rot + 20)
    return tf(o, x, y, k)


def sci_cat(x, y, k, t, st, write=0.0, ticks=0.0):
    o = cat(x, y, k, t, st)
    o += things.cat_glasses(x, y, k)
    o += clipboard(x + 130 * k, y - 120 * k, k * 1.3, rot=-10 + 4 * math.sin(t * 9) * write, u=ticks)
    return o


def clipboard(x, y, k, rot=0.0, u=0.0, cross=False):
    o = shape(lib.rrect(-60, -80, 60, 80, 8), "#a8774a", "", w=4, seed=9200)
    o += shape(lib.rect_pts(-48, -64, 48, 72), "#fbf8f1", "", w=3, seed=9201)
    o += shape(lib.rrect(-24, -92, 24, -70, 5), "#9aa0aa", "", w=3, seed=9202)
    for i in range(3):
        if u * 3 > i:
            o += PR.check_mark(-10, -36 + 34 * i, .5, clamp(u * 3 - i), seed=9210 + i)
    return tf(o, x, y, k, rot)


def lab_phone(x, y, k, ring, t):
    o = mini_phone(x + 5 * ring * math.sin(t * 70), y - 70 * k, .55 * k, -70, PR.mix("#1c2233", "#2f9a4a", ring), call_icon(40) if ring > .3 else "")
    return o + ring_arcs(x, y - 70 * k, 90 * k, t, ring)


def frame_s10(t):
    """«В Миннесотском университете людей»: лаборатория; девушка в розовом свитере собирает головоломку на столе;
    кот-учёный в очках у стола пишет в планшете."""
    a, b = T0("s10"), T1("s10")
    o = lab_room(t)
    done = .25 + .5 * ramp(t, a, b - a)
    ph = t * 6
    fg = subject(t, "focus", n=(LDESK[0] - 20 + 20 * math.sin(ph), LTY - 40), f=(LDESK[0] - 110, LTY - 30))
    o.append(puzzle(LDESK[0] - 20, LTY - 40, 1.0, done, t))
    o.append(fg["svg"])
    o.append(lab_phone(LDESK[0] + 230, LTY - 10, 1.0, 0.0, t))
    o.append(sci_cat(930, FLR, .8, t, dict(look=(-.8, -.3), perk=1.0, smile=.3, tail=12 * math.sin(t * 4)), write=1.0, ticks=ramp(t, W(48), .6)))
    o.append(fx.spring_in(PR.star4(830, 300, 26, 1.0), 830, 300, t, W(46)))
    layout.prop("лаборатория", camera.union([subj_box(fg), (LDESK[0] - 320, LTY - 120, 1200, FLR)]))
    u = ease_io(ramp(t, a, b - a))
    zin = 1 - ease_out(ramp(t, a - .05, .45))
    return view("".join(o), 640, 1020, 1.0 + .1 * zin + .05 * u, 0, t=t)


def frame_s11(t):
    """«прерывали посреди задачи»: на «прерывали» на столе звонит телефон, девушка вздрагивает и отрывается от
    недособранной головоломки, тянется к телефону; кот-учёный отмечает."""
    a, b = T0("s11"), T1("s11")
    o = lab_room(t)
    ring = clamp((t - W(49) + .05) / .1)
    grab = ease_out(ramp(t, W(50), .4))
    px, py = LDESK[0] + 230, LTY - 10
    n = (LDESK[0] - 20 + (px - 30 - LDESK[0] + 20) * grab, LTY - 40 - 60 * grab)
    fg = subject(t, "wow" if t > W(49) else "focus", n=n, f=(LDESK[0] - 110, LTY - 30), head_add=-.05 * ring, lean=.12 + .05 * grab)
    o.append(puzzle(LDESK[0] - 20, LTY - 40, 1.0, .5, t))
    o.append(fg["svg"])
    o.append(lab_phone(px, py, 1.15, ring, t))
    o.append(fx.exclaim(fg["head"][0] + 40, fg["head"][1] - 200, t, W(49), dur=1.2, k=1.0))
    o.append(sci_cat(930, FLR, .8, t, dict(look=(-.8, -.4), perk=1.0, smile=.0, tail=12 * math.sin(t * 4)), write=1.0, ticks=.33 + ramp(t, W(51), .4)))
    layout.prop("девушка и звонок", camera.union([subj_box(fg), (px - 120, py - 200, px + 120, py + 20)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(49), 6)
    return view("".join(o) , 600 + dx, 1000 + dy, 1.2 + .05 * u, 0, t=t)


def task_sheet(x, y, k, crosses=0.0, t=0.0):
    """Новая задача — лист с волнистыми строками; на нём появляются красные кресты."""
    o = PR.paper(0, 0, 1.0, w=250, h=190, kind="lines", sy=.5, seed=920)
    for i in range(3):
        u = clamp(crosses * 3 - i)
        if u > 0:
            cx, cy = -70 + 70 * i, -6 + 4 * i
            o += line([(cx - 20 * u, cy - 14 * u), (cx + 20 * u, cy + 14 * u)], 7, RED, taper=0, wmin=1, seed=930 + i)
            o += line([(cx + 20 * u, cy - 14 * u), (cx - 20 * u, cy + 14 * u)], 7, RED, taper=0, wmin=1, seed=935 + i)
    return tf(o, x, y, k)


def frame_s12(t):
    """«и новую они делали хуже, пока думали о старой»: девушка пишет новую задачу, на «хуже» на листе выскакивают
    красные кресты; на «думали» над головой облако с недособранной старой головоломкой; кот-учёный качает головой."""
    a, b = T0("s12"), T1("s12")
    o = lab_room(t)
    ph = t * 12
    fg = subject(t, {"brows": "worry", "mouth": "pressed", "lid": .9, "look": (.6, .7)}, n=(LDESK[0] - 70 + 16 * math.sin(ph), LTY - 36),
                 f=(LDESK[0] - 140, LTY - 30))
    o.append(task_sheet(LDESK[0] + 70, LTY - 40, 1.25, ramp(t, W(56) - .1, .5), t))
    o.append(fg["svg"])
    hx, hy = fg["head"]
    cu = popu(t, W(57), .35)
    if cu > 0:
        o.append(PR.thought_cloud(hx + 110, hy - 330, 1.45 * cu, w=330, h=220, u=1.0, seed=9, dots=1, inner=puzzle(0, 40, 1.6, .5, t)))
    o.append(sci_cat(930, FLR, .8, t, dict(look=(-.8, -.3), perk=.6, smile=.0, tilt=10 * math.sin(t * 5)), write=1.0, ticks=.66 + ramp(t, W(58), .4)))
    o.append(fx.sweat(hx - 90, hy - 40, t, W(56), dur=1.2, k=.9))
    layout.prop("новая задача хуже", camera.union([subj_box(fg), (hx - 120, hy - 420, LDESK[0] + 340, LTY + 20)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(56), 5)
    return view("".join(o), 520 + dx, 930 + dy, 1.32 + .05 * u, 0, t=t)


# ───────────── решение ─────────────
def frame_s13(t):
    """«Поэтому теперь Дима берёт одно дело»: над Димой лампочка-идея; на «берёт» он берёт синюю папку и ставит прямо
    перед собой, остальные дела сдвигает к краю; кот на столе радостно поднимает уши."""
    a, b = T0("s13"), T1("s13")
    take = ease_io(ramp(t, W(64) - .1, .45))
    hd = head_of_front(t)
    p0 = (FSLOT[1][0], FSLOT[1][1] - 200)
    p1 = (FX + 40, hd[1] + 330)
    n = (p0[0] + (p1[0] - p0[0]) * take, p0[1] + (p1[1] - p0[1]) * take)
    held = folder(n[0], n[1] + 220, 1.15 + .1 * take, open_=.3, rot=0)
    o, fig = front_scene(t, "resolve" if t > W(61) + .15 else "calm82", n=n, f=(FSLOT[2][0] + 70, YB - 90), skip=(1,), held=held, ring=0.0,
                         open_=1 - .6 * take, cat_st=dict(look=(-.7, -.4), perk=1.0, smile=.7, tail=16 * math.sin(t * 5),
                                                          legs=.3 * bump(t, W(65), .05, .3)))
    o.append(fx.idea(fig["head"][0] + 10, fig["head"][1] - 240, t, W(61), dur=1.8, k=1.1))
    o.append(fx.sparks(n[0], n[1] - 80, t, W(65), dur=.8, k=1.0, seed=3))
    layout.prop("Дима с одной папкой", camera.union([hero_box(), (n[0] - 140, n[1] - 60, n[0] + 140, n[1] + 240)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560, 820, 1.05 + .05 * u, 0, t=t)


def open_folder_top(x, y, k, lines=1.0):
    """Раскрытая папка сверху: две половины, на правой лист с текстом-полосками."""
    o = shape(lib.rect_pts(-330, -230, 330, 230), "#4f7bb0", "", w=5, seed=1600)
    o += line([(0, -230), (0, 230)], 4, "#3a5f90", taper=0, wmin=1, seed=1601)
    o += shape(lib.rect_pts(-300, -200, -20, 200), "#fbf8f1", "", w=3.5, seed=1602)
    o += shape(lib.rect_pts(20, -200, 300, 200), "#fbf8f1", "".join(
        line([(50, -160 + 36 * i), (50 + 200 * (.7 + .3 * ((i * 3) % 4) / 3), -160 + 36 * i)], 4, "#9aa6b8", taper=0, wmin=1, seed=1610 + i)
        for i in range(int(9 * lines))), w=3.5, seed=1603)
    for i in range(7):
        o += line([(-270, -160 + 40 * i), (-60, -160 + 40 * i)], 4, "#9aa6b8", taper=0, wmin=1, seed=1620 + i)
    return tf(o, x, y, k)


def stamp_tool(x, y, k, rot=0.0):
    o = shape(lib.rrect(-90, -20, 90, 30, 8), "#2f9a4a", "", w=4, seed=1630)
    o += shape(lib.rrect(-60, -60, 60, -20, 8), "#2b2f3a", "", w=4, seed=1631)
    o += shape(lib.rect_pts(-16, -170, 16, -60), "#a8774a", "", w=4, seed=1632)
    o += shape(ellipse_pts(0, -200, 50, 44, 14), "#c96f4a", "", w=4, seed=1633)
    return tf(o, x, y, k, rot)


def frame_s14(t):
    """«и доводит до точки»: вставка сверху — раскрытая папка-отчёт, рука со штампом опускается и на «точки» ставит
    большую зелёную галочку в круге; искры."""
    a, b = T0("s14"), T1("s14")
    o = []
    desk_bg(o)
    o.append(open_folder_top(540, 1000, 1.25, lines=1.0))
    g = W(70)
    down = ease_in_out_hit(t, a, g)
    sx, sy = 700.0, 1010.0
    st_y = sy - 420 * (1 - down) - 30 * bump(t, g, .03, .2)
    if t >= g:
        s_ = popu(t, g, .2)
        o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{150 * s_:.1f}" fill="none" stroke="{GREEN}" stroke-width="16" opacity=".9"/>')
        o.append(PR.check_mark(sx, sy, 2.6 * s_, 1.0, col=GREEN, w=12, seed=1640))
    lift = ease_out(ramp(t, g + .2, .35))
    st_y -= 380 * lift
    o.append(stamp_tool(sx, st_y, 1.5))
    o.append(people.hand_svg("dima", (sx + 120, st_y - 380), (-.5, .6), k=2.6, curl=(.7, .75, .8, .85), spread=.1, thumb=.6, seed=88))
    o.append(fx.sparks(sx, sy - 200, t, g, dur=.8, k=1.3, seed=4))
    layout.prop("папка со штампом", (540 - 420, 1000 - 300, 540 + 420, 1000 + 300))
    dx, dy = fx.shake(t, g, 12)
    return view("".join(o), 540 + dx, 960 + dy, 1.0 + .05 * ease_io(ramp(t, a, b - a)), 0, bg="#c9965f", t=t)


def ease_in_out_hit(t, a, g):
    return ease_io(clamp((t - a) / max(.1, g - a)))


def sticky_big(x, y, k, lines=1.0, rot=-3.0):
    """Большой жёлтый листок: строки дописываются (без букв), у каждой — значок дела."""
    o = shape([(-150, -150, 1), (150, -150, 1), (150, 120), (120, 150, 1), (-150, 150, 1)], "#ffe066",
              blob([(150, 120), (120, 150), (120, 120)], "#e6c440"), w=4.5, seed=1700)
    icons = [lambda: tf(envelope(0, 0, .25, out=0), -110, -78, 1), lambda: tf(phone(0, 0, .25, ring=0), -110, -18, 1),
             lambda: tf(laptop(0, 0, .35, open_=1.0), -110, 46, 1), lambda: tf(sheet_pen(0, 0, .22, write=.3), -110, 110, 1)]
    for i in range(4):
        u = clamp(lines * 4 - i)
        if u <= 0:
            continue
        yy = -100 + 62 * i
        o += icons[i]()
        o += line([(-70, yy), (-70 + 190 * u, yy + 3)], 5, "#3a3a3a", taper=0, wmin=1, seed=1710 + i)
    return tf(o, x, y, k, rot)


def frame_s15(t):
    """«а остальные пишет на листок»: Дима ручкой дописывает на большой жёлтый листок строки со значками остальных
    дел; закрытая папка с галочкой стоит слева; кот у листка смотрит и кивает."""
    a, b = T0("s15"), T1("s15")
    wr = ramp(t, a + .1, W(75) - a)
    sx, sy = 720.0, YB + 10
    pen_pt = (sx - 60 + 180 * ((wr * 4) % 1), sy - 90 + 62 * min(3, int(wr * 4)) - 8 * math.sin(t * 30))
    held = PR.pen(pen_pt[0] + 30, pen_pt[1] - 40, 1.1, rot=-30)
    o = office(t, clock_hm=(11, 30))
    o.append(desk_top())
    fig, top, front = front_dima(t, "focus", (pen_pt[0] + 20, pen_pt[1] - 50), (sx - 200, sy - 40))
    o.append(top)
    o.append(folder(FSLOT[0][0] + 30, FSLOT[0][1], 1.1, open_=0.0, check=1.0))
    o.append(sticky_big(sx, sy - 30, 1.0, lines=wr, rot=-4))
    o.append(held)
    o.append(front)
    o.append(desk_panel())
    o.append(cat(FCAT[0], FCAT[1], .6, t, dict(look=(-.9, .4), perk=1.0, smile=.6, tilt=8 * math.sin(t * 6), tail=14 * math.sin(t * 4))))
    o.append(fx.sparks(sx, sy - 260, t, W(75), dur=.8, k=1.0, seed=6))
    layout.prop("Дима пишет на листок", camera.union([hero_box(), (sx - 170, sy - 190, sx + 170, sy + 130)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620, 830, 1.12 + .05 * u, 0, t=t)


# ───────────── итог ─────────────
def done_folders(t, t0s, x=None, y=None, k=1.0):
    """Три закрытые папки стопкой-веером, у каждой галочка выскакивает в своё время."""
    x = x or FSLOT[0][0] + 90
    y = y or FSLOT[0][1]
    o = []
    cols = ("#4f7bb0", "#c96f4a", "#6f9a5a")
    for i in range(3):
        o.append(folder(x + 115 * i, y + 4 * i, 1.0 * k, open_=0.0, col=cols[i], check=popu(t, t0s[i], .3), seed=i * 10))
    return "".join(o)


def frame_s16(t):
    """«К обеду три дела закрыты»: часы на стене — 12 (вздрагивают на «обеду»); три папки с галочками (галочки на
    «три», «дела», «закрыты»), лист со списком остальных; Дима откидывается довольный, кот радуется."""
    a, b = T0("s16"), T1("s16")
    o = office(t, clock_hm=(12, 0), clock_pop=bump(t, W(77), .03, .35))
    o.append(desk_top())
    rel = ease_out(ramp(t, W(80) - .1, .4))
    fig, top, front = front_dima(t, "proud82" if rel > .3 else "calm82", (FX + 240, YB - 220 - 120 * rel), (FX - 200, YB - 220 - 120 * rel),
                                 lean=-.05 * rel)
    o.append(top)
    o.append(done_folders(t, (W(78), W(79), W(80))))
    o.append(sticky_big(870, YB - 10, .6, lines=1.0, rot=6))
    o.append(front)
    o.append(desk_panel())
    o.append(cat(FCAT[0], FCAT[1] - 60 * bump(t, W(80), .05, .3), .6, t, dict(look=(-.8, -.3), perk=1.0, smile=1.0,
                                                                         tail=18 * math.sin(t * 5))))
    o.append(fx.sparks(FSLOT[1][0] + 60, YB - 300, t, W(80), dur=.9, k=1.3, seed=7))
    o.append(fx.exclaim(1030 + 120, 300, t, W(77), dur=.8, k=.8, col=GREEN))
    layout.prop("три закрытых дела", camera.union([hero_box(), (FSLOT[0][0] - 100, YB - 260, FCAT[0] + 140, YF)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620, 790, .98 + .05 * u, 0, t=t)


def frame_s17(t):
    """«а кот сидит на листке с остальными»: крупно стол — жёлтый листок со списком; кот запрыгивает и усаживается прямо
    на него, на «листке» довольно жмурится, сердечко; Дима за ним улыбается."""
    a, b = T0("s17"), T1("s17")
    o = office(t, clock_hm=(12, 2))
    o.append(desk_top())
    fig, top, front = front_dima(t, "laugh82", (FX + 200, YB - 90), (FX - 120, YB - 90))
    o.append(top)
    o.append(done_folders(t, (-9, -9, -9), x=FSLOT[0][0] - 60, k=.9))
    sx, sy = 820.0, YB + 30
    o.append(sticky_big(sx, sy, 1.0, lines=1.0, rot=-4))
    o.append(front)
    o.append(desk_panel())
    land = W(83)
    j = ease_io(ramp(t, a, land - a))
    x = FCAT[0] + (sx - FCAT[0]) * j
    y = FCAT[1] + (sy + 60 - FCAT[1]) * j - 200 * math.sin(math.pi * j)
    sit = t >= land
    o.append(cat(x, y, .75, t, dict(look=(.1, .2) if sit else (-.7, .2), legs=0.0 if sit or j <= 0 else 1.0, perk=1.0, smile=.9,
                                    blink=.8 * ramp(t, W(85), .3), tail=18 * math.sin(t * 4))))
    o.append(fx.heart(sx + 150, sy - 330, t, W(85), dur=1.4, k=.9))
    layout.prop("кот на листке", camera.union([hero_box(), (sx - 200, sy - 320, sx + 200, sy + 160)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 860, 1.12 + .05 * u, 0, t=t)


# ───────────── призыв ─────────────
def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если ты тоже весь день начинаешь и ничего не заканчиваешь»: офис, Дима спокойно печатает одно дело, три папки
    с галочками рядом; кот на листке машет лапой зрителю на «начинаешь», искры на «заканчиваешь»."""
    a, b = T0("s19"), T1("s19")
    o = office(t, clock_hm=(12, 10))
    o.append(desk_top())
    ph = t * 10
    fig, top, front = front_dima(t, "calm_smile", (FX + 160 + 14 * math.sin(ph), YB - 70), (FX - 60 + 12 * math.sin(ph + 1.3), YB - 70))
    o.append(top)
    o.append(laptop(FX + 60, YB + 70, 1.15, open_=1.0, t=t))
    o.append(done_folders(t, (-9, -9, -9), x=FSLOT[0][0] - 70, k=.85))
    sx, sy = 880.0, YB + 30
    o.append(sticky_big(sx, sy, .9, lines=1.0, rot=-4))
    o.append(front)
    o.append(desk_panel())
    wave = ramp(t, W(95) - .2, .3)
    o.append(cat(sx, sy + 50, .75, t, dict(look=(0, .1), perk=1.0, smile=1.0, paw=.8 * wave, paw_dx=.2 * math.sin(t * 12) * wave,
                                         tail=18 * math.sin(t * 4))))
    o.append(fx.sparks(sx, sy - 340, t, W(99), dur=.9, k=1.0, seed=9))
    layout.prop("Дима и кот на листке", camera.union([hero_box(), (sx - 200, sy - 320, sx + 200, sy + 160)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 840, 1.08 + .05 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
