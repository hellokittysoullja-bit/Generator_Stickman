"""Рилс 148 «Пять минут» — Макс от первого лица (формат «Никиты», как 145–147, 176). Реплики — episode.py;
общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «5 МИНУТ / 9 ЧАСОВ» с кадра 0; Макс за ноутбуком двигает «Аа», часы на стене летят 18:00 → 3:00; влёт
hook_cam, удар на «шрифт». Дальше: крупно Макс в шоке, часы «3:00»; «Аа» сияет; отчёт «нужен утром» — пустой; месяц, в
каждой неделе красная ночь; лупа проходит мимо «важного» и встаёт на «интересное»; таймер 45:00; таймер звенит и вопрос
«Это то, что нужно сейчас?»; «КОТ»; шрифт всё ещё сияет — якорь-петля «ШРИФТ / ВСЁ ЕЩЁ ИДЕАЛЬНЫЙ».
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
HOOK_HIT = round(S(F("шрифт")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
T_3AM = S(F("очнулся")) - 0.2          # часы хука доходят до 3:00


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, col="#ffd890"):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop)
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return sr.cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def tap(t, k=1.0, f=13):
    return [(-140, 430), (220 + 40 * k * abs(math.sin(t * f)), 250 - 50 * k * abs(math.sin(t * f)))]


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def _side(scr, mood, z, dx, punches, col="#ffd890", glow=0.8, hands=None, place="office_night", hx=None):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk="k", col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx)


# ---------------------------------------------------------------- предметы
def clock_of(u):
    """18:00 → 3:00 по u 0…1."""
    m = int(18 * 60 + u * 9 * 60) % (24 * 60)
    return f"{m // 60}:{m % 60:02d}"


def wall_clock(x, y, text, col="#ffffff", shake=0.0, t=0.0, sc=1.0):
    sx = shake * 8 * math.sin(t * 47)
    return (f'<g transform="translate({sx:.1f} 0) translate({x} {y}) scale({sc}) translate({-x} {-y})"><rect data-ck="panel" data-n="wallclock" x="{x - 160}" y="{y - 75}" width="320" height="150" rx="26" '
            f'fill="#0c0e16" stroke="#3a4a80" stroke-width="8"/>' + txt(x, y + 34, text, 96, col, 900) + '</g>')


def glyph(cx, cy, size, t, glow=1.0):
    """Буквы «Аа» шрифтом, вокруг искры."""
    o = [rays(cx, cy, t, GOLD, 0.12 * glow, 12, size * 2.6)]
    for k in range(5):
        a = k * 1.26 + t * 1.7
        o.append(sr.star(cx + size * 1.05 * math.cos(a), cy + size * 0.8 * math.sin(a), (14 + 10 * abs(math.sin(t * 6 + k))) * glow, GOLD))
    o.append(f'<text x="{cx:.0f}" y="{cy + size * 0.36:.0f}" font-family="Onest" font-weight="900" font-size="{size:.0f}" text-anchor="middle" '
             f'fill="{GOLD}" stroke="#7a4a00" stroke-width="6" paint-order="stroke">Аа</text>')
    return "".join(o)


def laptop(x, y, w, t, inner, glow=1.0):
    """Ноутбук экраном к нам: inner(x0, y0, w, h) — что на экране."""
    h = w * 0.62
    x0, y0 = x - w / 2, y - h
    return (f'<ellipse cx="{x:.0f}" cy="{y0 + h / 2:.0f}" rx="{w * 0.9:.0f}" ry="{h:.0f}" fill="url(#scr)" opacity="{0.5 * glow:.2f}"/>'
            f'<rect data-ck="panel" data-n="laptop" x="{x0 - 16:.0f}" y="{y0 - 16:.0f}" width="{w + 32:.0f}" height="{h + 32:.0f}" rx="22" fill="#1a2140" '
            f'stroke="#3a4a80" stroke-width="7"/><rect x="{x0:.0f}" y="{y0:.0f}" width="{w:.0f}" height="{h:.0f}" rx="10" fill="#0f1426"/>'
            + inner(x0, y0, w, h)
            + f'<path d="M{x0 - 60:.0f},{y + 16:.0f} L{x0 + w + 60:.0f},{y + 16:.0f} L{x0 + w + 20:.0f},{y + 60:.0f} L{x0 - 20:.0f},{y + 60:.0f} Z" '
              'fill="#3a4a80" stroke="#101830" stroke-width="6"/>')


def font_screen(t, glow=1.0, slide=0.0):
    """Экран ноутбука: «Аа» и ползунок кегля — Макс правит шрифт."""
    def inner(x0, y0, w, h):
        kx = x0 + 40 + (w - 80) * (0.5 + 0.4 * slide)
        return (glyph(x0 + w / 2, y0 + h * 0.42, h * 0.5, t, glow)
                + f'<rect x="{x0 + 40:.0f}" y="{y0 + h - 50:.0f}" width="{w - 80:.0f}" height="12" rx="6" fill="#3a3f55"/>'
                + f'<circle cx="{kx:.0f}" cy="{y0 + h - 44:.0f}" r="20" fill="{GOLD}"/>')
    return inner


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: ночь в офисе, Макс за ноутбуком тянет ползунок шрифта, часы на стене летят 18:00 → 3:00."""
    s, cy = 1.62, 676
    u = ease_io(clamp(t / T_3AM))
    late = t >= T_3AM
    sl = math.sin(t * 9)
    o = [defs(), sr.place_bg(t, "office_night"), dust(t, 20, 1),
         wall_clock(790, 520, clock_of(u), RED if late else "#ffffff", 1.0 - u + (0.6 if late else 0), t),
         sr.desk(1180, 380, 1500),
         laptop(720, 1150, 360, t, font_screen(t, 0.7 + 0.5 * bump(t, HOOK_HIT, 0.5), sl)),
         maks(290, cy, s, t, "focused" if t < HOOK_HIT else "wide", "hands", look=(0.9, 0.4), seed=2.0, shade=0.4,
              hands=[(-130, 420), (210 + 40 * sl, 330 - 30 * abs(sl))]),
         sr.speed_lines(t, 600, 1080, 380, 680, 6, "#ffd890", 0.3 * (1 - u) + 0.05, 3)]
    sr.LAMP[0] = 1.0
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def shock_face(t, t0, t1):
    """«и очнулся в три ночи!»: крупно Макс в шоке, часы «3:00» дрожат красным."""
    a = bump(t, S(F("три")), 0.45)
    back = wall_clock(350, 560, "3:00", RED, 0.5 + a, t, 0.75) + f'<circle cx="350" cy="560" r="{200 + 40 * a:.0f}" fill="url(#rglow)" opacity="{0.4 + 0.4 * a:.2f}"/>'
    return face(t, t0, t1, "shock", (0.6, -0.3), "#ffb0a0", 0.14, spk="k", z=(1.02, 1.14), punches=[(S(F("очнулся")), 0.06), (S(F("ночи")), 0.07)],
                place="office_night", extra_back=back, s=2.0, cx=600, cy=680, dx=0.4, extra=sr.sweat(780, 520, t, 1.0))


