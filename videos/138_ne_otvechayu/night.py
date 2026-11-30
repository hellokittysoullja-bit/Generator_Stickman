"""Рилс 138 «Не отвечаю третий день» — формат «ночь» (scripts/night_format), как 137 v2, сцена своя: тёмный вечер в
комнате (диван, торшер, плед, окно с синими сумерками). Сценарий — retention_tz.md, шаг 5, дословно. frame(t) → SVG.

Тайминг — пословно из voice/words_fixed.json (nf_words.py — по огибающей, nf_tighten.py — паузы между фразами ≤ 0,35 с).
Планы ≤ 2,5 с, камера всегда в движении, жизнь в каждом кадре (дыхание, голова, палец листает, торшер мерцает, ветка за
окном качается, точки перебивок плывут). Слои размечены data-ck для nf_check_layout.py.
"""
import json
import math
import os
import sys

import nf_draw
from nf_draw import (GREEN, ORANGE, RED, CREAM, base_bg, bump, card, cat, clamp, dots_bg, ease_out, esc, evening_room,
                     phone_frame, plate, pop, prog, red_flash, stamp, subtitle, svg, txt)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import anim  # noqa: E402  (влёт хука по правилам 28–29)

WD = json.load(open(os.path.join(HERE, "voice", "words_fixed.json")))


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


DURATION = round(E(76) + 0.7, 2)
PHRASES = [(0, 5), (6, 14), (15, 20), (21, 27), (28, 34), (35, 42), (43, 49), (50, 58), (59, 68), (69, 76)]

CHUNKS = [((0, 1), {1: ORANGE}), ((2, 5), {4: RED, 5: RED}), ((6, 10), {}), ((11, 14), {13: ORANGE, 14: ORANGE}),
          ((15, 20), {19: ORANGE}), ((21, 24), {24: ORANGE}), ((25, 27), {27: RED}), ((28, 31), {30: GREEN}),
          ((32, 34), {32: GREEN, 33: GREEN, 34: GREEN}), ((35, 36), {36: GREEN}), ((37, 42), {41: GREEN, 42: GREEN}),
          ((43, 46), {46: GREEN}), ((47, 49), {48: ORANGE}), ((50, 54), {53: GREEN, 54: GREEN}), ((55, 58), {58: ORANGE}),
          ((59, 60), {60: ORANGE}), ((61, 63), {63: GREEN}), ((64, 68), {67: GREEN}), ((69, 72), {70: GREEN}),
          ((73, 76), {76: GREEN})]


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
HOOK_HIT = round(S(4) + 0.12, 3)          # «трЕтий» — второй удар камерой


# ---------------------------------------------------------------- постоянная жизнь: камера, Дима, перебивка
def cam(content, t, t0, t1, z0=1.0, z1=1.06, cx=540, cy=820, dx=0.0, punches=(), enter=True, raw=False):
    """Как в 137 v2, качка сильнее (сцена темнее, фактуры меньше): наезд за план ≥ 22 %, сдвиг, «ручная» качка (±31 px, ±1,9°),
    удары на событиях; raw — наезд как задан."""
    dz = z1 - z0
    if not raw:
        z1 = z0 + max(0.22, abs(dz) * 3) * (1 if dz >= 0 else -1)
        dx = (dx if abs(dx) >= 1 else 40) * 5.0
        punches = [(a, b * 1.4) for a, b in punches]
    inner = nf_draw.cam(content, t, t0, t1, z0, z1, cx, cy, dx, punches, enter)
    sx = 22 * math.sin(t * 2.9) + 9 * math.sin(t * 6.3)
    sy = 16 * math.cos(t * 2.3) + 7 * math.sin(t * 6.7)
    rot = 1.4 * math.sin(t * 1.9) + 0.5 * math.sin(t * 4.3)
    return f'<g transform="translate({sx:.1f} {sy:.1f}) rotate({rot:.2f} 540 800)">{inner}</g>'


def dima(*a, **k):
    k["live"] = True
    return nf_draw.dima(*a, **k)


def dots(t, dim=0.85):
    return dots_bg(t, dim, speed=170.0)


