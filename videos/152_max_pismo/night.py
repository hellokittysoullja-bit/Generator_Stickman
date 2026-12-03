"""Рилс 152 «Отвечу нормально потом» — Макс от первого лица, коллега — голос канала (формат «Никиты», как 145–151).
Реплики — episode.py; общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «ПРОЧИТАЛ / ОТВЕТИЛ ЧЕРЕЗ 3 НЕДЕЛИ» с кадра 0; письмо открывается, галочки «прочитано» на «секунду»; влёт
hook_cam, удар на «секунду». Дальше: календарь листается, счётчик дней до 21 — «3 недели»; облачко «подробный ответ»;
письмо уезжает вниз; лавина писем «100»; коллега: «Макс, ты видел моё письмо?»; ответ в две строки «Увидел. Вернусь в
пятницу.» и зелёная галочка; неделя до пятницы, галочка; печать «обещание»; «КОТ»; секундомер 10 с —
якорь-петля «ОТВЕТИЛ / ЗА 10 СЕКУНД».
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
import max_kit as mk  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, clamp, defs, dust, ease_io, ease_out, face, maks,  # noqa: E402
                    pop, rays, side, txt)

sr.setup(HERE)
sr.HERO = maks
sr.DUST_K, sr.DUST_R = 1.6, (7, 10, 14)
sr.JUMP_Z, sr.JUMP_DX = 0.96, 34
sr.PH, sr.SIDE_X, sr.SIDE_ZMIN, sr.OFFICE_X = (450, 300, 480, 1040), 290, 0.12, 640
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 2.6, 0.5, 0.1
sr.CLOCK[0] = False
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("секунду")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
BLUE = "#3d5fe0"


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, col="#cfe0ff"):
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop)
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return sr.cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def tap(t, k=1.0, f=13):
    return [(-140, 430), (220 + 40 * k * abs(math.sin(t * f)), 250 - 50 * k * abs(math.sin(t * f)))]


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def _side(scr, mood, z, dx, punches, col="#cfe0ff", glow=0.8, hands=None, place="office", hx=None, spk="k", ph=None):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk=spk, col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx, ph=ph)


# ---------------------------------------------------------------- экраны
def ticks(x, y, a, col=BLUE):
    return (f'<g opacity="{a:.2f}"><path d="M{x},{y} l14,14 l26,-30" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round"/>'
            f'<path d="M{x + 22},{y} l14,14 l26,-30" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round"/></g>')


def scr_letter(x, y, w, h, t, t0, read_at, slide=0.0):
    """Открытое письмо: строки текста, на read_at — «Прочитано» и две галочки; slide — уезжает вниз."""
    dy = 900 * ease_io(slide)
    o = [head(x, y, w, "Письмo".replace("o", "о")), f'<g transform="translate(0 {dy:.0f})" opacity="{1 - 0.6 * slide:.2f}">',
         f'<rect x="{x + 24}" y="{y + 180}" width="{w - 48}" height="{h - 220}" rx="20" fill="{PAPER}"/>', mk.envelope(x + 90, y + 250, 0.7, GOLD)]
    for k in range(7):
        a = clamp(pop(t, t0 + 0.05 * k, 0.15))
        o.append(f'<rect x="{x + 54}" y="{y + 340 + k * 62}" width="{(w - 110) * a - 50 * (k % 3):.0f}" height="20" rx="10" fill="#c9c2b0"/>')
    a = clamp(pop(t, read_at, 0.2))
    o.append(f'<g opacity="{a:.2f}"><rect x="{x + 40}" y="{y + h - 170}" width="{w - 80}" height="110" rx="24" fill="#e3ecff"/>'
             + txt(x + 70, y + h - 98, "Прочитано", 48, BLUE, 900, "start") + ticks(x + w - 150, y + h - 120, a) + '</g>')
    o.append('</g>')
    return "".join(o)


def scr_days(x, y, w, h, t, t0, t_end):
    """«ответил через три недели»: дни зачёркиваются 1 → 21, счётчик, на конце «3 недели» красным."""
    o = [head(x, y, w, "Без ответа")]
    cw = (w - 60 - 6 * 10) / 7
    n = int(clamp((t - t0) / max(0.2, t_end - t0)) * 21)
    for d in range(21):
        cx, cy = x + 30 + (d % 7) * (cw + 10), y + 200 + (d // 7) * (cw + 24)
        on = d < n
        o.append(f'<rect x="{cx:.0f}" y="{cy:.0f}" width="{cw:.0f}" height="{cw:.0f}" rx="10" fill="{"#3a1a22" if on else "#222a40"}" '
                 f'stroke="{RED if on else "#3a3f55"}" stroke-width="4"/>')
        if on:
            o.append(sr.cross_mark(cx + cw / 2, cy + cw / 2, cw * 0.34, 1.0))
    o.append(txt(x + w / 2, y + 640, f"{n} дн.", 96, RED if n >= 21 else "#ffffff", 900))
    a = clamp(pop(t, S(F("недели")), 0.25))
    o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {y + 800}) scale({0.7 + 0.3 * ease_out(a):.3f})">'
             f'<rect x="-200" y="-60" width="400" height="120" rx="26" fill="#3a1a22" stroke="{RED}" stroke-width="7"/>' + txt(0, 24, "3 недели", 66, RED, 900) + '</g>')
    return "".join(o)


def scr_colleague(x, y, w, h, t, t0):
    o = [head(x, y, w, "Коллега"), mk.mini_face(x + w - 90, y + 75, 46, t, 4.0, sr.talk(t, "b") > 0.05, "#d9a77f", "#14121a")]
    b, _ = mk.chat_bubble(x + 30, y + 240, w - 80, t, S(F("Макс")) - 0.05, "Макс, ты видел моё письмо?", False, "#2f3446", 54)
    o.append(b)
    for k in range(3):
        a = clamp(pop(t, S(F("письмо", 3)) + 0.15 * k, 0.2))
        if a > 0:
            o.append(f'<g opacity="{a:.2f}">' + txt(x + 90 + 70 * k, y + 700 + 10 * math.sin(t * 9 + k), "?", 110, RED, 900) + '</g>')
    return "".join(o)


def scr_reply(x, y, w, h, t, t0):
    """Ответ в две строки: на «две строки» — два пустых поля; «Увидел.», «Вернусь в пятницу.» печатаются; отправлено — галочка."""
    o = [head(x, y, w, "Ответ")]
    a = clamp(pop(t, S(F("две")), 0.25))
    lines = [("Увидел.", S(F("увидел")) - 0.05, S(F("вернусь")) - 0.1), ("Вернусь в пятницу.", S(F("вернусь")) - 0.05, S(F("пятницу")) + 0.3)]
    for k, (s_, t_a, t_b) in enumerate(lines):
        ry = y + 220 + k * 170
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="140" rx="24" fill="{PAPER}"/></g>')
        n = int(clamp((t - t_a) / max(0.1, t_b - t_a)) * len(s_))
        if n > 0:
            o.append(sr.ptext(x + 50, ry + 86, w - 100, s_[:n], 46, INK, 900)[0])
    snt = clamp(pop(t, S(F("пятницу")) + 0.35, 0.3))
    o.append(f'<g opacity="{max(a, snt):.2f}"><rect x="{x + 60}" y="{y + 620}" width="{w - 120}" height="120" rx="60" fill="{GREEN if snt > 0 else "#3a3f55"}"/>'
             + txt(x + w / 2, y + 700, "Отправлено" if snt > 0 else "Отправить", 50, "#0c1a12" if snt > 0 else "#ffffff", 900) + '</g>')
    if snt > 0:
        o.append(sr.check_mark(x + w / 2, y + 860, 80, snt))
    return "".join(o)


def scr_stopwatch(x, y, w, h, t, t0):
    """«Ответил за десять секунд»: секундомер бежит 0 → 10, письмо «Отправлено» с галочкой."""
    st = S(F("Ответил"))
    sec = min(10.0, max(0.0, (t - st) * 9))
    o = [head(x, y, w, "Ответ"), f'<circle cx="{x + w / 2}" cy="{y + 440}" r="190" fill="none" stroke="#2c3350" stroke-width="22"/>']
    fr = sec / 10
    if fr > 0:
        a1 = -math.pi / 2 + 2 * math.pi * min(fr, 0.999)
        o.append(f'<path d="M{x + w / 2},{y + 250} A190,190 0 {1 if fr > 0.5 else 0} 1 {x + w / 2 + 190 * math.cos(a1):.1f},{y + 440 + 190 * math.sin(a1):.1f}" '
                 f'stroke="{GREEN}" stroke-width="22" fill="none" stroke-linecap="round"/>')
    o.append(txt(x + w / 2, y + 470, f"{int(sec)} с", 110, "#ffffff", 900))
    a = clamp(pop(t, S(F("секунд")) + 0.1, 0.25))
    o.append(f'<g opacity="{a:.2f}"><rect x="{x + 60}" y="{y + 720}" width="{w - 120}" height="120" rx="60" fill="{GREEN}"/>'
             + txt(x + w / 2, y + 800, "Отправлено", 50, "#0c1a12", 900) + '</g>')
    return "".join(o)


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: Макс открывает письмо в телефоне, строки бегут, на «секунду» — «Прочитано» с галочками."""
    s, cy = 1.62, 680
    x, y, w, h = 480, 540, 470, 800
    pan = scr_letter(x, y, w, h, t, -0.2, S(F("секунду")) - 0.05)
    o = [defs(), sr.place_bg(t, "office"), dust(t, 20, 1),
         maks(290, cy, s, t, "focused" if t < HOOK_HIT else "smirk", "hands", look=(0.9, 0.3), seed=2.0, shade=0.4, hands=tap(t, 1.0, 14)),
         sr.phone(x, y, w, h, t, pan, glow=0.9, name="mail"), sr.speed_lines(t, 300, 1080, 400, 1200, 6, "#cfe0ff", 0.3, 4)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def think_face(t, t0, t1):
    """«Хотел ответить нормально, подробно»: облачко мысли — длинное письмо, строки всё прибавляются."""
    a = clamp(pop(t, t0 + 0.05, 0.3))
    n = 3 + int(clamp((t - t0) / 1.4) * 7)
    lines = "".join(f'<rect x="{-150}" y="{-140 + 30 * k}" width="{300 - 40 * (k % 3)}" height="14" rx="7" fill="#9aa6b8"/>' for k in range(n))
    cl = (f'<g opacity="{a:.2f}" transform="translate(640 {420 + 10 * math.sin(t * 3):.0f}) scale({0.72 + 0.05 * bump(t, S(F("подробно")), 0.4):.3f})">'
          '<ellipse rx="230" ry="200" fill="#e8edf3"/><circle cx="-190" cy="230" r="34" fill="#e8edf3"/><circle cx="-250" cy="300" r="20" fill="#e8edf3"/>'
          + lines + '</g>')
    return face(t, t0, t1, "curious", (0.6, -0.5), "#cfe0ff", 0.12, spk="k", z=(1.02, 1.12), punches=[(S(F("нормально")), 0.05), (S(F("подробно")), 0.06)],
                place="office", s=2.0, cx=420, cy=680, dx=0.6, extra_back=cl)


def avalanche(t, t0, t1):
    """«утонуло под сотней новых»: письма сыплются сверху горой, счётчик «+100», Макс в панике."""
    rr = random.Random(7)
    o = []
    n = int(clamp((t - t0) / 1.2) * 100)
    for k in range(48):
        d = rr.uniform(0, 1.1)
        u = t - t0 - d
        if u < 0:
            continue
        x0 = rr.uniform(560, 1000)
        land = 1250 - (k // 8) * 45 - rr.uniform(0, 30)
        y = min(land, -100 + u * 1700)
        o.append(f'<g transform="rotate({rr.uniform(-30, 30) + (0 if y >= land else 200 * u):.0f} {x0:.0f} {y:.0f})">'
                 + mk.envelope(x0, y, 0.9, ["#e8edf3", GOLD, "#9cc0ff", "#ffb0a0"][k % 4]) + '</g>')
    cnt = (f'<g data-ck="label" data-n="count"><rect x="640" y="380" width="300" height="130" rx="30" fill="{RED}"/>'
           + txt(790, 470, f"+{n}", 84, "#ffffff", 900) + '</g>')
    return stage(t, t0, t1, "office", "panic", front="".join(o) + cnt, look=(0.9, -0.3), z=(1.04, 0.94), dx=-0.5, x=300,
                 punches=[(S(F("утонуло")), 0.06), (S(F("сотней")), 0.07)], pose="hands", hands=[(-170, 200), (170, 200)])


def scr_week(x, y, w, h, t, t0):
    """«И в пятницу правда отвечаю»: ПН…ЧТ зачёркиваются, на ПТ — зелёная строка «Ответ» с галочкой."""
    st = S(F("пятницу", 2))
    o = [head(x, y, w, "Неделя")]
    for k, lab in enumerate(["ПН", "ВТ", "СР", "ЧТ", "ПТ"]):
        ry = y + 190 + k * 150
        fri = k == 4
        a = clamp(pop(t, st + 0.05, 0.3)) if fri else clamp(pop(t, t0 + 0.1 + 0.1 * k, 0.2))
        o.append(f'<rect x="{x + 24}" y="{ry}" width="{w - 48}" height="130" rx="24" fill="{"#183a30" if fri and a > 0 else "#222a40"}" '
                 f'stroke="{GREEN if fri and a > 0 else "#222a40"}" stroke-width="7"/>' + txt(x + 60, ry + 84, lab, 52, GREEN if fri and a > 0 else "#9aa0b6", 900, "start"))
        if fri and a > 0:
            o.append(f'<g opacity="{a:.2f}">' + txt(x + 190, ry + 84, "Ответ", 52, GREEN, 900, "start") + sr.check_mark(x + w - 90, ry + 65, 44, a) + '</g>')
        elif not fri and a > 0:
            o.append(sr.cross_mark(x + w - 90, ry + 65, 40, a))
    return "".join(o)


def promise_face(t, t0, t1):
    """«это уже обещание»: крупно Макс, рядом печать «обещание» шлёпается."""
    a = clamp(pop(t, S(F("обещание")) - 0.05, 0.2))
    sc = 1.5 - 0.5 * ease_out(a)
    st = (f'<g opacity="{a:.2f}" transform="translate(600 {300}) rotate(-8) scale({0.8 * sc:.3f})"><rect data-ck="panel" data-n="promise" x="-200" y="-70" width="400" height="140" '
          f'rx="22" fill="none" stroke="{GREEN}" stroke-width="10"/>' + txt(0, 26, "обещание", 70, GREEN, 900) + '</g>')
    return face(t, t0, t1, "smirk", (0.5, -0.3), "#a0ffc8", 0.14, spk="k", z=(1.12, 1.02), punches=[(S(F("обещание")), 0.07)], place="office",
                s=2.0, cx=420, cy=680, dx=-0.6, extra=st)


def final_anchor(t):
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = [f'<text x="540" y="150" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="#ffffff">ОТВЕТИЛ</tspan></text>',
            f'<text x="540" y="262" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="{GREEN}">ЗА 10 СЕКУНД</tspan></text>']
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("ответил")), p_hook),
        (C(F("ответил")), C(L(2)), _side(lambda x, y, w, h, t, a: scr_days(x, y, w, h, t, a, S(F("недели")) + 0.05), "shock", (1.04, 0.94), -0.4,
                                         [(S(F("три")), 0.05), (S(F("недели")), 0.07)], col="#ffb0a0", hx=325,
                                         ph=(450, 420, 480, 920))),
        (C(L(2)), C(F("Потом")), think_face),
        (C(F("Потом")), C(L(3)), _side(lambda x, y, w, h, t, a: scr_letter(x, y, w, h, t, a - 2, -10, clamp((t - S(F("Потом")) - 0.05) / 0.45)),
                                       "tired", (0.92, 1.04), 0.4, [(S(F("Потом")), 0.06)], hx=325, hands=lambda t: tap(t, 0.6, 8))),
        (C(L(3)), C(L(4)), avalanche),
        (C(L(4)), C(L(5)), _side(scr_colleague, "panic", (0.98, 1.02), 0.2, [(S(F("Макс")), 0.05), (S(F("письмо", 3)), 0.07)], col="#ffb0a0",
                                 hx=325, spk=None)),
        (C(L(5)), C(F("увидел")), _side(scr_reply, "focused", (0.92, 1.04), 0.4, [(S(F("две")), 0.06)], col="#a0ffc8", hands=lambda t: tap(t, 1.0, 14),
                                        hx=325)),
        (C(F("увидел")), C(L(6)), _side(scr_reply, "smirk", (1.04, 1.03), -0.2, [(S(F("пятницу")), 0.06)], col="#a0ffc8", hands=lambda t: tap(t, 1.0, 14),
                                        hx=325)),
        (C(L(6)), C(F("потому")), _side(scr_week, "focused", (0.92, 1.04), 0.4, [(S(F("пятницу", 2)), 0.06), (S(F("правда")), 0.05)],
                                        col="#a0ffc8", hands=lambda t: tap(t, 0.8, 9), hx=325)),
        (C(F("потому")), C(L(7)), promise_face),
        (C(L(7)), C(L(8)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="office", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("тебя")), S(F("письма"))), busy_xy=(900, 1040))),
        (C(L(8)), C(F("Ответил")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_letter(x, y, w, h, t, a - 2, -10), "office", "curious",
                                                        (0.8, 0.3), (0.92, 1.04), 0.4, [(S(F("письмо", 4)), 0.06)], glow=0.9, spk="k", hero_x=325)),
        (C(F("Ответил")), DURATION, _side(scr_stopwatch, "smirk", (1.04, 0.96), -0.3, [(S(F("десять")), 0.06)], col="#a0ffc8",
                                          hands=lambda t: tap(t, 1.0, 14), hx=325)),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("секунду"): GREEN, F("три"): RED, F("недели"): RED, F("подробно"): ORANGE, F("утонуло"): RED, F("сотней"): RED, F("письмо", 3): ORANGE,
        F("две"): GREEN, F("пятницу"): GREEN, F("правда"): GREEN, F("обещание"): GREEN, F("КОТ"): ORANGE, F("десять"): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("ПРОЧИТАЛ", "#ffffff")], [("ОТВЕТИЛ ЧЕРЕЗ", "#ffffff")], [("3 НЕДЕЛИ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=150, size=92, dy=100, fit=900) + final_anchor(t))


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)
WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "строки письма бегут с 0 с"), ("keyboard_soft", 0.5, "письмо открылось"),
         ("level_up", HOOK_HIT - 0.05, "«Прочитано» — галочки"), ("fast_glitch", HOOK_HIT, "«секунду» — удар камерой"),
         ("riser", S(F("недели")) + 0.05, "пик на «недели»"), ("typing", c[0] + 0.1, "дни зачёркиваются"), ("shock", S(F("недели")) + 0.05, "«3 недели»"),
         ("keyboard_soft", S(F("Хотел")), "облачко мысли"), ("typing", S(F("нормально")), "строки прибавляются"), ("level_up", S(F("подробно")), "«подробно»"),
         ("oof", S(F("Потом")) + 0.1, "письмо уезжает вниз"), ("typing", c[3] + 0.05, "письма сыплются"), ("shock", S(F("утонуло")), "«утонуло»"),
         ("fast_glitch", S(F("сотней")), "+100"), ("keyboard_soft", S(F("Макс")), "сообщение коллеги"), ("oof", S(F("письмо", 3)) + 0.1, "«?»"),
         ("keyboard_soft", S(F("две")), "два поля"), ("typing", S(F("увидел")) - 0.05, "«Увидел.»"), ("typing", S(F("вернусь")), "«Вернусь в пятницу.»"),
         ("level_up", S(F("пятницу")) + 0.35, "отправлено"), ("keyboard_soft", c[7] + 0.1, "дни недели"), ("level_up", S(F("пятницу", 2)) + 0.1, "ПТ — галочка"),
         ("fast_glitch", S(F("обещание")), "печать «обещание»"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("keyboard_soft", S(F("тебя")), "сердечки"), ("level_up", S(F("письма")), "кот прыгает"), ("keyboard_soft", S(F("Это")), "письмо"),
         ("typing", S(F("Ответил")) + 0.05, "секундомер"), ("level_up", S(F("секунд")) + 0.1, "отправлено за 10 с"),
         ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
