"""Рилс 176 «Новая жизнь с 1 января» — Макс от первого лица (формат «Никиты», как 145–147). Реплики — episode.py;
общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «НОВАЯ ЖИЗНЬ / С 1 ЯНВАРЯ / УЖЕ 7-Я» с кадра 0; отрывной календарь листается до «1 ЯНВ», на стол шлёпаются
папки «Новая жизнь» 1 → 7; удар на «января». Дальше: папки летят к голове, свиток плана на 40 страниц, спорт / английский /
бизнес / книги склейками по словам, календарь до 5 января и план в мусорке, «ПН» и «1 ЯНВ» светятся — «СР» серая,
«2 ДЕК» и таймер 2:00 английского, цепочка 30 дней, «КОТ», уведомление «Новая жизнь № 8» смахнуто — якорь-петля
«НОВАЯ ЖИЗНЬ / УЖЕ ИДЁТ».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
import max_kit as mk  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, cam, clamp, defs, dust, ease_io, ease_out, face, maks,  # noqa: E402
                    pop, rays, side, txt)

sr.setup(HERE)
sr.HERO = maks
sr.DUST_K, sr.DUST_R = 1.6, (7, 10, 14)
sr.JUMP_Z, sr.JUMP_DX = 0.9, 30
sr.PH, sr.SIDE_X, sr.SIDE_ZMIN, sr.OFFICE_X = (450, 300, 480, 1040), 290, 0.12, 640
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 2.5, 0.5, 0.1
sr.CLOCK[0] = False
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("января")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, rot=0.0, col="#ffd890"):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop)
    if rot:
        hero = f'<g transform="rotate({rot:.2f} {x} {cy + 500 * s:.0f})">{hero}</g>'
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def tap(t, k=1.0, f=13):
    return [(-140, 430), (220 + 40 * k * abs(math.sin(t * f)), 250 - 50 * k * abs(math.sin(t * f)))]


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def _side(scr, mood, z, dx, punches, col="#ffd890", glow=0.8, hands=None, extra=None, place="flat", hx=None):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk="k", col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None,
                                extra=extra(t) if extra else "", hero_x=hx)


# ---------------------------------------------------------------- предметы
def folder(x, y, s, rot=0.0, n=None, col="#3d5fe0", a=1.0):
    """Папка «Новая жизнь» с номером."""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})" opacity="{a:.2f}">',
         f'<path d="M-150,-90 L-60,-90 L-40,-110 L150,-110 L150,100 L-150,100 Z" fill="{col}" stroke="#101830" stroke-width="7" stroke-linejoin="round"/>',
         f'<rect x="-120" y="-60" width="240" height="70" rx="10" fill="{PAPER}"/>', txt(0, -10, "Новая жизнь", 34, INK, 900)]
    if n is not None:
        o.append(txt(0, 80, f"№ {n}", 48, "#ffffff", 900))
    o.append('</g>')
    return "".join(o)


def tearoff(x, y, s, top, num, flip=0.0, col=RED):
    """Отрывной календарь: красная шапка (месяц), большое число; flip 0…1 — верхний лист улетает."""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})">',
         f'<rect x="-150" y="-170" width="300" height="340" rx="22" fill="{PAPER}" stroke="#101830" stroke-width="8"/>',
         f'<rect x="-150" y="-170" width="300" height="90" rx="22" fill="{col}"/>', txt(0, -108, top, 50, "#ffffff", 900),
         txt(0, 110, num, 170, INK, 900)]
    if 0 < flip < 1:
        u = ease_out(flip)
        o.append(f'<g transform="translate({220 * u:.0f} {-200 * u:.0f}) rotate({40 * u:.0f})" opacity="{1 - u:.2f}">'
                 f'<rect x="-150" y="-80" width="300" height="250" fill="#ffffff" stroke="#101830" stroke-width="6"/></g>')
    o.append('</g>')
    return "".join(o)


def dumbbell(x, y, s, rot=0.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})"><rect x="-110" y="-12" width="220" height="24" rx="10" fill="#9aa6b8"/>'
            '<rect x="-150" y="-60" width="50" height="120" rx="14" fill="#3a3f55"/><rect x="100" y="-60" width="50" height="120" rx="14" fill="#3a3f55"/></g>')


def en_card(x, y, s, rot=0.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})"><rect x="-130" y="-90" width="260" height="180" rx="20" fill="#3d5fe0" '
            'stroke="#101830" stroke-width="7"/>' + txt(0, 30, "EN", 96, "#ffffff", 900) + '</g>')


def briefcase(x, y, s, rot=0.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})"><rect x="-50" y="-120" width="100" height="50" rx="16" fill="none" '
            'stroke="#5a3a22" stroke-width="14"/><rect x="-150" y="-80" width="300" height="190" rx="22" fill="#8a5a32" stroke="#101830" stroke-width="7"/>'
            f'<path d="M-90,60 L-30,10 L20,40 L90,-30" stroke="{GREEN}" stroke-width="14" fill="none" stroke-linecap="round"/></g>')


def books(x, y, s, rot=0.0):
    cols = ["#d64545", "#3ddc84", "#ff8a1f", "#3d5fe0"]
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})">'
            + "".join(f'<rect x="{-140 + 8 * (k % 2)}" y="{60 - 50 * k}" width="280" height="46" rx="8" fill="{c}" stroke="#101830" stroke-width="6"/>'
                      for k, c in enumerate(cols)) + '</g>')


def bin_(x, y, s):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-120,-120 L120,-120 L95,140 L-95,140 Z" fill="#4a4f66" stroke="#101830" '
            'stroke-width="8"/><rect x="-140" y="-150" width="280" height="40" rx="12" fill="#5a6078" stroke="#101830" stroke-width="7"/>'
            '<path d="M-50,-90 L-40,110 M0,-90 L0,110 M50,-90 L40,110" stroke="#33384c" stroke-width="10"/></g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: календарь листается до «1 ЯНВ», папки «Новая жизнь» шлёпаются стопкой 1 → 7, Макс в восторге."""
    s, cy = 1.62, 676
    days = ["28", "29", "30", "31", "1"]
    k = min(len(days) - 1, int(t / 0.22))
    flip = (t / 0.22) % 1.0 if k < len(days) - 1 else 0.0
    top = "ДЕК" if k < 4 else "ЯНВ"
    o = [defs(), sr.place_bg(t, "flat"), dust(t, 20, 1), rays(820, 760, t, GOLD, 0.08 + 0.1 * bump(t, HOOK_HIT, 0.5), 14, 1000),
         maks(290, cy, s, t, "wide" if t < HOOK_HIT else "smirk", "hands", look=(0.9, 0.2), seed=2.0, shade=0.4,
              hands=[(-130, 420), (200 + 40 * abs(math.sin(t * 12)), 300 - 40 * abs(math.sin(t * 12)))]),
         tearoff(800, 760 + 10 * math.sin(t * 9), 0.95 * (1 + 0.15 * bump(t, HOOK_HIT, 0.4)), top, days[k], flip)]
    for n in range(7):
        st = 0.08 + 0.16 * n
        a = clamp(pop(t, st, 0.14))
        if a <= 0:
            continue
        drop = 260 * (1 - ease_out(a))
        o.append(folder(790 + 14 * ((n * 37) % 5 - 2), 1290 - 34 * n - drop, 0.85, (n * 23) % 14 - 7, None, ["#3d5fe0", "#d64545", "#3ddc84", "#ff8a1f", "#b04ad9", "#9cc0ff", GOLD][n]))
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def flood_face(t, t0, t1):
    """«У меня их было уже семь!»: семь папок «Новая жизнь» влетают к голове Макса, у каждой номер."""
    o = []
    for k in range(7):
        st = t0 + 0.07 * k
        u = clamp((t - st) / 0.45)
        if u <= 0:
            continue
        ang = -2.6 + k * 0.85
        rr = 900 + (560 - 900) * ease_out(u)
        x, y = 540 + rr * math.cos(ang), 760 + 0.75 * rr * math.sin(ang)
        o.append(folder(x, y, 0.62, 10 * math.sin(t * 5 + k), k + 1, ["#3d5fe0", "#d64545", "#3ddc84", "#ff8a1f", "#b04ad9", "#9cc0ff", GOLD][k]))
    return face(t, t0, t1, "smirk", (0.0, 0.0), "#ffd890", 0.12, spk="k", z=(1.02, 1.1), punches=[(S(F("семь")), 0.07)], place="flat",
                extra="".join(o), s=2.0, cy=716, dx=0.4)


