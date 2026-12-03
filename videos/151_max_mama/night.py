"""Рилс 151 «Дедлайны помню, маму нет» — Макс от первого лица, мама — голос из телефона (формат «Никиты», как 145–150).
Реплики — episode.py; общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «20 ДЕДЛАЙНОВ / 1 ЗАБЫЛ» с кадра 0; рабочий календарь сыплет напоминаниями, счётчик дедлайнов 1 → 20; влёт
hook_cam, удар на «дедлайнов». Дальше: «ДР мамы» гаснет и перечёркнут, Макс в шоке; поздний звонок, часы 23:00; звонок
«Мама», мама говорит; Макс виновато; рабочий календарь звенит; личный календарь пустой, торт только в мыслях; «Мама ДР»
встаёт в рабочий календарь, напоминание за 3 дня, Макс с цветами; «КОТ»; утро, часы 9:00, Макс звонит первым —
якорь-петля «ПОЗВОНИЛ ПЕРВЫМ / В 9:00».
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
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 2.7, 0.5, 0.1
sr.CLOCK[0] = False
sr.MESS[0] = 0.0
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("дедлайнов")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
PINK = "#ff6fa8"


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, col="#ffd890", phone=None):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop, phone=phone)
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return sr.cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def tap(t, k=1.0, f=13):
    return [(-140, 430), (220 + 40 * k * abs(math.sin(t * f)), 250 - 50 * k * abs(math.sin(t * f)))]


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def _side(scr, mood, z, dx, punches, col="#cfe0ff", glow=0.8, hands=None, place="office", hx=None, spk="k"):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk=spk, col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx)


# ---------------------------------------------------------------- предметы
def bell(x, y, s, t, ring=1.0):
    r = 18 * ring * math.sin(t * 30)
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({r:.1f}) scale({s:.2f})"><path d="M-40,20 Q-40,-50 0,-55 Q40,-50 40,20 L52,34 L-52,34 Z" fill="{GOLD}" '
            'stroke="#7a4a00" stroke-width="6"/><circle cy="44" r="12" fill="#7a4a00"/></g>')


def cake(x, y, s, a=1.0, grey=0.0):
    c1, c2 = ("#9aa6b8", "#7a8096") if grey else (PINK, "#ffe2b0")
    return (f'<g opacity="{a:.2f}" transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-90" y="-20" width="180" height="90" rx="14" fill="{c1}" stroke="#101830" stroke-width="6"/>'
            f'<rect x="-90" y="-20" width="180" height="26" rx="10" fill="{c2}"/><rect x="-6" y="-70" width="12" height="50" fill="#e8edf3"/>'
            + ('' if grey else '<path d="M0,-96 q14,14 0,26 q-14,-12 0,-26 Z" fill="#ffd24a"/>') + '</g>')


def flowers(x, y, s, t):
    o = [f'<g transform="translate({x:.0f} {y:.0f}) rotate({6 * math.sin(t * 4):.1f}) scale({s:.2f})">',
         '<path d="M-20,140 L-40,0 M0,140 L0,-10 M20,140 L40,0" stroke="#2f8a4a" stroke-width="10"/>']
    for k, (fx, fy, c) in enumerate([(-44, -10, PINK), (0, -30, RED), (44, -10, GOLD), (-20, -50, ORANGE), (24, -54, PINK)]):
        o.append(f'<circle cx="{fx}" cy="{fy}" r="{30 + 3 * math.sin(t * 6 + k):.0f}" fill="{c}"/><circle cx="{fx}" cy="{fy}" r="10" fill="#fff4d8"/>')
    o.append('<path d="M-60,60 L60,60 L30,150 L-30,150 Z" fill="#3d5fe0" stroke="#101830" stroke-width="6"/></g>')
    return "".join(o)


def wall_clock(x, y, text, col="#ffffff", sc=1.0):
    return (f'<g transform="translate({x} {y}) scale({sc}) translate({-x} {-y})"><rect data-ck="panel" data-n="wallclock" x="{x - 150}" y="{y - 70}" width="300" '
            f'height="140" rx="26" fill="#0c0e16" stroke="#3a4a80" stroke-width="8"/>' + txt(x, y + 34, text, 90, col, 900) + '</g>')


def scr_work(x, y, w, h, t, t0, n_at, title="Работа", count=True, ring=1.0, mama=None):
    """Рабочий календарь: строки дедлайнов клиентов выскакивают (n_at(k) — время k-й), счётчик, колокольчики звенят.
    mama — время, когда встаёт зелёная строка «Мама ДР»."""
    o = [head(x, y, w, title)]
    n = 0
    rows = 7
    for k in range(20):
        a = clamp(pop(t, n_at(k), 0.12))
        if a <= 0:
            continue
        n = k + 1
    shown = range(max(0, n - rows), n)
    for j, k in enumerate(shown):
        ry = y + 190 + j * 100
        a = clamp(pop(t, n_at(k), 0.15))
        o.append(f'<g opacity="{a:.2f}" transform="translate({60 * (1 - ease_out(a)):.0f} 0)"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="84" rx="18" fill="#2a1d28" '
                 f'stroke="{RED}" stroke-width="4"/>' + txt(x + 54, ry + 56, f"Клиент {k + 1}", 40, "#ffffff", 800, "start") + '</g>'
                 + bell(x + w - 70, ry + 40, 0.5, t + k, ring))
    if mama is not None:
        a = clamp(pop(t, mama, 0.3))
        if a > 0:
            ry = y + 190 + 7 * 100
            sc = 0.6 + 0.4 * ease_out(a) + 0.04 * math.sin(t * 7)
            o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {ry + 50}) scale({sc:.3f}) translate({-x - w / 2:.0f} {-ry - 50})">'
                     f'<rect x="{x + 14}" y="{ry - 10}" width="{w - 28}" height="120" rx="22" fill="#183a30" stroke="{GREEN}" stroke-width="8"/>'
                     + txt(x + 50, ry + 72, "Мама ДР", 52, GREEN, 900, "start") + '</g>' + sr.star(x + w - 70, ry + 50, 36 * a, GOLD, t * 90))
    if count:
        o.append(f'<rect x="{x + 24}" y="{y + h - 140}" width="{w - 48}" height="110" rx="24" fill="#0c0e16"/>'
                 + txt(x + w / 2, y + h - 62, f"{n} дедлайнов", 60, ORANGE, 900))
    return "".join(o)


def scr_personal(x, y, w, h, t, t0):
    """«А личное живёт только в голове»: личный календарь пустой, курсор мигает, тишина."""
    o = [head(x, y, w, "Личное")]
    for j in range(7):
        ry = y + 190 + j * 100
        o.append(f'<rect x="{x + 24}" y="{ry}" width="{w - 48}" height="84" rx="18" fill="#1f2436" opacity="{0.6 + 0.15 * math.sin(t * 3 + j):.2f}"/>')
    a = clamp(pop(t, S(F("личное")) + 0.1, 0.25))
    o.append(f'<g opacity="{a:.2f}">' + txt(x + w / 2, y + h - 70, "пусто", 72, "#7a8096", 900) + '</g>')
    return "".join(o)


def scr_mom_call(x, y, w, h, t, t0, talking=True):
    o = [head(x, y, w, "Мама"), f'<circle cx="{x + w / 2:.0f}" cy="{y + 430}" r="{170 + 10 * math.sin(t * 5):.0f}" fill="#2a3150"/>',
         mk.mini_face(x + w / 2, y + 450, 130, t, 2.2, talking and sr.talk(t, "n") > 0.05, "#f0cfae", "#c9ccd4")]
    for k in range(9):                                   # волна голоса
        hh = 20 + (70 * abs(math.sin(t * 13 + k * 1.3)) if talking and sr.talk(t, "n") > 0.05 else 0)
        o.append(f'<rect x="{x + 80 + k * 42:.0f}" y="{y + 720 - hh / 2:.0f}" width="22" height="{hh:.0f}" rx="11" fill="{GREEN}"/>')
    sec = int(max(0.0, t - S(F("Она")))) + 12
    o.append(txt(x + w / 2, y + h - 70, f"00:{sec:02d}", 64, "#ffffff", 900))
    return "".join(o)


# ---------------------------------------------------------------- планы
def n_hook(k):
    return -0.15 + 0.085 * k


def p_hook(t, t0, t1):
    """Кадр 0: офис, Макс у телефона, рабочий календарь сыплет дедлайнами клиентов, счётчик бежит к 20."""
    s, cy = 1.62, 676
    x, y, w, h = 480, 520, 470, 820
    pan = scr_work(x, y, w, h, t, -0.3, n_hook)
    o = [defs(), sr.place_bg(t, "office"), dust(t, 20, 1),
         maks(290, cy, s, t, "focused" if t < HOOK_HIT else "wide", "hands", look=(0.9, 0.3), seed=2.0, shade=0.4, hands=tap(t, 1.0, 14)),
         sr.phone(x, y, w, h, t, pan, glow=0.8, name="work", buzz=0.6)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def forgot_shot(t, t0, t1):
    """«и забыл про день рождения мамы!»: карточка «ДР мамы» с тортом гаснет и перечёркивается, Макс в шоке."""
    g = clamp((t - S(F("мамы")) - 0.05) / 0.35)
    a = clamp(pop(t, S(F("день")) - 0.1, 0.25))
    card = (f'<g opacity="{a:.2f}" transform="translate(760 {800 + 30 * math.sin(t * 4):.0f}) rotate({-4 + 3 * math.sin(t * 3):.1f}) scale({1 + 0.1 * bump(t, S(F("мамы")), 0.4):.3f})">'
            f'<rect data-ck="panel" data-n="bday" x="-180" y="-230" width="360" height="430" rx="30" fill="{PAPER if g < 0.5 else "#c9ccd4"}" stroke="#101830" stroke-width="8"/>'
            + txt(0, -150, "ДР мамы", 64, INK if g < 0.5 else "#7a8096", 900) + cake(0, 30, 1.2, 1.0, g > 0.5) + '</g>'
            + (sr.cross_mark(760, 800, 180, g) if g > 0 else ""))
    return stage(t, t0, t1, "office", "shock" if t > S(F("мамы")) else "curious", front=card, look=(0.9, 0.2), z=(1.04, 0.94), dx=-0.5, x=310,
                 punches=[(S(F("рождения")), 0.05), (S(F("мамы")), 0.08)], pose="hands", hands=[(-130, 420), (200, 360)])


def late_call(t, t0, t1):
    """«Позвонил в одиннадцать вечера»: квартира ночью, часы «23:00», Макс с телефоном в руках, гудки."""
    rings = "".join(f'<circle cx="560" cy="780" r="{60 + 120 * ((t * 1.6 + k / 3) % 1):.0f}" fill="none" stroke="{GREEN}" stroke-width="8" '
                    f'opacity="{0.7 * (1 - (t * 1.6 + k / 3) % 1):.2f}"/>' for k in range(3))
    back = wall_clock(790, 470, "23:00", RED, 1 + 0.12 * bump(t, S(F("одиннадцать")), 0.4))
    return stage(t, t0, t1, "flat", "tired", back=back, front=rings, x=340, look=(0.2, 0.6), z=(0.92, 1.06), dx=0.5, pose="phone",
                 phone=dict(glow=1.0, buzz=0.3), punches=[(S(F("одиннадцать")), 0.06), (S(F("вечера")), 0.04)], col="#9cc0ff")


def guilt_face(t, t0, t1):
    """«ты же занят»: крупно Макс виновато, у груди телефон «Мама»."""
    return face(t, t0, t1, "sad", (0.2, 0.6), "#cfe0ff", 0.12, z=(1.02, 1.14), punches=[(S(F("занят")), 0.07)], place="flat", s=2.0, cy=680, dx=0.6,
                head_drop=0.1 + 0.1 * bump(t, S(F("занят")), 0.6),
                extra=f'<circle cx="760" cy="{1150 + 10 * math.sin(t * 6):.0f}" r="70" fill="url(#gglow)"/>')


def head_thought(t, t0, t1):
    """«только в голове»: облачко мысли над Максом, в нём торт; облачко бледнеет и тает."""
    fade = clamp((t - S(F("голове"))) / 0.6)
    a = clamp(pop(t, t0 + 0.05, 0.3)) * (1 - 0.7 * fade)
    cl = (f'<g opacity="{a:.2f}" transform="translate(810 {470 - 30 * fade + 10 * math.sin(t * 3):.0f})">'
          '<ellipse rx="210" ry="150" fill="#e8edf3"/><circle cx="-170" cy="200" r="34" fill="#e8edf3"/><circle cx="-230" cy="270" r="20" fill="#e8edf3"/>'
          + cake(0, 0, 1.0) + '</g>')
    return face(t, t0, t1, "curious", (0.6, -0.5), "#cfe0ff", 0.12, spk="k", z=(1.12, 1.02), punches=[(S(F("голове")), 0.06)], place="flat",
                s=2.0, cx=420, cy=700, dx=-0.6, extra_back=cl)


def bloom_shot(t, t0, t1):
    """«Как самый важный клиент»: Макс с букетом, карточка «Мама» с золотой звездой, лучи."""
    a = clamp(pop(t, S(F("важный")), 0.25))
    card = (f'<g opacity="{a:.2f}" transform="translate(760 {520 - 30 * (1 - ease_out(a)):.0f})"><rect data-ck="panel" data-n="vip" x="-180" y="-80" width="360" height="160" rx="28" '
            f'fill="#3a2f0c" stroke="{GOLD}" stroke-width="9"/>' + txt(30, 26, "Мама", 70, GOLD, 900) + '</g>'
            + sr.star(625, 520, 46 * a * (1 + 0.15 * math.sin(t * 8)), GOLD, t * 60))
    return stage(t, t0, t1, "office", "smirk", back=rays(790, 700, t, GOLD, 0.12), front=flowers(560, 940, 1.5, t) + card, look=(0.9, -0.2),
                 z=(1.04, 0.94), dx=-0.5, punches=[(S(F("самый")), 0.05), (S(F("клиент")), 0.06)], pose="hands", hands=[(-60, 420), (110, 400)])


def morning_call(t, t0, t1):
    """«В этом году я позвонил первым. В девять утра.»: утро, часы «9:00», Макс звонит, цветы рядом."""
    a = clamp(pop(t, S(F("девять")) - 0.05, 0.25))
    back = rays(820, 380, t, GOLD, 0.14, 14, 1100) + wall_clock(760, 470, "9:00", GREEN, 1 + 0.15 * bump(t, S(F("девять")), 0.4) * a + 0 * a)
    rings = "".join(f'<circle cx="560" cy="780" r="{60 + 120 * ((t * 1.6 + k / 3) % 1):.0f}" fill="none" stroke="{GREEN}" stroke-width="8" '
                    f'opacity="{0.7 * (1 - (t * 1.6 + k / 3) % 1):.2f}"/>' for k in range(3))
    return stage(t, t0, t1, "morning", "smirk", back=back, front=rings + flowers(880, 1060, 1.1, t), x=330, look=(0.3, 0.6), z=(0.92, 1.06), dx=0.5,
                 pose="phone", phone=dict(glow=1.0, buzz=0.3), punches=[(S(F("первым")), 0.06), (S(F("девять")), 0.06)], col="#ffe2b0")


def final_anchor(t):
    """Петля: «ПОЗВОНИЛ ПЕРВЫМ / В 9:00»."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    wd = nf_draw.font(100).getlength("ПОЗВОНИЛ ПЕРВЫМ") - 4 * 15 + 14
    rows = [f'<g transform="translate(540 0) scale({min(1.0, 880 / wd):.4f} 1) translate(-540 0)"><text x="540" y="150" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="#ffffff">ПОЗВОНИЛ ПЕРВЫМ</tspan></text></g>',
            f'<text x="540" y="262" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="{GREEN}">В 9:00</tspan></text>']
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    work_ring = lambda x, y, w, h, t, a: scr_work(x, y, w, h, t, a, lambda k: a - 2 + 0.01 * k if k < 14 else a + 0.1 * (k - 14), "Работа",  # noqa: E731
                                                 count=False, ring=1.0)
    mama_cal = lambda x, y, w, h, t, a: scr_work(x, y, w, h, t, a, lambda k: -10 if k < 7 else 99, "Работа", False, 0.3,  # noqa: E731
                                                 S(F("мама")) + 0.05) + mk.notif(x + 20, y + 170, w - 40, t, "За 3 дня", S(F("напоминанием")), None, GREEN)
    return [
        (0.0, C(F("забыл")), p_hook),
        (C(F("забыл")), C(L(2)), forgot_shot),
        (C(L(2)), C(F("Она")), late_call),
        (C(F("Она")), C(L(3)), _side(lambda x, y, w, h, t, a: scr_mom_call(x, y, w, h, t, a, False), "sad", (0.92, 1.04), 0.4,
                                     [(S(F("обиделась")), 0.06)], place="flat", hx=325)),
        (C(L(3)), C(F("ты")), _side(scr_mom_call, "sad", (1.04, 0.94), -0.4, [(S(F("сынок")), 0.06)], place="flat", col="#a0ffc8", hx=325, spk=None)),
        (C(F("ты")), C(L(4)), guilt_face),
        (C(L(4)), C(F("А")), _side(work_ring, "panic", (0.92, 1.06), 0.5, [(S(F("звенит")), 0.06), (S(F("напоминаниями")), 0.05)], col="#ffb0a0",
                                   hands=lambda t: tap(t, 1.0, 14))),
        (C(F("А")), C(F("только")), _side(scr_personal, "curious", (1.04, 0.94), -0.4, [(S(F("личное")), 0.06)], place="flat", hx=325)),
        (C(F("только")), C(L(5)), head_thought),
        (C(L(5)), C(F("Как")), _side(mama_cal, "focused", (1.0, 1.04), 0.3, [(S(F("мама")), 0.06), (S(F("три")), 0.05)], col="#a0ffc8",
                                     hands=lambda t: tap(t, 0.8, 10), hx=325)),
        (C(F("Как")), C(L(6)), bloom_shot),
        (C(L(6)), C(L(7)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="flat", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("работу")), S(F("близких"))), busy_xy=(900, 1040))),
        (C(L(7)), DURATION, morning_call),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("двадцать"): ORANGE, F("дедлайнов"): RED, F("забыл"): RED, F("мамы"): RED, F("одиннадцать"): RED, F("обиделась"): ORANGE,
        F("занят"): RED, F("звенит"): ORANGE, F("голове"): RED, F("мама"): GREEN, F("три"): GREEN, F("важный"): GOLD, F("КОТ"): ORANGE,
        F("первым"): GREEN, F("девять"): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("20 ДЕДЛАЙНОВ", "#ffffff")], [("1 ЗАБЫЛ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=120, dy=132, fit=900) + final_anchor(t))


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "дедлайны сыплются с 0 с"), ("keyboard_soft", 0.45, "колокольчики"),
         ("fast_glitch", HOOK_HIT, "«дедлайнов» — удар камерой"), ("typing", 1.2, "счётчик к 20"), ("riser", S(F("мамы")) + 0.05, "пик на «мамы»"),
         ("shock", S(F("мамы")) + 0.05, "«ДР мамы» перечёркнут"), ("keyboard_soft", S(F("день")), "карточка с тортом"),
         ("typing", c[1] + 0.1, "гудки"), ("oof", S(F("одиннадцать")), "23:00"), ("keyboard_soft", S(F("Она")), "звонок «Мама»"),
         ("level_up", S(F("обиделась")), "«не обиделась»"), ("keyboard_soft", S(F("Ну")), "мама говорит"), ("oof", S(F("занят")), "«ты же занят»"),
         ("typing", c[5] + 0.05, "звенят напоминания"), ("fast_glitch", S(F("звенит")), "«звенит»"), ("shock", S(F("напоминаниями")) + 0.1, "колокольчики"),
         ("oof", S(F("личное")) + 0.1, "личный календарь пустой"), ("keyboard_soft", S(F("только")), "облачко мысли"), ("fast_glitch", S(F("голове")) + 0.05, "мысль тает"),
         ("level_up", S(F("мама")) + 0.05, "«Мама ДР» в календаре"), ("keyboard_soft", S(F("рабочем")), "календарь"), ("level_up", S(F("три")), "напоминание за 3 дня"),
         ("level_up", S(F("важный")), "«Мама» со звездой"), ("keyboard_soft", S(F("клиент")), "цветы"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("работу")), "сердечки"), ("level_up", S(F("близких")), "кот прыгает"),
         ("keyboard_soft", S(F("году")), "гудки"), ("level_up", S(F("первым")), "«первым»"), ("level_up", S(F("девять")), "9:00"),
         ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
