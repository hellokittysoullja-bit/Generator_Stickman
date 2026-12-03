"""Рилсы про Лизу (158+): общие планы и предметы поверх series.py (только его давние функции — камера, места, панели,
субтитры, якорь, влёт). Лиза рассказывает от первого лица, поэтому в планах она говорит (рот по слогам, говорящий «l»).

Планы (возвращают SVG плана для make_frame):
    side(t, t0, t1, panel, ...)   — Лиза слева (≥ 45 % кадра), справа панель (лист, телефон, браузер)
    face(t, t0, t1, ...)          — крупно Лиза (голова-грудь)
    stage(t, t0, t1, ...)         — Лиза во весь рост в месте, с предметами вокруг (extra / extra_back)
    kot(t, t0, t1, kot_t, hit)    — призыв: комментарии «КОТ», кот запрыгивает
Места: place(t, name) — bed | morning | office | street | home (комната со столом) | kitchen | closet (спальня со шкафом).
Предметы: paper (лист списка), sticker, marker, chat (телефон с переписками), timer_ring, basket, sock, mug, wardrobe…
Слои размечены data-ck для nf_check_layout.py; пылинок мало, лучи — не чаще одного плана на рилс (батч 20).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import series as sr  # noqa: E402
from liza import liza  # noqa: E402
from series import GREEN, ORANGE, RED, bump, cam, check_mark, clamp, cross_mark, ease_io, ease_out, pop, prog, ptext, txt  # noqa: E402,F401

YEL = "#ffd24a"
PINK = "#ff7fb0"
BLUE = "#5b8cff"
PAPER = "#f6f0e2"
INKP = "#24304f"
STICK = [YEL, PINK, "#7fe0a8", "#8fc2ff", "#ffb066"]
DUST_N = 8                    # пылинок мало (батч 20)
sr.DUST_K = 1.0


def dust(t, seed=3, col="#cfe0ff"):
    return sr.dust(t, DUST_N, seed, col, 0.5)


# ---------------------------------------------------------------- места
PARALLAX = 400                         # ход фона за план, px (рилс со статичными сценами может поднять)


def home(t, evening=False, morning=False):
    """Комната со столом у окна: гладкая стена, окно (ночь / вечер / утро), полка, лампа; столешница поперёк кадра."""
    px = PARALLAX * (sr._PAR["u"] - 0.5) * sr._PAR["dir"]
    sky = "dawn" if morning else ("msky" if evening else "nightsky")
    o = [f'<g transform="translate({px:.1f} 0)">',
         f'<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#{"mwall" if morning else "hwall"})"/>', sr.wall_light(),
         f'<rect x="620" y="110" width="400" height="470" fill="url(#{sky})"/>']
    if not morning and not evening:
        o.append('<circle cx="900" cy="210" r="42" fill="#e9edf7" opacity=".9"/>')
    if morning or evening:
        o.append(f'<circle cx="{760 if morning else 940}" cy="{470 if morning else 430}" r="60" fill="#ffe7b0" opacity=".9"/>')
    rr = random.Random(11)
    for k in range(9):
        x, top = 625 + k * 44, rr.randint(380, 500)
        o.append(f'<rect x="{x}" y="{top}" width="40" height="{580 - top}" fill="{"#3a3f6e" if morning else "#0a1128"}"/>')
    o.append('<rect x="620" y="110" width="400" height="470" fill="none" stroke="#070c1c" stroke-width="18"/>'
             '<rect x="815" y="110" width="10" height="470" fill="#070c1c"/>')
    o.append('<rect x="40" y="300" width="330" height="16" rx="6" fill="#070c1c"/>')
    for k, c in enumerate(sr.BOOKS[:6]):
        h = 120 + (k * 37) % 50
        o.append(f'<rect x="{60 + k * 46}" y="{300 - h}" width="38" height="{h}" rx="5" fill="{c}" opacity=".8"/>')
    o.append('<circle cx="430" cy="250" r="54" fill="#3ddc84" opacity=".35"/><rect x="410" y="250" width="40" height="50" rx="6" fill="#8e5c38"/>')
    o.append('</g>')
    return "".join(o)


def table(y=1150, col="#5a3d2e", top="#7a5440"):
    return (f'<rect x="-400" y="{y}" width="1880" height="700" fill="{col}"/>'
            f'<rect x="-400" y="{y}" width="1880" height="24" fill="{top}"/>')


def kitchen(t, mess=0.0, shine=0.0):
    """Кухня: плитка-фартук гладкой полосой, шкафчики, мойка, плита; mess 0…1 — грязная посуда и крошки, shine — блеск."""
    px = PARALLAX * (sr._PAR["u"] - 0.5) * sr._PAR["dir"]
    o = [f'<g transform="translate({px:.1f} 0)">',
         '<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#cwall)"/>', sr.wall_light(),
         '<rect x="-1500" y="560" width="4080" height="430" fill="#2b5a6e" opacity=".55"/>',
         '<rect x="-300" y="120" width="1700" height="330" fill="#173246"/>']
    for k in range(6):
        o.append(f'<rect x="{-260 + k * 280}" y="140" width="250" height="290" rx="14" fill="#1f4358"/>'
                 f'<rect x="{-150 + k * 280}" y="380" width="70" height="12" rx="6" fill="#c9ccd4"/>')
    o.append('<path d="M760,560 L760,500 Q760,470 790,470 L850,470" stroke="#c9ccd4" stroke-width="16" fill="none" stroke-linecap="round"/>'
             '<rect x="-400" y="980" width="1880" height="40" fill="#d9d2c4"/><rect x="-400" y="1020" width="1880" height="700" fill="#24495c"/>'
             '<rect x="640" y="985" width="300" height="30" rx="10" fill="#9aa6b8"/>')
    r = random.Random(4)
    if mess > 0:
        for k in range(7):
            x = 620 + k * 48 + r.uniform(-10, 10)
            yy = 960 - (k % 3) * 34
            o.append(f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{70 * mess:.0f}" ry="{18 * mess:.0f}" fill="#e8edf3" stroke="#9aa6b8" stroke-width="5" opacity="{mess:.2f}"/>')
        for k in range(14):
            o.append(f'<circle cx="{r.uniform(-100, 1200):.0f}" cy="{r.uniform(1040, 1300):.0f}" r="{r.uniform(5, 11):.0f}" fill="#c9a26a" opacity="{0.8 * mess:.2f}"/>')
        o.append(f'<path d="M150,1100 q40,-30 90,0 q30,40 -20,60 q-60,10 -70,-60 Z" fill="#6b4f2a" opacity="{0.6 * mess:.2f}"/>')
    if shine > 0:
        for k in range(6):
            x, yy = 200 + k * 160, 1000 + (k % 2) * 160
            a = shine * (0.5 + 0.5 * math.sin(t * 7 + k))
            o.append(sr.star(x, yy, 26 * a + 6, "#ffffff", t * 90 + k * 30).replace('fill="#ffffff"', f'fill="#ffffff" opacity="{a:.2f}"'))
    o.append('</g>')
    return "".join(o)


def wardrobe(x, y, s, t, open_=0.0, spill=0.0):
    """Шкаф: open_ 0…1 — дверцы распахнуты, spill 0…1 — вещи вываливаются на пол дугами."""
    o = [f'<rect x="{x - 230 * s:.0f}" y="{y - 600 * s:.0f}" width="{460 * s:.0f}" height="{800 * s:.0f}" rx="{14 * s:.0f}" fill="#3a2a40"/>',
         f'<rect x="{x - 210 * s:.0f}" y="{y - 580 * s:.0f}" width="{420 * s:.0f}" height="{760 * s:.0f}" fill="#1a1426"/>']
    if open_ > 0:
        cols = ["#e0574a", "#5b8cff", "#ffd24a", "#7fe0a8", "#ff7fb0", "#c9ccd4"]
        for k in range(6):
            o.append(f'<path d="M{x - 170 * s + k * 66 * s:.0f},{y - 520 * s:.0f} l{-20 * s:.0f},{40 * s:.0f} l{50 * s:.0f},{240 * s:.0f} l{40 * s:.0f},0 Z" fill="{cols[k]}"/>')
    dw = 210 * s * (1 - 0.85 * open_)
    o.append(f'<rect x="{x - 210 * s:.0f}" y="{y - 580 * s:.0f}" width="{dw:.0f}" height="{760 * s:.0f}" fill="#5a4060"/>'
             f'<rect x="{x + 210 * s - dw:.0f}" y="{y - 580 * s:.0f}" width="{dw:.0f}" height="{760 * s:.0f}" fill="#4d3753"/>'
             f'<circle cx="{x - 210 * s + dw - 22 * s:.0f}" cy="{y - 200 * s:.0f}" r="{10 * s:.0f}" fill="#d9b36a"/>'
             f'<circle cx="{x + 210 * s - dw + 22 * s:.0f}" cy="{y - 200 * s:.0f}" r="{10 * s:.0f}" fill="#d9b36a"/>')
    if spill > 0:
        r = random.Random(2)
        cols = ["#e0574a", "#5b8cff", "#ffd24a", "#7fe0a8", "#ff7fb0", "#c9ccd4", "#b04ad9"]
        for k in range(9):
            u = clamp(spill * 1.6 - k * 0.08)
            if u <= 0:
                continue
            ex, ey = x + r.uniform(-420, 420) * s, y + r.uniform(120, 220) * s
            px_ = x + (ex - x) * u
            py_ = y - 300 * s + (ey - y + 300 * s) * u - 260 * s * math.sin(math.pi * u)
            o.append(f'<rect x="{px_ - 60 * s:.0f}" y="{py_ - 24 * s:.0f}" width="{120 * s:.0f}" height="{48 * s:.0f}" rx="{16 * s:.0f}" '
                     f'fill="{cols[k % 7]}" transform="rotate({(1 - u) * 300 + k * 23:.0f} {px_:.0f} {py_:.0f})"/>')
    return "".join(o)


def closet(t, spill=0.0, open_=1.0):
    """Спальня со шкафом: кровать слева, шкаф справа (дверцы, вещи на полу)."""
    px = PARALLAX * (sr._PAR["u"] - 0.5) * sr._PAR["dir"]
    return (f'<g transform="translate({px:.1f} 0)"><rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#bwall)"/>'
            + sr.wall_light() + '<rect x="-1500" y="1120" width="4080" height="900" fill="#141d3e"/>'
            '<rect x="-300" y="860" width="560" height="320" rx="30" fill="#2c3f7a"/><rect x="-300" y="820" width="560" height="70" rx="26" fill="#e8edf3"/>'
            '<rect x="60" y="220" width="260" height="200" rx="8" fill="#22305e" stroke="#0a1128" stroke-width="10"/>'
            + wardrobe(860, 1080, 1.0, t, open_, spill) + '</g>')


def office(t, clock="9:00", col="#ffffff"):
    return sr.office(t, clock, col)


def place(t, name):
    return {"bed": lambda: sr.bedroom(t, False, 0.2), "morning": lambda: sr.bedroom(t, True), "office": lambda: office(t),
            "street": lambda: sr.street(t, t * 0.6), "home": lambda: home(t), "home_eve": lambda: home(t, evening=True),
            "home_morn": lambda: home(t, morning=True), "kitchen": lambda: kitchen(t, 1.0), "kitchen_clean": lambda: kitchen(t, 0.0, 1.0),
            "closet": lambda: closet(t, 1.0)}[name]()


# ---------------------------------------------------------------- планы
def talk(t):
    return sr.talk(t, "l")


SWAY = 1.0                             # размах покачивания Лизы в stage (рилс может поднять, если кадру не хватает движения)


def stage(t, t0, t1, where="home", mood="neutral", look=(0.3, 0.1), x=300, y=600, s=1.3, pose="stand", hands=None, walk=0.0,
          head_drop=0.0, extra="", extra_back="", front="", z=(0.92, 1.04), fx=540, fy=700, dx=0.4, punches=(), sy=700, zmin=0.16,
          spk=True, light=None, bg=None, seed=None, jacket=0.0):
    """Лиза во весь рост (голова на y, по умолчанию 600 → ≥ 45 % кадра) в месте; extra — над ней, front — ещё выше (стол)."""
    o = [sr.defs(), bg if bg is not None else place(t, where), extra_back, dust(t, int(t0 * 7)),
         liza(x + 10 * SWAY * math.sin(t * 3.4), y + 5 * SWAY * math.sin(t * 5.1), s, t, mood, pose, look=look, seed=t0 if seed is None else seed, head_drop=head_drop, hands=hands,
              walk=walk, shade=0.42, light=light, talk=talk(t) if spk else 0.0, jacket=jacket), extra, front]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=fx, fy=fy, dx=dx, punches=punches, sy=sy, zmin=zmin)


PANEL = (410, 300, 520, 1040)          # Лиза + панель шириной 820 px с центром 520: наезд и тряска не подводят их ближе 40 px к краю


def side(t, t0, t1, panel, where="home", mood="curious", look=(0.75, 0.25), z=(0.86, 1.0), dx=0.3, punches=(), spk=True,
         pose="stand", hands=None, extra="", extra_back="", hero_x=280, light=("#cfe0ff", 0.06), head_drop=0.0, hero_y=590, fy=700):
    """Лиза слева (≥ 45 % кадра; hero_y — центр головы, ниже под якорем хука), справа панель: panel — SVG, уже нарисованный в PANEL (лист, телефон, браузер).
    fy — точка, вокруг которой камера наезжает (под якорем хука — макушка Лизы: наезд не опускает её ниже 45 % кадра)."""
    o = [sr.defs(), place(t, where), extra_back, dust(t, int(t0 * 10)),
         liza(hero_x + 12 * math.sin(t * 3.7), hero_y + 6 * math.sin(t * 5.3), 1.3, t, mood, pose, look=look, seed=t0, shade=0.45, light=light,
              talk=talk(t) if spk else 0.0, hands=hands, head_drop=head_drop), panel, extra]
    z0, z1 = (max(0.9, min(v, 1.02)) for v in z)       # отход не мельчит Лизу (≥ 45 %), наезд не уводит панель к краю
    return cam("".join(o), t, t0, t1, z0, z1, fx=520, fy=fy, dx=0.3 * dx, punches=punches, sy=fy, zmin=0.12)


def face(t, t0, t1, mood="sad", look=(0.0, 0.3), where="home", spk=True, z=(1.0, 1.12), punches=(), extra="", extra_back="", s=2.6,
         cx=540, cy=720, dx=0.4, pose="stand", hands=None, head_drop=0.0, light=("#cfe0ff", 0.1)):
    """Крупно Лиза (голова-грудь); кадр держит голову целиком."""
    top = cy - 92 * s * 1.5
    o = [sr.defs(), place(t, where), extra_back, dust(t, int(t0 * 10)),
         liza(cx, cy, s, t, mood, pose, look=look, seed=t0 * 3, light=light, shade=0.5, talk=talk(t) if spk else 0.0,
              hands=hands, head_drop=head_drop), extra]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=cx, fy=top, dx=dx, punches=punches, sy=top + 10)


def comments(x, y, w, h, t, kot_t):
    """Экран комментариев как sr.scr_comments, но заголовок кеглем 56 (текст на панелях не мельче 52, батч 20)."""
    s = sr.scr_comments(x, y, w, h, t, kot_t)
    return s.replace(txt(x + 44, y + 116, "Комментарии", 46, "#ffffff", 800, "start"), txt(x + 40, y + 112, "Комментарии", 56, "#ffffff", 900, "start"), 1)


def heart(x, y, r, col=RED, a=1.0):
    return (f'<path transform="translate({x:.0f} {y:.0f}) scale({r / 10:.3f})" opacity="{a:.2f}" fill="{col}" '
            'd="M0,9 C-12,0 -12,-10 -5,-10 C-2,-10 0,-7 0,-5 C0,-7 2,-10 5,-10 C12,-10 12,0 0,9 Z"/>')


def kot_busy(t, t0, x0=860, y0=1180, n=9):
    """Сердечки всплывают из поля «КОТ» и качаются — движение весь план призыва (своя копия: series.py не трогаем)."""
    o = []
    for k in range(n):
        st = t0 + 0.2 + k * 0.17
        if t < st:
            continue
        u = (t - st) % 1.5
        x = x0 - 60 * (k % 3) + 50 * math.sin(u * 5 + k)
        y = y0 - 620 * ease_out(u / 1.5)
        o.append(heart(x, y, 26 + 10 * (k % 2) + 8 * math.sin(u * 9), [RED, ORANGE, "#ff6fa8"][k % 3], clamp(1.4 * (1 - u / 1.5))))
    return "".join(o)


def kot(t, t0, t1, kot_t, hit, where="home", mood="smirk", beats=()):
    """Призыв: Лиза слева говорит, телефон с комментариями «КОТ», кот запрыгивает, сердечки всплывают из поля (движение весь план),
    толчки камеры на beats."""
    a = clamp(pop(t, t0 + 0.15, 0.4))
    jump = 240 * (1 - a) + 60 * abs(math.sin(t * 7)) * a
    x, y, w, h = PANEL
    extra = kot_busy(t, t0, 880, 1120) + f'<g transform="translate(0 {jump:.0f})" opacity="{a:.2f}">' + sr.cat(860, 1250, 0.42, t, look=-1) + '</g>'
    panel = sr.phone(x, y, w, h, t, comments(x, y, w, h, t, kot_t), glow=0.9)
    return side(t, t0, t1, panel, where, mood, (0.8, 0.5), (0.86, 1.0), 0.4, [(hit, 0.06)] + [(b, 0.04) for b in beats], extra=extra)


# ---------------------------------------------------------------- предметы
def paper(x, y, w, h, t, items, shown=None, title=None, done=(), red=0.0, cover=0.0, cover_text="ПОТОМ", keep=3, rot=-2.0,
          scroll=0.0, size=52, colors=None, name="paper", strike=()):
    """Лист списка (панель): items — строки; shown(k) → 0…1 сколько строки дописано; done[k] → 0…1 галочка; red 0…1 — все
    пункты горят красным; cover 0…1 — жёлтый стикер «ПОТОМ» закрывает всё, кроме первых keep строк; scroll — список
    уезжает вверх (строк); colors — цвет маркера строки."""
    shown = shown or (lambda k: 1.0)
    colors = colors or [INKP, "#d64545", "#3d5fe0", "#1f8a5a", "#b04ad9", "#e07a1a"]
    rh = size * 1.75
    o = [f'<g transform="rotate({rot:.1f} {x + w / 2:.0f} {y + h / 2:.0f})">',
         f'<rect data-ck="panel" data-n="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="{PAPER}"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="none" stroke="#d8cfbb" stroke-width="5"/>',
         f'<clipPath id="cl{name}"><rect x="{x}" y="{y + 20}" width="{w}" height="{h - 40}"/></clipPath><g clip-path="url(#cl{name})">']
    ty = y + 40
    if title:
        o.append(txt(x + w / 2, y + 96, title, 54, INKP, 900))
        ty = y + 140
    for k, it in enumerate(items):
        a = clamp(shown(k))
        if a <= 0:
            continue
        ry = ty + (k - scroll) * rh
        if ry < y - rh or ry > y + h:
            continue
        col = RED if red > 0.5 else colors[k % len(colors)]
        o.append(f'<circle cx="{x + 46}" cy="{ry + rh * 0.5:.0f}" r="{10 if red < 0.5 else 12 + 4 * red * abs(math.sin(t * 9 + k))}" fill="{col}"/>')
        # строка пишется слева направо: клип по ширине
        o.append(f'<clipPath id="r{name}{k}"><rect x="{x + 66}" y="{ry:.0f}" width="{(w - 90) * a:.0f}" height="{rh:.0f}"/></clipPath>'
                 f'<g clip-path="url(#r{name}{k})">' + ptext(x + 72, ry + rh * 0.66, w - 120, it, size, col, 800)[0] + '</g>')
        if red > 0.05:
            o.append(f'<rect x="{x + 22}" y="{ry + 6:.0f}" width="{w - 44}" height="{rh - 12:.0f}" rx="12" fill="{RED}" opacity="{0.16 * red:.2f}"/>')
        d = done[k] if k < len(done) else 0.0
        if d > 0:
            o.append(check_mark(x + w - 60, ry + rh * 0.5, 30, d))
        if k < len(strike) and strike[k] > 0:
            o.append(f'<rect x="{x + 66}" y="{ry + rh * 0.5 - 3:.0f}" width="{(w - 150) * strike[k]:.0f}" height="7" rx="3" fill="{INKP}"/>')
    o.append('</g>')
    if cover > 0:
        cy0 = ty + keep * rh + 10
        a = ease_out(clamp(cover))
        dy = -200 * (1 - a)
        o.append(f'<g transform="translate(0 {dy:.0f}) rotate({-3 + 3 * a:.1f} {x + w / 2:.0f} {cy0:.0f})" opacity="{clamp(cover * 2):.2f}">'
                 f'<rect x="{x + 16}" y="{cy0:.0f}" width="{w - 32}" height="{y + h - cy0 - 20:.0f}" rx="10" fill="{YEL}"/>'
                 f'<path d="M{x + w - 16},{y + h - 110} l0,90 l-90,0 Z" fill="#e0b52c"/>'
                 + txt(x + w / 2, cy0 + (y + h - cy0) / 2 + 30, cover_text, 92, "#7a5a10", 900) + '</g>')
    o.append('</g>')
    return "".join(o)


def sticker(x, y, s, col=YEL, rot=0.0, a=1.0, text="", tcol="#5a4510", size=40):
    """Квадратный стикер с загнутым углом; a 0…1 — шлепок (прилетает крупнее и садится)."""
    if a <= 0:
        return ""
    sc = s * (1 + 0.5 * (1 - ease_out(clamp(a))))
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc:.3f})" opacity="{clamp(a * 3):.2f}">'
            f'<rect x="-60" y="-60" width="120" height="120" rx="6" fill="{col}"/><path d="M60,30 l0,30 l-30,0 Z" fill="#000" opacity=".15"/>'
            + (txt(0, size * 0.35, text, size, tcol, 900) if text else '<rect x="-36" y="-20" width="72" height="9" rx="4" fill="#000" opacity=".18"/>'
                                                                    '<rect x="-36" y="4" width="50" height="9" rx="4" fill="#000" opacity=".18"/>')
            + '</g>')


def marker(x, y, s, col, rot=0.0):
    """Маркер с колпачком цвета чернил."""
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})">'
            f'<rect x="-22" y="-120" width="44" height="200" rx="18" fill="#e8edf3"/><rect x="-24" y="-150" width="48" height="70" rx="16" fill="{col}"/>'
            f'<path d="M-14,80 L0,118 L14,80 Z" fill="{col}"/><rect x="-22" y="40" width="44" height="14" fill="{col}" opacity=".6"/></g>')


def pen(x, y, s, col, rot=30.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})">'
            f'<rect x="-12" y="-150" width="24" height="170" rx="10" fill="{col}"/><path d="M-12,20 L0,52 L12,20 Z" fill="#f0d9b0"/>'
            f'<path d="M-4,40 L0,52 L4,40 Z" fill="{INKP}"/></g>')


def chat(x, y, w, h, t, msgs, title="Чаты", col="#9cc0ff", buzz=0.0, name="chat", size=52):
    """Телефон с перепиской: msgs — [(t_in, текст, mine)] сверху вниз; чужое слева серым, своё справа синим."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, title, 56, "#ffffff", 900, "start")]
    yy = y + 200
    for t_in, text, mine in msgs:
        a = clamp(pop(t, t_in, 0.25))
        if a <= 0:
            continue
        body, hh = ptext(0, 0, w - 170, text, size, "#ffffff", 800)
        bw = min(w - 70, max(160, max(sr.nf_draw.font(size).getlength(ln) for ln in sr.lines_of(text, size, (w - 170) * 0.92)) * 0.95 + 70))
        bx = x + w - 30 - bw if mine else x + 30
        sc = 0.6 + 0.4 * ease_out(a)
        bob = 5 * math.sin(t * 4.5 + yy * 0.01)                  # пузыри чуть покачиваются: экран живой и между сообщениями
        o.append(f'<g opacity="{a:.2f}" transform="translate({bx + (bw if mine else 0):.0f} {yy + bob:.1f}) scale({sc:.3f}) translate({-(bw if mine else 0):.0f} 0)">'
                 f'<rect x="0" y="0" width="{bw:.0f}" height="{hh + 46:.0f}" rx="32" fill="{"#3d5fe0" if mine else "#2f3446"}"/>'
                 f'<g transform="translate(32 {size + 10})">{body}</g></g>')
        yy += hh + 70
    return sr.phone(x, y, w, h, t, "".join(o), glow=0.9, buzz=buzz, name=name, col=col)


