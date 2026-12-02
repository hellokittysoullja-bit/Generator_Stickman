"""Рилс 141 «Никита. Часть 1» — формат SAVAGE (videos/savage_01: тёмно-синяя ночь, интерфейсы телефона, «ПРОДОЛЖЕНИЕ
СЛЕДУЕТ…»), канал «Напарник» (призыв «КОТ»). Сценарий — brief.md, дословно. frame(t) → SVG 1080×1920.

Уроки SAVAGE 1 (владелец 02.12): нет пустого чёрного — картинка 0…1358 px, субтитры сразу под ней (центр 1445, а не
1600); Никита (videos/nikita_common/hero.py) ≥ 45 % высоты кадра в каждом плане — интерфейс телефона стоит рядом с ним
крупной панелью справа, а не вместо него; основной текст на экранах ≥ 47 px сцены (≥ 40 px на экране при наезде 0,86);
неподвижного нет нигде, финал тоже живой.

Тайминг — пословно из voice/words_fixed.json (build_voice.py: реплики трёх голосов озвучены по одной). Планы 0,7–2 с,
склейка за 0,06 с до слова. Хук — anim.hook_cam (правила 28–29), якорь «9 БУДИЛЬНИКОВ / ОПЯТЬ ОПОЗДАЛ» кеглем 110 с
кадра 0 до конца первой фразы, на чистой стене над головой Никиты. Слои размечены data-ck для nf_check_layout.py.
"""
import json
import math
import os
import random
import sys

import nf_draw
from nf_draw import GREEN, ORANGE, RED, cat, clamp, ease_io, ease_out, pop, prog, red_flash, subtitle, svg, txt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import anim  # noqa: E402  (влёт хука по правилам 28–29)
import hero  # noqa: E402
from hero import nikita  # noqa: E402

WD = json.load(open(os.path.join(HERE, "voice", "words_fixed.json")))
nf_draw.SUB_CENTER = 1445            # субтитры вплотную под картинкой (в SAVAGE 1 — 1600, пустая полоса)


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


DURATION = round(E(82) + 2.6, 2)
PIC_H = 1358
YEL = "#ffd24a"
SKY = "#9cc0ff"

CHUNKS = [((0, 1), {1: ORANGE}), ((2, 5), {5: RED}), ((6, 8), {}), ((9, 10), {10: ORANGE}), ((11, 12), {11: RED}),
          ((13, 13), {}), ((14, 15), {14: RED}), ((16, 16), {}), ((17, 19), {19: RED}), ((20, 22), {20: RED}),
          ((23, 25), {25: ORANGE}), ((26, 29), {}), ((30, 32), {32: ORANGE}), ((33, 35), {35: SKY}), ((36, 39), {}),
          ((40, 41), {41: ORANGE}), ((42, 44), {}), ((45, 47), {47: GREEN}), ((48, 50), {50: GREEN}), ((51, 52), {51: RED, 52: RED}),
          ((53, 54), {54: ORANGE}), ((55, 58), {58: GREEN}), ((59, 63), {63: ORANGE}), ((64, 66), {}), ((67, 70), {70: ORANGE}),
          ((71, 72), {72: ORANGE}), ((73, 77), {77: GREEN}), ((78, 79), {}), ((80, 82), {82: ORANGE})]


def _word(i):
    return WD[i]["word"].strip().rstrip(".,:!…")


def _chunks():
    out = []
    for (a, b), key in CHUNKS:
        words = [(_word(i), S(i)) for i in range(a, b + 1)]
        out.append(dict(t0=0.0 if a == 0 else S(a) - 0.05, words=words, key={i - a: c for i, c in key.items()}, end=E(b)))
    for k, c in enumerate(out):
        nxt = out[k + 1]["t0"] if k + 1 < len(out) else DURATION
        c["t1"] = min(nxt, c["end"] + 0.6, E(82) + 0.06)
    return out


SUBS = _chunks()
HOOK_HIT = round(S(1) + 0.1, 3)          # «будИльников» — второй удар камерой


def bump(t, t0, dur=0.35):
    if t < t0 or t > t0 + dur:
        return 0.0
    x = min(1.0, (t - t0) / dur)
    return math.sin(math.pi * x) * (1 - x) ** 0.5


def talk(t, spk):
    """Рот героя открывается по слогам, пока звучит его реплика."""
    for w in WD:
        if w["speaker"] == spk and w["start"] - 0.03 <= t <= w["end"]:
            return 0.35 + 0.65 * abs(math.sin(t * 19 + w["start"] * 7))
    return 0.0


# ---------------------------------------------------------------- камера: точка сцены (fx, fy) — в точку экрана (540, sy)
ZOOM_MIN, DRIFT = 0.30, 110.0


def cam(content, t, t0, t1, z0=1.0, z1=1.2, fx=540, fy=700, dx=1.0, punches=(), sy=700, zmin=ZOOM_MIN):
    dz = z1 - z0
    z1 = z0 + max(zmin, abs(dz)) * (1 if dz >= 0 else -1)
    u = clamp((t - t0) / max(0.01, t1 - t0))
    z = z0 + (z1 - z0) * (0.3 * ease_io(u) + 0.7 * u)
    for pt, amp in punches:
        z *= 1 + amp * bump(t, pt, 0.4)
    z *= 1 + 0.07 * (1 - ease_out(prog(t, t0, 0.22)))
    x = DRIFT * max(-1.0, min(1.0, dx)) * (u - 0.5)
    sx = 8 * math.sin(t * 3.1) + 4 * math.sin(t * 7.9)
    sy_ = 6 * math.cos(t * 2.7) + 3 * math.sin(t * 8.3)
    rot = 0.8 * math.sin(t * 2.1)
    return (f'<g transform="translate({540 + x + sx:.1f} {sy + sy_:.1f}) rotate({rot:.2f}) scale({z:.4f}) translate({-fx:.1f} {-fy:.1f})">'
            f'{content}</g>')


def my_defs():
    return ('<defs>' + hero.defs() +
            '<linearGradient id="bwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#152454"/><stop offset=".5" stop-color="#1f3168"/><stop offset="1" stop-color="#0e173a"/></linearGradient>'
            '<linearGradient id="mwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#16285a"/><stop offset=".5" stop-color="#1f3570"/><stop offset="1" stop-color="#0e1a3c"/></linearGradient>'
            '<linearGradient id="hwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#1a2752"/><stop offset=".5" stop-color="#24376e"/><stop offset="1" stop-color="#101a40"/></linearGradient>'
            '<linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a5aa8"/><stop offset="1" stop-color="#e3a07a"/></linearGradient>'
            '<linearGradient id="nightsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1534"/><stop offset="1" stop-color="#25336e"/></linearGradient>'
            '<radialGradient id="scr"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".5"/><stop offset="1" stop-color="#9cc0ff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="rglow"><stop offset="0" stop-color="#ff3b3b" stop-opacity=".55"/><stop offset="1" stop-color="#ff3b3b" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="gglow"><stop offset="0" stop-color="#3ddc84" stop-opacity=".5"/><stop offset="1" stop-color="#3ddc84" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="oglow"><stop offset="0" stop-color="#ff8a1f" stop-opacity=".55"/><stop offset="1" stop-color="#ff8a1f" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="lampg"><stop offset="0" stop-color="#ffd890" stop-opacity=".45"/><stop offset="1" stop-color="#ffd890" stop-opacity="0"/></radialGradient>'
            '<filter id="blurw" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="17"/></filter>'
            '<pattern id="wp" patternUnits="userSpaceOnUse" width="90" height="90"><rect width="45" height="90" fill="#ffffff" opacity=".14"/>'
            '<circle cx="67" cy="22" r="7" fill="#ffffff" opacity=".09"/><circle cx="67" cy="67" r="7" fill="#ffffff" opacity=".09"/></pattern>'
            '<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1530"/><stop offset="1" stop-color="#060914"/></linearGradient>'
            '</defs>')


def star(x, y, r, col="#ffffff", rot=0.0):
    if r < 1:
        return ""
    return (f'<path transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f})" d="M0,{-r:.0f} Q0,0 {r:.0f},0 Q0,0 0,{r:.0f} Q0,0 {-r:.0f},0 Q0,0 0,{-r:.0f} Z" '
            f'fill="{col}"/>')