def scroll_plan(t, t0, t1):
    """«План на сорок страниц»: Макс держит лист, он раскатывается свитком до пола, счётчик страниц 1 → 40."""
    u = ease_out(clamp((t - t0 - 0.1) / 0.9))
    n = max(1, int(40 * u))
    ln = 120 + 1000 * u
    lines = "".join(f'<rect x="{700 + 12 * (k % 2)}" y="{360 + k * 60:.0f}" width="{220 - 40 * (k % 3)}" height="16" rx="8" fill="#9aa6b8"/>'
                    for k in range(int(ln / 60)))
    front = (f'<g transform="rotate({3 * math.sin(t * 4):.1f} 800 320)"><rect x="660" y="320" width="300" height="{ln:.0f}" fill="#ffffff" '
             f'stroke="#101830" stroke-width="7"/>' + lines + f'<ellipse cx="810" cy="{320 + ln:.0f}" rx="160" ry="34" fill="#e3dccb" stroke="#101830" stroke-width="7"/></g>'
             + f'<g data-ck="label" data-n="pages"><rect x="660" y="190" width="300" height="110" rx="26" fill="#0c0e16" stroke="{ORANGE}" stroke-width="7"/>'
             + txt(810, 270, f"{n} стр.", 64, ORANGE, 900) + '</g>')
    return stage(t, t0, t1, "flat", "focused", front=front, pose="hands", hands=[(-130, 420), (230, 150)], look=(0.9, -0.3),
                 punches=[(S(F("сорок")), 0.06)], dx=0.4)


