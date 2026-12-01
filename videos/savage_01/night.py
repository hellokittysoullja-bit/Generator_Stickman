"""SAVAGE, серия 1 «Последний день» — заказной мини-сериал (brief.md), не канал «Напарник». Инструменты формата «ночь»
(scripts/night_format), устройство кода — как videos/139_za_vodoy/night.py: frame(t) → SVG 1080×1920, SOUNDS — звуки
владельца на события.

Палитра ТЗ: тёмно-синий фон, чёрные тени, белый текст, красный — тревога, зелёный — хорошее. Герой — Мявсик
(videos/savage_common/hero.py), его имя только в голосе: в субтитрах слово «Мявсик» не показывается, в переписке его нет.
Картинка — 0…1358 px (кадр камеры), ниже — полоса субтитров (нижняя четверть). Надписи сцен — крупнее субтитров, сверху.

Тайминг — пословно из voice/words_fixed.json (build_voice.py: реплики озвучены по одной и склеены с паузами).
"""
import json
import math
import os
import random
import sys

import nf_draw
from nf_draw import GREEN, RED, clamp, ease_io, ease_out, esc, pop, prog, svg

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import brand  # noqa: E402
import hero  # noqa: E402
from hero import myavsik  # noqa: E402

WD = json.load(open(os.path.join(HERE, "voice", "words_fixed.json")))


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


DURATION = round(E(89) + 5.6, 2)
PIC_H = 1358                       # картинка над полосой субтитров
PC = (540, 679)                    # центр картинки
NAVY = "#0b1630"
BLUE = "#4f86ff"


def bump(t, t0, dur=0.35):
    if t < t0 or t > t0 + dur:
        return 0.0
    x = min(1.0, (t - t0) / dur)
    return math.sin(math.pi * x) * (1 - x) ** 0.5


def lerp(a, b, u):
    return a + (b - a) * u


# ---------------------------------------------------------------- камера: точка фокуса и масштаб, плавно за план
def cam(content, t, t0, t1, A, B, punches=(), rot=0.0, enter=0.04):
    """A, B — (fx, fy, z): точка сцены в центре картинки и масштаб в начале и конце плана; движение без остановки
    (ease_io только на краях), удары — наезд на событии, лёгкая ручная качка."""
    u = prog(t, t0, t1 - t0)
    u = 0.15 * ease_io(u) + 0.85 * u
    fx, fy, z = (lerp(a, b, u) for a, b in zip(A, B))
    fx += 36 * (u - 0.5) * (1 if int(t0 * 10) % 2 else -1)   # боковой дрейф: свой знак у каждого плана
    for pt, amp in punches:
        z *= 1 + amp * bump(t, pt, 0.4)
    z *= 1 + enter * (1 - ease_out(prog(t, t0, 0.3)))
    sx = 7 * math.sin(t * 1.1) + 3 * math.sin(t * 2.7)
    sy = 5 * math.cos(t * 0.9) + 2 * math.sin(t * 2.3)
    r = rot + 0.6 * math.sin(t * 0.7)
    return (f'<g transform="translate({PC[0] + sx:.1f} {PC[1] + sy:.1f}) rotate({r:.2f}) scale({z:.4f}) translate({-fx:.1f} {-fy:.1f})">'
            f'{content}</g>')


def my_defs():
    return ('<defs>' + hero.defs() +
            '<linearGradient id="nsky" gradientUnits="userSpaceOnUse" x1="0" y1="-600" x2="0" y2="1500">'
            '<stop offset="0" stop-color="#050a1a"/><stop offset=".6" stop-color="#0d1d40"/><stop offset="1" stop-color="#172a55"/></linearGradient>'
            '<linearGradient id="rwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#0a1328"/><stop offset=".45" stop-color="#0e1a36"/><stop offset="1" stop-color="#04070f"/></linearGradient>'
            '<radialGradient id="lamp"><stop offset="0" stop-color="#ffd890" stop-opacity=".5"/><stop offset="1" stop-color="#ffd890" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="scrglow"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".55"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="redglow"><stop offset="0" stop-color="#ff3b3b" stop-opacity=".5"/><stop offset="1" stop-color="#ff3b3b" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b18"/><stop offset="1" stop-color="#03050b"/></linearGradient>'
            '<linearGradient id="topsh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03060f" stop-opacity=".8"/>'
            '<stop offset="1" stop-color="#03060f" stop-opacity="0"/></linearGradient>'
            '</defs>')


def window_light(seed, t, base):
    """Окно мерцает: свой ритм у каждого, иногда гаснет и загорается."""
    r = random.Random(seed)
    f, ph = 0.6 + r.random() * 2.2, r.random() * 6.3
    a = base * (0.78 + 0.22 * math.sin(t * f + ph))
    period = 3 + r.random() * 5
    if ((t + ph) % period) < 0.35 and r.random() < 0.5:
        a *= 0.25
    return a


# ---------------------------------------------------------------- 1. ночной город: камера медленно между домами
_BLD = None


def _buildings():
    global _BLD
    if _BLD is None:
        r = random.Random(2701)
        layers = []
        for depth, (y0, y1, col, wmin, wmax, xr) in enumerate([(260, 560, "#0c1733", 90, 170, (-700, 1800)),
                                                                 (420, 760, "#081127", 120, 220, (-600, 1700)),
                                                                 (620, 900, "#050a18", 160, 260, (-500, 1600))]):
            bl, x = [], xr[0]
            while x < xr[1]:
                w = r.randint(wmin, wmax)
                top = r.randint(y0, y1)
                wins = []
                for wy in range(top + 30, 1150, 52 - depth * 6):
                    for wx in range(x + 18, x + w - 24, 38 - depth * 4):
                        if r.random() < 0.22 + 0.04 * depth:
                            wins.append((wx, wy, r.choice(["#ffd27a", "#ffe3a8", "#9cc0ff", "#ffc46b"]), r.randint(0, 99999)))
                bl.append((x, w, top, wins))
                x += w + r.randint(4, 30)
            layers.append((col, bl, depth))
        _BLD = layers
    return _BLD


