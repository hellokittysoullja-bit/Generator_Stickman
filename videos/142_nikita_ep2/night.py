"""Рилс 142 «Никита. Часть 2 — Что Никита узнал» (формат части 1, videos/141_nikita_ep1). Сценарий —
videos/nikita_common/series_2_4.md, дословно; общее для частей — videos/nikita_common/series.py. frame(t) → SVG 1080×1920.

Хук: якорь «ОДНО СЛОВО» кеглем 130 с кадра 0 до конца первой фразы, Никита в кровати держит телефон экраном к нам —
размытое слово проясняется в «СДВГ»; влёт hook_cam (правила 28–29), удар на «слово». Дальше — смех и мальчик на парте в
мыслях, статья про взрослых с галочками, «не ленивый?», зачёркнутый «сам себе диагноз», три вещи (блокнот, стёртое
«ЛЕНИВЫЙ», запись в календаре), «КОТ», неделя до приёма и будильник; «ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» → «ЧАСТЬ 3».
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, cam, check_mark, clamp, cross_mark, defs, dust, ease_io, ease_out,  # noqa: E402
                    face, nikita, phone, pop, prog, ptext, rays, side, star, txt)

sr.setup(HERE)
F = sr.find
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 2.6, 2)
HOOK_HIT = round(S(F("слово")) + 0.1, 3)


def C(i):
    return S(i) - 0.06


def scr_word(x, y, w, h, t):
    """Экран статьи: строки-заглушки, «Это называется», слово из размытого проясняется в «СДВГ» к «поверил»."""
    clear = ease_io(prog(t, 0.15, S(F("поверил")) - 0.15))
    bl = 18 * (1 - clear)
    size = 112
    o = [f'<filter id="wb" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="{bl:.2f}"/></filter>']
    for k in range(3):
        o.append(f'<rect x="{x + 40}" y="{y + 110 + k * 40}" width="{w - 110 - k * 60}" height="18" rx="9" fill="#3a4260"/>')
    o.append(ptext(x + 40, y + 290, w - 80, "Это называется", 44, "#cfd6ea", 800, "middle")[0])
    pul = 1 + 0.05 * math.sin(t * 6) + 0.12 * bump(t, HOOK_HIT, 0.4)
    o.append(f'<g transform="translate({x + w / 2:.0f} {y + 420:.0f}) scale({pul:.3f})"><ellipse rx="170" ry="80" fill="url(#oglow)" opacity="{0.5 + 0.5 * clear:.2f}"/>'
             f'<g filter="url(#wb)">' + txt(0, 40, "СДВГ", size, ORANGE, 900) + '</g></g>')
    return "".join(o)


def p_hook(t, t0, t1):
    s, cy = 1.6, 690
    o = [defs(), sr.bedroom(t, False, 0.5), dust(t, 22, 1),
         nikita(540, cy, s, t, "curious" if t < S(F("не")) else "shock", "hands", look=(0.0, 0.9), seed=2.0, hands=[(-125, 231), (125, 231)],
                light=("#cfe0ff", 0.14), shade=0.45),
         sr.blanket(t, 1300)]
    o.append(phone(350, 790, 380, 560, t, scr_word(350, 790, 380, 560, t), glow=1.0))
    for sd in (-1, 1):
        o.append(f'<circle cx="{540 + sd * 200}" cy="{1060 + 6 * math.sin(t * 8 + sd)}" r="40" fill="#e9c2a0"/>')
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def p_disbelief(t, t0, t1):
    """«не поверил»: лицо крупно в оранжевом свете слова, глаза расширяются, голова мотается «нет»."""
    shake = 10 * math.sin(t * 18) * clamp((t - t0) / 0.2)
    return face(t, t0, t1, "wide", (0.0, 0.6), sr.ORANGE, 0.2, z=(1.0, 1.18), punches=[(S(F("поверил")), 0.06)],
                extra_back=rays(540, 600, t, ORANGE, 0.12), s=2.7, cx=540 + shake, cy=720, dx=-0.5)


def p_laugh(t, t0, t1):
    """«СДВГ?»: Никита смеётся, отмахивается рукой."""
    wave = 30 * math.sin(t * 14)
    return face(t, t0, t1, "smirk", (0.3, 0.0), spk="k", z=(1.12, 1.0), punches=[(S(F("СДВГ")), 0.06)], s=2.3, cy=760, dx=0.6,
                pose="hands", hands=[(-160, 300), (190, 60 + wave)], extra=_hah(t, t0))


def _hah(t, t0):
    o = []
    for k, (x, y) in enumerate([(860, 300), (930, 470), (820, 620)]):
        a = clamp(pop(t, t0 + 0.1 + k * 0.12, 0.25))
        if a > 0:
            o.append(f'<g transform="translate({x} {y + 10 * math.sin(t * 9 + k)}) scale({a:.2f}) rotate({-12 + 8 * k})">' +
                     txt(0, 0, "ха", 72, "#ffd24a", 900, extra='stroke="#070b18" stroke-width="10" paint-order="stroke"') + '</g>')
    return "".join(o)


def classroom(x, y, w, h, t, t0, run=0.0):
    """Мысль Никиты: класс, доска, парты; мальчик бегает по парте (run — фаза бега), учительский стол сбоку."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#d9e4f2"/>',
         f'<rect x="{x + 40}" y="{y + 50}" width="{w - 80}" height="{h * 0.3:.0f}" rx="10" fill="#2f5a46"/>',
         f'<path d="M{x + 80},{y + 100} q40,-20 80,0 t80,0" stroke="#ffffff" stroke-width="6" fill="none" opacity=".6"/>',
         f'<rect x="{x}" y="{y + h * 0.78:.0f}" width="{w}" height="{h * 0.22:.0f}" fill="#b9a284"/>']
    for k in range(3):
        dx = x + 30 + k * (w - 60) / 3
        o.append(f'<rect x="{dx:.0f}" y="{y + h * 0.66:.0f}" width="{(w - 60) / 3 - 20:.0f}" height="26" rx="6" fill="#8a5a3a"/>'
                 f'<rect x="{dx + 14:.0f}" y="{y + h * 0.66 + 26:.0f}" width="12" height="{h * 0.14:.0f}" fill="#6b4a36"/>'
                 f'<rect x="{dx + (w - 60) / 3 - 46:.0f}" y="{y + h * 0.66 + 26:.0f}" width="12" height="{h * 0.14:.0f}" fill="#6b4a36"/>')
    px = x + 80 + (w - 160) * (0.5 + 0.5 * math.sin(run * 1.7))
    hop = 40 * abs(math.sin(run * 6))
    o.append(nikita(px, y + h * 0.66 - 0.36 * 880 - hop, 0.36, t, "smirk", "walk", look=(0.5, 0.0), seed=8, walk=run * 2.2, shade=0.2)
             .replace('data-ck="dima"', 'data-ck="kid"'))
    return "".join(o)