def dust(t, n=26, seed=3, col="#cfe0ff", a=0.7):
    n = int(n * 1.6)
    """Пылинки в свете: всплывают и мерцают — живой фон в каждом плане."""
    r = random.Random(seed)
    o = []
    for k in range(n):
        x0, y0, sp = r.uniform(-200, 1280), r.uniform(0, 1500), r.uniform(140, 300)
        y = (y0 - t * sp) % 1500 - 100
        x = x0 + 30 * math.sin(t * 0.9 + k)
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice([7, 10, 14]) }" fill="{col}" opacity="{a * (0.4 + 0.6 * abs(math.sin(t * 2 + k))):.2f}"/>')
    return "".join(o)


def sweat(x, y, t, s=1.0):
    o = []
    for k in range(3):
        ph = (t * 1.6 + k * 0.33) % 1.0
        o.append(f'<path transform="translate({x + k * 26 * s:.0f} {y + ph * 120 * s:.0f}) scale({s:.2f})" d="M0,-22 Q14,0 0,12 Q-14,0 0,-22 Z" '
                 f'fill="#9fd4ff" opacity="{0.9 * (1 - ph):.2f}"/>')
    return "".join(o)


def speed_lines(t, x0, x1, y0, y1, n=9, col="#cfe0ff", a=0.35, seed=1, vert=False):
    r = random.Random(seed)
    o = []
    for k in range(n):
        y = r.uniform(y0, y1)
        ln = r.uniform(120, 300)
        x = x0 + ((r.uniform(0, 1) + t * 2.6) % 1.0) * (x1 - x0)
        if vert:
            o.append(f'<rect x="{y:.0f}" y="{x:.0f}" width="6" height="{ln:.0f}" rx="3" fill="{col}" opacity="{a:.2f}"/>')
        else:
            o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{ln:.0f}" height="6" rx="3" fill="{col}" opacity="{a:.2f}"/>')
    return "".join(o)


# ---------------------------------------------------------------- места
_PAR = {"u": 0.0, "dir": 1}


def bedroom(t, morning=False, glow=0.0):
    """Спальня; фон плывёт параллаксом за план (камера идёт вдоль стены быстрее, чем по Никите)."""
    px = 420 * (_PAR["u"] - 0.5) * _PAR["dir"]
    return f'<g transform="translate({px:.1f} {0.25 * px:.1f})">' + _bedroom(t, morning, glow) + '</g>'


def _bedroom(t, morning=False, glow=0.0):
    o = [f'<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#{"mwall" if morning else "bwall"})"/>', '<rect x="-1500" y="-1500" width="4080" height="4400" fill="url(#wp)"/>']
    # окно слева сверху: утро — рассвет, ночь — луна и город
    o.append(f'<rect x="40" y="110" width="330" height="440" fill="url(#{"dawn" if morning else "nightsky"})"/>')
    if not morning:
        o.append('<circle cx="270" cy="200" r="44" fill="#e9edf7" opacity=".9"/><circle cx="254" cy="190" r="44" fill="#25336e" opacity=".45"/>')
    rr = random.Random(7)
    for k in range(8):
        x, top = 45 + k * 41, rr.randint(330, 470)
        o.append(f'<rect x="{x}" y="{top}" width="38" height="{550 - top}" fill="#0a1128"/>')
        for j in range(4):
            if rr.random() < 0.5 and not morning:
                a = 0.5 + 0.4 * math.sin(t * (1 + rr.random() * 2) + j + k)
                o.append(f'<rect x="{x + 12}" y="{top + 16 + j * 30}" width="10" height="13" fill="#ffd27a" opacity="{a:.2f}"/>')
    o.append('<rect x="40" y="110" width="330" height="440" fill="none" stroke="#070c1c" stroke-width="18"/>'
             '<rect x="200" y="110" width="10" height="440" fill="#070c1c"/>')
    if morning:
        o.append('<path d="M370,120 L760,1300 L-300,1300 Z" fill="#ffc89a" opacity=".06"/>')
    # постер и полка справа
    o.append('<rect x="760" y="200" width="230" height="300" rx="8" fill="#22305e" stroke="#0a1128" stroke-width="10"/>'
             '<circle cx="875" cy="320" r="70" fill="#2f427d"/><path d="M800,460 L875,360 L950,460 Z" fill="#33498a"/>')
    # изголовье кровати
    o.append('<rect x="-200" y="760" width="1480" height="700" rx="40" fill="#1a2446"/><rect x="-200" y="760" width="1480" height="26" fill="#2a3768"/>')
    if glow > 0:
        o.append(f'<circle cx="560" cy="900" r="620" fill="url(#scr)" opacity="{glow:.2f}"/>')
    return "".join(o)


def blanket(t, y=1110, lift=0.0, col="#2c3f7a"):
    """Одеяло поперёк кадра; lift — подброшено (прыжок из кровати)."""
    w = 12 * math.sin(t * 2.0)
    yy = y - 260 * lift
    return (f'<path d="M-300,{yy + 40 + w:.0f} Q200,{yy - 30:.0f} 540,{yy + 10 - w:.0f} Q900,{yy + 50:.0f} 1380,{yy - 10 + w:.0f} L1380,1700 L-300,1700 Z" '
            f'fill="{col}" transform="rotate({-10 * lift:.1f} 540 {yy:.0f})"/>'
            f'<path d="M-100,{yy + 120:.0f} Q300,{yy + 70 + w:.0f} 600,{yy + 140:.0f} M500,{yy + 230:.0f} Q800,{yy + 170 - w:.0f} 1200,{yy + 220:.0f}" '
            f'stroke="#3b52a0" stroke-width="10" fill="none" stroke-linecap="round" transform="rotate({-10 * lift:.1f} 540 {yy:.0f})"/>')


def hallway(t, door=0.0, scroll=0.0):
    """Прихожая: дверь справа (door 0…1 — открыта), тумба слева, лампа качается."""
    o = ['<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#hwall)"/>', '<rect x="-1500" y="-1500" width="4080" height="4400" fill="url(#wp)"/>',
         '<rect x="-1500" y="1250" width="4080" height="900" fill="#0a1024"/><rect x="-1500" y="1246" width="4080" height="8" fill="#26346a"/>']
    sw = math.sin(t * 2.4) * 40
    o.append(f'<path d="M540,-200 L{540 + sw:.0f},120" stroke="#070c1c" stroke-width="6"/><circle cx="{540 + sw:.0f}" cy="140" r="34" fill="#ffd890"/>'
             f'<circle cx="{540 + sw:.0f}" cy="170" r="420" fill="url(#lampg)"/>')
    # вешалка с курткой-силуэтом
    o.append('<rect x="80" y="300" width="260" height="14" rx="7" fill="#070c1c"/><path d="M130,314 l0,40 M290,314 l0,40" stroke="#070c1c" stroke-width="8"/>'
             '<path d="M120,350 Q90,520 130,640 L200,640 Q210,470 160,350 Z" fill="#26203a"/>')
    # дверь: проём светлее (подъезд), полотно поворачивается
    o.append('<rect x="700" y="300" width="300" height="955" fill="#3a4e8a"/><rect x="690" y="290" width="320" height="970" fill="none" stroke="#070c1c" stroke-width="20"/>')
    dw = 300 * (1 - 0.82 * door)
    o.append(f'<rect x="700" y="300" width="{dw:.0f}" height="955" fill="#3d2a24"/><rect x="{700 + dw - 40:.0f}" y="760" width="18" height="60" rx="8" fill="#d9b36a"/>')
    # тумба
    o.append('<rect x="40" y="1000" width="360" height="256" rx="10" fill="#2b2238"/><rect x="40" y="1000" width="360" height="22" fill="#3a3050"/>'
             '<rect x="70" y="1060" width="300" height="12" rx="6" fill="#1a1426"/>')
    return "".join(o)


def keys(x, y, s=1.0, rot=0.0, glow=0.0):
    o = []
    if glow > 0:
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{130 * s:.0f}" fill="url(#rglow)" opacity="{glow:.2f}"/>')
    o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f}) scale({s:.2f})">'
             '<circle cx="0" cy="0" r="26" fill="none" stroke="#d9b36a" stroke-width="9"/>'
             '<rect x="14" y="-8" width="70" height="16" rx="6" fill="#e7c477"/><rect x="62" y="6" width="10" height="16" fill="#e7c477"/>'
             '<rect x="-60" y="10" width="54" height="14" rx="6" fill="#b9c4cc" transform="rotate(40)"/></g>')
    return "".join(o)