def city(t, u):
    """u 0…1 — путь камеры между домами: ближние слои расходятся и растут быстрее дальних (параллакс)."""
    o = ['<rect data-ck="scene" x="-1500" y="-1200" width="4080" height="3800" fill="url(#nsky)"/>']
    r = random.Random(5)
    for k in range(40):
        x, y = r.randint(-400, 1500), r.randint(-300, 330)
        o.append(f'<circle cx="{x}" cy="{y}" r="{r.choice([1.6, 2.2, 3])}" fill="#dfe8ff" opacity="{0.25 + 0.35 * abs(math.sin(t * 0.8 + k)):.2f}"/>')
    o.append(f'<circle cx="{840 - 30 * u:.0f}" cy="{150:.0f}" r="64" fill="#e9edf7" opacity=".85"/>'
             f'<circle cx="{820 - 30 * u:.0f}" cy="{138:.0f}" r="64" fill="#0b1630" opacity=".35"/>')
    for col, bl, depth in _buildings():
        k = (0.04, 0.14, 0.32)[depth] * u
        dx = (-40, -110, -260)[depth] * u
        o.append(f'<g transform="translate({540 + dx:.1f} 900) scale({1 + k:.4f}) translate(-540 -900)">')
        for x, w, top, wins in bl:
            o.append(f'<rect x="{x}" y="{top}" width="{w}" height="{1300 - top}" fill="{col}"/>')
            for wx, wy, wc, sd in wins:
                a = window_light(sd, t, 0.85 - depth * 0.1)
                o.append(f'<rect x="{wx}" y="{wy}" width="{18 + depth * 3}" height="{24 + depth * 3}" fill="{wc}" opacity="{a:.2f}"/>')
            o.append(f'<rect x="{x + w * 0.62:.0f}" y="{top}" width="{w * 0.38:.0f}" height="{1300 - top}" fill="#000" opacity=".35"/>')
        o.append('</g>')
    # улица: асфальт, фонари, мокрые блики
    o.append('<rect x="-1500" y="1150" width="4080" height="1500" fill="#03060d"/>'
             '<rect x="-1500" y="1146" width="4080" height="6" fill="#1a2a50"/>')
    for k, lx in enumerate((180, 720)):
        fl = 0.9 + 0.1 * math.sin(t * 7 + k * 2) * (1 if k else 0.4)
        o.append(f'<rect x="{lx - 6}" y="760" width="12" height="390" fill="#0a0f1c"/>'
                 f'<path d="M{lx},{770} q40,-30 80,-10" stroke="#0a0f1c" stroke-width="10" fill="none"/>'
                 f'<circle cx="{lx + 80}" cy="{780}" r="{260 * fl:.0f}" fill="url(#lamp)" opacity="{fl:.2f}"/>'
                 f'<ellipse cx="{lx + 80}" cy="1160" rx="{180 * fl:.0f}" ry="26" fill="#ffd890" opacity="{0.16 * fl:.2f}"/>')
    # ближние дома по краям: камера проходит между ними
    k = 0.5 * u
    o.append(f'<g transform="translate({-180 * u:.1f} 0) scale({1 + k:.3f}) translate(0 0)">'
             '<rect x="-900" y="-400" width="980" height="2000" fill="#020409"/>')
    for j in range(7):
        a = window_light(900 + j, t, 0.7)
        o.append(f'<rect x="-10" y="{60 + j * 150}" width="46" height="70" fill="#ffd27a" opacity="{a * 0.8:.2f}"/>')
    o.append('</g>')
    o.append(f'<g transform="translate({1080 + 200 * u:.1f} 0) scale({1 + k:.3f}) translate(-1080 0)">'
             '<rect x="1000" y="-400" width="980" height="2000" fill="#020409"/>')
    for j in range(7):
        a = window_light(950 + j, t, 0.7)
        o.append(f'<rect x="1040" y="{120 + j * 150}" width="46" height="70" fill="#9cc0ff" opacity="{a * 0.7:.2f}"/>')
    o.append('</g>')
    return "".join(o)


def p_city(t, t0, t1):
    u = prog(t, t0, t1 - t0)
    body = my_defs() + city(t, u)
    # герой выходит из темноты под фонарь и идёт к нам
    w = prog(t, 1.4, 3.6)
    a = clamp((t - 1.4) / 0.8)
    if a > 0:
        hx = 900 - 120 * w
        body += (f'<ellipse cx="{hx:.0f}" cy="1158" rx="70" ry="12" fill="#000" opacity="{0.6 * a:.2f}"/>'
                 f'<g opacity="{a:.2f}">' + myavsik(hx, 1152 - 0.36 * 880, 0.36, t, "tired", "walk", look=(-0.3, 0.1),
                                                     seed=1.0, walk=t * 0.9, shade=0.55) + '</g>')
    return cam(body, t, t0, t1, (560, 760, 1.04), (620, 820, 1.14)), {}


# ---------------------------------------------------------------- комната: стол, ноутбук, телефон
def room(t, light=1.0, win=1.0):
    o = ['<rect data-ck="scene" x="-1200" y="-1200" width="3480" height="3800" fill="url(#rwall)"/>']
    # окно с ночным городом слева сзади
    o.append('<rect x="40" y="120" width="300" height="420" fill="#0d1d40"/>')
    r = random.Random(11)
    for k in range(9):
        x = 50 + k * 34
        top = r.randint(250, 420)
        o.append(f'<rect x="{x}" y="{top}" width="30" height="{540 - top}" fill="#081127"/>')
        for j in range(5):
            if r.random() < 0.5:
                a = window_light(300 + k * 10 + j, t, 0.8 * win)
                o.append(f'<rect x="{x + 9}" y="{top + 16 + j * 34}" width="10" height="14" fill="#ffd27a" opacity="{a:.2f}"/>')
    o.append('<rect x="40" y="120" width="300" height="420" fill="none" stroke="#04070e" stroke-width="18"/>'
             '<rect x="186" y="120" width="10" height="420" fill="#04070e"/><rect x="40" y="320" width="300" height="10" fill="#04070e"/>'
             f'<path d="M340,130 L560,1000 L-200,1000 Z" fill="#9cc0ff" opacity="{0.035 * win:.3f}"/>')
    # полка и рамка справа
    o.append('<rect x="760" y="300" width="300" height="14" fill="#050912"/>'
             '<rect x="790" y="230" width="40" height="70" fill="#14203d"/><rect x="840" y="250" width="26" height="50" fill="#1a2747"/>'
             '<rect x="900" y="210" width="100" height="90" fill="#0f1a33" stroke="#050912" stroke-width="8"/>')
    return "".join(o)


def desk(t, glow=1.0):
    """Стол: верх и передняя панель — шире кадра."""
    return ('<rect x="-1200" y="1030" width="3480" height="40" fill="#141a2b"/>'
            '<rect x="-1200" y="1070" width="3480" height="1400" fill="#070a13"/>'
            f'<rect x="-1200" y="1030" width="3480" height="6" fill="#2a3556" opacity="{0.6 + 0.4 * glow:.2f}"/>')


def laptop_back(cx, y, s, t, close=0.0, glow=1.0):
    """Ноутбук спинкой к нам, низ крышки на y; close 0…1 — крышка закрывается (видимая высота падает)."""
    w, h = 340 * s, 230 * s
    hh = h * (1 - 0.92 * ease_io(close))
    o = []
    if glow > 0:
        o.append(f'<ellipse cx="{cx:.0f}" cy="{y - h * 1.1:.0f}" rx="{330 * s:.0f}" ry="{260 * s:.0f}" fill="url(#scrglow)" opacity="{0.7 * glow:.2f}"/>')
    o.append(f'<path d="M{cx - w / 2:.0f},{y:.0f} L{cx - w / 2 + 10 * s:.0f},{y - hh:.0f} L{cx + w / 2 - 10 * s:.0f},{y - hh:.0f} L{cx + w / 2:.0f},{y:.0f} Z" '
             f'fill="#2b3142" stroke="#9cb4ff" stroke-opacity="{0.25 + 0.5 * glow:.2f}" stroke-width="{4 * s:.1f}"/>'
             f'<circle cx="{cx:.0f}" cy="{y - hh / 2:.0f}" r="{16 * s * (hh / h) + 1:.0f}" fill="#3c4458"/>'
             f'<rect x="{cx - w / 2 - 20 * s:.0f}" y="{y:.0f}" width="{w + 40 * s:.0f}" height="{14 * s:.0f}" rx="{5 * s:.0f}" fill="#3a4256"/>')
    return "".join(o)


