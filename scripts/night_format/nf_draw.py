"""Формат «ночь» (тест 137, владелец 29.11: «пробуем новый формат… фон тёмный депрессивный, субтитры — цвет, размер,
расположение, музыка на заднем фоне, сохрани наши звуки SFX»). Плоская векторная рисовка кодом: SVG 1080×1920.

Пропорции сняты с образца (464×848, масштаб 2,264 по высоте): субтитры — Onest 900 заглавными, кегль 80 (высота
прописной 57 px), строки с шагом 86 px, центр блока на 1496 px (78 % кадра); сказанное слово белое, несказанное —
#6b6f7a, ключевое — оранжевое / красное / зелёное, когда сказано. Шапка: «ЧАСТЬ 1» и оранжевое «НОЧЬ · 01:47» слева,
счётчики справа. Комната: окно с ночным городом, луна, свечение экрана телефона на герое.

Персонажи — наши: Дима (тёмные взъерошенные волосы, жёлтое худи) и кот (чёрный, зелёные глаза, огонёк на хвосте).
"""
import math
import random

from PIL import ImageFont

W, H = 1080, 1920
FONT = "Onest"
BG_TOP, BG_BOT = "#151a33", "#090a14"
GREY = "#6b6f7a"
ORANGE, RED, GREEN = "#ff8a1f", "#ff3b3b", "#3ddc84"
CREAM = "#efe6d2"

SUB_SIZE = 80
SUB_PITCH = 86
SUB_CENTER = 1496
SUB_MAXW = 0.9 * W

_font = None


def font(size):
    global _font
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "reels", "Onest[wght].ttf")
    f = ImageFont.truetype(p, size)
    f.set_variation_by_axes([900])
    return f


# ---------------------------------------------------------------- время и кривые
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def prog(t, t0, dur):
    return clamp((t - t0) / dur) if dur > 0 else float(t >= t0)


def ease_out(x):
    return 1 - (1 - x) ** 3


def ease_io(x):
    return x * x * (3 - 2 * x)


def back(x, k=1.9):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def pop(t, t0, dur=0.28):
    """0 → 1 с перелётом (для появления), до t0 — 0."""
    return 0.0 if t < t0 else back(prog(t, t0, dur))


def bump(t, t0, dur=0.35):
    """Удар: 0 → 1 → 0 (для наезда камеры на событии)."""
    if t < t0 or t > t0 + dur:
        return 0.0
    x = (t - t0) / dur
    return math.sin(math.pi * x) * (1 - x) ** 0.5


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, size, fill="#fff", weight=900, anchor="middle", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-weight="{weight}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


# ---------------------------------------------------------------- фон
def defs():
    return f'''<defs>
<linearGradient id="wall" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100"><stop offset="0" stop-color="{BG_TOP}"/><stop offset=".26" stop-color="{BG_TOP}"/><stop offset=".72" stop-color="{BG_BOT}"/><stop offset="1" stop-color="{BG_BOT}"/></linearGradient>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG_TOP}"/><stop offset="1" stop-color="{BG_BOT}"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d2350"/><stop offset=".7" stop-color="#34366f"/><stop offset="1" stop-color="#3d3a72"/></linearGradient>
<radialGradient id="moonglow"><stop offset="0" stop-color="#fff6d8" stop-opacity=".35"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></radialGradient>
<radialGradient id="phoneglow"><stop offset="0" stop-color="#9cc0ff" stop-opacity=".62"/><stop offset=".45" stop-color="#6f93f0" stop-opacity=".25"/><stop offset="1" stop-color="#5b7be0" stop-opacity="0"/></radialGradient>
<radialGradient id="faceglow"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".40"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>
<radialGradient id="redvig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#ff1e2e" stop-opacity="0"/><stop offset="1" stop-color="#ff1e2e" stop-opacity=".75"/></radialGradient>
<radialGradient id="greenglow"><stop offset="0" stop-color="{GREEN}" stop-opacity=".55"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>
<radialGradient id="orangeglow"><stop offset="0" stop-color="{ORANGE}" stop-opacity=".55"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>
<radialGradient id="flame"><stop offset="0" stop-color="#fff2b0"/><stop offset=".5" stop-color="#ffb43a"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>
<radialGradient id="vign" cx=".5" cy=".45" r=".8"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>
<filter id="soft6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<clipPath id="win"><rect x="100" y="130" width="880" height="820"/></clipPath>
</defs>'''


def base_bg():
    return f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'


_CITY = None


def _city():
    global _CITY
    if _CITY is None:
        r = random.Random(137)
        blds, x = [], 90
        while x < 990:
            w = r.randint(70, 150)
            top = r.randint(430, 760)
            shade = r.choice(["#1d2147", "#23285a", "#191c3d", "#272c5e"])
            wins = []
            for wy in range(top + 26, 950, 46):
                for wx in range(x + 16, x + w - 20, 34):
                    if r.random() < 0.27:
                        wins.append((wx, wy, r.random()))
            blds.append((x, w, top, shade, wins))
            x += w + r.randint(-10, 14)
        stars = [(r.randint(110, 970), r.randint(140, 520), r.random()) for _ in range(28)]
        _CITY = (blds, stars)
    return _CITY


