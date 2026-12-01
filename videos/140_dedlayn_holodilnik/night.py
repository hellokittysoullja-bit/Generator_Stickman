"""Рилс 140 «Дедлайн и холодильник» — формат «ночь» (scripts/night_format), основа — 139, без студии. Сценарий —
retention_tz.md, шаг 5, дословно. frame(t) → SVG.

Главное отличие от 139 — начало (разбор 139 в retention_tz.md): с кадра 0 до конца первой фразы — крупный якорь
«ДЕДЛАЙН ЗАВТРА» (кегль 150, белый, «ЗАВТРА» оранжевым, верхняя треть, на чистой стене); Дима крупно яростно трёт
холодильник — пена, брызги, блеск, календарь с красным кругом на дверце; кухня тёмная, но холодильник и Дима под лампой.
Середина — история на Диме и предметах: носки по цветам, плита сверкает, пустой документ с курсором, бесконечный свиток
в тумане, ножницы отрезают страницу, таймер 20:00, страницы вылетают (счётчик 1→4), холодильник одиноко блестит.

Тайминг — пословно из voice/words_fixed.json (nf_words.py, nf_tighten.py 0,35 с). Планы 0,6–2 с. Камера: наезд за план
≥ 0,30, дрейф 110 px, удары на словах, качка ≤ ±9 px. Слои размечены data-ck для nf_check_layout.py.
"""
import json
import math
import os
import random
import sys

import nf_draw
from nf_draw import GREEN, ORANGE, RED, CREAM, base_bg, cat, clamp, ease_out, ease_io, phone_frame, pop, prog, red_flash, stamp, subtitle, svg, txt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import anim  # noqa: E402  (влёт хука по правилам 28–29)

WD = json.load(open(os.path.join(HERE, "voice", "words_fixed.json")))


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


DURATION = round(E(70) + 0.7, 2)
PHRASES = [(0, 5), (6, 13), (14, 20), (21, 27), (28, 35), (36, 41), (42, 49), (50, 58), (59, 67), (68, 70)]
YEL = "#ffd24a"
BLUE = "#4fb3ff"

CHUNKS = [((0, 1), {1: ORANGE}), ((2, 5), {5: ORANGE}), ((6, 9), {9: GREEN}), ((10, 13), {13: YEL}), ((14, 15), {15: YEL}),
          ((16, 17), {}), ((18, 20), {20: RED}), ((21, 24), {24: RED}), ((25, 27), {26: YEL}), ((28, 31), {31: GREEN}),
          ((32, 35), {35: RED}), ((36, 38), {}), ((39, 41), {41: ORANGE}), ((42, 43), {43: GREEN}), ((44, 47), {46: ORANGE, 47: ORANGE}),
          ((48, 49), {49: GREEN}), ((50, 52), {}), ((53, 54), {54: GREEN}), ((55, 58), {58: GREEN}), ((59, 60), {60: ORANGE}),
          ((61, 64), {62: GREEN}), ((65, 67), {65: GREEN}), ((68, 69), {69: ORANGE}), ((70, 70), {70: GREEN})]


def _word(i):
    return WD[i]["word"].strip().rstrip(".,:")


def _chunks():
    out = []
    for (a, b), key in CHUNKS:
        words = [(_word(i), S(i)) for i in range(a, b + 1)]
        out.append(dict(t0=0.0 if a == 0 else S(a) - 0.05, words=words, key={i - a: c for i, c in key.items()}, end=E(b)))
    for k, c in enumerate(out):
        nxt = out[k + 1]["t0"] if k + 1 < len(out) else DURATION
        c["t1"] = min(nxt, c["end"] + 0.7)
    return out


SUBS = _chunks()
HOOK_HIT = round(S(1) + 0.12, 3)          # «завтрА» — второй удар камерой


def bump(t, t0, dur=0.35):
    if t < t0 or t > t0 + dur:
        return 0.0
    x = min(1.0, (t - t0) / dur)
    return math.sin(math.pi * x) * (1 - x) ** 0.5


# ---------------------------------------------------------------- камера: точка сцены (fx, fy) — в точку экрана (540, 760)
ZOOM_MIN, DRIFT, PUNCH = 0.30, 110.0, 1.5


def cam(content, t, t0, t1, z0=1.0, z1=1.2, fx=540, fy=760, dx=1, punches=()):
    dz = z1 - z0
    z1 = z0 + max(ZOOM_MIN, abs(dz)) * (1 if dz >= 0 else -1)
    u = clamp((t - t0) / max(0.01, t1 - t0))
    z = z0 + (z1 - z0) * ease_io(u)
    for pt, amp in punches:
        z += amp * PUNCH * bump(t, pt, 0.4)
    z *= 1 + 0.10 * (1 - ease_out(prog(t, t0, 0.22)))
    x = DRIFT * max(-1.0, min(1.0, dx)) * (u - 0.5)
    sx = 6 * math.sin(t * 2.3) + 3 * math.sin(t * 5.9)
    sy = 5 * math.cos(t * 1.9) + 2 * math.sin(t * 6.3)
    rot = 0.35 * math.sin(t * 1.7)
    return (f'<g transform="translate({540 + x + sx:.1f} {760 + sy:.1f}) rotate({rot:.2f}) scale({z:.4f}) translate({-fx:.1f} {-fy:.1f})">'
            f'{content}</g>')


def dima(*a, **k):
    k["live"] = True
    k["phone"] = False
    k["body_to"] = 2400          # тело уходит под стол: рамка тела всегда ниже кадра (проверка краёв — по голове)
    return nf_draw.dima(*a, **k)


def my_defs():
    return ('<defs><linearGradient id="kwall" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100">'
            '<stop offset="0" stop-color="#1c2838"/><stop offset=".35" stop-color="#1a2433"/><stop offset=".7" stop-color="#0b1018"/>'
            '<stop offset="1" stop-color="#0b1018"/></linearGradient>'
            '<linearGradient id="rwall" gradientUnits="userSpaceOnUse" x1="0" y1="-1100" x2="0" y2="3100">'
            '<stop offset="0" stop-color="#1d1a33"/><stop offset=".35" stop-color="#1a1730"/><stop offset=".7" stop-color="#0b0a16"/>'
            '<stop offset="1" stop-color="#0b0a16"/></linearGradient>'
            '<radialGradient id="warm"><stop offset="0" stop-color="#ffe8b8" stop-opacity=".55"/><stop offset=".5" stop-color="#ffc878" stop-opacity=".18"/>'
            '<stop offset="1" stop-color="#ffc878" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="cool"><stop offset="0" stop-color="#cfe6ff" stop-opacity=".55"/><stop offset="1" stop-color="#cfe6ff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="scrglow"><stop offset="0" stop-color="#dfe9ff" stop-opacity=".45"/><stop offset="1" stop-color="#9cb8ff" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="fog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0a16" stop-opacity="1"/>'
            '<stop offset=".55" stop-color="#2a2d48" stop-opacity=".85"/><stop offset="1" stop-color="#2a2d48" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f4f8fb"/><stop offset=".8" stop-color="#e2e9ee"/>'
            '<stop offset="1" stop-color="#b9c4cc"/></linearGradient></defs>')


def star(x, y, r, col="#ffffff", rot=0.0):
    if r < 1:
        return ""
    return (f'<path transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f})" d="M0,{-r:.0f} Q0,0 {r:.0f},0 Q0,0 0,{r:.0f} Q0,0 {-r:.0f},0 Q0,0 0,{-r:.0f} Z" '
            f'fill="{col}"/>')


def sparkles(t, pts, k=1.0, speed=7.0):
    o = []
    for i, (x, y, r) in enumerate(pts):
        a = max(0.0, math.sin(t * speed + i * 1.9))
        o.append(star(x, y, r * a * k, "#ffffff", 20 * i + t * 40))
    return "".join(o)


# ---------------------------------------------------------------- места: кухня под лампой, ночная комната
def kitchen_bg(t, light=1.0, lx=640, ly=820):
    o = ['<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#kwall)"/>']
    for gy in range(600, 1160, 64):                     # фартук плиткой — ниже якоря, верх стены чистый
        o.append(f'<path d="M-900,{gy} H1980" stroke="#0f1620" stroke-width="5"/>')
    for gx in range(-900, 1980, 64):
        o.append(f'<path d="M{gx},600 V1160" stroke="#0f1620" stroke-width="5"/>')
    o.append('<rect x="-900" y="1160" width="2880" height="40" fill="#30281f"/><rect x="-900" y="1200" width="2880" height="200" fill="#1a1510"/>')
    fl = light * (0.92 + 0.08 * math.sin(t * 3.3))
    o.append(f'<ellipse cx="{lx}" cy="{ly}" rx="{760 * fl:.0f}" ry="{820 * fl:.0f}" fill="url(#warm)" opacity="{fl:.2f}"/>')
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#05070a"/>')
    return "".join(o)