def big_num(t, num, t_in, y=560, size=210):
    a = pop(t, t_in, 0.28)
    if t < t_in:
        return ""
    return (f'<g transform="translate(540 {y}) scale({0.3 + 0.7 * a:.3f})" opacity="{clamp(a * 2):.2f}">'
            f'<circle cx="0" cy="-60" r="{size * 1.1:.0f}" fill="url(#orangeglow)" opacity=".5"/>'
            f'<g data-ck="label" data-n="num:{num}">' + txt(0, size * 0.36, num, size, ORANGE, 900) + '</g></g>')


def checks(x, y, col="#8a8fa0", w=3.5):
    return (f'<path d="M{x},{y} l6,7 l11,-13 M{x + 10},{y} l6,7 l11,-13" stroke="{col}" stroke-width="{w}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def heart(x, y, s=1.0, col=RED):
    return (f'<path transform="translate({x} {y}) scale({s})" d="M0,8 C-14,-6 -30,6 -16,20 L0,34 L16,20 C30,6 14,-6 0,8 Z" fill="{col}"/>')


# ---------------------------------------------------------------- чат крупно
def bubble(t, x, y, text, side, t_in, col=None, extra_w=0, name=None, size=42):
    """Пузырь чата: side 'in' — серый слева, 'out' — синий справа (x — правый край); текст 42 px."""
    if t < t_in:
        return ""
    a = pop(t, t_in, 0.3)
    w = nf_draw.font(size).getlength(text) + 64 + extra_w
    h = 92 if not name else 130
    bx = x if side == "in" else x - w
    fill = col or ("#3a3d4c" if side == "in" else "#3d6ff0")
    o = [f'<g data-ck="label" data-n="bubble:{esc(text)}" opacity="{clamp(a * 2):.2f}" '
         f'transform="translate({bx + w / 2:.0f} {y + h / 2:.0f}) scale({0.5 + 0.5 * a:.3f}) translate({-(bx + w / 2):.0f} {-(y + h / 2):.0f})">'
         f'<rect x="{bx:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="30" fill="{fill}"/>']
    ty = y + 60
    if name:
        o.append(txt(bx + 32, y + 46, name, 30, "#ffb36b", 800, "start"))
        ty = y + 98
    o.append(txt(bx + 32, ty, text, size, "#ffffff", 700, "start"))
    if extra_w:
        o.append(heart(bx + w - 50, ty - 34, 1.0))
    o.append('</g>')
    return "".join(o)


def meta(t, x, y, text, t_in, anchor="start", col="#9aa0b4", tick_col="#9aa0b4"):
    """«прочитано ✓✓» / «доставлено ✓»: подпись и нарисованные галочки."""
    if t < t_in:
        return ""
    a = clamp(prog(t, t_in, 0.2))
    w = nf_draw.font(28).getlength(text)
    x0 = x if anchor == "start" else x - w - 40
    return (f'<g data-ck="label" data-n="meta:{esc(text)}" opacity="{a:.2f}">' + txt(x0, y, text, 28, col, 600, "start")
            + checks(x0 + w + 8, y - 14, tick_col) + '</g>')


def chat(t, x, y, w, h, title="Мама"):
    return (phone_frame(x, y, w, h, title, "в сети вчера")
            + f'<rect x="{x + 6}" y="{y + h - 110}" width="{w - 12}" height="104" rx="38" fill="#2c2f3a"/>')


# ---------------------------------------------------------------- шапка
def header(t, day=None, day_pop=0.0, answered=0.0):
    o = ['<g data-ck="label" data-n="header:left">', txt(46, 72, "ЧАСТЬ 1", 30, "#ffffff", 800, "start"),
         txt(46, 110, "ВЕЧЕР · 21:40", 28, ORANGE, 700, "start"), '</g>']
    if day is not None:
        if answered > 0:
            a = pop(t, answered, 0.35)
            o.append(f'<circle cx="960" cy="128" r="{110 * clamp(a):.0f}" fill="url(#greenglow)"/>')
            o.append(f'<g data-ck="label" data-n="header:right" transform="translate(1034 140) scale({0.6 + 0.4 * a:.3f}) translate(-1034 -140)">'
                     + txt(1034, 70, "ДЕНЬ 3", 25, "#aab0c4", 700, "end") + txt(1034, 140, "ОТВЕТИЛ", 52, GREEN, 900, "end") + '</g>')
        else:
            sc = 1 + 0.35 * day_pop
            o.append('<g data-ck="label" data-n="header:right">' + txt(1034, 70, "ДЕНЬ", 25, "#aab0c4", 700, "end")
                     + f'<g transform="translate(1034 140) scale({sc:.3f}) translate(-1034 -140)">{txt(1034, 140, str(day), 64, RED, 900, "end")}</g></g>')
    return "".join(o)


def day_at(t):
    return 1 + int(clamp(t / 0.75) * 2.0 + 0.0001) if t < 0.75 else 3


# ---------------------------------------------------------------- комната
DX, DY = 400, 900          # Дима на диване


def room_dima(t, mood="sad", press=0.0, extra="", phone=True, catx=None):
    glow = 0.7 + 0.3 * math.sin(t * 6.1) * (0.6 + 0.4 * math.sin(t * 1.9 + 1))
    o = evening_room(t)
    if phone:
        o += f'<circle cx="{DX + 268:.0f}" cy="{DY + 120:.0f}" r="{430 + 40 * glow:.0f}" fill="url(#phoneglow)" opacity="{glow:.2f}"/>'
    o += dima(DX, DY + press, 1.0, t, mood, phone=phone, body_to=1358)
    o += f'<circle cx="{DX + 80}" cy="{DY + press}" r="240" fill="url(#faceglow)" opacity=".7"/>'
    if catx is not None:
        o += cat(catx, 1110, 0.55, t, look=-1)
    return o + extra


def kettlebell(t, cx, by, day, a=1.0, sc=1.0):
    """Гиря над головой Димы: корпус — панель, надпись «ДЕНЬ N» — надпись (лежит на гире, не на Диме)."""
    r = 118
    return (f'<g opacity="{a:.2f}" transform="translate({cx} {by}) scale({sc:.3f})">'
            f'<path d="M-62,{-r - 30} q62,-110 124,0" stroke="#2c2b38" stroke-width="30" fill="none"/>'
            f'<circle data-ck="panel" data-n="kettlebell" cx="0" cy="0" r="{r}" fill="#3b3a4a"/>'
            f'<circle cx="-40" cy="-46" r="30" fill="#5a5970" opacity=".6"/>'
            f'<g data-ck="label" data-n="weight:{day}">' + txt(0, 18, f"ДЕНЬ {day}", 46, "#ffffff", 900) + '</g></g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """0 с: влёт (anim.hook_cam), Дима на диване с телефоном, крупный чат «Мама: Ты живой?», «прочитано ✓✓», ДЕНЬ 1→3."""
    body = room_dima(t, "sad") + chat(t, 440, 250, 500, 470)
    body += bubble(t, 480, 400, "Ты живой?", "in", 0.05)
    body += meta(t, 490, 540, "прочитано", 0.35, tick_col="#5fb0ff")
    c = anim.hook_cam(t, hit=HOOK_HIT)
    z = 1.04 * c["zoom"] * (1 + 0.05 * prog(t, 0.6, t1 - 0.6))
    sx = 10 * math.sin(t * 2.1) + 5 * math.sin(t * 4.7)

    def view(zz):
        return (f'<g transform="translate({540 + c["dx"] + sx:.1f} {780 + c["dy"]:.1f}) rotate({c["rot"]:.2f}) scale({zz:.4f}) '
                f'translate(-540 -780)">{body}</g>')
    blur = c["zoom_blur"]
    if blur > 0.004:
        inner = "".join(f'<g opacity="{1 / (i + 1):.3f}"{" data-ghost=\"1\"" if i else ""}>{view(z * (1 + blur * i / 4))}</g>' for i in range(5))
    else:
        inner = view(z)
    return inner, dict(day=day_at(t), day_pop=bump(t, 0.5, 0.3))


def p_silent(t, t0, t1):
    body = room_dima(t, "worried") + chat(t, 440, 250, 500, 470)
    body += bubble(t, 480, 400, "Ты живой?", "in", -1) + meta(t, 490, 540, "прочитано", -1, tick_col="#5fb0ff")
    return (cam(body, t, t0, t1, 1.0, 1.12, cx=700, cy=620, dx=-6, punches=[(HOOK_HIT, 0.04)], raw=True),
            dict(day=3, day_pop=bump(t, S(4), 0.45), flash=0.8 * bump(t, S(5), 0.55)))


def p_care(t, t0, t1):
    a = pop(t, t0 + 0.03, 0.3)
    body = dots(t) + card(200, 660, 680, "«Мне всё равно»", "x", a=clamp(a), sc=0.6 + 0.4 * a, strike=prog(t, S(14) - 0.05, 0.25), h=120)
    return cam(body, t, t0, t1, 1.0, 1.07, cy=720, dx=6, punches=[(S(14), 0.05)]), dict()


DRAFTS = [(15, 17, "«Мам, прости, я тут…»"), (17, 19, "«Добрый вечер, извини…»"), (19, 21, "«Привет! Понимаешь…»")]


def p_drafts(t, t0, t1):
    """Дима печатает и стирает: черновик набирается в поле, потом зачёркнутой карточкой уходит вверх."""
    o = dots(t, 0.8) + chat(t, 195, 300, 690, 960)
    o += bubble(t, 235, 450, "Ты живой?", "in", -1)
    for k, (i0, i1, text) in enumerate(DRAFTS):
        ts, te = S(i0) - 0.05, S(i1) - 0.1 if i1 < 21 else t1 + 1
        if t < ts:
            continue
        if t < te:                                       # набирается в поле
            n = int(len(text) * clamp((t - ts) / max(0.3, (te - ts) * 0.75)))
            o += f'<g data-ck="label" data-n="input">' + txt(245, 1205, text[:n] + ("|" if int(t * 4) % 2 else ""), 34, "#e8eaf2", 600, "start") + '</g>'
        else:                                            # стёрт: зачёркнутая карточка над полем
            a = pop(t, te, 0.3)
            o += card(240, 600 + k * 130, 600, text, "x", a=clamp(a), sc=0.7 + 0.3 * a, strike=prog(t, te + 0.05, 0.25), h=104)
    return cam(o, t, t0, t1, 1.0, 1.06, cx=540, cy=820, dx=4, punches=[(S(17), 0.03), (S(19), 0.04)]), dict(day=3)


def press_at(t):
    return 18 * clamp((t - S(21)) / 0.5) + 14 * (t >= S(24)) + 18 * (t >= S(26))


def p_weight(t, t0, t1):
    day = 1 if t < S(24) else 2 if t < S(26) else 3
    press = press_at(t)
    drop = ease_out(prog(t, S(21) - 0.05, 0.4))
    by = (DY - 150 - 128 - 12) + press - 420 * (1 - drop)
    sc = 0.85 + 0.08 * (day - 1) + 0.06 * bump(t, S(24), 0.3) + 0.06 * bump(t, S(26), 0.3)
    body = room_dima(t, "sad", press=press, phone=True) + kettlebell(t, DX, by, day, a=clamp(drop * 2), sc=sc)
    return (cam(body, t, t0, t1, 1.0, 1.1, cx=480, cy=760, dx=-6, punches=[(S(24), 0.04), (S(27), 0.06)]),
            dict(day=day, day_pop=bump(t, S(24), 0.35) + bump(t, S(26), 0.35), flash=0.6 * bump(t, S(27), 0.5)))


def p_rule(t, t0, t1, num):
    o = dots(t, 0.6) + big_num(t, num, t0 + 0.02, y=700, size=260)
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=-4), dict(plate=(num, t0 + 0.02))


def p_short(t, t0, t1):
    o = dots(t, 0.8) + chat(t, 195, 360, 690, 900)
    o += bubble(t, 235, 510, "Ты живой?", "in", -1)
    o += bubble(t, 845, 660, "Видел, отвечу вечером", "out", S(32) - 0.05)
    o += meta(t, 845, 800, "доставлено", S(34) + 0.05, anchor="end", tick_col=GREEN)
    if t >= S(34) + 0.05:
        a = pop(t, S(34) + 0.05, 0.3)
        o += (f'<g data-ck="label" data-n="sent" transform="translate(540 980) scale({a:.3f})"><circle r="58" fill="url(#greenglow)"/>'
              f'<circle r="44" fill="{GREEN}"/><path d="M-19,2 l13,14 l26,-30" stroke="#fff" stroke-width="10" fill="none" '
              f'stroke-linecap="round" stroke-linejoin="round"/></g>')
    return cam(o, t, t0, t1, 1.0, 1.06, cx=540, cy=760, dx=4, punches=[(S(34), 0.05)]), dict(day=3, plate=("№1", -9))


def p_relief(t, t0, t1):
    """«Груз уходит»: гиря улетает вверх и гаснет, Дима выпрямляется."""
    up = ease_out(prog(t, S(36) - 0.1, 0.5))
    press = 50 * (1 - ease_out(prog(t, S(36), 0.4)))
    by = (DY - 150 - 128 - 12) + press - 380 * up
    mood = "smile" if t >= S(36) + 0.25 else "sad"
    body = room_dima(t, mood, press=press) + kettlebell(t, DX, by, 3, a=clamp(1 - up * 1.6), sc=0.97)
    return cam(body, t, t0, t1, 1.0, 1.1, cx=480, cy=780, dx=6, punches=[(S(36), 0.05)]), dict(day=3)


def p_evening(t, t0, t1):
    body = room_dima(t, "smile", catx=760)
    if t >= S(42) - 0.05:
        a = pop(t, S(42) - 0.05, 0.3)
        body += (f'<g data-ck="label" data-n="free" transform="translate(600 560) rotate(-4) scale({0.4 + 0.6 * a:.3f})" opacity="{clamp(a * 2):.2f}">'
                 f'<rect x="-170" y="-50" width="340" height="100" rx="10" fill="{CREAM}"/>' + txt(0, 20, "ВЕЧЕР ТВОЙ", 50, "#1a1c28", 900) + '</g>')
    return cam(body, t, t0, t1, 1.18, 1.28, cx=520, cy=820, dx=-6, punches=[(S(42), 0.04)]), dict(day=3)


def p_cards2(t, t0, t1):
    o = dots(t, 0.65) + big_num(t, "№2", t0 - 1, y=560, size=170)
    a1, a2 = pop(t, S(45) - 0.02, 0.3), pop(t, S(49) - 0.1, 0.32)
    o += card(200, 720, 680, "«Извини за молчание, я…»", "x", a=clamp(a1), sc=0.7 + 0.3 * a1, strike=prog(t, S(47), 0.35), h=110)
    o += card(200, 870, 680, "привет, только увидел", "ok", a=clamp(a2), sc=0.7 + 0.3 * a2, glow=prog(t, S(49), 0.3), h=110)
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=-4, punches=[(S(49), 0.05)]), dict(plate=("№2", -9))