def room(t, moon=(220, 275)):
    """Окно с ночным городом, луна, подоконник, тёмная стена и стол (по образцу: окно 105–978 × 125–950)."""
    blds, stars = _city()
    # стена и стол шире кадра (правка 29.11): при отъезде и качке камеры края сцены не видно; data-ck="scene" — для проверки
    o = ['<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#wall)"/>',
         f'<rect x="100" y="130" width="880" height="820" fill="url(#sky)"/>', '<g clip-path="url(#win)">']
    for sx, sy, ph in stars:
        a = 0.35 + 0.35 * math.sin(t * 1.3 + ph * 9)
        o.append(f'<circle cx="{sx}" cy="{sy}" r="2.4" fill="#cfd6ff" opacity="{a:.2f}"/>')
    mx, my = moon
    o.append(f'<circle cx="{mx}" cy="{my}" r="130" fill="url(#moonglow)"/><circle data-ck="moon" cx="{mx}" cy="{my}" r="50" fill="#e8e0c6"/>'
             f'<circle cx="{mx - 16}" cy="{my - 13}" r="9" fill="#d6cdb0"/><circle cx="{mx + 16}" cy="{my + 17}" r="6" fill="#d6cdb0"/>')
    for x, w, top, shade, wins in blds:
        o.append(f'<rect x="{x}" y="{top}" width="{w}" height="{960 - top}" fill="{shade}"/>')
        for wx, wy, ph in wins:
            on = 0.75 + 0.25 * math.sin(t * 0.7 + ph * 20)
            if ph > 0.93 and math.sin(t * 0.9 + ph * 50) < -0.6:
                on = 0.15
            o.append(f'<rect x="{wx}" y="{wy}" width="13" height="13" fill="#e9c25a" opacity="{on:.2f}"/>')
    o.append('</g>')
    # рама окна
    o.append('<rect x="100" y="130" width="880" height="820" fill="none" stroke="#141731" stroke-width="18"/>'
             '<rect x="532" y="130" width="16" height="820" fill="#141731"/><rect x="100" y="560" width="880" height="12" fill="#141731" opacity=".8"/>'
             '<rect x="70" y="945" width="940" height="30" rx="6" fill="#262948"/><rect x="-900" y="975" width="2880" height="400" fill="#0f1120" opacity=".55"/>')
    # стол
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#0a0b14"/><rect x="-900" y="1356" width="2880" height="6" fill="#1b1e33"/>')
    return "".join(o)


def grid(t, dim=1.0, lines=True, speed=14.0, stroke="#242a55", dots=12):
    """Тёмная сцена с сеткой плиток и светящимися линиями (перебивка между частями, как в образце); speed — px/с плиток."""
    o = []
    off = (t * speed) % 150
    r = random.Random(7)
    o.append('<rect data-ck="scene" x="-650" y="-750" width="2380" height="3050" fill="none"/>')   # поле плиток шире кадра
    for gy in range(-900, 2300, 150):
        for gx in range(-630, 1800, 150):
            x, y = gx - off * 0.3, gy + off
            o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="118" height="118" rx="14" fill="#1a1f40" stroke="{stroke}" stroke-width="{2 if dots <= 12 else 4}" opacity="{dim:.2f}"/>'
                     f'<rect x="{x + 18:.0f}" y="{y + 26:.0f}" width="{r.randint(30, 70)}" height="16" rx="4" fill="#232a55" opacity="{dim:.2f}"/>')
    for k in range(dots):
        x = (r.randint(0, 1080) + t * 8 * (k % 3 - 1) * speed / 14) % 1080
        y = (r.randint(80, 1400) + t * 20 * speed / 14) % 1500
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="#8a90b8" opacity="{0.6 * dim:.2f}"/>')
    if lines:
        for k, (y0, amp, sp, col) in enumerate([(700, 60, 0.8, "#3c63d6"), (1180, 40, 1.1, "#2f55c9")]):
            pts = []
            for i in range(0, 13):
                x = -60 + i * 100
                y = y0 - i * 22 * (1 - k) + amp * math.sin(i * 0.7 + t * sp * speed / 14 + k)
                pts.append(f"{x:.0f},{y:.0f}")
            d = "M" + " L".join(pts)
            o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="44" opacity=".14" stroke-linejoin="round"/>'
                     f'<path d="{d}" fill="none" stroke="{col}" stroke-width="12" opacity=".55" stroke-linejoin="round"/>')
    # затемнение низа под субтитры
    o.append('<rect x="0" y="1330" width="1080" height="590" fill="#090a14" opacity=".9"/>')
    return "".join(o)


