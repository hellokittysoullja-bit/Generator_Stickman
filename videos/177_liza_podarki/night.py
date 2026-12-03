"""Рилс 177 «Подарки 31 декабря» — Лиза от первого лица (batch_10.md). frame(t) → SVG 1080×1920.

Хук: якорь «31 ДЕКАБРЯ / 21:00 / ПОДАРКОВ НЕТ» кеглем 110 с кадра 0; Лиза бежит по торговому центру мимо полок,
гирлянда мигает, часы на стене перещёлкивают на 21:00, влёт hook_cam на «девять». Дальше: пустой список подарков с
красным «0»; склейки 0,6–1 с — носки маме, свечка коллеге, опять носки «×2»; листки декабря летят, год за годом;
календарь без слова «заранее» и лупа; пять имён в списке и неделя с подарком на каждый день; ёлка с подарками к 20-му,
носок перечёркнут; «КОТ»; петля — 31-е, 21:00, Лиза дома с мандаринами.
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
lz.PARALLAX = 900                              # фон едет сильнее: сцены дома спокойные
sr.JUMP_Z = 1.0                                # толчок-склейка сдвигом вбок, без отхода: Лиза не мельчает ниже 45 %
sr.JUMP_DX = 25                                # сдвиг толчка вдвое меньше: панель не подходит к краю
F = sr.find
L = sr.line_start
S, E = sr.S, sr.E
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("девять")) + 0.05, 3)
HY = 620
T_ANCHOR = E(sr.line_end(1)) + 0.2
BOX = [RED, "#3d5fe0", GREEN, ORANGE, "#b04ad9", YEL]
NAMES5 = ["Мама", "Папа", "Оля", "Аня", "Катя"]


def C(i):
    return S(i) - 0.06


def garland(t, y=90, x0=-300, x1=1400):
    o = [f'<path d="M{x0},{y} Q{(x0 + x1) / 4},{y + 70} {(x0 + x1) / 2},{y} T{x1},{y}" stroke="#1a2a1a" stroke-width="6" fill="none"/>']
    for k in range(22):
        x = x0 + (x1 - x0) * k / 21
        yy = y + 30 * math.sin(math.pi * 2 * (k / 21) * 2) * -1 + 20
        on = 0.35 + 0.65 * (math.sin(t * 6 + k * 1.7) > 0)
        o.append(f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="14" fill="{[RED, YEL, GREEN, "#8fc2ff"][k % 4]}" opacity="{on:.2f}"/>')
    return "".join(o)


def mall(t, empty=0.0):
    """Торговый центр: стена, полки с коробками (empty 0…1 — полки пустеют), гирлянда мигает; едет параллаксом."""
    px = 400 * (sr._PAR["u"] - 0.5) * sr._PAR["dir"]
    r = random.Random(5)
    o = [f'<g transform="translate({px:.1f} 0)">', '<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="#2a2350"/>',
         sr.wall_light(), '<rect x="-1500" y="1150" width="4080" height="900" fill="#1b1638"/>']
    for row in range(3):
        y = 560 + row * 220
        o.append(f'<rect x="-400" y="{y}" width="1900" height="18" rx="6" fill="#4a4070"/>')
        for k in range(16):
            if r.random() < empty:
                continue
            x = -360 + k * 118
            h = r.randint(70, 140)
            o.append(f'<rect x="{x}" y="{y - h}" width="96" height="{h}" rx="8" fill="{BOX[(k + row) % 6]}" opacity=".85"/>'
                     f'<rect x="{x + 42}" y="{y - h}" width="12" height="{h}" fill="#ffffff" opacity=".5"/>')
    o.append(garland(t))
    o.append('</g>')
    return "".join(o)


def wall_clock(x, y, t, text, col="#ffffff", flip=0.0):
    sc = 1 + 0.15 * flip
    return (f'<g data-ck="panel" data-n="wclock" transform="translate({x} {y}) scale({sc:.3f})"><rect x="-150" y="-70" width="300" height="140" rx="26" fill="#0c0e16" '
            f'stroke="#3a4a80" stroke-width="8"/>' + txt(0, 32, text, 92, col, 900) + '</g>')


def p_hook(t, t0, t1):
    """Кадр 0: Лиза бежит по торговому центру, полки мелькают, часы перещёлкивают 20:5x → 21:00 на «девять»."""
    m = 52 + int(8 * clamp(t / (HOOK_HIT - 0.05)))
    tm = "21:00" if t >= HOOK_HIT else f"20:{min(59, m):02d}"
    speed = "".join(f'<rect x="{(900 - (t * 1600 + k * 260) % 1300):.0f}" y="{500 + k * 90}" width="160" height="10" rx="5" fill="#cfe0ff" opacity=".35"/>'
                    for k in range(8))
    o = [sr.defs(), mall(t), speed, wall_clock(800, 560, t, tm, RED if t >= HOOK_HIT else "#ffffff", bump(t, HOOK_HIT, 0.4)),
         lz.liza(330 + 10 * math.sin(t * 6), HY, 1.3, t, "panic", "walk", look=(0.9, 0.0), seed=1.0, shade=0.42, walk=t * 3.2, talk=lz.talk(t))]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, HY - 127 * 1.3 - 5)


def gift_list(x, y, w, h, t, names, shown, done=(), title="ПОДАРКИ", name="glist", zero=None):
    """Лист подарков на панели: заголовок, имена (shown(k) → 0…1), галочки done[k]; zero — время красного «0»."""
    o = [f'<rect data-ck="panel" data-n="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="#f6f0e2"/>',
         txt(x + w / 2, y + 110, title, 64, "#24304f", 900)]
    for k, nm in enumerate(names):
        a = clamp(shown(k))
        if a <= 0:
            continue
        ry = y + 200 + k * 130
        o.append(f'<g opacity="{a:.2f}" transform="translate({-60 * (1 - ease_out(a)):.0f} 0)"><circle cx="{x + 60}" cy="{ry + 50}" r="14" fill="{BOX[k % 6]}"/>'
                 + txt(x + 100, ry + 70, nm, 60, "#24304f", 900, "start") + '</g>')
        d = done[k] if k < len(done) else 0.0
        if d > 0:
            o.append(sr.check_mark(x + w - 70, ry + 50, 34, d))
    if zero is not None:
        a = clamp(pop(t, zero, 0.3))
        if a > 0:
            o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2} {y + h / 2 + 40}) scale({1.5 - 0.5 * ease_out(a) + 0.08 * math.sin(t * 9):.3f})">'
                     + txt(0, 90, "0", 280, RED, 900) + '</g>')
    return "".join(o)


def wob(svg, t, amp=2.5, f=5.0, dy=10):
    """Панель покачивается и подпрыгивает: в кадре всегда что-то живёт."""
    x, y, w, h = PANEL
    return (f'<g transform="translate(0 {dy * math.sin(t * f * 1.3):.1f}) rotate({amp * math.sin(t * f):.2f} {x + w / 2} {y + h / 2})">' + svg + '</g>')


def p_none(t, t0, t1):
    """«а подарков нет ни одного!»: пустой список «ПОДАРКИ», на «ни одного» — огромный красный «0»."""
    x, y, w, h = PANEL
    y, h = y + 130, h - 150                               # лист ниже якоря хука: заголовок «ПОДАРКИ» не под надписью
    rows = "".join(f'<path d="M{x + 60},{y + 290 + k * 150} L{x + w - 60},{y + 290 + k * 150}" stroke="#c9c2b0" stroke-width="8" stroke-dasharray="22 16" '
                   f'stroke-dashoffset="{-t * 90:.0f}"/>'
                   + txt(x + w / 2 + 120 * math.sin(t * 3 + k * 2), y + 270 + k * 150 - 30 * abs(math.sin(t * 6 + k)), "?", 64, "#b7ae98", 900)
                   for k in range(3))
    pan = gift_list(x, y, w, h, t, [], lambda k: 0, zero=S(F("ни"))) + rows
    return lz.side(t, t0, t1, wob(pan, t, 3.5, 7.0, 14), "home", "shock", (0.7 * math.sin(t * 7), 0.3), (0.9, 1.02), 0.5, [(S(F("одного")), 0.06)], hero_y=620, fy=455,
                   hero_x=292 + 16 * math.sin(t * 9),
                   extra=sr.sweat(330, 470, t, 1.0))


def gift_card(x, y, w, h, t, t0, item, who, col):
    """Карточка покупки: что (рисунок) и кому (крупно), прилетает с поворотом."""
    a = ease_out(clamp((t - t0) / 0.3))
    o = [f'<g transform="translate({x + w / 2:.0f} {y + h / 2:.0f}) rotate({-12 * (1 - a) + 2 * math.sin(t * 6):.1f}) scale({0.7 + 0.3 * a:.3f}) translate({-x - w / 2:.0f} {-y - h / 2:.0f})">',
         f'<rect data-ck="panel" data-n="card{who}" x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="#f6f0e2"/>', item,
         f'<rect x="{x + 40}" y="{y + h - 220}" width="{w - 80}" height="150" rx="26" fill="{col}"/>', txt(x + w / 2, y + h - 120, who, 72, "#ffffff", 900), '</g>']
    return "".join(o)


def candle(x, y, s, t):
    fl = 1 + 0.15 * math.sin(t * 17)
    return (f'<g transform="translate({x} {y}) scale({s})"><rect x="-60" y="-40" width="120" height="240" rx="16" fill="#f2d6e8"/>'
            f'<path d="M0,-40 L0,-70" stroke="#14121a" stroke-width="6"/>'
            f'<path d="M0,{-70 - 80 * fl:.0f} C30,-110 22,-70 0,-70 C-22,-70 -30,-110 0,{-70 - 80 * fl:.0f} Z" fill="{ORANGE}"/></g>')


def p_buy(t, t0, t1, item, who, col, k):
    x, y, w, h = PANEL
    hit = t0 + 0.12
    card = gift_card(x + 20, y + 80, w - 40, h - 160, t, t0, item(x + w / 2, y + 420, t), who, col)
    return lz.side(t, t0, t1, card, "home_eve", ["smirk", "neutral", "tired"][k], (0.8, 0.2), [(0.9, 1.02), (1.02, 0.9), (0.9, 1.02)][k],
                   [0.5, -0.5, 0.5][k], [(hit + 0.15, 0.05)])


def socks2(x, y, t, two=False):
    o = lz.sock(x - (50 if two else 0), y, 1.3, -10 + 6 * math.sin(t * 7), "#ff7fb0")
    if two:
        o += lz.sock(x + 70, y + 30, 1.3, 12 + 6 * math.sin(t * 7 + 1), "#5b8cff")
        o += (f'<g transform="translate({x + 170} {y - 160}) rotate(12)"><circle r="70" fill="{RED}"/>' + txt(0, 24, "×2", 66, "#ffffff", 900) + '</g>')
    return o


def calendar(x, y, w, h, t, title, page_off=0.0, name="cal", mark=None, search=None):
    """Лист календаря декабря: заголовок, сетка дат (числа кеглем 52 — видно, что слова «заранее» нигде нет)."""
    cw = (w - 40) / 7
    o = [f'<rect data-ck="panel" data-n="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="#f6f0e2"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="150" rx="26" fill="{RED}"/>', txt(x + w / 2, y + 104, title, 64, "#ffffff", 900)]
    for d in range(1, 32):
        k = d + 2
        cx = x + 20 + (k % 7 + 0.5) * cw
        cy = y + 230 + (k // 7) * 120
        hl = d == mark
        if hl:
            o.append(f'<circle cx="{cx:.0f}" cy="{cy - 18:.0f}" r="44" fill="{GREEN}" opacity=".35"/>')
        o.append(txt(cx, cy, str(d), 52 if d < 10 else 46, RED if d == 31 else "#24304f", 900))
    if search is not None:
        mx, my = search
        o.append(f'<g transform="translate({mx:.0f} {my:.0f})"><circle r="70" fill="#ffffff" opacity=".25" stroke="#24304f" stroke-width="14"/>'
                 '<path d="M50,50 L120,120" stroke="#24304f" stroke-width="22" stroke-linecap="round"/></g>')
    return "".join(o)


def p_pages(t, t0, t1, year0):
    """«Каждый год клянусь купить заранее»: листки декабря срываются и улетают, год перещёлкивает."""
    x, y, w, h = PANEL
    o = []
    for k in range(4):
        st = t0 + 0.1 + k * 0.32
        v = clamp((t - st) / 0.5)
        if v >= 1:
            continue
        yr = year0 + k
        tr = (f'translate({700 * ease_io(v):.0f} {-300 * math.sin(math.pi * v) + 400 * v * v:.0f}) rotate({60 * v:.0f} {x + w / 2} {y + h / 2})'
              if v > 0 else "")
        cal = calendar(x, y + 40, w, h - 160, t, f"ДЕКАБРЬ {yr}", name=f"pg{yr}")
        if v > 0:
            cal = cal.replace('data-ck="panel" ', '')            # листок улетает за кадр по задумке
        o.insert(0, f'<g transform="{tr}" opacity="{1 - 0.6 * v:.2f}">' + cal + '</g>')
    return lz.side(t, t0, t1, "".join(o), "home_eve", "sad", (0.8, 0.2), (0.9, 1.02), 0.5, [(S(F("заранее")), 0.05)], head_drop=0.15)


def p_same(t, t0, t1):
    """«Каждый год одно и то же»: три года подряд одинаковая картинка — 31-е обведено красным, по кругу."""
    x, y, w, h = PANEL
    yr = 2023 + int(clamp((t - t0) / max(0.3, t1 - t0)) * 2.99)
    pulse = 0.5 + 0.5 * math.sin(t * 10)
    cal = calendar(x, y + 40, w, h - 160, t, f"ДЕКАБРЬ {yr}", name="same")
    cw = (w - 40) / 7
    ring = (f'<circle cx="{x + 20 + (33 % 7 + 0.5) * cw:.0f}" cy="{y + 40 + 230 + (33 // 7) * 120 - 18:.0f}" r="{52 + 8 * pulse:.0f}" fill="none" '
            f'stroke="{RED}" stroke-width="10"/>')
    return lz.side(t, t0, t1, wob(cal + ring, t), "home_eve", "tired", (0.8, 0.3), (1.02, 0.9), -0.5, [(S(F("же")), 0.05)])


def p_search(t, t0, t1):
    """«„Заранее“ не написано в календаре»: лупа бегает по датам — слова нигде нет."""
    x, y, w, h = PANEL
    mx = x + 120 + (w - 240) * (0.5 + 0.5 * math.sin(t * 4))
    my = y + 400 + 300 * (0.5 + 0.5 * math.sin(t * 2.7))
    return lz.side(t, t0, t1, wob(calendar(x, y + 40, w, h - 160, t, "ДЕКАБРЬ", name="search", search=(mx, my)), t), "home", "curious", (0.8, 0.4),
                   (0.9, 1.02), 0.5, [(S(F("календаре")), 0.05)])


def p_never(t, t0, t1):
    """«вот его и не бывает»: календарь, по нему красный крест."""
    x, y, w, h = PANEL
    a = ease_out(clamp((t - S(F("не", 2))) / 0.3))
    cr = (f'<path d="M{x + 60},{y + 200} L{x + 60 + (w - 120) * a:.0f},{y + 200 + (h - 400) * a:.0f}" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>'
          + (f'<path d="M{x + w - 60},{y + 200} L{x + w - 60 - (w - 120) * a:.0f},{y + 200 + (h - 400) * a:.0f}" stroke="{RED}" stroke-width="22" stroke-linecap="round"/>' if a > 0 else ""))
    return lz.side(t, t0, t1, wob(calendar(x, y + 40, w, h - 160, t, "ДЕКАБРЬ", name="never") + (cr if a > 0 else ""), t, 3.0, 6.0), "home", "sad", (0.8, 0.3),
                   (1.02, 0.9), -0.5, [(S(F("бывает")), 0.06)])


def p_names(t, t0, t1):
    """«Теперь сегодня пишу пять имён»: в лист по одному вписываются пять имён; рука с ручкой."""
    x, y, w, h = PANEL
    tp = S(F("пять"))
    pan = gift_list(x, y, w, h, t, NAMES5, lambda k: (t - (tp - 0.3) - 0.16 * k) / 0.2, name="names")
    hands = [(-150, 430), (200 + 30 * math.sin(t * 14), 300)]
    return lz.side(t, t0, t1, wob(pan, t), "home_morn", "focused", (0.8, 0.4), (0.9, 1.02), 0.5, [(S(F("имён")), 0.06)], pose="hands", hands=hands)


def p_week(t, t0, t1):
    """«И одному человеку один подарок в день»: неделя, каждый день вспыхивает подарок, рядом имя."""
    x, y, w, h = PANEL
    t1_ = S(F("день"))
    pops = [t0 + 0.2 + k * max(0.12, (t1_ - t0 - 0.2) / 5) for k in range(5)] + [None, None]
    ws = sr.week_strip(x + 20, y + 140, w - 40, t, ["v"] * 5 + [None, None], size=52, pops=pops)
    gifts = []
    for k in range(5):
        a = clamp(pop(t, pops[k], 0.3))
        if a <= 0:
            continue
        gy = y + 520 + k * 100
        gifts.append(f'<g opacity="{a:.2f}" transform="translate({-80 * (1 - ease_out(a)):.0f} 0)">'
                     f'<rect x="{x + 40}" y="{gy - 40}" width="70" height="70" rx="10" fill="{BOX[k]}"/><rect x="{x + 70}" y="{gy - 40}" width="10" height="70" fill="#ffffff"/>'
                     + txt(x + 140, gy + 18, NAMES5[k], 56, "#ffffff", 900, "start") + '</g>')
    return lz.side(t, t0, t1, wob(ws + "".join(gifts), t), "home_morn", "smirk", (0.8, 0.2), (1.02, 0.9), -0.5, [(S(F("подарок")), 0.05), (t1_, 0.05)])


def tree(x, y, s, t, lights=1.0):
    o = [f'<g transform="translate({x} {y}) scale({s})"><rect x="-26" y="0" width="52" height="80" fill="#6b4f2a"/>']
    for k, (w_, y_) in enumerate([(300, 0), (240, -150), (170, -290)]):
        o.append(f'<path d="M{-w_ / 2},{y_} L0,{y_ - 220} L{w_ / 2},{y_} Z" fill="#1f8a5a"/>')
    for k in range(10):
        a = lights * (0.4 + 0.6 * (math.sin(t * 6 + k * 2.3) > 0))
        o.append(f'<circle cx="{(k * 53) % 200 - 100}" cy="{-40 - k * 42}" r="12" fill="{[RED, YEL, "#8fc2ff"][k % 3]}" opacity="{a:.2f}"/>')
    o.append(sr.star(0, -520, 40, YEL, t * 40))
    o.append('</g>')
    return "".join(o)


def p_tree(t, t0, t1):
    """«К двадцатому всё куплено»: ёлка, под ней коробки выпрыгивают по одной, листок календаря «20»."""
    x, y, w, h = PANEL
    o = [tree(x + w / 2, y + 760, 1.05, t)]
    for k in range(5):
        a = clamp(pop(t, t0 + 0.15 + k * 0.14, 0.3))
        if a > 0:
            bx = x + 60 + k * 90
            o.append(f'<g transform="translate(0 {-120 * (1 - ease_out(a)):.0f})" opacity="{a:.2f}"><rect x="{bx}" y="{y + 840}" width="90" height="90" rx="10" fill="{BOX[k]}"/>'
                     f'<rect x="{bx + 38}" y="{y + 840}" width="14" height="90" fill="#ffffff"/></g>')
    d = clamp(pop(t, S(F("двадцатому")), 0.3))
    o.append(f'<g data-ck="panel" data-n="d20" opacity="{d:.2f}" transform="translate({x + w - 90} {y + 120}) rotate(8)"><rect x="-80" y="-80" width="160" height="170" rx="20" fill="#f6f0e2"/>'
             f'<rect x="-80" y="-80" width="160" height="50" rx="20" fill="{RED}"/>' + txt(0, 66, "20", 92, "#24304f", 900) + '</g>')
    return lz.side(t, t0, t1, "".join(o), "home_morn", "smirk", (0.8, 0.3), (0.9, 1.02), 0.5, [(S(F("куплено")), 0.06)])


def p_nosocks(t, t0, t1):
    """«И это не носки»: носок выкатывается — и его перечёркивает, подарки сияют."""
    x, y, w, h = PANEL
    tn = S(F("носки", 2))
    a = ease_out(clamp((t - tn) / 0.3))
    o = [tree(x + w / 2, y + 760, 1.05, t), "".join(f'<rect x="{x + 60 + k * 90}" y="{y + 840}" width="90" height="90" rx="10" fill="{BOX[k]}"/>' for k in range(5)),
         lz.sock(x + w / 2, y + 380, 1.4, 8 * math.sin(t * 6), "#ff7fb0")]
    if a > 0:
        o.append(f'<circle cx="{x + w / 2}" cy="{y + 380}" r="190" fill="none" stroke="{RED}" stroke-width="20" opacity="{a:.2f}"/>'
                 f'<path d="M{x + w / 2 - 134},{y + 514} L{x + w / 2 - 134 + 268 * a:.0f},{y + 514 - 268 * a:.0f}" stroke="{RED}" stroke-width="20" stroke-linecap="round"/>')
    return lz.side(t, t0, t1, "".join(o), "home_morn", "smirk", (0.8, 0.3), (1.02, 0.9), -0.5, [(tn, 0.06)], extra=sr.confetti(t, tn + 0.1, 50))


def mandarin(x, y, s, t, peeled=0.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><circle r="60" fill="{ORANGE}"/><circle cx="-18" cy="-18" r="14" fill="#ffd0a0" opacity=".7"/>'
            f'<path d="M0,-58 q14,-26 34,-24" stroke="#1f8a5a" stroke-width="10" fill="none" stroke-linecap="round"/></g>')


def p_loop(t, t0, t1):
    """Петля: «Тридцать первое. Девять вечера. Я ем мандарины.» — дома, часы 21:00, ёлка с подарками, Лиза ест мандарин."""
    x, y, w, h = PANEL
    tm = S(F("мандарины"))
    hop = [40 * max(0.0, math.sin(t * 7 - k * 0.9)) for k in range(5)]
    tx, ty = x + w / 2 + 40, y + 760
    halo = f'<circle cx="{tx}" cy="{ty - 300}" r="{330 + 60 * math.sin(t * 5):.0f}" fill="{YEL}" opacity="{0.10 + 0.05 * math.sin(t * 5):.2f}"/>'
    o = [halo, f'<g transform="rotate({4 * math.sin(t * 3.3):.1f} {tx} {ty + 80})">' + tree(tx, ty, 1.05, t) + '</g>',
         "".join(f'<rect x="{x + 80 + k * 90}" y="{y + 840 - hop[k]:.0f}" width="90" height="90" rx="10" fill="{BOX[k]}"/>'
                                                       f'<rect x="{x + 118 + k * 90}" y="{y + 840 - hop[k]:.0f}" width="14" height="90" fill="#ffffff"/>' for k in range(5)),
         wall_clock(x + w / 2 + 40, y + 60, t, "21:00", GREEN, bump(t, S(F("Девять")), 0.4))]
    bite = abs(math.sin(t * 6)) * (t > tm - 0.2)
    hands = [(-150, 430), (60 + 30 * bite, 140 - 40 * bite)]
    hx = 280 + 6 * math.sin(t * 5.1)
    ph = (t * 1.4) % 1.0                                   # мандарин подлетает из руки и падает обратно
    mand = mandarin(hx + (60 + 30 * bite) * 1.3, 590 + (140 - 40 * bite) * 1.3 - 40 - 260 * math.sin(math.pi * ph), 0.8, t)
    pile = "".join(mandarin(x + 70 + k * 70, 1260 - (k % 2) * 40 - 30 * abs(math.sin(t * 5 + k * 1.3)), 0.7, t) for k in range(4))
    return lz.side(t, t0, t1, wob("".join(o), t, 2.0, 4.0) + pile, "home", "smirk", (0.3, 0.2), (0.9, 1.02), -0.3, [(S(F("Тридцать", 2)), 0.05), (tm, 0.05)],
                   pose="hands", hands=hands, extra=mand + sr.confetti(t, tm + 0.2, 50))


def _plan():
    return [
        (0.0, C(F("а"))), (C(F("а")), C(L(2))), (C(L(2)), C(F("Свечка"))), (C(F("Свечка")), C(F("Опять"))), (C(F("Опять")), C(L(3))),
        (C(L(3)), C(F("Каждый", 2))), (C(F("Каждый", 2)), C(L(4))), (C(L(4)), C(F("вот"))), (C(F("вот")), C(L(5))),
        (C(L(5)), C(F("И"))), (C(F("И")), C(L(6))), (C(L(6)), C(F("И", 2))), (C(F("И", 2)), C(L(7))), (C(L(7)), C(L(8))), (C(L(8)), DURATION)]


FNS = [p_hook, p_none,
       lambda t, a, b: p_buy(t, a, b, lambda cx, cy, tt: socks2(cx, cy, tt), "МАМЕ", "#ff7fb0", 0),
       lambda t, a, b: p_buy(t, a, b, lambda cx, cy, tt: candle(cx, cy, 1.4, tt), "КОЛЛЕГЕ", "#3d5fe0", 1),
       lambda t, a, b: p_buy(t, a, b, lambda cx, cy, tt: socks2(cx, cy, tt, True), "ОПЯТЬ", RED, 2),
       lambda t, a, b: p_pages(t, a, b, 2022), p_same, p_search, p_never, p_names, p_week, p_tree, p_nosocks,
       lambda t, a, b: lz.kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), "home_morn", beats=(S(F("записать")), S(F("имён", 2)))), p_loop]
PLAN = [(a, b, fn) for (a, b), fn in zip(_plan(), FNS)]
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Тридцать"): ORANGE, F("девять"): RED, F("одного"): RED, F("маме"): ORANGE, F("коллеге"): ORANGE, F("Опять"): RED,
        F("заранее"): ORANGE, F("же"): RED, F("бывает"): RED, F("пять"): GREEN, F("день"): GREEN, F("куплено"): GREEN, F("носки", 2): RED,
        F("КОТ"): ORANGE, F("пять", 2): GREEN, F("мандарины"): ORANGE}
SUBS = lz.no_solo(sr.chunks(DURATION, KEYS, solo=True))


def overlay(t):
    return sr.anchor(t, [[("31 ДЕКАБРЯ", "#ffffff")], [("21:00", ORANGE)], [("ПОДАРКОВ НЕТ", RED)]], E(sr.line_end(1)),
                     hits=(HOOK_HIT,), y0=156, size=110, dy=110)


JUMPS = sr.jump_cuts(PLAN)
JUMPS.pop(1, None)
JUMPS[len(PLAN) - 2] = [S(F("сегодня", 2)) - 0.06]
JUMPS[len(PLAN) - 1] = [S(F("Девять")) - 0.06, S(F("Я")) - 0.06]
_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay, JUMPS)


def frame(t):
    """Под якорем хука тряска камеры слабее: макушка Лизы не заходит под якорь и не опускается ниже 45 % кадра."""
    sr.SHAKE = 1.3 if t < T_ANCHOR else 2.6 - 0.6 * max(0.0, min(1.0, (t - 9.2 + 0.3) / 0.3, (9.8 + 0.3 - t) / 0.3))
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "шаги бегом"), ("keyboard_soft", 0.55, "шаги"),
         ("fast_glitch", HOOK_HIT, "«девять» — часы 21:00, удар камерой"), ("riser", S(F("одного")), "интрига с 0 с: пик на «ни одного»"),
         ("swoosh", c[0], "склейка: пустой список"), ("shock", S(F("ни")) + 0.05, "красный «0»"),
         ("fast_whoosh", c[1], "носки маме"), ("keyboard_soft", c[1] + 0.2, "карточка шлёп"),
         ("swoosh", c[2], "свечка коллеге"), ("keyboard_soft", c[2] + 0.2, "карточка шлёп"),
         ("fast_whoosh", c[3], "опять носки"), ("oof", c[3] + 0.35, "«×2»"),
         ("swoosh_deep", c[4], "листки декабря"), ("typing", c[4] + 0.2, "листки срываются"), ("keyboard_soft", c[4] + 0.6, "листок"),
         ("fast_whoosh", c[5], "год за годом"), ("fast_glitch", S(F("же")), "31-е обведено"),
         ("swoosh", c[6], "лупа по календарю"), ("typing", c[6] + 0.2, "ищет"),
         ("swoosh_deep", c[7], "крест"), ("shock", S(F("не", 2)), "крест на календаре"),
         ("fast_whoosh", c[8], "утро: пять имён"), ("typing", S(F("пять")) - 0.2, "имена вписываются"), ("level_up", S(F("имён")), "пять имён"),
         ("swoosh", c[9], "неделя"), ("keyboard_soft", c[9] + 0.25, "подарок"), ("keyboard_soft", c[9] + 0.7, "подарок"), ("level_up", S(F("день")), "подарок в день"),
         ("swoosh_deep", c[10], "ёлка"), ("typing", c[10] + 0.2, "коробки выпрыгивают"), ("level_up", S(F("куплено")), "всё куплено"),
         ("fast_whoosh", c[11], "носок"), ("oof", S(F("носки", 2)), "носок перечёркнут"),
         ("swoosh", c[12], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("level_up", S(F("записать")), "сердечки всплывают"), ("keyboard_soft", S(F("имён", 2)), "кот запрыгнул"),
         ("fast_whoosh", c[13], "петля: 31-е дома"), ("keyboard_soft", S(F("Девять")), "часы 21:00"), ("level_up", S(F("мандарины")), "мандарин, конфетти")]
    for j in sorted(x for js in JUMPS.values() for x in js):       # толчок камеры внутри длинного плана — свой звук, если рядом тихо
        if min(abs(a - j) for _, a, _ in s) > 0.5:
            s.append(("swoosh", j, "толчок камеры"))
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