def stairs(t, scroll=0.0):
    """Подъезд: лестница по диагонали уезжает вверх-вправо (бежим вниз), перила, лампа мигает."""
    o = ['<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#hwall)"/>', '<rect x="-1500" y="-1500" width="4080" height="4400" fill="url(#wp)"/>']
    fl = 0.75 + 0.25 * math.sin(t * 13) * (1 if int(t * 3) % 3 else 0.2)
    o.append(f'<circle cx="880" cy="160" r="380" fill="url(#lampg)" opacity="{fl:.2f}"/><rect x="840" y="130" width="80" height="34" rx="10" fill="#ffe3a8" opacity="{fl:.2f}"/>')
    step = 120
    off = (scroll % 1.0) * step
    for k in range(-4, 16):
        x = -300 + k * step + off
        y = 1360 - k * 70 - off * 70 / step
        o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{step + 2}" height="1200" fill="#141d40"/><rect x="{x:.0f}" y="{y:.0f}" width="{step + 2}" height="14" fill="#3e54a0"/>')
    # перила
    o.append(f'<path d="M-300,{1000 + off * 0.58:.0f} L1500,{-50 + off * 0.58:.0f}" stroke="#070c1c" stroke-width="16"/>')
    for k in range(-2, 14):
        x = -300 + k * 140 + (off * 1.17) % 140
        o.append(f'<rect x="{x:.0f}" y="{1000 - (x + 300) * 0.583 + off * 0.58:.0f}" width="8" height="210" fill="#070c1c"/>')
    return "".join(o)


# ---------------------------------------------------------------- телефон экраном к зрителю (панель интерфейса)
def phone(x, y, w, h, t, inner, glow=1.0, buzz=0.0, name="phone", col="#9cc0ff"):
    jx = buzz * 9 * math.sin(t * 90)
    cid = f"c{name}"
    o = []
    if glow > 0:
        fl = 0.8 + 0.2 * math.sin(t * 13) * math.sin(t * 3.1)
        o.append(f'<ellipse cx="{x + w / 2:.0f}" cy="{y + h / 2:.0f}" rx="{w * 1.3:.0f}" ry="{h * 0.85:.0f}" fill="url(#scr)" opacity="{0.6 * glow * fl:.2f}"/>')
    o.append(f'<g transform="translate({jx:.1f} 0)">'
             f'<rect data-ck="panel" data-n="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="54" fill="#0c0e16" stroke="{col}" stroke-opacity=".55" stroke-width="7"/>'
             f'<clipPath id="{cid}"><rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="40"/></clipPath>'
             f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#141826"/>{inner}</g>'
             f'<rect x="{x + w / 2 - 60:.0f}" y="{y + 26}" width="120" height="26" rx="13" fill="#05060a"/></g>')
    return "".join(o)


def lines_of(text, size, maxw):
    f = nf_draw.font(size)
    out, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if cur and f.getlength(test) * 0.93 > maxw:
            out.append(cur)
            cur = w
        else:
            cur = test
    return out + ([cur] if cur else [])


def scr_alarms(x, y, w, h, t):
    """9 будильников 7:00…8:20: смахиваются влево один за другим, список подтягивается вверх."""
    o = [txt(x + 44, y + 120, "Будильник", 46, "#ffffff", 800, "start")]
    times = [f"{7 + (k * 10) // 60}:{(k * 10) % 60:02d}" for k in range(9)]
    gone = [clamp((t - (0.05 + k * 0.15)) / 0.16) if k < 8 else 0.0 for k in range(9)]
    shift = sum(ease_io(g) for g in gone)
    for k, tm in enumerate(times):
        g = ease_io(gone[k])
        ry = y + 170 + (k - shift) * 128
        if ry > y + h or ry < y + 60 or g >= 1:
            continue
        rx = x + 24 - g * (w + 40)
        o.append(f'<g opacity="{1 - g * 0.7:.2f}"><rect x="{rx:.0f}" y="{ry:.0f}" width="{w - 48}" height="112" rx="26" fill="#1f2436"/>'
                 + txt(rx + 34, ry + 80, tm, 66, "#ffffff", 800, "start")
                 + f'<rect x="{rx + w - 190:.0f}" y="{ry + 34:.0f}" width="96" height="48" rx="24" fill="{GREEN}"/>'
                   f'<circle cx="{rx + w - 118:.0f}" cy="{ry + 58:.0f}" r="20" fill="#fff"/></g>')
    # палец смахивает
    k = min(7, int(max(0.0, t - 0.05) / 0.15))
    ph = clamp((t - (0.05 + k * 0.15)) / 0.15)
    o.append(f'<circle cx="{x + w - 80 - ph * (w - 160):.0f}" cy="{y + 226:.0f}" r="38" fill="#ffffff" opacity="{0.25 + 0.2 * math.sin(ph * math.pi):.2f}"/>')
    return "".join(o)


def scr_lock(x, y, w, h, t, t0):
    pul = 1 + 0.06 * math.sin(t * 9)
    o = [f'<circle cx="{x + w / 2:.0f}" cy="{y + 300:.0f}" r="{260 * pul:.0f}" fill="url(#rglow)"/>',
         txt(x + w / 2, y + 170, "вторник", 46, "#aab3cc", 700),
         f'<g transform="translate({x + w / 2:.0f} {y + 340:.0f}) scale({pul * (1 + 0.15 * bump(t, S(4), 0.4)):.3f})">' + txt(0, 0, "9:47", 170, RED, 900) + '</g>']
    a = pop(t, t0 + 0.25, 0.3)
    cy = y + 470 + 30 * (1 - clamp(a))
    o.append(f'<g opacity="{clamp(a):.2f}"><rect x="{x + 30}" y="{cy:.0f}" width="{w - 60}" height="210" rx="34" fill="#2a1d2a" stroke="{RED}" stroke-width="5"/>'
             + txt(x + 64, cy + 76, "Будильник", 46, "#ffffff", 800, "start") + txt(x + 64, cy + 150, "9 пропущено", 52, RED, 900, "start") + '</g>')
    return "".join(o)


def scr_chat(x, y, w, h, t, show_t, hard=0.0):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', f'<circle cx="{x + 80}" cy="{y + 100}" r="34" fill="#5a4a6a"/>',
         txt(x + 130, y + 116, "Руководитель", 46, "#ffffff", 800, "start")]
    if t < show_t:
        for k in range(3):
            a = 0.35 + 0.65 * abs(math.sin(t * 7 + k * 0.7))
            o.append(f'<circle cx="{x + 90 + k * 40}" cy="{y + 290}" r="13" fill="#9aa3bd" opacity="{a:.2f}"/>')
        o.append(f'<rect x="{x + 40}" y="{y + 245}" width="170" height="90" rx="40" fill="none" stroke="#3a4260" stroke-width="4"/>')
        return "".join(o)
    a = pop(t, show_t, 0.3)
    ls = lines_of("Никита, это третье опоздание за месяц.", 58, w - 120)
    bh = 60 + 72 * len(ls)
    by = y + 210 + 24 * (1 - clamp(a))
    o.append(f'<g opacity="{clamp(a):.2f}"><rect x="{x + 30}" y="{by:.0f}" width="{w - 60}" height="{bh}" rx="34" fill="#2a1a22" stroke="{RED}" stroke-width="{5 + 6 * hard:.1f}"/>')
    for i, ln in enumerate(ls):
        col = RED if ("третье" in ln or "опоздание" in ln) and t >= S(19) else "#ffffff"
        o.append(txt(x + 64, by + 86 + i * 72, ln, 58, col, 800, "start"))
    o.append('</g>')
    if hard > 0:                                        # три красные отметки — три опоздания
        for k in range(3):
            ak = pop(t, S(19) + k * 0.12, 0.25)
            if ak > 0:
                cx = x + w / 2 + (k - 1) * 140
                o.append(f'<g transform="translate({cx:.0f} {by + bh + 150:.0f}) scale({clamp(ak) * (1 + 0.2 * bump(t, S(19) + k * 0.12 + 0.2, 0.3)):.3f})">'
                         f'<circle r="56" fill="#2a1a22" stroke="{RED}" stroke-width="8"/>' + txt(0, 22, str(k + 1), 64, RED, 900) + '</g>')
    return "".join(o)


KEYB = ["йцукенгшщзх", "фывапролджэ", "ячсмитьбю"]
QUERY = "почему я не могу как все"