def topic(t, t0, t1, kind, k):
    """Спорт / английский / бизнес / книги — по слову: предмет влетает и крутится рядом с Максом."""
    a = ease_out(clamp((t - t0) / 0.2))
    x, y = 800, 760 - 220 * (1 - a)
    r = 10 * math.sin(t * 7)
    item = {"sport": dumbbell(x, y, 1.6, r + 20 * (1 - a)), "en": en_card(x, y, 1.5, r), "biz": briefcase(x, y, 1.4, r),
            "books": books(x, y + 60, 1.4, r)}[kind]
    mood = ["focused", "smirk", "wide", "curious"][k]
    hands = [(-130, 420), (200 + 30 * math.sin(t * 10), 260 - 40 * abs(math.sin(t * 10)))] if kind == "sport" else [(-140, 430), (210, 300)]
    return stage(t, t0, t1, "flat", mood, front=item + sr.speed_lines(t, 600, 1080, 400, 1100, 6, "#ffd890", 0.3 * (1 - a) + 0.1, k),
                 pose="hands", hands=hands, look=(0.9, 0.0), z=[(0.92, 1.04), (1.04, 0.94)][k % 2], dx=[0.6, -0.6][k % 2],
                 punches=[(t0 + 0.1, 0.05)])


def scr_jan(x, y, w, h, t, t0):
    """Календарь января: дни 1…5 зачёркиваются, на 5 — «план» гаснет."""
    o = [head(x, y, w, "Январь")]
    cw = (w - 60 - 6 * 10) / 7
    for d in range(14):
        cx, cy = x + 30 + (d % 7) * (cw + 10), y + 220 + (d // 7) * (cw + 20)
        a = clamp(pop(t, t0 + 0.12 * d, 0.15)) if d < 5 else 0.0
        hot = d == 4
        o.append(f'<rect x="{cx:.0f}" y="{cy:.0f}" width="{cw:.0f}" height="{cw:.0f}" rx="10" fill="{"#3a1a22" if hot and a > 0 else "#222a40"}" '
                 f'stroke="{RED if hot and a > 0 else "#3a3f55"}" stroke-width="5"/>' + txt(cx + cw / 2, cy + cw / 2 + 14, str(d + 1), 38, "#9aa0b6", 900))
        if a > 0 and not hot:
            o.append(sr.cross_mark(cx + cw / 2, cy + cw / 2, cw * 0.36, a))
    b = clamp(pop(t, S(F("пятому")), 0.3))
    o.append(f'<g opacity="{b:.2f}"><rect x="{x + 30}" y="{y + 560}" width="{w - 60}" height="160" rx="30" fill="#3a1a22" stroke="{RED}" stroke-width="7"/>'
             + txt(x + w / 2, y + 665, "5 января", 64, RED, 900) + '</g>')
    return "".join(o)


def trash_shot(t, t0, t1):
    """«жизнь становилась старой»: план летит в мусорку, Макс устало смотрит."""
    ts = S(F("старой")) - 0.3
    u = ease_io(clamp((t - ts) / 0.45))
    fx, fy = 820 + 20 * (1 - u), 560 + 580 * u
    front = (folder(fx, fy, 0.9 - 0.3 * u, 200 * u, 7, GOLD, 1.0 if u < 1 else 0.0) + bin_(820, 1160, 1.2)
             + (sr.cross_mark(820, 1000, 80, clamp(pop(t, S(F("старой")) + 0.15, 0.25))) if t > S(F("старой")) else ""))
    return stage(t, t0, t1, "flat", "tired", front=front, look=(0.9, 0.6), z=(1.04, 0.94), dx=-0.6, punches=[(S(F("старой")) + 0.15, 0.06)],
                 head_drop=0.25)


def scr_week(x, y, w, h, t, t0, focus):
    """«Ждать понедельника и Нового года»: «ПН» и «1 ЯНВ» светятся золотом; focus 1 — «СР» серая, перечёркнута."""
    o = [head(x, y, w, "Когда начать")]
    rows = [("ПН", GOLD, S(F("понедельника"))), ("1 ЯНВ", GOLD, S(F("Нового"))), ("СР", "#7a8096", S(F("среду")))]
    for k, (lab, col, at) in enumerate(rows):
        a = clamp(pop(t, at - 0.05, 0.25)) if focus or k < 2 else 0.0
        if focus and k < 2:
            a = 0.45
        ry = y + 200 + k * 200
        glow = 0.5 + 0.5 * math.sin(t * 8 + k) if col == GOLD and not focus else 0.0
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="170" rx="30" fill="#222a40" stroke="{col}" '
                 f'stroke-width="{6 + 8 * glow:.1f}"/>' + txt(x + w / 2, ry + 112, lab, 80, col, 900) + '</g>')
        if focus and k == 2:
            o.append(sr.cross_mark(x + w - 90, ry + 85, 50, clamp(pop(t, at + 0.1, 0.25))))
    return "".join(o)


