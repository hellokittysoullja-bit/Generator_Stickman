"""Рилс 156 «Шесть будильников» — Макс от первого лица (формат «Никиты», как 145–148). Реплики — episode.py;
общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «6 НАПОМИНАНИЙ / ВСЁ РАВНО ОПОЗДАЛ» с кадра 0; Макс бежит по улице, в телефоне одно за другим шесть
напоминаний «Встреча»; влёт hook_cam, удар на «встречу». Дальше: крупно Макс бежит, штамп «ОПОЗДАЛ»; напоминание
«Встреча в 15:00» звенит; Макс спокойно доделывает, «ещё куча времени»; крупно — «а до встречи…»; карта: путь
«25 минут»; напоминание «Встреча» зачёркнуто, встаёт «Выходить»; часы считают назад 25 минут от трёх; одно
напоминание «Выходить»; «КОТ»; Макс у переговорки раньше всех, часы без пяти три — якорь-петля «ВСТРЕЧА В ТРИ /
НА МЕСТЕ БЕЗ ПЯТИ».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
import nf_draw  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, clamp, defs, dust, ease_io, ease_out, face, maks,  # noqa: E402
                    pop, ptext, rays, side, txt)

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
HOOK_HIT = round(S(F("встречу")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
BLUE = "#3d5fe0"


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=320, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, col="#ffd890", walk=None):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    kw = dict(walk=walk) if walk is not None else {}
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop, **kw)
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return sr.cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def tap(t, k=1.0, f=13):
    return [(-140, 430), (220 + 40 * k * abs(math.sin(t * f)), 250 - 50 * k * abs(math.sin(t * f)))]


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def _side(scr, mood, z, dx, punches, col="#ffd890", glow=0.8, hands=None, place="office", hx=325, buzz=None):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk="k", col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx,
                                buzz=buzz(t) if buzz else 0.0)


# ---------------------------------------------------------------- предметы
def bell(x, y, s, t, ring=0.0, col=ORANGE):
    rt = ring * 16 * math.sin(t * 40)
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rt:.1f}) scale({s:.2f})"><path d="M-30,20 Q-30,-34 0,-34 Q30,-34 30,20 L38,28 L-38,28 Z" fill="{col}"/>'
            f'<circle cx="0" cy="34" r="9" fill="{col}"/><circle cx="0" cy="-38" r="6" fill="{col}"/></g>')


def reminder(x, y, w, t, t_in, text, col=ORANGE, strike=0.0, ring=0.0, h=118, size=46, name=None):
    """Строка-напоминание: колокольчик и текст; въезжает сверху на t_in; strike — красная черта поверх."""
    a = clamp(pop(t, t_in, 0.22))
    if a <= 0:
        return ""
    dy = -80 * (1 - ease_out(a))
    jx = ring * 6 * math.sin(t * 70)
    o = [f'<g transform="translate({jx:.1f} {dy:.0f})" opacity="{a * (1 - 0.45 * strike):.2f}">',
         f'<rect{f" data-ck=\"panel\" data-n=\"{name}\"" if name else ""} x="{x}" y="{y}" width="{w}" height="{h}" rx="28" fill="#2c3350" stroke="{col}" stroke-width="6"/>',
         bell(x + 62, y + h / 2 - 4, 1.0, t, ring, col), ptext(x + 120, y + h / 2 + size * 0.36, w - 150, text, size, "#ffffff", 800)[0]]
    if strike > 0:
        o.append(f'<path d="M{x + 30},{y + h / 2:.0f} L{x + 30 + (w - 60) * ease_out(strike):.0f},{y + h / 2 - 6:.0f}" stroke="{RED}" stroke-width="12" stroke-linecap="round"/>')
    o.append('</g>')
    return "".join(o)


def wall_clock(x, y, r, t, minutes, col=RED, sector=None, name="clock"):
    """Круглые часы: minutes — минут от полудня (15:00 = 180); sector=(m0, m1) — закрашенный сектор минутной стрелки."""
    am = 2 * math.pi * (minutes % 60) / 60 - math.pi / 2
    ah = 2 * math.pi * ((minutes / 60) % 12) / 12 - math.pi / 2
    o = [f'<circle data-ck="panel" data-n="{name}" cx="{x}" cy="{y}" r="{r}" fill="#f4efe2" stroke="#24304f" stroke-width="14"/>']
    if sector:
        a0 = 2 * math.pi * (sector[0] % 60) / 60 - math.pi / 2
        a1 = 2 * math.pi * (sector[1] % 60) / 60 - math.pi / 2
        large = 1 if abs(sector[1] - sector[0]) > 30 else 0
        sw = 1 if sector[1] > sector[0] else 0
        o.append(f'<path d="M{x},{y} L{x + r * 0.86 * math.cos(a0):.1f},{y + r * 0.86 * math.sin(a0):.1f} A{r * 0.86:.0f},{r * 0.86:.0f} 0 {large} {sw} '
                 f'{x + r * 0.86 * math.cos(a1):.1f},{y + r * 0.86 * math.sin(a1):.1f} Z" fill="{ORANGE}" opacity=".45"/>')
    o += [f'<path d="M{x + r * 0.82 * math.cos(k * math.pi / 6):.0f},{y + r * 0.82 * math.sin(k * math.pi / 6):.0f} L{x + r * 0.92 * math.cos(k * math.pi / 6):.0f},'
          f'{y + r * 0.92 * math.sin(k * math.pi / 6):.0f}" stroke="#24304f" stroke-width="8"/>' for k in range(12)]
    o.append(f'<path d="M{x},{y} L{x + r * 0.5 * math.cos(ah):.0f},{y + r * 0.5 * math.sin(ah):.0f}" stroke="#24304f" stroke-width="16" stroke-linecap="round"/>'
             f'<path d="M{x},{y} L{x + r * 0.78 * math.cos(am):.0f},{y + r * 0.78 * math.sin(am):.0f}" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'
             f'<circle cx="{x}" cy="{y}" r="14" fill="#24304f"/>')
    return "".join(o)


def stamp(x, y, t, t0, text, col=RED, size=88, w=380, rot=-8):
    a = clamp(pop(t, t0, 0.22))
    if a <= 0:
        return ""
    sc = 1.35 - 0.35 * ease_out(a) + 0.02 * math.sin(t * 8)
    return (f'<g data-ck="label" data-n="stamp" opacity="{a:.2f}" transform="translate({x} {y}) rotate({rot}) scale({sc:.3f})">'
            f'<rect x="{-w / 2}" y="-70" width="{w}" height="140" rx="18" fill="{PAPER}" stroke="{col}" stroke-width="10"/>' + txt(0, 30, text, size, col, 900) + '</g>')


# ---------------------------------------------------------------- экраны
def scr_six(x, y, w, h, t, t0):
    """Хук: шесть напоминаний «Встреча» въезжают одно за другим, счётчик «6»."""
    o = [head(x, y, w, "Напоминания")]
    n = 0
    for k in range(6):
        at = 0.05 + 0.13 * k
        if t >= at:
            n = k + 1
        o.append(reminder(x + 20, y + 175 + 104 * k, w - 40, t, at, "Встреча", ORANGE, 0.0, 1.0 if t - at < 0.4 else 0.3, h=92, size=40))
    sc = 1 + 0.3 * bump(t, 0.05 + 0.13 * (n - 1), 0.25) + 0.2 * bump(t, S(F("Шесть")), 0.4)
    o.append(f'<g transform="translate({x + w - 60} {y + 75}) scale({sc:.3f})"><circle r="44" fill="{RED}"/>' + txt(0, 20, str(max(n, 1)), 58, "#ffffff", 900) + '</g>')
    return "".join(o)


def scr_ring(x, y, w, h, t, t0):
    """«Напоминание звенит: встреча в три»: одно большое напоминание «Встреча в 15:00» дрожит и звенит."""
    o = [head(x, y, w, "Напоминание")]
    ring = 1.0 if t < S(F("я")) + 0.5 else 0.4
    o.append(bell(x + w / 2, y + 380, 3.0, t, ring))
    for k in range(3):
        ph = (t * 2.2 + k / 3) % 1.0
        o.append(f'<circle cx="{x + w / 2:.0f}" cy="{y + 370}" r="{110 + 150 * ph:.0f}" fill="none" stroke="{ORANGE}" stroke-width="8" opacity="{ring * (1 - ph) * 0.8:.2f}"/>')
    o.append(reminder(x + 20, y + 620, w - 40, t, t0 + 0.05, "Встреча", ORANGE, 0.0, ring, h=110, size=50))
    a = clamp(pop(t, S(F("три")) - 0.05, 0.25))
    o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {y + 860}) scale({1.3 - 0.3 * ease_out(a) + 0.05 * bump(t, S(F("три")), 0.4):.3f})">'
             + txt(0, 30, "15:00", 96, GOLD, 900) + '</g>')
    return "".join(o)


def scr_map(x, y, w, h, t, t0):
    """«двадцать пять минут дороги»: карта, путь рисуется от офиса к встрече, машинка едет, «25 минут»."""
    o = [head(x, y, w, "Карта"), f'<rect x="{x}" y="{y + 150}" width="{w}" height="{h - 150}" fill="#1f2a3e"/>']
    for k in range(6):
        o.append(f'<rect x="{x + 20 + 80 * k}" y="{y + 200 + (k * 97) % 300}" width="60" height="{120 + (k * 53) % 140}" rx="10" fill="#26344d"/>')
    pts = [(x + 90, y + 860), (x + 90, y + 620), (x + 300, y + 620), (x + 300, y + 380), (x + w - 90, y + 380)]
    u = ease_io(clamp((t - t0 - 0.1) / 0.9))
    segs = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot, left = sum(segs), sum(segs) * u
    d = f"M{pts[0][0]},{pts[0][1]}"
    cx, cy = pts[0]
    for i, sl in enumerate(segs):
        if left <= 0:
            break
        f_ = min(1.0, left / sl)
        cx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f_
        cy = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f_
        d += f" L{cx:.0f},{cy:.0f}"
        left -= sl
    o.append(f'<path d="{d}" stroke="{ORANGE}" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="34 18"/>')
    o.append(f'<circle cx="{pts[0][0]}" cy="{pts[0][1]}" r="26" fill="{BLUE}"/>')
    o.append(f'<path d="M{pts[-1][0]},{pts[-1][1] - 10} m-30,-30 a30,30 0 1,1 60,0 c0,30 -30,60 -30,60 c0,0 -30,-30 -30,-60 Z" fill="{RED}"/>')
    o.append(f'<rect x="{cx - 34:.0f}" y="{cy - 22:.0f}" width="68" height="44" rx="12" fill="{GOLD}" stroke="#101830" stroke-width="5"/>')
    a = clamp(pop(t, S(F("двадцать")), 0.25))
    o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {y + 980}) scale({1.25 - 0.25 * ease_out(a) + 0.06 * bump(t, S(F("минут")), 0.4):.3f})">'
             f'<rect x="-180" y="-60" width="360" height="110" rx="30" fill="{PAPER}"/>' + txt(0, 20, "25 минут", 66, INK, 900) + '</g>')
    return "".join(o)


def scr_swap(x, y, w, h, t, t0):
    """«Я напоминал себе про встречу. А надо было про выход»: «Встреча» зачёркивается, въезжает «Выходить»."""
    o = [head(x, y, w, "Напоминания")]
    st = clamp((t - S(F("встречу", 2)) + 0.05) / 0.35)
    o.append(reminder(x + 20, y + 260, w - 40, t, t0 + 0.05, "Встреча", ORANGE, st, 0.0, h=120, size=48))
    o.append(reminder(x + 20, y + 520, w - 40, t, S(F("выход")) - 0.05, "Выходить", GREEN, 0.0, 1.0 if t > S(F("выход")) else 0.0, h=140, size=56))
    if t > S(F("надо")):
        a = clamp(pop(t, S(F("надо")), 0.3))
        o.append(f'<path d="M{x + w / 2:.0f},{y + 410} l0,{80 * a:.0f}" stroke="{GREEN}" stroke-width="14" stroke-linecap="round" opacity="{a:.2f}"/>'
                 f'<path d="M{x + w / 2 - 30:.0f},{y + 460 + 30 * a:.0f} l30,30 l30,-30" stroke="{GREEN}" stroke-width="14" fill="none" opacity="{a:.2f}"/>')
    return "".join(o)


def scr_one(x, y, w, h, t, t0):
    """«и ставлю одно: «Выходить»»: одно напоминание крупно, звенит и светится зелёным."""
    o = [head(x, y, w, "Напоминания")]
    hit = S(F("Выходить"))
    ring = 1.0 if t > hit else 0.0
    sc = 1 + 0.12 * bump(t, hit, 0.45)
    o.append(f'<g transform="translate({x + w / 2:.0f} {y + 460}) scale({sc:.3f}) translate({-x - w / 2:.0f} {-y - 460})">'
             + reminder(x + 20, y + 390, w - 40, t, t0 + 0.1, "Выходить", GREEN, 0.0, ring, h=150, size=60, name="one") + '</g>')
    if t > hit:
        o.append(rays(x + w / 2, y + 465, t, GREEN, 0.16, 12, 500))
    a = clamp(pop(t, S(F("одно")), 0.25))
    o.append(f'<g opacity="{a:.2f}">' + txt(x + w / 2, y + 760, "одно", 70, GREEN, 900) + '</g>')
    return "".join(o)


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: Макс бежит по улице, в руке телефон, напоминания «Встреча» сыплются одно за другим."""
    s, cy = 1.55, 690
    ph = (500, 420, 470, 860)
    o = [defs(), sr.street(t, t * 3.0), dust(t, 16, 1),
         maks(285, cy, s, t, "panic" if t < HOOK_HIT else "wide", "walk", look=(0.9, 0.3), seed=2.0, shade=0.4, walk=t * 2.6),
         sr.phone(*ph, t, scr_six(*ph, t, 0), glow=1.0, buzz=0.6, col="#ffd890"),
         sr.speed_lines(t, 0, 1080, 380, 1300, 9, "#ffffff", 0.35, 3)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def late_face(t, t0, t1):
    """«и я всё равно опоздал!»: крупно Макс на бегу, пот, линии скорости, штамп «ОПОЗДАЛ»."""
    front = sr.speed_lines(t, 0, 1080, 300, 1300, 10, "#ffffff", 0.4, 5) + f'<rect x="-600" y="-600" width="2400" height="2800" fill="{RED}" opacity="{0.25 * bump(t, S(F("опоздал")), 0.5):.2f}"/>'
    return face(t, t0, t1, "panic", (0.6, 0.0), "#ffb0a0", 0.14, spk="k", z=(1.02, 1.14), punches=[(S(F("равно")), 0.05), (S(F("опоздал")), 0.08)],
                place="street", extra=sr.sweat(560, 560, t, 1.0) + front, s=2.0, cx=400 + 12 * math.sin(t * 9), cy=700, dx=0.6)


def calm(t, t0, t1):
    """«А я думаю: ещё куча времени»: Макс спокойно печатает, часы на стене без двадцати три, облачко «куча времени»."""
    back = wall_clock(790, 520, 170, t, 160 + (t - t0) * 2)
    b = clamp(pop(t, S(F("ещё")) - 0.05, 0.25))
    th = (f'<g opacity="{b:.2f}" transform="translate(760 {870 + 8 * math.sin(t * 4):.0f}) scale({0.7 + 0.3 * ease_out(b):.3f})">'
          f'<rect data-ck="panel" data-n="thought" x="-230" y="-80" width="460" height="160" rx="70" fill="{PAPER}" stroke="#24304f" stroke-width="7"/>'
          + txt(0, -8, "ещё куча", 56, INK, 900) + txt(0, 52, "времени", 56, INK, 900) + '</g>')
    front = sr.desk(1180, 380, 1500) + th
    return stage(t, t0, t1, "office", "smirk", back=back, front=front, look=(0.6, 0.5), z=(0.94, 1.06), dx=0.5, pose="hands",
                 hands=[(-130 + 30 * abs(math.sin(t * 11)), 420), (210 + 30 * abs(math.sin(t * 13)), 330 - 30 * abs(math.sin(t * 13)))],
                 punches=[(S(F("думаю")), 0.05), (S(F("куча")), 0.06)])


def realize_face(t, t0, t1):
    """«А до встречи…»: крупно Макс замер, глаза круглые, сзади часы."""
    back = wall_clock(640, 470, 120, t, 160 + (t - t0) * 6)
    return face(t, t0, t1, "wide", (0.6, -0.3), "#ffb0a0", 0.14, spk="k", z=(1.0, 1.16), punches=[(S(F("встречи")), 0.07)],
                place="office", extra_back=back, s=2.0, cx=380, cy=700, dx=-0.6)


def rewind(t, t0, t1):
    """«Теперь считаю назад от встречи»: часы на трёх, минутная стрелка идёт назад на 25 минут, сектор «25 мин»."""
    m0 = 180.0
    u = ease_io(clamp((t - S(F("назад")) + 0.1) / 0.9))
    m = m0 - 25 * u
    back = wall_clock(750, 640, 205, t, m, RED, (m, m0) if u > 0.02 else None)
    a = clamp(pop(t, S(F("встречи", 2)), 0.25))
    back += f'<g opacity="{a:.2f}">' + txt(750, 940, "25 минут назад", 58, ORANGE, 900) + '</g>'
    back += sr.speed_lines(t, 560, 1000, 380, 860, 5, "#ffd890", 0.25 * u, 4)
    return stage(t, t0, t1, "office", "focused", back=back, look=(0.9, -0.2), z=(1.04, 0.94), dx=-0.5, pose="hands",
                 hands=[(-130, 420), (230 + 20 * math.sin(t * 6), 120)], punches=[(S(F("назад")), 0.05), (S(F("встречи", 2)), 0.06)])


def arrive(t, t0, t1):
    """«Встреча в три»: Макс идёт к двери переговорки, табличка «Встреча 15:00»."""
    sign = (f'<rect data-ck="panel" data-n="door" x="620" y="380" width="360" height="760" rx="14" fill="#2c3870" stroke="#101830" stroke-width="10"/>'
            f'<circle cx="940" cy="780" r="16" fill="{GOLD}"/><rect x="650" y="430" width="300" height="150" rx="18" fill="{PAPER}"/>'
            + txt(800, 495, "Встреча", 50, INK, 900) + txt(800, 560, "15:00", 56, ORANGE, 900))
    return stage(t, t0, t1, "office", "smirk", back=sign, look=(0.9, -0.2), z=(0.92, 1.06), dx=0.6, pose="walk", walk=t * 1.6, x=300,
                 punches=[(S(F("Встреча")), 0.05), (S(F("три", 2)), 0.07)])


def loop_shot(t, t0, t1):
    """«Я на месте без пяти»: Макс за столом переговорки первый, часы показывают без пяти три, зелёная галочка."""
    back = wall_clock(750, 520, 150, t, 175 + 0.3 * math.sin(t * 2), GREEN)
    a = clamp(pop(t, S(F("пяти")) - 0.05, 0.25))
    back += (f'<g opacity="{a:.2f}" transform="translate(750 520) scale({1.0 + 0.1 * bump(t, S(F("пяти")), 0.5):.3f})">'
             f'<circle r="{180 + 15 * math.sin(t * 6):.0f}" fill="none" stroke="{GREEN}" stroke-width="12"/></g>') + rays(750, 520, t, GREEN, 0.12 * a, 12, 600)
    front = sr.desk(1180, 380, 1500) + stamp(750, 900, t, S(F("месте")), "НА МЕСТЕ", GREEN, 64, 340)
    return stage(t, t0, t1, "office", "smirk", back=back, front=front, look=(0.9, -0.3), z=(0.94, 1.1), dx=0.7, pose="hands",
                 hands=[(-130 + 30 * abs(math.sin(t * 6)), 420), (230, 400 - 40 * abs(math.sin(t * 5)))],
                 punches=[(S(F("месте")), 0.05), (S(F("пяти")), 0.07), (T_END, 0.05)])


def final_anchor(t):
    """Петля: «ВСТРЕЧА В ТРИ / НА МЕСТЕ БЕЗ ПЯТИ» — как якорь хука сверху."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = []
    for k, (s_, c) in enumerate([("ВСТРЕЧА В ТРИ", "#ffffff"), ("НА МЕСТЕ БЕЗ ПЯТИ", GREEN)]):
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
        (C(F("и")), C(L(2)), late_face),
        (C(L(2)), C(F("А")), _side(scr_ring, "curious", (0.92, 1.04), 0.4, [(S(F("звенит")), 0.06), (S(F("три")), 0.07)], col="#ffd890",
                                   buzz=lambda t: 0.8 if t < S(F("встреча")) + 0.6 else 0.2)),
        (C(F("А")), C(L(3)), calm),
        (C(L(3)), C(F("двадцать")), realize_face),
        (C(F("двадцать")), C(L(4)), _side(scr_map, "shock", (1.04, 0.94), -0.4, [(S(F("двадцать")), 0.06), (S(F("дороги")), 0.06)], col="#ffb0a0",
                                          hands=lambda t: tap(t, 0.8, 10))),
        (C(L(4)), C(L(5)), _side(scr_swap, "focused", (0.92, 1.06), 0.5, [(S(F("встречу", 2)), 0.05), (S(F("выход")), 0.07)], col="#a0ffc8",
                                 hands=lambda t: tap(t, 0.7, 9))),
        (C(L(5)), C(F("и", 2)), rewind),
        (C(F("и", 2)), C(L(6)), _side(scr_one, "smirk", (1.04, 0.94), -0.4, [(S(F("одно")), 0.05), (S(F("Выходить")), 0.07)], col="#a0ffc8",
                                      hands=lambda t: tap(t, 1.0, 12))),
        (C(L(6)), C(L(7)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="office", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("тоже")), S(F("напоминаний", 2))), busy_xy=(900, 1040))),
        (C(L(7)), C(F("Я", 2)), arrive),
        (C(F("Я", 2)), DURATION, loop_shot),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Шесть"): ORANGE, F("встречу"): ORANGE, F("опоздал"): RED, F("звенит"): ORANGE, F("три"): GOLD, F("куча"): GREEN,
        F("двадцать"): RED, F("пять"): RED, F("встречу", 2): ORANGE, F("выход"): GREEN, F("назад"): ORANGE, F("Выходить"): GREEN,
        F("КОТ"): ORANGE, F("три", 2): GOLD, F("пяти"): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("6 НАПОМИНАНИЙ", "#ffffff")], [("ВСЁ РАВНО ОПОЗДАЛ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=120, dy=132, fit=900) + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def frame(t):
    sr.OFFICE[:] = ["9:00", "#ffffff"]
    return _frame(t)


WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "напоминания сыплются"), ("keyboard_soft", 0.45, "напоминания"),
         ("fast_glitch", HOOK_HIT, "«встречу» — удар камерой"), ("riser", S(F("опоздал")) + 0.1, "пик на «опоздал»"),
         ("oof", S(F("опоздал")) + 0.05, "штамп «ОПОЗДАЛ»"), ("keyboard_soft", S(F("всё")), "бег"),
         ("shock", S(F("звенит")), "напоминание звенит"), ("level_up", S(F("три")), "«15:00»"),
         ("typing", c[2] + 0.15, "Макс печатает"), ("keyboard_soft", S(F("ещё")), "облачко «куча времени»"),
         ("fast_glitch", S(F("встречи")), "«а до встречи»"), ("typing", c[4] + 0.15, "путь рисуется"), ("oof", S(F("двадцать")) + 0.05, "«25 минут»"),
         ("keyboard_soft", S(F("дороги")), "машинка едет"), ("typing", c[5] + 0.2, "напоминание «Встреча»"),
         ("fast_glitch", S(F("встречу", 2)), "«Встреча» зачёркнута"), ("level_up", S(F("выход")), "«Выходить»"),
         ("typing", S(F("назад")), "стрелка идёт назад"), ("keyboard_soft", S(F("встречи", 2)), "«25 минут назад»"),
         ("keyboard_soft", S(F("одно")), "одно напоминание"), ("level_up", S(F("Выходить")), "«Выходить» звенит"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("тоже")), "сердечки"), ("level_up", S(F("напоминаний", 2)), "кот прыгает"),
         ("keyboard_soft", S(F("Встреча")), "табличка «Встреча»"), ("shock", S(F("месте")), "«НА МЕСТЕ»"), ("level_up", S(F("пяти")), "без пяти три"),
         ("keyboard_soft", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