def scr_font(x, y, w, h, t, t0):
    o = [head(x, y, w, "Шрифт"), glyph(x + w / 2, y + 460, 230 * (1 + 0.08 * bump(t, S(F("идеальный")), 0.4)), t)]
    a = clamp(pop(t, S(F("идеальный")) + 0.05, 0.25))
    if a > 0:
        o.append(sr.check_mark(x + w / 2, y + h - 190, 90, a))
    return "".join(o)


def scr_report(x, y, w, h, t, t0):
    """«Отчёт, который был нужен утром, пустой»: лист без строк, курсор мигает, на «пустой» — красная печать."""
    o = [head(x, y, w, "Отчёт"), f'<rect x="{x + 30}" y="{y + 190}" width="{w - 60}" height="{h - 230}" rx="16" fill="{PAPER}"/>']
    a = clamp(pop(t, S(F("утром")) - 0.05, 0.25))
    o.append(f'<g opacity="{a:.2f}"><rect x="{x + 60}" y="{y + 220}" width="{w - 120}" height="100" rx="20" fill="#ffe2b0" stroke="{ORANGE}" stroke-width="5"/>'
             + txt(x + w / 2, y + 290, "нужен утром", 50, INK, 900) + '</g>')
    if (t * 2.2) % 1 < 0.55:
        o.append(f'<rect x="{x + 70}" y="{y + 380}" width="8" height="70" fill="{INK}"/>')
    b = clamp(pop(t, S(F("пустой")), 0.22))
    if b > 0:
        sc = 1.4 - 0.4 * ease_out(b)
        o.append(f'<g opacity="{b:.2f}" transform="translate({x + w / 2:.0f} {y + 700}) rotate(-12) scale({sc:.3f})">'
                 f'<rect x="-190" y="-70" width="380" height="140" rx="18" fill="none" stroke="{RED}" stroke-width="10"/>'
                 + txt(0, 30, "ПУСТОЙ", 84, RED, 900) + '</g>')
    return "".join(o)