def room_bg(t, glow=0.0):
    """Ночная комната со столом: стена, окно с огоньками города (без луны), полка; glow — свет экрана."""
    o = ['<rect data-ck="scene" x="-900" y="-1100" width="2880" height="4200" fill="url(#rwall)"/>',
         '<rect x="-380" y="560" width="300" height="420" fill="#141a36"/><rect x="1160" y="560" width="300" height="420" fill="#141a36"/>']
    r = random.Random(140)
    for k in range(26):
        x = r.choice([r.randint(-370, -100), r.randint(1170, 1440)])
        y = r.randint(700, 960)
        a = 0.5 + 0.4 * math.sin(t * 1.1 + k)
        o.append(f'<rect x="{x}" y="{y}" width="12" height="12" fill="#e9c25a" opacity="{a:.2f}"/>')
    o.append('<rect x="-900" y="1080" width="2880" height="30" fill="#3a2a22"/><rect x="-900" y="1110" width="2880" height="300" fill="#21170f"/>')
    if glow > 0:
        o.append(f'<ellipse cx="640" cy="760" rx="{620 * glow:.0f}" ry="{560 * glow:.0f}" fill="url(#scrglow)"/>')
    o.append('<rect x="-900" y="1358" width="2880" height="1800" fill="#05070a"/>')
    return "".join(o)


# ---------------------------------------------------------------- предметы
def fridge(x, y, w, h, t, shine=1.0, cal=True, ring=0.0, door=0.0, uid="f"):
    """Холодильник: морозилка сверху, календарь на магните с красным кругом, блик бежит; door 0…1 — дверца открыта."""
    fz = y + 0.34 * h
    o = [f'<rect x="{x - 16}" y="{y + h - 20}" width="{w + 32}" height="40" rx="12" fill="#000" opacity=".35"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34" fill="url(#steel)"/>',
         f'<rect x="{x}" y="{fz - 5:.0f}" width="{w}" height="10" fill="#8f9aa4"/>',
         f'<rect x="{x + 26}" y="{y + 60}" width="18" height="{0.34 * h - 110:.0f}" rx="9" fill="#9aa6b0"/>',
         f'<rect x="{x + 26}" y="{fz + 50:.0f}" width="18" height="{0.4 * h:.0f}" rx="9" fill="#9aa6b0"/>']
    if door > 0:                                        # дверца распахнута к нам на петле справа
        o.append(f'<rect x="{x + 8}" y="{fz + 8:.0f}" width="{w - 16}" height="{y + h - fz - 16:.0f}" rx="10" fill="#fff3c4"/>')
        for k in range(3):
            o.append(f'<rect x="{x + 20}" y="{fz + 120 + k * 150:.0f}" width="{w - 40}" height="10" fill="#d8cfa6"/>')
        o.append(f'<circle cx="{x + w / 2:.0f}" cy="{fz + 200:.0f}" r="{280 * door:.0f}" fill="url(#warm)"/>')
        dw = w * math.cos(door * 1.25)
        sk = 40 * door
        o.append(f'<path d="M{x + w:.0f},{fz:.0f} L{x + w - dw:.0f},{fz - sk:.0f} L{x + w - dw:.0f},{y + h + sk:.0f} L{x + w:.0f},{y + h:.0f} Z" fill="#dfe6eb" stroke="#9aa6b0" stroke-width="4"/>')
    clip = f"frclip{uid}"
    o.append(f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34"/></clipPath><g clip-path="url(#{clip})">')
    span = w + h + 500
    for k, sp in enumerate((1100, 700)):
        p = (t * sp + k * 400) % span - 250
        o.append(f'<path d="M{x + p:.0f},{y - 40} l90,0 l{-h * 0.5:.0f},{h + 80} l-90,0 Z" fill="#ffffff" opacity="{(0.55 - 0.25 * k) * shine:.2f}"/>')
    o.append('</g>')
    if cal:
        cx0, cy0, cw, ch = x + 0.42 * w, y + 0.05 * h, 0.46 * w, 0.25 * h
        sw = 2.5 * math.sin(t * 5)
        o.append(f'<g transform="rotate({sw:.1f} {cx0 + cw / 2:.0f} {cy0:.0f})">'
                 f'<rect x="{cx0:.0f}" y="{cy0:.0f}" width="{cw:.0f}" height="{ch:.0f}" rx="8" fill="#fbf7ee" stroke="#c8c0ae" stroke-width="3"/>'
                 f'<rect x="{cx0:.0f}" y="{cy0:.0f}" width="{cw:.0f}" height="{ch * 0.2:.0f}" rx="8" fill="{RED}"/>'
                 f'<circle cx="{cx0 + cw / 2:.0f}" cy="{cy0 - 4:.0f}" r="12" fill="#3d5fe0"/>')
        gx, gy = cx0 + cw * 0.08, cy0 + ch * 0.28
        cwid, chei = cw * 0.84 / 5, ch * 0.64 / 4
        for i in range(5):
            for j in range(4):
                o.append(f'<rect x="{gx + i * cwid + 3:.0f}" y="{gy + j * chei + 3:.0f}" width="{cwid - 6:.0f}" height="{chei - 6:.0f}" rx="3" fill="#d8d1c2"/>')
        rx_, ry_ = gx + 3.5 * cwid, gy + 2.5 * chei
        rr = 1 + 0.25 * ring + 0.08 * math.sin(t * 10)
        o.append(f'<rect x="{rx_ - cwid / 2 + 3:.0f}" y="{ry_ - chei / 2 + 3:.0f}" width="{cwid - 6:.0f}" height="{chei - 6:.0f}" rx="3" fill="{RED}" opacity=".85"/>'
                 f'<ellipse cx="{rx_:.0f}" cy="{ry_:.0f}" rx="{cwid * 0.85 * rr:.0f}" ry="{chei * 0.8 * rr:.0f}" fill="none" stroke="{RED}" stroke-width="{7 + 5 * ring:.0f}"/></g>')
    return "".join(o)


def sponge(x, y, rot=0.0, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})"><rect x="-55" y="-34" width="110" height="68" rx="14" fill="#f5cf3a"/>'
            '<rect x="-55" y="-34" width="110" height="22" rx="10" fill="#3db06a"/>'
            '<circle cx="-24" cy="10" r="6" fill="#d9ad20"/><circle cx="12" cy="18" r="5" fill="#d9ad20"/><circle cx="30" cy="4" r="4" fill="#d9ad20"/></g>')


def scissors(x, y, s=1.0, rot=0.0, open_=0.5):
    a = 8 + 22 * open_
    blade = '<path d="M0,0 L250,-14 Q262,0 250,10 Z" fill="#dfe6ee" stroke="#8a96a6" stroke-width="5"/>'
    ring = '<ellipse cx="-70" cy="0" rx="46" ry="30" fill="none" stroke="{c}" stroke-width="20"/>'
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})">'
            f'<g transform="rotate({-a:.1f})">{blade}{ring.format(c=RED)}</g>'
            f'<g transform="rotate({a:.1f}) scale(1 -1)">{blade}{ring.format(c=RED)}</g>'
            '<circle r="12" fill="#5a6470"/></g>')