def p_timer(t, t0, t1):
    o = dots(t, 0.65) + phone_frame(230, 330, 620, 860, "Таймер", "один ответ")
    ts = S(53)
    run = max(0.0, t - ts)
    left = 120 - run
    m, s_, cs = int(left // 60), int(left % 60), int((left * 10) % 10)
    r = 190
    circ = 2 * math.pi * r
    o += (f'<circle cx="540" cy="760" r="{r}" fill="none" stroke="#33364a" stroke-width="26"/>'
          f'<circle cx="540" cy="760" r="{r}" fill="none" stroke="{ORANGE}" stroke-width="26" stroke-linecap="round" '
          f'stroke-dasharray="{circ * clamp(1 - run / 10) * (t >= ts):.1f} {circ:.1f}" transform="rotate(-90 540 760)"/>')
    for k in range(24):                                 # деления вокруг кольца бегут по кругу
        ang = k * 15 + t * 90
        o += (f'<rect x="537" y="{760 - 250}" width="6" height="22" rx="3" fill="#ffffff" opacity="{0.25 + 0.5 * (k % 3 == 0):.2f}" '
              f'transform="rotate({ang:.1f} 540 760)"/>')
    label = f"{m}:{s_:02d}" if t < ts else f"{m}:{s_:02d}.{cs}"
    o += f'<g data-ck="label" data-n="timer" transform="translate(540 800) scale({1 + 0.1 * bump(t, ts, 0.3):.3f})">{txt(0, 0, label, 104, "#ffffff", 900)}</g>'
    o += stamp(540, 1085, "ОТВЕТИЛ", t, S(58) - 0.06, rot=-9, size=84)
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=-4, punches=[(S(58), 0.07)]), dict(plate=("№3", -9))