# ---------------------------------------------------------------- герои
def dima(cx, cy, s=1.0, t=0.0, mood="sad", phone=True, look=(0.05, 0.02), body_to=1358, blink_seed=0.0, live=False):
    """Дима в плоском стиле: голова — круг (r 125·s), взъерошенные тёмные волосы, жёлтое худи, телефон в поднятой руке.
    live — постоянная жизнь (рилс 137 v2, замер динамики): дыхание глубже, голова покачивается и наклоняется, рука с
    телефоном ходит, палец листает ленту на экране."""
    R = 125 * s
    br = (5 if live else 3) * s * math.sin(t * 2.1)   # дыхание
    cy = cy + br
    o = []
    hood, hood_d, hood_l = "#d9ab35", "#a97f20", "#f0c650"
    skin, skin_d = "#efc7a9", "#d9a98a"
    hair = "#272130"
    # тело-худи
    sh = cy + R * 0.92
    bot = body_to
    o.append(f'<path data-ck="dima" d="M{cx - 260 * s:.0f},{bot} L{cx - 215 * s:.0f},{sh + 70 * s:.0f} Q{cx - 200 * s:.0f},{sh + 5 * s:.0f} {cx - 120 * s:.0f},{sh:.0f} '
             f'L{cx + 120 * s:.0f},{sh:.0f} Q{cx + 200 * s:.0f},{sh + 5 * s:.0f} {cx + 215 * s:.0f},{sh + 70 * s:.0f} L{cx + 260 * s:.0f},{bot} Z" fill="{hood}"/>')
    o.append(f'<path d="M{cx - 260 * s:.0f},{bot} L{cx - 215 * s:.0f},{sh + 70 * s:.0f} Q{cx - 200 * s:.0f},{sh + 5 * s:.0f} {cx - 120 * s:.0f},{sh:.0f} '
             f'L{cx - 150 * s:.0f},{bot} Z" fill="{hood_d}" opacity=".55"/>')
    # карман-кенгуру
    o.append(f'<path d="M{cx - 120 * s:.0f},{bot} L{cx - 95 * s:.0f},{sh + 190 * s:.0f} L{cx + 95 * s:.0f},{sh + 190 * s:.0f} L{cx + 120 * s:.0f},{bot}" '
             f'fill="none" stroke="{hood_d}" stroke-width="{6 * s:.1f}" opacity=".7"/>')
    # капюшон за шеей
    o.append(f'<path d="M{cx - 130 * s:.0f},{sh + 10 * s:.0f} Q{cx},{sh + 120 * s:.0f} {cx + 130 * s:.0f},{sh + 10 * s:.0f} '
             f'Q{cx},{sh - 50 * s:.0f} {cx - 130 * s:.0f},{sh + 10 * s:.0f} Z" fill="{hood_d}"/>')
    # шея
    o.append(f'<rect x="{cx - 34 * s:.0f}" y="{cy + R * 0.7:.0f}" width="{68 * s:.0f}" height="{60 * s:.0f}" fill="{skin_d}"/>')
    o.append(f'<path d="M{cx - 70 * s:.0f},{sh + 6 * s:.0f} Q{cx},{sh + 70 * s:.0f} {cx + 70 * s:.0f},{sh + 6 * s:.0f}" fill="none" stroke="{hood_l}" stroke-width="{14 * s:.1f}" stroke-linecap="round"/>')
    # шнурки
    for dx in (-36, 36):
        o.append(f'<path d="M{cx + dx * s:.0f},{sh + 40 * s:.0f} l{dx * 0.08 * s:.1f},{90 * s:.0f}" stroke="#f5efe0" stroke-width="{7 * s:.1f}" stroke-linecap="round"/>'
                 f'<circle cx="{cx + dx * 1.08 * s:.0f}" cy="{sh + 134 * s:.0f}" r="{6 * s:.1f}" fill="#f5efe0"/>')
    # рука с телефоном
    if phone:
        hx, hy = cx + 268 * s, cy + 205 * s + (10 * math.sin(t * 2.3) + 4 * math.sin(t * 5.1) if live else 4 * math.sin(t * 1.7)) * s
        o.append(f'<path d="M{cx + 175 * s:.0f},{sh + 90 * s:.0f} Q{cx + 250 * s:.0f},{sh + 40 * s:.0f} {hx:.0f},{hy + 20 * s:.0f}" fill="none" '
                 f'stroke="{hood}" stroke-width="{74 * s:.0f}" stroke-linecap="round"/>')
        px, py = hx - 40 * s, hy - 175 * s
        o.append(f'<g transform="rotate(7 {hx:.0f} {hy:.0f})"><rect data-ck="dima" x="{px:.0f}" y="{py:.0f}" width="{82 * s:.0f}" height="{150 * s:.0f}" rx="{14 * s:.0f}" fill="#a9d4ff" '
                 f'stroke="#e6f3ff" stroke-width="{4 * s:.1f}"/><rect x="{px + 10 * s:.0f}" y="{py + 18 * s:.0f}" width="{62 * s:.0f}" height="{10 * s:.0f}" rx="4" fill="#ffffff" opacity=".6"/>'
                 f'<rect x="{px + 10 * s:.0f}" y="{py + 38 * s:.0f}" width="{44 * s:.0f}" height="{8 * s:.0f}" rx="4" fill="#ffffff" opacity=".45"/></g>')
        if live:                                      # лента на экране едет, большой палец листает
            sc_ = (t * 70) % 34
            for k in range(5):
                yy = py + 50 * s + k * 34 * s - sc_ * s
                if py + 30 * s < yy < py + 135 * s:
                    o.append(f'<g transform="rotate(7 {hx:.0f} {hy:.0f})"><rect x="{px + 12 * s:.0f}" y="{yy:.0f}" width="{(58 - (k * 13) % 24) * s:.0f}" height="{9 * s:.0f}" rx="4" fill="#ffffff" opacity=".55"/></g>')
            th = 30 * math.sin(t * 6.0)
            o.append(f'<ellipse cx="{hx - 6 * s:.0f}" cy="{hy - 60 * s + th * s:.0f}" rx="{15 * s:.0f}" ry="{24 * s:.0f}" fill="{skin_d}"/>')
        o.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="{34 * s:.0f}" fill="{skin}"/>')
    head_i = len(o)
    # голова
    o.append(f'<circle cx="{cx - R * 0.98:.0f}" cy="{cy + R * 0.08:.0f}" r="{R * 0.17:.0f}" fill="{skin_d}"/>'
             f'<circle cx="{cx + R * 0.98:.0f}" cy="{cy + R * 0.08:.0f}" r="{R * 0.17:.0f}" fill="{skin_d}"/>')
    o.append(f'<circle data-ck="dima" cx="{cx:.0f}" cy="{cy:.0f}" r="{R:.0f}" fill="{skin}"/>')
    # волосы: шапка с торчащими прядями и чёлкой
    pts = []
    n = 15
    for i in range(n + 1):
        a = math.pi * (1.06 + 0.88 * i / n)
        rr = R * (1.20 if i % 2 else 1.05) * (1 + 0.03 * math.sin(i * 2.3))
        if i in (0, n):
            rr = R * 1.0
        pts.append((cx + rr * math.cos(a), cy - R * 0.05 + rr * math.sin(a)))
    fr = []
    for i in range(9):
        fx = cx + R * (0.92 - 1.84 * i / 8)
        fy = cy - R * (0.28 if i % 2 else 0.46) - R * 0.1 * math.cos((i / 8) * math.pi - math.pi / 2) * 0
        fr.append((fx, fy))
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts + fr) + " Z"
    o.append(f'<path data-ck="dima" d="{d}" fill="{hair}" stroke="{hair}" stroke-width="{6 * s:.1f}" stroke-linejoin="round"/>')
    # брови
    worried = mood in ("sad", "worried")
    for sgn in (-1, 1):
        x1, x2 = cx + sgn * R * 0.52, cx + sgn * R * 0.16
        y1 = cy - R * (0.20 if worried else 0.27)
        y2 = cy - R * (0.32 if worried else 0.27)
        o.append(f'<path d="M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}" stroke="{hair}" stroke-width="{R * 0.07:.1f}" stroke-linecap="round"/>')
    # глаза (моргание раз в ~3,3 с)
    ph = (t + blink_seed) % 3.3
    closed = 3.15 < ph < 3.27
    lx, ly = look
    for sgn in (-1, 1):
        ex, ey = cx + sgn * R * 0.33, cy + R * 0.07
        if closed:
            o.append(f'<path d="M{ex - R * 0.18:.0f},{ey:.0f} Q{ex:.0f},{ey + R * 0.08:.0f} {ex + R * 0.18:.0f},{ey:.0f}" stroke="{hair}" stroke-width="{R * 0.05:.1f}" fill="none" stroke-linecap="round"/>')
        else:
            o.append(f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{R * 0.2:.0f}" fill="#ffffff"/>'
                     f'<circle cx="{ex + lx * R:.0f}" cy="{ey + ly * R:.0f}" r="{R * 0.125:.0f}" fill="#5b3d28"/>'
                     f'<circle cx="{ex + lx * R:.0f}" cy="{ey + ly * R:.0f}" r="{R * 0.07:.0f}" fill="#16121a"/>'
                     f'<circle cx="{ex + lx * R + R * 0.05:.0f}" cy="{ey + ly * R - R * 0.05:.0f}" r="{R * 0.035:.1f}" fill="#fff"/>')
            if worried:
                o.append(f'<path d="M{ex - R * 0.2:.0f},{ey - R * 0.12:.0f} Q{ex:.0f},{ey - R * 0.25:.0f} {ex + R * 0.2:.0f},{ey - R * 0.12:.0f}" fill="none" stroke="{skin_d}" stroke-width="{R * 0.04:.1f}"/>')
    # румянец
    for sgn in (-1, 1):
        o.append(f'<ellipse cx="{cx + sgn * R * 0.56:.0f}" cy="{cy + R * 0.38:.0f}" rx="{R * 0.15:.0f}" ry="{R * 0.09:.0f}" fill="#f2909f" opacity=".75"/>')
    # рот
    my = cy + R * 0.5
    if mood == "smile":
        o.append(f'<path d="M{cx - R * 0.2:.0f},{my - R * 0.03:.0f} Q{cx:.0f},{my + R * 0.18:.0f} {cx + R * 0.2:.0f},{my - R * 0.03:.0f}" stroke="#7a3b3b" stroke-width="{R * 0.055:.1f}" fill="none" stroke-linecap="round"/>')
    elif mood == "shock":
        o.append(f'<ellipse cx="{cx:.0f}" cy="{my + R * 0.02:.0f}" rx="{R * 0.08:.0f}" ry="{R * 0.11:.0f}" fill="#7a3b3b"/>')
    else:
        o.append(f'<path d="M{cx - R * 0.14:.0f},{my:.0f} q{R * 0.07:.1f},{-R * 0.05:.1f} {R * 0.14:.1f},0 t{R * 0.14:.1f},0" stroke="#7a3b3b" stroke-width="{R * 0.05:.1f}" fill="none" stroke-linecap="round"/>')
    if live:
        ang = 3.0 * math.sin(t * 1.3) + 1.2 * math.sin(t * 3.7)
        hx_ = 6 * s * math.sin(t * 0.9)
        o[head_i:] = [f'<g transform="translate({hx_:.1f} 0) rotate({ang:.2f} {cx:.0f} {cy + R * 0.9:.0f})">'] + o[head_i:] + ['</g>']
    return "".join(o)


