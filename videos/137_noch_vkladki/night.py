"""Рилс 137 «Ночь и вкладки», версия 2 по ТЗ удержания (retention_tz.md, шаг 5) — формат «ночь» (scripts/night_format).
frame(t) → SVG 1080×1920. Версия 1 — night_v1.py.

Тайминг — пословно из voice/words_fixed.json (nf_words.py: начала слов по огибающей; nf_tighten.py: паузы между фразами
≤ 0,35 с). Картинка меняется каждые 1,2–2,6 с, камера всегда в движении. Правки против v1: метка «ДИМА, 20» на кадре
хука вместо фразы; без листка недели; «№N» сразу, без пустой сетки; стикер «ПОТОМ» лежит поверх вкладок; красная
вспышка не заходит под субтитры (стол под буквами её закрывает).
"""
import json
import math
import os
import sys

import nf_draw
from nf_draw import (GREEN, ORANGE, RED, base_bg, bump, card, cat, chip, clamp, desk_and_top, ease_out, header,
                     name_tag, phone_frame, plate, pop, prog, red_flash, room, stamp, subtitle, svg, txt)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import anim  # noqa: E402  (влёт хука по правилам 28–29: anim.hook_cam)

WD = json.load(open(os.path.join(HERE, "voice", "words_fixed.json")))


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


DURATION = round(E(67) + 0.75, 2)

# фразы (индексы слов) — для отчёта и проверки
PHRASES = [(0, 5), (6, 10), (11, 16), (17, 21), (22, 27), (28, 33), (34, 40), (41, 45), (46, 50), (51, 58), (59, 67)]

# ---------------------------------------------------------------- постоянная жизнь (v2: замер динамики v1 — 25 % неподвижных кадров)
def cam(content, t, t0, t1, z0=1.0, z1=1.06, cx=540, cy=820, dx=0.0, punches=(), enter=True, raw=False):
    """Камера v2: наезд за план не меньше 22 %, сдвиг не меньше 100 px, «ручная» качка (±23 px, ±1,5°) и удары на событиях."""
    dz = z1 - z0
    if raw:                                             # план с надписями у краёв: наезд как задан, без усиления
        dz = 0.0
    z1 = z1 if raw else z0 + (max(0.22, abs(dz) * 3) * (1 if dz >= 0 else -1))
    if not raw:
        dx = (dx if abs(dx) >= 1 else 40) * 5.0
        punches = [(a, b * 1.4) for a, b in punches]
    inner = nf_draw.cam(content, t, t0, t1, z0, z1, cx, cy, dx, punches, enter)
    sx = 16 * math.sin(t * 2.6) + 7 * math.sin(t * 5.9)
    sy = 12 * math.cos(t * 2.1) + 6 * math.sin(t * 6.3)
    rot = 1.1 * math.sin(t * 1.7) + 0.4 * math.sin(t * 4.1)
    return f'<g transform="translate({sx:.1f} {sy:.1f}) rotate({rot:.2f} 540 800)">{inner}</g>'


def grid(t, dim=1.0, lines=True):
    return nf_draw.grid(t, max(dim, 0.75), True, speed=130.0, stroke="#34407e", dots=30)            # плитки плывут, светящиеся линии на каждой сетке


def dima(*a, **k):
    k["live"] = True
    return nf_draw.dima(*a, **k)


# ---------------------------------------------------------------- субтитры: куски (индексы слов) и ключевые слова
CHUNKS = [((0, 2), {0: ORANGE, 1: ORANGE}), ((3, 5), {5: RED}), ((6, 10), {10: ORANGE}), ((11, 16), {11: ORANGE, 12: ORANGE}),
          ((17, 21), {18: GREEN, 19: GREEN}), ((22, 24), {24: ORANGE}), ((25, 27), {27: GREEN}), ((28, 33), {32: RED, 33: RED}),
          ((34, 40), {37: GREEN, 38: GREEN}), ((41, 45), {45: RED}), ((46, 50), {50: GREEN}), ((51, 52), {52: ORANGE}),
          ((53, 58), {57: GREEN, 58: GREEN}), ((59, 63), {61: GREEN}), ((64, 67), {66: ORANGE, 67: ORANGE})]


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
PLATE_T = [round(S(11) - 0.02, 3), round(S(11) + 0.42, 3), round(S(11) + 0.86, 3)]   # «Три» · «правила,» · «и вкладка»
HOOK_HIT = round(S(1) + 0.1, 3)            # ударный слог «вклАдок»: второй удар камерой (правило 28)