def arm_to(cx, cy, s, hx, hy, side=1):
    """Рукав худи от плеча Димы к кисти (hx, hy)."""
    R = 125 * s
    sh = cy + R * 0.92
    sx, sy = cx + side * 175 * s, sh + 90 * s
    qx, qy = (sx + hx) / 2 + side * 30 * s, min(sy, hy) - 30 * s
    return (f'<path d="M{sx:.0f},{sy:.0f} Q{qx:.0f},{qy:.0f} {hx:.0f},{hy:.0f}" fill="none" stroke="#d9ab35" stroke-width="{74 * s:.0f}" stroke-linecap="round"/>'
            f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="{36 * s:.0f}" fill="#efc7a9"/>')


def foam(t, x, y, r=130, n=16, seed=1):
    rr = random.Random(seed)
    o = []
    for k in range(n):
        a, d, sz, ph = rr.uniform(0, 6.28), rr.uniform(0.2, 1.0) * r, rr.uniform(16, 38), rr.random()
        sz *= 0.85 + 0.25 * math.sin(t * 9 + ph * 7)
        o.append(f'<circle cx="{x + d * math.cos(a):.0f}" cy="{y + d * math.sin(a) * 0.8:.0f}" r="{sz:.0f}" fill="#ffffff" opacity=".92"/>'
                 f'<circle cx="{x + d * math.cos(a) - sz * 0.3:.0f}" cy="{y + d * math.sin(a) * 0.8 - sz * 0.3:.0f}" r="{sz * 0.3:.0f}" fill="#cfe9ff"/>')
    for k in range(6):                                  # пузыри всплывают
        u = (t * 0.9 + k / 6) % 1
        o.append(f'<circle cx="{x - 120 + k * 50 + 20 * math.sin(u * 8 + k):.0f}" cy="{y - u * 380:.0f}" r="{10 + 8 * u:.0f}" fill="none" stroke="#dff2ff" stroke-width="4" opacity="{0.8 * (1 - u):.2f}"/>')
    return "".join(o)


def splashes(t, x, y, n=12, spread=420, seed=2):
    rr = random.Random(seed)
    o = []
    for k in range(n):
        ang, sp, ph = rr.uniform(-2.9, -0.2), rr.uniform(0.6, 1.0) * spread, rr.random()
        u = (t * 1.8 + ph) % 1
        px = x + math.cos(ang) * sp * u
        py = y + math.sin(ang) * sp * u + 500 * u * u
        o.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="9" ry="14" fill="{BLUE}" opacity="{0.9 * (1 - u):.2f}" transform="rotate({math.degrees(ang) + 90:.0f} {px:.0f} {py:.0f})"/>')
    return "".join(o)


def sweat(x, y, t, s=1.0):
    u = (t * 1.2) % 1
    return f'<path transform="translate({x:.0f} {y + 60 * u:.0f}) scale({s:.2f})" d="M0,-26 Q18,0 0,14 Q-18,0 0,-26 Z" fill="#9fdcff" opacity="{1 - u:.2f}"/>'


def stove(x, y, w, t, shine=0.0, uid="s", face=None):
    """Плита: варочная поверхность в перспективе, 4 конфорки, духовка со стеклом; shine 0…1 — грязь уходит, блеск."""
    top = y
    o = [f'<path d="M{x + 30},{top} L{x + w - 30},{top} L{x + w},{top + 90} L{x},{top + 90} Z" fill="#2b2f36"/>',
         f'<rect x="{x}" y="{top + 90}" width="{w}" height="{1360 - top - 90}" fill="#d9dfe4"/>',
         f'<rect x="{x}" y="{top + 90}" width="{w}" height="46" fill="#bcc5cc"/>']
    for k in range(4):
        o.append(f'<circle cx="{x + 60 + k * (w - 120) / 3:.0f}" cy="{top + 113}" r="14" fill="#2b2f36"/>')
    for i, (u, v) in enumerate([(0.3, 0.32), (0.7, 0.32), (0.25, 0.72), (0.75, 0.72)]):
        bx = x + 30 + (w - 60) * u + (v - 0.5) * 0
        by = top + 90 * v
        o.append(f'<ellipse cx="{bx:.0f}" cy="{by:.0f}" rx="{w * 0.14:.0f}" ry="{20:.0f}" fill="#16181c" stroke="#5a606a" stroke-width="4"/>')
    ox, oy, ow, oh = x + 40, top + 170, w - 80, 1360 - top - 220
    o.append(f'<rect x="{ox}" y="{oy}" width="{ow}" height="{oh}" rx="18" fill="#1c2026" stroke="#9aa4ad" stroke-width="6"/>'
             f'<rect x="{ox + 40}" y="{oy - 30}" width="{ow - 80}" height="16" rx="8" fill="#9aa4ad"/>')
    if face:                                            # в стекле духовки отражается Дима
        o.append(f'<g opacity="{0.25 + 0.35 * shine:.2f}" transform="translate({ox + ow / 2:.0f} {oy + oh * 0.45:.0f}) scale(.42) translate(-540 -700)">{face}</g>')
    dirt = 1 - shine
    if dirt > 0.02:
        rr = random.Random(7)
        for k in range(9):
            o.append(f'<ellipse cx="{x + rr.uniform(40, w - 40):.0f}" cy="{top + rr.uniform(20, 380):.0f}" rx="{rr.uniform(22, 48):.0f}" ry="{rr.uniform(10, 22):.0f}" '
                     f'fill="#6b4a2a" opacity="{0.75 * dirt:.2f}"/>')
    clip = f"stclip{uid}"
    o.append(f'<clipPath id="{clip}"><rect x="{x}" y="{top}" width="{w}" height="{1360 - top}"/></clipPath><g clip-path="url(#{clip})">')
    p = (t * 1300) % (w + 900) - 300
    o.append(f'<path d="M{x + p:.0f},{top - 20} l110,0 l-300,{1400 - top} l-110,0 Z" fill="#ffffff" opacity="{0.15 + 0.5 * shine:.2f}"/></g>')
    if shine > 0.3:
        o.append(f'<ellipse cx="{x + w / 2:.0f}" cy="{top + 250}" rx="{w * 0.8 * shine:.0f}" ry="{340 * shine:.0f}" fill="url(#cool)" opacity="{0.6 * shine:.2f}"/>')
    return "".join(o)


def laptop(x, y, w, h, t, lines=0.0, cursor=True, uid="l", glow=1.0):
    """Ноутбук экраном к нам; на экране документ: строки lines (0…1 заполненности), мигающий курсор."""
    o = [f'<ellipse cx="{x + w / 2:.0f}" cy="{y + h / 2:.0f}" rx="{w * 0.9:.0f}" ry="{h * 0.9:.0f}" fill="url(#scrglow)" opacity="{glow:.2f}"/>',
         f'<rect data-ck="panel" data-n="laptop:{uid}" x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#24262f" stroke="#3a3d4a" stroke-width="6"/>',
         f'<rect x="{x + 22}" y="{y + 22}" width="{w - 44}" height="{h - 44}" rx="8" fill="#f7f8fb"/>',
         f'<rect x="{x + 22}" y="{y + 22}" width="{w - 44}" height="48" fill="#dfe3ea"/>',
         f'<path d="M{x - 40},{y + h + 50} L{x + w + 40},{y + h + 50} L{x + w},{y + h} L{x},{y + h} Z" fill="#3a3d4a"/>']
    lx, ly, lw = x + 60, y + 110, w - 120
    n = int(9 * lines + 0.999)
    for k in range(n):
        ww = lw * (0.55 + 0.4 * ((k * 37) % 10) / 10)
        if k == n - 1:
            ww *= clamp(9 * lines - k)
        o.append(f'<rect x="{lx}" y="{ly + k * 46}" width="{ww:.0f}" height="16" rx="8" fill="#9aa3b5"/>')
    if cursor and int(t * 2.4) % 2 == 0:
        cy_ = ly + n * 46 - 14
        cx_ = lx + (lw * (0.55 + 0.4 * (((n - 1) * 37) % 10) / 10) + 12 if n else 0)
        o.append(f'<rect x="{cx_:.0f}" y="{cy_:.0f}" width="8" height="52" fill="#1e5bff"/>')
    return "".join(o)


def page(x, y, w, h, t, lines=0.0, border=0.0, col=GREEN, rot=0.0):
    o = [f'<g transform="rotate({rot:.1f} {x + w / 2:.0f} {y + h / 2:.0f})">']
    if border > 0:
        o.append(f'<rect x="{x - 18}" y="{y - 18}" width="{w + 36}" height="{h + 36}" rx="16" fill="none" stroke="{col}" stroke-width="14" '
                 f'opacity="{border:.2f}"/>')
    o.append(f'<rect data-ck="panel" data-n="page" x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fbfaf6"/>'
             f'<path d="M{x + w - 60},{y} L{x + w},{y + 60} L{x + w - 60},{y + 60} Z" fill="#dcd8cc"/>')
    n = int(11 * lines + 0.999)
    for k in range(n):
        ww = (w - 80) * (0.6 + 0.38 * ((k * 53) % 10) / 10)
        if k == n - 1:
            ww *= clamp(11 * lines - k)
        o.append(f'<rect x="{x + 40}" y="{y + 70 + k * (h - 110) / 11:.0f}" width="{ww:.0f}" height="14" rx="7" fill="#8f98aa"/>')
    o.append('</g>')
    return "".join(o)


def ktimer(x, y, r, t, val, rot=0.0, ring=0.0, name="timer"):
    """Кухонный таймер: оранжевое тело, циферблат крутится, цифры в окошке."""
    sh = 10 * ring * math.sin(t * 60)
    o = [f'<g transform="translate({x + sh:.0f} {y:.0f}) rotate({4 * ring * math.sin(t * 47):.1f})">',
         f'<circle r="{r * 1.08:.0f}" fill="#000" opacity=".3" transform="translate(0 {r * 0.1:.0f})"/>',
         f'<circle r="{r:.0f}" fill="{ORANGE}"/><circle r="{r * 0.86:.0f}" fill="#fff2e0"/>',
         f'<g transform="rotate({rot:.1f})">']
    for k in range(24):
        L = 0.16 if k % 2 == 0 else 0.08
        o.append(f'<rect x="{-3}" y="{-r * 0.84:.0f}" width="6" height="{r * L:.0f}" fill="#4a3a2a" transform="rotate({k * 15})"/>')
    o.append(f'<path d="M0,{-r * 0.84:.0f} l-14,-26 h28 Z" fill="{RED}"/></g>'
             f'<rect x="{-r * 0.2:.0f}" y="{-r * 1.18:.0f}" width="{r * 0.4:.0f}" height="{r * 0.2:.0f}" rx="8" fill="#c95f10"/>'
             f'<g data-ck="label" data-n="{name}"><rect x="{-r * 0.62:.0f}" y="{-r * 0.26:.0f}" width="{r * 1.24:.0f}" height="{r * 0.52:.0f}" rx="14" fill="#14161f"/>'
             + txt(0, r * 0.15, val, int(r * 0.4), GREEN if val.startswith("00") else "#ffffff", 900) + '</g>')
    if ring > 0:
        for k in range(3):
            o.append(f'<path d="M{r * 1.15 + k * 30:.0f},{-r * 0.5:.0f} q30,{r * 0.5:.0f} 0,{r:.0f}" stroke="{YEL}" stroke-width="12" fill="none" '
                     f'stroke-linecap="round" opacity="{ring:.2f}"/>'
                     f'<path d="M{-r * 1.15 - k * 30:.0f},{-r * 0.5:.0f} q-30,{r * 0.5:.0f} 0,{r:.0f}" stroke="{YEL}" stroke-width="12" fill="none" '
                     f'stroke-linecap="round" opacity="{ring:.2f}"/>')
    o.append('</g>')
    return "".join(o)


def sock(x, y, s=1.0, rot=0.0, col=RED):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})"><path d="M-30,-70 h56 v70 q0,40 -40,40 h-50 q-26,0 -26,-26 q0,-24 26,-26 h34 Z" fill="{col}"/>'
            '<rect x="-30" y="-70" width="56" height="14" fill="#ffffff" opacity=".8"/><rect x="-30" y="-46" width="56" height="8" fill="#ffffff" opacity=".6"/></g>')


