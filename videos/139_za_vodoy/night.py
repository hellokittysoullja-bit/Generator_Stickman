"""Рилс 139 «Пошёл за водой» — формат «ночь» (scripts/night_format), как 137 v2 / 138, без студии. Сцены свои: тёмная
дневная комната со столом и жалюзи, коридор с дверью на кухню в конце, кухня с раковиной; перебивка — тёмная вода с
пузырями. Сценарий — retention_tz.md, шаг 5, дословно. frame(t) → SVG.

Тайминг — пословно из voice/words_fixed.json (nf_words.py, nf_tighten.py — паузы между фразами ≤ 0,35 с). Планы ≤ 2 с,
цепочка «посуда, телефон, видео про енотов, носок» — склейка на каждом слове. Движение — от событий и склеек: влёт плана,
удары камеры на словах, пружинные входы, наезд за план; ручная качка камеры мягкая (≤ ±12 px). Слои размечены data-ck
для nf_check_layout.py.
"""
import json
import math
import os
import random
import sys

import nf_draw
from nf_draw import (GREEN, ORANGE, RED, CREAM, base_bg, bump, card, cat, clamp, ease_out, esc, phone_frame, plate, pop,
                     prog, red_flash, stamp, subtitle, svg, txt)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import anim  # noqa: E402  (влёт хука по правилам 28–29)

WD = json.load(open(os.path.join(HERE, "voice", "words_fixed.json")))


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


DURATION = round(E(74) + 0.7, 2)
PHRASES = [(0, 6), (7, 9), (10, 17), (18, 28), (29, 37), (38, 44), (45, 53), (54, 64), (65, 74)]

CHUNKS = [((0, 2), {2: ORANGE}), ((3, 6), {6: RED}), ((7, 9), {9: RED}), ((10, 12), {12: ORANGE}), ((13, 13), {13: ORANGE}),
          ((14, 16), {16: ORANGE}), ((17, 17), {17: ORANGE}), ((18, 21), {21: GREEN}), ((22, 25), {23: RED}),
          ((26, 28), {28: RED}), ((29, 33), {31: GREEN, 33: GREEN}), ((34, 37), {35: GREEN}), ((38, 40), {40: GREEN}),
          ((41, 44), {44: GREEN}), ((45, 46), {46: ORANGE}), ((47, 49), {48: RED}), ((50, 53), {51: GREEN, 53: GREEN}),
          ((54, 55), {55: ORANGE}), ((56, 60), {58: GREEN, 59: GREEN, 60: GREEN}), ((61, 64), {63: GREEN, 64: GREEN}),
          ((65, 70), {70: GREEN}), ((71, 74), {74: ORANGE})]


def _chunks():
    out = []
    for (a, b), key in CHUNKS:
        words = [(WD[i]["word"].strip(), S(i)) for i in range(a, b + 1)]
        out.append(dict(t0=0.0 if a == 0 else S(a) - 0.05, words=words, key={i - a: c for i, c in key.items()}, end=E(b)))
    for k, c in enumerate(out):
        nxt = out[k + 1]["t0"] if k + 1 < len(out) else DURATION
        c["t1"] = min(nxt, c["end"] + 0.7)
    return out


SUBS = _chunks()
HOOK_HIT = round(S(4) + 0.15, 3)          # «вернУлся» — второй удар камерой
BLUE = "#4fb3ff"


def bump(t, t0, dur=0.35):
    """nf_draw.bump без комплексного числа на границе (x чуть > 1 от округления)."""
    if t < t0 or t > t0 + dur:
        return 0.0
    x = min(1.0, (t - t0) / dur)
    return math.sin(math.pi * x) * (1 - x) ** 0.5


# ---------------------------------------------------------------- камера: события и склейки, качка мягкая
ZOOM_MIN, DRIFT, PUNCH = 0.30, 110.0, 1.5


def cam(content, t, t0, t1, z0=1.0, z1=1.14, cx=540, cy=780, dx=30.0, punches=()):
    """Наезд за план ≥ ZOOM_MIN (движение от склейки к склейке), дрейф DRIFT px за план, удары на событиях ×PUNCH."""
    dz = z1 - z0
    z1 = z0 + max(ZOOM_MIN, abs(dz) * 1.3) * (1 if dz >= 0 else -1)
    dx = DRIFT * (1 if dx >= 0 else -1)
    punches = [(a, b * PUNCH) for a, b in punches]
    inner = nf_draw.cam(content, t, t0, t1, z0, z1, cx, cy, dx, punches, True)
    sx = 7 * math.sin(t * 2.3) + 3 * math.sin(t * 5.9)
    sy = 5 * math.cos(t * 1.9) + 2 * math.sin(t * 6.3)
    rot = 0.5 * math.sin(t * 1.7)
    return f'<g transform="translate({sx:.1f} {sy:.1f}) rotate({rot:.2f} 540 780)">{inner}</g>'


def dima(*a, **k):
    k["live"] = True
    return nf_draw.dima(*a, **k)


def glass(x, y, s=1.0, level=0.0, glow=0.0, t=0.0):
    """Стакан: низ в (x, y); level 0…1 — вода с волной; glow — голубое свечение «цели»."""
    h, wt, wb = 130 * s, 46 * s, 37 * s
    o = []
    if glow > 0:
        o.append(f'<circle cx="{x:.0f}" cy="{y - h / 2:.0f}" r="{150 * s:.0f}" fill="url(#waterglow)" opacity="{glow:.2f}"/>')
    if level > 0:
        lh = h * clamp(level) * 0.92
        wl = wb + (wt - wb) * lh / h
        wv = 5 * s * math.sin(t * 9)
        o.append(f'<path d="M{x - wb:.0f},{y:.0f} L{x - wl:.0f},{y - lh:.0f} Q{x:.0f},{y - lh + wv:.0f} {x + wl:.0f},{y - lh:.0f} '
                 f'L{x + wb:.0f},{y:.0f} Z" fill="{BLUE}" opacity=".85"/>')
    o.append(f'<path d="M{x - wt:.0f},{y - h:.0f} L{x + wt:.0f},{y - h:.0f} L{x + wb:.0f},{y:.0f} L{x - wb:.0f},{y:.0f} Z" '
             f'fill="#cfe9ff" fill-opacity=".22" stroke="#eaf6ff" stroke-width="{5 * s:.1f}" stroke-linejoin="round"/>'
             f'<path d="M{x - wt + 12 * s:.0f},{y - h + 14 * s:.0f} L{x - wb + 10 * s:.0f},{y - 14 * s:.0f}" stroke="#ffffff" '
             f'stroke-width="{6 * s:.1f}" opacity=".55" stroke-linecap="round"/>')
    return "".join(o)


def rays(x, y, r, t, col=BLUE, a=0.35, n=14, speed=70.0):
    """Лучи-веер за предметом, который сейчас главный (цель, стакан, номер правила): медленно вращаются."""
    if a <= 0.01:
        return ""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) rotate({t * speed % 360:.1f})" opacity="{a:.2f}">']
    w = math.pi / n * 0.55
    for k in range(n):
        an = 2 * math.pi * k / n
        o.append(f'<path d="M0,0 L{r * math.cos(an - w):.0f},{r * math.sin(an - w):.0f} L{r * math.cos(an + w):.0f},{r * math.sin(an + w):.0f} Z" fill="{col}"/>')
    o.append('</g>')
    return "".join(o)


def arm(cx, cy, s, t, side=1, lift=0.0, item="glass", level=0.0, glow=0.0, reach=0.0):
    """Рука Димы (side 1 — справа, −1 — слева) с предметом: стакан или пустая ладонь. Возвращает (svg, x, y кисти)."""
    R = 125 * s
    sh = cy + R * 0.92
    hx = cx + side * (250 + reach) * s
    hy = cy + 170 * s - lift * s + 6 * s * math.sin(t * 2.3)
    o = [f'<path d="M{cx + side * 175 * s:.0f},{sh + 90 * s:.0f} Q{cx + side * 250 * s:.0f},{sh + 40 * s:.0f} {hx:.0f},{hy + 20 * s:.0f}" '
         f'fill="none" stroke="#d9ab35" stroke-width="{74 * s:.0f}" stroke-linecap="round"/>']
    if item == "glass":
        o.append(glass(hx, hy + 30 * s, s, level, glow, t))
        o.append(f'<circle cx="{hx:.0f}" cy="{hy + 4 * s:.0f}" r="{34 * s:.0f}" fill="#efc7a9"/>')
    else:                                              # пустая ладонь вверх
        o.append(f'<ellipse cx="{hx:.0f}" cy="{hy - 6 * s:.0f}" rx="{44 * s:.0f}" ry="{26 * s:.0f}" fill="#efc7a9"/>'
                 f'<path d="M{hx - 34 * s:.0f},{hy - 20 * s:.0f} q{34 * s:.0f},{18 * s:.0f} {68 * s:.0f},0" stroke="#d9a98a" '
                 f'stroke-width="{5 * s:.1f}" fill="none"/>')
    return "".join(o), hx, hy