def scr_search(x, y, w, h, t):
    """Поиск: запрос печатается по словам голоса, клавиши вспыхивают."""
    n = 0
    for i, wd in enumerate(QUERY.split()):
        st, en = S(36 + i), E(36 + i)
        k = clamp((t - st + 0.05) / max(0.1, en - st))
        n += int(round(k * len(wd)))
        if k >= 1 and i < 5:
            n += 1
    typed = QUERY[:n]
    o = [f'<rect x="{x + 30}" y="{y + 140}" width="{w - 60}" height="{200}" rx="40" fill="#22283c" stroke="{SKY}" stroke-width="5"/>',
         f'<circle cx="{x + 92}" cy="{y + 196}" r="22" fill="none" stroke="{SKY}" stroke-width="7"/><path d="M{x + 108},{y + 212} l20,20" stroke="{SKY}" stroke-width="7" stroke-linecap="round"/>']
    ls = lines_of(typed, 52, w - 190) if typed else [""]
    for i, ln in enumerate(ls[:2]):
        o.append(txt(x + 150, y + 214 + i * 66, ln, 52, "#ffffff", 800, "start"))
    if int(t * 3) % 2 == 0 or n < len(QUERY):
        f = nf_draw.font(52)
        cx = x + 150 + f.getlength(ls[min(1, len(ls) - 1)]) * 0.93 + 6
        o.append(f'<rect x="{cx:.0f}" y="{y + 170 + 66 * (min(2, len(ls)) - 1)}" width="6" height="60" fill="{SKY}"/>')
    if not typed:
        o.append(txt(x + 150, y + 214, "Поиск", 52, "#5d6580", 700, "start"))
    last = typed[-1:] if typed else ""
    ky = y + h - 420
    o.append(f'<rect x="{x}" y="{ky - 30}" width="{w}" height="450" fill="#1a1e2c"/>')
    for r_, row in enumerate(KEYB):
        kw = (w - 40) / 11
        x0 = x + 20 + (11 - len(row)) * kw / 2
        for c_, ch in enumerate(row):
            hot = ch == last and n < len(QUERY) + 1 and (t * 10) % 1 < 0.7
            o.append(f'<rect x="{x0 + c_ * kw + 3:.0f}" y="{ky + r_ * 110:.0f}" width="{kw - 6:.0f}" height="92" rx="12" fill="{SKY if hot else "#2c3246"}"/>')
    o.append(f'<rect x="{x + 120}" y="{ky + 330}" width="{w - 240}" height="80" rx="14" fill="#2c3246"/>')
    return "".join(o)


ITEMS = ["Опаздываешь", "Забываешь ключи", "Сто вкладок", "Всё в последний момент"]
CHECK_T = [S(45), S(45) + 0.42, S(46) + 0.12, S(47)]


def scr_article(x, y, w, h, t, t0, scroll=0.0, word=0.0):
    """Статья: заголовок, пункты загораются зелёными галочками; scroll 0…1 — к концу, где размытое слово."""
    oy = -scroll * 760
    o = [f'<g transform="translate(0 {oy:.0f})">', txt(x + 40, y + 140, "Узнаёшь себя?", 60, "#ffffff", 900, "start"),
         f'<rect x="{x + 40}" y="{y + 170}" width="{w - 200}" height="14" rx="7" fill="#3a4260"/>']
    for k, it in enumerate(ITEMS):
        ty = y + 260 + k * 150
        a = clamp((t - CHECK_T[k]) / 0.2) if t0 >= CHECK_T[0] - 1.2 else 0.0
        if scroll > 0:
            a = 1.0
        col = GREEN if a > 0.5 else "#5d6580"
        o.append(f'<rect x="{x + 30}" y="{ty - 70}" width="{w - 60}" height="130" rx="28" fill="{"#173426" if a > 0.5 else "#1f2436"}"/>')
        o.append(f'<circle cx="{x + 96}" cy="{ty - 6}" r="36" fill="{col}" opacity="{0.35 + 0.65 * a:.2f}"/>')
        if a > 0:
            o.append(f'<path d="M{x + 78},{ty - 6} l14,16 l26,-32" stroke="#0c1a12" stroke-width="10" fill="none" stroke-linecap="round" '
                     f'stroke-dasharray="70" stroke-dashoffset="{70 * (1 - a):.0f}"/>')
        ls = lines_of(it, 48, w - 200)
        for i, ln in enumerate(ls):
            o.append(txt(x + 150, ty + 10 - 28 * (len(ls) - 1) + i * 56, ln, 48, "#ffffff" if a > 0.5 else "#9aa3bd", 800, "start"))
    # конец статьи: размытое слово
    ey = y + 980
    for k in range(3):
        o.append(f'<rect x="{x + 40}" y="{ey + k * 40:.0f}" width="{w - 120 - k * 90}" height="18" rx="9" fill="#3a4260"/>')
    o.append(txt(x + w / 2, ey + 230, "Это называется", 50, "#cfd6ea", 800))
    pul = 1 + 0.05 * math.sin(t * 6) + 0.6 * word
    o.append(f'<g transform="translate({x + w / 2:.0f} {ey + 380:.0f}) scale({pul:.3f})">'
             f'<ellipse rx="210" ry="90" fill="url(#oglow)"/>'
             f'<g filter="url(#blurw)">' + txt(0, 40, "СДВГ", 120, ORANGE, 900) + '</g></g>')
    o.append('</g>')
    return "".join(o)