def rays(x, y, r, t, col=ORANGE, a=0.3, n=14, speed=70.0):
    if a <= 0.01:
        return ""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) rotate({t * speed % 360:.1f})" opacity="{a:.2f}">']
    w = math.pi / n * 0.55
    for k in range(n):
        an = 2 * math.pi * k / n
        o.append(f'<path d="M0,0 L{r * math.cos(an - w):.0f},{r * math.sin(an - w):.0f} L{r * math.cos(an + w):.0f},{r * math.sin(an + w):.0f} Z" fill="{col}"/>')
    o.append('</g>')
    return "".join(o)


# ---------------------------------------------------------------- шапка: «ЧАСТЬ 1 / НОЧЬ · 23:40», справа «ДО ДЕДЛАЙНА» бегущие часы
RATES = [(0.0, 900.0), (7.81, 3200.0), (10.01, 700.0), (14.72, 1200.0), (20.84, 500.0)]


def left_sec(t):
    v, prev_t, prev_r = 37200.0, 0.0, RATES[0][1]
    for t0, r in RATES[1:]:
        if t <= t0:
            break
        v -= (t0 - prev_t) * prev_r
        prev_t, prev_r = t0, r
    return v - (t - prev_t) * prev_r


def header(t):
    v = max(0, int(left_sec(t)))
    val = f"{v // 3600}:{v // 60 % 60:02d}:{v % 60:02d}"
    fast = 7.81 <= t < 10.01
    col = RED if fast else ("#ffffff" if t < 7.81 else ORANGE)
    hit = max(bump(t, S(0), 0.4), bump(t, S(24), 0.4), bump(t, 7.81, 0.4))
    sc = 1 + 0.25 * hit
    jit = 3 * math.sin(t * 50) if (t < 2.4 or fast) else 0.0
    return ('<g data-ck="label" data-n="header:left">' + txt(46, 72, "ЧАСТЬ 1", 30, "#ffffff", 800, "start")
            + txt(46, 110, "НОЧЬ · 23:40", 28, ORANGE, 700, "start") + '</g>'
            + '<g data-ck="label" data-n="header:right">' + txt(1034, 70, "ДО ДЕДЛАЙНА", 25, "#aab0c4", 700, "end")
            + f'<g transform="translate(1034 {140 + jit:.1f}) scale({sc:.3f}) translate(-1034 -140)">{txt(1034, 140, val, 60, col, 900, "end")}</g></g>')


def anchor(t):
    """Якорь хука: с кадра 0 до конца первой фразы, кегль 150, «ДЕДЛАЙН» белым, «ЗАВТРА» оранжевым."""
    end = E(5) + 0.12
    if t > end + 0.2:
        return ""
    a = 1.0 - clamp((t - end) / 0.2)
    sc = 1 + 0.07 * bump(t, HOOK_HIT, 0.4) + 0.04 * bump(t, S(5), 0.4)
    st = 'stroke="#0b0d1c" stroke-width="14" paint-order="stroke" stroke-linejoin="round"'
    return (f'<g data-ck="label" data-n="anchor" opacity="{a:.2f}" transform="translate(540 370) scale({sc:.3f}) translate(-540 -370)">'
            + txt(540, 318, "ДЕДЛАЙН", 150, "#ffffff", 900, extra=st) + txt(540, 470, "ЗАВТРА", 150, ORANGE, 900, extra=st) + '</g>')


# ---------------------------------------------------------------- планы
FR = (560, 560, 440, 800)          # холодильник хука: x, y, w, h (низ 1360)


def rub_pos(t, cx=790, cy=1010, r=70, w=15.0):
    return cx + r * math.cos(t * w), cy + 0.7 * r * math.sin(t * w)