def cat(cx, cy, s=1.0, t=0.0, look=0.0):
    """Наш кот в плоском стиле: чёрный, зелёные глаза, огонёк на кончике хвоста; голубая кромка — чтобы читался на ночи."""
    rim = "#4a5b9a"
    o = []
    sway = math.sin(t * 2.0) * 10 * s
    tx, ty = cx + 150 * s + sway, cy - 140 * s
    o.append(f'<path d="M{cx + 70 * s:.0f},{cy + 110 * s:.0f} C{cx + 190 * s:.0f},{cy + 110 * s:.0f} {cx + 170 * s:.0f},{cy - 40 * s:.0f} {tx:.0f},{ty:.0f}" '
             f'fill="none" stroke="{rim}" stroke-width="{30 * s:.0f}" stroke-linecap="round"/>'
             f'<path d="M{cx + 70 * s:.0f},{cy + 110 * s:.0f} C{cx + 190 * s:.0f},{cy + 110 * s:.0f} {cx + 170 * s:.0f},{cy - 40 * s:.0f} {tx:.0f},{ty:.0f}" '
             f'fill="none" stroke="#14141b" stroke-width="{22 * s:.0f}" stroke-linecap="round"/>')
    fl = 1 + 0.12 * math.sin(t * 9) + 0.06 * math.sin(t * 23)
    o.append(f'<circle cx="{tx:.0f}" cy="{ty - 22 * s:.0f}" r="{70 * s * fl:.0f}" fill="url(#orangeglow)"/>'
             f'<path d="M{tx - 20 * s:.0f},{ty:.0f} Q{tx - 24 * s:.0f},{ty - 40 * s * fl:.0f} {tx + 3 * s * math.sin(t * 7):.0f},{ty - 70 * s * fl:.0f} '
             f'Q{tx + 26 * s:.0f},{ty - 36 * s * fl:.0f} {tx + 20 * s:.0f},{ty:.0f} Z" fill="{ORANGE}"/>'
             f'<path d="M{tx - 9 * s:.0f},{ty:.0f} Q{tx - 10 * s:.0f},{ty - 22 * s * fl:.0f} {tx:.0f},{ty - 38 * s * fl:.0f} Q{tx + 11 * s:.0f},{ty - 20 * s * fl:.0f} {tx + 9 * s:.0f},{ty:.0f} Z" fill="#ffe08a"/>')
    # тело
    o.append(f'<path d="M{cx - 95 * s:.0f},{cy + 125 * s:.0f} Q{cx - 110 * s:.0f},{cy - 10 * s:.0f} {cx - 40 * s:.0f},{cy - 40 * s:.0f} L{cx + 40 * s:.0f},{cy - 40 * s:.0f} '
             f'Q{cx + 110 * s:.0f},{cy - 10 * s:.0f} {cx + 95 * s:.0f},{cy + 125 * s:.0f} Z" data-ck="cat" fill="#14141b" stroke="{rim}" stroke-width="{5 * s:.1f}"/>')
    o.append(f'<ellipse cx="{cx - 40 * s:.0f}" cy="{cy + 122 * s:.0f}" rx="{30 * s:.0f}" ry="{14 * s:.0f}" fill="#1d1d26"/>'
             f'<ellipse cx="{cx + 40 * s:.0f}" cy="{cy + 122 * s:.0f}" rx="{30 * s:.0f}" ry="{14 * s:.0f}" fill="#1d1d26"/>')
    # голова
    hy = cy - 95 * s
    o.append(f'<path d="M{cx - 82 * s:.0f},{hy - 20 * s:.0f} L{cx - 70 * s:.0f},{hy - 112 * s:.0f} L{cx - 18 * s:.0f},{hy - 70 * s:.0f} Z" fill="#14141b" stroke="{rim}" stroke-width="{5 * s:.1f}" stroke-linejoin="round"/>'
             f'<path d="M{cx + 82 * s:.0f},{hy - 20 * s:.0f} L{cx + 70 * s:.0f},{hy - 112 * s:.0f} L{cx + 18 * s:.0f},{hy - 70 * s:.0f} Z" fill="#14141b" stroke="{rim}" stroke-width="{5 * s:.1f}" stroke-linejoin="round"/>'
             f'<path d="M{cx - 66 * s:.0f},{hy - 38 * s:.0f} L{cx - 62 * s:.0f},{hy - 88 * s:.0f} L{cx - 32 * s:.0f},{hy - 64 * s:.0f} Z" fill="#3a2f45"/>'
             f'<path d="M{cx + 66 * s:.0f},{hy - 38 * s:.0f} L{cx + 62 * s:.0f},{hy - 88 * s:.0f} L{cx + 32 * s:.0f},{hy - 64 * s:.0f} Z" fill="#3a2f45"/>')
    o.append(f'<ellipse data-ck="cat" cx="{cx:.0f}" cy="{hy:.0f}" rx="{92 * s:.0f}" ry="{80 * s:.0f}" fill="#14141b" stroke="{rim}" stroke-width="{5 * s:.1f}"/>')
    blink = (t % 3.7) > 3.58
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 36 * s, hy - 4 * s
        if blink:
            o.append(f'<path d="M{ex - 18 * s:.0f},{ey:.0f} Q{ex:.0f},{ey + 8 * s:.0f} {ex + 18 * s:.0f},{ey:.0f}" stroke="{GREEN}" stroke-width="{5 * s:.1f}" fill="none"/>')
        else:
            o.append(f'<ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="{20 * s:.0f}" ry="{23 * s:.0f}" fill="{GREEN}"/>'
                     f'<ellipse cx="{ex + look * 8 * s:.0f}" cy="{ey:.0f}" rx="{6 * s:.0f}" ry="{17 * s:.0f}" fill="#0d0d12"/>'
                     f'<circle cx="{ex + 7 * s:.0f}" cy="{ey - 8 * s:.0f}" r="{4.5 * s:.1f}" fill="#fff"/>')
    o.append(f'<path d="M{cx - 9 * s:.0f},{hy + 26 * s:.0f} L{cx + 9 * s:.0f},{hy + 26 * s:.0f} L{cx:.0f},{hy + 36 * s:.0f} Z" fill="#ff8fa3"/>'
             f'<path d="M{cx:.0f},{hy + 36 * s:.0f} q{-10 * s:.1f},{12 * s:.1f} {-22 * s:.1f},{4 * s:.1f} M{cx:.0f},{hy + 36 * s:.0f} q{10 * s:.1f},{12 * s:.1f} {22 * s:.1f},{4 * s:.1f}" '
             f'stroke="{rim}" stroke-width="{4 * s:.1f}" fill="none" stroke-linecap="round"/>')
    return "".join(o)