def phone_flat(x, y, s, t, lit=0.0, buzz=0.0, col="#9cc0ff"):
    """Телефон лежит на столе экраном вверх (в перспективе); lit — экран светится, buzz — вибрирует."""
    jx = buzz * 6 * math.sin(t * 90)
    jr = buzz * 3 * math.sin(t * 70)
    o = [f'<g transform="translate({x + jx:.1f} {y:.1f}) rotate({-8 + jr:.1f})">']
    if lit > 0:
        o.append(f'<ellipse cx="0" cy="-10" rx="{230 * s:.0f}" ry="{110 * s:.0f}" fill="url(#hphoneglow)" opacity="{lit:.2f}"/>')
    o.append(f'<path d="M{-80 * s:.0f},{18 * s:.0f} L{-62 * s:.0f},{-30 * s:.0f} L{62 * s:.0f},{-30 * s:.0f} L{80 * s:.0f},{18 * s:.0f} Z" fill="#0b0c11" stroke="#30364a" stroke-width="{3 * s:.1f}"/>'
             f'<path d="M{-72 * s:.0f},{13 * s:.0f} L{-57 * s:.0f},{-25 * s:.0f} L{57 * s:.0f},{-25 * s:.0f} L{72 * s:.0f},{13 * s:.0f} Z" fill="{col}" opacity="{0.08 + 0.8 * lit:.2f}"/>')
    if buzz > 0.05:
        for side in (-1, 1):
            o.append(f'<path d="M{side * 100 * s:.0f},{-20 * s:.0f} q{side * 14 * s:.0f},{12 * s:.0f} 0,{24 * s:.0f} M{side * 118 * s:.0f},{-28 * s:.0f} '
                     f'q{side * 20 * s:.0f},{20 * s:.0f} 0,{40 * s:.0f}" stroke="#ffffff" stroke-width="{4 * s:.1f}" fill="none" opacity="{buzz:.2f}"/>')
    o.append('</g>')
    return "".join(o)


def speaking(t, spk="m"):
    """Рот героя: 0 — молчит, иначе открыт по слогам."""
    for w in WD:
        if w["speaker"] == spk and w["start"] - 0.03 <= t <= w["end"]:
            return 0.35 + 0.65 * abs(math.sin((t - w["start"]) * 17))
    return 0.0


def notif(x, y, w, title, body, t, t0, col="#ffffff", alarm=False, gone=0.0, name="n"):
    """Уведомление-баннер: выскакивает пружиной; gone 0…1 — улетает в телефон (вниз, уменьшаясь)."""
    a = pop(t, t0, 0.32)
    if a <= 0 or gone >= 1:
        return ""
    sc = (0.6 + 0.4 * a) * (1 - 0.8 * ease_io(gone))
    op = clamp(a * 2) * clamp(1 - gone * 3.2)
    ty = 520 * gone ** 2
    tx = 200 * ease_io(gone)
    h = 124
    bg = "#3a0f16" if alarm else "#141f3d"
    stroke = RED if alarm else "#2d3d6b"
    cx, cy = x + w / 2, y + h / 2
    return (f'<g data-ck="label" data-n="{name}" opacity="{op:.2f}" transform="translate({cx + tx:.1f} {cy + ty:.1f}) scale({sc:.3f}) translate({-cx:.1f} {-cy:.1f})">'
            f'<rect x="{x + 6}" y="{y + 10}" width="{w}" height="{h}" rx="30" fill="#000" opacity=".5"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="{bg}" stroke="{stroke}" stroke-width="4"/>'
            f'<rect x="{x + 26}" y="{y + 30}" width="64" height="64" rx="16" fill="{RED if alarm else BLUE}"/>'
            f'<text x="{x + 58}" y="{y + 76}" font-family="Onest" font-weight="900" font-size="40" fill="#fff" text-anchor="middle">{"!" if alarm else "₽"}</text>'
            f'<text x="{x + 112}" y="{y + 52}" font-family="Onest" font-weight="700" font-size="28" fill="#8f9bbf">{esc(title)}</text>'
            f'<text x="{x + 112}" y="{y + 96}" font-family="Onest" font-weight="800" font-size="38" fill="{col}">{body}</text></g>')


N3 = S(4)                                                # «квартиру» — баланс красным


def p_finance(t, t0, t1):
    drop = ease_io(prog(t, E(5) - 0.1, 0.6))
    lit = max(0.0, 1 - prog(t, E(5) + 0.4, 0.8)) * clamp((t - 5.2) / 0.2)
    talk = speaking(t)
    mood = "tired" if t < S(4) else ("sad" if t < E(5) else "sad")
    body = my_defs() + room(t) + laptop_back(560, 1030, 1.0, t, glow=0.8)
    body += myavsik(560, 700, 0.85, t, mood, "hands", look=(0.45, 0.6), seed=2.0, head_drop=0.55 * drop,
                    hands=[(-190, 375), (210, 375)], shade=0.5, light=("#9cc0ff", 0.12), talk=talk)
    body += laptop_back(560, 1030, 1.0, t, glow=0.0)
    body += desk(t) + phone_flat(860, 1050, 1.0, t, lit=0.3 + 0.7 * lit, buzz=bump(t, 5.35, 0.3) + bump(t, 6.3, 0.3) + bump(t, N3, 0.3))
    gone = prog(t, E(5) - 0.3, 0.4)
    body += notif(150, 130, 780, "Банк · сейчас", 'Платёж по кредиту — <tspan fill="#ff6b6b">завтра</tspan>', t, 5.35, gone=gone, name="n1")
    body += notif(150, 280, 780, "Арендодатель · сейчас", 'Аренда квартиры — через 3 дня', t, 6.3, gone=gone, name="n2")
    body += notif(150, 430, 780, "Банк · сейчас", 'Баланс: недостаточно средств', t, N3, col="#ff5a5a", alarm=True, gone=gone, name="n3")
    if t >= N3:
        body += f'<rect x="-1200" y="-1200" width="3480" height="3800" fill="url(#redglow)" opacity="{0.35 * bump(t, N3, 0.6):.2f}"/>'
    zoom_u = ease_io(prog(t, E(5) - 0.15, t1 - E(5) + 0.15))
    A = (560, 700, 1.0)
    B = (lerp(575, 790, zoom_u), lerp(705, 930, zoom_u), lerp(1.05, 1.38, zoom_u))
    return cam(body, t, t0, t1, A, B, punches=[(N3, 0.05)]), {}


# ---------------------------------------------------------------- телефон крупно: уведомления на экране блокировки
LOCK_MAIL = S(6) - 0.25