def hook_scene(t, close=False):
    x, y, w, h = FR
    o = [my_defs(), kitchen_bg(t, 1.15, 600, 860), fridge(x, y, w, h, t, 1.0, ring=bump(t, HOOK_HIT, 0.5) + 0.6 * bump(t, S(5), 0.5), uid="h")]
    hx, hy = rub_pos(t)
    o.append(foam(t, 790, 1010, 150, 18, 3))
    if not close:
        jig = 7 * math.sin(t * 15)
        o.append(dima(300 + jig, 840, 1.3, t, "worried", look=(0.22, 0.05)))
        o.append(sweat(150, 770, t, 1.2))
        o.append(arm_to(300 + jig, 840, 1.3, hx, hy, 1))
    else:
        o.append(f'<path d="M-200,1300 Q300,1100 {hx:.0f},{hy:.0f}" fill="none" stroke="#d9ab35" stroke-width="110" stroke-linecap="round"/>'
                 f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="50" fill="#efc7a9"/>')
    o.append(sponge(hx + 20, hy - 10, 25 * math.sin(t * 15), 1.25 if not close else 1.5))
    o.append(splashes(t, hx, hy, 14, 460, 4))
    o.append(sparkles(t, [(640, 640, 44), (980, 900, 52), (700, 1220, 40), (930, 1150, 36), (620, 880, 30)], 1.0, 9.0))
    return "".join(o)


def p_hook(t, t0, t1):
    body = hook_scene(t)
    c = anim.hook_cam(t, hit=HOOK_HIT)
    z = c["zoom"] * (1 + 0.08 * prog(t, 0.3, t1 - 0.3))

    def view(zz):
        return (f'<g transform="translate({540 + c["dx"]:.1f} {760 + c["dy"]:.1f}) rotate({c["rot"]:.2f}) scale({zz:.4f}) '
                f'translate(-560 -800)">{body}</g>')
    blur = c["zoom_blur"]
    if blur > 0.004:
        inner = "".join(f'<g opacity="{1 / (i + 1):.3f}"{" data-ghost=\"1\"" if i else ""}>{view(z * (1 + blur * i / 4))}</g>' for i in range(5))
    else:
        inner = view(z)
    return inner, dict()


def p_hook_close(t, t0, t1):
    """«холодильник?»: ближе — дверца, пена, календарь с красным кругом бьётся."""
    return cam(hook_scene(t, close=True), t, t0, t1, 1.35, 1.65, fx=790, fy=650, dx=-1, punches=[(S(5) + 0.1, 0.08)]), dict()


SOCK_COLS = [RED, BLUE, GREEN]
PILES = [(230, 1235), (540, 1270), (850, 1235)]


def p_socks(t, t0, t1):
    """«Потом носки по цветам.»: Дима над кучей носков, носки летят дугой в три стопки по цветам."""
    o = [my_defs(), room_bg(t), f'<ellipse cx="540" cy="900" rx="700" ry="560" fill="url(#warm)" opacity=".9"/>']
    o.append(dima(540, 640, 1.0, t, "worried", look=(0.0, 0.25)))
    o.append('<rect x="-900" y="1000" width="2880" height="400" fill="#3a3550"/><rect x="-900" y="1000" width="2880" height="14" fill="#4d4770"/>')
    rr = random.Random(11)
    for k in range(9):                                  # куча
        o.append(sock(470 + rr.randint(-80, 140), 1110 + rr.randint(-20, 20), 0.8, rr.randint(-80, 80), [RED, BLUE, GREEN, YEL][k % 4]))
    n_fly = 12
    for k in range(n_fly):
        tk = t0 + 0.05 + k * 0.105
        pile = k % 3
        px, py = PILES[pile]
        if t >= tk + 0.3:
            m = (k // 3)
            o.append(sock(px, py - m * 26, 0.85, -90 + 6 * m, SOCK_COLS[pile]))
        elif t >= tk:
            u = (t - tk) / 0.3
            sx, sy = 540, 1100
            x = sx + (px - sx) * u
            y = sy + (py - sy) * u - 260 * math.sin(math.pi * u)
            o.append(sock(x, y, 0.85, u * 540, SOCK_COLS[pile]))
    hx, hy = 540 + 90 * math.sin(t * 13), 1080 - 30 * abs(math.cos(t * 13))
    o.append(arm_to(540, 640, 1.0, hx, hy, 1))
    fl = bump(t, S(9), 0.5)
    for (px, py), col in zip(PILES, SOCK_COLS):
        if fl > 0:
            o.append(rays(px, py - 40, 260, t, col, 0.45 * fl, 10, 160))
    return cam("".join(o), t, t0, t1, 1.0, 1.25, fx=540, fy=900, dx=1, punches=[(S(9), 0.08)]), dict()


def p_stove(t, t0, t1):
    """«Потом плита до блеска.»: Дима трёт плиту, на «блеска» — вспышка и звёзды."""
    sh = clamp(prog(t, t0, S(13) - t0))
    o = [my_defs(), kitchen_bg(t, 1.1, 540, 820), dima(540, 600, 1.0, t, "worried", look=(0.0, 0.3)),
         stove(240, 880, 600, t, sh, "d")]
    hx, hy = rub_pos(t, 430, 920, 60, 16)
    o.append(arm_to(540, 600, 1.0, hx, hy, -1) + sponge(hx, hy, 15 * math.sin(t * 16), 1.1))
    o.append(foam(t, 430, 930, 90, 10, 5))
    b = bump(t, S(13), 0.6)
    o.append(sparkles(t, [(330, 1000, 50), (760, 940, 60), (520, 1150, 46), (700, 1250, 40)], 0.6 + 1.2 * sh + 1.5 * b, 10.0))
    if b > 0:
        o.append(star(560, 1050, 300 * b, "#ffffff", 15) + f'<rect x="-900" y="-1100" width="2880" height="4200" fill="#ffffff" opacity="{0.35 * b:.2f}"/>')
    return cam("".join(o), t, t0, t1, 1.05, 1.35, fx=540, fy=920, dx=-1, punches=[(S(13), 0.1)]), dict()


def p_shiny(t, t0, t1):
    """«Квартира сияет.»: общий план — холодильник, плита, стопки носков, всё блестит; Дима руки вверх."""
    o = [my_defs(), kitchen_bg(t, 1.25, 540, 800), fridge(20, 520, 300, 840, t, 1.0, uid="e"), stove(720, 1000, 340, t, 1.0, "e")]
    o.append(dima(540, 720, 0.85, t, "smile", look=(0.0, -0.1)))
    o.append('<rect x="-900" y="1250" width="2880" height="120" fill="#1a1510"/>')
    for (px, py), col in zip([(420, 1300), (560, 1310), (680, 1300)], SOCK_COLS):
        for m in range(4):
            o.append(sock(px, py - m * 24, 0.6, -90, col))
    up = ease_out(prog(t, t0, 0.3))
    for sd in (-1, 1):
        o.append(arm_to(540, 720, 0.85, 540 + sd * 270, 760 - 200 * up + 15 * math.sin(t * 9 + sd), sd))
    o.append(sparkles(t, [(120, 600, 60), (260, 1000, 50), (840, 1080, 60), (980, 1250, 44), (560, 1260, 40), (300, 760, 36), (900, 900, 34)],
                      1.3, 9.0))
    o.append(rays(540, 760, 1000, t, YEL, 0.12, 16, 60))
    return cam("".join(o), t, t0, t1, 1.32, 1.0, fx=540, fy=860, dx=1, punches=[(S(15), 0.07)]), dict()


def p_empty(t, t0, t1):
    """«А документ всё ещё пустой.»: ночь, ноутбук, белый лист, мигает курсор; Дима смотрит."""
    o = [my_defs(), room_bg(t, 0.9), dima(250, 840, 0.75, t, "worried", look=(0.25, 0.05)),
         '<rect x="-900" y="1100" width="2880" height="1400" fill="#21170f"/>', laptop(410, 560, 540, 400, t, 0.0, True, "f")]
    return cam("".join(o), t, t0, t1, 1.0, 0.7, fx=544, fy=820, dx=-0.4, punches=[(S(20), 0.12)]), dict(flash=0.25 * bump(t, S(20), 0.5))


def p_closer(t, t0, t1):
    """«И чем ближе дедлайн,»: календарь на холодильнике летит на нас, листки срываются, часы на стене бегут."""
    o = [my_defs(), kitchen_bg(t, 1.0, 540, 760)]
    a1 = t * 1500
    o.append('<circle cx="880" cy="430" r="95" fill="#e8e2d0"/><circle cx="880" cy="430" r="95" fill="none" stroke="#2f2a24" stroke-width="10"/>'
             f'<rect x="875" y="358" width="10" height="76" rx="5" fill="{RED}" transform="rotate({a1 % 360:.0f} 880 430)"/>'
             f'<rect x="874" y="380" width="12" height="54" rx="6" fill="#2f2a24" transform="rotate({a1 / 12 % 360:.0f} 880 430)"/><circle cx="880" cy="430" r="9" fill="#2f2a24"/>')
    sc = 0.8 + 0.5 * ease_io(prog(t, t0, t1 - t0)) + 0.1 * bump(t, S(24), 0.4)
    o.append(f'<g transform="translate(460 820) scale({sc:.3f}) translate(-460 -820)">' + fridge(230, 520, 460, 900, t, 0.8, ring=0.6 + bump(t, S(24), 0.5), uid="g") + '</g>')
    for k in range(4):                                  # листки календаря срываются
        tk = t0 + 0.1 + k * 0.18
        if t >= tk:
            u = (t - tk) / 0.7
            if u < 1:
                o.append(f'<g transform="translate({500 + 380 * u + 60 * k:.0f} {560 + 500 * u * u:.0f}) rotate({u * 300 * (1 if k % 2 else -1):.0f})" opacity="{1 - u:.2f}">'
                         '<rect x="-60" y="-50" width="120" height="100" rx="6" fill="#fbf7ee"/><rect x="-60" y="-50" width="120" height="22" rx="6" fill="#ff3b3b"/></g>')
    o.append(dima(330, 1120, 0.62, t, "shock", look=(0.15, -0.2)))
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=540, fy=800, dx=0.5, punches=[(S(24), 0.1)]), dict(flash=0.35 * bump(t, S(24), 0.5))


def p_cleaner(t, t0, t1):
    """«тем чище плита.»: плита сияет всё сильнее, в стекле духовки — Дима, на «чище» — звёзды."""
    face = nf_draw.dima(540, 700, 1.0, t, "smile", phone=False, look=(0, 0), body_to=1000).replace('data-ck="dima"', "")
    sh = 0.6 + 0.4 * prog(t, t0, S(26) - t0)
    b = bump(t, S(26), 0.6) + bump(t, S(27), 0.5)
    o = [my_defs(), kitchen_bg(t, 1.2, 540, 900), rays(540, 1100, 1000, t, BLUE, 0.15 + 0.25 * b, 16, 120), dima(540, 560, 0.95, t, "smile", look=(0.0, 0.3)), stove(200, 860, 680, t, sh, "h", face)]
    hx, hy = rub_pos(t, 760, 900, 50, 18)
    o.append(arm_to(540, 560, 0.95, hx, hy, 1) + sponge(hx, hy, 20 * math.sin(t * 18), 1.0))
    o.append(sparkles(t, [(260, 980, 60), (820, 950, 70), (420, 1200, 56), (700, 1150, 60), (540, 900, 40), (330, 1300, 44)], 1.2 + 1.6 * b, 11.0))
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=540, fy=900, dx=-1, punches=[(S(26), 0.08), (S(27), 0.05)]), dict()