def my_defs():
    return ('<defs><linearGradient id="dwall" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100">'
            '<stop offset="0" stop-color="#102a2e"/><stop offset=".35" stop-color="#12292c"/><stop offset=".7" stop-color="#081416"/>'
            '<stop offset="1" stop-color="#081416"/></linearGradient>'
            '<linearGradient id="cwall" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100">'
            '<stop offset="0" stop-color="#2a1d14"/><stop offset=".35" stop-color="#23180f"/><stop offset=".7" stop-color="#0f0a07"/>'
            '<stop offset="1" stop-color="#0f0a07"/></linearGradient>'
            '<linearGradient id="kwall" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100">'
            '<stop offset="0" stop-color="#1b2634"/><stop offset=".35" stop-color="#18212d"/><stop offset=".7" stop-color="#0a0e14"/>'
            '<stop offset="1" stop-color="#0a0e14"/></linearGradient>'
            '<linearGradient id="wbg" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100">'
            '<stop offset="0" stop-color="#0c2238"/><stop offset=".4" stop-color="#0b1c30"/><stop offset=".75" stop-color="#060c16"/>'
            '<stop offset="1" stop-color="#060c16"/></linearGradient>'
            '<linearGradient id="day" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4f7a8c"/><stop offset="1" stop-color="#8fb0b4"/></linearGradient>'
            '<radialGradient id="waterglow"><stop offset="0" stop-color="#6fc4ff" stop-opacity=".6"/><stop offset="1" stop-color="#6fc4ff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="doorglow"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/><stop offset="1" stop-color="#ffb04a" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="bulbglow"><stop offset="0" stop-color="#ffe2a8" stop-opacity=".5"/><stop offset="1" stop-color="#ffe2a8" stop-opacity="0"/></radialGradient>'
            '<clipPath id="dwin"><rect x="90" y="230" width="380" height="470"/></clipPath>'
            '<clipPath id="kwin"><rect x="330" y="250" width="420" height="380"/></clipPath>'
            '<clipPath id="scr"><rect x="290" y="440" width="500" height="700" rx="10"/></clipPath></defs>')


# ---------------------------------------------------------------- комната со столом (день, 15:20, свет приглушён)
def desk_room(t, clock_speed=1.0):
    o = ['<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#dwall)"/>']
    for k in range(-10, 23):                           # стеновые панели снизу и рейки обоев
        o.append(f'<rect x="{k * 96}" y="-1100" width="6" height="2000" fill="#ffffff" opacity=".06"/>')
    o.append('<rect x="-900" y="880" width="2880" height="200" fill="#0d2023"/><rect x="-900" y="876" width="2880" height="8" fill="#1d3a3e"/>')
    for k in range(-10, 23):
        o.append(f'<rect x="{k * 120 + 20}" y="900" width="90" height="160" rx="6" fill="none" stroke="#1d3a3e" stroke-width="4"/>')
    # окно с жалюзи: дневное небо, планки, полосы света на стене
    o.append('<rect x="90" y="230" width="380" height="470" fill="url(#day)"/><g clip-path="url(#dwin)">')
    r = random.Random(139)
    for k in range(5):                                  # облака плывут
        cx_ = (r.randint(0, 500) + t * 30 * (1 + k % 2)) % 560 + 40
        o.append(f'<ellipse cx="{cx_:.0f}" cy="{280 + k * 50}" rx="{60 + k * 8}" ry="16" fill="#d8e6e6" opacity=".45"/>')
    o.append('<path d="M90,600 L150,540 L210,580 L270,500 L340,560 L400,520 L470,570 L470,700 L90,700 Z" fill="#2c4a52"/>')
    tilt = 4 * math.sin(t * 1.3)                        # жалюзи чуть качаются от сквозняка
    for k in range(17):
        y = 238 + k * 28
        o.append(f'<path d="M86,{y} L474,{y + tilt * 0.3:.1f} L474,{y + 16 + tilt * 0.3:.1f} L86,{y + 16} Z" fill="#0b1a1d" opacity=".88"/>')
    o.append('</g><rect x="90" y="230" width="380" height="470" fill="none" stroke="#08161a" stroke-width="16"/>'
             '<rect x="70" y="694" width="420" height="22" rx="5" fill="#1d3438"/>')
    sun = 0.10 + 0.05 * math.sin(t * 0.8)
    for k in range(6):                                  # полосы света на стене справа от окна
        o.append(f'<path d="M{500 + k * 8},{300 + k * 64} L{620 + k * 8},{330 + k * 64} L{620 + k * 8},{352 + k * 64} L{500 + k * 8},{322 + k * 64} Z" '
                 f'fill="#cfe7e0" opacity="{sun:.2f}"/>')
    # часы: стрелки летят, пока Дима «в пути»
    a1, a2 = t * 360 * clock_speed, t * 30 * clock_speed
    o.append('<circle cx="800" cy="360" r="86" fill="#e8e2d0"/><circle cx="800" cy="360" r="86" fill="none" stroke="#2f2a24" stroke-width="10"/>')
    for k in range(12):
        o.append(f'<rect x="797" y="284" width="6" height="16" fill="#2f2a24" transform="rotate({k * 30} 800 360)"/>')
    o.append(f'<rect x="795" y="296" width="10" height="68" rx="5" fill="#c0392b" transform="rotate({a1 % 360:.1f} 800 360)"/>'
             f'<rect x="794" y="318" width="12" height="46" rx="6" fill="#2f2a24" transform="rotate({a2 % 360:.1f} 800 360)"/>'
             '<circle cx="800" cy="360" r="9" fill="#2f2a24"/>')
    # полка с книгами и растение (листья качаются)
    o.append('<rect x="640" y="560" width="330" height="14" fill="#3a2a22"/>')
    for k, (w, h, c) in enumerate([(30, 90, "#c0563c"), (24, 76, "#3c7ac0"), (36, 96, "#d9a640"), (22, 70, "#5a8a4a"), (30, 88, "#8a4ac0")]):
        o.append(f'<rect x="{660 + sum(x[0] + 4 for x in [(30,), (24,), (36,), (22,), (30,)][:k])}" y="{560 - h}" width="{w}" height="{h}" rx="3" fill="{c}" opacity=".8"/>')
    sway = 5 * math.sin(t * 1.6)
    o.append(f'<path d="M890,560 l10,-40 h40 l10,40 Z" fill="#b8643c"/>'
             f'<path d="M920,520 q{-40 + sway:.0f},-60 {-60 + sway:.0f},-90 M920,520 q{10 + sway:.0f},-70 {40 + sway:.0f},-100 M920,520 q{-5 + sway:.0f},-50 {-10 + sway:.0f},-110" '
             f'stroke="#4f9a5a" stroke-width="12" fill="none" stroke-linecap="round"/>')
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#05090a"/>')
    return "".join(o)


def desk_front(t, cup=False, lamp=1.0):
    """Стол перед Димой: столешница, ноутбук (крышкой к нам), лампа со светом; cup — стакан остался на столе."""
    fl = lamp * (0.85 + 0.15 * math.sin(t * 3.1))
    o = [f'<circle cx="930" cy="900" r="{300 * fl:.0f}" fill="url(#doorglow)" opacity="{fl:.2f}"/>',
         '<rect x="-900" y="1040" width="2880" height="40" fill="#4a3426"/><rect x="-900" y="1080" width="2880" height="300" fill="#2c1f17"/>',
         '<path d="M120,1040 L160,880 L420,880 L440,1040 Z" fill="#7d8794"/><circle cx="290" cy="960" r="18" fill="#a9b3bf"/>',
         '<path d="M90,1040 h380 v12 h-380 Z" fill="#5d6570"/>',
         '<path d="M960,1040 l-10,-20 h60 l-10,20 Z" fill="#20160f"/><path d="M980,1020 L930,900" stroke="#20160f" stroke-width="10"/>',
         f'<path d="M930,900 l-60,-20 l20,-50 l70,30 Z" fill="#d9a04a" opacity="{0.8 + 0.2 * fl:.2f}"/>']
    if cup:
        o.append(glass(760, 1040, 0.9, 0.0, 0.25 + 0.15 * math.sin(t * 4), t))
    return "".join(o)