LABELS = ["Курсовая: черновик", "как начать курсовую", "10 фактов о котах", "Новости", "почему я не могу начать",
          "кроссовки скидки", "Курсовая: план", "видео: продуктивность", "погода завтра", "мемы", "методичка.pdf",
          "как писать введение"]


def tabs_at(t):
    if t < S(59) + 0.15:
        return int(round(40 * ease_out(prog(t, 0.0, E(1)))))
    return 1


def chips(t, n, x_right=810, y_bottom=590, show=5, sc=0.75):
    """Стопка вкладок над головой Димы (правка 29.11): масштаб 0,75, правый край 810, низ стопки 640 — так стопка
    не заходит на героя (просвет ≥ 40 px) и не касается краёв кадра (≥ 40 px) при любом наезде и качке камеры;
    проверка — nf_check_tabs.py по маскам (NF_MASK)."""
    o = []
    pitch = 92 * sc
    for k in range(show):
        idx = n - 1 - k
        if idx < 0:
            break
        lab = LABELS[idx % len(LABELS)]
        w = 300 + len(lab) * 13
        jx, jy = 4 * math.sin(t * 9 + k * 1.3), 3 * math.cos(t * 11 + k * 2.1)      # вкладки слегка дрожат
        x = x_right - (w + (k % 2) * 26) * sc
        y = y_bottom - k * pitch
        o.append(f'<g transform="translate({x + jx:.1f} {y + jy:.1f}) scale({sc})">' + chip(0, 0, w, lab, 1.0 - k * 0.17) + '</g>')
    return "".join(o)


MASK = os.environ.get("NF_MASK")        # "chips" | "dima": кадр-маска для проверки вкладок кодом (белым на чёрном)
WHITE = ('<defs><filter id="wh"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"/>'
         '</filter></defs>')


def room_dima(t, mood="sad", extra="", tag=0.0, moon=(268, 470)):   # луна ниже и правее шапки на любом наезде (правка 29.11)
    if MASK == "chips":
        return f'<g filter="url(#wh)">{extra}</g>'
    if MASK == "dima":
        return f'<g filter="url(#wh)">{dima(477, 872, 1.0, t, mood)}</g>'
    pul = 0.7 + 0.3 * math.sin(t * 6.1) * (0.6 + 0.4 * math.sin(t * 1.9 + 1))       # свечение экрана пульсирует при листании
    g = f'<circle cx="745" cy="1000" r="{560 + 40 * pul:.0f}" fill="url(#phoneglow)" opacity="{pul:.2f}"/>'
    face = '<circle cx="560" cy="900" r="260" fill="url(#faceglow)"/>'
    lab = name_tag(90, 660, "ДИМА, 20", 400, 800, a=clamp(tag)) if tag > 0 else ""
    return room(t, moon) + g + dima(477, 872, 1.0, t, mood) + face + extra + lab