# ---------------------------------------------------------------- интерфейс
def header(t, tabs=None, done=None, done_col=RED, done_pop=0.0, tabs_pop=0.0, time_str="НОЧЬ · 01:47", part="ЧАСТЬ 1"):
    o = ['<g data-ck="label" data-n="header:left">', txt(46, 72, part, 30, "#ffffff", 800, "start")]
    if time_str:
        o.append(txt(46, 110, time_str, 28, ORANGE, 700, "start"))
    o.append('</g>')
    if done is not None and done_col == GREEN:                 # свечение — вне групп надписей (не раздувает их рамки)
        o.append('<circle cx="1012" cy="232" r="60" fill="url(#greenglow)"/>')
    o.append('<g data-ck="label" data-n="header:right">')
    if tabs is not None:
        sc = 1 + 0.25 * tabs_pop
        o.append(txt(1034, 70, "ВКЛАДОК", 25, "#aab0c4", 700, "end"))
        o.append(f'<g transform="translate(1034 140) scale({sc:.3f}) translate(-1034 -140)">{txt(1034, 140, str(tabs), 64, "#ffffff", 900, "end")}</g>')
    if done is not None:
        sc = 1 + 0.35 * done_pop
        o.append(txt(1034, 186, "СДЕЛАНО", 25, "#aab0c4", 700, "end"))
        o.append(f'<g transform="translate(1034 256) scale({sc:.3f}) translate(-1034 -256)">{txt(1034, 256, str(done), 64, done_col, 900, "end")}</g>')
    o.append('</g>')
    return "".join(o)


def chip(x, y, w, label, alpha=1.0, col="#3d5fe0"):
    """Вкладка браузера синей плашкой (вместо пузырей сообщений образца): значок слева, крестик справа."""
    return (f'<g data-ck="label" data-n="chip:{esc(label)}" opacity="{alpha:.2f}"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="66" rx="22" fill="{col}"/>'
            f'<circle cx="{x + 36:.0f}" cy="{y + 33:.0f}" r="13" fill="#ffffff" opacity=".85"/>'
            + txt(x + 62, y + 43, label, 27, "#ffffff", 600, "start") +
            f'<path d="M{x + w - 40:.0f},{y + 24:.0f} l18,18 m0,-18 l-18,18" stroke="#ffffff" stroke-width="4" opacity=".7" stroke-linecap="round"/></g>')


def plate(cx, y, label, num, num_col=RED, a=1.0, sc=1.0):
    """Кремовая плашка «ПРАВИЛО №1»: «№1» красным."""
    f = font(40)
    w = f.getlength(label + " " + num) * 1.0 + 56
    return (f'<g data-ck="label" data-n="plate:{esc(num)}" opacity="{a:.2f}" transform="translate({cx} {y}) scale({sc:.3f})"><rect x="{-w / 2:.0f}" y="-36" width="{w:.0f}" height="72" rx="6" fill="{CREAM}"/>'
            f'<text x="0" y="15" font-family="{FONT}" font-weight="900" font-size="40" fill="#1a1c28" text-anchor="middle">{esc(label)} '
            f'<tspan fill="{num_col}">{esc(num)}</tspan></text></g>')