# ---------------------------------------------------------------- коридор: дверь на кухню в конце светится
def corridor(t, door=1.0, path=0.0, path_col=GREEN):
    o = ['<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#cwall)"/>']
    o.append('<path d="M-900,-1100 L390,470 L390,880 L-900,2200 Z" fill="#1a120b"/>'          # левая стена
             '<path d="M1980,-1100 L690,470 L690,880 L1980,2200 Z" fill="#20160e"/>'          # правая стена
             '<path d="M-900,-1100 L1980,-1100 L690,470 L390,470 Z" fill="#140e09"/>')        # потолок
    o.append('<path d="M390,880 L690,880 L1980,2200 L-900,2200 Z" fill="#2c1e13"/>')         # пол
    for k in range(-6, 8):                              # доски пола к точке схода
        o.append(f'<path d="M{540 + k * 22},880 L{540 + k * 260},2200" stroke="#1a110a" stroke-width="5"/>')
    for k, y in enumerate((930, 1010, 1120, 1280)):
        w0 = 150 + (y - 880) * 1.0
        o.append(f'<path d="M{540 - w0:.0f},{y} L{540 + w0:.0f},{y}" stroke="#1a110a" stroke-width="3" opacity=".6"/>')
    # дальняя стена и дверь на кухню
    o.append('<rect x="390" y="470" width="300" height="410" fill="#2b2016"/>')
    fl = door * (0.85 + 0.1 * math.sin(t * 2.7))
    o.append(f'<circle cx="540" cy="720" r="{230 * fl:.0f}" fill="url(#doorglow)"/>'
             f'<rect x="470" y="560" width="140" height="320" fill="#ffcf7a" opacity="{0.55 * fl + 0.15:.2f}"/>'
             '<rect x="470" y="560" width="140" height="320" fill="none" stroke="#120c07" stroke-width="10"/>'
             '<path d="M470,880 L380,1010 L700,1010 L610,880 Z" fill="#ffcf7a" opacity=".12"/>')
    # куртки на крючках слева, картина справа
    for k, (x, c) in enumerate([(120, "#3b5a7a"), (240, "#7a3b3b")]):
        sw = 3 * math.sin(t * 1.4 + k)
        o.append(f'<g transform="rotate({sw:.1f} {x} 520)"><circle cx="{x}" cy="520" r="8" fill="#6b5a48"/>'
                 f'<path d="M{x - 50},{560} q50,-50 100,0 l20,260 h-140 Z" fill="{c}"/></g>')
    o.append('<path d="M800,480 L940,440 L940,600 L800,620 Z" fill="#0f0a06" stroke="#4a3a2a" stroke-width="8"/>'
             '<path d="M815,600 l40,-60 l30,30 l40,-50 l0,85 Z" fill="#355a4a"/>')
    # лампа под потолком качается
    sw = 5 * math.sin(t * 1.8)
    o.append(f'<g transform="rotate({sw:.1f} 540 120)"><path d="M540,120 L540,300" stroke="#0a0705" stroke-width="5"/>'
             f'<circle cx="540" cy="330" r="{150 + 10 * math.sin(t * 5):.0f}" fill="url(#bulbglow)"/>'
             '<path d="M500,300 h80 l20,36 h-120 Z" fill="#3a2c20"/><circle cx="540" cy="342" r="14" fill="#ffe9b8"/></g>')
    if path > 0:                                        # светящийся путь по полу к двери
        n = 8
        for k in range(n):
            u = k / (n - 1)
            if u > path:
                break
            y = 1330 - u * 420
            x = 540 + 120 * math.sin(u * 2.2) * (1 - u)
            sc = 1 - 0.65 * u
            ph = 0.55 + 0.45 * math.sin(t * 8 - k * 0.9)
            o.append(f'<path transform="translate({x:.0f} {y:.0f}) scale({sc:.2f})" d="M-40,20 L0,-25 L40,20" stroke="{path_col}" '
                     f'stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{ph:.2f}"/>')
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#060403"/>')
    return "".join(o)


# ---------------------------------------------------------------- кухня с раковиной
def kitchen(t, pour=0.0, dish_glow=0.0):
    o = ['<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#kwall)"/>']
    for gy in range(-1100, 1000, 70):                   # плитка
        o.append(f'<path d="M-900,{gy} H1980" stroke="#0f151d" stroke-width="5"/>')
    for gx in range(-900, 1980, 70):
        o.append(f'<path d="M{gx},-1100 V980" stroke="#0f151d" stroke-width="5"/>')
    # окно над раковиной
    o.append('<rect x="330" y="250" width="420" height="380" fill="url(#day)"/><g clip-path="url(#kwin)">')
    for k in range(4):
        cx_ = (k * 140 + t * 40) % 560 + 300
        o.append(f'<ellipse cx="{cx_:.0f}" cy="{300 + k * 30}" rx="70" ry="16" fill="#e0ecec" opacity=".45"/>')
    o.append('<path d="M330,520 h80 v-120 h70 v160 h60 v-200 h90 v170 h120 v110 h-420 Z" fill="#2c4352"/></g>'
             '<rect x="330" y="250" width="420" height="380" fill="none" stroke="#0a0e14" stroke-width="14"/>'
             '<rect x="533" y="250" width="14" height="380" fill="#0a0e14"/>')
    # шкафы сверху
    o.append('<rect x="-300" y="150" width="560" height="380" rx="10" fill="#2d3a4a"/><rect x="820" y="150" width="560" height="380" rx="10" fill="#2d3a4a"/>'
             '<rect x="200" y="320" width="12" height="60" rx="6" fill="#8a96a6"/><rect x="868" y="320" width="12" height="60" rx="6" fill="#8a96a6"/>')
    # столешница и шкафчики
    o.append('<rect x="-900" y="980" width="2880" height="36" fill="#7a6a58"/><rect x="-900" y="1016" width="2880" height="360" fill="#2a3340"/>')
    for x in range(-100, 1200, 260):
        o.append(f'<rect x="{x}" y="1040" width="240" height="320" rx="8" fill="none" stroke="#1c232d" stroke-width="6"/>'
                 f'<rect x="{x + 100}" y="1060" width="40" height="10" rx="5" fill="#8a96a6"/>')
    # раковина и гора посуды
    o.append('<rect x="340" y="972" width="400" height="20" rx="8" fill="#9aa6b2"/>')
    g = 1 + 0.06 * dish_glow
    if dish_glow > 0:
        o.append(f'<circle cx="540" cy="900" r="{230 + 20 * math.sin(t * 9):.0f}" fill="url(#orangeglow)" opacity="{dish_glow:.2f}"/>')
    wob = 3 * math.sin(t * 6)
    o.append(f'<g transform="translate(540 975) scale({g:.3f}) rotate({wob * 0.4:.2f}) translate(-540 -975)">')
    for k, (x, y, w, c) in enumerate([(420, 960, 120, "#e8eef4"), (600, 958, 110, "#dfe7ef"), (470, 930, 130, "#f2f5f8"),
                                      (585, 925, 100, "#cbd6e0"), (520, 898, 120, "#e8eef4")]):
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="{w / 2:.0f}" ry="18" fill="{c}" stroke="#8a96a6" stroke-width="4" '
                 f'transform="rotate({(-8 + k * 5) + wob:.1f} {x} {y})"/>')
    o.append('<rect x="630" y="860" width="56" height="64" rx="8" fill="#d96a4a"/><path d="M686,875 q22,0 22,18 q0,18 -22,18" stroke="#d96a4a" stroke-width="8" fill="none"/>'
             '<path d="M380,900 l90,-90" stroke="#3a3a42" stroke-width="16" stroke-linecap="round"/><ellipse cx="380" cy="910" rx="56" ry="20" fill="#3a3a42"/></g>')
    # кран
    o.append('<rect x="528" y="820" width="24" height="160" fill="#b8c2cc"/><path d="M540,830 q0,-60 70,-60 l0,26" stroke="#b8c2cc" stroke-width="22" fill="none" stroke-linecap="round"/>'
             '<rect x="490" y="940" width="40" height="16" rx="6" fill="#8a96a6"/>')
    if pour > 0:                                        # струя воды
        o.append(f'<rect x="602" y="800" width="16" height="{170 * clamp(pour):.0f}" fill="{BLUE}" opacity=".85"/>')
        for k in range(6):
            y = 800 + ((t * 600 + k * 30) % 170) * clamp(pour)
            o.append(f'<rect x="605" y="{y:.0f}" width="10" height="16" rx="5" fill="#d8f0ff" opacity=".8"/>')
    # чайник слева, пар
    o.append('<path d="M80,980 q0,-90 80,-90 q80,0 80,90 Z" fill="#c9a24a"/><rect x="140" y="878" width="40" height="14" rx="6" fill="#2a2a2a"/>')
    for k in range(3):
        u = (t * 0.7 + k / 3) % 1
        o.append(f'<circle cx="{160 + 20 * math.sin(u * 6 + k):.0f}" cy="{860 - u * 160:.0f}" r="{10 + u * 18:.0f}" fill="#dfe6ee" opacity="{0.3 * (1 - u):.2f}"/>')
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#05070a"/>')
    return "".join(o)


# ---------------------------------------------------------------- перебивка: тёмная вода с пузырями
def water_bg(t, dim=1.0):
    o = ['<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#wbg)"/>']
    r = random.Random(39)
    for k in range(80):
        x0, sp, rr, ph = r.randint(-60, 1140), r.uniform(160, 420), r.uniform(8, 34), r.random()
        y = 1400 - ((t * sp + ph * 1500) % 1500)
        x = x0 + 18 * math.sin(t * 2 + ph * 9)
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="#5fb6ff" fill-opacity=".10" stroke="#8fd0ff" stroke-width="4" opacity="{0.55 * dim:.2f}"/>'
                 f'<circle cx="{x - rr * 0.35:.0f}" cy="{y - rr * 0.35:.0f}" r="{rr * 0.2:.0f}" fill="#dff2ff" opacity="{0.6 * dim:.2f}"/>')
    for k, (y0, amp, sp) in enumerate([(520, 60, 1.6), (1100, 45, 2.0)]):
        pts = [f"{-80 + i * 100:.0f},{y0 + amp * math.sin(i * 0.7 + t * sp + k * 2):.0f}" for i in range(14)]
        d = "M" + " L".join(pts)
        o.append(f'<path d="{d}" fill="none" stroke="#2f8fe0" stroke-width="44" opacity=".14" stroke-linejoin="round"/>'
                 f'<path d="{d}" fill="none" stroke="#4fb3ff" stroke-width="10" opacity=".5" stroke-linejoin="round"/>')
    o.append('<rect x="-900" y="1330" width="2880" height="1900" fill="#05080e" opacity=".9"/>')
    return "".join(o)