def scr_comments(x, y, w, h, t, kot_t):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 116, "Комментарии", 46, "#ffffff", 800, "start")]
    scroll = (t * 120) % 150
    o.append(f'<clipPath id="cmc"><rect x="{x}" y="{y + 160}" width="{w}" height="{h - 420}"/></clipPath><g clip-path="url(#cmc)">')
    for k in range(-1, 7):
        yy = y + 230 + k * 150 - scroll
        kk = k + int(t * 120 // 150)
        o.append(f'<circle cx="{x + 74}" cy="{yy:.0f}" r="34" fill="#4a4f66"/><rect x="{x + 130}" y="{yy - 28:.0f}" width="{200 - (kk * 47) % 90}" height="20" rx="8" fill="#4a4f66"/>'
                 f'<rect x="{x + 130}" y="{yy + 8:.0f}" width="{w - 200 - (kk * 71) % 150}" height="18" rx="8" fill="#3d4156"/>')
    o.append('</g>')
    iy = y + h - 230
    o.append(f'<rect x="{x + 24}" y="{iy}" width="{w - 150}" height="140" rx="70" fill="#2f3240" stroke="#4a4e60" stroke-width="4"/>')
    nshow = sum(1 for k in range(3) if t >= kot_t + k * 0.09)
    if nshow:
        sc = 1 + 0.22 * bump(t, kot_t + 0.18, 0.35)
        o.append(f'<g transform="translate({x + 70} {iy + 104}) scale({sc:.3f}) translate({-x - 70} {-iy - 104})">' + txt(x + 70, iy + 104, "КОТ"[:nshow], 96, ORANGE, 900, "start") + '</g>')
    elif int(t * 2.5) % 2 == 0:
        o.append(f'<rect x="{x + 72}" y="{iy + 34}" width="6" height="74" fill="#ffffff"/>')
    o.append(f'<circle cx="{x + w - 70}" cy="{iy + 70}" r="52" fill="#3d5fe0"/><path d="M{x + w - 92},{iy + 70} l40,0 m-15,-15 l15,15 l-15,15" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>')
    return "".join(o)


def scr_part2(x, y, w, h, t):
    pul = 1 + 0.08 * math.sin(t * 7)
    o = [f'<rect x="{x + 30}" y="{y + 120}" width="{w - 60}" height="620" rx="36" fill="#1c2236" stroke="{ORANGE}" stroke-width="5"/>',
         f'<g filter="url(#blurw)" opacity=".8"><circle cx="{x + w / 2 - 60:.0f}" cy="{y + 360}" r="90" fill="#e9c2a0"/><rect x="{x + w / 2 - 150:.0f}" y="{y + 450}" width="190" height="260" rx="60" fill="#1f4a3a"/></g>',
         f'<g transform="translate({x + w / 2:.0f} {y + 420}) scale({pul:.3f})"><circle r="84" fill="{ORANGE}"/><path d="M-26,-40 L44,0 L-26,40 Z" fill="#fff"/></g>',
         txt(x + w / 2, y + 860, "Часть 2", 64, "#ffffff", 900), txt(x + w / 2, y + 940, "Что Никита узнал", 48, ORANGE, 800)]
    return "".join(o)


# ---------------------------------------------------------------- композиции
PH = (410, 300, 560, 1040)          # панель телефона справа от Никиты: x, y, w, h (низ 1340)


def side(t, t0, t1, screen, place="bed", mood="curious", look=(0.75, 0.25), z=(0.82, 1.06), dx=0.3, punches=(), ph=PH,
         glow=0.6, buzz=0.0, extra="", hero_x=262, col="#9cc0ff", spk=None):
    """Никита слева (голова 120 px сцены, верх волос 420), панель телефона справа; камера ходит между 0,86 и 1,0."""
    bg = {"bed": bedroom(t, False, 0.25), "morning": bedroom(t, True), "stairs": stairs(t, t * 1.8), "hall": hallway(t)}[place]
    if place == "stairs":
        px = 420 * (_PAR["u"] - 0.5) * _PAR["dir"]
        bg = f'<g transform="translate({px:.1f} {-0.3 * px:.1f})">{bg}</g>'
    x, y, w, h = ph
    o = [my_defs(), bg, dust(t, 18, int(t0 * 10))]
    o.append(nikita(hero_x + 7 * math.sin(t * 5.3), 600, 1.3, t, mood, "stand", look=look, seed=t0, light=(col, 0.10 * glow), shade=0.45,
                    talk=talk(t, spk) if spk else 0.0))
    o.append(extra)
    o.append(phone(x, y, w, h, t, screen(x, y, w, h), glow=glow, buzz=buzz, col=col))
    return cam("".join(o), t, t0, t1, min(z[0], 1.04), min(z[1], 1.04), fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=0.2)


# ---------------------------------------------------------------- якорь хука
def anchor(t):
    """С кадра 0 до конца первой фразы: «9 БУДИЛЬНИКОВ» (9 оранжевым) и «ОПЯТЬ ОПОЗДАЛ» красным, кегль 110, над головой."""
    end = E(5)
    if t > end + 0.18:
        return ""
    a = 1.0 - clamp((t - end) / 0.18)
    sc = 1 + 0.035 * bump(t, HOOK_HIT, 0.4) + 0.035 * bump(t, S(5), 0.4)
    st = 'stroke="#070b18" stroke-width="14" paint-order="stroke" stroke-linejoin="round" letter-spacing="-4"'
    red = RED if t >= S(4) - 0.05 else "#ffffff"
    return (f'<g data-ck="label" data-n="anchor" opacity="{a:.2f}" transform="translate(540 250) scale({sc:.3f}) translate(-540 -250)">'
            f'<text x="540" y="210" font-family="Onest" font-weight="900" font-size="110" text-anchor="middle" {st}>'
            f'<tspan fill="{ORANGE}">9</tspan><tspan fill="#ffffff"> БУДИЛЬНИКОВ</tspan></text>'
            + txt(540, 345, "ОПЯТЬ ОПОЗДАЛ", 110, red, 900, extra=st) + '</g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Никита сидит в кровати, телефон у груди экраном к нам: 9 будильников смахиваются один за другим."""
    s, cy = 1.6, 690
    o = [my_defs(), bedroom(t, True, 0.4), dust(t, 20, 1),
         nikita(540, cy, s, t, "sleepy" if t < 0.9 else "tired", "hands", look=(0.0, 0.9), seed=2.0, hands=[(-125, 231), (125, 231)], light=("#cfe0ff", 0.12), shade=0.4),
         blanket(t, 1300)]
    o.append(phone(350, 790, 380, 600, t, scr_alarms(350, 790, 380, 600, t), glow=0.9))
    for sd in (-1, 1):                                  # кисти держат телефон
        o.append(f'<circle cx="{540 + sd * 200}" cy="{1060 + 6 * math.sin(t * 8 + sd)}" r="40" fill="#e9c2a0"/>')
    body = "".join(o)
    c = anim.hook_cam(t, hit=HOOK_HIT)
    top = cy - 92 * s * 1.5
    z = c["zoom"] * (1 + 0.06 * prog(t, 0.3, t1 - 0.3))

    def view(zz):
        return (f'<g transform="translate({540 + c["dx"]:.1f} {top + 10 + c["dy"] * 0.4:.1f}) rotate({c["rot"]:.2f}) scale({zz:.4f}) '
                f'translate(-540 {-top:.1f})">{body}</g>')
    blur = c["zoom_blur"]
    if blur > 0.004:
        inner = "".join(f'<g opacity="{1 / (i + 1):.3f}"{" data-ghost=\"1\"" if i else ""}>{view(z * (1 + blur * i / 4))}</g>' for i in range(5))
    else:
        inner = view(z)
    return inner, {}


def p_947(t, t0, t1):
    """«а Никита опять»: экран 9:47 красным, Никита просыпается в ужасе."""
    mood = "wide" if t < S(4) else "panic"
    return side(t, t0, t1, lambda x, y, w, h: scr_lock(x, y, w, h, t, t0), "morning", mood, (0.8, 0.2), (0.82, 1.06), 0.4,
                [(S(4), 0.06)], ph=(410, 450, 560, 890), glow=1.0, col=RED), {"flash": 0.45 * bump(t, S(4), 0.5)}


def p_jump(t, t0, t1):
    """«опоздал»: Никита выпрыгивает из кровати, одеяло летит."""
    u = prog(t, t0, 0.35)
    cy = 660 - 30 * ease_out(u) + 8 * math.sin(t * 16) * u
    o = [my_defs(), bedroom(t, True), speed_lines(t, -100, 1180, 300, 1300, 10, a=0.25, seed=4, vert=True),
         nikita(560, cy, 1.4, t, "panic", "hands", look=(-0.3, -0.2), seed=3.0, hands=[(-250, -60), (260, -90)], shade=0.4),
         blanket(t, 1220, lift=ease_out(prog(t, t0, 0.5)))]
    o.append(sweat(720, 470, t, 1.2))
    return cam("".join(o), t, t0, t1, 1.0, 1.18, fx=560, fy=455, dx=-0.6, punches=[(S(5) + 0.05, 0.06)], sy=455), {}


def p_stairs(t, t0, t1):
    """«Да я же правда старался!»: бежит вниз по лестнице, куртка на одном рукаве, кричит на ходу."""
    s, cy = 0.92, 500 + 10 * abs(math.sin(t * 7.5))
    o = [my_defs(), stairs(t, t * 2.2), speed_lines(t, -200, 1300, 150, 1300, 8, a=0.22, seed=6),
         nikita(540, cy, s, t, "panic", "walk", look=(-0.2, 0.0), seed=4.0, walk=t * 2.4, jacket=1.0, talk=talk(t, "k"), shade=0.4),
         sweat(640, 360, t, 0.9)]
    return cam("".join(o), t, t0, t1, 1.0, 1.2, fx=540, fy=380, dx=0.8, punches=[(S(10), 0.06)], sy=380), {}


def p_keys(t, t0, t1):
    """«Ключи забыл»: Никита уходит в дверь, ключи остались на тумбе и вспыхивают красным."""
    u = prog(t, t0, t1 - t0)
    hx = 470 + 220 * ease_io(u)
    o = [my_defs(), hallway(t, door=clamp(u * 2)), keys(220, 990, 1.3, 10 * math.sin(t * 9), glow=0.6 + 0.6 * bump(t, S(12), 0.5)),
         nikita(hx, 580, 1.35, t, "panic", "walk", look=(0.6, 0.0), seed=5.0, walk=t * 2.2, jacket=1.0, shade=0.45)]
    if t >= S(12):
        o.append(f'<g transform="translate(220 860) scale({clamp(pop(t, S(12), 0.25)):.2f})"><circle r="46" fill="{RED}"/>' + txt(0, 22, "!", 70, "#fff", 900) + '</g>')
    return cam("".join(o), t, t0, t1, 1.0, 1.16, fx=540, fy=380, dx=1, punches=[(S(12), 0.06)], sy=380), {}


def p_back(t, t0, t1, item="keys"):
    """«Вернулся»: дверь распахивается, Никита влетает и хватает забытое."""
    u = prog(t, t0, 0.45)
    if item == "keys":
        hx = 760 - 330 * ease_out(u)
        grab = clamp((t - t0 - 0.35) / 0.15)
        o = [my_defs(), hallway(t, door=1.0 - 0.3 * ease_out(prog(t, t0 + 0.4, 0.3))), speed_lines(t, -100, 1100, 300, 1200, 8, a=0.3, seed=8)]
        o.append(nikita(hx, 580, 1.35, t, "panic", "hands", look=(-0.7, 0.4), seed=6.0, hands=[(-240 + 40 * grab, 420 - 30 * grab), (150, 330)],
                        jacket=1.0, shade=0.45))
        kx = 220 + (hx - 240 * 1.35 - 220) * grab
        o.append(keys(kx if grab < 1 else hx - 260, 990 - 20 * grab if grab < 1 else 1100, 1.3, 30 * grab))
        o.append(sweat(hx + 150, 430, t, 1.0))
        return cam("".join(o), t, t0, t1, 1.0, 1.16, fx=540, fy=380, dx=-1, punches=[(t0 + 0.12, 0.07)], sy=380), {}
    hx = 760 - 260 * ease_out(u)
    o = [my_defs(), bedroom(t, True), speed_lines(t, -100, 1100, 300, 1200, 8, a=0.3, seed=9),
         nikita(hx, 600, 1.35, t, "panic", "hands", look=(-0.5, 0.6), seed=7.0, hands=[(-200, 420), (150, 330)], jacket=1.0, shade=0.45),
         blanket(t, 1180)]
    ph_x = 300 if t < t0 + 0.4 else hx - 270
    ph_y = 1120 if t < t0 + 0.4 else 1170
    o.append(f'<g transform="translate({ph_x} {ph_y}) rotate({-20 + 20 * math.sin(t * 60) * (t < t0 + 0.4)})">'
             f'<circle r="150" fill="url(#scr)"/><rect x="-55" y="-95" width="110" height="190" rx="18" fill="#0c0e16" stroke="#9cc0ff" stroke-width="6"/>'
             f'<rect x="-42" y="-80" width="84" height="150" rx="10" fill="#3b5fb0"/></g>')
    o.append(sweat(hx + 140, 450, t, 1.0))
    return cam("".join(o), t, t0, t1, 1.0, 1.16, fx=540, fy=410, dx=1, punches=[(t0 + 0.12, 0.07)], sy=410), {}


def p_pockets(t, t0, t1):
    """«Телефон забыл»: на лестничной площадке хлопает по карманам — пусто; в облачке телефон звонит на кровати."""
    pat = math.sin(t * 22) * 30
    o = [my_defs(), stairs(t, 0.3 + 0.05 * t),
         nikita(300, 600, 1.35, t, "shock" if t < S(15) else "panic", "hands", look=(0.2, 0.5), seed=8.0,
                hands=[(-150, 450 + pat), (150, 450 - pat)], jacket=1.0, shade=0.45)]
    a = clamp(pop(t, t0 + 0.12, 0.3))
    bx, by, bw, bh = 590, 330, 430, 430
    jx = 8 * math.sin(t * 80)
    o.append(f'<g opacity="{a:.2f}" transform="translate({bx + bw / 2:.0f} {by + bh / 2:.0f}) scale({0.6 + 0.4 * a:.3f}) translate({-bx - bw / 2:.0f} {-by - bh / 2:.0f})">'
             f'<circle cx="{bx - 30}" cy="{by + bh + 30}" r="20" fill="#e8eefc"/><circle cx="{bx - 70}" cy="{by + bh + 80}" r="12" fill="#e8eefc"/>'
             f'<rect data-ck="panel" data-n="bubble" x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="80" fill="#e8eefc"/>'
             f'<rect x="{bx + 40}" y="{by + 270}" width="{bw - 80}" height="110" rx="20" fill="#2c3f7a"/>'
             f'<g transform="translate({bx + bw / 2 + jx:.1f} {by + 200})"><circle r="150" fill="url(#scr)"/>'
             f'<rect x="-60" y="-110" width="120" height="210" rx="20" fill="#0c0e16"/><rect x="-46" y="-94" width="92" height="170" rx="10" fill="#3b5fb0"/></g>'
             f'<path d="M{bx + 90},{by + 120} q-20,40 0,80 M{bx + bw - 90},{by + 120} q20,40 0,80" stroke="#3b5fb0" stroke-width="8" fill="none" stroke-linecap="round"/></g>')
    return cam("".join(o), t, t0, t1, 1.0, 0.86, fx=540, fy=420, dx=0.5, punches=[(S(15), 0.06)], sy=420), {}


def p_boss(t, t0, t1, hard=False):
    show = S(17) - 0.25
    sc = (lambda x, y, w, h: scr_chat(x, y, w, h, t, show, 1.0 if hard else 0.0))
    z = (1.06, 0.82) if hard else (0.82, 1.06)
    mood = "sad" if hard else ("shock" if t >= show else "panic")
    fl = 0.4 * bump(t, S(19), 0.5) if hard else 0.0
    return side(t, t0, t1, sc, "stairs", mood, (0.8, 0.3), z, -0.4 if hard else 0.4, [(S(19), 0.05)] if hard else [(S(17), 0.04)],
                glow=0.9, buzz=0.0 if hard or t > show else 0.6, col=RED if hard else "#9cc0ff"), {"flash": fl}


def p_night(t, t0, t1):
    """«Я не ленивый.»: ночь, Никита сидит в кровати, лицо в свете телефона."""
    s, cy = 1.55, 640
    o = [my_defs(), bedroom(t, False, 0.5), dust(t, 22, 11),
         nikita(470, cy, s, t, "sad", "phone", look=(0.1, 0.7), seed=9.0, phone=dict(glow=1.0, y=230, scale=1.3), light=("#cfe0ff", 0.16),
                shade=0.5, talk=talk(t, "k")), blanket(t, 1230)]
    return cam("".join(o), t, t0, t1, 1.0, 1.17, fx=470, fy=cy - 92 * s * 1.5, dx=0.6, punches=[(S(25), 0.05)], sy=cy - 92 * s * 1.5), {}


def p_face(t, t0, t1, mood="sad", look=(0.0, 0.5), col="#cfe0ff", light=0.16, spk=None, z=(1.0, 1.16), punches=(), extra="", extra_back="",
           place="bed", s=2.9, cx=540, cy=700, dx=0.4):
    top = cy - 92 * s * 1.5
    o = [my_defs(), bedroom(t, place == "morning", 0.3), extra_back, dust(t, 22, int(t0 * 10)),
         nikita(cx, cy, s, t, mood, "stand", look=look, seed=t0 * 3, light=(col, light), shade=0.5, talk=talk(t, spk) if spk else 0.0), extra]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=cx, fy=top, dx=dx, punches=punches, sy=top + 10), {}


def p_headhands(t, t0, t1):
    """«что со мной»: руки в волосах, голова опускается."""
    s, cy = 1.6, 660
    drop = 0.5 * ease_io(prog(t, t0, 0.6))
    o = [my_defs(), bedroom(t, False, 0.35), dust(t, 22, 13),
         nikita(540, cy, s, t, "sad", "hands", look=(0.0, 0.4), seed=10.0, head_drop=drop, hands=[(-110, -40 + 48 * drop), (110, -40 + 48 * drop)],
                light=("#cfe0ff", 0.12), shade=0.55, talk=talk(t, "k")), blanket(t, 1230)]
    return cam("".join(o), t, t0, t1, 1.16, 1.0, fx=540, fy=cy - 92 * s * 1.5, dx=-0.5, punches=[(S(32), 0.05)], sy=cy - 92 * s * 1.5), {}


def icons_pop(t, kind):
    """Вокруг головы: часы (опоздания), ключи, вкладки."""
    o = []
    if kind in ("lk", "all"):
        a = clamp(pop(t, S(51), 0.3))
        if a > 0:
            o.append(f'<g transform="translate(200 360) scale({a * (1 + 0.15 * bump(t, S(51) + 0.2, 0.3)):.3f}) rotate({8 * math.sin(t * 6):.1f})">'
                     f'<circle r="96" fill="#1c2236" stroke="{RED}" stroke-width="10"/><path d="M0,0 L0,-60 M0,0 L{44 * math.cos(t * 6):.0f},{44 * math.sin(t * 6):.0f}" '
                     f'stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>')
        b = clamp(pop(t, S(52), 0.3))
        if b > 0:
            o.append(f'<g transform="translate(880 380) scale({b:.3f})"><circle r="96" fill="#1c2236" stroke="{RED}" stroke-width="10"/></g>'
                     + keys(860, 380, 1.1 * b, 20 * math.sin(t * 8)))
    if kind in ("tabs", "all"):
        n = int(clamp((t - S(53) + 0.1) / 0.6) * 18)
        r = random.Random(5)
        for k in range(n):
            ang = r.uniform(-2.9, -0.25)
            rad = r.uniform(380, 560)
            x, y = 540 + rad * math.cos(ang) * 1.05, 660 + rad * math.sin(ang) * 0.9 + 120
            col = r.choice(["#3d5fe0", "#ff8a1f", "#3ddc84", "#ff3b3b", "#b04ad9"])
            o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({r.uniform(-20, 20) + 6 * math.sin(t * 5 + k):.0f})">'
                     f'<rect x="-80" y="-34" width="160" height="68" rx="14" fill="#1c2236" stroke="{col}" stroke-width="6"/>'
                     f'<rect x="-62" y="-10" width="{r.randint(50, 110)}" height="18" rx="9" fill="{col}"/></g>')
    return "".join(o)


