"""Рилс 161 «Уборка в другой комнате» — Лиза от первого лица (batch_20.md). frame(t) → SVG 1080×1920.

Хук: якорь «НАЧАЛА: КУХНЯ / ЗАКОНЧИЛА: / ШКАФ» кеглем 110 с кадра 0; Лиза трёт тарелку губкой у мойки, пена летит,
влёт hook_cam на «кухню»; на «а через час» — спальня, из шкафа летят вещи. Дальше цепочка склеек: чашка, носок на полу,
носок в руке, шкаф светится; кухня в посуде и спальня в вещах; вещи тянут стрелками в свои комнаты; корзина — вещи
падают в неё, Лиза остаётся на кухне; кухня блестит, таймер «5:00» у корзины; «КОТ»; петля — носок выглядывает из корзины.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import liza_scenes as lz  # noqa: E402
import series as sr  # noqa: E402
from liza_scenes import GREEN, ORANGE, RED, YEL, bump, clamp, ease_out, pop  # noqa: E402

sr.setup(HERE)
sr.SHAKE = 2.0
lz.SWAY = 3.4
lz.PARALLAX = 1800
sr.JUMP_Z = 1.0                                # толчок-склейка сдвигом вбок, без отхода: Лиза не мельчает ниже 45 %
sr.JUMP_DX = 25                                # сдвиг толчка вдвое меньше: панель не подходит к краю
F = sr.find
L = sr.line_start
S, E = sr.S, sr.E
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("кухню")) + 0.05, 3)
HY = 620
T_ANCHOR = E(sr.line_end(1)) + 0.2


def C(i):
    return S(i) - 0.06


def foam(x, y, t, a=1.0, n=7):
    """Пена от губки: пузыри разлетаются вверх."""
    o = []
    for k in range(n):
        u = (t * 1.6 + k / n) % 1.0
        o.append(f'<circle cx="{x + 70 * math.sin(k * 2.1 + t * 3) * u:.0f}" cy="{y - 160 * u:.0f}" r="{10 + 8 * (k % 3)}" fill="#ffffff" '
                 f'stroke="#bfe0ff" stroke-width="4" opacity="{a * (1 - u):.2f}"/>')
    return "".join(o)


def plate(x, y, s=1.0, rot=0.0, dirt=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})"><ellipse rx="110" ry="40" fill="#e8edf3" stroke="#9aa6b8" stroke-width="7"/>'
            f'<ellipse rx="64" ry="20" fill="#d7dde6"/><circle cx="-30" cy="-4" r="12" fill="#a8763a" opacity="{dirt:.2f}"/>'
            f'<circle cx="26" cy="6" r="9" fill="#a8763a" opacity="{dirt:.2f}"/></g>')


def sponge_hand(x, y, t):
    """Кисть с губкой трёт тарелку."""
    wx = 40 * math.sin(t * 14)
    return (f'<g transform="translate({x + wx:.0f} {y:.0f}) rotate({8 * math.sin(t * 14):.1f})"><rect x="-50" y="-34" width="100" height="56" rx="12" fill="{YEL}"/>'
            f'<rect x="-50" y="12" width="100" height="18" rx="8" fill="#3ddc84"/></g>')


def p_hook(t, t0, t1):
    """Кадр 0: Лиза у мойки трёт тарелку губкой, пена летит, гора посуды дрожит."""
    hx = 262 + 6 * math.sin(t * 5)
    hand = (hx + 200 * 1.3, HY + 330 * 1.3)
    o = [sr.defs(), lz.kitchen(t, 1.0), lz.dust(t, 1),
         lz.liza(hx, HY, 1.3, t, "focused", "hands", look=(0.7, 0.6), seed=1.0, shade=0.42, hands=[(-150, 430), (200 + 30 * math.sin(t * 14), 330)],
                 talk=lz.talk(t)),
         plate(hand[0] + 20, hand[1] + 40, 1.1, 6 * math.sin(t * 7)), sponge_hand(hand[0], hand[1] + 10, t), foam(hand[0], hand[1] - 20, t),
         "".join(plate(820 + 20 * (k % 2), 1180 - k * 46, 0.9, 4 * math.sin(t * 9 + k)) for k in range(5))]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, HY - 127 * 1.3 - 5)


def p_closet(t, t0, t1):
    """«а через час разбираю шкаф в спальне»: спальня, дверцы шкафа распахиваются, вещи летят на пол дугами."""
    sp = clamp((t - t0) / 1.2)
    hands = [(-150 + 40 * math.sin(t * 9), 300 + 60 * math.sin(t * 9)), (200, 260 + 50 * abs(math.sin(t * 7)))]
    return lz.stage(t, t0, t1, "closet", "shock", (0.8, 0.2), x=290, y=590, pose="hands", hands=hands, z=(0.92, 1.02), fx=540, fy=455, sy=478,
                    punches=[(S(F("шкаф")), 0.06)], bg=lz.closet(t, sp, 1.0))


def p_mug(t, t0, t1):
    """«Несла чашку в комнату»: Лиза идёт с чашкой у груди, пар над чашкой, комната едет."""
    hx = 380 + 60 * clamp((t - t0) / 0.9)
    mug = lz.mug(hx + 170, 1000 - 22 * abs(math.sin(t * 7)), 1.4, "#e0574a", 1.0, t)
    return lz.stage(t, t0, t1, "home", "neutral", (0.9, 0.1), x=hx, y=590, pose="hands", hands=[(-60, 330), (110, 320)], walk=t * 2.2,
                    front=mug, z=(0.92, 1.02), dx=0.6, punches=[(S(F("чашку")), 0.05)])


def p_sock(t, t0, t1):
    """«Увидела носок»: розовый носок на полу, вокруг вспыхивает кольцо, Лиза смотрит вниз."""
    a = clamp(pop(t, S(F("носок")), 0.3))
    ring = (f'<circle cx="760" cy="1180" r="{190 + 40 * math.sin(t * 9):.0f}" fill="none" stroke="{YEL}" stroke-width="12" opacity="{0.8 * a:.2f}"/>'
            + lz.sock(760, 1170 - 50 * abs(math.sin(t * 6)) * a, 1.5 + 0.2 * bump(t, S(F("носок")), 0.4), 70 + 14 * math.sin(t * 6)))
    return lz.stage(t, t0, t1, "home", "curious", (0.6, 0.8), x=330, y=590, extra=ring, z=(1.02, 0.92), dx=-0.5, punches=[(S(F("носок")), 0.06)])


def p_carry(t, t0, t1):
    """«Понесла носок»: Лиза идёт, носок в поднятой руке болтается; рука ничем не закрыта."""
    hx = 300 + 90 * clamp((t - t0) / 0.9)
    up = (-120, -80)
    sock = lz.sock(hx + up[0] * 1.3, 590 + up[1] * 1.3 - 90, 0.85, 180 + 35 * math.sin(t * 9))
    return lz.stage(t, t0, t1, "home", "focused", (0.9, 0.0), x=hx, y=590, pose="hands", hands=[up, (180, 330)], walk=t * 2.4,
                    extra=sock, z=(0.92, 1.02), dx=0.6, punches=[(S(F("Понесла")), 0.05)])


def p_wardrobe(t, t0, t1):
    """«Увидела шкаф»: дверца шкафа приоткрывается, оттуда свет, Лиза замирает."""
    op = 0.15 + 0.5 * ease_out(clamp((t - S(F("шкаф", 2))) / 0.5))
    glow = f'<ellipse cx="860" cy="760" rx="{300 * op:.0f}" ry="420" fill="{YEL}" opacity="{0.35 * op:.2f}"/>'
    return lz.stage(t, t0, t1, "closet", "wide", (0.9, 0.0), x=325, y=590, extra_back=glow, bg=lz.closet(t, 0.0, op), z=(0.92, 1.02), dx=0.5,
                    punches=[(S(F("шкаф", 2)), 0.06)])


def p_dirty(t, t0, t1):
    """«Кухня грязная»: гора посуды качается, крошки, муха кружит."""
    fly = f'<g transform="translate({760 + 120 * math.cos(t * 6):.0f} {820 + 60 * math.sin(t * 9):.0f})"><circle r="10" fill="#14121a"/>' \
          f'<ellipse cx="-8" cy="-10" rx="10" ry="6" fill="#ffffff" opacity=".6"/><ellipse cx="8" cy="-10" rx="10" ry="6" fill="#ffffff" opacity=".6"/></g>'
    stack = "".join(plate(820 + 20 * (k % 2), 1180 - k * 46, 0.9, 6 * math.sin(t * 8 + k)) for k in range(6))
    return lz.stage(t, t0, t1, "kitchen", "sad", (0.8, 0.5), x=325, y=590, extra=stack + fly, z=(0.92, 1.02), dx=0.5,
                    punches=[(S(F("грязная")), 0.06)])


def p_bedroom(t, t0, t1):
    """«Спальня теперь тоже»: в спальне вещи на полу, ещё одна вылетает из шкафа."""
    return lz.stage(t, t0, t1, "closet", "tired", (0.8, 0.3), x=325, y=590, head_drop=0.2, bg=lz.closet(t, 0.6 + 0.4 * clamp((t - t0) / 0.8), 1.0),
                    z=(1.04, 0.98), dx=-0.5, punches=[(S(F("тоже")), 0.06)])


def arrow(x0, y0, x1, y1, t, col, a=1.0):
    """Пунктирная стрелка, бегущая от вещи к её комнате."""
    ang = math.atan2(y1 - y0, x1 - x0)
    hx, hy = x1 - 34 * math.cos(ang - 0.5), y1 - 34 * math.sin(ang - 0.5)
    hx2, hy2 = x1 - 34 * math.cos(ang + 0.5), y1 - 34 * math.sin(ang + 0.5)
    return (f'<g opacity="{a:.2f}"><path d="M{x0:.0f},{y0:.0f} L{x1:.0f},{y1:.0f}" stroke="{col}" stroke-width="10" stroke-dasharray="26 16" '
            f'stroke-dashoffset="{-t * 140:.0f}" stroke-linecap="round"/><path d="M{x1:.0f},{y1:.0f} L{hx:.0f},{hy:.0f} L{hx2:.0f},{hy2:.0f} Z" fill="{col}"/></g>')


def p_call(t, t0, t1):
    """«Каждая вещь не на месте зовёт в свою комнату»: чашка, носок, книга, у каждой стрелка в свой край; Лизу дёргает то туда, то сюда."""
    tz = S(F("зовёт"))
    items = [(lz.mug(700, 560, 0.95, "#e0574a"), (770, 560), (990, 340), ORANGE, 0.0),
             (lz.sock(790, 1010, 1.0, 60), (820, 1010), (1000, 1220), "#ff7fb0", 0.25),
             ('<g transform="translate(690 800) rotate(-12) scale(1.45)"><rect x="-70" y="-50" width="140" height="100" rx="8" fill="#3d5fe0"/>'
              '<rect x="-70" y="-50" width="20" height="100" fill="#26346a"/></g>', (800, 800), (1000, 760), "#9cc0ff", 0.5)]
    o = []
    for svg, (x0, y0), (x1, y1), col, d in items:
        a = clamp(pop(t, t0 + 0.1 + d, 0.3))
        wig = 20 * math.sin(t * 10 + d * 9) * a
        o.append(f'<g transform="translate({wig:.1f} {-14 * abs(math.sin(t * 7 + d * 5)) * a:.1f})">' + svg + '</g>')
        o.append(arrow(x0 + 40, y0, x1 - 40, y1, t, col, a * (0.6 + 0.4 * bump(t, tz, 0.5))))
    look = (0.9 * math.sin(t * 5), 0.3 * math.cos(t * 5))
    return lz.stage(t, t0, t1, "home", "panic", look, x=345 + 18 * math.sin(t * 6), y=590, extra="".join(o), z=(1.0, 1.05), dx=0.5,
                    punches=[(tz, 0.06)])


def p_basket(t, t0, t1):
    """«Теперь у меня корзина»: корзина выпрыгивает на пол кухни, Лиза показывает на неё."""
    a = clamp(pop(t, S(F("корзина")) - 0.05, 0.35))
    b = (f'<g transform="translate(0 {-260 * (1 - ease_out(a)):.0f}) rotate({6 * math.sin(t * 6) * a:.1f} 780 1170)" opacity="{clamp(a * 2):.2f}">' + lz.basket(780, 1170, 1.35 + 0.12 * bump(t, S(F("корзина")), 0.4), 0.0) + '</g>')
    return lz.stage(t, t0, t1, "kitchen", "smirk", (0.8, 0.6), x=340, y=590, pose="hands", hands=[(-150, 430), (220, 300 + 30 * math.sin(t * 6))],
                    front=b, z=(0.92, 1.02), dx=0.5, punches=[(S(F("корзина")), 0.06)])


def p_drop(t, t0, t1):
    """«Всё чужое кладу в неё и не ухожу из комнаты»: чашка, носок, книга по дуге падают в корзину; корзина пухнет."""
    cols = ["#ff7fb0", "#e0574a", "#3d5fe0", YEL]
    o = []
    n_in = 0
    for k in range(4):
        st = t0 + 0.15 + k * 0.45
        v = clamp((t - st) / 0.45)
        if v >= 1:
            n_in += 1
            continue
        if v <= 0:
            continue
        x = 520 + (780 - 520) * v
        y = 740 + (1040 - 740) * v - 300 * math.sin(math.pi * v)
        o.append(f'<rect x="{x - 70:.0f}" y="{y - 42:.0f}" width="140" height="84" rx="22" fill="{cols[k]}" transform="rotate({v * 360:.0f} {x:.0f} {y:.0f})"/>')
    stay = clamp(pop(t, S(F("ухожу")), 0.3))
    pin = (f'<g transform="translate(150 1290) scale({0.8 + 0.2 * ease_out(stay):.2f})" opacity="{stay:.2f}"><ellipse rx="170" ry="34" fill="{GREEN}" opacity=".35"/>'
           f'<ellipse rx="170" ry="34" fill="none" stroke="{GREEN}" stroke-width="8"/></g>') if stay > 0 else ""
    hands = [(-150, 430), (200 + 40 * abs(math.sin(t * 6)), 260 + 60 * abs(math.sin(t * 6)))]
    return lz.stage(t, t0, t1, "kitchen", "focused", (0.8, 0.6), x=325, y=590, pose="hands", hands=hands, extra_back=pin,
                    front=lz.basket(780, 1170, 1.35 + 0.08 * bump(t, t0 + 0.6 + 0.45 * max(0, n_in - 1), 0.3), 0.25 * n_in) + "".join(o),
                    z=(1.02, 0.92), dx=-0.5, punches=[(S(F("кладу")), 0.05), (S(F("ухожу")), 0.05)])


def p_clean(t, t0, t1):
    """«Кухня чистая»: кухня блестит, тарелки стопкой чистые, Лиза довольна."""
    stack = "".join(plate(820, 1180 - k * 40, 0.9, 0, 0.0) for k in range(4))
    return lz.stage(t, t0, t1, "kitchen_clean", "smirk", (0.8, 0.3), x=350, y=590, extra=stack + lz.sparkle(860, 980, 40, t, 2.0),
                    z=(0.92, 1.02), dx=0.5, punches=[(S(F("чистая")), 0.06)], extra_back=sr.rays(820, 900, t, GREEN, 0.12))


def p_five(t, t0, t1):
    """«Корзину разберу потом, за пять минут»: у корзины таймер «05:00», корзина покачивается."""
    tf = S(F("пять"))
    a = clamp(pop(t, tf - 0.2, 0.3))
    tm = (f'<g transform="translate(790 720) scale({0.7 + 0.3 * ease_out(a):.2f})" opacity="{a:.2f}">'
          + lz.timer_ring(0, 0, 150, t, tf + 0.3, 5 * 60, 30) + '</g>') if a > 0 else ""
    bk = f'<g transform="rotate({6 * math.sin(t * 5):.1f} 780 1170)">' + lz.basket(780, 1170, 1.35, 1.0) + '</g>'
    return lz.stage(t, t0, t1, "kitchen_clean", "smirk", (0.8, 0.4), x=345, y=590, front=bk + tm, z=(1.02, 0.92), dx=-0.5,
                    extra_back=sr.rays(790, 760, -t * 1.6, YEL, 0.08 * a),
                    punches=[(tf, 0.06)])


def p_loop(t, t0, t1):
    """Петля: «Носок? Он в корзине. Ждёт.» — из корзины выглядывает носок и качается; кухня чистая, как в хуке, только без посуды."""
    tw = S(F("Ждёт"))
    peek = ease_out(clamp((t - t0 - 0.1) / 0.4))
    sock = lz.sock(800, 1060 - 170 * peek - 25 * abs(math.sin(t * 5)), 1.0, 28 * math.sin(t * 5) + 15 * bump(t, tw, 0.5))
    bk = f'<g transform="rotate({5 * math.sin(t * 4.5):.1f} 780 1170)">' + sock + lz.basket(780, 1170, 1.35 + 0.06 * bump(t, tw, 0.4), 1.0) + '</g>'
    glow = sr.rays(790, 1060, t * 2.2, GREEN, 0.10 + 0.08 * bump(t, tw, 0.5))   # корзина светится: вещь на месте
    return lz.stage(t, t0, t1, "kitchen_clean", "smirk", (0.8, 0.6), x=325, y=590, front=bk + sr.confetti(t, tw, 60), extra_back=glow, z=(0.92, 1.02), dx=-0.3,
                    punches=[(S(F("корзине")), 0.05), (tw, 0.05)])


def _plan():
    return [
        (0.0, C(F("а"))), (C(F("а")), C(L(2))), (C(L(2)), C(F("Увидела"))), (C(F("Увидела")), C(F("Понесла"))),
        (C(F("Понесла")), C(F("Увидела", 2))), (C(F("Увидела", 2)), C(L(3))), (C(L(3)), C(F("Спальня"))), (C(F("Спальня")), C(L(4))),
        (C(L(4)), C(L(5))), (C(L(5)), C(F("Всё"))), (C(F("Всё")), C(L(6))), (C(L(6)), C(F("Корзину"))), (C(F("Корзину")), C(L(7))),
        (C(L(7)), C(L(8))), (C(L(8)), DURATION)]


FNS = [p_hook, p_closet, p_mug, p_sock, p_carry, p_wardrobe, p_dirty, p_bedroom, p_call, p_basket, p_drop, p_clean, p_five,
       lambda t, a, b: lz.kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), "kitchen_clean", beats=(S(F("убираешь")), S(F("ничего")))), p_loop]
PLAN = [(a, b, fn) for (a, b), fn in zip(_plan(), FNS)]
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("кухню"): GREEN, F("час"): ORANGE, F("шкаф"): RED, F("чашку"): ORANGE, F("носок"): ORANGE, F("шкаф", 2): RED,
        F("грязная"): RED, F("тоже"): RED, F("зовёт"): ORANGE, F("корзина"): GREEN, F("ухожу"): GREEN, F("чистая"): GREEN,
        F("пять"): GREEN, F("КОТ"): ORANGE, F("ничего"): RED, F("корзине"): GREEN}
SUBS = lz.no_solo(sr.chunks(DURATION, KEYS, solo=True))


def overlay(t):
    return sr.anchor(t, [[("НАЧАЛА: ", "#ffffff"), ("КУХНЯ", GREEN)], [("ЗАКОНЧИЛА:", "#ffffff")], [("ШКАФ", RED)]], E(sr.line_end(1)),
                     hits=(HOOK_HIT,), y0=156, size=110, dy=110)


JUMPS = sr.jump_cuts(PLAN)
JUMPS.pop(1, None)
JUMPS[len(PLAN) - 2] = [S(F("тоже", 2)) - 0.06]
JUMPS[len(PLAN) - 1] = [S(F("Он")) - 0.06]
_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay, JUMPS)


def frame(t):
    """Под якорем хука тряска камеры слабее: макушка Лизы не заходит под якорь и не опускается ниже 45 % кадра."""
    ramp = min(1.0, max(0.0, (t - T_ANCHOR) / 0.4))      # после якоря тряска и покачивание разгоняются за 0,4 с, без скачка
    lz.SWAY = 2.6 + 0.8 * ramp                           # под якорем покачивание мягче: голова не заходит под надпись
    sr.SHAKE = 1.3 + ramp * (2.6 - 1.8 * max([0.0] + [min(1.0, (t - a + 0.3) / 0.3, (b + 0.3 - t) / 0.3)
                                              for a, b in [(24.6, 25.2), (26.2, 26.9), (29.7, 30.7)]]))
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "губка скрипит"), ("keyboard_soft", 0.5, "тарелка звякнула"),
         ("fast_glitch", HOOK_HIT, "«кухню» — удар камерой"), ("riser", S(F("спальне")), "интрига с 0 с: пик на «в спальне»"),
         ("swoosh", c[0], "склейка: спальня"), ("oof", S(F("шкаф")), "дверцы шкафа"), ("typing", S(F("шкаф")) + 0.3, "вещи летят"),
         ("fast_whoosh", c[1], "чашка"), ("keyboard_soft", S(F("чашку")), "чашка звякнула"),
         ("swoosh", c[2], "носок"), ("level_up", S(F("носок")), "носок вспыхнул"),
         ("fast_whoosh", c[3], "понесла носок"), ("keyboard_soft", S(F("носок", 2)), "шаги"),
         ("swoosh_deep", c[4], "шкаф"), ("shock", S(F("шкаф", 2)), "шкаф светится"),
         ("fast_whoosh", c[5], "кухня грязная"), ("oof", S(F("грязная")), "посуда качается"),
         ("swoosh", c[6], "спальня"), ("fast_glitch", S(F("тоже")), "вещь вылетела"),
         ("swoosh_deep", c[7], "вещи зовут"), ("keyboard_soft", c[7] + 0.15, "чашка"), ("keyboard_soft", c[7] + 0.4, "носок"),
         ("shock", S(F("зовёт")), "стрелки тянут"),
         ("fast_whoosh", c[8], "корзина"), ("level_up", S(F("корзина")), "корзина выпрыгнула"),
         ("swoosh", c[9], "кладу в корзину"), ("typing", c[9] + 0.3, "вещи падают"), ("keyboard_soft", c[9] + 0.8, "ещё вещь"),
         ("oof", S(F("ухожу")), "«не ухожу» — стою"),
         ("swoosh_deep", c[10], "кухня чистая"), ("level_up", S(F("чистая")), "блеск"),
         ("fast_whoosh", c[11], "таймер"), ("typing", S(F("пять")), "таймер 5:00"),
         ("swoosh", c[12], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("ничего")), "кот запрыгнул"),
         ("fast_whoosh", c[13], "петля: корзина"), ("keyboard_soft", S(F("Носок")), "носок выглядывает"), ("level_up", S(F("Ждёт")), "носок ждёт, конфетти")]
    for j in sorted(x for js in JUMPS.values() for x in js):       # толчок камеры внутри длинного плана — свой звук, если рядом тихо
        if min(abs(a - j) for _, a, _ in s) > 0.5:
            s.append(("swoosh", j, "толчок камеры"))
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