def p_thought(t, t0, t1, close=False):
    """«Это же у детей, которые бегают по классу»: Никита слева, облако мысли справа — мальчик носится по партам."""
    bx, by, bw, bh = (470, 300, 520, 640) if not close else (470, 290, 520, 660)
    a = clamp(pop(t, t0 + 0.05, 0.3)) if not close else 1.0
    inner = classroom(bx + 30, by + 30, bw - 60, bh - 60, t, t0, run=t * 1.4)
    bub = (f'<g opacity="{a:.2f}" transform="translate({bx + bw / 2} {by + bh / 2}) scale({0.6 + 0.4 * a:.3f}) translate({-bx - bw / 2} {-by - bh / 2})">'
           f'<circle cx="{bx - 20}" cy="{by + bh + 40}" r="22" fill="#e8eefc"/><circle cx="{bx - 70}" cy="{by + bh + 100}" r="14" fill="#e8eefc"/>'
           f'<rect data-ck="panel" data-n="bubble" x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="70" fill="#e8eefc"/>'
           f'<clipPath id="bubc"><rect x="{bx + 30}" y="{by + 30}" width="{bw - 60}" height="{bh - 60}" rx="46"/></clipPath>'
           f'<g clip-path="url(#bubc)">{inner}</g></g>')
    o = [defs(), sr.bedroom(t, False, 0.3), dust(t, 18, 5),
         nikita(262 + 6 * math.sin(t * 5), 600, 1.3, t, "smirk", "stand", look=(0.8, -0.3), seed=3.0, shade=0.45, talk=sr.talk(t, "k")), bub]
    z = (0.84, 0.98) if not close else (0.96, 0.82)
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 if not close else -0.3, punches=[(S(F("бегают")), 0.04)], zmin=0.16)