def p_lock(t, t0, t1):
    body = my_defs() + '<rect data-ck="scene" x="-1200" y="-1200" width="3480" height="3800" fill="#070a13"/>'
    body += '<path d="M-1200,1250 L2280,1250 L2280,2600 L-1200,2600 Z" fill="#04060c"/>'
    body += f'<ellipse cx="540" cy="860" rx="560" ry="620" fill="url(#hphoneglow)" opacity="{0.55 + 0.1 * math.sin(t * 3):.2f}"/>'
    body += f'<rect x="-1200" y="-1200" width="3480" height="3800" fill="url(#redglow)" opacity="{0.25 + 0.1 * math.sin(t * 4):.2f}"/>'
    x, y, w, h = 270, 400, 540, 900
    body += (f'<rect data-ck="panel" data-n="lock" x="{x - 16}" y="{y - 16}" width="{w + 32}" height="{h + 32}" rx="60" fill="#0a0c12" stroke="#2a3150" stroke-width="5"/>'
             f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="48" fill="#101a36"/>'
             f'<text x="540" y="{y + 150}" font-family="Onest" font-weight="300" font-size="110" fill="#dfe6ff" text-anchor="middle">23:47</text>'
             f'<text x="540" y="{y + 200}" font-family="Onest" font-weight="600" font-size="28" fill="#8f9bbf" text-anchor="middle">вторник, 14 октября</text>')
    rows = [("Банк", 'Платёж по кредиту — <tspan fill="#ff6b6b">завтра</tspan>', False),
            ("Арендодатель", "Аренда — через 3 дня", False),
            ("Банк", '<tspan fill="#ff5a5a">Недостаточно средств</tspan>', True)]
    newa = pop(t, LOCK_MAIL, 0.32)
    if newa > 0:
        rows = [("Работодатель", "Новое письмо", False)] + rows
    ry = y + 250 - (1 - clamp(newa)) * 0 if newa > 0 else y + 250
    for k, (ti, bo, al) in enumerate(rows):
        a = 1.0 if (newa <= 0 or k > 0) else clamp((newa - 0.88) / 0.12)
        sh = 112 * (1 - clamp(newa)) if (newa > 0 and k > 0) else 0.0   # старые съезжают вниз под новое
        yy = ry + k * 112 - sh
        o = (f'<g data-ck="label" data-n="lk{k}" opacity="{a:.2f}"><rect x="{x + 24}" y="{yy:.1f}" width="{w - 48}" height="98" rx="24" '
             f'fill="{"#3a0f16" if al else "#1b2747"}" stroke="{RED if al else "#2d3d6b"}" stroke-width="3"/>'
             f'<text x="{x + 50}" y="{yy + 38:.1f}" font-family="Onest" font-weight="700" font-size="24" fill="#8f9bbf">{esc(ti)}</text>'
             f'<text x="{x + 50}" y="{yy + 76:.1f}" font-family="Onest" font-weight="800" font-size="30" fill="#ffffff">{bo}</text></g>')
        body += o
    return cam(body, t, t0, t1, (540, 720, 1.0), (540, 700, 1.07), punches=[(LOCK_MAIL, 0.04)]), {}


# ---------------------------------------------------------------- письмо от работодателя на экране ноутбука
MAIL1 = ["К", "сожалению,", "мы", "вынуждены", "прекратить", "сотрудничество."]
MAIL1_T = [7, 8, 9, 10, 11, 13]                           # слово голоса, на котором слово письма проявляется
MAIL2 = ["Сегодня", "твой", "последний", "рабочий", "день."]
MAIL2_T = [14, 15, 16, 17, 18]


def text_lines(words, size, maxw, weight_scale=1.0):
    f = nf_draw.font(size)
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if cur and f.getlength(test) * weight_scale > maxw:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def mail_screen(t, x, y, w, h, hl=0.0):
    o = [f'<rect data-ck="panel" data-n="laptop" x="{x - 30}" y="{y - 30}" width="{w + 60}" height="{h + 60}" rx="34" fill="#11141d"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#e9edf5"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="80" rx="12" fill="#cfd6e4"/>']
    for k, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o.append(f'<circle cx="{x + 40 + k * 34}" cy="{y + 40}" r="11" fill="{c}"/>')
    o.append(f'<text x="{x + w / 2}" y="{y + 52}" font-family="Onest" font-weight="700" font-size="30" fill="#4a5470" text-anchor="middle">Входящие</text>')
    o.append(f'<g data-ck="label" data-n="mailhead"><circle cx="{x + 80}" cy="{y + 160}" r="40" fill="#4a5470"/>'
             f'<text x="{x + 80}" y="{y + 175}" font-family="Onest" font-weight="900" font-size="40" fill="#fff" text-anchor="middle">Р</text>'
             f'<text x="{x + 140}" y="{y + 150}" font-family="Onest" font-weight="800" font-size="36" fill="#141a2b">Работодатель</text>'
             f'<text x="{x + 140}" y="{y + 192}" font-family="Onest" font-weight="600" font-size="28" fill="#6b7590">Тема: сотрудничество</text></g>')
    o.append(f'<rect x="{x + 40}" y="{y + 232}" width="{w - 80}" height="3" fill="#c6cddb"/>')
    size, pitch = 52, 72
    ly = y + 310
    o.append('<g data-ck="label" data-n="mailbody">')
    for words, times in ((MAIL1, MAIL1_T), (MAIL2, MAIL2_T)):
        lines = text_lines(words, size, w - 100)
        k = 0
        for line in lines:
            spans = []
            for wd in line:
                ti = S(times[k]) - 0.05
                a = clamp((t - ti) / 0.18)
                red = words is MAIL2 and k >= 2
                col = "#d62f3a" if red and hl > 0 else "#141a2b"
                spans.append(f'<tspan fill="{col}" fill-opacity="{a:.2f}">{esc(wd)}</tspan>')
                k += 1
            if True:
                o.append(f'<text x="{x + 50}" y="{ly}" font-family="Onest" font-weight="700" font-size="{size}">{" ".join(spans)}</text>')
            ly += pitch
        ly += 30
    o.append('</g>')
    if hl > 0:                                          # красная черта под «последний рабочий день»
        o.append(f'<rect x="{x + 50}" y="{ly - 40}" width="{(w - 120) * hl:.0f}" height="8" rx="4" fill="#d62f3a"/>')
    return "".join(o)


def p_mail(t, t0, t1, close=False):
    hl = ease_out(prog(t, S(16), 0.6))
    body = my_defs() + '<rect data-ck="scene" x="-1200" y="-1200" width="3480" height="3800" fill="#05070e"/>'
    body += f'<ellipse cx="540" cy="700" rx="760" ry="640" fill="url(#scrglow)" opacity=".35"/>'
    body += mail_screen(t, 130, 250, 820, 900, hl)
    if not close:
        return cam(body, t, t0, t1, (540, 680, 0.98), (540, 720, 1.03)), {}
    return cam(body, t, t0, t1, (540, 740, 1.03), (540, 770, 1.07), punches=[(S(16), 0.04)]), {}


# ---------------------------------------------------------------- реакция и закрытый ноутбук
CLOSE_T = E(26) + 0.12


