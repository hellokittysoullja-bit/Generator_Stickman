"""Рилс 153 «Сорок слайдов» — Макс от первого лица, руководитель — голос канала (формат «Никиты», как 145–152).
Реплики — episode.py; общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «НУЖНО 5 СЛАЙДОВ / СДЕЛАЛ 40» с кадра 0; ночь, слайды вылетают из ноутбука веером, счётчик бежит; влёт
hook_cam, удар на «слайдов». Дальше: веер из 40 слайдов, «40»; руководитель кивает «Спасибо», держит слайд «1»; стопка
серых «39», глаз перечёркнут; Макс боится; слайды множатся; батарея садится на каждом слайде; вопрос в чате «Какой
результат нужен и к какому сроку?»; ответ «5 слайдов к четвергу»; Макс уходит засветло; «КОТ»; слайд 40 красивый, но
уезжает в сторону — якорь-петля «5 СЛАЙДОВ / ВЕЧЕР СВОБОДЕН».
"""
import math
import os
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
sr.JUMP_Z, sr.JUMP_DX = 0.94, 32
sr.PH, sr.SIDE_X, sr.SIDE_ZMIN, sr.OFFICE_X = (450, 300, 480, 1040), 290, 0.12, 640
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 2.7, 0.5, 0.1
sr.CLOCK[0] = False
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("слайдов")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
SCOLS = ["#3d5fe0", "#d64545", "#3ddc84", "#ff8a1f", "#b04ad9", "#9cc0ff"]


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, col="#cfe0ff", walk=0.0):
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop, walk=walk)
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return sr.cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def tap(t, k=1.0, f=13):
    return [(-140, 430), (220 + 40 * k * abs(math.sin(t * f)), 250 - 50 * k * abs(math.sin(t * f)))]


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def _side(scr, mood, z, dx, punches, col="#cfe0ff", glow=0.8, hands=None, place="office", hx=325, spk="k"):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk=spk, col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx)


# ---------------------------------------------------------------- предметы
def slide(x, y, s, n, rot=0.0, grey=False, a=1.0, num=True):
    """Слайд 16:9 с графиком и номером."""
    c = "#7a8096" if grey else SCOLS[n % 6]
    bg = "#3a3f55" if grey else PAPER
    o = [f'<g opacity="{a:.2f}" transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})">',
         f'<rect x="-160" y="-90" width="320" height="180" rx="14" fill="{bg}" stroke="#101830" stroke-width="7"/>',
         f'<rect x="-130" y="-66" width="150" height="18" rx="8" fill="{c}"/>']
    for k in range(4):
        hh = 30 + ((n * 7 + k * 13) % 50)
        o.append(f'<rect x="{-130 + k * 38}" y="{60 - hh}" width="26" height="{hh}" rx="5" fill="{c}" opacity=".8"/>')
    if num:
        o.append(txt(110, 50, str(n), 50, "#9aa0b6" if grey else INK, 900))
    o.append('</g>')
    return "".join(o)


def fan(t, t0, n, cx=800, cy=900, spread=1.0, rate=0.035):
    """Веер слайдов: вылетают один за другим из точки и встают дугой; возвращает SVG и сколько вылетело."""
    o = []
    k_out = 0
    for k in range(n):
        u = clamp((t - t0 - rate * k) / 0.3)
        if u <= 0:
            continue
        k_out = k + 1
        e = ease_out(u)
        ang = (-75 + 150 * (k / max(1, n - 1))) * spread
        r = 380 * e
        x = cx + r * math.sin(math.radians(ang))
        y = cy - r * math.cos(math.radians(ang)) * 0.8
        o.append(slide(x, y, 0.55, k + 1, ang * 0.5 + 6 * math.sin(t * 5 + k)))
    return "".join(o), k_out