ADULT = ["Опоздания", "Теряет ключи", "Сто вкладок"]
ADULT_T = [S(F("опоздания")), S(F("ключи")), S(F("вкладок")) - 0.1]


def scr_adults(x, y, w, h, t, t0):
    a = clamp(pop(t, S(F("взрослых")) - 0.1, 0.3))
    o = [txt(x + w / 2, y + 150, "СДВГ", 72, ORANGE, 900),
         f'<g opacity="{a:.2f}">' + ptext(x + 30, y + 225, w - 60, "у взрослых", 54, "#ffffff", 900, "middle")[0] + '</g>']
    for k, it in enumerate(ADULT):
        ty = y + 360 + k * 170
        v = clamp((t - ADULT_T[k]) / 0.2)
        o.append(f'<rect x="{x + 30}" y="{ty - 70}" width="{w - 60}" height="140" rx="28" fill="{"#173426" if v > 0.5 else "#1f2436"}"/>')
        o.append(f'<circle cx="{x + 96}" cy="{ty}" r="38" fill="#5d6580" opacity=".5"/>' + check_mark(x + 96, ty, 38, v))
        o.append(ptext(x + 155, ty + 16, w - 210, it, 46, "#ffffff" if v > 0.5 else "#9aa3bd", 800)[0])
    return "".join(o)


TABS = ["#3d5fe0", "#ff8a1f", "#3ddc84", "#ff3b3b", "#b04ad9"]


def p_tabs(t, t0, t1):
    """«сто вкладок»: Никита крупно, вокруг головы разлетаются вкладки."""
    n = int(clamp((t - t0) / 0.7) * 20)
    r = random.Random(5)
    o = []
    for k in range(n):
        ang = r.uniform(-3.0, -0.15)
        rad = r.uniform(360, 560) + 40 * clamp((t - t0) / 0.9)
        x, y = 540 + rad * math.cos(ang) * 1.05, 800 + rad * math.sin(ang) * 0.9
        col = r.choice(TABS)
        o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({r.uniform(-20, 20) + 6 * math.sin(t * 5 + k):.0f})">'
                 f'<rect x="-80" y="-34" width="160" height="68" rx="14" fill="#1c2236" stroke="{col}" stroke-width="6"/>'
                 f'<rect x="-62" y="-10" width="{r.randint(50, 110)}" height="18" rx="9" fill="{col}"/></g>')
    return face(t, t0, t1, "shock", (0.0, 0.0), z=(1.14, 0.98), punches=[(S(F("вкладок")), 0.06)], extra_back="".join(o),
                s=2.5, cy=780, dx=-0.5)


def p_notlazy(t, t0, t1):
    """«То есть я не ленивый?»: крупно лицо, глаза блестят (искры у глаз), зелёный свет."""
    o = []
    for k, (x, y) in enumerate([(380, 520), (700, 500), (330, 660), (760, 650)]):
        sc = 0.6 + 0.4 * abs(math.sin(t * 5 + k))
        o.append(star(x, y, 34 * sc * clamp((t - t0 - 0.1 * k) / 0.2), "#ffffff", 20 * t))
    return face(t, t0, t1, "wide", (0.0, 0.1), GREEN, 0.14, spk="k", z=(1.0, 1.2), punches=[(S(F("ленивый")), 0.07)],
                extra="".join(o), extra_back=rays(540, 600, t, GREEN, 0.12), s=3.0, cy=700)