def p_react(t, t0, t1):
    close = prog(t, CLOSE_T, 0.28)
    glow = 1 - close
    if t < S(21) + 0.2:
        mood = "shock"
    elif t < S(22) - 0.1:
        mood = "angry"
    else:
        mood = "sad"
    talk = speaking(t)
    reach = ease_io(prog(t, CLOSE_T - 0.35, 0.3))
    hy = lerp(420, 210, reach)
    body = my_defs() + room(t, win=1.0)
    body += f'<rect x="-1200" y="-1200" width="3480" height="3800" fill="#000" opacity="{0.25 + 0.35 * close:.2f}"/>'
    body += myavsik(540, 650, 1.0, t, mood, "hands", look=(0.0, 0.5 if t < S(22) else 0.2), seed=2.0, head_drop=0.15 * (mood == "sad"),
                    hands=[(-170, hy + 40 * close), (170, hy + 40 * close)], shade=0.6, light=("#dce8ff", 0.3 * glow), talk=talk)
    body += laptop_back(540, 1030, 1.25, t, close=close, glow=glow * 0.9)
    body += desk(t, glow) + phone_flat(880, 1060, 1.0, t, lit=0.05)
    return cam(body, t, t0, t1, (540, 700, 1.12), (540, 690, 1.2), punches=[(S(21), 0.04), (CLOSE_T + 0.2, 0.06)]), {}


VIB = (S(27) - 1.05, S(27) - 0.5)


def p_dark(t, t0, t1):
    buzz = sum(bump(t, v, 0.4) * 1.4 for v in VIB)
    lit = clamp((t - VIB[0]) / 0.15)
    body = my_defs() + room(t, win=0.8)
    body += '<rect x="-1200" y="-1200" width="3480" height="3800" fill="#000" opacity=".55"/>'
    body += myavsik(540, 700, 0.85, t, "sad", "hands", look=(0.2 + 0.4 * lit, 0.7), seed=2.0, head_drop=1.0 - 0.6 * lit,
                    hands=[(-190, 330), (190, 330)], shade=0.7, light=("#9cc0ff", 0.18 * lit))
    body += laptop_back(540, 1030, 1.0, t, close=1.0, glow=0.0)
    body += desk(t, 0.2) + phone_flat(820, 1050, 1.0, t, lit=lit, buzz=clamp(buzz))
    return cam(body, t, t0, t1, (560, 760, 1.0), (700, 860, 1.15), punches=[(v, 0.03) for v in VIB]), {}


# ---------------------------------------------------------------- переписка
FRIEND, ME = "z", "m"
GOOD = {"SAVAGE", "обучение,", "наставник", "личная", "реферальная", "ссылка"}
MSGS = [  # (кто, текст, время появления)
    (FRIEND, "Привет! Слышал, у тебя проблемы с работой.", S(27) - 0.1),
    (FRIEND, "Есть возможность присоединиться к нашей онлайн-команде SAVAGE.", S(35) - 0.1),
    (ME, "А что за команда? Чем занимаетесь?", S(42) - 0.05),
    (FRIEND, "Мы работаем с моделями: они ведут онлайн-трансляции.", S(48) - 0.1),
    (FRIEND, "Общение со зрителями, хобби, готовка, интерактивы.", S(55) - 0.1),
    (FRIEND, "Сейчас ищем агентов, которые помогают привлекать новых моделей. Всем 18+", S(61) - 0.1),
    (FRIEND, "Всё расскажу. У нас есть обучение, наставник и личная реферальная ссылка для агентов.", S(72) - 0.1),
    (ME, "А как всё это работает?", S(85) - 0.05),
]
HL_T = S(77) - 0.05                                     # «обучение, наставник…» зеленеет
B_SIZE, B_PITCH, B_PAD, B_MAXW = 44, 58, 30, 560
PH = dict(x=150, y=150, w=780, h=1140)
AREA = (PH["y"] + 170, PH["y"] + PH["h"] - 150)        # лента сообщений


def _bubble_layout():
    out = []
    for who, text, ta in MSGS:
        lines = text_lines(text.split(), B_SIZE, B_MAXW, 0.93)
        f = nf_draw.font(B_SIZE)
        wmax = max(f.getlength(" ".join(ln)) * 0.93 for ln in lines)
        out.append(dict(who=who, lines=lines, ta=ta, w=wmax + 2 * B_PAD, h=len(lines) * B_PITCH + 2 * B_PAD - 10))
    return out


BUB = _bubble_layout()