def p_end_yes(t, t0, t1):
    """«У уборки видно конец,»: последнее пятно исчезает, над плитой зелёная галочка."""
    sh = 0.85 + 0.15 * prog(t, t0, S(31) - t0)
    o = [my_defs(), kitchen_bg(t, 1.1, 640, 900), stove(520, 900, 480, t, sh, "i"), dima(330, 820, 0.8, t, "smile", look=(0.25, 0.1))]
    hx, hy = 330 + 215, 820 + 50 - 40 * bump(t, S(31), 0.5)
    o.append(arm_to(330, 820, 0.8, hx, hy, 1))
    o.append(f'<path d="M{hx - 10:.0f},{hy - 30:.0f} l0,-70" stroke="#efc7a9" stroke-width="30" stroke-linecap="round"/>')   # большой палец вверх
    k = pop(t, S(31) - 0.05, 0.3)
    if k > 0:
        o.append(rays(760, 580, 420, t, GREEN, 0.3 * clamp(k), 12, 140))
        o.append(f'<g data-ck="icon" data-n="ok" transform="translate(760 580) scale({k:.3f})"><circle r="120" fill="url(#greenglow)"/>'
                 f'<circle r="90" fill="{GREEN}"/><path d="M-40,2 l26,28 l54,-62" stroke="#fff" stroke-width="20" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    o.append(sparkles(t, [(500, 1000, 50), (900, 1080, 56), (700, 1250, 40)], 1.2, 9.0))
    return cam("".join(o), t, t0, t1, 1.0, 0.7, fx=605, fy=820, dx=0.4, punches=[(S(31), 0.08)]), dict()


def scroll_doc(t, x0=420, x1=900, bottom=1300, top=-900, speed=220.0):
    o = [f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="{bottom - top}" fill="#f3f2ee"/>']
    off = (t * speed) % 60
    for k in range(int((bottom - top) / 60) + 2):
        y = bottom - 40 - k * 60 - off
        if top < y < bottom - 20:
            o.append(f'<rect x="{x0 + 40}" y="{y:.0f}" width="{(x1 - x0 - 80) * (0.5 + 0.45 * ((k * 31) % 10) / 10):.0f}" height="12" rx="6" fill="#d4d6de"/>')
    return "".join(o)


def fog(t, y0=-200, y1=700, n=7):
    o = [f'<rect x="-900" y="{y0 - 1200}" width="2880" height="{y1 - y0 + 1200}" fill="url(#fog)"/>']
    for k in range(n):
        x = (k * 230 + t * (40 + 15 * k)) % 1500 - 200
        y = y0 + 150 + (k * 97) % (y1 - y0 - 200)
        o.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{260 + 40 * k % 120}" ry="{90 + 20 * math.sin(t + k):.0f}" fill="#3a3e5c" opacity=".55"/>')
    return "".join(o)


def p_no_end(t, t0, t1):
    """«а у задачи нет.»: документ свитком уходит в туман без конца, Дима маленький внизу."""
    o = [my_defs(), room_bg(t, 0.4), scroll_doc(t), fog(t, -300, 760 + 120 * bump(t, S(35), 0.6)),
         dima(230, 1080, 0.62, t, "worried", look=(0.2, -0.25)),
         '<rect x="-900" y="1300" width="2880" height="1400" fill="#21170f"/>']
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=450, fy=820, dx=-0.4, punches=[(S(35), 0.08)]), dict()


def p_decide(t, t0, t1):
    """«Тогда Дима сделал»: Дима крупно, поднимает ножницы, щёлкает."""
    up = ease_out(prog(t, t0, 0.35))
    o = [my_defs(), room_bg(t, 0.5), rays(540, 700, 1100, t, ORANGE, 0.16, 16, 70), dima(470, 790, 1.2, t, "smile", look=(0.2, -0.1))]
    hx, hy = 830, 980 - 280 * up
    o.append(arm_to(470, 790, 1.2, hx, hy, 1) + scissors(hx + 20, hy - 20, 1.0, -60, 0.5 + 0.5 * math.sin(t * 14)))
    o.append(star(hx + 120, hy - 230, 50 * bump(t, S(38), 0.5), "#ffffff"))
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=560, fy=820, dx=1, punches=[(S(38), 0.07)]), dict()


def p_cut(t, t0, t1):
    """«задачу как плиту.»: ножницы режут свиток, верх улетает в туман, остаётся одна страница — блестит, как плита."""
    tc = S(41) - 0.12
    cutx = 380 + 600 * clamp(prog(t, t0, tc - t0))
    up = ease_out(prog(t, tc, 0.5))
    o = [my_defs(), room_bg(t, 0.4)]
    o.append(f'<g transform="translate(0 {-700 * up:.0f})" opacity="{1 - 0.8 * up:.2f}"><clipPath id="cuttop"><rect x="-900" y="-1100" width="2880" height="1960"/></clipPath>'
             f'<g clip-path="url(#cuttop)">{scroll_doc(t, speed=0)}</g></g>')
    o.append(f'<clipPath id="cutbot"><rect x="-900" y="860" width="2880" height="600"/></clipPath><g clip-path="url(#cutbot)">{scroll_doc(t, speed=0)}</g>')
    if up > 0:
        o.append(f'<rect x="402" y="842" width="516" height="476" rx="10" fill="none" stroke="{GREEN}" stroke-width="12" opacity="{up:.2f}"/>')
        o.append(sparkles(t, [(440, 880, 50), (880, 1100, 56), (620, 1260, 40)], 1.2 * up, 10.0))
    o.append(f'<path d="M380,860 L{cutx:.0f},860" stroke="{ORANGE}" stroke-width="8" stroke-dasharray="20 14"/>')
    o.append(fog(t, -500, 500))
    if t < tc + 0.25:
        o.append(scissors(cutx, 860, 0.8, 0, 0.5 + 0.5 * math.sin(t * 30)))
    o.append(dima(300, 1110, 0.58, t, "smile", look=(0.25, -0.1)))
    o.append('<rect x="-900" y="1318" width="2880" height="1400" fill="#21170f"/>')
    return cam("".join(o), t, t0, t1, 1.15, 0.85, fx=560, fy=900, dx=-1, punches=[(tc, 0.1)]), dict()


def p_one_page(t, t0, t1):
    """«Одна страница.»: страница крупно, зелёная рамка; Дима рядом."""
    a = pop(t, t0, 0.3)
    o = [my_defs(), room_bg(t, 0.6), rays(540, 760, 1000, t, GREEN, 0.14, 14, 80),
         f'<g transform="translate(500 780) scale({0.6 + 0.4 * a:.3f}) translate(-500 -780)">' + page(270, 420, 460, 640, t, 0.0, clamp(prog(t, S(43), 0.3))) + '</g>',
         dima(760, 1120, 0.6, t, "smile", look=(-0.25, -0.2))]
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=540, fy=800, dx=1, punches=[(S(43), 0.08)]), dict()


def p_set_timer(t, t0, t1):
    """«Таймер на двадцать минут.»: рука Димы заводит кухонный таймер, на «двадцать» — 20:00."""
    turn = ease_out(prog(t, t0, S(46) - t0))
    val = f"{int(20 * turn):02d}:00"
    o = [my_defs(), kitchen_bg(t, 1.1, 540, 800), rays(540, 780, 1000, t, ORANGE, 0.14 + 0.2 * bump(t, S(46), 0.5), 14, 90),
         '<rect x="-900" y="1160" width="2880" height="200" fill="#30281f"/>',
         ktimer(520, 800, 250, t, val, rot=-turn * 120, name="timer:set")]
    hx, hy = 830 + 30 * math.cos(turn * 3), 620 + 40 * math.sin(turn * 3)
    o.append(f'<path d="M1400,300 Q1050,420 {hx:.0f},{hy:.0f}" fill="none" stroke="#d9ab35" stroke-width="100" stroke-linecap="round"/>'
             f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="48" fill="#efc7a9"/>')
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=560, fy=800, dx=-1, punches=[(S(46), 0.1)]), dict()


def laptop_back(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#3a3d4a" stroke="#565a6a" stroke-width="5"/>'
            f'<circle cx="{x + w / 2:.0f}" cy="{y + h / 2:.0f}" r="44" fill="#14141b" stroke="#4a5b9a" stroke-width="5"/>'
            f'<path d="M{x + w / 2 - 34:.0f},{y + h / 2 - 22:.0f} l8,-34 l20,22 Z M{x + w / 2 + 34:.0f},{y + h / 2 - 22:.0f} l-8,-34 l-20,22 Z" fill="#14141b"/>')