def counter(x, y, n, col=ORANGE, name="count"):
    return (f'<g data-ck="label" data-n="{name}"><rect x="{x - 130}" y="{y - 75}" width="260" height="150" rx="34" fill="#0c0e16" stroke="{col}" stroke-width="8"/>'
            + txt(x, y + 32, str(n), 96, col, 900) + '</g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: ночной офис, Макс у ноутбука, слайды вылетают веером, счётчик бежит."""
    s, cy = 1.62, 676
    sr.LAMP[0] = 1.0
    f, k = fan(t, -0.1, 40, 790, 1080, 0.9, 0.045)
    o = [defs(), sr.place_bg(t, "office_night"), dust(t, 20, 1), sr.desk(1200, 380, 1500), f,
         maks(290, cy, s, t, "focused" if t < HOOK_HIT else "wide", "hands", look=(0.9, 0.4), seed=2.0, shade=0.4,
              hands=[(-130 + 30 * abs(math.sin(t * 14)), 420), (210 + 40 * abs(math.sin(t * 12)), 340)]),
         sr.speed_lines(t, 560, 1080, 500, 1200, 6, "#ffd890", 0.3, 3)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def forty_shot(t, t0, t1):
    """«сделал сорок!»: веер из 40 слайдов сыплется дальше, табло «40» шлёпается."""
    f, k = fan(t, t0 - 1.5, 40, 800, 1100, 1.0, 0.045)
    a = clamp(pop(t, S(F("сорок")) - 0.05, 0.25))
    cnt = f'<g opacity="{a:.2f}" transform="translate(800 470) scale({1.4 - 0.4 * ease_out(a):.3f}) translate(-800 -470)">' + counter(800, 470, 40) + '</g>'
    return stage(t, t0, t1, "office_night", "smirk", front=f + cnt, look=(0.9, 0.0), z=(1.04, 0.94), dx=-0.5,
                 punches=[(S(F("сорок")), 0.08)], pose="hands", hands=[(-170, 250), (200, 250)], col="#ffd890")


def boss_shot(t, t0, t1, part):
    """part 0 — «Спасибо»: руководитель кивает, стопка слайдов у него в руках; part 1 — «хватит первой страницы»: слайд «1» крупно."""
    nod = bump(t, S(F("Спасибо")), 0.5) if part == 0 else bump(t, S(F("первой")), 0.5)
    back = sr.person(780, 560, 1.15, t, "boss", sr.talk(t, "b"), nod, -0.8, 2.0) + sr.desk(1060, 520, 1300)
    if part == 0:
        front = "".join(slide(760 + 4 * k, 1000 - 10 * k, 0.6, k + 1, -4 + 2 * math.sin(t * 3 + k)) for k in range(8))
    else:
        a = clamp(pop(t, S(F("первой")) - 0.05, 0.3))
        front = (f'<circle cx="760" cy="960" r="{200 + 20 * math.sin(t * 5):.0f}" fill="url(#gglow)" opacity="{a:.2f}"/>'
                 + slide(760, 960, 0.9 + 0.2 * ease_out(a), 1, 3 * math.sin(t * 4)) + sr.check_mark(900, 860, 50, a))
    return stage(t, t0, t1, "office", "curious" if part == 0 else "shock", back=back, front=front, look=(0.9, -0.1), z=[(0.92, 1.04), (1.04, 0.94)][part], x=335,
                 dx=[0.4, -0.4][part], spk=None, punches=[(S(F("Спасибо")), 0.05)] if part == 0 else [(S(F("первой")), 0.06), (S(F("страницы")), 0.05)])


def grey_stack(t, t0, t1):
    """«Тридцать девять слайдов никто не открыл»: стопка серых слайдов, «39», глаз перечёркнут."""
    o = []
    for k in range(13):
        u = clamp((t - t0 - 0.05 * k) / 0.25)
        if u <= 0:
            continue
        o.append(slide(800 + 10 * math.sin(k * 1.7), 1180 - 34 * k - 200 * (1 - ease_out(u)), 0.75, 40 - k, 5 * math.sin(k * 2.3), True, num=False))
    eye_a = clamp(pop(t, S(F("никто")), 0.25))
    eye = (f'<g opacity="{eye_a:.2f}" transform="translate(800 560)"><ellipse rx="110" ry="60" fill="#e8edf3"/><circle r="38" fill="#24304f"/>'
           f'</g>' + (sr.cross_mark(800, 560, 120, clamp(pop(t, S(F("открыл")), 0.25))) if t > S(F("открыл")) else ""))
    cnt = counter(800, 380, 39, "#9aa0b6")
    return stage(t, t0, t1, "office", "sad", front="".join(o) + eye + cnt, look=(0.9, 0.4), z=(0.92, 1.06), dx=0.5,
                 punches=[(S(F("Тридцать")), 0.05), (S(F("открыл")), 0.06)], pose="hands", hands=[(-130, 420), (210, 360)])


def fear_face(t, t0, t1):
    """«Я боюсь сделать мало»: крупно Макс, пот, вокруг головы мелькают слайды."""
    o = "".join(slide(540 + 330 * math.cos(a + t * 0.8), 620 + 200 * math.sin(a + t * 0.8), 0.45, k + 1, 10 * math.sin(t * 4 + k))
                for k, a in enumerate([-2.6, -1.8, -0.9, -0.2]))
    return face(t, t0, t1, "panic", (0.3, -0.2), "#ffb0a0", 0.14, spk="k", z=(1.02, 1.12), punches=[(S(F("боюсь")), 0.06), (S(F("мало")), 0.06)],
                place="office_night", s=2.0, cy=680, dx=0.6, extra_back=o, extra=sr.sweat(700, 540, t, 1.0))


def pile_shot(t, t0, t1):
    """«поэтому делаю всё»: слайды множатся вокруг Макса, счётчик растёт."""
    f, k = fan(t, t0, 30, 800, 1120, 1.0, 0.03)
    return stage(t, t0, t1, "office_night", "focused", front=f + sr.sweat(470, 420, t, 1.0), look=(0.9, 0.2), z=(1.04, 0.94), dx=-0.5, pose="hands",
                 hands=[(-130 + 30 * abs(math.sin(t * 14)), 420), (210 + 40 * abs(math.sin(t * 12)), 320)], punches=[(S(F("всё")), 0.07)], col="#ffd890")


def scr_burn(x, y, w, h, t, t0):
    """«И выгораю на лишнем»: столбик слайдов, у каждого батарея; на «выгораю» батареи садятся по очереди."""
    o = [head(x, y, w, "Слайды")]
    for k in range(5):
        ry = y + 190 + k * 150
        lvl = 0.9 - 0.85 * ease_io(clamp((t - S(F("выгораю")) - 0.12 * k) / 0.5))
        o.append(f'<rect x="{x + 24}" y="{ry}" width="{w - 48}" height="130" rx="22" fill="#222a40"/>'
                 + slide(x + 120, ry + 65, 0.5, 6 + k * 8, 0, lvl < 0.3, num=False) + mk.battery(x + w - 190, ry + 35, 140, 60, lvl, t))
    return "".join(o)


def scr_ask(x, y, w, h, t, t0):
    o = [head(x, y, w, "Руководитель")]
    a = clamp(pop(t, S(F("вопрос")), 0.25))
    o.append(f'<g opacity="{a:.2f}">' + txt(x + w / 2, y + 330, "?", 160, ORANGE, 900) + '</g>')
    b, h1 = mk.chat_bubble(x + 30, y + 420, w - 70, t, S(F("какой")) - 0.05, "Какой результат нужен и к какому сроку?", True, "#3d5fe0", 46)
    o.append(b)
    if t > S(F("Пять")) - 0.1:
        c, _ = mk.chat_bubble(x + 30, y + 460 + h1, w - 70, t, S(F("Пять")) - 0.1, "5 слайдов к четвергу", False, "#2f3446", 50)
        o.append(c)
    return "".join(o)


def leave_shot(t, t0, t1):
    """«И вечер свободен»: Макс уходит по улице засветло, солнце, в руке ничего."""
    hero = maks(380, 600 + 8 * abs(math.sin(t * 6)), 1.38, t, "smirk", "walk", look=(0.6, -0.2), seed=t0, light=("#ffe2b0", 0.1), shade=0.45,
                talk=sr.talk(t, "k"), walk=t * 1.8)
    a = clamp(pop(t, S(F("свободен")), 0.25))
    tag = (f'<g opacity="{a:.2f}"><rect data-ck="panel" data-n="free" x="640" y="420" width="320" height="130" rx="24" fill="#183a30" stroke="{GREEN}" stroke-width="7"/>'
           + txt(800, 508, "свободен", 62, GREEN, 900) + '</g>')
    o = [defs(), sr.place_bg(t, "street"), dust(t, 14, 4, "#fff4d8", 0.5), rays(760, 420, t, GOLD, 0.12, 14, 1100), hero, tag]
    return sr.cam("".join(o), t, t0, t1, 1.04, 0.94, fx=540, fy=700, dx=-0.15, punches=[(S(F("вечер")), 0.05), (S(F("свободен")), 0.06)],
                  zmin=sr.SIDE_ZMIN)


def last_slide(t, t0, t1, part):
    """part 0 — «Сороковой слайд? Он красивый.»: слайд 40 сияет; part 1 — «Но не нужен.»: Макс откладывает его, слайд сереет."""
    if part == 0:
        sp = "".join(sr.star(800 + 230 * math.cos(k * 1.3 + t * 2), 800 + 170 * math.sin(k * 1.3 + t * 2), 18 + 14 * abs(math.sin(t * 6 + k)), GOLD)
                     for k in range(6))
        front = rays(800, 800, t, GOLD, 0.14, 12, 700) + slide(800, 800, 1.2 + 0.1 * bump(t, S(F("красивый")), 0.4), 40, 4 * math.sin(t * 3)) + sp
        return stage(t, t0, t1, "office", "curious" if t < S(F("Он")) else "smirk", front=front, look=(0.9, 0.2), z=(0.92, 1.06), dx=0.5,
                     punches=[(S(F("Сороковой")), 0.05), (S(F("красивый")), 0.06)], pose="hands", hands=[(-130, 420), (220, 300)])
    u = ease_io(clamp((t - S(F("нужен", 2)) + 0.1) / 0.5))
    front = slide(800 + 120 * u, 800 + 260 * u, 1.2 - 0.4 * u, 40, 4 * math.sin(t * 3) + 25 * u, u > 0.5)
    return stage(t, t0, t1, "office", "smirk", front=front, look=(0.9, 0.4 * u), z=(1.04, 0.94), dx=-0.4,
                 punches=[(S(F("Но")), 0.05), (S(F("нужен", 2)), 0.06)], pose="hands", hands=[(-130, 420), (240 + 60 * u, 300 + 120 * u)])


def final_anchor(t):
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = [f'<text x="540" y="150" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="#ffffff">5 СЛАЙДОВ</tspan></text>',
            f'<text x="540" y="262" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="{GREEN}">ВЕЧЕР СВОБОДЕН</tspan></text>']
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("сделал")), p_hook),
        (C(F("сделал")), C(L(2)), forty_shot),
        (C(L(2)), C(F("Нам")), lambda t, a, b: boss_shot(t, a, b, 0)),
        (C(F("Нам")), C(L(3)), lambda t, a, b: boss_shot(t, a, b, 1)),
        (C(L(3)), C(L(4)), grey_stack),
        (C(L(4)), C(F("поэтому")), fear_face),
        (C(F("поэтому")), C(F("И")), pile_shot),
        (C(F("И")), C(L(5)), _side(scr_burn, "tired", (0.92, 1.04), 0.4, [(S(F("выгораю")), 0.06), (S(F("лишнем")), 0.05)], col="#ffb0a0")),
        (C(L(5)), C(F("какой")), lambda t, a, b: face(t, a, b, "focused", (0.5, -0.3), "#cfe0ff", 0.14, spk="k", z=(1.02, 1.12),
                                                      punches=[(S(F("один")), 0.05), (S(F("вопрос")), 0.07)], place="office", s=2.0, cy=680, dx=0.6,
                                                      extra_back=f'<g transform="translate(800 {470 + 10 * math.sin(t * 4):.0f}) scale({1 + 0.1 * bump(t, S(F("вопрос")), 0.4):.3f})">'
                                                      + txt(0, 60, "?", 200, ORANGE, 900) + '</g>')),
        (C(F("какой")), C(F("И", 2)), _side(scr_ask, "focused", (0.94, 1.04), 0.3, [(S(F("сроку")), 0.06), (S(F("четвергу")), 0.07)], col="#a0ffc8",
                                            hands=lambda t: tap(t, 1.0, 13))),
        (C(F("И", 2)), C(L(7)), leave_shot),
        (C(L(7)), C(L(8)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="office", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("восемь")), S(F("нужного"))), busy_xy=(900, 1040))),
        (C(L(8)), C(F("Но")), lambda t, a, b: last_slide(t, a, b, 0)),
        (C(F("Но")), DURATION, lambda t, a, b: last_slide(t, a, b, 1)),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("пять"): GREEN, F("слайдов"): ORANGE, F("ночью"): ORANGE, F("сорок"): RED, F("первой"): GOLD, F("Тридцать"): RED,
        F("никто"): RED, F("боюсь"): RED, F("всё"): ORANGE, F("выгораю"): RED, F("результат"): GREEN, F("сроку"): GREEN,
        F("Пять"): GREEN, F("четвергу"): GREEN, F("свободен"): GREEN, F("КОТ"): ORANGE, F("Сороковой"): GOLD, F("нужен", 2): RED}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("НУЖНО 5 СЛАЙДОВ", "#ffffff")], [("СДЕЛАЛ 40", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=112, dy=130, fit=900) + final_anchor(t))


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)
WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "слайды вылетают с 0 с"), ("keyboard_soft", 0.5, "веер слайдов"),
         ("fast_glitch", HOOK_HIT, "«слайдов» — удар камерой"), ("typing", 1.25, "слайды летят ночью"), ("riser", S(F("сорок")) + 0.05, "пик на «сорок»"),
         ("shock", S(F("сорок")), "табло 40"), ("keyboard_soft", S(F("Спасибо")), "кивок руководителя"), ("keyboard_soft", S(F("Нам")) + 0.1, "слайды"),
         ("level_up", S(F("первой")), "слайд «1»"), ("typing", c[3] + 0.05, "серая стопка"), ("oof", S(F("никто")), "глаз"),
         ("fast_glitch", S(F("открыл")) + 0.05, "глаз перечёркнут"), ("shock", S(F("боюсь")), "«боюсь»"), ("oof", S(F("мало")), "«мало»"),
         ("typing", c[5] + 0.05, "слайды множатся"), ("level_up", S(F("всё")), "«всё»"), ("fast_glitch", S(F("выгораю")), "батареи садятся"),
         ("oof", S(F("лишнем")), "«на лишнем»"), ("keyboard_soft", S(F("перед")), "«?»"), ("shock", S(F("вопрос")), "«вопрос»"),
         ("typing", S(F("какой")), "вопрос в чате"), ("level_up", S(F("сроку")), "сообщение ушло"), ("level_up", S(F("Пять")), "ответ «5 слайдов к четвергу»"),
         ("keyboard_soft", S(F("четвергу")), "четверг"), ("level_up", S(F("свободен")), "18:00, вечер свободен"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("восемь")), "сердечки"), ("level_up", S(F("нужного")), "кот прыгает"),
         ("level_up", S(F("Сороковой")) + 0.05, "слайд 40 сияет"), ("keyboard_soft", S(F("красивый")), "искры"), ("oof", S(F("нужен", 2)), "слайд откладывается"),
         ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