def chat(t):
    p = PH
    o = [f'<rect data-ck="panel" data-n="phone" x="{p["x"] - 18}" y="{p["y"] - 18}" width="{p["w"] + 36}" height="{p["h"] + 36}" rx="70" fill="#0a0c12" stroke="#2a3150" stroke-width="5"/>',
         f'<rect x="{p["x"]}" y="{p["y"]}" width="{p["w"]}" height="{p["h"]}" rx="56" fill="#0c1428"/>',
         f'<rect x="{p["x"]}" y="{p["y"]}" width="{p["w"]}" height="150" rx="56" fill="#111d3a"/>',
         f'<rect x="{p["x"]}" y="{p["y"] + 100}" width="{p["w"]}" height="50" fill="#111d3a"/>',
         f'<g data-ck="label" data-n="chathead"><path d="M{p["x"] + 50},{p["y"] + 80} l18,-18 m-18,18 l18,18" stroke="#8fa6e0" stroke-width="6" stroke-linecap="round"/>'
         f'<circle cx="{p["x"] + 130}" cy="{p["y"] + 80}" r="40" fill="#2a3b6b"/>'
         f'<text x="{p["x"] + 130}" y="{p["y"] + 95}" font-family="Onest" font-weight="900" font-size="38" fill="#fff" text-anchor="middle">З</text>'
         f'<text x="{p["x"] + 192}" y="{p["y"] + 74}" font-family="Onest" font-weight="800" font-size="38" fill="#ffffff">Знакомый</text>'
         f'<text x="{p["x"] + 192}" y="{p["y"] + 114}" font-family="Onest" font-weight="600" font-size="28" fill="{GREEN}">в сети</text></g>']
    # лента: появившиеся пузыри снизу вверх, прокрутка пружиной
    shown = [b for b in BUB if t >= b["ta"]]
    typing = [m for m in BUB if m["who"] == FRIEND and m["ta"] - 0.9 <= t < m["ta"]]
    end_dots = t >= E(89) + 0.35
    gap = 34
    tot = sum(b["h"] + gap for b in shown) + (110 if typing or end_dots else 0)
    area_h = AREA[1] - AREA[0]
    # прокрутка к новому пузырю за 0,35 с
    def total_at(tt):
        sh = [b for b in BUB if tt >= b["ta"]]
        ty = [m for m in BUB if m["who"] == FRIEND and m["ta"] - 0.9 <= tt < m["ta"]]
        return sum(b["h"] + gap for b in sh) + (110 if ty or tt >= E(89) + 0.35 else 0)
    target = max(0.0, tot - area_h)
    prev = max(0.0, total_at(t - 0.35) - area_h)
    scroll = lerp(prev, target, ease_out(clamp(1.0)))  # target; плавность ниже
    k = 0.0
    for b in BUB:
        for tt in (b["ta"], b["ta"] - 0.9):
            if 0 <= t - tt < 0.35:
                k = ease_out((t - tt) / 0.35)
                scroll = lerp(prev, target, k)
    y = AREA[0] - scroll
    o.append(f'<clipPath id="feed"><rect x="{p["x"]}" y="{AREA[0] - 6}" width="{p["w"]}" height="{area_h + 12}"/></clipPath><g clip-path="url(#feed)">')
    for i, b in enumerate(shown):
        a = pop(t, b["ta"], 0.3)
        fade = clamp((y - AREA[0] + 45) / 45)          # уезжает под шапку — гаснет
        mine = b["who"] == ME
        bx = p["x"] + p["w"] - 36 - b["w"] if mine else p["x"] + 36
        fill = "#2756d6" if mine else "#1c2a4f"
        sc = 0.7 + 0.3 * a
        ox = bx + (b["w"] if mine else 0)
        hl = clamp((t - HL_T) / 0.3) if i == 6 else 0.0
        glow = ""
        if hl > 0:
            glow = (f'<rect x="{bx - 10}" y="{y - 10}" width="{b["w"] + 20}" height="{b["h"] + 20}" rx="40" fill="none" stroke="{GREEN}" '
                    f'stroke-width="5" opacity="{hl * (0.6 + 0.4 * math.sin(t * 5)):.2f}"/>')
        o.append(f'<g data-ck="label" data-n="b{i}" opacity="{clamp(a * 2) * fade:.2f}" transform="translate({ox:.1f} {y + b["h"]:.1f}) scale({sc:.3f}) translate({-ox:.1f} {-(y + b["h"]):.1f})">'
                 + glow + f'<rect x="{bx:.1f}" y="{y:.1f}" width="{b["w"]:.1f}" height="{b["h"]:.1f}" rx="30" fill="{fill}"/>')
        ly = y + B_PAD + 30
        for ln in b["lines"]:
            spans = []
            for wd in ln:
                good = wd.rstrip(".,!?") in {g.rstrip(".,") for g in GOOD} and (i == 1 and wd.startswith("SAVAGE") or i == 6)
                if good and (i == 1 or hl > 0):
                    spans.append(f'<tspan fill="{GREEN}" font-weight="900">{esc(wd)}</tspan>')
                else:
                    spans.append(esc(wd))
            o.append(f'<text x="{bx + B_PAD:.1f}" y="{ly:.1f}" font-family="Onest" font-weight="600" font-size="{B_SIZE}" fill="#ffffff">{" ".join(spans)}</text>')
            ly += B_PITCH
        o.append('</g>')
        y += b["h"] + gap
    if typing or end_dots:                              # «печатает…» — три точки
        a = 1.0
        o.append(f'<g data-ck="label" data-n="dots" opacity="{a:.2f}"><rect x="{p["x"] + 36}" y="{y:.1f}" width="150" height="84" rx="30" fill="#1c2a4f"/>')
        for d in range(3):
            yy = y + 42 - 8 * max(0.0, math.sin(t * 9 - d * 0.8))
            o.append(f'<circle cx="{p["x"] + 76 + d * 36}" cy="{yy:.1f}" r="10" fill="#8fa6e0"/>')
        o.append('</g>')
    o.append('</g>')
    # поле ввода
    o.append(f'<rect x="{p["x"] + 30}" y="{p["y"] + p["h"] - 120}" width="{p["w"] - 150}" height="84" rx="42" fill="#18223f"/>'
             f'<text x="{p["x"] + 70}" y="{p["y"] + p["h"] - 66}" font-family="Onest" font-weight="600" font-size="32" fill="#5d6a90">Сообщение</text>'
             f'<circle cx="{p["x"] + p["w"] - 70}" cy="{p["y"] + p["h"] - 78}" r="42" fill="{BLUE}"/>'
             f'<path d="M{p["x"] + p["w"] - 88},{p["y"] + p["h"] - 78} l36,0 m-14,-14 l14,14 l-14,14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>')
    return "".join(o)


def chat_bg(t):
    o = ['<rect data-ck="scene" x="-1200" y="-1200" width="3480" height="3800" fill="#050912"/>',
         f'<ellipse cx="540" cy="700" rx="{700 + 20 * math.sin(t * 1.3):.0f}" ry="760" fill="url(#hphoneglow)" opacity=".45"/>']
    r = random.Random(77)
    for k in range(14):                                  # пылинки в свете экрана
        x = (r.randint(-100, 1180) + t * 9 * (1 + k % 3)) % 1300 - 110
        y = (r.randint(0, 1400) - t * 14 * (1 + k % 2)) % 1500 - 60
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice([2, 3, 4])}" fill="#bcd0ff" opacity="{0.12 + 0.1 * math.sin(t * 2 + k):.2f}"/>')
    return "".join(o)


def p_chat(t, t0, t1, A=(540, 705, 1.0), B=(540, 705, 1.04), rot=0.0, punches=()):
    buzz = bump(t, S(27) - 0.1, 0.3) * 0.0
    body = my_defs() + chat_bg(t) + chat(t)
    return cam(body, t, t0, t1, A, B, punches=punches, rot=rot + buzz, enter=0.015), {}


def p_hero_phone(t, t0, t1, mood="curious", A=(540, 640, 1.0), B=(540, 620, 1.08), look=(0.0, 0.75), punches=()):
    body = my_defs() + room(t, win=0.7) + '<rect x="-1200" y="-1200" width="3480" height="3800" fill="#000" opacity=".5"/>'
    lean = 0.0
    body += myavsik(540, 560, 1.15, t, mood, "phone", look=look, seed=2.0, head_drop=lean,
                    phone=dict(y=190, glow=1.0, buzz=0.0, scale=1.1), shade=0.45, light=("#9cc0ff", 0.38), talk=speaking(t), legs=False)
    body += ('<rect x="-1200" y="1160" width="3480" height="1400" fill="#04060c"/>'
             '<rect x="-1200" y="1156" width="3480" height="6" fill="#1a2547"/>')
    return cam(body, t, t0, t1, A, B, punches=punches), {}


# ---------------------------------------------------------------- финал: затемнение, «ПРОДОЛЖЕНИЕ СЛЕДУЕТ…», логотип
FIN0 = E(89) + 1.05                                      # уход в чёрное
CONT_T = FIN0 + 0.15
LOGO_T = CONT_T + 1.75
PART_T = LOGO_T + 0.7