def p_type(t, t0, t1):
    """«И всё.»: Дима сел за ноутбук и печатает, таймер тикает рядом."""
    o = [my_defs(), room_bg(t, 0.8), dima(470, 700, 0.9, t, "smile", look=(0.0, 0.3)), laptop_back(270, 920, 400, 280)]
    for sd in (-1, 1):                                  # руки стучат по клавишам
        bob = 22 * max(0.0, math.sin(t * 22 + (sd > 0) * 1.6))
        o.append(f'<circle cx="{470 + sd * 140}" cy="{1215 - bob:.0f}" r="38" fill="#efc7a9"/>')
    o.append('<rect x="-900" y="1230" width="2880" height="1400" fill="#21170f"/>')
    left = 1200 - (t - t0) * 2
    o.append(ktimer(800, 1100, 100, t, f"{int(left // 60):02d}:{int(left % 60):02d}", rot=-120 + (t - t0) * 6, name="timer:small"))
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=540, fy=900, dx=0.5, punches=[(S(49), 0.08)]), dict()


def p_ring(t, t0, t1):
    """«Через двадцать минут»: таймер бежит 20:00 → 00:00, звенит."""
    u = clamp(prog(t, t0, S(52) + 0.1 - t0))
    left = 1200 * (1 - u)
    ring = clamp(prog(t, S(52) + 0.1, 0.1))
    o = [my_defs(), room_bg(t, 0.6), rays(540, 780, 1000, t, GREEN if ring else ORANGE, 0.15 + 0.2 * ring, 14, 200 * (1 - u) + 60),
         ktimer(540, 790, 260, t, f"{int(left // 60):02d}:{int(left % 60):02d}", rot=-120 * (1 - u), ring=ring, name="timer:run"),
         dima(330, 1150, 0.55, t, "shock" if ring else "smile", look=(0.25, -0.2))]
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=540, fy=820, dx=-1, punches=[(S(52) + 0.1, 0.1)]), dict()


def p_page_done(t, t0, t1):
    """«страница была.»: строки заполняют документ, страница вылетает из экрана."""
    ln = clamp(0.4 + 0.6 * prog(t, t0, S(54) - t0))
    o = [my_defs(), room_bg(t, 0.9), dima(250, 840, 0.75, t, "smile", look=(0.25, 0.05)), '<rect x="-900" y="1100" width="2880" height="1400" fill="#21170f"/>',
         laptop(410, 560, 540, 400, t, ln, True, "q")]
    k = pop(t, S(54) - 0.05, 0.35)
    if k > 0:
        o.append(rays(700, 600, 700, t, GREEN, 0.25 * clamp(k), 12, 150))
        o.append(f'<g transform="translate(680 560) scale({0.4 + 0.6 * k:.3f}) rotate({-8 * k:.1f}) translate(-680 -560)">' + page(540, 330, 280, 380, t, 1.0, 1.0) + '</g>')
    return cam("".join(o), t, t0, t1, 1.0, 0.7, fx=544, fy=820, dx=0.4, punches=[(S(54), 0.1)]), dict()


COUNT_T = [0.0, S(55) + 0.05, S(57), S(58)]


def p_pages(t, t0, t1):
    """«А потом ещё три.»: страницы вылетают одна за другой в стопку, счётчик 1→4."""
    o = [my_defs(), room_bg(t, 0.9), laptop(560, 800, 360, 260, t, 0.3 + 0.6 * ((t * 1.5) % 1), True, "r", 0.8),
         dima(280, 980, 0.7, t, "smile", look=(0.2, -0.2))]
    n = sum(1 for c in COUNT_T if t >= c)
    for k in range(n):                                  # стопка
        tk = COUNT_T[k] if k else t0 - 1
        u = clamp((t - tk) / 0.3)
        sx, sy = 740, 900
        px, py = 560, 760 - k * 16
        x = sx + (px - sx) * u
        y = sy + (py - sy) * u - 220 * math.sin(math.pi * u)
        o.append(f'<g transform="translate({x - 120:.0f} {y - 160:.0f}) rotate({(1 - u) * 200 + (k - 1.5) * 3:.0f} 120 160)">' + page(0, 0, 240, 320, t, 1.0) + '</g>')
    hit = max(bump(t, c, 0.35) for c in COUNT_T)
    o.append(f'<g data-ck="label" data-n="count" transform="translate(540 420) scale({1 + 0.3 * hit:.3f})">'
             f'<circle r="120" fill="url(#greenglow)"/>' + txt(0, 60, str(n), 170, GREEN, 900) + '</g>')
    return cam("".join(o), t, t0, t1, 1.0, 0.7, fx=560, fy=760, dx=-0.4, punches=[(c, 0.06) for c in COUNT_T[1:]]), dict()


