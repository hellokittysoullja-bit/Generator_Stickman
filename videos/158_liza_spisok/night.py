"""Рилс 158 «Список на три страницы» — Лиза от первого лица (batch_20.md). frame(t) → SVG 1080×1920.

Хук: якорь «СПИСОК НА / 3 СТРАНИЦЫ / 0 СДЕЛАНО» кеглем 110 с кадра 0; Лиза за столом пишет список цветной ручкой,
старые листы комками летят мимо, на «третий» — плашка «3-Й РАЗ» на листе, влёт hook_cam на «третий». Дальше: стикеры
шлёпаются на лист, «СДЕЛАНО: 0», три листа веером, маркеры, стикеры по цветам на стене, вечер — список растёт, всё
красное, утро — три пункта и стикер «ПОТОМ», три галочки и конфетти, «КОТ», петля: тот же лист в стикерах.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import liza_scenes as lz  # noqa: E402
import series as sr  # noqa: E402
from liza import SKIN, TOP_SH  # noqa: E402
from liza_scenes import GREEN, ORANGE, RED, YEL, PANEL, bump, clamp, ease_out, pop, txt  # noqa: E402

sr.setup(HERE)
sr.SHAKE = 2.0
sr.JUMP_Z = 1.0                                # толчок-склейка сдвигом вбок, без отхода: Лиза не мельчает ниже 45 %
sr.JUMP_DX = 25                                # сдвиг толчка вдвое меньше: панель не подходит к краю
F = sr.find
L = sr.line_start
S, E = sr.S, sr.E
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("третий")) + 0.05, 3)
ITEMS = ["Отчёт Ане", "Корм коту", "К врачу", "Спортзал", "Письма", "Звонок маме", "Налоги", "Курс Excel",
         "Помыть окна", "Подарок Оле", "Паспорт", "Почта", "Йога", "Портфолио"]     # кегль 52: каждая строка в одну строку листа
TOP3 = ["Отчёт Ане", "Звонок маме", "К врачу"]
REST = ["Спортзал", "Налоги", "Курс Excel", "Помыть окна", "Подарок Оле", "Паспорт"]
FAN = [["Отчёт Ане", "Корм", "Письма", "Налоги", "Йога"], ["Врач", "Окна", "Паспорт", "Почта", "Спорт"], ["Маме", "Курс", "Оле", "Сайт", "Банк"]]
RH = 52 * 1.75
HY = 620                                   # центр головы Лизы в хуке: макушка под якорем, Лиза ≥ 45 % кадра


def C(i):
    return S(i) - 0.06


def hand_pen(x, y, t, col="#3d5fe0", write=True):
    """Кисть с ручкой поверх листа: ручка ходит строкой, пока пишет."""
    wx = 26 * math.sin(t * 16) if write else 0.0
    return (lz.pen(x + wx + 30, y - 40, 0.9, col, 25) + f'<circle cx="{x + wx:.0f}" cy="{y:.0f}" r="{27 * 1.3:.0f}" fill="{TOP_SH}"/>'
            f'<circle cx="{x + wx + 12:.0f}" cy="{y + 10:.0f}" r="{23 * 1.3:.0f}" fill="{SKIN}"/>')


def deco(t, t0, n=5, x=PANEL[0], y=PANEL[1], w=PANEL[2], h=PANEL[3], dt=0.12):
    """Стикеры и сердечки по краям листа шлёпаются по очереди с t0."""
    spots = [(x + 40, y + 30, YEL, -12), (x + w - 50, y + 60, lz.PINK, 10), (x + w - 40, y + h - 70, "#7fe0a8", -8),
             (x + 30, y + h - 110, "#8fc2ff", 14), (x + w / 2, y + 10, "#ffb066", 4), (x + 20, y + h / 2, lz.PINK, -6)]
    return "".join(lz.sticker(sx, sy, 0.75, c, r, clamp((t - t0 - k * dt) / 0.22)) for k, (sx, sy, c, r) in enumerate(spots[:n]))


def balls(t):
    """Скомканные прошлые списки летят мимо дугами с кадра 0 (переписала в третий раз — два первых в мусор)."""
    o = []
    for k, (t0, x0, x1, y0) in enumerate([(-0.25, 1150, 640, 380), (0.35, -80, 520, 300), (0.95, 1160, 700, 420), (1.6, -60, 480, 340)]):
        u = (t - t0) / 0.9
        if not 0 <= u <= 1:
            continue
        x = x0 + (x1 - x0) * u
        y = y0 - 260 * math.sin(math.pi * u) + 700 * u * u
        o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({u * 540 + k * 70:.0f})"><circle r="62" fill="#f6f0e2"/>'
                 '<path d="M-40,-10 l30,18 l14,-34 l30,26 M-30,30 l26,-14 l24,22" stroke="#c9bfa8" stroke-width="7" fill="none"/></g>')
    return "".join(o)


def p_hook(t, t0, t1):
    """Лиза за столом пишет список цветной ручкой; на «третий» — плашка «3-Й РАЗ», мимо летят скомканные листы."""
    x, y, w, h = 440, 560, 520, 740
    ta = 0.0

    def shown(k):
        return clamp((t - ta - k * 0.32) / 0.3) if k > 1 else 1.0
    pap = lz.paper(x, y, w, h, t, ITEMS[:8], shown, name="hookp")
    k = min(7, int(max(0.0, t - ta) / 0.32))
    badge_a = clamp(pop(t, HOOK_HIT, 0.25))
    badge = (f'<g transform="translate({x + w - 120} {y + 20}) rotate(10) scale({1.4 - 0.4 * ease_out(badge_a):.3f})" opacity="{badge_a:.2f}">'
             f'<rect x="-120" y="-50" width="240" height="100" rx="24" fill="{RED}"/>' + txt(0, 22, "3-Й РАЗ", 54, "#ffffff", 900) + '</g>') if badge_a > 0 else ""
    o = [sr.defs(), lz.home(t), lz.dust(t, 1),
         lz.liza(285 + 6 * math.sin(t * 5), HY, 1.35, t, "focused", "hands", look=(0.8, 0.5), seed=1.0, shade=0.42,
                 hands=[(-150, 430), (200, 330)], talk=lz.talk(t)),
         lz.table(1240), pap, hand_pen(285 + 200 * 1.35, HY + 330 * 1.35, t, ["#d64545", "#3d5fe0", "#1f8a5a"][k % 3]), badge, balls(t)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, HY - 127 * 1.35 - 5)


def p_pretty(t, t0, t1):
    """«красивее»: заголовок маркером, стикеры шлёпаются по краям листа, Лиза любуется."""
    x, y, w, h = PANEL
    pap = lz.paper(x + 20, y, w - 40, h, t, ITEMS[:9], title="МОИ ДЕЛА ♥", name="pretty", rot=0)
    sp = "".join(lz.sparkle(x + 60 + 110 * k, y + 60 + (k % 2) * 30, 22, t, k) for k in range(5))
    return lz.side(t, t0, t1, pap + deco(t, t0 + 0.05, 6) + sp, "home", "smirk", (0.8, 0.2), (1.0, 0.88), -0.6,
                   [(S(F("красивее")) + 0.1, 0.05)], hero_y=620, fy=455)


def p_zero(t, t0, t1):
    """«и не сделала ни одного!»: внизу листа красное «СДЕЛАНО: 0», крестики прыгают."""
    x, y, w, h = PANEL
    pap = lz.paper(x, y, w, h - 220, t, ITEMS[:8], name="zero", rot=1)
    tz = S(F("ни")) - 0.05
    a = clamp(pop(t, tz, 0.25))
    sc = 1.3 - 0.3 * ease_out(a) + 0.12 * bump(t, S(F("одного")), 0.4)
    zero = (f'<g transform="translate({x + w / 2} {y + h - 90}) scale({sc:.3f})" opacity="{a:.2f}">'
            f'<rect data-ck="panel" data-n="zerop" x="-270" y="-80" width="540" height="160" rx="30" fill="#3a1a22" stroke="{RED}" stroke-width="8"/>'
            + txt(0, 30, "СДЕЛАНО: 0", 76, RED, 900) + '</g>') if a > 0 else ""
    cr = "".join(lz.cross_mark(x + w - 70, y + 40 + RH * (k + 0.5), 26, clamp(pop(t, tz + 0.05 * k, 0.2))) for k in range(8))
    return lz.side(t, t0, t1, pap + cr + zero, "home", "shock" if t > tz else "curious", (0.7, 0.4), (0.9, 1.04), 0.5,
                   [(S(F("одного")), 0.06)], hero_y=620, fy=455)


def fan(t, t0):
    """Три листа веером: выезжают из стопки по очереди."""
    x, y, w, h = 390, 340, 430, 680
    o = []
    for k in range(3):
        a = ease_out(clamp((t - t0 - 0.12 * k) / 0.3))
        rot = (-10 + 8 * k) * a
        dx = (-30 + 30 * k) * a
        o.append(f'<g transform="translate({dx:.0f} {30 * (1 - a):.0f}) rotate({rot:.1f} {x + w / 2} {y + h})">'
                 + lz.paper(x, y, w, h, t, FAN[k], title=f"СТР. {k + 1}", name=f"fan{k}", rot=0) + '</g>')
    return "".join(o)


def markers(t, t0):
    """Маркеры встают в ряд радугой, каждый подпрыгивает."""
    cols = ["#d64545", "#ff8a1f", YEL, "#3ddc84", "#3d5fe0", "#b04ad9"]
    o = ['<rect data-ck="panel" data-n="mat" x="410" y="420" width="510" height="760" rx="30" fill="#232a44"/>']
    for k, c in enumerate(cols):
        a = clamp(pop(t, t0 + 0.07 * k, 0.22))
        if a <= 0:
            continue
        hop = 30 * abs(math.sin(t * 6 + k))
        o.append(f'<g opacity="{a:.2f}" transform="translate(0 {-200 * (1 - ease_out(a)) - hop:.0f})">'
                 + lz.marker(490 + k * 80, 800, 1.2, c, -6 + 3 * k) + '</g>')
    return "".join(o)


def stickers_wall(t, t0):
    """Стикеры по цветам рядами на стене справа: по колонке на цвет."""
    o = ['<rect data-ck="panel" data-n="board" x="410" y="300" width="510" height="900" rx="26" fill="#2a3150"/>']
    cols = [YEL, lz.PINK, "#7fe0a8", "#8fc2ff"]
    for c_, col in enumerate(cols):
        for r_ in range(5):
            k = c_ * 5 + r_
            o.append(lz.sticker(490 + c_ * 125, 380 + r_ * 170, 0.9, col, (k * 37) % 11 - 5, clamp((t - t0 - 0.035 * k) / 0.2)))
    return "".join(o)


def p_grow(t, t0, t1):
    """«А к вечеру список длиннее, чем утром»: вечернее окно, список уезжает вверх и дописывается, счётчик растёт."""
    x, y, w, h = PANEL
    u = clamp((t - t0) / max(0.1, t1 - t0))
    n = 9 + int(5 * u)
    pap = lz.paper(x + 10, y + 110, w - 20, h - 110, t, ITEMS + ITEMS[:4], lambda k: clamp(n - k), scroll=max(0, n - 9.2), name="grow")
    cnt = 24 + int(17 * u)
    badge = (f'<g data-ck="panel" data-n="cnt"><rect x="{x + 60}" y="{y - 10}" width="{w - 120}" height="100" rx="30" fill="#3a1a22" stroke="{ORANGE}" stroke-width="6"/>'
             + txt(x + w / 2, y + 62, f"ПУНКТОВ: {cnt}", 60, ORANGE, 900) + '</g>')
    return lz.side(t, t0, t1, pap + badge, "home_eve", "tired", (0.7, 0.5), (0.9, 1.04), 0.6, [(S(F("длиннее")), 0.05)], head_drop=0.15)


def p_red(t, t0, t1):
    """«Когда всё важно»: все пункты горят красным и пульсируют, Лиза замирает."""
    x, y, w, h = PANEL
    r = clamp((t - S(F("всё"))) / 0.3)
    pap = lz.paper(x, y, w, h, t, ITEMS[:10], red=r, name="red", rot=-1)
    return lz.side(t, t0, t1, pap, "home_eve", "panic", (0.8, 0.3), (1.0, 0.88), -0.6, [(S(F("важно")), 0.06)],
                   extra=sr.sweat(330, 470, t, 1.0))


def p_freeze(t, t0, t1):
    """«начать невозможно»: крупно Лиза застыла, вокруг пульсирует красное, капли пота."""
    return lz.face(t, t0, t1, "wide", (0.0, 0.2), "home_eve", z=(0.94, 1.06), punches=[(S(F("невозможно")), 0.05)],
                   extra=sr.sweat(700, 480, t, 1.4), extra_back=sr.rays(540, 700, t, RED, 0.08))


def p_pick(t, t0, t1, cover=False):
    """Утро: свежий лист; на «выбираю три пункта» три строки подсвечиваются маркером; cover — стикер «ПОТОМ» на остальное."""
    x, y, w, h = PANEL
    items = TOP3 + REST
    tp = [S(F("выбираю")), S(F("три")), S(F("пункта"))]
    hl = ""
    for k in range(3):
        a = clamp((t - tp[k]) / 0.25)
        if a > 0:
            hl += f'<rect x="{x + 60}" y="{y + 48 + k * RH:.0f}" width="{(w - 100) * a:.0f}" height="{RH - 16:.0f}" rx="12" fill="{YEL}" opacity=".55"/>'
    cv = clamp((t - S(F("прячу")) + 0.05) / 0.3) if cover else 0.0
    pap = lz.paper(x, y, w, h, t, items, name="pick", rot=1.8 * math.sin(t * 2.4), cover=cv, keep=3)
    pap = pap.replace('<g clip-path="url(#clpick)">', '<g clip-path="url(#clpick)">' + hl, 1)
    return lz.side(t, t0, t1, pap, "home_morn", "focused" if not cover else "smirk", (0.8, 0.2), (0.88, 1.02) if not cover else (1.02, 0.9),
                   0.5 if not cover else -0.5, [(S(F("пункта")), 0.05)] if not cover else [(S(F("стикер")), 0.06)])


def p_done(t, t0, t1):
    """«Три сделала, и день уже засчитан»: три галочки по очереди, конфетти, Лиза поднимает руку."""
    x, y, w, h = PANEL
    tk = [S(F("Три", 2)), S(F("сделала")) + 0.1, S(F("день"))]
    done = [clamp(pop(t, tk[k], 0.25)) for k in range(3)]
    pap = lz.paper(x, y, w, h, t, TOP3 + REST, name="done", rot=1.8 * math.sin(t * 2.4 + 1), cover=1.0, keep=3, done=done, strike=[clamp((t - tk[k]) / 0.3) for k in range(3)])
    up = clamp(pop(t, S(F("засчитан")) - 0.1, 0.3))
    hands = [(-150 + 30 * up + 18 * math.sin(t * 9) * up, 420 - 470 * up), (190, 330)]   # вверх — рука со стороны от листа: лист её не закрывает
    return lz.side(t, t0, t1, pap + sr.confetti(t, S(F("засчитан")) - 0.05, 70), "home_morn", "smirk", (0.7, 0.0), (0.9, 1.04), 0.5,
                   [(S(F("засчитан")), 0.06)], pose="hands", hands=hands)


def p_loop(t, t0, t1):
    """Петля: тот же лист, что в хуке, теперь в стикерах «для красоты», Лиза приклеивает ещё одно сердечко."""
    x, y, w, h = PANEL
    pap = lz.paper(x + 20, y, w - 40, h, t, TOP3 + REST, name="loop", rot=2.5 * math.sin(t * 2.6), cover=1.0, keep=3, done=[1, 1, 1], strike=[1, 1, 1])
    pap += "".join(lz.sparkle(x + 70 + 100 * k, y + 330 + 260 * (k % 3), 30, t, k * 1.7, "#fff6c0") for k in range(5))
    vin = ease_out(clamp((t - t0) / 0.45))                     # лист вырастает с поворотом — петля начинается движением
    pap = (f'<g transform="translate({x + w / 2} {y + h / 2}) rotate({14 * (1 - vin):.1f}) scale({0.6 + 0.4 * vin:.3f}) '
           f'translate({-x - w / 2} {-y - h / 2})">' + pap + '</g>')
    a = clamp(pop(t, S(F("красоты")) - 0.1, 0.3))
    heart = (f'<g transform="translate({x + w / 2 + 120} {y + 80}) scale({1.5 - 0.5 * ease_out(a):.2f})" opacity="{a:.2f}">'
             f'<path d="M0,30 C-70,-20 -40,-80 0,-40 C40,-80 70,-20 0,30 Z" fill="{lz.PINK}"/></g>') if a > 0 else ""
    hands = [(-150 + 20 * math.sin(t * 5), 420 - 30 * abs(math.sin(t * 3))), (190, 330 - 60 * math.sin(math.pi * clamp((t - S(F("красоты")) + 0.4) / 0.6)))]
    st = deco(t, t0 + 0.4 + 1.1 * max(0.0, (t - t0 - 0.4) // 1.1), 6, dt=0.1)
    return lz.side(t, t0, t1, pap + st + heart + sr.confetti(t, S(F("красоты")) - 0.1, 70), "home", "smirk", (0.8, 0.2), (0.9, 1.02), -0.3,
                   [(S(F("Остались")), 0.05), (S(F("красоты")), 0.05)], pose="hands", hands=hands)


def _plan():
    return [
        (0.0, C(F("красивее")), p_hook),
        (C(F("красивее")), C(F("и")), p_pretty),
        (C(F("и")), C(L(2)), p_zero),
        (C(L(2)), C(F("Маркеры")), lambda t, a, b: lz.side(t, a, b, fan(t, a), "home", "smirk", (0.8, 0.1), (0.9, 1.04), 0.6,
                                                             [(S(F("страницы")), 0.05)])),
        (C(F("Маркеры")), C(F("Стикеры")), lambda t, a, b: lz.side(t, a, b, markers(t, a), "home", "curious", (0.8, 0.3), (1.02, 0.9), -0.6,
                                                                    [(S(F("Маркеры")) + 0.15, 0.05)])),
        (C(F("Стикеры")), C(L(3)), lambda t, a, b: lz.side(t, a, b, stickers_wall(t, a), "home", "smirk", (0.8, -0.1), (0.9, 1.04), 0.6,
                                                            [(S(F("цветам")), 0.05)])),
        (C(L(3)), C(L(4)), p_grow),
        (C(L(4)), C(F("начать")), p_red),
        (C(F("начать")), C(L(5)), p_freeze),
        (C(L(5)), C(F("Остальное")), p_pick),
        (C(F("Остальное")), C(L(6)), lambda t, a, b: p_pick(t, a, b, True)),
        (C(L(6)), C(L(7)), p_done),
        (C(L(7)), C(L(8)), lambda t, a, b: lz.kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), "home_morn",
                                                         beats=(S(F("выбрать")), S(F("три", 2))))),
        (C(L(8)), DURATION, p_loop),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("третий"): ORANGE, F("красивее"): GREEN, F("одного"): RED, F("страницы"): ORANGE, F("Маркеры"): ORANGE, F("цветам"): ORANGE,
        F("длиннее"): RED, F("всё"): RED, F("невозможно"): RED, F("три"): GREEN, F("стикер"): ORANGE, F("Три", 2): GREEN,
        F("засчитан"): GREEN, F("КОТ"): ORANGE, F("три", 2): GREEN, F("красоты"): ORANGE}
SUBS = sr.chunks(DURATION, KEYS, solo=True)


def overlay(t):
    return sr.anchor(t, [[("СПИСОК НА", "#ffffff")], [("3 СТРАНИЦЫ", ORANGE)], [("0 СДЕЛАНО", RED)]], E(sr.line_end(1)),
                     hits=(HOOK_HIT,), y0=156, size=110, dy=110)


JUMPS = sr.jump_cuts(PLAN)
JUMPS.pop(2, None)                                                   # под якорем хука отход толчком уводил Лизу ниже 45 %
JUMPS[len(PLAN) - 2] = [S(F("завтра")) - 0.06]                       # призыв и петля — тоже толчком камеры посередине
JUMPS[len(PLAN) - 1] = [S(F("Остались")) - 0.06, S(F("Для")) - 0.06]
_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay, JUMPS)
T_ANCHOR = E(sr.line_end(1)) + 0.2


def frame(t):
    """Под якорем хука тряска камеры слабее: макушка Лизы не заходит под якорь и не опускается ниже 45 % кадра."""
    sr.SHAKE = 1.3 if t < T_ANCHOR else 2.0
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры к столу на 0 с"), ("typing", 0.35, "ручка пишет пункт"), ("keyboard_soft", 0.9, "ещё пункт"),
         ("fast_glitch", HOOK_HIT, "«третий» — удар камерой, плашка «3-й раз»"), ("riser", S(F("одного")), "интрига с 0 с: пик на «ни одного»"),
         ("swoosh", c[0], "склейка: лист в стикерах"), ("keyboard_soft", c[0] + 0.1, "стикер шлёп"), ("keyboard_soft", c[0] + 0.34, "стикер шлёп"),
         ("fast_whoosh", c[1], "склейка: «СДЕЛАНО: 0»"), ("shock", S(F("ни")), "красное «0»"),
         ("swoosh_deep", c[2], "три листа веером"), ("typing", S(F("страницы")), "листы встают"),
         ("fast_whoosh", c[3], "маркеры"), ("keyboard_soft", c[3] + 0.15, "маркеры встают в ряд"),
         ("swoosh", c[4], "стикеры по цветам"), ("typing", c[4] + 0.2, "стикеры шлёпаются"),
         ("fast_whoosh", c[5], "вечер: список растёт"), ("oof", S(F("длиннее")), "«длиннее»"),
         ("swoosh_deep", c[6], "всё красное"), ("fast_glitch", S(F("важно")), "пункты вспыхивают красным"),
         ("fast_whoosh", c[7], "крупно: застыла"), ("shock", S(F("невозможно")), "«невозможно»"),
         ("swoosh", c[8], "утро, чистый лист"), ("keyboard_soft", S(F("три")), "пункт подсвечен"), ("keyboard_soft", S(F("пункта")), "третий пункт"),
         ("fast_whoosh", c[9], "склейка: стикер «ПОТОМ»"), ("oof", S(F("стикер")) + 0.05, "стикер закрывает остальное"),
         ("swoosh_deep", c[10], "склейка: галочки"), ("level_up", S(F("Три", 2)) + 0.1, "первая галочка"), ("typing", S(F("сделала")) + 0.1, "вторая"),
         ("level_up", S(F("засчитан")), "день засчитан, конфетти"),
         ("swoosh", c[11], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("три", 2)), "кот запрыгнул"),
         ("fast_whoosh", c[12], "петля: тот же лист"), ("oof", S(F("Остались")), "«Остались»"), ("level_up", S(F("красоты")), "сердечко-стикер")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