def card(x, y, w, label, kind, a=1.0, strike=0.0, glow=0.0, sc=1.0, h=104):
    """Белая скруглённая карточка: kind 'x' — красный кружок-крест и зачёркнутый текст, 'ok' — зелёная галочка и свечение."""
    o = [f'<g data-ck="label" data-n="card:{esc(label)}" opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {y + h / 2:.0f}) scale({sc:.3f}) translate({-(x + w / 2):.0f} {-(y + h / 2):.0f})">']
    if glow > 0:
        o.append(f'<rect x="{x - 14}" y="{y - 14}" width="{w + 28}" height="{h + 28}" rx="30" fill="{GREEN}" opacity="{0.55 * glow:.2f}" filter="url(#soft)"/>')
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#ffffff"/>')
    cxx, cyy = x + 56, y + h / 2
    if kind == "x":
        o.append(f'<circle cx="{cxx}" cy="{cyy}" r="25" fill="{RED}"/><path d="M{cxx - 10},{cyy - 10} l20,20 m0,-20 l-20,20" stroke="#fff" stroke-width="6" stroke-linecap="round"/>')
        col = "#2a2c38"
    else:
        o.append(f'<circle cx="{cxx}" cy="{cyy}" r="25" fill="{GREEN}"/><path d="M{cxx - 11},{cyy + 1} l8,9 l15,-17" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        col = "#14161f"
    o.append(txt(x + 102, y + h / 2 + 13, label, 38, col, 800, "start"))
    if strike > 0:
        tw = font(38).getlength(label) * 0.93
        o.append(f'<rect x="{x + 100}" y="{y + h / 2 - 2:.0f}" width="{tw * strike:.0f}" height="6" rx="3" fill="{RED}"/>')
    o.append('</g>')
    return "".join(o)


def stamp(cx, cy, label, t, t0, col=RED, rot=-12, size=110):
    """Красный штамп: влетает крупным и встаёт с ударом."""
    if t < t0:
        return ""
    p = prog(t, t0, 0.16)
    sc = 1.9 - 0.9 * ease_out(p) + 0.06 * bump(t, t0 + 0.16, 0.2)
    a = clamp(p * 2.5)
    f = font(size)
    w = f.getlength(label) + 70
    h = size * 1.15
    return (f'<g data-ck="label" data-n="stamp:{esc(label)}" opacity="{a:.2f}" transform="translate({cx} {cy}) rotate({rot}) scale({sc:.3f})">'
            f'<rect x="{-w / 2:.0f}" y="{-h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="16" fill="none" stroke="{col}" stroke-width="12"/>'
            f'<rect x="{-w / 2 + 14:.0f}" y="{-h / 2 + 14:.0f}" width="{w - 28:.0f}" height="{h - 28:.0f}" rx="10" fill="none" stroke="{col}" stroke-width="4" opacity=".7"/>'
            f'<text x="0" y="{size * 0.36:.0f}" font-family="{FONT}" font-weight="900" font-size="{size}" fill="{col}" text-anchor="middle">{esc(label)}</text></g>')


def name_tag(x, y, label, tx, ty, a=1.0):
    """Метка-плашка «ДИМА, 20» со стрелкой к герою."""
    w = font(40).getlength(label) + 40
    return (f'<g opacity="{a:.2f}"><path d="M{x + w / 2:.0f},{y + 36} L{tx:.0f},{ty:.0f}" stroke="#ffffff" stroke-width="5"/>'
            f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="8" fill="#ffffff"/>'
            f'<g data-ck="label" data-n="tag:{esc(label)}"><rect x="{x}" y="{y - 30}" width="{w:.0f}" height="66" rx="6" fill="{CREAM}"/>' + txt(x + w / 2, y + 15, label, 40, "#1a1c28", 900) + '</g></g>')


def week(x, y, day_i, dots, a=1.0):
    """Листок недели: красная шапка «НЕДЕЛЯ», крупный день, точки — прожитые вечера."""
    days = ["ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"]
    o = [f'<g opacity="{a:.2f}"><rect x="{x}" y="{y}" width="190" height="200" rx="16" fill="#f4f1ea"/>'
         f'<path d="M{x},{y + 16} a16,16 0 0 1 16,-16 h158 a16,16 0 0 1 16,16 v34 h-190 Z" fill="{RED}"/>',
         txt(x + 95, y + 37, "НЕДЕЛЯ", 24, "#ffffff", 800), txt(x + 95, y + 138, days[day_i], 76, "#1a1c28", 900)]
    for k in range(7):
        o.append(f'<circle cx="{x + 32 + k * 21}" cy="{y + 176}" r="6" fill="{"#1a1c28" if k < dots else "#c9c5bb"}"/>')
    o.append('</g>')
    return "".join(o)


def phone_frame(x, y, w, h, title="", sub=""):
    o = [f'<rect data-ck="panel" data-n="phone:{esc(title)}" x="{x}" y="{y}" width="{w}" height="{h}" rx="44" fill="#24262f" stroke="#3a3d4a" stroke-width="6"/>',
         f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="110" rx="38" fill="#2c2f3a"/>']
    if title:
        o.append(f'<circle cx="{x + 70}" cy="{y + 62}" r="26" fill="#4a4e5e"/>')
        o.append(txt(x + 112, y + 58, title, 32, "#ffffff", 800, "start"))
        if sub:
            o.append(txt(x + 112, y + 92, sub, 24, "#8a8fa0", 600, "start"))
    return "".join(o)


def desk_and_top():
    """Неподвижные зоны поверх камеры: тёмный стол под субтитрами (от 1358 px — герой не заезжает под буквы при наезде)
    и тень под шапкой (луна не ложится под «НОЧЬ · 01:47»)."""
    return ('<linearGradient id="topshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0d1c" stop-opacity=".85"/>'
            '<stop offset="1" stop-color="#0b0d1c" stop-opacity="0"/></linearGradient>'
            '<rect x="0" y="0" width="1080" height="190" fill="url(#topshade)"/>'
            '<rect x="0" y="1358" width="1080" height="562" fill="#0a0b14"/><rect x="0" y="1356" width="1080" height="5" fill="#1b1e33"/>')


def red_flash(a):
    return f'<rect width="{W}" height="{H}" fill="url(#redvig)" opacity="{a:.2f}"/>' if a > 0.01 else ""


# ---------------------------------------------------------------- субтитры
def wrap(words, size=SUB_SIZE, maxw=SUB_MAXW):
    f = font(size)
    lines, cur = [], []
    for i, w in enumerate(words):
        test = " ".join(x for _, x in cur + [(i, w)])
        if cur and f.getlength(test) > maxw:
            lines.append(cur)
            cur = []
        cur.append((i, w))
    if cur:
        lines.append(cur)
    # ровнее: если 2 строки и вторая — одно короткое слово, перенести одно слово вниз
    if len(lines) == 2 and len(lines[1]) == 1 and len(lines[0]) > 2:
        lines = [lines[0][:-1], lines[0][-1:] + lines[1]]
    return lines


def subtitle(t, chunk):
    """chunk: {words: [(text, start)], key: {индекс: цвет}}. Сказанное — белым (ключевое — своим цветом), несказанное — серым."""
    words = [w.upper() for w, _ in chunk["words"]]
    size = SUB_SIZE
    lines = wrap(words, size)
    while len(lines) > 2 and size > 60:
        size -= 4
        lines = wrap(words, size)
    n = len(lines)
    cap = size * 0.707
    pitch = SUB_PITCH * size / SUB_SIZE
    o = []
    for li, line in enumerate(lines):
        y = SUB_CENTER + cap / 2 + (li - (n - 1) / 2) * pitch
        spans = []
        for i, w in line:
            st = chunk["words"][i][1]
            said = t >= st - 0.02
            col = chunk["key"].get(i, "#ffffff") if said else GREY
            spans.append(f'<tspan fill="{col}">{esc(w)}</tspan>')
        body = " ".join(spans)
        o.append(f'<text x="540" y="{y + 5:.0f}" font-family="{FONT}" font-weight="900" font-size="{size}" fill="#000" opacity=".45" text-anchor="middle">{" ".join(esc(w) for _, w in line)}</text>')
        o.append(f'<text x="540" y="{y:.0f}" font-family="{FONT}" font-weight="900" font-size="{size}" text-anchor="middle">{body}</text>')
    return "".join(o)


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs()}{body}</svg>'


def cam(content, t, t0, t1, z0=1.0, z1=1.06, cx=540, cy=820, dx=0.0, punches=(), enter=True, extra_rot=0.0):
    """Живая камера: медленный наезд z0→z1 за план с дрейфом dx, удары-наезды на событиях, влёт плана (1,10→1 за 0,2 с)."""
    u = clamp((t - t0) / max(0.01, t1 - t0))
    z = z0 + (z1 - z0) * ease_io(u)
    for pt, amp in punches:
        z += amp * bump(t, pt, 0.4)
    if enter:
        e = prog(t, t0, 0.22)
        z *= 1 + 0.10 * (1 - ease_out(e))
    x = dx * (u - 0.5)
    return (f'<g transform="translate({cx + x:.1f} {cy:.1f}) rotate({extra_rot:.2f}) scale({z:.4f}) translate({-cx:.1f} {-cy:.1f})">{content}</g>')


# ---------------------------------------------------------------- вечерняя комната (рилс 138): диван, лампа, плед, сумерки
def evening_defs():
    return ('<linearGradient id="ewall" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100">'
            '<stop offset="0" stop-color="#1a1424"/><stop offset=".3" stop-color="#1d1626"/><stop offset=".7" stop-color="#0d0a12"/>'
            '<stop offset="1" stop-color="#0d0a12"/></linearGradient>'
            '<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#162046"/><stop offset=".6" stop-color="#2c3c74"/>'
            '<stop offset="1" stop-color="#55608e"/></linearGradient>'
            '<radialGradient id="lampglow"><stop offset="0" stop-color="#ffc66b" stop-opacity=".5"/><stop offset=".5" stop-color="#ff9e3d" stop-opacity=".16"/>'
            '<stop offset="1" stop-color="#ff9e3d" stop-opacity="0"/></radialGradient>'
            '<clipPath id="ewin"><rect x="90" y="190" width="400" height="560"/></clipPath>')


def evening_room(t, lamp=1.0):
    """Тёмный вечер в комнате: стены сливового тона (шире кадра — край сцены не виден при отъезде), окно с синими
    сумерками, дождём и силуэтами крыш без огней, шторы, торшер с тёплым светом (мерцает), диван и клетчатый плед."""
    o = [evening_defs(), '<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#ewall)"/>']
    # обои: еле заметные вертикальные полосы
    for k in range(-10, 22):                            # обои: полосы и ромбы — фактура, на которой видна качка камеры
        o.append(f'<rect x="{k * 90}" y="-1100" width="34" height="4200" fill="#ffffff" opacity=".08"/>')
        for j in range(-12, 34):
            o.append(f'<path d="M{k * 90 + 62},{j * 100} l14,22 l-14,22 l-14,-22 Z" fill="#ffffff" opacity=".15"/>')
    # окно с сумерками
    o.append('<rect x="90" y="190" width="400" height="560" fill="url(#dusk)"/><g clip-path="url(#ewin)">')
    r = random.Random(138)
    for k in range(14):
        a = 0.25 + 0.3 * math.sin(t * 1.1 + k * 1.7)
        o.append(f'<circle cx="{r.randint(100, 480)}" cy="{r.randint(200, 420)}" r="2.2" fill="#dfe6ff" opacity="{a:.2f}"/>')
    x = 80
    while x < 500:                                      # крыши и трубы, без огней
        w = r.randint(60, 120)
        top = r.randint(560, 660)
        o.append(f'<path d="M{x},{760} L{x},{top + 20} L{x + w / 2},{top} L{x + w},{top + 20} L{x + w},{760} Z" fill="#121528"/>')
        if r.random() < 0.5:
            o.append(f'<rect x="{x + w * 0.65:.0f}" y="{top - 30}" width="14" height="40" fill="#121528"/>')
        x += w - 6
    for k in range(70):                                 # дождь за окном: косые штрихи летят вниз
        rx = 80 + (k * 61) % 430 + ((t * 120) % 60)
        ry = 180 + (k * 137 + t * 950) % 600
        o.append(f'<path d="M{rx:.0f},{ry:.0f} l-9,34" stroke="#a9bdff" stroke-width="3" opacity="{0.35 + 0.2 * (k % 3) / 2:.2f}"/>')
    sway = 6 * math.sin(t * 0.9)                        # ветка за окном качается
    o.append(f'<path d="M490,330 Q{380 + sway:.0f},{360 + sway / 2:.0f} {260 + sway * 1.6:.0f},{420 + sway:.0f}" stroke="#0c0e1d" stroke-width="10" fill="none" stroke-linecap="round"/>'
             f'<path d="M{380 + sway:.0f},{362 + sway / 2:.0f} q-20,-40 -60,-50" stroke="#0c0e1d" stroke-width="6" fill="none" stroke-linecap="round"/>')
    o.append('</g><rect x="90" y="190" width="400" height="560" fill="none" stroke="#0e0b14" stroke-width="16"/>'
             '<rect x="282" y="190" width="14" height="560" fill="#0e0b14"/><rect x="70" y="745" width="440" height="22" rx="5" fill="#241c2c"/>')
    # шторы
    for xx, d in ((48, 1), (482, -1)):
        o.append(f'<path d="M{xx},150 h{70 * d} q{-10 * d},300 {12 * d},640 h{-70 * d} q{-14 * d},-320 0,-640 Z" fill="#3a1e2a"/>')
    # картина на стене
    o.append('<rect x="640" y="300" width="230" height="170" rx="6" fill="#120e18" stroke="#3a2c3a" stroke-width="8"/>'
             '<path d="M660,450 l60,-70 l45,45 l35,-30 l50,55 Z" fill="#2a2234"/>')
    # торшер (правый край — за кадром не нужен: стоит у стены справа)
    fl = lamp * (0.82 + 0.12 * math.sin(t * 7.3) + 0.08 * math.sin(t * 17.0))   # старый торшер мигает
    o.append(f'<circle cx="905" cy="640" r="{430 * fl:.0f}" fill="url(#lampglow)" opacity="{fl:.2f}"/>')
    for k in range(36):                                 # пылинки в свете торшера плывут
        px = 700 + (k * 53 + t * (18 + k % 5 * 7)) % 380
        py = 420 + (k * 97 - t * (25 + k % 4 * 9)) % 620
        o.append(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{3 + k % 3}" fill="#ffd9a0" opacity="{0.35 + 0.3 * math.sin(t * 3 + k):.2f}"/>'
             '<rect x="899" y="660" width="10" height="560" fill="#2a2230"/><ellipse cx="904" cy="1220" rx="60" ry="14" fill="#1a1520"/>'
             f'<path d="M840,660 L968,660 L938,560 L870,560 Z" fill="#d9a04a" opacity="{0.75 + 0.25 * fl:.2f}"/>'
             '<path d="M840,660 L968,660 L962,672 L846,672 Z" fill="#a8742e"/>')
    # диван
    o.append('<rect x="20" y="1010" width="1040" height="250" rx="60" fill="#2b2a3c"/>'
             '<rect x="20" y="1180" width="1040" height="200" rx="30" fill="#232232"/>'
             '<rect x="-10" y="1060" width="130" height="320" rx="50" fill="#302f43"/><rect x="960" y="1060" width="130" height="320" rx="50" fill="#302f43"/>'
             '<path d="M120,1200 h840" stroke="#1b1a28" stroke-width="6"/>')
    # плед в клетку, свисает справа
    o.append('<g><path d="M680,1040 q120,-30 250,10 l30,300 q-140,30 -300,0 Z" fill="#6e2a2e"/>')
    for k in range(6):
        o.append(f'<path d="M{700 + k * 45},1040 l{8 + k * 2},300" stroke="#c9963a" stroke-width="7" opacity=".55"/>')
    for k in range(5):
        o.append(f'<path d="M688,{1080 + k * 55} q140,{-8 + k * 2} 270,0" stroke="#c9963a" stroke-width="7" fill="none" opacity=".45"/>')
    o.append('</g>')
    # пол
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#0a0810"/>')
    return "".join(o)


def dots_bg(t, dim=1.0, speed=60.0, col="#3b2b58", line="#9a5ff0"):
    """Тёмная перебивка 138: поле круглых точек сливового цвета (шире кадра) и плывущие фиолетовые линии."""
    o = ['<rect data-ck="scene" x="-650" y="-750" width="2380" height="3050" fill="none"/>']
    off = (t * speed) % 110
    for gy in range(-880, 2300, 110):
        for gx in range(-660, 1800, 110):
            x, y = gx + off * 0.4, gy + off
            o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="34" fill="{col}" stroke="#5d4a8a" stroke-width="4" opacity="{dim:.2f}"/>'
                     f'<circle cx="{x - 9:.0f}" cy="{y - 9:.0f}" r="9" fill="#5a4580" opacity="{dim:.2f}"/>')
    for k, (y0, amp, sp) in enumerate([(620, 70, 1.2), (1150, 50, 1.6)]):
        pts = [f"{-80 + i * 100:.0f},{y0 + i * 18 * (1 - 2 * k) + amp * math.sin(i * 0.6 + t * sp * speed / 30 + k):.0f}" for i in range(14)]
        d = "M" + " L".join(pts)
        o.append(f'<path d="{d}" fill="none" stroke="{line}" stroke-width="44" opacity=".14" stroke-linejoin="round"/>'
                 f'<path d="{d}" fill="none" stroke="{line}" stroke-width="11" opacity=".55" stroke-linejoin="round"/>')
    o.append('<rect x="-900" y="1330" width="2880" height="1900" fill="#0a0810" opacity=".9"/>')
    return "".join(o)