def p_kot(t, t0, t1):
    """«Напиши «КОТ»»: телефон в руке Димы, комментарии, «КОТ» печатается."""
    o = my_defs() + room_bg(t, 0.5) + phone_frame(220, 320, 640, 960, "Комментарии", "")
    scroll = (t * 160) % 140
    o += '<clipPath id="cm"><rect x="226" y="440" width="628" height="620"/></clipPath><g clip-path="url(#cm)">'
    for k in range(-1, 6):
        y = 490 + k * 140 - scroll
        kk = k + int(t * 160 // 140)
        o += (f'<circle cx="290" cy="{y:.0f}" r="34" fill="#4a4f66"/><rect x="350" y="{y - 26:.0f}" width="{330 - (kk * 47) % 160}" height="20" rx="8" fill="#4a4f66"/>'
              f'<rect x="350" y="{y + 8:.0f}" width="{420 - (kk * 71) % 200}" height="18" rx="8" fill="#3d4156"/>')
    o += '</g><rect x="245" y="1090" width="590" height="130" rx="65" fill="#2f3240" stroke="#4a4e60" stroke-width="4"/>'
    ts = S(60) - 0.12
    nshow = sum(1 for k in range(3) if t >= ts + k * 0.09)
    if nshow:
        sc = 1 + 0.18 * bump(t, ts + 0.18, 0.35)
        o += f'<g data-ck="label" data-n="kot" transform="translate(290 1190) scale({sc:.3f}) translate(-290 -1190)">{txt(290, 1190, "КОТ"[:nshow], 96, ORANGE, 900, "start")}</g>'
    elif int(t * 2.5) % 2 == 0:
        o += '<rect x="292" y="1120" width="6" height="70" fill="#ffffff"/>'
    o += '<circle cx="770" cy="1155" r="44" fill="#3d5fe0"/><path d="M752,1155 l36,0 m-14,-14 l14,14 l-14,14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>'
    o += '<path d="M1300,1500 Q1000,1300 880,1250" fill="none" stroke="#d9ab35" stroke-width="110" stroke-linecap="round"/><circle cx="860" cy="1240" r="56" fill="#efc7a9"/>'
    return cam(o, t, t0, t1, 0.9, 1.2, fx=540, fy=860, dx=1, punches=[(S(60), 0.07)]), dict()


def p_today(t, t0, t1):
    """«чтобы сегодня сделать первую»: Дима за ноутбуком, кот рядом на столе, на экране пошли первые строки."""
    ln = 0.05 + 0.5 * prog(t, t0, t1 - t0)
    o = [my_defs(), room_bg(t, 0.7 + 0.3 * math.sin(t * 6)), rays(680, 760, 1100, t, GREEN, 0.16 + 0.12 * bump(t, S(62), 0.5), 16, 110), dima(250, 840, 0.75, t, "smile", look=(0.25, 0.05)),
         '<rect x="-900" y="1100" width="2880" height="1400" fill="#21170f"/>', laptop(410, 560, 540, 400, t, ln, True, "t")]
    ca = pop(t, S(62) - 0.1, 0.35)
    jump = 260 * (1 - clamp(ca)) + 30 * abs(math.sin(t * 8)) * clamp(ca)
    o.append(f'<g transform="translate({-200 * (1 - clamp(ca)):.0f} {jump:.0f})" opacity="{clamp(ca * 2):.2f}">' + cat(820, 1160, 0.55, t, look=-1) + '</g>')
    for sd in (-1, 1):                                  # Дима стучит по клавишам
        o.append(f'<circle cx="{330 + sd * 60}" cy="{1080 - 16 * max(0.0, math.sin(t * 22 + (sd > 0) * 1.6)):.0f}" r="26" fill="#efc7a9"/>')
    return cam("".join(o), t, t0, t1, 1.0, 0.7, fx=544, fy=820, dx=-0.4, punches=[(S(62), 0.07)]), dict()


def p_first(t, t0, t1):
    """«страницу своего дела.»: первая страница крупно пишется, штамп «НАЧАЛО», кот смотрит."""
    ln = 0.15 + 0.5 * prog(t, t0, t1 - t0)
    o = [my_defs(), room_bg(t, 0.6), rays(500, 760, 1000, t, GREEN, 0.14 + 0.2 * bump(t, S(65), 0.5), 14, 90),
         page(250, 380, 500, 700, t, ln, clamp(prog(t, S(65), 0.3)), GREEN, -3), cat(780, 1170, 0.6, t, look=-1)]
    if t >= S(67):
        o.append(stamp(500, 560, "НАЧАЛО", t, S(67), col=GREEN, rot=-8, size=80))
    return cam("".join(o), t, t0, t1, 1.0, 1.25, fx=540, fy=820, dx=1, punches=[(S(65), 0.06), (S(67), 0.08)]), dict()


def p_fridge_q(t, t0, t1):
    """«А холодильник?»: Дима оборачивается — холодильник одиноко сияет в тёмной кухне."""
    o = [my_defs(), kitchen_bg(t, 0.7, 760, 900), fridge(560, 520, 380, 840, t, 1.0, cal=True, uid="v"),
         sparkles(t, [(600, 600, 50), (900, 820, 60), (700, 1200, 44)], 1.2 + 1.5 * bump(t, S(69) + 0.2, 0.5), 9.0),
         dima(330, 860, 0.8, t, "shock", look=(0.3, -0.05))]
    return cam("".join(o), t, t0, t1, 1.0, 0.7, fx=575, fy=860, dx=-0.4, punches=[(S(69) + 0.2, 0.08)]), dict()


def p_wait(t, t0, t1):
    """«Подождёт.»: Дима захлопывает дверцу, холодильник одиноко блестит, свет гаснет вокруг."""
    door = 0.7 * (1 - ease_out(prog(t, t0, S(70) + 0.15 - t0)))
    dim_ = 1 - 0.55 * prog(t, S(70) + 0.2, 0.6)
    o = [my_defs(), kitchen_bg(t, 0.4 + 0.6 * dim_, 760, 900), fridge(540, 520, 440, 840, t, 1.0, cal=True, door=door, uid="w")]
    if door > 0.02:
        hx = 980 + 40 * door
        o.append(f'<path d="M-200,1250 Q500,1000 {hx - 30:.0f},1000" fill="none" stroke="#d9ab35" stroke-width="90" stroke-linecap="round"/><circle cx="{hx - 30:.0f}" cy="1000" r="44" fill="#efc7a9"/>')
    o.append(f'<rect x="-900" y="-1100" width="2880" height="4200" fill="#000" opacity="{0.35 * (1 - dim_):.2f}"/>')
    o.append(sparkles(t, [(600, 600, 56), (940, 820, 66), (700, 1200, 48), (880, 1300, 36)], 1.0 + 1.5 * bump(t, S(70) + 0.2, 0.6), 8.0))
    return cam("".join(o), t, t0, t1, 1.0, 1.3, fx=760, fy=900, dx=1, punches=[(S(70) + 0.15, 0.1)]), dict()


def _plan():
    c = [0.0, S(5) - 0.06, S(6) - 0.06, S(10) - 0.06, S(14) - 0.06, S(16) - 0.06, S(21) - 0.06, S(25) - 0.06, S(28) - 0.06,
         S(32) - 0.06, S(36) - 0.06, S(39) - 0.06, S(42) - 0.06, S(44) - 0.06, S(48) - 0.06, S(50) - 0.06, S(53) - 0.06,
         S(55) - 0.06, S(59) - 0.06, S(61) - 0.06, S(65) - 0.06, S(68) - 0.06, S(70) - 0.06, DURATION]
    fns = [p_hook, p_hook_close, p_socks, p_stove, p_shiny, p_empty, p_closer, p_cleaner, p_end_yes, p_no_end, p_decide, p_cut,
           p_one_page, p_set_timer, p_type, p_ring, p_page_done, p_pages, p_kot, p_today, p_first, p_fridge_q, p_wait]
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
           '<rect width="1080" height="1920" fill="url(#vign)" opacity=".7"/>', anchor(t), header(t)]
    for ch in SUBS:
        if ch["t0"] <= t < ch["t1"]:
            out.append(subtitle(t, ch))
            break
    return svg("".join(out))


# ---------------------------------------------------------------- звуки владельца: пик — на событие
def _sounds():
    c = dict(zip(["close", "socks", "stove", "shiny", "empty", "closer", "cleaner", "endyes", "noend", "decide", "cut", "one", "timer",
                  "type", "ring", "pdone", "pages", "kot", "today", "first", "fq", "wait"], CUTS))
    s = [("swoosh_deep", 0.10, "влёт камеры к Диме и холодильнику на 0 с"), ("riser", S(5) + 0.15, "интрига с 0 с: пик на «холодильник?»"),
         ("fast_whoosh", 0.40, "губка носится кругами, брызги"), ("fast_glitch", HOOK_HIT, "«завтра» — удар камерой, красный круг на календаре"),
         ("typing", 0.95, "скрип губки по дверце"),
         ("swoosh", c["close"], "склейка ближе: дверца и календарь"), ("shock", S(5) + 0.1, "«холодильник?» — круг на календаре бьётся"),
         ("swoosh", c["socks"], "склейка: куча носков"), ("typing", c["socks"] + 0.25, "носки летят в стопки один за другим"),
         ("level_up", S(9), "«цветам» — три стопки вспыхивают"),
         ("fast_whoosh", c["stove"], "склейка: Дима трёт плиту"), ("keyboard_soft", c["stove"] + 0.5, "губка шоркает по плите"),
         ("fast_glitch", S(13), "«блеска» — вспышка и звезда"),
         ("swoosh_deep", c["shiny"], "общий план: всё сияет"), ("level_up", S(15), "«сияет» — руки вверх, искры"),
         ("swoosh", c["empty"], "склейка на ноутбук"), ("oof", S(20), "«пустой» — мигает курсор на белом листе"),
         ("fast_whoosh", c["closer"], "календарь летит на нас"), ("typing", c["closer"] + 0.2, "листки календаря срываются"),
         ("shock", S(24), "«дедлайн» — красный круг, часы бегут"),
         ("swoosh", c["cleaner"], "склейка: плита ярче"), ("level_up", S(26), "«чище» — звёзды"), ("fast_glitch", S(27) + 0.05, "«плита» — блеск"),
         ("swoosh_deep", c["endyes"], "склейка: последнее пятно"), ("level_up", S(31) - 0.03, "«конец» — зелёная галочка"),
         ("swoosh", c["noend"], "склейка: свиток в тумане"), ("oof", S(35), "«нет» — туман сгущается"),
         ("fast_whoosh", c["decide"], "Дима поднимает ножницы"), ("fast_glitch", S(38), "«сделал» — щёлк ножниц"),
         ("swoosh", c["cut"], "ножницы режут свиток"), ("fast_whoosh", S(41) - 0.12, "верх свитка улетает в туман"), ("level_up", S(41) + 0.1, "«плиту» — страница блестит"),
         ("swoosh_deep", c["one"], "«Одна страница» — страница входит"), ("shock", S(43), "«страница» — зелёная рамка"),
         ("swoosh", c["timer"], "склейка на таймер"), ("keyboard_soft", c["timer"] + 0.3, "рука крутит таймер"), ("fast_glitch", S(46), "«двадцать» — 20:00"),
         ("fast_whoosh", c["type"], "Дима садится за ноутбук"), ("keyboard_soft", c["type"] + 0.15, "стучит по клавишам"),
         ("swoosh", c["ring"], "таймер бежит"), ("shock", S(52) + 0.1, "00:00 — звенит"),
         ("swoosh_deep", c["pdone"], "склейка на экран"), ("level_up", S(54), "«была» — страница вылетает"),
         ("fast_whoosh", COUNT_T[1], "вторая страница летит в стопку"), ("fast_whoosh", COUNT_T[2], "третья страница"),
         ("level_up", COUNT_T[3], "«три» — четвёртая, счётчик 4"),
         ("swoosh", c["kot"], "склейка на комментарии"), ("typing", S(60) - 0.12, "«КОТ» печатается"),
         ("swoosh_deep", c["today"], "кот садится рядом"), ("keyboard_soft", S(63), "первые строки на экране"),
         ("swoosh", c["first"], "первая страница крупно"), ("fast_glitch", S(67) + 0.05, "штамп «НАЧАЛО»"),
         ("fast_whoosh", c["fq"], "Дима оборачивается на холодильник"), ("shock", S(69) + 0.2, "«холодильник?» — сияет"),
         ("swoosh_deep", c["wait"], "рука закрывает дверцу"), ("oof", S(70) + 0.15, "«Подождёт» — дверца хлопнула"),
         ("level_up", S(70) + 0.45, "холодильник одиноко блестит")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