def p_kot(t, t0, t1):
    o = dots(t, 0.65) + phone_frame(195, 300, 690, 940, "Комментарии", "")
    scroll = (t * 120) % 140                            # лента комментариев едет вверх
    o += '<clipPath id="cm"><rect x="200" y="420" width="680" height="620"/></clipPath><g clip-path="url(#cm)">'
    for k in range(-1, 6):
        y = 470 + k * 140 - scroll
        kk = k + int(t * 120 // 140)
        o += (f'<circle cx="270" cy="{y:.0f}" r="34" fill="#4a4f66"/><rect x="330" y="{y - 26:.0f}" width="{340 - (kk * 47) % 160}" height="20" rx="8" fill="#4a4f66"/>'
              f'<rect x="330" y="{y + 8:.0f}" width="{430 - (kk * 71) % 200}" height="18" rx="8" fill="#3d4156"/>')
    o += '</g>'
    o += '<rect x="225" y="1060" width="630" height="130" rx="65" fill="#2f3240" stroke="#4a4e60" stroke-width="4"/>'
    ts = S(60) - 0.12
    nshow = sum(1 for k in range(3) if t >= ts + k * 0.09)
    if nshow:
        sc = 1 + 0.18 * bump(t, ts + 0.18, 0.35)
        o += f'<g data-ck="label" data-n="kot" transform="translate(260 1160) scale({sc:.3f}) translate(-260 -1160)">{txt(260, 1160, "КОТ"[:nshow], 96, ORANGE, 900, "start")}</g>'
    elif int(t * 2.5) % 2 == 0:
        o += '<rect x="262" y="1090" width="6" height="70" fill="#ffffff"/>'
    o += '<circle cx="800" cy="1125" r="44" fill="#3d5fe0"/><path d="M782,1125 l36,0 m-14,-14 l14,14 l-14,14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>'
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=1000, dx=6, punches=[(S(60), 0.06)]), dict()