def dec2(t, t0, t1):
    """«второго декабря»: отрывной календарь — лист «2 ДЕК» в руке Макса, искры."""
    flip = clamp((t - S(F("второго"))) / 0.3)
    num = "2" if flip > 0.5 else "1"
    front = tearoff(800, 760, 1.15 * (1 + 0.1 * bump(t, S(F("второго")), 0.4)), "ДЕК", num, flip if flip < 1 else 0.0, GREEN)
    front += "".join(sr.star(800 + 230 * math.cos(k * 1.3 + t * 2), 760 + 230 * math.sin(k * 1.3 + t * 2), 20 + 14 * abs(math.sin(t * 6 + k)), GOLD)
                     for k in range(5))
    return stage(t, t0, t1, "flat", "focused", front=front, pose="hands", hands=[(-130, 420), (240, 260)], look=(0.9, 0.1),
                 punches=[(S(F("второго")), 0.06)], dx=0.6)


def scr_timer(x, y, w, h, t, t0):
    o = [head(x, y, w, "English"), mk.timer_ring(x + w / 2, y + 450, 200, t, t0 + 0.1, 120, 20.0)]
    a = clamp(pop(t, S(F("английского")), 0.3))
    o.append(f'<g opacity="{a:.2f}">' + en_card(x + w / 2, y + 820, 0.9, 6 * math.sin(t * 5)) + '</g>')
    return "".join(o)