def timer_ring(cx, cy, r, t, t0, left_s=20 * 60, speed=60.0, col=GREEN):
    """Таймер кольцом: «20:00» и убывает (speed — секунд таймера за секунду ролика)."""
    rem = max(0.0, left_s - max(0.0, t - t0) * speed)
    frac = rem / left_s
    a1 = -math.pi / 2 + 2 * math.pi * frac
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    arc = (f'<path d="M{cx:.0f},{cy - r:.0f} A{r},{r} 0 {1 if frac > 0.5 else 0} 1 {x1:.1f},{y1:.1f}" stroke="{col}" stroke-width="22" fill="none" stroke-linecap="round"/>'
           if frac < 0.999 else f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{col}" stroke-width="22" fill="none"/>')
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0c0e16" opacity=".85"/><circle cx="{cx}" cy="{cy}" r="{r}" stroke="#2c3350" stroke-width="22" fill="none"/>'
            + arc + txt(cx, cy + r * 0.22, f"{int(rem // 60):02d}:{int(rem % 60):02d}", int(r * 0.6), "#ffffff", 900))


def mug(x, y, s, col="#e0574a", steam=0.0, t=0.0):
    o = [f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
         f'<path d="M56,-50 q50,0 50,40 q0,40 -50,40" stroke="{col}" stroke-width="16" fill="none"/>'
         f'<rect x="-60" y="-80" width="120" height="140" rx="20" fill="{col}"/><rect x="-60" y="-80" width="120" height="20" rx="10" fill="#000" opacity=".15"/>']
    if steam > 0:
        for k in range(3):
            ph = (t * 0.8 + k * 0.33) % 1
            o.append(f'<path d="M{-30 + k * 30},{-100 - ph * 90:.0f} q15,-20 0,-40 q-15,-20 0,-40" stroke="#ffffff" stroke-width="8" fill="none" '
                     f'stroke-linecap="round" opacity="{steam * 0.5 * (1 - ph):.2f}"/>')
    o.append('</g>')
    return "".join(o)