def p_part2_cont(t, t0, t1, last=False):
    """Финал: Никита в темноте смотрит в телефон, оранжевый свет размытого слова пульсирует; надписи сверху."""
    s, cy = 2.4, 815
    top = cy - 92 * s * 1.5
    pul = 0.6 + 0.4 * abs(math.sin(t * 5))
    o = [my_defs(), bedroom(t, False, 0.0), f'<rect x="-1500" y="-1500" width="4080" height="4400" fill="#000" opacity=".45"/>',
         f'<circle cx="540" cy="{cy + 300}" r="{700 + 60 * pul:.0f}" fill="url(#oglow)" opacity="{pul:.2f}"/>', dust(t, 30, 21, "#ffc890", 0.6),
         nikita(540, cy, s, t, "wide" if not last else "curious", "stand", look=(0.0, 0.8), seed=12.0, light=(ORANGE, 0.18 * pul), shade=0.6)]
    return cam("".join(o), t, t0, t1, 1.0, 1.15, fx=540, fy=top, dx=0.6 if last else -0.6, punches=[(t0 + 0.05, 0.05)], sy=top + 6), {}


def final_text(t):
    t0, t1 = PLAN[-2][0], PLAN[-1][0]
    o = []
    if t >= t0:
        n = int(clamp((t - t0 - 0.05) / 0.6) * 19)
        s = "ПРОДОЛЖЕНИЕ СЛЕДУЕТ…"[:n] if t < t1 else "ПРОДОЛЖЕНИЕ СЛЕДУЕТ…"
        y = 250 if t < t1 else 120
        sz = 66 if t < t1 else 50
        o.append(f'<g data-ck="label" data-n="cont">' + txt(540, y, s, sz, "#ffffff", 900, extra='stroke="#000" stroke-width="10" paint-order="stroke"') + '</g>')
    if t >= t1:
        a = pop(t, t1, 0.25)
        sc = 1.3 - 0.3 * ease_out(clamp(a)) + 0.04 * math.sin(t * 6)
        o.append(f'<g data-ck="label" data-n="part2" opacity="{clamp(a * 2):.2f}" transform="translate(540 260) scale({sc:.3f}) translate(-540 -260)">'
                 + txt(540, 300, "ЧАСТЬ 2", 150, ORANGE, 900, extra='stroke="#000" stroke-width="14" paint-order="stroke"') + '</g>')
        b = pop(t, t1 + 0.3, 0.25)
        if b > 0:
            o.append(f'<g data-ck="label" data-n="what" opacity="{clamp(b * 2):.2f}" transform="translate(0 {20 * (1 - clamp(b)):.0f})">'
                     + txt(540, 430, "ЧТО НИКИТА УЗНАЛ", 80, "#ffffff", 900, extra='stroke="#000" stroke-width="12" paint-order="stroke"') + '</g>')
    return "".join(o)


