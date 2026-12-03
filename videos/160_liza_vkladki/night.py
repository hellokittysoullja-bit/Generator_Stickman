"""Рилс 160 «87 вкладок» — Лиза от первого лица (batch_20.md). frame(t) → SVG 1080×1920.

Хук: якорь «87 ВКЛАДОК / 0 ЗАКРЫТО» кеглем 110 с кадра 0; браузер на панели, вкладки сыплются и сжимаются в полоски,
счётчик 1 → 87, влёт hook_cam на «вкладок». Дальше: на каждой вкладке стикер «ПОТОМ»; склейки 0,6–1 с — рецепт,
статья, билеты со штампом «ПРОШЛИ»; ноутбук греется и гудит, Лиза держится за голову; вечером вкладки улетают в папку
«ПОТОМ», браузер чистый; папка «открыто 2 из 85»; «КОТ»; петля — статья про продуктивность тоже улетает в папку.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import liza_scenes as lz  # noqa: E402
import series as sr  # noqa: E402
from liza_scenes import GREEN, ORANGE, RED, YEL, PANEL, bump, clamp, ease_io, ease_out, pop, txt  # noqa: E402

sr.setup(HERE)
sr.SHAKE = 2.0
sr.JUMP_Z = 1.0                                # толчок-склейка сдвигом вбок, без отхода: Лиза не мельчает ниже 45 %
sr.JUMP_DX = 25                                # сдвиг толчка вдвое меньше: панель не подходит к краю
F = sr.find
L = sr.line_start
S, E = sr.S, sr.E
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("вкладок")) + 0.05, 3)
HY = 620
TAB_COLS = ["#3d5fe0", RED, GREEN, ORANGE, "#b04ad9", YEL, "#9cc0ff"]


def C(i):
    return S(i) - 0.06


def browser(x, y, w, h, t, n, body="", count=None, name="br", hot=0.0):
    """Браузер на панели: полоса вкладок (n штук — чем больше, тем уже, до полосок), счётчик вкладок, страница body."""
    o = [f'<rect data-ck="panel" data-n="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="#f4f5fa"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="150" rx="30" fill="#2a3150"/>']
    n = max(1, int(n))
    tw = max(6.0, (w - 150) / n)
    for k in range(min(n, 120)):
        tx = x + 20 + k * tw
        if tx > x + w - 130:
            break
        o.append(f'<rect x="{tx:.1f}" y="{y + 40}" width="{max(3.0, tw - 3):.1f}" height="80" rx="{min(14, tw / 3):.1f}" fill="{TAB_COLS[k % 7]}" opacity=".9"/>')
    if count is not None:
        sc = 1 + 0.12 * math.sin(t * 9) * (count > 50)
        o.append(f'<g transform="translate({x + w - 66} {y + 80}) scale({sc:.3f})"><circle r="56" fill="{RED if count > 20 else GREEN}"/>'
                 + txt(0, 20, str(int(count)), 56 if count < 100 else 48, "#ffffff", 900) + '</g>')
    o.append(f'<g>{body}</g>')
    if hot > 0:
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="{RED}" opacity="{0.25 * hot * (0.7 + 0.3 * math.sin(t * 11)):.2f}"/>')
    return "".join(o)


def page_lines(x, y, w, n=6, col="#c9ccd8"):
    return "".join(f'<rect x="{x}" y="{y + k * 50}" width="{w - (k * 53) % 140}" height="22" rx="11" fill="{col}"/>' for k in range(n))


def p_hook(t, t0, t1):
    """Кадр 0: вкладки сыплются, сжимаются в полоски, счётчик 1 → 87; Лиза тычет «новая вкладка»."""
    x, y, w, h = PANEL
    n = 1 + 86 * clamp(t / (HOOK_HIT - 0.05)) ** 0.8
    tap = abs(math.sin(t * 13))
    body = (txt(x + w / 2, y + 290, "Новая", 64, "#2a3150", 900) + txt(x + w / 2, y + 370, "вкладка", 64, "#2a3150", 900)
            + page_lines(x + 60, y + 470, w - 120, 8))
    o = [sr.defs(), lz.home(t), lz.dust(t, 1),
         lz.liza(262 + 6 * math.sin(t * 5), HY, 1.3, t, "focused" if t < HOOK_HIT + 0.3 else "shock", "hands", look=(0.8, 0.3), seed=1.0,
                 shade=0.42, hands=[(-150, 430), (190 + 40 * tap, 330 - 50 * tap)], talk=lz.talk(t)),
         browser(x, y, w, h, t, n, body, count=n, name="hookbr")]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, HY - 127 * 1.3 - 5)


def potom(x, y, rot, a):
    """Длинный жёлтый стикер «ПОТОМ» (кегль 52 целиком на бумаге); a 0…1 — шлепок."""
    if a <= 0:
        return ""
    sc = 1 + 0.5 * (1 - ease_out(a))
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc:.3f})" opacity="{clamp(a * 3):.2f}">'
            f'<rect x="-112" y="-56" width="224" height="112" rx="8" fill="{YEL}"/><path d="M112,26 l0,30 l-30,0 Z" fill="#000" opacity=".15"/>'
            + txt(0, 18, "ПОТОМ", 52, "#5a4510", 900) + '</g>')


def p_later(t, t0, t1):
    """«и каждая «потом прочитаю»»: на полосы вкладок шлёпаются жёлтые стикеры «ПОТОМ», вкладки дрожат."""
    x, y, w, h = PANEL
    st = "".join(potom(x + 140 + (k % 2) * 240, y + 300 + (k // 2) * 230, (k * 23) % 16 - 8, clamp((t - t0 - 0.12 - 0.14 * k) / 0.2))
                 for k in range(6))
    sc = "".join(f'<rect x="{x + 60}" y="{y + 210 + k * 60}" width="{w - 120}" height="20" rx="10" fill="#d6d8e2"/>' for k in range(13))
    return lz.side(t, t0, t1, browser(x, y, w, h, t, 87, sc + st, count=87, name="later"), "home", "smirk", (0.8, 0.2), (0.9, 1.02), 0.5,
                   [(S(F("потом")), 0.05), (S(F("прочитаю")), 0.04)], hero_y=620, fy=455)


def p_recipe(t, t0, t1):
    """«Рецепт»: страница с тортом, вишня падает сверху."""
    x, y, w, h = PANEL
    cx, cy = x + w / 2, y + 640
    ch = ease_out(clamp((t - t0) / 0.35))
    body = (txt(cx, y + 270, "Рецепт", 72, "#2a3150", 900)
            + f'<rect x="{cx - 180}" y="{cy - 60}" width="360" height="200" rx="26" fill="#f2b3c6"/><rect x="{cx - 180}" y="{cy - 60}" width="360" height="50" rx="22" fill="#fff6f0"/>'
            f'<rect x="{cx - 150}" y="{cy - 190}" width="300" height="140" rx="22" fill="#f7cfa0"/><rect x="{cx - 150}" y="{cy - 190}" width="300" height="40" rx="18" fill="#fff6f0"/>'
            f'<circle cx="{cx}" cy="{cy - 230 - 300 * (1 - ch):.0f}" r="30" fill="{RED}"/>' + page_lines(x + 60, y + 860, w - 120, 3))
    return lz.side(t, t0, t1, browser(x, y, w, h, t, 87, body, count=87, name="recipe"), "home", "curious", (0.8, 0.1), (1.02, 0.9), -0.5,
                   [(S(F("Рецепт")), 0.06)])


def p_article(t, t0, t1):
    """«Статья про продуктивность»: заголовок, строки бегут вверх бесконечной лентой, ползунок «читать 40 мин»."""
    x, y, w, h = PANEL
    sc = ((t - t0) * 260) % 50
    body = (f'<clipPath id="art"><rect x="{x}" y="{y + 470}" width="{w}" height="{h - 480}"/></clipPath>'
            + txt(x + 50, y + 260, "Как всё", 64, "#2a3150", 900, "start") + txt(x + 50, y + 340, "успевать", 64, "#2a3150", 900, "start")
            + f'<rect x="{x + 50}" y="{y + 380}" width="{w - 100}" height="66" rx="20" fill="{ORANGE}"/>' + txt(x + w / 2, y + 432, "40 минут", 52, "#ffffff", 900)
            + f'<g clip-path="url(#art)"><g transform="translate(0 {-sc:.1f})">' + page_lines(x + 50, y + 500, w - 100, 12) + '</g></g>')
    return lz.side(t, t0, t1, browser(x, y, w, h, t, 87, body, count=87, name="article"), "home", "tired", (0.8, 0.2), (0.9, 1.02), 0.5,
                   [(S(F("продуктивность")), 0.05)])


def p_tickets(t, t0, t1):
    """«Билеты, которые уже прошли»: два билета, на «прошли» — красный штамп «ПРОШЛИ»."""
    x, y, w, h = PANEL
    tp = S(F("прошли"))
    body = [txt(x + w / 2, y + 270, "Билеты", 72, "#2a3150", 900)]
    for k in range(2):
        ty = y + 360 + k * 260
        body.append(f'<g transform="rotate({-4 + 8 * k} {x + w / 2} {ty + 100})"><rect x="{x + 50}" y="{ty}" width="{w - 100}" height="200" rx="24" fill="#8fc2ff"/>'
                    f'<circle cx="{x + 50}" cy="{ty + 100}" r="30" fill="#f4f5fa"/><circle cx="{x + w - 50}" cy="{ty + 100}" r="30" fill="#f4f5fa"/>'
                    + txt(x + w / 2, ty + 122, ["Концерт", "Поезд"][k], 60, "#1c2236", 900) + '</g>')
    a = clamp(pop(t, tp, 0.25))
    if a > 0:
        body.append(f'<g data-ck="label" data-n="passed" opacity="{a:.2f}" transform="translate({x + w / 2 + 45} {y + 930}) rotate(-10) scale({1.25 - 0.25 * ease_out(a):.3f})">'
                    f'<rect x="-210" y="-70" width="420" height="130" rx="20" fill="none" stroke="{RED}" stroke-width="10"/>'
                    + txt(0, 26, "ПРОШЛИ", 76, RED, 900) + '</g>')
    return lz.side(t, t0, t1, browser(x, y, w, h, t, 87, "".join(body), count=87, name="tickets"), "home", "sad" if t > tp else "curious",
                   (0.8, 0.2), (1.02, 0.9), -0.5, [(tp, 0.06)])


def heat(x, y, w, t, a):
    """Волны жара над ноутбуком."""
    return "".join(f'<path d="M{x + 60 + k * (w - 120) / 4:.0f},{y - 30 - ((t * 120 + k * 40) % 160):.0f} q20,-25 0,-50 q-20,-25 0,-50" '
                   f'stroke="{ORANGE}" stroke-width="10" fill="none" stroke-linecap="round" opacity="{a * (1 - ((t * 120 + k * 40) % 160) / 160):.2f}"/>'
                   for k in range(5))


def p_hot(t, t0, t1):
    """«Ноутбук гудит»: ноутбук на столе краснеет и дрожит, над ним волны жара, вентилятор крутится."""
    x, y, w, h = PANEL
    hot = clamp((t - t0) / 0.5)
    jx = 6 * hot * math.sin(t * 80)
    sy = y + 250
    lap = (f'<g transform="translate({jx:.1f} 0)">' + browser(x, sy, w, 600, t, 87, page_lines(x + 60, sy + 220, w - 120, 6), count=87, name="hot", hot=hot)
           + f'<path d="M{x - 40},{sy + 620} L{x + w + 40},{sy + 620} L{x + w + 10},{sy + 700} L{x - 10},{sy + 700} Z" fill="#9aa6b8"/>'
           + f'<g transform="translate({x + w - 90} {sy + 660}) rotate({t * 900 % 360:.0f})"><path d="M0,-26 L8,0 L0,26 L-8,0 Z M-26,0 L0,8 L26,0 L0,-8 Z" fill="#4a4f66"/></g></g>')
    return lz.side(t, t0, t1, heat(x, sy, w, t, hot) + lap, "home_eve", "tired", (0.8, 0.4), (0.9, 1.02), 0.5, [(S(F("гудит")), 0.06)],
                   extra=sr.sweat(330, 470, t, 0.8))


def p_head(t, t0, t1):
    """«и голова гудит вместе с ним»: крупно Лиза держится за голову, вокруг кружат вкладки-полоски."""
    o = []
    for k in range(10):
        a = t * 2.2 + k * 0.63
        cx, cy = 540 + 400 * math.cos(a), 560 + 170 * math.sin(a)
        o.append(f'<rect x="{cx - 40:.0f}" y="{cy - 16:.0f}" width="80" height="32" rx="10" fill="{TAB_COLS[k % 7]}" opacity=".85" '
                 f'transform="rotate({math.degrees(a) % 40 - 20:.0f} {cx:.0f} {cy:.0f})"/>')
    wob = 8 * math.sin(t * 7)
    return lz.face(t, t0, t1, "panic", (0.0, 0.0), "home_eve", z=(1.0, 1.1), punches=[(S(F("гудит", 2)), 0.06)], extra="".join(o) + sr.sweat(700, 520, t, 1.2),
                   pose="hands", hands=[(-118 + wob, -10), (118 - wob, -10)], cy=720)


def folder(x, y, w, t, a=1.0, label="ПОТОМ", glow=0.0, scale=1.0):
    """Папка «ПОТОМ»: задняя створка, лист, передняя створка с подписью."""
    if a <= 0:
        return ""
    hh = w * 0.72
    return (f'<g transform="translate({x + w / 2:.0f} {y + hh / 2:.0f}) scale({scale * (0.7 + 0.3 * ease_out(a)):.3f}) translate({-x - w / 2:.0f} {-y - hh / 2:.0f})" opacity="{clamp(a * 2):.2f}">'
            + (f'<ellipse cx="{x + w / 2}" cy="{y + hh / 2}" rx="{w * 0.7}" ry="{hh * 0.7}" fill="{YEL}" opacity="{0.25 * glow:.2f}"/>' if glow else "")
            + f'<path d="M{x},{y + 40} L{x},{y} L{x + w * 0.38},{y} L{x + w * 0.46},{y + 40} Z" fill="#d9a23a"/>'
            f'<rect x="{x}" y="{y + 36}" width="{w}" height="{hh - 36}" rx="18" fill="#d9a23a"/>'
            f'<rect x="{x + 30}" y="{y + 20}" width="{w - 60}" height="{hh * 0.6}" rx="8" fill="#ffffff"/>'
            f'<path d="M{x - 10},{y + hh * 0.36} L{x + w + 10},{y + hh * 0.36} L{x + w - 10},{y + hh} L{x + 10},{y + hh} Z" fill="{YEL}"/>'
            + txt(x + w / 2, y + hh * 0.36 + (hh * 0.64) / 2 + 26, label, 72, "#7a5a10", 900) + '</g>')


def p_toss(t, t0, t1):
    """«Теперь в конце дня всё ненужное уходит в одну папку «Потом»»: вкладки по одной улетают дугой в папку, счётчик тает."""
    x, y, w, h = PANEL
    tp = S(F("Потом"))
    u = clamp((t - t0 - 0.2) / max(0.3, tp - t0))
    n = 87 - 85 * ease_io(u)
    fly = []
    r = random.Random(3)
    for k in range(14):
        st = t0 + 0.15 + k * (tp - t0) / 16
        v = clamp((t - st) / 0.45)
        if 0 < v < 1:
            sx, sy_ = x + 60 + r.uniform(0, w - 160), y + 80
            ex, ey = x + w / 2, y + 820
            px = sx + (ex - sx) * v
            py = sy_ + (ey - sy_) * v - 260 * math.sin(math.pi * v)
            fly.append(f'<rect x="{px - 50:.0f}" y="{py - 20:.0f}" width="100" height="40" rx="12" fill="{TAB_COLS[k % 7]}" '
                       f'transform="rotate({v * 300:.0f} {px:.0f} {py:.0f})"/>')
    body = page_lines(x + 60, y + 220, w - 120, 6)
    return lz.side(t, t0, t1, browser(x, y, w, 620, t, n, body, count=n, name="toss") + folder(x + 90, y + 720, w - 180, t, 1.0, glow=bump(t, tp, 0.5))
                   + "".join(fly), "home_eve", "focused", (0.8, 0.3), (0.9, 1.02), 0.5, [(S(F("папку")), 0.05), (tp, 0.05)],
                   pose="hands", hands=[(-150, 430), (190 + 50 * abs(math.sin(t * 7)), 300 - 40 * abs(math.sin(t * 7)))])


def p_clean(t, t0, t1):
    """«И закрывается»: папка захлопывается и уезжает, браузер с одной вкладкой, зелёный счётчик 2, Лиза выдыхает."""
    x, y, w, h = PANEL
    tc = S(F("закрывается"))
    a = 1 - ease_io(clamp((t - tc) / 0.35))
    body = txt(x + w / 2, y + 380, "Чисто", 92, GREEN, 900) + sr.check_mark(x + w / 2, y + 560, 80, clamp(pop(t, tc + 0.1, 0.3)))
    return lz.side(t, t0, t1, browser(x, y, w, 760, t, 2, body, count=2, name="clean")
                   + f'<g transform="translate({300 * (1 - a):.0f} {200 * (1 - a):.0f})">' + folder(x + 120, y + 800, w - 240, t, a, scale=1.0) + '</g>',
                   "home_eve", "smirk", (0.8, 0.2), (1.02, 0.9), -0.5, [(tc, 0.06)], extra=lz.sparkle(x + w - 60, y + 260, 36, t, 1.0))


def p_two(t, t0, t1):
    """«Из папки за месяц я открыла две»: открытая папка, счётчик «2 из 85», две вкладки поднимаются, остальные спят."""
    x, y, w, h = PANEL
    td = S(F("две"))
    a = clamp(pop(t, td, 0.3))
    o = [f'<rect data-ck="panel" data-n="fold" x="{x}" y="{y + 40}" width="{w}" height="{h - 80}" rx="34" fill="#141826"/>',
         f'<g transform="rotate({3 * math.sin(t * 4):.1f} {x + w / 2} {y + 300})">' + folder(x + 70, y + 110, w - 140, t, 1.0) + '</g>']
    for k in range(8):
        lift = 40 * a * (k in (2, 5)) + (12 if k in (2, 5) else 5) * math.sin(t * 6 + k)
        o.append(f'<rect x="{x + 60 + (k % 4) * 110}" y="{y + 560 + (k // 4) * 90 - lift:.0f}" width="90" height="60" rx="12" '
                 f'fill="{TAB_COLS[k % 7] if k in (2, 5) else "#3d4156"}"/>')
    o.append(f'<g transform="translate({x + w / 2} {y + 880}) scale({1 + 0.15 * bump(t, td, 0.4):.3f})">' + txt(0, 0, "2 из 85", 96, GREEN if a > 0 else "#ffffff", 900) + '</g>')
    return lz.side(t, t0, t1, "".join(o), "home_morn", "smirk", (0.8, 0.3), (0.9, 1.02), 0.5, [(S(F("месяц")), 0.04), (td, 0.06)])


def p_loop(t, t0, t1):
    """Петля: «Статья про продуктивность?» — та самая вкладка висит одна; на «тоже в папке» улетает в папку, конфетти."""
    x, y, w, h = PANEL
    tg = S(F("папке")) - 0.25
    v = ease_io(clamp((t - tg) / 0.45))
    cx, cy = x + w / 2, y + 400
    tab = (f'<g transform="translate({cx:.0f} {cy + 560 * v:.0f}) scale({1 - 0.6 * v:.3f}) translate({-cx:.0f} {-cy:.0f})" opacity="{1 - v * 0.9:.2f}">'
           if v > 0 else '<g>')
    sc = ((t - t0) * 200) % 50
    page = (txt(x + 50, y + 300, "Как всё", 64, "#2a3150", 900, "start") + txt(x + 50, y + 380, "успевать", 64, "#2a3150", 900, "start")
            + f'<clipPath id="lp"><rect x="{x}" y="{y + 420}" width="{w}" height="200"/></clipPath><g clip-path="url(#lp)"><g transform="translate(0 {-sc:.1f})">'
            + page_lines(x + 50, y + 440, w - 100, 6) + '</g></g>')
    body = tab + page + '</g>'
    return lz.side(t, t0, t1, browser(x, y, w, 640, t, 1 if v < 1 else 0, body, count=1 if v < 0.5 else 0, name="loopbr")
                   + folder(x + 90, y + 720, w - 180, t, 1.0, glow=bump(t, tg + 0.45, 0.5)),
                   "home", "smirk", (0.8, 0.2), (0.9, 1.02), -0.3, [(S(F("Статья", 2)), 0.05), (S(F("папке")), 0.05)],
                   extra=sr.confetti(t, S(F("папке")) + 0.1, 60))


def _plan():
    return [
        (0.0, C(F("и"))), (C(F("и")), C(L(2))), (C(L(2)), C(F("Статья"))), (C(F("Статья")), C(F("Билеты"))), (C(F("Билеты")), C(L(3))),
        (C(L(3)), C(F("и", 2))), (C(F("и", 2)), C(L(4))), (C(L(4)), C(F("И"))), (C(F("И")), C(L(5))), (C(L(5)), C(L(6))),
        (C(L(6)), C(L(7))), (C(L(7)), DURATION)]


FNS = [p_hook, p_later, p_recipe, p_article, p_tickets, p_hot, p_head, p_toss, p_clean, p_two,
       lambda t, a, b: lz.kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), "home", beats=(S(F("больше")), S(F("вкладок", 2)))), p_loop]
PLAN = [(a, b, fn) for (a, b), fn in zip(_plan(), FNS)]
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Восемьдесят"): ORANGE, F("семь"): ORANGE, F("потом"): ORANGE, F("Рецепт"): ORANGE, F("продуктивность"): ORANGE,
        F("прошли"): RED, F("гудит"): RED, F("гудит", 2): RED, F("Потом"): ORANGE, F("закрывается"): GREEN, F("две"): GREEN,
        F("КОТ"): ORANGE, F("двадцати"): ORANGE, F("папке"): GREEN}
SUBS = lz.no_solo(sr.chunks(DURATION, KEYS, solo=True))


def overlay(t):
    return sr.anchor(t, [[("87 ВКЛАДОК", ORANGE)], [("0 ЗАКРЫТО", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,), y0=170, size=116, dy=134)


JUMPS = sr.jump_cuts(PLAN)
JUMPS.pop(1, None)
JUMPS[len(PLAN) - 2] = [S(F("сейчас")) - 0.06]
JUMPS[len(PLAN) - 1] = [S(F("Она")) - 0.06]
_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay, JUMPS)
T_ANCHOR = E(sr.line_end(1)) + 0.2


def frame(t):
    """Под якорем хука тряска камеры слабее: макушка Лизы не заходит под якорь и не опускается ниже 45 % кадра."""
    sr.SHAKE = 1.3 if t < T_ANCHOR else 2.6 - 0.6 * max([0.0] + [min(1.0, (t - a + 0.3) / 0.3, (b + 0.3 - t) / 0.3)
                                                        for a, b in [(11.0, 11.6), (18.1, 18.5), (21.3, 22.2)]])
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "вкладки сыплются"), ("keyboard_soft", 0.45, "ещё вкладки"),
         ("typing", 0.9, "счётчик растёт"), ("fast_glitch", HOOK_HIT, "«вкладок» — удар камерой, 87"),
         ("riser", S(F("прочитаю")), "интрига с 0 с: пик на «прочитаю»"),
         ("swoosh", c[0], "склейка: стикеры «ПОТОМ»"), ("keyboard_soft", c[0] + 0.15, "стикер шлёп"), ("keyboard_soft", c[0] + 0.5, "стикер шлёп"),
         ("fast_whoosh", c[1], "рецепт"), ("oof", S(F("Рецепт")) + 0.25, "вишня падает на торт"),
         ("swoosh", c[2], "статья"), ("typing", c[2] + 0.15, "строки бегут"),
         ("fast_whoosh", c[3], "билеты"), ("shock", S(F("прошли")), "штамп «ПРОШЛИ»"),
         ("swoosh_deep", c[4], "ноутбук"), ("fast_glitch", S(F("гудит")), "ноутбук гудит, дрожит"),
         ("swoosh", c[5], "крупно: за голову"), ("oof", S(F("гудит", 2)), "голова гудит"),
         ("fast_whoosh", c[6], "вечер: в папку"), ("typing", c[6] + 0.3, "вкладки улетают"), ("level_up", S(F("Потом")), "папка «ПОТОМ»"),
         ("swoosh_deep", c[7], "«И закрывается»"), ("keyboard_soft", S(F("закрывается")), "папка захлопнулась"), ("level_up", S(F("закрывается")) + 0.15, "чисто"),
         ("swoosh", c[8], "папка через месяц"), ("keyboard_soft", S(F("открыла")), "вкладка поднимается"), ("shock", S(F("две")), "«2 из 85»"),
         ("fast_whoosh", c[9], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("двадцати")), "кот запрыгнул"),
         ("swoosh", c[10], "петля: статья"), ("keyboard_soft", c[10] + 0.2, "вкладка дрожит"), ("fast_whoosh", S(F("папке")) - 0.2, "статья летит в папку"),
         ("level_up", S(F("папке")) + 0.1, "в папке, конфетти")]
    for j in sorted(x for js in JUMPS.values() for x in js):       # толчок камеры внутри длинного плана — свой звук, если рядом тихо
        if min(abs(a - j) for _, a, _ in s) > 0.5:
            s.append(("swoosh", j, "толчок камеры"))
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