# ---------------------------------------------------------------- значки и енот
def ic_plate(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s:.3f})"><ellipse cx="0" cy="10" rx="62" ry="22" fill="#e8eef4" stroke="#8a96a6" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-8" rx="56" ry="20" fill="#f2f5f8" stroke="#8a96a6" stroke-width="5"/><ellipse cx="0" cy="-26" rx="50" ry="18" fill="#dfe7ef" stroke="#8a96a6" stroke-width="5"/></g>')


def ic_phone(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s:.3f})"><rect x="-38" y="-66" width="76" height="132" rx="14" fill="#a9d4ff" stroke="#e6f3ff" stroke-width="5"/>'
            f'<rect x="-26" y="-44" width="52" height="10" rx="4" fill="#fff" opacity=".7"/><rect x="-26" y="-24" width="36" height="8" rx="4" fill="#fff" opacity=".5"/>'
            f'<circle cx="24" cy="-60" r="16" fill="{RED}"/></g>')


def ic_sock(x, y, s=1.0, rot=0.0):
    return (f'<g transform="translate({x} {y}) rotate({rot:.1f}) scale({s:.3f})"><path d="M-30,-70 h56 v70 q0,40 -40,40 h-50 q-26,0 -26,-26 q0,-24 26,-26 h34 Z" fill="#f4f1ea"/>'
            f'<rect x="-30" y="-70" width="56" height="14" fill="{RED}"/><rect x="-30" y="-46" width="56" height="10" fill="{RED}"/>'
            f'<path d="M-60,40 q-30,-6 -30,-26" stroke="{RED}" stroke-width="10" fill="none"/></g>')


def raccoon(x, y, s=1.0, t=0.0, dance=1.0):
    """Плоский смешной енот: серый, маска, полосатый хвост, лапы вверх, пританцовывает."""
    bob = dance * 14 * abs(math.sin(t * 8))
    rot = dance * 8 * math.sin(t * 8)
    tail = dance * 18 * math.sin(t * 8 + 1)
    o = [f'<g transform="translate({x} {y - bob:.1f}) rotate({rot:.1f}) scale({s:.3f})">']
    o.append(f'<g transform="rotate({tail:.1f} 60 120)"><path d="M60,120 q120,10 130,-90" stroke="#7d7f8c" stroke-width="46" fill="none" stroke-linecap="round"/>')
    for k in range(3):
        o.append(f'<path d="M{100 + k * 28},{128 - k * 22} l30,-22" stroke="#2a2a30" stroke-width="16" stroke-linecap="round"/>')
    o.append('</g>')
    o.append('<ellipse cx="0" cy="110" rx="105" ry="120" fill="#8a8c99"/><ellipse cx="0" cy="140" rx="62" ry="78" fill="#c9cbd4"/>')
    arm_a = 30 * math.sin(t * 8)
    for sgn in (-1, 1):                                 # лапы вверх
        o.append(f'<path d="M{sgn * 80},40 q{sgn * 60},-60 {sgn * (70 + arm_a * sgn * 0.5):.0f},-130" stroke="#8a8c99" stroke-width="34" fill="none" stroke-linecap="round"/>'
                 f'<circle cx="{sgn * (70 + arm_a * sgn * 0.5):.0f}" cy="-92" r="20" fill="#2a2a30"/>')
    o.append('<path d="M-92,-120 l-20,-70 l60,36 Z M92,-120 l20,-70 l-60,36 Z" fill="#6c6e7a"/>'
             '<ellipse cx="0" cy="-70" rx="118" ry="92" fill="#9a9caa"/>'
             '<path d="M-120,-74 q60,-46 120,-10 q60,-36 120,10 q-20,46 -70,40 q-30,-6 -50,-22 q-20,16 -50,22 q-50,6 -70,-40 Z" fill="#26262c"/>'
             '<ellipse cx="0" cy="-20" rx="56" ry="34" fill="#f1f1f4"/><ellipse cx="0" cy="-38" rx="18" ry="12" fill="#1a1a20"/>'
             '<circle cx="-48" cy="-74" r="22" fill="#fff"/><circle cx="48" cy="-74" r="22" fill="#fff"/>'
             f'<circle cx="{-44 + 6 * math.sin(t * 4):.0f}" cy="-72" r="12" fill="#111"/><circle cx="{52 + 6 * math.sin(t * 4):.0f}" cy="-72" r="12" fill="#111"/>'
             '<path d="M-18,-6 q18,20 36,0" stroke="#1a1a20" stroke-width="6" fill="none" stroke-linecap="round"/>'
             '<ellipse cx="0" cy="4" rx="10" ry="9" fill="#e86a7a"/>')
    o.append('</g>')
    return "".join(o)


def notes(t, x, y, n=5):
    o = []
    for k in range(n):
        u = (t * 0.9 + k / n) % 1
        xx = x + (k - n / 2) * 70 + 30 * math.sin(u * 7 + k)
        yy = y - u * 300
        col = [ORANGE, "#ff6fa8", GREEN, "#ffd24a", BLUE][k % 5]
        o.append(f'<g transform="translate({xx:.0f} {yy:.0f}) rotate({20 * math.sin(t * 5 + k):.0f})" opacity="{1 - u:.2f}">'
                 f'<circle cx="0" cy="0" r="14" fill="{col}"/><rect x="10" y="-52" width="7" height="52" fill="{col}"/></g>')
    return "".join(o)


# ---------------------------------------------------------------- шапка: «ЧАСТЬ 1 / ДЕНЬ · 15:20», справа «В ПУТИ» и таймер
def fmt(sec):
    sec = max(0, int(sec))
    return f"{sec // 3600}:{sec // 60 % 60:02d}:{sec % 60:02d}"


CHAIN = [(12, 14 * 60), (13, 27 * 60), (14, 41 * 60), (16, 52 * 60), (17, 3600)]


def timer_state(t):
    """(значение, цвет, удар): хук — бешено крутится до 1:00:00 на «И»; цепочка — минуты прибавляются на каждом
    предмете; дальше 1:00:00; финал — зелёный 0:01:00 на «минуту», на «снова» опять крутится."""
    if t < S(7) - 0.05:
        u = t / (S(7) - 0.05)
        v = 3599 * u ** 1.6 + 37 * math.sin(t * 40) * (u < 0.97)
        return fmt(min(3599, abs(v))), "#ffffff" if u < 0.7 else ORANGE, 0.0
    if t < S(10) - 0.06:
        return "1:00:00", RED, bump(t, S(7) - 0.05, 0.4)
    if t < S(18) - 0.06:
        v, hit = 0, 0.0
        for i, sec in CHAIN:
            if t >= S(i) - 0.06:
                p0 = v
                v = p0 + (sec - p0) * ease_out(prog(t, S(i) - 0.06, 0.25))
                hit = bump(t, S(i) - 0.06, 0.35)
        return fmt(v), RED if v >= 3599 else ORANGE, hit
    if t < S(65) - 0.06:
        return "1:00:00", "#aab0c4", 0.0
    if t < S(72) - 0.05:
        v = 60 * prog(t, S(65) - 0.06, S(70) - S(65) + 0.06)
        return fmt(v), GREEN, bump(t, S(70), 0.4)
    u = t - (S(72) - 0.05)
    return fmt(60 + 900 * u ** 1.7 + 23 * math.sin(t * 40)), ORANGE, bump(t, S(72) - 0.05, 0.3)


def header(t):
    val, col, hit = timer_state(t)
    o = ['<g data-ck="label" data-n="header:left">', txt(46, 72, "ЧАСТЬ 1", 30, "#ffffff", 800, "start"),
         txt(46, 110, "ДЕНЬ · 15:20", 28, ORANGE, 700, "start"), '</g>']
    if col == GREEN and hit > 0:
        o.append(f'<circle cx="940" cy="125" r="{100 * hit:.0f}" fill="url(#greenglow)"/>')
    sc = 1 + 0.3 * hit
    jit = 3 * math.sin(t * 50) if (t < S(7) - 0.05 or t >= S(72)) else 0.0
    o.append('<g data-ck="label" data-n="header:right">' + txt(1034, 70, "В ПУТИ", 25, "#aab0c4", 700, "end")
             + f'<g transform="translate(1034 {140 + jit:.1f}) scale({sc:.3f}) translate(-1034 -140)">{txt(1034, 140, val, 60, col, 900, "end")}</g></g>')
    return "".join(o)


def big_num(t, num, t_in, y=640, size=260):
    a = pop(t, t_in, 0.28)
    if t < t_in:
        return ""
    return (rays(540, y - 60, 900, t, ORANGE, 0.22 * clamp(a), speed=90)
            + f'<g transform="translate(540 {y}) scale({0.3 + 0.7 * a:.3f}) rotate({-6 * (1 - clamp(a)):.1f})" opacity="{clamp(a * 2):.2f}">'
            f'<circle cx="0" cy="-60" r="{size * 1.1:.0f}" fill="url(#orangeglow)" opacity=".5"/>'
            f'<g data-ck="label" data-n="num:{num}">' + txt(0, size * 0.36, num, size, ORANGE, 900) + '</g></g>')