def moon(x, y, r, col=RED):
    return f'<path d="M{x + r * 0.3:.0f},{y - r:.0f} A{r},{r} 0 1 0 {x + r * 0.3:.0f},{y + r:.0f} A{r * 0.75:.0f},{r * 0.9:.0f} 0 1 1 {x + r * 0.3:.0f},{y - r:.0f} Z" fill="{col}"/>'


def scr_month(x, y, w, h, t, t0):
    """«почти каждую неделю»: месяц 4 × 7, в каждой неделе выскакивает красная ночь с луной."""
    o = [head(x, y, w, "Месяц")]
    cw = (w - 60 - 6 * 8) / 7
    nights = [(0, 4), (1, 2), (2, 5), (3, 3)]
    for r in range(4):
        for d in range(7):
            cx, cy = x + 30 + d * (cw + 8), y + 200 + r * (cw + 40)
            hot = (r, d) in nights
            at = t0 + 0.25 + 0.42 * r
            a = clamp(pop(t, at, 0.2)) if hot else 0.0
            o.append(f'<rect x="{cx:.0f}" y="{cy:.0f}" width="{cw:.0f}" height="{cw:.0f}" rx="10" fill="{"#5a1a22" if a > 0 else "#222a40"}" '
                     f'stroke="{RED if a > 0 else "#3a3f55"}" stroke-width="{4 + 4 * a:.0f}"/>')
            if a > 0:
                o.append(f'<g transform="translate({cx + cw / 2:.0f} {cy + cw / 2:.0f}) scale({0.6 + 0.4 * ease_out(a) + 0.1 * bump(t, S(F("каждую")), 0.4) + 0.12 * math.sin(t * 9 + r):.3f}) rotate({15 * math.sin(t * 6 + r):.0f})">'
                         + moon(0, 0, cw * 0.32) + '</g>')
    return "".join(o)


def card(x, y, w, h, title, inner, col, a=1.0, name="card"):
    return (f'<g opacity="{a:.2f}"><rect data-ck="panel" data-n="{name}" x="{x - w / 2:.0f}" y="{y - h / 2:.0f}" width="{w}" height="{h}" rx="28" '
            f'fill="#1c2236" stroke="{col}" stroke-width="7"/>' + txt(x, y - h / 2 + 70, title, 48, col, 900) + inner + '</g>')


def report_icon(x, y, grey=0.0):
    c = "#9aa6b8" if grey else PAPER
    return (f'<rect x="{x - 70}" y="{y - 80}" width="140" height="170" rx="10" fill="{c}"/>'
            + "".join(f'<rect x="{x - 50}" y="{y - 50 + 30 * k}" width="{100 - 20 * (k % 2)}" height="12" rx="6" fill="#c9c2b0"/>' for k in range(4)))


def loupe(x, y, r, t):
    return (f'<g transform="rotate({8 * math.sin(t * 4):.1f} {x:.0f} {y:.0f})"><circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#9cc0ff" fill-opacity=".18" '
            f'stroke="#e8edf3" stroke-width="16"/><path d="M{x + r * 0.7:.0f},{y + r * 0.7:.0f} l{r * 0.8:.0f},{r * 0.8:.0f}" stroke="#8a5a32" '
            f'stroke-width="30" stroke-linecap="round"/></g>')