def scr_streak(x, y, w, h, t, t0):
    """«К Новому году уже месяц»: 30 клеток зеленеют одна за другой, счётчик дней."""
    o = [head(x, y, w, "Дни подряд")]
    cw = (w - 60 - 4 * 12) / 5
    n = int(clamp((t - t0) / 0.9) * 30)
    for d in range(30):
        cx, cy = x + 30 + (d % 5) * (cw + 12), y + 190 + (d // 5) * (cw * 0.62 + 12)
        on = d < n
        o.append(f'<rect x="{cx:.0f}" y="{cy:.0f}" width="{cw:.0f}" height="{cw * 0.62:.0f}" rx="10" fill="{GREEN if on else "#262a36"}" opacity="{0.9 if on else 1}"/>')
    o.append(txt(x + w / 2, y + h - 90, f"{n} дн.", 90, GREEN, 900))
    return "".join(o)


def no_plans(t, t0, t1):
    """«Без всяких планов»: Макс улыбается, папка «Новая жизнь» рядом перечёркнута и уходит в сторону."""
    a = clamp(pop(t, S(F("планов")), 0.25))
    u = ease_out(clamp((t - S(F("планов"))) / 0.5))
    front = folder(800 + 120 * u, 760 + 20 * math.sin(t * 4), 1.1, 8 * math.sin(t * 3) + 30 * u, None, "#9aa6b8", 1 - 0.5 * u) + (sr.cross_mark(800 + 120 * u, 760, 150, a) if a > 0 else "")
    return stage(t, t0, t1, "flat", "smirk", front=front, back=rays(800, 700, t, GREEN, 0.1), look=(0.8, -0.2), z=(1.04, 0.94), dx=-0.6,
                 punches=[(S(F("Без")), 0.05), (S(F("планов")), 0.06)], pose="hands", hands=[(-130, 420), (200, 300)])


def scr_notif8(x, y, w, h, t, t0):
    o = [head(x, y, w, "Экран"), txt(x + w / 2, y + 520, "2 ДЕК", 70, "#5a6078", 900)]
    o.append(mk.notif(x + 24, y + 200, w - 48, t, "Новая жизнь № 8?", t0 + 0.12, S(F("нужна")) + 0.1, GOLD))
    return "".join(o)


def swipe_shot(t, t0, t1):
    """«Не нужна. Хватает этой.»: Макс смахивает уведомление, на экране цепочка дней, огни гирлянды."""
    ts = S(F("нужна"))
    sw = ease_io(clamp((t - ts) / 0.3))
    hands = [(-140, 430), (200 + 160 * sw, 200 - 30 * math.sin(math.pi * sw))]
    return side(t, t0, t1, lambda x, y, w, h: scr_streak(x, y, w, h, t, t0 - 2) if sw >= 1 else scr_notif8(x, y, w, h, t, t0 - 1.0), "flat",
                "smirk", (0.8, 0.3), (1.04, 0.94), -0.4, [(ts + 0.1, 0.05), (S(F("Хватает")), 0.05)], glow=0.9, spk="k", pose="hands",
                hands=hands, col="#a0ffc8")


def final_anchor(t):
    """Петля: якорь возвращается — «НОВАЯ ЖИЗНЬ / УЖЕ ИДЁТ»."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = [f'<text x="540" y="146" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="#ffffff">НОВАЯ ЖИЗНЬ</tspan></text>',
            f'<text x="540" y="254" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="{GREEN}">УЖЕ ИДЁТ</tspan></text>']
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("У")), p_hook),
        (C(F("У")), C(L(2)), flood_face),
        (C(L(2)), C(F("Спорт")), scroll_plan),
        (C(F("Спорт")), C(F("английский")), lambda t, a, b: topic(t, a, b, "sport", 0)),
        (C(F("английский")), C(F("бизнес")), lambda t, a, b: topic(t, a, b, "en", 1)),
        (C(F("бизнес")), C(F("книги")), lambda t, a, b: topic(t, a, b, "biz", 2)),
        (C(F("книги")), C(L(3)), lambda t, a, b: topic(t, a, b, "books", 3)),
        (C(L(3)), C(F("жизнь", 2)), _side(scr_jan, "curious", (0.92, 1.04), 0.4, [(S(F("пятому")), 0.06)], hands=lambda t: tap(t, 0.8, 10))),
        (C(F("жизнь", 2)), C(L(4)), trash_shot),
        (C(L(4)), C(F("проще")), _side(lambda x, y, w, h, t, a: scr_week(x, y, w, h, t, a, 0), "smirk", (0.94, 1.04), 0.0,
                                       [(S(F("понедельника")), 0.05), (S(F("Нового")), 0.05)], col="#ffe2b0", hx=325)),
        (C(F("проще")), C(L(5)), _side(lambda x, y, w, h, t, a: scr_week(x, y, w, h, t, a, 1), "sad", (0.92, 1.04), 0.4,
                                       [(S(F("среду")), 0.06)])),
        (C(L(5)), C(F("с", 2)), dec2),
        (C(F("с", 2)), C(L(6)), _side(scr_timer, "focused", (1.0, 1.06), 0.0, [(S(F("двух")), 0.06)], col="#a0ffc8",
                                      hands=lambda t: tap(t, 0.8, 9), hx=325)),
        (C(L(6)), C(F("Без")), _side(scr_streak, "smirk", (0.92, 1.04), 0.4, [(S(F("месяц")), 0.07)], col="#a0ffc8", glow=1.0)),
        (C(F("Без")), C(L(7)), no_plans),
        (C(L(7)), C(L(8)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="flat", z=(0.94, 1.04), busy=True, spk="k",
                                                  beats=(S(F("сегодня")), S(F("января", 3))), busy_xy=(900, 1040))),
        (C(L(8)), C(F("Не")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_notif8(x, y, w, h, t, a), "flat", "curious", (0.8, 0.3),
                                                   (0.92, 1.04), 0.4, [(S(F("Восьмая")), 0.06)], glow=0.9, spk="k")),
        (C(F("Не")), DURATION, swipe_shot),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Новая"): GOLD, F("января"): ORANGE, F("семь"): RED, F("сорок"): ORANGE, F("пятому"): RED, F("старой"): RED,
        F("понедельника"): GOLD, F("Нового"): GOLD, F("среду"): GREEN, F("второго"): GREEN, F("двух"): GREEN, F("месяц"): GREEN,
        F("планов"): GREEN, F("КОТ"): ORANGE, F("сегодня"): GREEN, F("Восьмая"): ORANGE, F("Хватает"): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("НОВАЯ ЖИЗНЬ", "#ffffff")], [("С 1 ЯНВАРЯ", GOLD)], [("УЖЕ 7-Я", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=176, size=104, dy=114, fit=900) + final_anchor(t))


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)
WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "календарь листается с 0 с"), ("keyboard_soft", 0.3, "папка шлёпнулась"),
         ("keyboard_soft", 0.75, "папки"), ("fast_glitch", HOOK_HIT, "«января» — удар камерой"), ("riser", S(F("семь")) + 0.1, "пик на «семь»"),
         ("shock", S(F("семь")), "семь папок у головы"), ("typing", c[1] + 0.1, "свиток раскатывается"), ("level_up", S(F("страниц")), "40 стр."),
         ("shock", S(F("Спорт")) + 0.05, "гантеля"), ("keyboard_soft", S(F("английский")) + 0.05, "EN"), ("level_up", S(F("бизнес")) + 0.05, "график"),
         ("keyboard_soft", S(F("книги")) + 0.05, "стопка книг"), ("typing", c[6] + 0.1, "дни зачёркиваются"), ("fast_glitch", S(F("пятому")), "5 января"),
         ("oof", S(F("старой")) + 0.15, "план в мусорке"), ("level_up", S(F("понедельника")), "ПН светится"), ("level_up", S(F("Нового")), "1 ЯНВ светится"),
         ("oof", S(F("среду")) + 0.1, "среда перечёркнута"), ("level_up", S(F("второго")) + 0.05, "2 ДЕК"), ("typing", c[11] + 0.15, "таймер 2:00"),
         ("keyboard_soft", S(F("английского")), "EN"), ("typing", c[12] + 0.05, "дни зеленеют"), ("level_up", S(F("месяц")) + 0.05, "30 дней"),
         ("fast_glitch", S(F("планов")) + 0.05, "папка перечёркнута"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("keyboard_soft", S(F("сегодня")), "сердечки"), ("level_up", S(F("января", 3)), "кот прыгает"),
         ("fast_glitch", S(F("Восьмая")) + 0.1, "уведомление № 8"), ("fast_whoosh", S(F("нужна")) + 0.1, "смахнул"),
         ("level_up", S(F("Хватает")), "цепочка дней"), ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
