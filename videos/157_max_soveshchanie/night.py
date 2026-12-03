"""Рилс 157 «Забыл, что хотел сказать» — Макс от первого лица (формат «Никиты», как 145–148). Реплики — episode.py;
общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «ВСЕ СМОТРЯТ / Я ЗАБЫЛ МЫСЛЬ» с кадра 0; совещание, Макс тянет руку, головы коллег поворачиваются к нему;
влёт hook_cam, удар на «руку». Дальше: крупно — облачко с лампочкой лопается на «забыл»; руководитель спрашивает
«Макс, ты что-то хотел?»; мысль-бабочка с лампочкой улетает в окно; крупно «эээ»; листок, на нём три слова
пишутся одно за другим; бабочка возвращается и садится, лампочка горит; «КОТ»; Макс читает с листка «сроки,
бюджет, тест», руководитель кивает — якорь-петля «СРОКИ, БЮДЖЕТ, ТЕСТ / Я ПОМНЮ».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
import max_kit as mk  # noqa: E402
import nf_draw  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, clamp, defs, dust, ease_io, ease_out, face, maks,  # noqa: E402
                    pop, rays, txt)

sr.setup(HERE)
sr.HERO = maks
sr.DUST_K, sr.DUST_R = 1.6, (7, 10, 14)
sr.JUMP_Z, sr.JUMP_DX = 0.9, 30
sr.PH, sr.SIDE_X, sr.SIDE_ZMIN, sr.OFFICE_X = (450, 300, 480, 1040), 305, 0.12, 640
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 2.5, 0.5, 0.1
sr.CLOCK[0] = False
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("руку")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
WORDS3 = ["сроки", "бюджет", "тест"]


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=320, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, col="#ffd890"):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop)
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return sr.cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


# ---------------------------------------------------------------- предметы
def table(y=1120):
    return f'<rect x="-300" y="{y}" width="1700" height="44" rx="14" fill="#8a6440"/><rect x="-300" y="{y + 44}" width="1700" height="400" fill="#5a3f28"/>'


def colleagues(t, turn, y=1040, xs=(640, 800, 960)):
    """Коллеги за столом: головы-кружки; turn 0…1 — поворачиваются к Максу (взгляд влево)."""
    o = []
    skins = ["#e9c2a0", "#d9a77f", "#f0cfae"]
    hairs = ["#2a1d18", "#c9ccd4", "#6b4226"]
    for k, x in enumerate(xs):
        tk = clamp(turn * 1.6 - 0.25 * k)
        o.append(f'<path d="M{x - 90},{y + 110} Q{x},{y + 30} {x + 90},{y + 110} Z" fill="{["#3d5fe0", "#4a4f5c", "#2c8a66"][k]}"/>')
        o.append(f'<g transform="translate({-14 * tk:.1f} {-6 * tk:.1f}) rotate({-10 * tk:.1f} {x} {y})">' + mk.mini_face(x, y, 62, t, k * 1.7, False, skins[k], hairs[k]) + '</g>')
        if tk > 0.6:
            o.append(f'<path d="M{x - 60},{y - 70} l-22,-18 M{x - 50},{y - 84} l-10,-26" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity="{(tk - 0.6) * 2.5:.2f}"/>')
    return "".join(o)


def bulb(x, y, s, on=1.0, t=0.0):
    g = on * (0.8 + 0.2 * math.sin(t * 9))
    o = []
    if on > 0:
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{90 * s:.0f}" fill="{GOLD}" opacity="{0.25 * g:.2f}"/>')
    o.append(f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})"><circle cx="0" cy="-10" r="40" fill="{GOLD if on > 0.5 else "#9aa6b8"}" stroke="#101830" stroke-width="6"/>'
             '<rect x="-20" y="26" width="40" height="30" rx="6" fill="#6b7080" stroke="#101830" stroke-width="5"/></g>')
    return "".join(o)


def butterfly(x, y, s, t, on=1.0):
    """Мысль-бабочка: крылья машут, на спинке лампочка."""
    fl = 0.35 + 0.65 * abs(math.sin(t * 16))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})">'
            f'<ellipse cx="-46" cy="-10" rx="{50 * fl + 6:.0f}" ry="46" fill="#9cc0ff" stroke="#101830" stroke-width="6"/>'
            f'<ellipse cx="46" cy="-10" rx="{50 * fl + 6:.0f}" ry="46" fill="#9cc0ff" stroke="#101830" stroke-width="6"/>'
            f'<ellipse cx="-34" cy="34" rx="{30 * fl + 4:.0f}" ry="26" fill="#ffd24a" stroke="#101830" stroke-width="5"/>'
            f'<ellipse cx="34" cy="34" rx="{30 * fl + 4:.0f}" ry="26" fill="#ffd24a" stroke="#101830" stroke-width="5"/>'
            '<ellipse cx="0" cy="10" rx="12" ry="46" fill="#24304f"/></g>' + bulb(x, y - 70 * s, 0.6 * s, on, t))


def cloud(x, y, sc, t, inner="", name="cloud", a=1.0):
    if a <= 0 or sc <= 0.01:
        return ""
    return (f'<g opacity="{a:.2f}" transform="translate({x:.0f} {y:.0f}) scale({sc:.3f})">'
            '<circle cx="-150" cy="200" r="20" fill="#f4efe2"/><circle cx="-110" cy="150" r="30" fill="#f4efe2"/>'
            f'<path data-ck="panel" data-n="{name}" d="M-180,10 C-210,-80 -110,-130 -50,-100 C-10,-160 90,-160 110,-100 C190,-120 240,-40 190,30 '
            'C230,100 140,140 80,110 C30,150 -70,150 -100,110 C-170,130 -230,70 -180,10 Z" fill="#f4efe2" stroke="#24304f" stroke-width="8"/>'
            + inner + '</g>')


def burst(x, y, t, t0, col=GOLD, n=10, r=220):
    u = clamp((t - t0) / 0.5)
    if u <= 0 or u >= 1:
        return ""
    o = [f'<circle cx="{x}" cy="{y}" r="{60 + r * ease_out(u):.0f}" fill="none" stroke="{col}" stroke-width="{12 * (1 - u):.1f}" opacity="{1 - u:.2f}"/>']
    for k in range(n):
        ang = k * 2 * math.pi / n
        d = 50 + r * ease_out(u)
        o.append(f'<circle cx="{x + d * math.cos(ang):.0f}" cy="{y + d * math.sin(ang):.0f}" r="{16 * (1 - u) + 4:.0f}" fill="{col}" opacity="{1 - u:.2f}"/>')
    return "".join(o)


def sheet(x, y, w, h, t, shown, ticks=None, rot=-3.0, glow=0.0):
    """Листок с тремя словами: shown(k) — сколько дописано; ticks(k) — 0…1 палец/галочка у слова."""
    o = [sr.notebook(x, y, w, h, t, WORDS3, shown, INK, None, rot)]
    if ticks:
        for k in range(3):
            a = clamp(ticks(k))
            if a > 0:
                o.append(sr.check_mark(x + w - 60, y + 96 + 96 * k, 30, a))
    if glow > 0:
        o.insert(0, rays(x + w / 2, y + h / 2, t, GOLD, 0.14 * glow, 12, 600))
    return "".join(o)


def raised(t, k=1.0):
    """Кисти: правая поднята вверх и машет."""
    return [(-130, 420), (170 + 25 * k * math.sin(t * 9), -230 + 20 * abs(math.sin(t * 9)))]


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: совещание, Макс тянет руку, коллеги за столом поворачиваются к нему."""
    s, cy = 1.6, 676
    turn = clamp(t / 0.9)
    o = [defs(), sr.place_bg(t, "office"), dust(t, 20, 1),
         maks(300, cy, s, t, "curious" if t < HOOK_HIT else "wide", "hands", look=(0.9, 0.0), seed=2.0, shade=0.4, hands=raised(t, 1.4)),
         table(1150), colleagues(t, turn, 1080), sr.speed_lines(t, 560, 1080, 380, 900, 6, "#ffffff", 0.3, 3)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def forget_face(t, t0, t1):
    """«и забыл, что хотел сказать!»: крупно Макс, облачко с лампочкой над головой лопается на «забыл»."""
    tp = S(F("забыл")) + 0.05
    cl = cloud(560, 470, 0.5, t, bulb(0, 0, 1.0, 1.0, t)) if t < tp else ""
    extra = cl + burst(560, 470, t, tp, GOLD)
    if t >= tp:
        extra += f'<g opacity="{clamp((t - tp) / 0.3):.2f}">' + txt(560, 500, "?", 140, "#ffffff", 900, extra='stroke="#101830" stroke-width="10" paint-order="stroke"') + '</g>'
    return face(t, t0, t1, "wide" if t >= tp else "curious", (0.4, -0.5), "#ffe2b0", 0.14, spk="k", z=(1.02, 1.14),
                punches=[(S(F("забыл")), 0.07), (S(F("сказать")), 0.05)], place="office", extra=extra, s=2.0, cx=380, cy=720, dx=0.4,
                pose="hands", hands=raised(t, 0.6))


def boss_shot(t, t0, t1):
    """«Макс, ты что-то хотел?»: руководитель за столом смотрит на Макса и спрашивает; Макс с поднятой рукой замер."""
    back = sr.person(800, 560, 1.3, t, "boss", sr.talk(t, "b"), 0.3 * bump(t, S(F("хотел", 2)), 0.5), -1.0, 3.0)
    q = clamp(pop(t, S(F("хотел", 2)) - 0.05, 0.25))
    front = table(1120) + (f'<g opacity="{q:.2f}" transform="translate(830 330) scale({0.7 + 0.3 * ease_out(q):.3f})">'
                           f'<circle data-ck="panel" data-n="q" r="80" fill="{PAPER}" stroke="{INK}" stroke-width="8"/>' + txt(0, 36, "?", 110, ORANGE, 900) + '</g>')
    return stage(t, t0, t1, "office", "wide", back=back, front=front, look=(0.9, -0.2), z=(0.94, 1.08), dx=0.5, pose="hands",
                 hands=raised(t, 0.3), punches=[(S(F("Макс")), 0.05), (S(F("хотел", 2)), 0.06)], spk=None, x=290)


def fly_away(t, t0, t1):
    """«Пока ждал очереди, мысль улетела»: бабочка-мысль вспархивает с головы и улетает в окно."""
    u = ease_io(clamp((t - S(F("мысль")) + 0.2) / 1.1))
    bx = 420 - 330 * u + 30 * math.sin(t * 5)
    by = 330 - 120 * u + 25 * math.sin(t * 7)
    front = table(1120) + colleagues(t, 1.0, 1060, (700, 860, 1000)) + (butterfly(bx, by, 0.9 - 0.45 * u, t) if u < 1 else "")
    return stage(t, t0, t1, "office", "curious" if u < 0.5 else "sad", front=front, look=(-0.6, -0.8), z=(0.92, 1.06), dx=-0.6, pose="hands",
                 hands=[(-130, 420), (150 + 30 * math.sin(t * 6), -200 + 40 * u)], punches=[(S(F("мысль")), 0.05), (S(F("улетела")), 0.07)], x=330)


def eee_face(t, t0, t1):
    """«Осталось только «эээ»»: крупно растерянный Макс, облачко «эээ…» дрожит."""
    a = clamp(pop(t, S(F("эээ")) - 0.1, 0.25))
    sh = 6 * math.sin(t * 40)
    inner = txt(0, 30, "эээ…", 110, INK, 900)
    extra = f'<g transform="translate({sh:.1f} 0)">' + cloud(570, 480, 0.4 + 0.12 * ease_out(a) + 0.03 * math.sin(t * 9), t, inner, "eee", max(a, 0.001) if a > 0 else 0) + '</g>'
    return face(t, t0, t1, "tired", (0.3, 0.3), "#cfe0ff", 0.14, spk="k", z=(1.1, 1.0), punches=[(S(F("Осталось")), 0.05), (S(F("эээ")), 0.07)],
                place="office", extra=extra + sr.sweat(560, 600, t, 1.0), s=2.0, cx=380, cy=720, dx=-0.5)


def write_shot(t, t0, t1):
    """«Теперь пока жду, пишу на листке три слова»: Макс пишет на листке, слова появляются одно за другим."""
    starts = [S(F("пишу")) - 0.05, S(F("листке")), S(F("три"))]

    def shown(k):
        return (t - starts[k]) / 0.35
    front = table(1120) + sheet(540, 600, 430, 430, t, shown)
    a = clamp(pop(t, S(F("три")), 0.25))
    front += f'<g opacity="{a:.2f}" transform="translate(780 520) scale({1.2 - 0.2 * ease_out(a):.3f})">' + txt(0, 0, "3 слова", 66, GREEN, 900) + '</g>'
    return stage(t, t0, t1, "office", "focused", front=front, look=(0.9, 0.8), z=(0.94, 1.06), dx=0.5, pose="hands",
                 hands=[(-130, 420), (230 + 40 * abs(math.sin(t * 12)), 330 - 20 * abs(math.sin(t * 12)))],
                 punches=[(S(F("пишу")), 0.05), (S(F("три")), 0.06)], x=300)


def return_shot(t, t0, t1):
    """«Три слова, и мысль возвращается целиком»: бабочка влетает в окно и садится на голову, лампочка загорается."""
    u = ease_out(clamp((t - S(F("мысль", 2)) + 0.3) / 0.9))
    bx = 80 + 300 * u + 20 * math.sin(t * 5) * (1 - u)
    by = 230 + 60 * u + 20 * math.sin(t * 7) * (1 - u)
    on = clamp((t - S(F("целиком")) + 0.1) / 0.3)
    front = table(1120) + sheet(515, 640, 400, 400, t, lambda k: 1.0, None, -3, 0.6 + 0.4 * on) + butterfly(bx, by, 0.5 + 0.35 * u, t, on)
    front += burst(int(bx), int(by - 60), t, S(F("целиком")), GOLD)
    return stage(t, t0, t1, "office", "curious" if on < 0.5 else "smirk", front=front, look=(-0.4, -0.7 + 0.4 * u), z=(1.04, 0.94), dx=-0.5,
                 pose="hands", hands=[(-130, 420), (230, 300)], punches=[(S(F("Три")), 0.05), (S(F("целиком")), 0.07)], x=320)


def read_shot(t, t0, t1):
    """«Сроки, бюджет, тест»: Макс встал и читает с листка, у каждого слова галочка на его слове, коллеги слушают."""
    ts = [S(F("Сроки")), S(F("бюджет")), S(F("тест"))]
    front = table(1120) + sheet(540, 620, 420, 420, t, lambda k: 1.0, lambda k: (t - ts[k]) / 0.25, -2, 0.5)
    return stage(t, t0, t1, "office", "focused", front=front, look=(0.9, 0.7), z=(0.94, 1.08), dx=0.6, pose="hands",
                 hands=[(-130, 420), (230 + 30 * abs(math.sin(t * 5)), 330 - 30 * abs(math.sin(t * 5)))],
                 punches=[(x, 0.05) for x in ts], x=300)


def remember(t, t0, t1):
    """«Я помню!»: руководитель кивает, у Макса над головой горит лампочка, бабочка кружит."""
    back = sr.person(820, 600, 1.2, t, "boss", 0.0, 0.6 * abs(math.sin(t * 4)), -1.0, 3.0)
    bx, by = 330 + 140 * math.cos(t * 3), 210 + 40 * math.sin(t * 3)
    front = table(1120) + butterfly(bx, by, 0.55, t, 1.0) + rays(330, 300, t, GOLD, 0.14, 12, 700)
    return stage(t, t0, t1, "office", "smirk", back=back, front=front, look=(0.9, -0.2), z=(0.94, 1.1), dx=0.7, pose="hands",
                 hands=[(-130, 420), (220, 180 - 40 * abs(math.sin(t * 6)))], punches=[(S(F("помню")), 0.07), (T_END, 0.05)], x=300)


def final_anchor(t):
    """Петля: «СРОКИ, БЮДЖЕТ, ТЕСТ / Я ПОМНЮ» — как якорь хука сверху."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = []
    for k, (s_, c) in enumerate([("СРОКИ, БЮДЖЕТ, ТЕСТ", "#ffffff"), ("Я ПОМНЮ", GREEN)]):
        row = f'<text x="540" y="{150 + 112 * k}" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="{c}">{s_}</tspan></text>'
        wd = nf_draw.font(100).getlength(s_) - 4 * len(s_) + 14
        if wd > 900:
            row = f'<g transform="translate(540 0) scale({900 / wd:.4f} 1) translate(-540 0)">{row}</g>'
        rows.append(row)
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("и")), p_hook),
        (C(F("и")), C(L(2)), forget_face),
        (C(L(2)), C(L(3)), boss_shot),
        (C(L(3)), C(F("Осталось")), fly_away),
        (C(F("Осталось")), C(L(4)), eee_face),
        (C(L(4)), C(L(5)), write_shot),
        (C(L(5)), C(L(6)), return_shot),
        (C(L(6)), C(L(7)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="office", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("теряешь")), S(F("очереди", 2))), busy_xy=(900, 1040))),
        (C(L(7)), C(F("Я")), read_shot),
        (C(F("Я")), DURATION, remember),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("руку"): GOLD, F("забыл"): RED, F("хотел", 2): ORANGE, F("улетела"): RED, F("эээ"): ORANGE, F("листке"): GOLD,
        F("три"): GREEN, F("возвращается"): GREEN, F("целиком"): GREEN, F("КОТ"): ORANGE, F("Сроки"): GREEN, F("бюджет"): GREEN,
        F("тест"): GREEN, F("помню"): GOLD}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("ВСЕ СМОТРЯТ", "#ffffff")], [("Я ЗАБЫЛ МЫСЛЬ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=120, dy=132, fit=900) + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def frame(t):
    sr.OFFICE[:] = ["9:00", "#ffffff"]
    return _frame(t)


WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("keyboard_soft", 0.25, "рука вверх"), ("typing", 0.6, "головы поворачиваются"),
         ("fast_glitch", HOOK_HIT, "«руку» — удар камерой"), ("riser", S(F("сказать")) + 0.1, "пик на «сказать»"),
         ("shock", S(F("забыл")) + 0.05, "облачко лопается"), ("keyboard_soft", S(F("что")), "вопросительный знак"),
         ("keyboard_soft", S(F("Макс")) + 0.05, "руководитель"), ("oof", S(F("хотел", 2)) + 0.1, "«?»"),
         ("typing", S(F("мысль")) - 0.2, "бабочка вспархивает"), ("fast_glitch", S(F("улетела")), "мысль улетела"),
         ("oof", S(F("эээ")), "«эээ»"), ("keyboard_soft", S(F("Осталось")), "облачко"),
         ("typing", S(F("пишу")) - 0.05, "пишу слово"), ("typing", S(F("листке")), "второе слово"), ("level_up", S(F("три")), "«3 слова»"),
         ("keyboard_soft", S(F("Три")), "бабочка в окне"), ("swoosh", S(F("мысль", 2)) + 0.3, "бабочка влетает"), ("level_up", S(F("целиком")), "лампочка загорается"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("теряешь")), "сердечки"), ("level_up", S(F("очереди", 2)), "кот прыгает"),
         ("keyboard_soft", S(F("Сроки")), "галочка «сроки»"), ("keyboard_soft", S(F("бюджет")), "галочка «бюджет»"), ("level_up", S(F("тест")), "галочка «тест»"),
         ("shock", S(F("помню")), "«Я помню!»"), ("keyboard_soft", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