def sock(x, y, s, rot=0.0, col="#ff7fb0"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})">'
            f'<path d="M-30,-90 L30,-90 L30,20 Q30,60 70,60 L90,60 Q110,90 80,100 L0,100 Q-30,100 -30,60 Z" fill="{col}"/>'
            f'<rect x="-30" y="-90" width="60" height="26" fill="#ffffff" opacity=".7"/><circle cx="0" cy="-10" r="8" fill="#fff" opacity=".6"/>'
            f'<circle cx="40" cy="40" r="8" fill="#fff" opacity=".6"/></g>')


def basket(x, y, s, fill=0.0, items=None):
    """Плетёная корзина; fill 0…1 — сколько вещей сверху торчит; items — [(svg-функция от (x, y, s))]."""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">']
    if fill > 0:
        cols = ["#ff7fb0", "#5b8cff", "#ffd24a", "#7fe0a8", "#e0574a"]
        for k in range(int(1 + 4 * fill)):
            o.append(f'<ellipse cx="{-80 + k * 40}" cy="{-90 - 30 * fill + (k % 2) * 20:.0f}" rx="56" ry="34" fill="{cols[k % 5]}" transform="rotate({k * 25 - 40} {-80 + k * 40} -90)"/>')
    o.append('<path d="M-160,-90 L160,-90 L130,110 L-130,110 Z" fill="#c9923a"/><path d="M-160,-90 L160,-90" stroke="#8a5f20" stroke-width="20" stroke-linecap="round"/>')
    for k in range(5):
        o.append(f'<path d="M{-150 + k * 4},{-50 + k * 36} L{150 - k * 4},{-50 + k * 36}" stroke="#8a5f20" stroke-width="7" opacity=".7"/>')
    for k in range(7):
        o.append(f'<path d="M{-120 + k * 40},-80 L{-110 + k * 37},100" stroke="#a7762a" stroke-width="6" opacity=".7"/>')
    o.append('</g>')
    return "".join(o)