def p_one(t, t0, t1):
    o = dots(t, 0.6)
    a = pop(t, S(67) - 0.08, 0.32)
    if t >= S(67) - 0.08:
        o += f'<circle cx="540" cy="760" r="{400 + 30 * math.sin(t * 5):.0f}" fill="url(#greenglow)" opacity="{0.6 * clamp(a):.2f}"/>'
    o += card(200, 690, 680, "Сегодня: одно сообщение", "ok", a=clamp(a * 1.6), sc=(0.4 + 0.6 * a) * (1 + 0.03 * math.sin(t * 7)), glow=clamp(prog(t, S(67), 0.25)), h=140)
    # конверты-сообщения: ждут и по одному уходят
    for k in range(5):
        ta = t0 + 0.05 + k * 0.08
        ap = pop(t, ta, 0.25)
        gone = ease_out(prog(t, S(67) - 0.3 + k * 0.03, 0.4))
        x, y = 230 + k * 140, 470 - 260 * gone
        if ap > 0 and gone < 0.95:
            o += (f'<g data-ck="icon" data-n="env:{k}" opacity="{clamp(ap) * (1 - gone):.2f}" transform="translate({x} {y + 6 * math.sin(t * 5 + k)}) scale({ap:.3f})">'
                  f'<rect x="-50" y="-34" width="100" height="68" rx="10" fill="#3d6ff0"/><path d="M-50,-30 L0,8 L50,-30" stroke="#fff" stroke-width="5" fill="none"/></g>')
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=760, dx=-4, punches=[(S(67), 0.07)]), dict()