def focus_shot(t, t0, t1, part):
    """Лупа гиперфокуса: part 0 — проходит мимо «Важное» (отчёт), part 1 — встаёт на «Интересное» («Аа»)."""
    imp, fun = (770, 560), (770, 1020)
    if part == 0:
        u = ease_io(clamp((t - S(F("важное")) + 0.1) / 0.45))
        lx, ly = imp[0] + 40 * math.sin(t * 6) * (1 - u), imp[1] + (fun[1] - imp[1]) * 0.45 * u
        grey = clamp((t - S(F("важное"))) / 0.3)
        fa = 0.55
    else:
        u = ease_out(clamp((t - t0) / 0.35))
        lx, ly = fun[0] + 10 * math.sin(t * 3), imp[1] + (fun[1] - imp[1]) * (0.45 + 0.55 * u)
        grey, fa = 1.0, 1.0
    g = 0.4 + 0.6 * fa + (0.3 * bump(t, S(F("интересное")), 0.5) if part else 0)
    back = (card(imp[0], imp[1], 330, 380, "Важное", report_icon(imp[0], imp[1] + 40, grey), "#9aa6b8" if grey else "#ffffff", 1 - 0.45 * grey, "imp")
            + card(fun[0], fun[1], 330, 380, "Интересное", glyph(fun[0], fun[1] + 40, 120, t, g), GOLD, fa, "fun"))
    if grey > 0:
        back += sr.cross_mark(imp[0], imp[1] + 40, 90, grey * 0.8)
    front = loupe(lx - 30, ly + 20, 120, t)
    return stage(t, t0, t1, "office_night", "focused" if part == 0 else "wide", back=back, front=front, look=(0.9, -0.3 + 0.9 * part),
                 z=[(0.92, 1.04), (1.04, 0.94)][part], dx=[0.6, -0.6][part], pose="hands", hands=[(-130, 420), (230, 300 - 40 * part)],
                 punches=[(S(F("важное")), 0.05)] if part == 0 else [(S(F("интересное")), 0.07)])


def scr_timer(x, y, w, h, t, t0):
    o = [head(x, y, w, "Таймер"), mk.timer_ring(x + w / 2, y + 470, 200, t, S(F("минут", 2)) + 0.2, 45 * 60, 20.0)]
    a = clamp(pop(t, S(F("сорок")), 0.25))
    o.append(f'<g opacity="{a:.2f}">' + txt(x + w / 2, y + 820, "45 минут", 66, GREEN, 900) + '</g>')
    return "".join(o)


def ring_shot(t, t0, t1, z=(1.04, 0.94)):
    """«и один вопрос: это то, что нужно сейчас?»: таймер «00:00» звенит, табличка с вопросом выскакивает."""
    sh = 1.0 if t < S(F("это")) else 0.6
    sx = 12 * sh * math.sin(t * 52)
    ring = (f'<g transform="translate({sx:.1f} 0)">' + mk.timer_ring(810, 470, 150, t, -100, 1, 1.0, RED) + '</g>'
            + "".join(f'<path d="M{810 + d * (190 + 30 * k)},{400} q{d * 30},70 0,140" stroke="{RED}" stroke-width="10" fill="none" '
                      f'opacity="{sh * (0.4 + 0.5 * abs(math.sin(t * 14 + k))):.2f}"/>' for d in (-1, 1) for k in range(2)))
    a = clamp(pop(t, S(F("это")) - 0.05, 0.3))
    q = (f'<g opacity="{a:.2f}" transform="translate(760 {930 + 80 * (1 - ease_out(a)):.0f}) rotate({-3 + 4 * math.sin(t * 6):.1f}) scale({1 + 0.04 * math.sin(t * 9):.3f})">'
         f'<rect data-ck="panel" data-n="question" x="-210" y="-180" width="420" height="360" rx="30" fill="{PAPER}" stroke="#101830" stroke-width="8"/>'
         + txt(0, -75, "Это то,", 60, INK, 900) + txt(0, 10, "что нужно", 60, INK, 900) + txt(0, 95, "сейчас?", 60, ORANGE, 900) + '</g>')
    return stage(t, t0, t1, "office_night", "curious", back=ring, front=q, look=(0.9, 0.0), z=z, dx=-0.3, x=330, pose="hands",
                 hands=[(-130, 420), (220, 260)], punches=[(S(F("вопрос")), 0.06), (S(F("нужно")), 0.05), (S(F("сейчас")), 0.06)])