def scr_selfdiag(x, y, w, h, t, t0):
    """«Статья диагноз не ставит»: карточка «Сам себе диагноз» перечёркивается красным на «не ставит»."""
    u = clamp((t - S(F("ставит")) + 0.15) / 0.3)
    o = [txt(x + w / 2, y + 150, "Статья", 52, "#aab3cc", 800)]
    cy = y + 260
    o.append(f'<rect x="{x + 30}" y="{cy}" width="{w - 60}" height="300" rx="30" fill="#2a1d2a" stroke="{RED}" stroke-opacity="{0.3 + 0.7 * u:.2f}" stroke-width="6"/>')
    body, hh = ptext(x + 30, cy + 120, w - 60, "Поставил себе диагноз сам", 52, "#ffffff", 900, "middle")
    o.append(body)
    if u > 0:
        o.append(f'<path d="M{x + 60},{cy + 150} L{x + 60 + (w - 120) * u:.0f},{cy + 150 - 60 * u:.0f}" stroke="{RED}" stroke-width="14" stroke-linecap="round"/>')
    o.append(cross_mark(x + w / 2, cy + 470, 120, clamp(pop(t, S(F("ставит")), 0.25))))
    return "".join(o)


def scr_doctor(x, y, w, h, t, t0):
    """«Его ставит только врач»: врач в экране, зелёная галочка на «врач»."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#183a4a"/>',
         sr.person(x + w / 2, y + 380, 1.25, t, "doctor", nod=0.5 + 0.5 * math.sin(t * 6) * clamp(t - S(F("врач")))),
         f'<rect x="{x}" y="{y + h - 320}" width="{w}" height="320" fill="#14263a"/>',
         ptext(x + 30, y + h - 200, w - 60, "Только врач", 66, GREEN, 900, "middle")[0],
         check_mark(x + w - 110, y + 150, 60, clamp(pop(t, S(F("врач")), 0.3)))]
    return "".join(o)


def badge(t, n, t0):
    """Номер шага (1, 2, 3) — кружок слева сверху."""
    a = clamp(pop(t, t0, 0.3))
    if a <= 0:
        return ""
    sc = a * (1 + 0.12 * bump(t, t0 + 0.25, 0.3))
    return (f'<g data-ck="label" data-n="badge" transform="translate(130 165) scale({sc:.3f}) rotate({-8 + 4 * math.sin(t * 3):.1f})">'
            f'<circle r="66" fill="{ORANGE}" stroke="#070b18" stroke-width="8"/>' + txt(0, 34, str(n), 96, "#ffffff", 900) + '</g>')


def p_think(t, t0, t1):
    """«Поэтому Никита сделал»: Никита собирается, кулаки сжаты, решительный взгляд."""
    return face(t, t0, t1, "focused", (0.0, 0.0), ORANGE, 0.1, z=(1.12, 1.0), punches=[(S(F("сделал")), 0.04)], s=2.2, cy=760, dx=0.5,
                pose="hands", hands=[(-170, 330 + 10 * math.sin(t * 7)), (170, 330 - 10 * math.sin(t * 7))], extra_back=rays(540, 640, t, ORANGE, 0.08))


def p_three(t, t0, t1):
    """«Поэтому Никита сделал три вещи»: Никита поднимает руку, над ним по очереди встают кружки 1, 2, 3."""
    o = []
    for k in range(3):
        a = clamp(pop(t, S(F("три")) - 0.05 + k * 0.12, 0.25))
        if a > 0:
            x = 300 + k * 240
            o.append(f'<g transform="translate({x} 230) scale({a * (1 + 0.1 * bump(t, S(F("вещи")), 0.3)):.3f})">'
                     f'<circle r="76" fill="#1c2236" stroke="{ORANGE}" stroke-width="10"/>' + txt(0, 40, str(k + 1), 108, ORANGE, 900) + '</g>')
    lift = ease_out(prog(t, t0, 0.3))
    return face(t, t0, t1, "focused", (0.0, -0.4), ORANGE, 0.12, z=(1.12, 1.0), punches=[(S(F("три")), 0.05)], extra='<g data-ck="label" data-n="nums">' + "".join(o) + '</g>',
                s=1.9, cy=760, dx=0.4, pose="hands", hands=[(-150, 330), (200, 160 - 260 * lift)])


ITEMS = ["Опоздания", "Ключи", "Телефон", "Сто вкладок"]


def p_note(t, t0, t1, close=False):
    """«Записал всё, что мешает ему каждый день»: Никита пишет, блокнот справа — пункты дописываются."""
    w0 = S(F("Записал"))
    tk = [w0 + 0.15, S(F("мешает")), S(F("каждый")), S(F("день")) - 0.05]

    def shown(k):
        return (t - tk[k]) / 0.45
    nb = sr.notebook(450, 340, 530, 860, t, ITEMS, shown, title="МЕШАЕТ:")
    o = [defs(), sr.bedroom(t, False, 0.35), dust(t, 18, 9),
         nikita(262 + 4 * math.sin(t * 9), 600, 1.3, t, "focused", "hands", look=(0.8, 0.5), seed=4.0, shade=0.45,
                hands=[(-120, 420), (190, 380 + 14 * math.sin(t * 22))]), nb]
    z = (0.84, 1.02) if not close else (0.98, 0.82)
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 if not close else -0.3, punches=[(S(F("день")), 0.04)], zmin=0.16)


def p_erase(t, t0, t1):
    """«Перестал называть себя ленивым»: над головой «ЛЕНИВЫЙ», ластик стирает его на «ленивым»."""
    t_er = S(F("ленивым")) - 0.25
    return face(t, t0, t1, "neutral" if t < t_er + 0.6 else "smirk", (0.0, -0.6), "#cfe0ff", 0.12, z=(1.0, 1.12), punches=[(t_er + 0.6, 0.05)],
                extra=sr.lazy_word(560, 440, t, "erase", t_er, 120), s=1.9, cy=800, dx=-0.4)


def scr_book(x, y, w, h, t, t0):
    """«И записался к специалисту»: запись к врачу — неделя, понедельник следующей недели отмечается зелёным."""
    o = [ptext(x + 30, y + 150, w - 60, "Запись к врачу", 54, "#ffffff", 900, "middle")[0]]
    rec = S(F("специалисту"))
    o.append(f'<g transform="translate({x + 50} {y + 300}) scale({(w - 100) / 700:.3f})">' +
             sr.week_strip(0, 0, 700, t, ["rec", None, None, None, None, None, None], pops=[rec, None, None, None, None, None, None]) + '</g>')
    a = clamp(pop(t, rec + 0.15, 0.3))
    o.append(f'<g opacity="{a:.2f}"><rect x="{x + 40}" y="{y + 560}" width="{w - 80}" height="140" rx="70" fill="{GREEN}"/>'
             + txt(x + w / 2, y + 650, "Записан", 56, "#0c1a12", 900) + '</g>')
    return "".join(o)


def p_cat(t, t0, t1, close=False):
    """«годами считал себя ленивым»: Никита крупно, кот запрыгивает рядом и садится; close — ближе, кот трётся."""
    if close:
        return face(t, t0, t1, "smirk", (0.6, 0.4), "#cfe0ff", 0.14, z=(1.16, 1.0), punches=[(S(F("ленивым", 2)), 0.06)],
                    extra=sr.cat(640, 1030, 0.8, t, look=-1), s=1.9, cx=360, cy=700, dx=-0.5)
    a = clamp(pop(t, t0 + 0.1, 0.4))
    jump = 240 * (1 - a) + 20 * abs(math.sin(t * 7)) * a
    return face(t, t0, t1, "sad" if t < S(F("ленивым", 2)) else "smirk", (0.5, 0.3), "#cfe0ff", 0.14, z=(1.16, 1.0), punches=[(S(F("ленивым", 2)), 0.05)],
                extra=f'<g transform="translate(0 {jump:.0f})" opacity="{a:.2f}">' + sr.cat(620, 1020, 0.75, t, look=-1) + '</g>',
                s=1.6, cx=360, cy=660, dx=0.5)


def p_week(t, t0, t1):
    """«Но до приёма была ещё неделя»: неделя на стене, отметка ползёт по дням к понедельнику с записью."""
    k = min(6, int(clamp((t - S(F("неделя")) + 0.3) / 0.6) * 7))
    marks = ["v"] * 0 + [None] * 7
    wk = sr.week_strip(220, 250, 640, t, marks)
    hx = 220 + 640 / 7 * (k + 0.5)
    hl = f'<rect x="{hx - 42:.0f}" y="{320}" width="84" height="84" rx="14" fill="none" stroke="{ORANGE}" stroke-width="10"/>'
    o = [defs(), sr.bedroom(t, False, 0.3), dust(t, 18, 7),
         nikita(540 + 6 * math.sin(t * 4), 840, 1.2, t, "tired", "stand", look=(0.0, -0.8), seed=5.0, shade=0.5),
         '<g data-ck="panel" data-n="weekwall">' + wk + hl + '</g>']
    return cam("".join(o), t, t0, t1, 0.94, 1.06, fx=540, fy=700, dx=0.4, punches=[(S(F("неделя")), 0.05)], sy=700, zmin=0.12)


def p_morning(t, t0, t1, ring=False):
    """«А утром снова будильник…»: утро, Никита спит; на «будильник» — будильник звенит крупно, Никита вскакивает."""
    s, cy = 1.55, 700
    rg = clamp((t - S(F("будильник")) + 0.1) / 0.15) if ring else 0.0
    o = [defs(), sr.bedroom(t, True, 0.0), dust(t, 18, 15, "#ffd8b0", 0.5),
         nikita(420, cy + 40 * (1 - rg), s, t, "sleepy" if rg < 0.5 else "panic", "stand", look=(0.6, -0.2), seed=6.0, shade=0.4),
         sr.blanket(t, 1200, lift=0.3 * rg), sr.alarm_clock(820, 980, 1.3 + 0.3 * rg, t, ring=max(rg, 0.4 if ring else 0.0))]
    if rg > 0:
        o.append(sr.sweat(560, 470, t, 1.1))
    return cam("".join(o), t, t0, t1, 1.0 if not ring else 1.08, 1.16 if not ring else 0.92, fx=560, fy=520, dx=-0.5 if ring else 0.5,
               punches=[(S(F("будильник")), 0.08)] if ring else [], sy=520), {"flash": 0.3 * bump(t, S(F("будильник")), 0.5) if ring else 0.0}


def p_end(t, t0, t1, last=False):
    """Финал: тёмная спальня, будильник звенит, Никита в ужасе крупно; надписи сверху."""
    s, cy = 2.3, 830
    top = cy - 92 * s * 1.5
    o = [defs(), sr.bedroom(t, True, 0.0), '<rect x="-1500" y="-1500" width="4080" height="4400" fill="#000" opacity=".45"/>',
         sr.alarm_clock(730, 1060, 0.8, t, ring=1.0),
         nikita(480, cy, s, t, "panic" if not last else "tired", "stand", look=(0.6, 0.4), seed=12.0, light=(ORANGE, 0.12), shade=0.6)]
    return cam("".join(o), t, t0, t1, 1.0, 1.15, fx=480, fy=top, dx=0.6 if last else -0.6, punches=[(t0 + 0.05, 0.05)], sy=top + 6)


def _plan():
    L = sr.line_start
    pl = [
        (0.0, C(F("не")), p_hook),
        (C(F("не")), C(L(2)), p_disbelief),
        (C(L(2)), C(F("Это")), p_laugh),
        (C(F("Это")), C(F("которые")), p_thought),
        (C(F("которые")), C(L(3)), lambda t, a, b: p_thought(t, a, b, True)),
        (C(L(3)), C(F("Про")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_adults(x, y, w, h, t, a), "bed", "curious", (0.8, 0.3),
                                                    (0.82, 1.04), 0.4, [(S(F("взрослых")), 0.04)], glow=0.9)),
        (C(F("Про")), C(F("сто")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_adults(x, y, w, h, t, a), "bed", "shock", (0.8, 0.4),
                                                        (1.04, 0.84), -0.4, [(c, 0.035) for c in ADULT_T[:2]], glow=1.0, col=GREEN)),
        (C(F("сто")), C(L(4)), p_tabs),
        (C(L(4)), C(L(5)), p_notlazy),
        (C(L(5)), C(F("не", 3)), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_selfdiag(x, y, w, h, t, a), "bed", "sad", (0.8, 0.3),
                                                      (0.82, 1.04), 0.4, [], glow=0.9, col=RED)),
        (C(F("не", 3)), C(F("Его")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_selfdiag(x, y, w, h, t, a), "bed", "shock", (0.8, 0.3),
                                                          (1.04, 0.86), -0.4, [(S(F("ставит")), 0.05)], glow=1.0, col=RED)),
        (C(F("Его")), C(L(6)), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_doctor(x, y, w, h, t, a), "bed", "curious", (0.8, 0.3),
                                                    (1.04, 0.84), -0.4, [(S(F("врач")), 0.05)], glow=1.0, col=GREEN)),
        (C(L(6)), C(F("три")), p_think),
        (C(F("три")), C(F("Записал")), p_three),
        (C(F("Записал")), C(F("ему")), p_note),
        (C(F("ему")), C(L(7)), lambda t, a, b: p_note(t, a, b, True)),
        (C(L(7)), C(F("И")), p_erase),
        (C(F("И")), C(L(8)), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_book(x, y, w, h, t, a), "bed", "smirk", (0.8, 0.3),
                                                  (0.82, 1.04), 0.4, [(S(F("специалисту")), 0.05)], glow=1.0, col=GREEN)),
        (C(L(8)), C(F("годами")), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")))),
        (C(F("годами")), C(F("себя", 2)), p_cat),
        (C(F("себя", 2)), C(L(9)), lambda t, a, b: p_cat(t, a, b, True)),
        (C(L(9)), C(F("А")), p_week),
        (C(F("А")), C(F("будильник")), p_morning),
        (C(F("будильник")), E(LAST) + 0.06, lambda t, a, b: p_morning(t, a, b, True)),
        (E(LAST) + 0.06, E(LAST) + 1.3, p_end),
        (E(LAST) + 1.3, DURATION, lambda t, a, b: p_end(t, a, b, True)),
    ]
    return pl


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("слово"): ORANGE, F("поверил"): RED, F("СДВГ"): ORANGE, F("детей"): ORANGE, F("взрослых"): ORANGE, F("ключи"): RED,
        F("вкладок"): RED, F("ленивый"): GREEN, F("врач"): GREEN, F("три"): ORANGE, F("мешает"): RED, F("ленивым"): RED,
        F("специалисту"): GREEN, F("КОТ"): ORANGE, F("ленивым", 2): RED, F("неделя"): ORANGE, F("будильник"): RED}
SUBS = sr.chunks(DURATION, KEYS)
STEP = {1: F("Записал"), 2: sr.line_start(7), 3: F("И")}


def overlay(t):
    o = [sr.anchor(t, [[("ОДНО ", ORANGE), ("СЛОВО", "#ffffff")]], E(sr.line_end(1)), hits=(HOOK_HIT, S(F("поверил"))), y0=230, size=130)]
    for n, i in STEP.items():
        nxt = STEP.get(n + 1)
        if S(i) - 0.06 <= t < (S(nxt) - 0.06 if nxt else C(sr.line_start(8))):
            o.append(badge(t, n, S(i) - 0.06))
    o.append(sr.final_text(t, PLAN[-2][0], PLAN[-1][0], "ЧАСТЬ 3", "НЕДЕЛЯ ДО ВРАЧА"))
    return "".join(o)


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры к Никите с телефоном на 0 с"), ("riser", S(F("поверил")) + 0.05, "интрига с 0 с: пик на «поверил»"),
         ("keyboard_soft", 0.35, "статья открыта"), ("fast_glitch", HOOK_HIT, "«слово» — удар камерой, слово проясняется"),
         ("swoosh", c[0], "склейка: лицо крупно"), ("shock", S(F("поверил")), "«не поверил» — СДВГ ясно"),
         ("fast_whoosh", c[1], "склейка: Никита смеётся"), ("oof", S(F("СДВГ")) + 0.25, "«СДВГ?» — отмахивается"),
         ("swoosh_deep", c[2], "облако мысли раскрывается"), ("typing", S(F("детей")), "мальчик топает по парте"),
         ("fast_whoosh", c[3], "ближе к облаку"), ("typing", S(F("бегают")) + 0.05, "бег по партам"),
         ("swoosh", c[4], "склейка: статья про взрослых"), ("fast_glitch", S(F("взрослых")), "«взрослых» — поворот"),
         ("fast_whoosh", c[5], "склейка: пункты"), ("level_up", ADULT_T[0], "галочка: опоздания"), ("keyboard_soft", ADULT_T[1], "галочка: ключи"),
         ("swoosh_deep", c[6], "вкладки разлетаются"), ("level_up", ADULT_T[2] + 0.1, "«вкладок» — галочка"),
         ("swoosh", c[7], "крупно: глаза блестят"), ("level_up", S(F("ленивый")) + 0.05, "«не ленивый?» — зелёный свет"),
         ("fast_whoosh", c[8], "склейка: сам себе диагноз"), ("shock", S(F("ставит")), "«не ставит» — красная черта"),
         ("swoosh", c[9], "ближе: черта"), ("fast_whoosh", c[10], "склейка: врач"), ("keyboard_soft", S(F("врач")), "«врач» — зелёная галочка"),
         ("swoosh_deep", c[11], "склейка: Никита собирается"), ("swoosh", c[12], "«три» — склейка"), ("fast_glitch", S(F("три")), "«три» — кружки 1, 2, 3"),
         ("fast_whoosh", c[13], "склейка: блокнот, шаг 1"), ("typing", S(F("Записал")) + 0.1, "пишет в блокноте"),
         ("typing", S(F("мешает")), "дописывает пункты"), ("swoosh", c[14], "блокнот ближе"), ("keyboard_soft", S(F("день")), "последний пункт"),
         ("fast_whoosh", c[15], "склейка: «ЛЕНИВЫЙ», шаг 2"), ("oof", S(F("ленивым")), "ластик стирает «ЛЕНИВЫЙ»"),
         ("swoosh", c[16], "склейка: запись к врачу, шаг 3"), ("level_up", S(F("специалисту")), "«специалисту» — запись зелёным"),
         ("swoosh_deep", c[17], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("fast_whoosh", c[18], "кот запрыгивает"), ("swoosh", c[19], "ближе: кот рядом"), ("level_up", S(F("ленивым", 2)), "«ленивым» — кот рядом"),
         ("swoosh", c[20], "склейка: неделя на стене"), ("keyboard_soft", S(F("неделя")), "дни щёлкают"),
         ("fast_whoosh", c[21], "утро"), ("riser", S(F("будильник")), "интрига: пик на «будильник»"),
         ("shock", S(F("будильник")) + 0.05, "будильник звенит"), ("fast_glitch", S(F("будильник")) + 0.45, "Никита вскакивает"),
         ("swoosh_deep", c[23], "затемнение"), ("typing", c[23] + 0.1, "«ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» печатается"),
         ("shock", c[24], "удар: «ЧАСТЬ 3»"), ("swoosh", c[24] + 0.3, "«НЕДЕЛЯ ДО ВРАЧА»")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