def p_final(t, t0, t1, close=False):
    mood = "smile"
    chat_ = (chat(t, 440, 250, 500, 490) + bubble(t, 475, 380, "Ты живой?", "in", -1)
             + bubble(t, 915, 490, "привет, только увидел", "out", S(70) - 0.05, size=36)
             + bubble(t, 475, 600, "Наконец-то", "in", S(73) - 0.05, extra_w=60))
    body = room_dima(t, mood, catx=860) + chat_
    if close:
        view = cam(body, t, t0, t1, 1.12, 1.22, cx=800, cy=600, dx=-4, punches=[(S(73), 0.05)], raw=True)
    else:
        view = cam(body, t, t0, t1, 1.0, 1.12, cx=600, cy=760, dx=4, punches=[(S(70), 0.04)], raw=True)
    return view, dict(day=3, answered=S(70))


def _plan():
    c = [0.0, S(3) - 0.06, S(6) - 0.06, S(15) - 0.06, S(21) - 0.06, S(28) - 0.06, S(32) - 0.06, S(35) - 0.06, S(40) - 0.06,
         S(43) - 0.06, S(45) - 0.06, S(50) - 0.06, S(53) - 0.06, S(59) - 0.06, S(64) - 0.06, S(69) - 0.06, S(73) - 0.06, DURATION]
    fns = [p_hook, p_silent, p_care, p_drafts, p_weight, lambda t, a, b: p_rule(t, a, b, "№1"), p_short, p_relief, p_evening,
           lambda t, a, b: p_rule(t, a, b, "№2"), p_cards2, lambda t, a, b: p_rule(t, a, b, "№3"), p_timer, p_kot, p_one,
           p_final, lambda t, a, b: p_final(t, a, b, close=True)]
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
        out.append(plate(540, 215, "ПРАВИЛО", num, sc=1 + 0.12 * bump(t, tn, 0.3)))
    out.append(header(t, hd.get("day"), hd.get("day_pop", 0.0), hd.get("answered", 0.0) if t >= hd.get("answered", 99) else 0.0))
    for ch in SUBS:
        if ch["t0"] <= t < ch["t1"]:
            out.append(subtitle(t, ch))
            break
    return svg("".join(out))