def thought(x, y, r, t, text, col="#ffffff", tcol=INKP, a=1.0, size=44, rot=0.0):
    """Пузырь мысли с текстом и тремя кружками-хвостиком к голове снизу слева."""
    if a <= 0:
        return ""
    sc = 0.6 + 0.4 * ease_out(clamp(a))
    body, hh = ptext(0, 0, r * 1.7, text, size, tcol, 900, "middle")
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc:.3f})" opacity="{clamp(a * 2):.2f}">'
            f'<circle cx="{-r * 0.9:.0f}" cy="{r * 0.95:.0f}" r="{r * 0.12:.0f}" fill="{col}"/><circle cx="{-r * 1.15:.0f}" cy="{r * 1.25:.0f}" r="{r * 0.07:.0f}" fill="{col}"/>'
            f'<ellipse cx="0" cy="0" rx="{r:.0f}" ry="{r * 0.78:.0f}" fill="{col}"/>'
            f'<g transform="translate({-r * 0.85:.0f} {size * 0.35 - hh / 2 + size * 0.7:.0f})">{body}</g></g>')


def big_word(x, y, text, size, col, t, t0, name="word", rot=0.0, a_out=None):
    """Крупное слово-удар над сценой (метка): прилетает с перелётом на t0, слегка дышит."""
    a = clamp(pop(t, t0, 0.25))
    if a <= 0:
        return ""
    k = 1 if a_out is None or t < a_out else 1 - clamp((t - a_out) / 0.2)
    sc = 1.35 - 0.35 * ease_out(a) + 0.02 * math.sin(t * 7)
    return (f'<g data-ck="label" data-n="{name}" opacity="{clamp(a * 2) * k:.2f}" transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc:.3f})">'
            + txt(0, size * 0.35, text, size, col, 900, extra='stroke="#070b18" stroke-width="12" paint-order="stroke"') + '</g>')