def label_pop(t, t_in, x, y, text, size=56, fill=CREAM, col="#1a1c28", rot=-4, name=None):
    """Кремовая плашка с текстом — входит пружиной."""
    if t < t_in:
        return ""
    a = pop(t, t_in, 0.3)
    w = nf_draw.font(size).getlength(text) + 60
    h = size * 1.6
    return (f'<g data-ck="label" data-n="{name or "tag:" + esc(text)}" transform="translate({x} {y}) rotate({rot}) scale({0.3 + 0.7 * a:.3f})" opacity="{clamp(a * 2):.2f}">'
            f'<rect x="{-w / 2:.0f}" y="{-h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="14" fill="{fill}"/>'
            + txt(0, size * 0.36, text, size, col, 900) + '</g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """0 с: влёт (anim.hook_cam). Дима встаёт из-за стола с пустым стаканом, часы на стене летят, таймер крутится."""
    rise = ease_out(clamp((t + 0.25) / 0.9))
    cy = 790 - 200 * rise
    body = my_defs() + desk_room(t, clock_speed=6.0) + dima(540, cy, 1.0, t, "smile", phone=False, look=(0.12, -0.04))
    a, _, _ = arm(540, cy, 1.0, t, 1, lift=40 + 30 * rise, level=0.0, glow=0.35)
    body += a + desk_front(t)
    c = anim.hook_cam(t, hit=HOOK_HIT)
    z = 1.0 * c["zoom"] * (1 + 0.10 * prog(t, 0.4, t1 - 0.4))

    def view(zz):
        return (f'<g transform="translate({540 + c["dx"]:.1f} {760 + c["dy"]:.1f}) rotate({c["rot"]:.2f}) scale({zz:.4f}) '
                f'translate(-540 -760)">{body}</g>')
    blur = c["zoom_blur"]
    if blur > 0.004:
        inner = "".join(f'<g opacity="{1 / (i + 1):.3f}"{" data-ghost=\"1\"" if i else ""}>{view(z * (1 + blur * i / 4))}</g>' for i in range(5))
    else:
        inner = view(z)
    return inner, dict()


def p_back(t, t0, t1):
    """«…через час?»: Дима бредёт по коридору назад, уткнувшись в телефон; стакана нет."""
    walk = prog(t, t0, t1 - t0)
    s = 0.78 + 0.12 * walk
    bob = 14 * abs(math.sin(t * 7))
    body = my_defs() + corridor(t) + dima(500, 720 + bob, s, t, "smile", phone=True, look=(0.15, 0.1))
    return cam(body, t, t0, t1, 1.0, 1.16, cx=520, cy=700, dx=-30, punches=[(S(6), 0.08)]), dict(flash=0.35 * bump(t, S(6), 0.5))


def p_empty(t, t0, t1):
    """«И без воды.»: сел за стол, в руке пусто, стакан остался на столе, таймер 1:00:00."""
    body = my_defs() + desk_room(t, 0.4) + dima(470, 780, 1.0, t, "shock", phone=False, look=(-0.1, 0.1))
    a, _, _ = arm(470, 780, 1.0, t, -1, lift=60 + 20 * ease_out(prog(t, S(9) - 0.1, 0.3)), item="hand")
    body += a + desk_front(t, cup=True)
    return cam(body, t, t0, t1, 1.0, 1.15, cx=560, cy=820, dx=30, punches=[(S(9), 0.08)]), dict(flash=0.5 * bump(t, S(7), 0.5))


def p_route(t, t0, t1):
    body = my_defs() + corridor(t, path=ease_out(prog(t, t0, 0.35)), path_col=ORANGE) + dima(540, 760, 0.6, t, "smile", phone=False)
    return cam(body, t, t0, t1, 1.0, 1.2, cx=540, cy=760, dx=20), dict()


def p_dishes(t, t0, t1):
    body = my_defs() + kitchen(t, dish_glow=0.5 + 0.5 * bump(t, S(12), 0.4))
    return cam(body, t, t0, t1, 1.55, 1.8, cx=540, cy=920, dx=-30, punches=[(S(12), 0.1)]), dict()


def phone_big(t, title, inner, t_in):
    a = pop(t, t_in, 0.3)
    o = (f'<g transform="translate(540 790) scale({0.7 + 0.3 * a:.3f}) rotate({4 * (1 - clamp(a)):.1f}) translate(-540 -790)">'
         + phone_frame(270, 320, 540, 860, title, "") + f'<g clip-path="url(#scr)">{inner}</g></g>')
    return o


def p_phone(t, t0, t1):
    glow = 0.7 + 0.3 * math.sin(t * 9)
    inner = ""
    for k in range(5):                                  # уведомления сыпятся пружиной
        tk = t0 + 0.04 + k * 0.07
        if t >= tk:
            a = pop(t, tk, 0.25)
            y = 470 + k * 130
            inner += (f'<g transform="translate({300 * (1 - clamp(a)):.0f} 0)"><rect x="300" y="{y}" width="480" height="104" rx="22" fill="#33364a"/>'
                      f'<circle cx="352" cy="{y + 52}" r="30" fill="{[RED, BLUE, GREEN, ORANGE, "#ff6fa8"][k]}"/>'
                      f'<rect x="400" y="{y + 30}" width="{280 - k * 30}" height="18" rx="8" fill="#8a8fa0"/>'
                      f'<rect x="400" y="{y + 60}" width="{200 + k * 25}" height="14" rx="7" fill="#5a5f74"/></g>')
    body = (my_defs() + water_bg(t, 0.7) + f'<circle cx="540" cy="780" r="{480 * glow:.0f}" fill="url(#phoneglow)" opacity="{glow:.2f}"/>'
            + phone_big(t, "Уведомления", inner, t0))
    return cam(body, t, t0, t1, 1.0, 1.12, cx=540, cy=780, dx=30, punches=[(S(13), 0.07)]), dict()


def p_video(t, t0, t1):
    a = pop(t, S(14) - 0.02, 0.25)
    inner = ('<rect x="290" y="440" width="500" height="700" fill="#14161f"/>'
             f'<g transform="translate(540 760) scale({0.4 + 0.6 * a:.3f})"><circle r="110" fill="{RED}"/><path d="M-36,-56 L60,0 L-36,56 Z" fill="#fff"/></g>'
             f'<rect x="320" y="1080" width="440" height="12" rx="6" fill="#3a3d4c"/><rect x="320" y="1080" width="{440 * prog(t, t0, 1.0):.0f}" height="12" rx="6" fill="{RED}"/>')
    inner += f'<g opacity="{0.5 * clamp(prog(t, t0 + 0.2, 0.3)):.2f}">' + raccoon(540, 980, 0.45, t) + '</g>'
    body = my_defs() + water_bg(t, 0.7) + phone_big(t, "Видео", inner, t0 - 1)
    return cam(body, t, t0, t1, 1.12, 1.3, cx=540, cy=760, dx=-30, punches=[(S(14), 0.08)]), dict()


def p_raccoon(t, t0, t1):
    inner = ('<rect x="290" y="440" width="500" height="700" fill="#2a5a46"/>'
             '<rect x="290" y="960" width="500" height="180" fill="#3c7a5a"/>' + notes(t, 540, 700, 5) + raccoon(540, 820, 1.0, t, 1.3)
             + ''.join(f'<path transform="translate({340 + k * 95} {1110 - ((t * 260 + k * 70) % 500):.0f}) scale(1.2)" '
                       f'd="M0,8 C-14,-6 -30,6 -16,20 L0,34 L16,20 C30,6 14,-6 0,8 Z" fill="#ff5f7e" opacity=".9"/>' for k in range(5)))
    body = my_defs() + water_bg(t, 0.7) + phone_big(t, "Видео", inner, t0 - 1)
    return cam(body, t, t0, t1, 1.25, 1.42, cx=540, cy=800, dx=30, punches=[(S(16), 0.1)]), dict()


def p_sock(t, t0, t1):
    """«носок.»: под диваном, носок выскакивает пружиной, рука Димы тянется."""
    o = [my_defs(), '<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#cwall)"/>',
         '<rect x="-900" y="760" width="2880" height="700" fill="#2c1e13"/>']
    for k in range(-8, 12):
        o.append(f'<path d="M{k * 130},760 L{k * 130 - 300},1400" stroke="#1a110a" stroke-width="6"/>')
    o.append('<rect x="-900" y="300" width="2880" height="300" rx="40" fill="#3a3550"/><rect x="-900" y="560" width="2880" height="90" fill="#2a2640"/>')
    for x in (120, 960):
        o.append(f'<rect x="{x - 26}" y="640" width="52" height="90" rx="10" fill="#1a1626"/>')
    o.append('<rect x="-900" y="650" width="2880" height="120" fill="#0b0810" opacity=".85"/>')
    a = pop(t, S(17) - 0.08, 0.3)
    o.append(f'<g opacity="{clamp(a * 2):.2f}">' + ic_sock(460, 760 - 40 * clamp(a), 1.6 * (0.4 + 0.6 * a), -20 + 8 * math.sin(t * 6)) + '</g>')
    reach = ease_out(prog(t, t0, 0.6))
    hx = 1200 - 520 * reach
    o.append(f'<path d="M1300,1150 Q{hx + 200:.0f},1000 {hx:.0f},{860 + 10 * math.sin(t * 5):.0f}" stroke="#d9ab35" stroke-width="90" fill="none" stroke-linecap="round"/>'
             f'<ellipse cx="{hx - 30:.0f}" cy="{850 + 10 * math.sin(t * 5):.0f}" rx="54" ry="38" fill="#efc7a9"/>')
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#060403"/>')
    return cam("".join(o), t, t0, t1, 1.0, 1.18, cx=500, cy=780, dx=-30, punches=[(S(17), 0.1)]), dict()


def p_notyou(t, t0, t1):
    """«Дело не в тебе.»: Дима в коридоре с носком в руке, выдыхает; кот появляется рядом."""
    cy = 720 + 26 * bump(t, S(21) - 0.1, 0.5) - 14 * abs(math.sin(t * 5))      # выдох: плечи падают, Дима покачивается
    body = my_defs() + corridor(t) + dima(420, cy, 0.85, t, "smile" if t > S(21) else "worried", phone=False, look=(0.15, 0.0))
    s = 0.85
    hx, hy = 420 + 250 * s, cy + 170 * s
    body += (f'<path d="M{420 + 175 * s:.0f},{cy + 125 * 0.92 * s + 90 * s:.0f} Q{420 + 250 * s:.0f},{cy + 150 * s:.0f} {hx:.0f},{hy:.0f}" '
             f'fill="none" stroke="#d9ab35" stroke-width="{74 * s:.0f}" stroke-linecap="round"/>' + ic_sock(hx + 10, hy + 70, 0.8, 15 * math.sin(t * 4))
             + f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="{34 * s:.0f}" fill="#efc7a9"/>')
    ca = pop(t, S(19) - 0.05, 0.35)
    if ca > 0:
        body += f'<g transform="translate(0 {120 * (1 - clamp(ca)):.0f})" opacity="{clamp(ca * 2):.2f}">' + cat(770, 1120, 0.6, t, look=-1) + '</g>'
    return cam(body, t, t0, t1, 1.0, 1.15, cx=520, cy=760, dx=30, punches=[(S(21), 0.07)]), dict()


def goal_panel(t, x, y, fade, sc=1.0):
    """Цель «ВОДА»: стакан светится; fade 0…1 — гаснет и сереет."""
    col = "#4fb3ff" if fade < 0.5 else "#59606e"
    o = [f'<g transform="translate({x} {y}) scale({sc:.3f})" opacity="{1 - 0.55 * fade:.2f}">',
         f'<circle cx="0" cy="-40" r="{260 * (1 - 0.6 * fade):.0f}" fill="url(#waterglow)" opacity="{1 - fade:.2f}"/>',
         glass(0, 60, 1.6, 0.8 * (1 - fade), 0.0, t),
         f'<g data-ck="label" data-n="goal"><rect x="-150" y="110" width="300" height="96" rx="16" fill="{col}"/>'
         + txt(0, 176, "ВОДА", 64, "#ffffff", 900) + '</g></g>']
    return "".join(o)


def p_goal(t, t0, t1):
    fade = ease_out(prog(t, S(23), 0.45))
    gl = (1 - fade) * (0.8 + 0.2 * math.sin(t * 7))
    body = my_defs() + water_bg(t, 0.8 * (1 - 0.5 * fade)) + rays(540, 600, 900, t, BLUE, 0.3 * (1 - fade)) + goal_panel(t, 540, 640 + 40 * fade, fade, (0.6 + 0.4 * pop(t, t0, 0.3)) * (1 - 0.15 * fade))
    if fade > 0:                                        # «пропала»: помехи
        for k in range(4):
            y = 400 + ((t * 900 + k * 230) % 700)
            body += f'<rect x="200" y="{y:.0f}" width="680" height="{10 + 8 * k}" fill="#ffffff" opacity="{0.12 * fade * gl + 0.06 * fade:.2f}"/>'
    return cam(body, t, t0, t1, 1.0, 1.12, cx=540, cy=700, dx=-20, punches=[(S(23), 0.08)]), dict(flash=0.3 * bump(t, S(23), 0.4))


ICONS = [("plate", 260, 440), ("phone", 820, 440), ("raccoon", 260, 1060), ("sock", 820, 1060)]


def blinker(t, name, x, y, t_in, blink=0.0):
    a = pop(t, t_in, 0.3)
    if t < t_in:
        return ""
    on = 1.0 if blink == 0 else (0.35 + 0.65 * (math.sin(t * 22 + x) > -0.2))
    halo = f'<circle cx="{x}" cy="{y}" r="{120 + 12 * math.sin(t * 11 + y):.0f}" fill="url(#orangeglow)" opacity="{0.9 * on:.2f}"/>'
    inner = {"plate": ic_plate(0, 0, 1.0), "phone": ic_phone(0, 0, 1.0), "sock": ic_sock(20, 10, 0.9, -15),
             "raccoon": raccoon(0, 20, 0.42, t, 0.6)}[name]
    return (halo + f'<g data-ck="icon" data-n="ic:{name}" transform="translate({x} {y}) scale({(0.3 + 0.7 * a) * (1 + 0.08 * on * blink):.3f})" '
            f'opacity="{clamp(a * 2) * on:.2f}">{inner}</g>')


def p_blink(t, t0, t1):
    body = my_defs() + water_bg(t, 0.4) + goal_panel(t, 540, 720, 1.0, 0.75)
    for k, (n, x, y) in enumerate(ICONS):
        body += blinker(t, n, x, y, t0 + 0.05 + k * 0.1, blink=1.0 if t >= S(28) - 0.05 else 0.3)
    return cam(body, t, t0, t1, 1.0, 1.1, cx=540, cy=740, dx=30, punches=[(S(28), 0.08)]), dict()


def p_rule(t, t0, t1, num):
    o = my_defs() + water_bg(t, 0.6) + big_num(t, num, t0 + 0.02)
    return cam(o, t, t0, t1, 1.0, 1.1, cy=700, dx=-20), dict(plate=(num, t0 + 0.02))


def p_hold(t, t0, t1):
    """«Держи цель в руке»: Дима крупно поднимает стакан, стакан светится голубым."""
    lift = 90 + 60 * ease_out(prog(t, t0, 0.4)) + 30 * bump(t, S(33), 0.4)
    a, hx, hy = arm(420, 760, 1.1, t, 1, lift=lift, level=0.0, glow=0.5 + 0.5 * prog(t, S(31), 0.3))
    body = (my_defs() + corridor(t) + rays(hx, hy - 40, 800, t, BLUE, 0.14 + 0.22 * prog(t, S(31), 0.3), speed=110)
            + dima(420, 760, 1.1, t, "smile", phone=False, look=(0.18, -0.08)))
    return cam(body + a, t, t0, t1, 1.0, 1.14, cx=560, cy=700, dx=30, punches=[(S(33), 0.08)]), dict(plate=("№1", -9))


def p_carry(t, t0, t1):
    """«бери стакан с собой»: Дима идёт по коридору со стаканом, отвлечения отскакивают от свечения стакана."""
    bob = 12 * abs(math.sin(t * 7))
    s = 0.85
    body = my_defs() + corridor(t, path=1.0, path_col=BLUE) + dima(460, 760 + bob, s, t, "smile", phone=False)
    a, hx, hy = arm(460, 760 + bob, s, t, 1, lift=80, level=0.0, glow=0.9)
    body += a
    gx, gy = hx, hy - 30
    for k, (name, side, tk) in enumerate([("phone", 1, S(34) - 0.1), ("plate", 1, S(35) + 0.05), ("raccoon", 1, S(37) - 0.05)]):
        u = (t - tk) / 0.5
        if 0 <= u <= 1:
            hit = 0.45
            if u < hit:                                  # летит к стакану
                p = u / hit
                x, y = gx + 380 - 260 * p, gy - 260 + 230 * p
            else:                                        # отскок вверх и прочь
                p = (u - hit) / (1 - hit)
                x, y = gx + 120 + 380 * p, gy - 30 - 500 * p + 300 * p * p
            ic = {"phone": ic_phone(0, 0, 0.8), "plate": ic_plate(0, 0, 0.8), "raccoon": raccoon(0, 0, 0.3, t, 0.5)}[name]
            body += f'<g transform="translate({x:.0f} {y:.0f}) rotate({u * 360 * (1 if k % 2 else -1):.0f})">{ic}</g>'
            ring = bump(t, tk + 0.5 * hit, 0.3)
            if ring > 0:
                body += f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="{120 + 60 * ring:.0f}" fill="none" stroke="#9fdcff" stroke-width="{12 * ring:.1f}" opacity="{ring:.2f}"/>'
    return cam(body, t, t0, t1, 1.0, 1.15, cx=520, cy=760, dx=-30, punches=[(S(35) + 0.05, 0.06), (S(37) - 0.05 + 0.22, 0.06)]), dict(plate=("№1", -9))


def p_say(t, t0, t1):
    """«Скажи вслух:» Дима крупно, рот открыт, звуковые дуги."""
    body = my_defs() + corridor(t) + dima(540, 760, 1.25, t, "shock" if int(t * 8) % 2 else "smile", phone=False)
    for k in range(3):
        u = (t * 1.6 + k / 3) % 1
        body += (f'<path d="M{730 + u * 140:.0f},{760 - 60 - u * 70:.0f} q{40 + u * 30:.0f},{70 + u * 60:.0f} 0,{140 + u * 140:.0f}" '
                 f'stroke="{GREEN}" stroke-width="12" fill="none" stroke-linecap="round" opacity="{1 - u:.2f}"/>')
    return cam(body, t, t0, t1, 1.0, 1.12, cx=540, cy=720, dx=20, punches=[(S(40), 0.07)]), dict(plate=("№2", -9))


def bubble_say(t, t_in, text):
    if t < t_in:
        return ""
    a = pop(t, t_in, 0.3)
    n = int(len(text) * clamp((t - t_in) / 0.55))
    w = nf_draw.font(50).getlength(text) + 70
    x0, y0 = 990 - w, 330
    return (f'<g data-ck="label" data-n="say" transform="translate({x0 + w / 2:.0f} {y0 + 55}) scale({0.4 + 0.6 * a:.3f}) translate({-(x0 + w / 2):.0f} {-(y0 + 55)})" '
            f'opacity="{clamp(a * 2):.2f}"><rect x="{x0:.0f}" y="{y0}" width="{w:.0f}" height="110" rx="40" fill="#ffffff"/>'
            f'<path d="M{x0 + 70:.0f},{y0 + 100} l-40,60 l90,-50 Z" fill="#ffffff"/>' + txt(x0 + 35, y0 + 72, text[:n], 50, "#14161f", 900, "start") + '</g>')


def p_walk_say(t, t0, t1):
    bob = 12 * abs(math.sin(t * 7))
    s = 0.8
    body = my_defs() + corridor(t, path=ease_out(prog(t, S(42), 0.5)), path_col=GREEN) + dima(340, 760 + bob, s, t, "smile", phone=False)
    a, _, _ = arm(340, 760 + bob, s, t, 1, lift=70, level=0.0, glow=0.6)
    body += a
    return (cam(body, t, t0, t1, 1.0, 1.13, cx=560, cy=700, dx=-20, punches=[(S(44), 0.07)]) + bubble_say(t, S(41) - 0.05, "Я иду за водой"),
            dict(plate=("№2", -9)))


def p_distract(t, t0, t1):
    """«Отвлёкся?»: Дима застыл в коридоре с телефоном (енот), стакан опущен в другой руке."""
    body = my_defs() + corridor(t) + f'<circle cx="690" cy="900" r="{380 + 30 * math.sin(t * 9):.0f}" fill="url(#phoneglow)"/>'
    body += dima(420, 740, 0.9, t, "worried", phone=True, look=(0.2, 0.12))
    a, _, _ = arm(420, 740, 0.9, t, -1, lift=-40, level=0.0, glow=0.0)
    body += a + label_pop(t, S(46) - 0.05, 800, 460, "?", 120, fill=ORANGE, col="#ffffff", rot=8, name="q")
    return cam(body, t, t0, t1, 1.0, 1.15, cx=540, cy=760, dx=30, punches=[(S(46) + 0.15, 0.08)]), dict(plate=("№3", -9))


def p_noscold(t, t0, t1):
    a = pop(t, t0 + 0.03, 0.3)
    body = my_defs() + water_bg(t, 0.7) + card(230, 640, 620, "«Опять я всё забыл»", "x", a=clamp(a * 2), sc=0.5 + 0.5 * a,
                                              strike=prog(t, S(48), 0.25), h=124)
    return cam(body, t, t0, t1, 1.0, 1.1, cy=700, dx=-20, punches=[(S(48), 0.08)]), dict(plate=("№3", -9))


def p_return(t, t0, t1):
    """«просто вернись к стакану.»: телефон убран, Дима поднимает стакан, он светится, путь к кухне зелёный."""
    up = ease_out(prog(t, S(51) - 0.1, 0.4))
    bob = 12 * abs(math.sin(t * 7)) * up                 # пошёл обратно к кухне
    a, hx, hy = arm(400, 760 + bob, 0.95, t, 1, lift=-30 + 150 * up, level=0.0, glow=0.3 + 0.7 * up)
    body = (my_defs() + corridor(t, path=ease_out(prog(t, S(51), 0.6)), path_col=GREEN) + rays(hx, hy - 40, 800, t, GREEN, 0.25 * up, speed=-90)
            + dima(400, 760 + bob, 0.95, t, "smile" if t > S(51) else "worried", phone=False, look=(0.18, -0.05)) + a)
    return cam(body, t, t0, t1, 1.0, 1.15, cx=520, cy=740, dx=30, punches=[(S(51), 0.06)]), dict(plate=("№3", -9))


def p_glass_ok(t, t0, t1):
    """«…к стакану.»: стакан крупно, зелёные лучи, ✓ входит пружиной."""
    o = my_defs() + water_bg(t, 0.6) + rays(540, 640, 1000, t, GREEN, 0.3, speed=100)
    o += f'<g transform="translate(540 700) scale({0.6 + 0.4 * pop(t, t0, 0.3):.3f}) rotate({8 * math.sin(t * 6):.1f}) translate(-540 -700)">' + glass(540, 790, 2.4, 0.0, 0.9, t) + '</g>'
    k = pop(t, S(53) - 0.02, 0.3)
    if k > 0:
        o += (f'<g data-ck="label" data-n="ok" transform="translate(760 470) scale({k:.3f})"><circle r="90" fill="url(#greenglow)"/>'
              f'<circle r="66" fill="{GREEN}"/><path d="M-28,2 l18,20 l38,-44" stroke="#fff" stroke-width="14" fill="none" '
              f'stroke-linecap="round" stroke-linejoin="round"/></g>')
    return cam(o, t, t0, t1, 1.0, 1.1, cx=540, cy=700, dx=-30, punches=[(S(53), 0.08)]), dict(plate=("№3", -9))


def p_kot(t, t0, t1):
    o = my_defs() + water_bg(t, 0.6) + phone_frame(195, 300, 690, 940, "Комментарии", "")
    scroll = (t * 160) % 140
    o += '<clipPath id="cm"><rect x="200" y="420" width="680" height="620"/></clipPath><g clip-path="url(#cm)">'
    for k in range(-1, 6):
        y = 470 + k * 140 - scroll
        kk = k + int(t * 160 // 140)
        o += (f'<circle cx="270" cy="{y:.0f}" r="34" fill="#4a4f66"/><rect x="330" y="{y - 26:.0f}" width="{340 - (kk * 47) % 160}" height="20" rx="8" fill="#4a4f66"/>'
              f'<rect x="330" y="{y + 8:.0f}" width="{430 - (kk * 71) % 200}" height="18" rx="8" fill="#3d4156"/>')
    o += '</g><rect x="225" y="1060" width="630" height="130" rx="65" fill="#2f3240" stroke="#4a4e60" stroke-width="4"/>'
    ts = S(55) - 0.12
    nshow = sum(1 for k in range(3) if t >= ts + k * 0.09)
    if nshow:
        sc = 1 + 0.18 * bump(t, ts + 0.18, 0.35)
        o += f'<g data-ck="label" data-n="kot" transform="translate(260 1160) scale({sc:.3f}) translate(-260 -1160)">{txt(260, 1160, "КОТ"[:nshow], 96, ORANGE, 900, "start")}</g>'
    elif int(t * 2.5) % 2 == 0:
        o += '<rect x="262" y="1090" width="6" height="70" fill="#ffffff"/>'
    o += '<circle cx="800" cy="1125" r="44" fill="#3d5fe0"/><path d="M782,1125 l36,0 m-14,-14 l14,14 l-14,14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>'
    a = pop(t, t0, 0.3)
    o = f'<g transform="translate(540 770) scale({0.68 + 0.2 * a:.3f}) translate(-540 -770)">{o}</g>'
    return cam(o, t, t0, t1, 1.0, 1.1, cx=540, cy=1000, dx=30, punches=[(S(55), 0.07)]), dict()


def p_finish(t, t0, t1):
    """«чтобы сегодня довести до конца»: полоса дела заполняется до конца и зеленеет."""
    a = pop(t, t0 + 0.02, 0.3)
    fill = 0.15 + 0.85 * ease_out(prog(t, S(58), S(60) - S(58) + 0.2))
    done = t >= S(60) + 0.15
    col = GREEN if done else ORANGE
    o = my_defs() + water_bg(t, 0.6) + rays(540, 700, 1000, t, GREEN if done else ORANGE, 0.12 + 0.18 * done, speed=120)
    o += f'<g transform="translate(540 700) scale({0.4 + 0.6 * a:.3f}) translate(-540 -700)" opacity="{clamp(a * 2):.2f}">'
    o += f'<g data-ck="label" data-n="deal">' + txt(540, 600, "ОДНО ДЕЛО", 64, "#ffffff", 900) + '</g>'
    o += (f'<rect x="170" y="660" width="740" height="90" rx="45" fill="#20263a" stroke="#3a4560" stroke-width="6"/>'
          f'<rect x="182" y="672" width="{716 * fill:.0f}" height="66" rx="33" fill="{col}"/>')
    for k in range(10):                                  # блики бегут по полосе
        x = 190 + ((t * 400 + k * 80) % (716 * fill + 1))
        o += f'<rect x="{x:.0f}" y="680" width="22" height="50" rx="11" fill="#ffffff" opacity=".22"/>'
    o += '</g>'
    if done:
        o += stamp(540, 930, "ДО КОНЦА", t, S(60) + 0.15, col=GREEN, rot=-7, size=64)
    return cam(o, t, t0, t1, 1.0, 1.1, cy=760, dx=-20, punches=[(S(60) + 0.15, 0.08)]), dict()


def p_one(t, t0, t1):
    a = pop(t, S(63) - 0.08, 0.32)
    o = my_defs() + water_bg(t, 0.6) + rays(540, 560, 1000, t, BLUE, 0.25, speed=80)
    lvl = ease_out(prog(t, t0, S(64) - t0 + 0.1))
    o += f'<g transform="translate(540 600) scale({1 + 0.06 * bump(t, S(64), 0.4):.3f}) translate(-540 -600)">' + glass(540, 610, 2.2, lvl, 0.6 + 0.4 * lvl, t) + '</g>'
    if t >= S(63) - 0.08:
        o += f'<circle cx="540" cy="820" r="{380 + 30 * math.sin(t * 5):.0f}" fill="url(#greenglow)" opacity="{0.5 * clamp(a):.2f}"/>'
    o += card(230, 760, 620, "Сегодня: одно дело", "ok", a=clamp(a * 1.6), sc=(0.4 + 0.6 * a), glow=clamp(prog(t, S(64), 0.25)), h=140)
    return cam(o, t, t0, t1, 1.0, 1.1, cx=540, cy=720, dx=30, punches=[(S(64), 0.08)]), dict()


def p_kitchen(t, t0, t1):
    """«Дима дошёл до кухни за минуту.»: у раковины наливает воду, кот на столешнице."""
    pour = prog(t, S(67), 0.25)
    lvl = ease_out(prog(t, S(67) + 0.2, 1.2))
    body = my_defs() + kitchen(t, pour=pour)
    body += cat(370, 860, 0.55, t, look=1)
    body += dima(820, 720, 0.9, t, "smile", phone=False, look=(-0.18, 0.1))
    a, _, _ = arm(820, 720, 0.9, t, -1, lift=40, level=lvl, glow=0.3 + 0.5 * lvl, reach=40 * ease_out(prog(t, t0, 0.5)))
    body += a
    return cam(body, t, t0, t1, 1.0, 1.14, cx=600, cy=760, dx=-30, punches=[(S(68), 0.06), (S(70), 0.08)]), dict()


def p_dishes_again(t, t0, t1):
    """«И снова увидел посуду…»: наезд на раковину, посуда светится, Дима замирает."""
    body = my_defs() + kitchen(t, pour=1.0, dish_glow=prog(t, S(73), 0.3)) + cat(370, 860, 0.55, t, look=1)
    body += dima(820, 720, 0.9, t, "shock" if t > S(73) else "smile", phone=False, look=(-0.25, 0.15))
    a, _, _ = arm(820, 720, 0.9, t, -1, lift=40, level=1.0, glow=0.4, reach=40)
    body += a
    return cam(body, t, t0, t1, 1.0, 1.3, cx=760, cy=900, dx=-20, punches=[(S(74), 0.06)]), dict()


def p_loop(t, t0, t1):
    """Петля: кадр хука — Дима за столом со стаканом, часы летят; следующий кадр — снова 0 с."""
    rise = 0.15 * ease_out(prog(t, t0, t1 - t0))
    cy = 790 - 200 * rise
    body = my_defs() + desk_room(t, 6.0) + dima(540, cy, 1.0, t, "smile", phone=False, look=(0.12, -0.04))
    a, _, _ = arm(540, cy, 1.0, t, 1, lift=40 + 30 * rise, level=0.0, glow=0.35)
    body += a + desk_front(t)
    return cam(body, t, t0, t1, 0.92, 0.98, cx=540, cy=760, dx=10), dict()


def _plan():
    c = [0.0, S(6) - 0.06, S(7) - 0.06, S(10) - 0.06, S(12) - 0.06, S(13) - 0.06, S(14) - 0.06, S(16) - 0.06, S(17) - 0.06,
         S(18) - 0.06, S(22) - 0.06, S(26) - 0.06, S(29) - 0.06, S(30) - 0.06, S(34) - 0.06, S(38) - 0.06, S(39) - 0.06,
         S(41) - 0.06, S(45) - 0.06, S(46) - 0.06, S(47) - 0.06, S(50) - 0.06, S(53) - 0.06, S(54) - 0.06, S(56) - 0.06, S(61) - 0.06,
         S(65) - 0.06, S(71) - 0.06, DURATION - 0.5, DURATION]
    fns = [p_hook, p_back, p_empty, p_route, p_dishes, p_phone, p_video, p_raccoon, p_sock, p_notyou, p_goal, p_blink,
           lambda t, a, b: p_rule(t, a, b, "№1"), p_hold, p_carry, lambda t, a, b: p_rule(t, a, b, "№2"), p_say, p_walk_say,
           lambda t, a, b: p_rule(t, a, b, "№3"), p_distract, p_noscold, p_return, p_glass_ok, p_kot, p_finish, p_one, p_kitchen,
           p_dishes_again, p_loop]
    assert len(fns) == len(c) - 1
    return [(c[i], c[i + 1], fns[i]) for i in range(len(fns))]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    for a, b, fn in PLAN:
        if a <= t < b or b == DURATION:
            body, hd = fn(t, a, b)
            break
    out = [base_bg(), body, red_flash(clamp(hd.get("flash", 0.0))), nf_draw.desk_and_top(),
           '<rect width="1080" height="1920" fill="url(#vign)"/>']
    if hd.get("plate"):
        num, tn = hd["plate"]
        a = pop(t, tn, 0.3) if tn > 0 else 1.0
        out.append(plate(540, 215, "ПРАВИЛО", num, sc=(0.5 + 0.5 * a) * (1 + 0.12 * bump(t, tn, 0.3))))
    out.append(header(t))
    for ch in SUBS:
        if ch["t0"] <= t < ch["t1"]:
            out.append(subtitle(t, ch))
            break
    return svg("".join(out))


# ---------------------------------------------------------------- звуки владельца: пик — на событие
def _sounds():
    c = dict(zip(["back", "empty", "route", "dish", "phone", "video", "racc", "sock", "notyou", "goal", "blink", "r1", "hold",
                  "carry", "r2", "say", "walk", "r3", "distr", "scold", "ret", "gok", "kot", "fin", "one", "kitchen", "again", "loop"], CUTS))
    s = [("swoosh_deep", 0.10, "влёт камеры к Диме на 0 с"), ("riser", S(6), "интрига с 0 с: пик на «час?»"),
         ("fast_whoosh", 0.45, "таймер «В ПУТИ» бешено крутится, Дима встаёт"), ("fast_glitch", HOOK_HIT, "«вернулся» — удар камеры"),
         ("swoosh", c["back"], "склейка в коридор: бредёт с телефоном"),
         ("oof", S(7) - 0.03, "«И без воды» — таймер встал на 1:00:00"), ("shock", S(9), "«воды» — пустая ладонь"),
         ("fast_whoosh", c["route"], "«По пути» — путь по коридору"),
         ("fast_glitch", c["dish"], "посуда: +14 минут"), ("keyboard_soft", c["phone"], "телефон: уведомления сыплются, +13 минут"),
         ("fast_whoosh", c["video"], "видео: кнопка ▶, +14 минут"), ("level_up", c["racc"] + 0.05, "енот танцует, +11 минут"),
         ("oof", c["sock"] + 0.12, "носок выскочил, ровно 1:00:00"),
         ("swoosh_deep", c["notyou"], "«Дело не в тебе» — выдох"), ("keyboard_soft", S(19), "кот садится рядом"),
         ("swoosh", c["goal"], "склейка на цель «ВОДА»"), ("fast_glitch", S(23), "«пропала» — цель гаснет"),
         ("typing", c["blink"] + 0.05, "значки отвлечений выскакивают по одному"), ("fast_glitch", S(28) - 0.05, "«мигает»"),
         ("swoosh_deep", c["r1"], "«Первое» — №1"), ("level_up", S(33), "«в руке» — стакан светится"),
         ("swoosh", c["carry"], "склейка: идёт со стаканом"), ("fast_whoosh", S(34) - 0.1 + 0.22, "телефон отскакивает от стакана"),
         ("fast_whoosh", S(35) + 0.05 + 0.22, "тарелка отскакивает"), ("fast_whoosh", S(37) - 0.05 + 0.22, "енот отскакивает"),
         ("swoosh_deep", c["r2"], "«Второе» — №2"), ("swoosh", c["say"], "склейка: Дима говорит"),
         ("typing", S(41) - 0.05, "«Я иду за водой» печатается в пузыре"), ("level_up", S(44), "путь к кухне зажёгся"),
         ("swoosh_deep", c["r3"], "«Третье» — №3"), ("shock", S(46) + 0.1, "«Отвлёкся?» — завис в телефоне"),
         ("swoosh", c["scold"], "карточка «Опять я всё забыл»"), ("oof", S(48), "«ругай» — карточка зачёркнута"),
         ("fast_whoosh", c["ret"], "склейка: телефон убран"), ("swoosh", c["gok"], "склейка на стакан крупно"), ("level_up", S(53) + 0.05, "«стакану» — ✓"),
         ("swoosh", c["kot"], "склейка на комментарии"), ("typing", S(55) - 0.12, "«КОТ» печатается"),
         ("fast_whoosh", c["fin"], "полоса «ОДНО ДЕЛО»"), ("fast_glitch", S(60) + 0.1, "«до конца» — штамп"),
         ("swoosh", c["one"], "стакан наполняется"), ("level_up", S(64), "«дело» — ✓ карточка"),
         ("swoosh_deep", c["kitchen"], "склейка на кухню"), ("fast_whoosh", S(67), "вода льётся"),
         ("level_up", S(70), "«минуту» — таймер 0:01:00 зелёным"), ("fast_whoosh", c["again"], "наезд на раковину"),
         ("fast_glitch", S(72) - 0.05, "«снова» — таймер опять крутится"), ("shock", S(74), "«посуду…»"),
         ("swoosh_deep", c["loop"] + 0.05, "петля: снова кадр хука")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