def loop_shot(t, t0, t1):
    """«А шрифт? Всё ещё идеальный.»: Макс у ноутбука, «Аа» сияет, Макс доволен — петля к хуку."""
    front = sr.desk(1180, 380, 1500) + laptop(720, 1150, 360, t, font_screen(t, 1.0 + 0.4 * bump(t, S(F("идеальный", 2)), 0.5), 0.3 * math.sin(t * 2)))
    return stage(t, t0, t1, "office_night", "curious" if t < S(F("Всё")) else "smirk", front=front + sr.speed_lines(t, 560, 1080, 380, 900, 6, "#ffd890", 0.25, 9), look=(0.9, 0.4), z=(0.94, 1.06), dx=0.5,
                 pose="hands", hands=[(-130 + 30 * abs(math.sin(t * 12)), 420), (210 + 40 * abs(math.sin(t * 14)), 330 - 30 * abs(math.sin(t * 14)))], punches=[(S(F("шрифт", 2)), 0.05), (S(F("идеальный", 2)), 0.06)])


def week_face(t, t0, t1):
    """«каждую неделю»: крупно усталый Макс, вокруг головы по одной выскакивают красные луны — ночь за ночью."""
    o = []
    for k in range(4):
        a = clamp(pop(t, t0 + 0.05 + 0.18 * k, 0.2))
        if a <= 0:
            continue
        ang = -2.5 + 0.75 * k
        x, y = 480 + 330 * math.cos(ang + 0.15 * math.sin(t * 3)), 520 + 260 * math.sin(ang)
        o.append(f'<g transform="translate({x:.0f} {y:.0f}) scale({(0.6 + 0.4 * ease_out(a)) * (1 + 0.1 * math.sin(t * 8 + k)):.3f}) '
                 f'rotate({20 * math.sin(t * 5 + k):.0f})">' + moon(0, 0, 50) + '</g>')
    return face(t, t0, t1, "tired", (-0.3, 0.2), "#ffb0a0", 0.14, spk="k", z=(1.1, 1.0), punches=[(S(F("неделю")), 0.06)],
                place="office_night", extra_back="".join(o), s=2.0, cx=480, cy=680, dx=-0.6)


def ask_face(t, t0, t1):
    """«А шрифт?»: крупно Макс с хитрым прищуром, золотое сияние «Аа» снизу."""
    return face(t, t0, t1, "curious", (0.6, 0.4), "#ffe2b0", 0.18, spk="k", z=(1.02, 1.12), punches=[(S(F("шрифт", 2)), 0.06)],
                place="office_night", extra_back=rays(760, 1100, t, GOLD, 0.14, 12, 900), s=2.0, cx=420, cy=680, dx=0.6)