def sparkle(x, y, r, t, seed=0.0, col="#ffffff"):
    a = 0.5 + 0.5 * math.sin(t * 6 + seed)
    return sr.star(x, y, r * (0.6 + 0.4 * a), col, t * 60 + seed * 40)


def water(t, level, a=1.0, bubbles=0.0):
    """Вода поднимается (утонула в делах): волна по верху на уровне level, пузыри; рисуется поверх сцены."""
    if a <= 0:
        return ""
    pts = [f"M-400,{level + 14 * math.sin(t * 4):.0f}"]
    for k in range(13):
        x = -400 + (k + 1) * 160
        pts.append(f"Q{x - 80},{level - 30 * math.sin(t * 5 + k):.0f} {x},{level + 14 * math.sin(t * 4 + k * 1.3):.0f}")
    d = " ".join(pts) + " L1680,2200 L-400,2200 Z"
    o = [f'<g opacity="{a:.2f}"><path d="{d}" fill="#2f6fd6" opacity=".55"/>',
         f'<path d="{" ".join(pts)}" stroke="#bfe0ff" stroke-width="10" fill="none" opacity=".8"/>']
    if bubbles > 0:
        r = random.Random(7)
        for k in range(10):
            x0, sp = r.uniform(60, 1020), r.uniform(0.6, 1.2)
            u = (t * sp + k * 0.13) % 1.0
            y = 1340 - (1340 - level) * u
            o.append(f'<circle cx="{x0 + 14 * math.sin(t * 6 + k):.0f}" cy="{y:.0f}" r="{8 + 6 * (k % 3)}" fill="none" stroke="#dff0ff" '
                     f'stroke-width="5" opacity="{bubbles * (1 - u):.2f}"/>')
    o.append('</g>')
    return "".join(o)