def _plan():
    C = lambda i: S(i) - 0.06   # noqa: E731
    A = lambda x, y, w, h: ""   # noqa: E731
    PX = PH
    pl = [
        (0.0, C(2), p_hook),
        (C(2), C(5), p_947),
        (C(5), S(6) - 0.12, p_jump),
        (S(6) - 0.12, C(11), p_stairs),
        (C(11), C(13), p_keys),
        (C(13), C(14), lambda t, a, b: p_back(t, a, b, "keys")),
        (C(14), C(16), p_pockets),
        (C(16), C(17) - 0.06, lambda t, a, b: p_back(t, a, b, "phone")),
        (C(17) - 0.06, C(20), p_boss),
        (C(20), C(23), lambda t, a, b: p_boss(t, a, b, True)),
        (C(23), C(26), p_night),
        (C(26), C(30), lambda t, a, b: p_face(t, a, b, "sad", (0.0, 0.6), spk="k", punches=[(S(29), 0.05)])),
        (C(30), C(33), p_headhands),
        (C(33), C(36), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_search(x, y, w, h, t), "bed", "focused", (0.8, 0.35), (0.82, 1.06), 0.4,
                                              [(S(35), 0.04)], glow=0.9), {})),
        (C(36), C(42), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_search(x, y, w, h, t), "bed", "sad", (0.8, 0.3), (1.06, 0.82), -0.4,
                                              [(S(41), 0.05)], glow=1.0), {})),
        (C(42), C(45), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_article(x, y + 40 * (1 - ease_out(prog(t, a, 0.5))), w, h, t, a), "bed",
                                              "curious", (0.8, 0.3), (0.82, 1.06), 0.4, [(S(44), 0.04)], glow=0.9), {})),
        (C(45), C(48), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_article(x, y, w, h, t, a), "bed", "curious", (0.8, 0.3), (1.06, 0.82),
                                              -0.4, [(c, 0.035) for c in CHECK_T], glow=1.0, col=GREEN), {})),
        (C(48), C(51), lambda t, a, b: p_checks(t, a, b)),
        (C(51), C(53), lambda t, a, b: p_face(t, a, b, "shock", (0.0, 0.0), spk="k", z=(1.0, 1.15), punches=[(S(51), 0.05), (S(52), 0.05)],
                                             extra=icons_pop(t, "lk"), s=2.5, cy=760)),
        (C(53), C(55), lambda t, a, b: p_face(t, a, b, "shock", (0.0, 0.0), spk="k", z=(1.12, 0.98), dx=-0.5, extra_back=icons_pop(t, "tabs"),
                                             s=2.5, cy=760)),
        (C(55), C(59), lambda t, a, b: p_face(t, a, b, "wide", (0.0, 0.05), spk="k", col=GREEN, light=0.16, z=(1.0, 1.2), punches=[(S(58), 0.07)],
                                             extra_back=rays(540, 600, t, GREEN), s=3.0, cy=690)),
        (C(59), C(64), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_article(x, y, w, h, t, a, scroll=ease_io(prog(t, a, 0.9))), "bed",
                                              "curious", (0.8, 0.4), (0.82, 1.06), 0.4, [(S(63), 0.05)], glow=1.0, col=ORANGE), {})),
        (C(64), C(66), lambda t, a, b: p_face(t, a, b, "curious", (0.4, 0.5), col=ORANGE, light=0.2, z=(1.0, 1.15), s=2.7, cy=700)),
        (C(66), C(68), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_article(x, y, w, h, t, a, scroll=1.0, word=0.3 * prog(t, a, b - a)), "bed",
                                              "focused", (0.8, 0.4), (1.06, 0.82), -0.4, [], glow=1.0, col=ORANGE), {})),
        (C(68), C(71), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_zoomword(x, y, w, h, t, a, b), "bed", "wide", (0.8, 0.3),
                                              (0.82, 1.06), 0.4, [(S(70), 0.05)], glow=1.0, col=ORANGE), {})),
        (C(71), C(73), lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_comments(x, y, w, h, t, S(72) - 0.12), "bed", "smirk", (0.8, 0.5),
                                              (1.06, 0.82), -0.4, [(S(72), 0.05)], glow=0.9), {})),
        (C(73), C(78), p_cat),
        (C(78), E(82) + 0.06, lambda t, a, b: (side(t, a, b, lambda x, y, w, h: scr_part2(x, y, w, h, t), "bed", "curious", (0.8, 0.3), (0.82, 1.06),
                                                     0.4, [(S(82), 0.05)], glow=1.0, col=ORANGE,
                                                     extra=cat(870, 1250, 0.42, t, look=-1)), {})),
        (E(82) + 0.06, E(82) + 1.3, lambda t, a, b: p_part2_cont(t, a, b)),
        (E(82) + 1.3, DURATION, lambda t, a, b: p_part2_cont(t, a, b, True)),
    ]
    del A, PX
    return pl


def rays(x, y, t, col=GREEN, a=0.22, n=16, r=1300):
    o = []
    for k in range(n):
        ang = k * 2 * math.pi / n + t * 0.5
        o.append(f'<path d="M{x},{y} L{x + r * math.cos(ang - 0.08):.0f},{y + r * math.sin(ang - 0.08):.0f} L{x + r * math.cos(ang + 0.08):.0f},{y + r * math.sin(ang + 0.08):.0f} Z" '
                 f'fill="{col}" opacity="{a:.2f}"/>')
    return "".join(o)