def p_final(t, t0, t1):
    o = ['<rect data-ck="scene" x="-1200" y="-1200" width="3480" height="3800" fill="#03060f"/>']
    r = random.Random(9)
    for k in range(30):                                  # искры дрейфуют вверх
        x = r.randint(0, 1080) + 20 * math.sin(t * 0.7 + k)
        y = (r.randint(0, 1500) - t * (20 + k % 5 * 8)) % 1450 - 40
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice([2, 3, 4])}" fill="{RED if k % 4 == 0 else "#7f9cff"}" opacity="{0.15 + 0.15 * math.sin(t * 3 + k):.2f}"/>')
    # «ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» — проявляется по буквам и уходит перед логотипом
    s = "ПРОДОЛЖЕНИЕ СЛЕДУЕТ…"
    n = int(clamp((t - CONT_T) / 0.7) * len(s))
    out_a = 1 - prog(t, LOGO_T - 0.3, 0.25)
    if n > 0 and out_a > 0:
        o.append(f'<g data-ck="label" data-n="cont" opacity="{out_a:.2f}"><text x="540" y="700" font-family="Onest" font-weight="900" font-size="58" '
                 f'fill="#ffffff" text-anchor="middle" letter-spacing="2">{esc(s[:n])}</text></g>')
    if t >= LOGO_T:
        a = pop(t, LOGO_T, 0.3)
        sc = (0.6 + 0.4 * a) * (1 + 0.06 * bump(t, LOGO_T, 0.4)) * (1 + 0.025 * (t - LOGO_T))
        o.append(f'<circle cx="540" cy="560" r="{520 * clamp(a):.0f}" fill="url(#redglow)" opacity="{0.5 * (1 - 0.6 * prog(t, LOGO_T, 1.2)):.2f}"/>')
        o.append(f'<g transform="translate(540 560) scale({sc:.3f}) translate(-540 -560)" opacity="{clamp(a * 2):.2f}">'
                 + brand.logo(540, 560, 180, bar=ease_out(prog(t, LOGO_T + 0.1, 0.4)), glow=1.0 - 0.5 * prog(t, LOGO_T, 1.0)) + '</g>')
    if t >= PART_T:
        a = clamp((t - PART_T) / 0.35)
        dy = 30 * (1 - ease_out(a))
        o.append(f'<g data-ck="label" data-n="part" opacity="{a:.2f}" transform="translate(0 {dy:.1f})">'
                 f'<text x="540" y="860" font-family="Onest" font-weight="900" font-size="56" fill="{RED}" text-anchor="middle">ЧАСТЬ 2</text>'
                 f'<text x="540" y="950" font-family="Onest" font-weight="900" font-size="50" fill="#ffffff" text-anchor="middle">КАК УСТРОЕНА</text>'
                 f'<text x="540" y="1015" font-family="Onest" font-weight="900" font-size="50" fill="#ffffff" text-anchor="middle">КОМАНДА SAVAGE?</text></g>')
    z = 1.0 + 0.02 * (t - t0)
    return f'<g transform="translate(540 679) scale({z:.4f}) translate(-540 -679)">{"".join(o)}</g>', {}


# ---------------------------------------------------------------- надписи сцен (крупнее субтитров, сверху)
CAPS = [  # (строки [(слово, цвет)], появление, уход)
    ([[("Иногда", None), ("жизнь", None), ("меняется", None)], [("за", None), ("один", None), ("день…", RED)]], 0.55, 4.95),
    ([[("Долги.", RED), ("Кредиты.", RED)], [("Постоянные", None), ("расходы.", None)]], E(5) + 0.2, S(8) - 0.12),
    ([[("И", None), ("вот", None), ("он", None), ("остался", None)], [("без", RED), ("работы", RED)]], CLOSE_T + 0.1, S(27) - 0.08),
]
CAP_SIZE, CAP_PITCH, CAP_Y = 76, 92, 190


def caption(t):
    for lines, a0, a1 in CAPS:
        if not (a0 <= t < a1):
            continue
        out_a = 1 - prog(t, a1 - 0.3, 0.3)
        o = ['<rect x="0" y="0" width="1080" height="430" fill="url(#topsh)"/><g data-ck="label" data-n="cap">']
        k = 0
        for li, ln in enumerate(lines):
            y = CAP_Y + li * CAP_PITCH + CAP_SIZE * 0.7
            spans = []
            for wd, col in ln:
                a = clamp((t - (a0 + k * 0.16)) / 0.25) * out_a
                spans.append(f'<tspan fill="{col or "#ffffff"}" fill-opacity="{a:.2f}">{esc(wd)}</tspan>')
                k += 1
            o.append(f'<text x="540" y="{y + 5:.0f}" font-family="Onest" font-weight="900" font-size="{CAP_SIZE}" '
                     f'fill="#000" fill-opacity="{0.5 * out_a:.2f}" text-anchor="middle">{esc(" ".join(w for w, _ in ln))}</text>'
                     f'<text x="540" y="{y:.0f}" font-family="Onest" font-weight="900" font-size="{CAP_SIZE}" text-anchor="middle">{" ".join(spans)}</text>')
        return "".join(o) + '</g>'
    return ""


# ---------------------------------------------------------------- субтитры: нижняя четверть, белые, ключевые красным/зелёным
SUB_SIZE, SUB_PITCH, SUB_Y = 62, 76, 1600
HIDE = {"мявсик"}
SHOW = {"сэвидж": "SAVAGE", "восемнадцать": "18+", "плюс": ""}
KEY = {"кредит": RED, "квартиру": RED, "сожалению": RED, "прекратить": RED, "последний": RED, "рабочий": RED, "день": RED,
       "издеваетесь": RED, "делать": RED, "проблемы": RED, "SAVAGE": GREEN, "онлайн-команде": GREEN, "команда": GREEN,
       "обучение": GREEN, "наставник": GREEN, "реферальная": GREEN, "ссылка": GREEN, "работает": GREEN, "18+": GREEN}


def _norm(w):
    return w.strip(".,!?:…").lower()


def _sub_chunks():
    chunks, cur = [], []
    for i, w in enumerate(WD):
        n = _norm(w["word"])
        if n in HIDE:
            disp = ""
        elif n in SHOW:
            disp = SHOW[n]
        else:
            disp = w["word"].strip(".,:")
            if disp.endswith("…") and not disp[:-1]:
                disp = ""
        if disp:
            cur.append((disp, w["start"], w["end"]))
        last = i + 1 == len(WD) or WD[i + 1]["line"] != w["line"]
        clit = bool(cur) and cur[-1][0].lower() in {"с", "к", "у", "в", "и", "за", "на", "а", "что", "мы", "они"}
        brk = (w["word"][-1:] in ".!?:…" or (w["word"][-1:] == "," and len(cur) >= 2) or len(cur) >= 4
               or sum(len(x[0]) + 1 for x in cur) > 20) and not clit
        if cur and (last or brk):
            chunks.append(cur)
            cur = []
    out = []
    for k, c in enumerate(chunks):
        nxt = chunks[k + 1][0][1] if k + 1 < len(chunks) else DURATION
        out.append(dict(t0=c[0][1] - 0.08, t1=min(nxt - 0.08, c[-1][2] + 0.6), words=c))
    return out


SUBS = _sub_chunks()


def subtitle(t, ch):
    words = [w for w, _, _ in ch["words"]]
    lines = text_lines([w.upper() for w in words], SUB_SIZE, 960)
    o, k = [], 0
    n = len(lines)
    for li, ln in enumerate(lines):
        y = SUB_Y + (li - (n - 1) / 2) * SUB_PITCH + SUB_SIZE * 0.35
        spans = []
        for wd in ln:
            src, st, _ = ch["words"][k]
            said = t >= st - 0.02
            col = KEY.get(src.strip("?!…").lower(), KEY.get(src.strip("?!…"), "#ffffff")) if said else "#7d8499"
            spans.append(f'<tspan fill="{col}">{esc(wd)}</tspan>')
            k += 1
        o.append(f'<text x="540" y="{y + 5:.0f}" font-family="Onest" font-weight="900" font-size="{SUB_SIZE}" fill="#000" opacity=".5" '
                 f'text-anchor="middle">{esc(" ".join(ln))}</text>'
                 f'<text x="540" y="{y:.0f}" font-family="Onest" font-weight="900" font-size="{SUB_SIZE}" text-anchor="middle">{" ".join(spans)}</text>')
    return "".join(o)