def mini_tabs(t, t_in, t_merge=None, shake=0.0, cx=440, cy=760, y0=360, pitch=92, sc=1.0):
    """40 маленьких вкладок сеткой 5×8; дрожат (shake) и слетаются в одну точку на t_merge."""
    o = ""
    f = ease_out(prog(t, t_merge, 0.45)) if t_merge is not None else 0.0
    for k in range(40):
        a = pop(t, t_in + k * 0.01, 0.25)
        if a <= 0:
            continue
        gx, gy = 120 + (k % 5) * 175, y0 + (k // 5) * pitch
        jx = shake * 6 * math.sin(t * 37 + k * 1.7)
        jy = shake * 5 * math.cos(t * 41 + k * 2.3)
        x, y = gx + (cx - gx) * f + jx, gy + (cy - gy) * f + jy
        o += (f'<g data-ck="icon" data-n="mini:{k}" opacity="{clamp(a) * (1 - f):.2f}" transform="translate({x:.0f} {y:.0f}) scale({(0.6 + 0.4 * a) * sc:.3f})">'
              f'<rect width="150" height="62" rx="20" fill="#3d5fe0"/><circle cx="30" cy="31" r="11" fill="#fff" opacity=".85"/>'
              f'<rect x="52" y="24" width="70" height="14" rx="6" fill="#fff" opacity=".6"/></g>')
    return o


def big_num(t, num, t_in, y=560, size=210):
    a = pop(t, t_in, 0.28)
    if t < t_in:
        return ""
    return (f'<g transform="translate(540 {y}) scale({0.3 + 0.7 * a:.3f})" opacity="{clamp(a * 2):.2f}">'
            f'<circle cx="0" cy="-60" r="{size * 1.1:.0f}" fill="url(#orangeglow)" opacity=".5"/>'
            f'<g data-ck="label" data-n="num:{num}">' + txt(0, size * 0.36, num, size, ORANGE, 900) + '</g></g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """0 с: влёт по правилам 28–29 (anim.hook_cam: с 40–50 % дальше за ≤ 0,22 с, перелёт, поворот 3–4°, занос, размытие в
    полёте, второй удар на ударном слоге «вклАдок»); вкладки сыплются, метка «ДИМА, 20» с первых кадров."""
    n = tabs_at(t)
    body = room_dima(t, "sad", chips(t, max(1, n)), tag=pop(t, 0.12, 0.3))
    c = anim.hook_cam(t, hit=HOOK_HIT)
    z = 1.06 * c["zoom"] * (1 + 0.05 * prog(t, 0.6, t1 - 0.6))
    sx = 10 * math.sin(t * 2.1) + 5 * math.sin(t * 4.7)

    def view(zz):
        return (f'<g transform="translate({540 + c["dx"] + sx:.1f} {820 + c["dy"]:.1f}) rotate({c["rot"]:.2f}) scale({zz:.4f}) '
                f'translate(-540 -820)">{body}</g>')
    blur = c["zoom_blur"]
    if blur > 0.004:                                    # радиальное размытие: среднее 5 копий с растущим масштабом
        layers = [f'<g opacity="{1 / (i + 1):.3f}"{" data-ghost=\"1\"" if i else ""}>{view(z * (1 + blur * i / 4))}</g>' for i in range(5)]
        inner = "".join(layers)
    else:
        inner = view(z)
    return inner, dict(tabs=n, done=0, tabs_pop=bump(t, HOOK_HIT, 0.3))


def p_zero(t, t0, t1):
    body = room_dima(t, "shock" if t >= S(5) else "worried", chips(t, 40, show=3), moon=(300, 470))
    return (cam(body, t, t0, t1, 1.2, 1.28, cx=560, cy=880, dx=-24, punches=[(S(5), 0.08)]),
            dict(tabs=40, done=0, done_pop=bump(t, S(5), 0.45), flash=0.9 * bump(t, S(5), 0.6)))


def p_lazy(t, t0, t1):
    a = pop(t, t0 + 0.02, 0.3)
    body = grid(t) + card(200, 640, 680, "«Я просто ленивый»", "x", a=clamp(a), sc=0.6 + 0.4 * a, strike=prog(t, S(10) - 0.05, 0.25), h=120)
    return cam(body, t, t0, t1, 1.0, 1.07, cy=700, dx=20, punches=[(S(10), 0.05)]), dict(time=False)


def p_three(t, t0, t1):
    o = grid(t, 0.5)
    # вкладки ниже плашек (правка 29.11: плашки лежали на вкладках)
    o += mini_tabs(t, t0 + 0.02, S(16) - 0.05, shake=1.0 if t < S(16) else 0.0, cx=440, cy=1000, y0=680, pitch=66, sc=0.75)
    if t >= S(16) - 0.05:                       # «одна» — осталась одна вкладка
        a = pop(t, S(16) - 0.05 + 0.3, 0.3)
        o += f'<g transform="translate(540 1030) scale({0.5 + 0.5 * a:.3f})" opacity="{clamp(a * 2):.2f}">{chip(-200, -33, 400, "Курсовая: черновик")}</g>'
    for k, ti in enumerate(PLATE_T):                 # плашки влетают по одной, с боков, и встают с просветом 40 px
        if t >= ti:
            a = pop(t, ti, 0.32)
            side = -1 if k % 2 else 1
            x = 540 + side * 250 * (1 - ease_out(prog(t, ti, 0.26)))
            o += plate(x, 330 + k * 130, "ПРАВИЛО", f"№{k + 1}", a=clamp(a * 2), sc=1.25 * (0.85 + 0.15 * a))
    return cam(o, t, t0, t1, 1.0, 1.06, cy=700, dx=-14, punches=[(S(16), 0.05)]), dict(time=False)


def p_rule1(t, t0, t1):
    o = grid(t, 0.25, lines=False) + big_num(t, "№1", t0 + 0.02)
    a1, a2 = pop(t, S(18), 0.3), pop(t, S(20), 0.32)
    o += card(200, 820, 680, "«Сорок вкладок»", "x", a=clamp(a1), sc=0.7 + 0.3 * a1, strike=prog(t, S(19), 0.3))
    o += card(200, 960, 680, "Одна вкладка, одно дело", "ok", a=clamp(a2), sc=0.7 + 0.3 * a2, glow=prog(t, S(21), 0.3))
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=-16, punches=[(S(20), 0.04)]), dict(time=False, plate=("№1", t0 + 0.02))


def p_note(t, t0, t1):
    o = grid(t, 0.25, lines=False)
    o += (f'<rect data-ck="panel" data-n="doc" x="180" y="330" width="720" height="760" rx="28" fill="#22242d" stroke="#3a3d4a" stroke-width="5"/>'
          f'<path d="M210,330 h300 a20,20 0 0 1 20,20 v50 h-320 v-50 a20,20 0 0 1 20,-20 Z" fill="#33364a"/>'
          + txt(235, 388, "Курсовая.docx", 30, "#ffffff", 700, "start") + '<rect x="180" y="400" width="720" height="6" fill="#33364a"/>')
    scroll = (t * 110) % 70                              # документ листается: строки едут вверх
    o += '<clipPath id="doc"><rect x="185" y="410" width="710" height="675"/></clipPath><g clip-path="url(#doc)">'
    for k in range(-1, 11):
        kk = k + int(t * 110 // 70)
        o += f'<rect x="240" y="{470 + k * 70 - scroll:.0f}" width="{560 - (kk * 53) % 200}" height="22" rx="8" fill="#4a4e62"/>'
    o += '</g>'
    items = ["10 фактов о котах", "Новости", "кроссовки скидки"]
    t_note = S(25) - 0.05
    flying, lines = "", ""
    for k, lab in enumerate(items):
        ta = S(22 + k)
        if t < ta:
            continue
        ap = pop(t, ta, 0.25)
        x0, y0 = 220 + k * 50, 450 + k * 100
        tf = t_note + 0.15                          # летят разом и параллельно: друг на друга не ложатся
        f = ease_out(prog(t, tf, 0.35))
        x1, y1 = 620, 860 + k * 72
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        if f < 1:
            w = 300 + len(lab) * 13
            flying += f'<g transform="translate({x:.0f} {y:.0f}) scale({(0.6 + 0.4 * ap) * (1 - 0.6 * f):.3f})">{chip(0, 0, w, lab, clamp(ap) * (1 - f) ** 2)}</g>'
        if f > 0.85:
            lines += f'<g data-ck="label" data-n="note:{k}">' + txt(610, y1 + 30, "• " + lab, 29, "#3a2e12", 700, "start") + '</g>'
    o += flying                                         # вкладки под стикером: стикер их не закрывают
    na = pop(t, t_note, 0.32)
    if t >= t_note:
        o += (f'<g transform="translate(740 900) rotate(3) scale({0.4 + 0.6 * na:.3f}) translate(-740 -900)" opacity="{clamp(na * 2):.2f}">'
              f'<rect data-ck="panel" data-n="sticker" x="585" y="700" width="310" height="400" fill="#ffe27a"/><rect x="585" y="700" width="310" height="40" fill="#f2cf55"/>'
              + txt(610, 800, "ПОТОМ:", 40, "#3a2e12", 900, "start") + f'</g><g transform="rotate(3 740 900)">{lines}</g>')
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=760, dx=4, punches=[(S(25), 0.04)]), dict(time=False, plate=("№1", -9))


def p_rule2(t, t0, t1):
    o = grid(t, 0.25, lines=False) + big_num(t, "№2", t0 + 0.02)
    a1 = pop(t, S(29), 0.3)
    o += card(200, 860, 680, "«Сяду на весь вечер»", "x", a=clamp(a1), sc=0.7 + 0.3 * a1, strike=prog(t, S(32), 0.35), h=120)
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=16, punches=[(S(33), 0.05)]), dict(time=False, plate=("№2", t0 + 0.02))


def p_timer(t, t0, t1):
    o = grid(t, 0.25, lines=False) + phone_frame(230, 330, 620, 860, "Таймер", "одно дело")
    ts = S(35)
    run = max(0.0, t - ts)
    left = 120 - run
    m, s = int(left // 60), int(left % 60)
    cs = int((left * 10) % 10)
    r = 190
    circ = 2 * math.pi * r
    frac = run / 120 * 12                     # кольцо идёт заметно (12× быстрее секунд), чтобы отсчёт было видно глазом
    o += (f'<circle cx="540" cy="760" r="{r}" fill="none" stroke="#33364a" stroke-width="26"/>'
          f'<circle cx="540" cy="760" r="{r}" fill="none" stroke="{ORANGE}" stroke-width="26" stroke-linecap="round" '
          f'stroke-dasharray="{circ * clamp(1 - frac) * (t >= ts):.1f} {circ:.1f}" transform="rotate(-90 540 760)"/>')
    sc = 1 + 0.1 * bump(t, ts, 0.3)
    label = f"{m}:{s:02d}" if t < ts else f"{m}:{s:02d}.{cs}"
    o += f'<g data-ck="label" data-n="timer" transform="translate(540 800) scale({sc:.3f})">{txt(0, 0, label, 104, "#ffffff", 900)}</g>'
    if ts <= t < S(40) - 0.08:
        o += f'<g data-ck="label" data-n="going">' + txt(540, 1080, "идёт", 36, GREEN, 800) + '</g>'
    # штамп — на свободном низе экрана таймера, не на цифрах (правка 29.11)
    o += stamp(540, 1085, "НАЧАЛ", t, S(40) - 0.08, rot=-10, size=96)
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=-14, punches=[(S(38), 0.04), (S(40), 0.07)]), dict(time=False, plate=("№2", -9))


def p_alone(t, t0, t1):
    o = grid(t, 0.45, lines=False) + big_num(t, "№3", t0 + 0.02, y=550, size=170)
    o += f'<circle cx="420" cy="980" r="420" fill="url(#phoneglow)" opacity="{0.45 + 0.25 * math.sin(t * 5.7):.2f}"/>'
    o += dima(420, 960, 0.9, t, "sad", phone=False, look=(0.0, 0.03), body_to=1360)
    a = pop(t, S(45), 0.3)
    if t >= S(45):
        o += (f'<g data-ck="label" data-n="cross" transform="translate(720 760) scale({a:.3f})"><circle r="48" fill="{RED}"/>'
              f'<path d="M-18,-18 l36,36 m0,-36 l-36,36" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>')
    return cam(o, t, t0, t1, 1.0, 1.08, cx=420, cy=900, dx=-20, punches=[(S(45), 0.05)]), dict(time=False, plate=("№3", t0 + 0.02))


def p_cat(t, t0, t1):
    o = grid(t, 0.45, lines=False) + f'<circle cx="330" cy="900" r="380" fill="url(#phoneglow)" opacity="{0.4 + 0.25 * math.sin(t * 5.7):.2f}"/>'
    o += dima(330, 880, 0.9, t, "smile" if t >= S(48) else "sad", phone=False, look=(0.07, 0.02), body_to=1360)
    ta = S(46) - 0.03
    j = prog(t, ta, 0.42)
    jy = -260 * math.sin(math.pi * j) * (1 - j)
    jx = 90 * (1 - ease_out(j))
    o += f'<circle cx="750" cy="1080" r="{330 * clamp(j * 1.5):.0f}" fill="url(#greenglow)" opacity=".7"/>'
    o += f'<g transform="translate({jx:.0f} {jy:.0f})">{cat(740, 1190, 0.95, t, look=-1)}</g>'
    a = pop(t, S(50), 0.3)
    if t >= S(50):
        o += (f'<g data-ck="label" data-n="check" transform="translate(560 560) scale({a:.3f})"><circle r="58" fill="url(#greenglow)"/><circle r="44" fill="{GREEN}"/>'
              f'<path d="M-19,2 l13,14 l26,-30" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=900, dx=24, punches=[(S(48), 0.04), (S(50), 0.05)]), dict(time=False, plate=("№3", -9))


def p_kot(t, t0, t1):
    o = grid(t, 0.25, lines=False) + phone_frame(195, 300, 690, 940, "Комментарии", "")
    for k in range(3):
        y = 470 + k * 140
        o += (f'<circle cx="270" cy="{y}" r="34" fill="#3d4152"/><rect x="330" y="{y - 26}" width="{340 - k * 60}" height="20" rx="8" fill="#3d4152"/>'
              f'<rect x="330" y="{y + 8}" width="{430 - k * 90}" height="18" rx="8" fill="#33364a"/>')
    o += '<rect x="225" y="1060" width="630" height="130" rx="65" fill="#2f3240" stroke="#4a4e60" stroke-width="4"/>'
    ts = S(52) - 0.12
    nshow = sum(1 for k in range(3) if t >= ts + k * 0.09)
    if nshow:
        sc = 1 + 0.18 * bump(t, ts + 0.18, 0.35)
        o += f'<g data-ck="label" data-n="kot" transform="translate(260 1160) scale({sc:.3f}) translate(-260 -1160)">{txt(260, 1160, "КОТ"[:nshow], 96, ORANGE, 900, "start")}</g>'
    elif int(t * 2.5) % 2 == 0:
        o += '<rect x="262" y="1090" width="6" height="70" fill="#ffffff"/>'
    o += '<circle cx="800" cy="1125" r="44" fill="#3d5fe0"/><path d="M782,1125 l36,0 m-14,-14 l14,14 l-14,14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>'
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=1000, dx=14, punches=[(S(52), 0.06)]), dict(time=False)


def p_merge(t, t0, t1):
    """«стали одним делом»: 40 вкладок высыпали, на «стали» слетаются в центр (видно до конца полёта), на «одним» пружиной
    входит карточка ✓ «Одно закрытое дело» с зелёным свечением и держится до склейки; сетка за ней притемнена."""
    o = grid(t, 0.5)
    tf, tc = S(56) - 0.2, S(57)
    f = ease_out(prog(t, tf, tc - tf))
    tx, ty = 465, 1229 - 500                          # центр карточки (540, 760) минус половина вкладки
    tabs = ""
    for k in range(40):
        a = pop(t, t0 + 0.02 + k * 0.01, 0.25)
        if a <= 0:
            continue
        gx, gy = 120 + (k % 5) * 175, 360 + (k // 5) * 92
        jx = 0.6 * 6 * math.sin(t * 37 + k * 1.7) * (1 - f)
        jy = 0.6 * 5 * math.cos(t * 41 + k * 2.3) * (1 - f)
        x, y = gx + (tx - gx) * f + jx, gy + (ty - gy) * f + jy
        op = clamp(a) * (1 - clamp((f - 0.8) / 0.2))
        sc = (0.6 + 0.4 * a) * (1 - 0.35 * f)
        if op > 0.01:
            tabs += (f'<g data-ck="icon" data-n="mini:{k}" opacity="{op:.2f}" transform="translate({x:.0f} {y:.0f}) scale({sc:.3f})">'
                     f'<rect width="150" height="62" rx="20" fill="#3d5fe0"/><circle cx="30" cy="31" r="11" fill="#fff" opacity=".85"/>'
                     f'<rect x="52" y="24" width="70" height="14" rx="6" fill="#fff" opacity=".6"/></g>')
    o += tabs
    if t >= tc:
        a = pop(t, tc, 0.34)
        o += f'<rect x="-200" y="-200" width="1480" height="1800" fill="#090a14" opacity="{0.3 * clamp(a * 1.5):.2f}"/>'
        o += f'<circle cx="540" cy="760" r="{420 + 30 * math.sin(t * 5):.0f}" fill="url(#greenglow)" opacity="{0.7 * clamp(a):.2f}"/>'
        o += card(200, 690, 680, "Одно закрытое дело", "ok", a=clamp(a * 1.6), sc=(0.4 + 0.6 * a) * (1 + 0.03 * math.sin(t * 7)), glow=clamp(prog(t, tc, 0.25)) * (0.8 + 0.2 * math.sin(t * 9)), h=140)
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=760, dx=-4, punches=[(tc, 0.07)]), dict(time=False)


def p_final(t, t0, t1, zoom=(1.08, 1.0), c=(540, 860), tag=1.0, closeup=False):
    done = t >= S(61)
    one = t >= S(59) + 0.15
    if closeup:
        # крупный план (правка 29.11): луна правее шапки, вкладка уменьшена и поднята над головой — целиком в кадре с запасом
        # ≥ 40 px при любой качке; наезд без усиления (1,18 → 1,32), чтобы края не уходили за кадр
        tab = f'<g transform="translate(420 380) scale(0.75)">{chip(0, 0, 534, "Курсовая: черновик")}</g>'
        body = room_dima(t, "smile" if done else "sad", tab, tag=0.0) + ("" if MASK else cat(800, 1235, 0.55, t, look=-1))
        view = cam(body, t, t0, t1, 1.18, 1.32, cx=c[0], cy=c[1], dx=-20, raw=True)
    else:
        body = room_dima(t, "smile" if done else "sad", chips(t, 1, show=1) if one else chips(t, 40, show=3), tag=tag) + ("" if MASK else cat(800, 1235, 0.55, t, look=-1))
        view = cam(body, t, t0, t1, zoom[0], zoom[1], cx=c[0], cy=c[1], dx=-20, punches=[(S(61), 0.05)])
    return (view, dict(tabs=tabs_at(t), done=1 if done else 0, done_col=GREEN if done else RED, done_pop=bump(t, S(61), 0.45),
                       tabs_pop=bump(t, S(59) + 0.15, 0.35), part2=S(66)))


def _plan():
    c = [0.0, S(3) - 0.06, S(6) - 0.06, S(11) - 0.06, S(17) - 0.06, S(22) - 0.06, S(25) - 0.06, S(28) - 0.06, S(34) - 0.06, S(41) - 0.06,
         S(46) - 0.06, S(51) - 0.06, S(54) - 0.06, S(59) - 0.06, S(64) - 0.06, DURATION]
    fns = [p_hook, p_zero, p_lazy, p_three, p_rule1, p_note, p_note, p_rule2, p_timer, p_alone, p_cat, p_kot, p_merge, p_final,
           lambda t, a, b: p_final(t, a, b, (1.18, 1.32), (560, 900), tag=0.0, closeup=True)]
    return [(c[i], c[i + 1], fns[i]) for i in range(len(fns))]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    for a, b, fn in PLAN:
        if a <= t < b or b == DURATION:
            body, hd = fn(t, a, b)
            break
    if MASK:
        return svg(WHITE + '<rect width="1080" height="1920" fill="#000"/>' + body)
    out = [base_bg(), body, red_flash(clamp(hd.get("flash", 0.0))), desk_and_top(), '<rect width="1080" height="1920" fill="url(#vign)"/>']
    if hd.get("plate"):
        num, tn = hd["plate"]
        out.append(plate(540, 215, "ПРАВИЛО", num, sc=1 + 0.12 * bump(t, tn, 0.3)))
    if hd.get("part2") is not None and t >= hd["part2"]:      # «второй части» — плашка «ЧАСТЬ 2 →» встаёт с ударом в небе над головой (не на рисунке героя)
        a = pop(t, hd["part2"], 0.3)
        out.append(f'<g data-ck="label" data-n="part2" transform="translate({540 + 8 * math.sin(t * 6):.1f} 498) rotate({-4 + 2.5 * math.sin(t * 5):.2f}) scale({0.4 + 0.6 * a:.3f})" opacity="{clamp(a * 2):.2f}">'
                   f'<rect x="-230" y="-58" width="460" height="116" rx="10" fill="#efe6d2"/>'
                   + txt(-30, 26, "ЧАСТЬ 2", 70, "#1a1c28", 900) + txt(170, 28, "→", 80, RED, 900) + '</g>')
    out.append(header(t, hd.get("tabs"), hd.get("done"), hd.get("done_col", RED), hd.get("done_pop", 0.0), hd.get("tabs_pop", 0.0),
                      time_str="НОЧЬ · 01:47" if hd.get("time", True) else None))
    for ch in SUBS:
        if ch["t0"] <= t < ch["t1"]:
            out.append(subtitle(t, ch))
            break
    return svg("".join(out))


# ---------------------------------------------------------------- звуки владельца (assets/sfx/reels/library.json): пик — на событие
def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры в комнату на 0 с"), ("riser", S(6) - 0.3, "интрига с 0 с: пик перед «И дело не в лени»"),
         ("keyboard_soft", S(1), "«вкладок» — вкладки сыплются, счётчик бежит"), ("fast_whoosh", 0.45, "метка «ДИМА, 20» влетает"),
         ("fast_whoosh", c[0], "склейка ближе к лицу, «а сделано»"), ("oof", S(5), "«ноль» — красный 0 и вспышка"),
         ("swoosh", c[1], "склейка на сетку, карточка «ленивый»"), ("fast_glitch", S(10), "«лени» — карточка зачёркнута"),
         ("swoosh_deep", PLATE_T[0] + 0.12, "склейка и плашка «ПРАВИЛО №1» влетает справа"),
         ("fast_whoosh", PLATE_T[1] + 0.12, "плашка №2 влетает слева"), ("swoosh", PLATE_T[2] + 0.12, "плашка №3 влетает справа"),
         ("level_up", S(16), "«одна» — осталась одна вкладка"),
         ("swoosh", c[3], "склейка на «№1»"), ("fast_whoosh", S(18), "карточка ✗ «Сорок вкладок»"), ("level_up", S(21) - 0.05, "✓ «одно дело»"),
         ("swoosh", c[4], "склейка на курсовую"), ("keyboard_soft", S(22), "лишние вкладки лезут"), ("typing", S(25), "«Запиши» — пишется на стикер"),
         ("swoosh", c[6], "склейка на «№2»"), ("fast_whoosh", S(29), "карточка ✗ «весь вечер»"), ("oof", S(33), "«вечер» — зачёркнуто"),
         ("swoosh", c[7], "склейка на таймер"), ("keyboard_soft", S(35), "«таймер» — запуск отсчёта"), ("fast_glitch", S(40) - 0.02, "штамп «НАЧАЛ» на «начни»"),
         ("swoosh", c[8], "склейка на «№3», Дима один"), ("oof", S(45), "«одиночку» — красный крест"),
         ("swoosh_deep", S(46) + 0.12, "кот запрыгивает рядом"), ("level_up", S(50), "«проще» — зелёная галочка"),
         ("swoosh", c[10], "склейка на комментарии"), ("typing", S(52) - 0.12, "«КОТ» печатается в поле"),
         ("fast_whoosh", c[11], "сорок вкладок высыпали"), ("swoosh", S(56) - 0.05, "«стали» — вкладки слетаются в одну"), ("level_up", S(57) + 0.04, "«одним» — карточка ✓ «Одно закрытое дело»"),
         ("swoosh", c[12], "склейка в комнату, анонс второй части"), ("fast_whoosh", S(59) + 0.15, "вкладок стало 1"),
         ("level_up", S(61), "«сделал» — СДЕЛАНО 1 зелёным"), ("fast_whoosh", c[13], "склейка ближе, «покажу во второй части»"),
         ("riser", S(66), "нарастание к анонсу: пик на «второй»"), ("fast_glitch", S(66) + 0.02, "плашка «ЧАСТЬ 2 →» встаёт с ударом")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