def scr_zoomword(x, y, w, h, t, t0, t1):
    """«никогда не примерял к себе»: экран наезжает на размытое слово."""
    u = ease_io(prog(t, t0, t1 - t0))
    k = 1 + 1.3 * u
    cx, cy = x + w / 2, y + 980 + 380 - 760
    return (f'<g transform="translate({cx:.0f} {y + h * 0.45:.0f}) scale({k:.3f}) translate({-cx:.0f} {-cy:.0f})">'
            + scr_article(x, y, w, h, t, t0, scroll=1.0, word=0.3 + 0.2 * u) + '</g>')


def p_checks(t, t0, t1):
    """«Слово в слово.»: Никита крупно в зелёном свете, вокруг головы встают галочки."""
    o = []
    for k in range(4):
        a = clamp(pop(t, t0 + 0.08 + k * 0.12, 0.25))
        if a > 0:
            x, y = [(190, 330), (890, 330), (150, 820), (930, 820)][k]
            o.append(f'<g transform="translate({x} {y}) scale({a * (1 + 0.12 * bump(t, S(50), 0.4)):.3f})"><circle r="78" fill="{GREEN}"/>'
                     f'<path d="M-34,0 l22,24 l44,-50" stroke="#0c1a12" stroke-width="16" fill="none" stroke-linecap="round"/></g>')
    return p_face(t, t0, t1, "wide", (0.0, 0.3), col=GREEN, light=0.2, z=(1.0, 1.15), punches=[(S(48), 0.04), (S(50), 0.05)],
                  extra="".join(o), extra_back=rays(540, 620, t, GREEN, 0.14), s=2.4, cy=780)


def p_cat(t, t0, t1):
    """«если узнал в Никите себя»: Никита крупно, рядом на кровати садится плоский кот с огоньком."""
    s, cy = 1.6, 660
    a = clamp(pop(t, t0 + 0.15, 0.4))
    jump = 240 * (1 - a) + 26 * abs(math.sin(t * 7)) * a
    o = [my_defs(), bedroom(t, False, 0.4), dust(t, 22, 31), rays(780, 900, t, ORANGE, 0.08 + 0.08 * bump(t, S(77), 0.5)),
         nikita(380, cy, s, t, "smirk" if t > S(75) else "curious", "phone", look=(0.5, 0.3), seed=14.0, phone=dict(glow=1.0, y=230, scale=1.3),
                light=("#cfe0ff", 0.14), shade=0.5), blanket(t, 1230),
         f'<g transform="translate(0 {jump:.0f})" opacity="{a:.2f}">' + cat(820, 1080, 0.85, t, look=-1) + '</g>']
    return cam("".join(o), t, t0, t1, 1.0, 1.16, fx=540, fy=cy - 92 * s * 1.5, dx=0.5, punches=[(S(77), 0.05)], sy=cy - 92 * s * 1.5), {}


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    for k, (a, b, fn) in enumerate(PLAN):
        if a <= t < b or b == DURATION:
            _PAR["u"], _PAR["dir"] = prog(t, a, b - a), (1 if k % 2 else -1)
            body, hd = fn(t, a, b)
            break
    out = [nf_draw.base_bg(), body, red_flash(clamp(hd.get("flash", 0.0))),
           f'<rect x="0" y="{PIC_H}" width="1080" height="{1920 - PIC_H}" fill="url(#band)"/>',
           f'<rect x="0" y="{PIC_H - 3}" width="1080" height="5" fill="#26346a"/>',
           '<rect width="1080" height="1920" fill="url(#vign)" opacity=".6"/>', anchor(t), final_text(t)]
    for ch in SUBS:
        if ch["t0"] <= t < ch["t1"]:
            out.append(subtitle(t, ch))
            break
    return svg("".join(out))


# ---------------------------------------------------------------- звуки владельца (library.json): пик — на событие
def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры к Никите в кровати на 0 с"), ("riser", S(5) + 0.1, "интрига с 0 с: пик на «опоздал»"),
         ("keyboard_soft", 0.19, "будильник 7:00 смахнут"), ("keyboard_soft", 0.46, "будильник 7:20 смахнут"),
         ("keyboard_soft", 0.73, "будильник 7:40 смахнут"), ("fast_glitch", HOOK_HIT, "«будильников» — удар камерой"),
         ("keyboard_soft", 1.13, "будильник 8:20 смахнут — последний"),
         ("swoosh", c[0], "склейка на экран 9:47"), ("shock", S(4), "«опять» — 9:47 бьётся красным"),
         ("fast_whoosh", c[1], "Никита выпрыгивает из кровати"), ("oof", S(5) + 0.15, "«опоздал» — одеяло летит"),
         ("swoosh", c[2], "склейка: бежит по лестнице"), ("typing", c[2] + 0.35, "топот по ступенькам"),
         ("fast_glitch", S(10), "«старался!» — удар камерой"),
         ("fast_whoosh", c[3], "склейка в прихожую"), ("oof", S(12) + 0.02, "«забыл» — ключи вспыхивают «!»"),
         ("swoosh_deep", c[4] + 0.12, "дверь распахнута: вернулся"), ("keyboard_soft", c[4] + 0.42, "схватил ключи"),
         ("fast_whoosh", c[5], "склейка на площадку"), ("typing", c[5] + 0.2, "хлопает по карманам"),
         ("shock", S(15), "«забыл» — в облачке звонит телефон"),
         ("swoosh_deep", c[6] + 0.12, "влетает в спальню: вернулся"), ("keyboard_soft", c[6] + 0.45, "схватил телефон"),
         ("fast_whoosh", c[7], "склейка на чат «Руководитель»"), ("keyboard_soft", S(17) - 0.25, "сообщение начальника пришло"),
         ("swoosh", c[8], "склейка ближе: сообщение краснеет"), ("fast_glitch", S(19), "«третье» — три красные отметки"),
         ("oof", S(22), "«месяц» — Никита сникает"),
         ("swoosh_deep", c[9], "ночь: Никита в кровати"), ("shock", S(25) + 0.05, "«ленивый» — удар камерой"),
         ("swoosh", c[10], "склейка на лицо крупно"), ("fast_whoosh", c[11], "руки в волосы"),
         ("oof", S(32), "«со мной» — голова опускается"),
         ("swoosh", c[12], "склейка на поиск"), ("typing", S(35), "«загуглил» — клавиатура"),
         ("typing", S(36), "запрос печатается: «почему я»"), ("typing", S(39), "запрос печатается: «не могу как»"),
         ("keyboard_soft", S(41) + 0.25, "запрос отправлен"),
         ("swoosh_deep", c[14], "открывается статья"), ("fast_whoosh", c[15], "склейка: пункты статьи"),
         ("level_up", CHECK_T[0], "галочка 1: опаздываешь"), ("keyboard_soft", CHECK_T[1], "галочка 2: ключи"),
         ("keyboard_soft", CHECK_T[2], "галочка 3: вкладки"), ("level_up", CHECK_T[3] + 0.05, "галочка 4: последний момент"),
         ("swoosh", c[16], "Никита крупно в зелёном свете"), ("fast_glitch", S(50), "«слово в слово» — галочки бьются"),
         ("fast_whoosh", c[17], "склейка: лицо, часы"), ("keyboard_soft", S(52), "ключи встают у головы"),
         ("swoosh", c[18], "вкладки разлетаются"), ("typing", S(53) + 0.1, "вкладки множатся"),
         ("swoosh_deep", c[19], "крупно: глаза расширяются"), ("level_up", S(58), "«про меня» — зелёные лучи"),
         ("fast_whoosh", c[20], "статья листается к концу"), ("riser", S(63) + 0.35, "интрига: размытое слово"),
         ("swoosh", c[21], "Никита щурится"), ("fast_whoosh", c[22], "склейка на экран"),
         ("swoosh_deep", c[23], "экран наезжает на слово"), ("shock", S(70), "«к себе» — слово бьётся"),
         ("swoosh", c[24], "склейка на комментарии"), ("typing", S(72) - 0.12, "«КОТ» печатается"),
         ("fast_whoosh", c[25] + 0.15, "кот запрыгивает на кровать"), ("level_up", S(77), "«себя» — оранжевый свет"),
         ("swoosh", c[26], "склейка: «Часть 2» на экране"), ("keyboard_soft", S(80), "кнопка «смотреть» мигает"),
         ("swoosh_deep", c[27], "затемнение"), ("typing", c[27] + 0.1, "«ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» печатается"),
         ("shock", c[28], "удар: «ЧАСТЬ 2»"), ("swoosh", c[28] + 0.3, "«ЧТО НИКИТА УЗНАЛ»")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