# ---------------------------------------------------------------- план монтажа
def _plan():
    c = [0.0, 5.15, E(5) + 0.1, S(8) - 0.1, S(14) - 0.06, S(19) - 0.09, CLOSE_T + 0.33, S(27) - 0.06, S(35) - 0.15, S(42) - 0.12,
         S(48) - 0.08, S(55) - 0.08, S(58) - 0.06, S(61) - 0.08, S(72) - 0.08, S(77) - 0.4, S(85) - 0.1, E(89) + 0.25, FIN0,
         DURATION]
    fns = [p_city, p_finance, p_lock,
           lambda t, a, b: p_mail(t, a, b),
           lambda t, a, b: p_mail(t, a, b, close=True),
           p_react, p_dark,
           lambda t, a, b: p_chat(t, a, b, (540, 705, 0.98), (540, 690, 1.03)),
           lambda t, a, b: p_chat(t, a, b, (525, 715, 1.02), (550, 705, 1.04), rot=-1.2, punches=[(S(41), 0.02)]),
           lambda t, a, b: p_hero_phone(t, a, b, "curious", punches=[(S(45), 0.03)]),
           lambda t, a, b: p_chat(t, a, b, (540, 705, 1.0), (540, 700, 1.04)),
           lambda t, a, b: p_chat(t, a, b, (555, 712, 1.03), (535, 700, 1.04), rot=1.0),
           lambda t, a, b: p_hero_phone(t, a, b, "focused", A=(560, 600, 1.06), B=(540, 620, 1.14), look=(0.1, 0.8)),
           lambda t, a, b: p_chat(t, a, b, (540, 705, 0.99), (540, 712, 1.03), punches=[(S(70), 0.02)]),
           lambda t, a, b: p_chat(t, a, b, (530, 712, 1.0), (545, 705, 1.03), rot=-1.0),
           lambda t, a, b: p_chat(t, a, b, (540, 712, 1.02), (540, 718, 1.045), punches=[(HL_T + 0.05, 0.02)]),
           lambda t, a, b: p_hero_phone(t, a, b, "curious", A=(540, 560, 1.12), B=(540, 560, 1.24), look=(0.0, 0.7)),
           lambda t, a, b: p_chat(t, a, b, (540, 708, 1.0), (540, 712, 1.035)),
           p_final]
    assert len(fns) == len(c) - 1
    return [(c[i], c[i + 1], fns[i]) for i in range(len(fns))]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    for a, b, fn in PLAN:
        if a <= t < b or b == DURATION:
            body, hd = fn(t, a, b)
            break
    fade = 0.0
    if FIN0 - 0.45 <= t < FIN0:
        fade = prog(t, FIN0 - 0.45, 0.45)
    out = [nf_draw.base_bg(), body,
           f'<rect width="1080" height="1920" fill="#000" opacity="{fade:.2f}"/>' if fade > 0 else "",
           f'<rect x="0" y="{PIC_H}" width="1080" height="{1920 - PIC_H}" fill="url(#band)"/>',
           f'<rect x="0" y="{PIC_H - 2}" width="1080" height="4" fill="#1a2547"/>',
           '<rect width="1080" height="1920" fill="url(#vign)"/>',
           caption(t)]
    if t < FIN0 - 0.2:
        for ch in SUBS:
            if ch["t0"] <= t < ch["t1"]:
                out.append(subtitle(t, ch))
                break
    if t < 0.4:                                          # вход из чёрного
        out.append(f'<rect width="1080" height="1920" fill="#000" opacity="{1 - t / 0.4:.2f}"/>')
    return svg("".join(out))


# ---------------------------------------------------------------- звуки владельца (assets/sfx/reels/library.json): пик — на событие
def _sounds():
    c = dict(zip(["fin", "lock", "mail", "mail2", "react", "dark", "c1", "c2", "h1", "c3", "c4", "h2", "c5", "c6", "c7", "h3", "c8", "final"], CUTS))
    s = [("swoosh_deep", 0.25, "камера влетает в ночной город"),
         ("swoosh", 0.6, "надпись «Иногда жизнь меняется…»"),
         ("fast_whoosh", c["fin"], "склейка к столу"),
         ("keyboard_soft", 5.35, "уведомление 1: телефон дрогнул"), ("keyboard_soft", 6.3, "уведомление 2"),
         ("shock", N3, "уведомление 3: «Баланс: недостаточно средств» красным"),
         ("swoosh", E(5) - 0.2, "уведомления улетают в телефон"),
         ("fast_whoosh", c["lock"], "камера к телефону"),
         ("keyboard_soft", LOCK_MAIL, "уведомление «Работодатель · Новое письмо»"),
         ("typing", c["mail"] + 0.1, "письмо от работодателя открывается"),
         ("fast_whoosh", c["mail2"], "ближе к «Сегодня твой последний…»"),
         ("fast_glitch", S(16), "«последний рабочий день» краснеет"),
         ("swoosh", c["react"], "склейка на лицо героя"),
         ("swoosh_deep", CLOSE_T + 0.2, "ноутбук захлопнут"),
         ("oof", CLOSE_T + 0.24, "удар крышки"),
         ("swoosh", CLOSE_T + 0.35, "надпись «И вот он остался без работы»"),
         ("fast_glitch", VIB[0] + 0.1, "телефон вибрирует (1)"), ("fast_glitch", VIB[1] + 0.1, "телефон вибрирует (2)"),
         ("fast_whoosh", c["c1"], "склейка на экран переписки"),
         ("keyboard_soft", MSGS[0][2], "сообщение 1"),
         ("typing", MSGS[1][2] - 0.8, "«печатает…»"), ("keyboard_soft", MSGS[1][2], "сообщение 2: SAVAGE"),
         ("swoosh", c["h1"], "склейка на героя с телефоном"),
         ("keyboard_soft", MSGS[2][2], "ответ героя уходит"),
         ("fast_whoosh", c["c3"], "склейка на экран"), ("keyboard_soft", MSGS[3][2], "сообщение 4"),
         ("keyboard_soft", MSGS[4][2], "сообщение 5"),
         ("swoosh", c["h2"], "склейка на героя: читает"),
         ("fast_whoosh", c["c5"], "склейка на экран"), ("keyboard_soft", MSGS[5][2], "сообщение 6: «Всем 18+»"),
         ("typing", MSGS[6][2] - 0.8, "«печатает…»"), ("keyboard_soft", MSGS[6][2], "сообщение 7"),
         ("level_up", HL_T + 0.05, "«обучение, наставник, реферальная ссылка» зеленеет"),
         ("swoosh", c["h3"], "склейка: герой ближе к экрану"),
         ("keyboard_soft", MSGS[7][2], "вопрос героя уходит"),
         ("typing", E(89) + 0.35, "знакомый печатает ответ…"),
         ("swoosh_deep", FIN0 - 0.2, "затемнение"),
         ("typing", CONT_T + 0.05, "«ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» печатается"),
         ("riser", LOGO_T, "подъём к логотипу"), ("shock", LOGO_T, "удар на логотипе SAVAGE"),
         ("swoosh", PART_T, "«ЧАСТЬ 2 — КАК УСТРОЕНА КОМАНДА SAVAGE?»")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