def no_solo(subs):
    """Субтитры без одиночных слов: группа из одного слова (длинное слово не влезло в строку к соседу) сливается с соседней
    группой той же реплики — тогда субтитр в две строки; реплика из одного слова — с предыдущей группой."""
    line = {round(w["start"], 3): w["line"] for w in sr.WD}

    def ln(c):
        return line.get(round(c["words"][0][1], 3))

    def merge(a, b):
        n = len(a["words"])
        return dict(t0=a["t0"], words=a["words"] + b["words"], key={**a["key"], **{i + n: v for i, v in b["key"].items()}},
                    end=b["end"], t1=b["t1"])
    out = [dict(c) for c in subs]
    k = 0
    while k < len(out):
        c = out[k]
        if len(c["words"]) > 1:
            k += 1
            continue
        prev = out[k - 1] if k > 0 else None
        nxt = out[k + 1] if k + 1 < len(out) else None
        same_p = prev is not None and ln(prev) == ln(c)
        same_n = nxt is not None and ln(nxt) == ln(c)
        if same_n and (not same_p or len(nxt["words"]) <= len(prev["words"])):
            out[k:k + 2] = [merge(c, nxt)]
        elif same_p or (prev is not None and not same_n):
            out[k - 1:k + 1] = [merge(prev, c)]
            k -= 1
        elif nxt is not None:
            out[k:k + 2] = [merge(c, nxt)]
        else:
            k += 1
    return out