# ---------------------------------------------------------------- звуки владельца: пик — на событие
def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры в комнату на 0 с"), ("keyboard_soft", 0.08, "пузырь «Ты живой?» в чате"),
         ("riser", S(6) - 0.3, "интрига с 0 с: пик перед «И дело не в том»"), ("fast_whoosh", 0.5, "счётчик ДЕНЬ 1→2→3 крутится"),
         ("fast_whoosh", c[0], "склейка ближе к чату, «молчишь»"), ("fast_glitch", S(4) + 0.05, "«третий» — ДЕНЬ 3 бьёт"),
         ("swoosh", c[1], "склейка на карточку «Мне всё равно»"), ("oof", S(14), "«равно» — карточка зачёркнута"),
         ("swoosh", c[2], "склейка на черновики"), ("keyboard_soft", S(15), "набирает первый черновик"),
         ("fast_glitch", S(17) - 0.1, "черновик стёрт"), ("keyboard_soft", S(17), "второй черновик"),
         ("fast_glitch", S(19) - 0.1, "черновик стёрт"), ("keyboard_soft", S(19), "третий черновик"),
         ("swoosh_deep", S(21) - 0.05, "гиря падает на Диму"), ("fast_whoosh", S(24), "ДЕНЬ 2 — гиря тяжелеет"),
         ("fast_whoosh", S(26), "ДЕНЬ 3 — тяжелее"), ("oof", S(27), "«тяжелее» — Диму придавило"),
         ("swoosh_deep", c[4], "«Первое» — №1"), ("swoosh", c[5], "склейка на чат"), ("typing", S(32), "«Видел, отвечу вечером» печатается"),
         ("level_up", S(34) + 0.05, "отправлено, «доставлено ✓»"), ("swoosh", S(36) - 0.1, "«уходит» — гиря улетает"),
         ("fast_whoosh", c[7], "склейка ближе, Дима выпрямился"), ("level_up", S(42) - 0.05, "«вечер» — «ВЕЧЕР ТВОЙ»"),
         ("swoosh_deep", c[8], "«Второе» — №2"), ("fast_whoosh", S(45), "карточка ✗ длинный черновик"), ("oof", S(47) + 0.05, "черновик зачёркнут"),
         ("level_up", S(49), "✓ «привет, только увидел»"),
         ("swoosh_deep", c[10], "«Третье» — №3"), ("swoosh", c[11], "склейка на таймер"), ("keyboard_soft", S(53), "«две минуты» — таймер пошёл"),
         ("fast_glitch", S(58) - 0.08, "штамп «ОТВЕТИЛ»"),
         ("swoosh", c[12], "склейка на комментарии"), ("typing", S(60) - 0.12, "«КОТ» печатается"),
         ("fast_whoosh", c[13], "склейка: сообщения ждут"), ("swoosh", S(67) - 0.3, "конверты улетают"), ("level_up", S(67), "«одно» — ✓ карточка"),
         ("swoosh", c[14], "склейка в комнату"), ("level_up", S(70), "«ответил» — ответ ушёл, ОТВЕТИЛ зелёным"),
         ("fast_whoosh", c[15], "склейка ближе к чату"), ("keyboard_soft", S(73), "«Мама» — пришёл ответ «Наконец-то ❤»"),
         ("riser", S(76) + 0.05, "нарастание к концу: пик на «обиделась»")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