def final_anchor(t):
    """Петля: «ШРИФТ / ВСЁ ЕЩЁ ИДЕАЛЬНЫЙ» — как якорь хука сверху."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = []
    for k, (s_, c) in enumerate([("ШРИФТ", "#ffffff"), ("ВСЁ ЕЩЁ ИДЕАЛЬНЫЙ", GOLD)]):
        row = f'<text x="540" y="{150 + 112 * k}" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="{c}">{s_}</tspan></text>'
        wd = nf_draw.font(100).getlength(s_) - 4 * len(s_) + 14
        if wd > 900:
            row = f'<g transform="translate(540 0) scale({900 / wd:.4f} 1) translate(-540 0)">{row}</g>'
        rows.append(row)
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("очнулся")), p_hook),
        (C(F("очнулся")), C(L(2)), shock_face),
        (C(L(2)), C(F("Отчёт")), _side(scr_font, "smirk", (0.92, 1.04), 0.4, [(S(F("идеальный")), 0.06)], col="#ffe2b0", glow=1.0, hx=325)),
        (C(F("Отчёт")), C(L(3)), _side(scr_report, "shock", (1.04, 0.94), -0.4, [(S(F("утром")), 0.05), (S(F("пустой")), 0.07)], col="#ffb0a0",
                                       hands=lambda t: tap(t, 0.6, 8))),
        (C(L(3)), C(F("каждую")), _side(scr_month, "tired", (0.9, 1.08), 0.6, [(S(F("выпадаю")), 0.06), (S(F("каждую")), 0.06), (S(F("неделю")), 0.05)], col="#ffb0a0", hands=lambda t: tap(t, 1.0, 11))),
        (C(F("каждую")), C(L(4)), week_face),
        (C(L(4)), C(F("он")), lambda t, a, b: focus_shot(t, a, b, 0)),
        (C(F("он")), C(L(5)), lambda t, a, b: focus_shot(t, a, b, 1)),
        (C(L(5)), C(F("и", 2)), _side(scr_timer, "focused", (1.0, 1.06), 0.0, [(S(F("сорок")), 0.06)], col="#a0ffc8", hands=lambda t: tap(t, 0.8, 9),
                                      hx=325)),
        (C(F("и", 2)), C(F("нужно")), ring_shot),
        (C(F("нужно")), C(L(6)), lambda t, a, b: ring_shot(t, a, b, (1.0, 0.95))),
        (C(L(6)), C(L(7)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="office_night", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("если")), S(F("часы"))), busy_xy=(900, 1040))),
        (C(L(7)), C(F("Всё")), ask_face),
        (C(F("Всё")), DURATION, loop_shot),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("пять"): GOLD, F("шрифт"): GOLD, F("три"): RED, F("ночи"): RED, F("идеальный"): GOLD, F("утром"): ORANGE, F("пустой"): RED,
        F("каждую"): RED, F("важное"): ORANGE, F("интересное"): GOLD, F("сорок"): GREEN, F("пять", 2): GREEN, F("сейчас"): ORANGE,
        F("КОТ"): ORANGE, F("идеальный", 2): GOLD}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("5 МИНУТ", "#ffffff")], [("9 ЧАСОВ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=120, dy=132, fit=900) + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def frame(t):
    sr.OFFICE[:] = ["3:00", RED]
    sr.LAMP[0] = 1.0
    return _frame(t)


WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "часы летят с 0 с"), ("keyboard_soft", 0.55, "ползунок шрифта"),
         ("typing", 0.95, "часы летят"), ("fast_glitch", HOOK_HIT, "«шрифт» — удар камерой"), ("riser", S(F("ночи")) + 0.1, "пик на «ночи»"),
         ("shock", S(F("три")), "часы 3:00"), ("level_up", S(F("идеальный")) + 0.05, "«Аа» сияет, галочка"),
         ("keyboard_soft", S(F("утром")), "«нужен утром»"), ("oof", S(F("пустой")) + 0.05, "печать «ПУСТОЙ»"),
         ("typing", c[3] + 0.25, "красные ночи по неделям"), ("fast_glitch", S(F("каждую")), "«каждую неделю»"),
         ("keyboard_soft", S(F("Гиперфокус")) + 0.1, "лупа"), ("oof", S(F("важное")) + 0.05, "важное гаснет"),
         ("level_up", S(F("интересное")) + 0.05, "лупа на «интересное»"), ("typing", c[6] + 0.2, "таймер 45:00"),
         ("keyboard_soft", S(F("сорок")), "45 минут"), ("shock", c[7] + 0.05, "таймер звенит"), ("fast_glitch", S(F("вопрос")), "«вопрос»"),
         ("level_up", S(F("сейчас")) + 0.05, "табличка с вопросом"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("keyboard_soft", S(F("если")), "сердечки"), ("level_up", S(F("часы")), "кот прыгает"),
         ("keyboard_soft", S(F("шрифт", 2)) + 0.05, "«А шрифт?»"), ("level_up", S(F("идеальный", 2)) + 0.05, "«Аа» сияет"),
         ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "золотая строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
