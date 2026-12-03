"""Рилс 154 «Зарплата на три дня» — Макс от первого лица (формат «Никиты», как 145–148). Реплики — episode.py;
общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «ЗАРПЛАТА ПРИШЛА / ДЕНЕГ НЕТ» с кадра 0; в квартире Макс с телефоном, уведомление «+ Зарплата», пятница,
купюры фонтаном; влёт hook_cam, удар на «пятницу». Дальше: банк — ПТ → ПН, деньги утекают; крупно Макс с пустым
кошельком; коробки падают одна за другой (наушники, кофемашина, курс); гора коробок «НУЖНО»; Макс обнимает коробку,
открывает — сердечки лопаются, улыбка гаснет; корзина: вещи ложатся, таймер «24:00»; через сутки половина тускнеет и
исчезает; «КОТ»; кофемашина на кухне, пар из чашки — якорь-петля «КОФЕМАШИНА / ЧЕРЕЗ СУТКИ».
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
sr.MESS[0] = 0.0
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("пятницу")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
CARD = "#b9895a"
CARD_HI = "#d9a873"
CARD_SH = "#8a6440"
MONEY = "#6fcf8a"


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


def _side(scr, mood, z, dx, punches, col="#ffd890", glow=0.8, hands=None, place="flat", hx=None):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk="k", col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx)


# ---------------------------------------------------------------- предметы
def bill(x, y, s, rot=0.0, a=1.0):
    """Купюра: зелёный прямоугольник с кругом и «₽»."""
    return (f'<g opacity="{a:.2f}" transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<rect x="-70" y="-38" width="140" height="76" rx="8" fill="{MONEY}" stroke="#1f6a3a" stroke-width="6"/>'
            '<circle cx="0" cy="0" r="22" fill="none" stroke="#1f6a3a" stroke-width="5"/>'
            '<text x="0" y="12" font-family="Onest" font-weight="900" font-size="34" text-anchor="middle" fill="#1f6a3a">₽</text></g>')


def bills_fly(t, t0, x0, y0, n=10, up=True, spread=420, seed=1, dur=1.2, s=0.8):
    """Купюры летят из точки (x0, y0): up — фонтаном вверх, иначе разлетаются в стороны и падают."""
    o = []
    for k in range(n):
        st = t0 + k * 0.09
        if t < st:
            continue
        u = ((t - st) % dur) / dur
        ang = (k * 2.39 + seed) % (2 * math.pi)
        dx = math.cos(ang) * spread * u
        dy = (-900 * u + 700 * u * u) if up else (-260 * u + 900 * u * u)
        o.append(bill(x0 + dx, y0 + dy, s * (0.8 + 0.3 * (k % 3) / 2), 200 * u * (1 if k % 2 else -1) + 20 * k, clamp(1.6 * (1 - u))))
    return "".join(o)


def wallet(x, y, s, t, full=1.0, moth=0.0):
    """Кошелёк раскрытый: full — купюры торчат, moth > 0 — из пустого вылетает моль."""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})">']
    if full > 0:
        for k in range(3):
            o.append(bill(-40 + 40 * k, -70 - 20 * full - 8 * k, 0.9, -12 + 12 * k, full))
    o.append('<rect x="-150" y="-70" width="300" height="190" rx="26" fill="#6b3a24" stroke="#2a160c" stroke-width="8"/>'
             '<path d="M-150,-20 L150,-20" stroke="#4a2616" stroke-width="8"/>'
             '<rect x="60" y="10" width="110" height="70" rx="18" fill="#8a4a2e" stroke="#2a160c" stroke-width="7"/><circle cx="100" cy="45" r="12" fill="#e8c070"/>')
    if moth > 0:
        u = moth
        mx, my = -20 + 160 * u + 30 * math.sin(t * 7), -110 - 300 * u + 20 * math.sin(t * 11)
        fl = 0.5 + 0.5 * abs(math.sin(t * 22))
        o.append(f'<g transform="translate({mx:.0f} {my:.0f})"><ellipse cx="-22" cy="0" rx="{26 * fl + 6:.0f}" ry="18" fill="#c9bfa8"/>'
                 f'<ellipse cx="22" cy="0" rx="{26 * fl + 6:.0f}" ry="18" fill="#c9bfa8"/><ellipse cx="0" cy="0" rx="8" ry="22" fill="#6a5f4a"/></g>')
    o.append('</g>')
    return "".join(o)


def headphones(x, y, s, col="#3d5fe0"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})"><path d="M-70,20 L-70,-10 A70,70 0 0 1 70,-10 L70,20" stroke="#101830" '
            f'stroke-width="18" fill="none"/><rect x="-96" y="0" width="50" height="80" rx="20" fill="{col}" stroke="#101830" stroke-width="7"/>'
            f'<rect x="46" y="0" width="50" height="80" rx="20" fill="{col}" stroke="#101830" stroke-width="7"/></g>')


def coffee_machine(x, y, s, t, steam=0.0, cup=True):
    """Кофемашина: корпус, носик, кнопка, чашка; steam 0…1 — пар из чашки."""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})">',
         '<rect x="-90" y="-120" width="180" height="240" rx="22" fill="#d64545" stroke="#101830" stroke-width="8"/>',
         '<rect x="-70" y="-100" width="140" height="50" rx="10" fill="#101830"/>',
         f'<circle cx="40" cy="-75" r="12" fill="{GREEN if steam > 0 else "#3a3f55"}"/>',
         '<rect x="-60" y="-30" width="120" height="110" rx="10" fill="#2a1a1a"/><rect x="-16" y="-30" width="32" height="26" fill="#101830"/>']
    if cup:
        o.append('<path d="M-36,30 L36,30 L30,80 L-30,80 Z" fill="#f4efe2" stroke="#101830" stroke-width="5"/>'
                 '<path d="M36,40 q22,6 0,26" stroke="#f4efe2" stroke-width="7" fill="none"/>')
    if steam > 0:
        for k in range(3):
            ph = (t * 1.3 + k * 0.33) % 1
            o.append(f'<path d="M{-14 + 14 * k},{20 - 140 * ph:.0f} q16,-22 0,-44 q-16,-22 0,-44" stroke="#e8edf3" stroke-width="8" fill="none" '
                     f'stroke-linecap="round" opacity="{steam * 0.8 * (1 - ph):.2f}"/>')
    o.append('</g>')
    return "".join(o)


def course(x, y, s, col="#3ddc84"):
    """Курс: экран с кнопкой «плей»."""
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.3f})"><rect x="-100" y="-70" width="200" height="140" rx="16" fill="#1a2140" '
            f'stroke="#101830" stroke-width="8"/><circle cx="0" cy="0" r="40" fill="{col}"/><path d="M-12,-20 L22,0 L-12,20 Z" fill="#0c1a12"/></g>')


ITEMS = {"phones": headphones, "coffee": lambda x, y, s: coffee_machine(x, y, s, 0.0), "course": course}


def box(x, y, s, t, item=None, lid=0.0, rot=0.0, name="box"):
    """Коробка доставки: на боку нарисован товар; lid 0…1 — клапаны раскрываются."""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})">',
         f'<rect data-ck="panel" data-n="{name}" x="-150" y="-110" width="300" height="220" rx="10" fill="{CARD}" stroke="{CARD_SH}" stroke-width="8"/>',
         f'<rect x="-150" y="-110" width="300" height="34" fill="{CARD_HI}"/><path d="M0,-110 l0,40" stroke="{CARD_SH}" stroke-width="10"/>']
    if lid > 0:
        a = 100 * ease_out(clamp(lid))
        o.append(f'<path d="M-150,-110 L{-150 - 120 * math.sin(math.radians(a)):.0f},{-110 - 120 * math.cos(math.radians(a)):.0f} L0,-110 Z" fill="{CARD_HI}" stroke="{CARD_SH}" stroke-width="6"/>'
                 f'<path d="M150,-110 L{150 + 120 * math.sin(math.radians(a)):.0f},{-110 - 120 * math.cos(math.radians(a)):.0f} L0,-110 Z" fill="{CARD_HI}" stroke="{CARD_SH}" stroke-width="6"/>')
    if item:
        o.append(f'<circle cx="0" cy="20" r="78" fill="#f4efe2" opacity=".85"/>' + ITEMS[item](0, 20, 0.62))
    o.append('</g>')
    return "".join(o)


def drop_y(t, t0, y1, h=480):
    """Падение сверху к y1 с отскоком."""
    u = clamp((t - t0) / 0.32)
    if u < 1:
        return y1 - h * (1 - u * u)
    v = t - t0 - 0.32
    return y1 - 60 * abs(math.sin(v * 9)) * math.exp(-v * 6)


def day_chip(x, y, text, col, sc=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({sc:.3f})"><rect x="-90" y="-56" width="180" height="112" rx="24" fill="{col}" stroke="#101830" '
            f'stroke-width="7"/>' + txt(0, 28, text, 78, "#ffffff", 900) + '</g>')


def money_bar(x, y, w, level, t):
    col = GREEN if level > 0.4 else ORANGE if level > 0.12 else RED
    bl = 0.5 + 0.5 * math.sin(t * 12) if level < 0.05 else 1.0
    return (f'<rect x="{x}" y="{y}" width="{w}" height="60" rx="30" fill="#0c0e16" stroke="#3a3f55" stroke-width="6"/>'
            f'<rect x="{x + 10}" y="{y + 10}" width="{max(0.0, (w - 20) * level):.0f}" height="40" rx="20" fill="{col}" opacity="{bl:.2f}"/>')


# ---------------------------------------------------------------- экраны
def scr_bank(x, y, w, h, t, t0, mode=0):
    """Банк: mode 0 — пятница, уведомление «+ Зарплата», деньги полные; mode 1 — день летит ПТ → ПН, полоса тает."""
    o = [head(x, y, w, "Банк")]
    if mode == 0:
        a = clamp(pop(t, 0.05, 0.25))
        o.append(f'<g opacity="{a:.2f}" transform="translate(0 {-120 * (1 - ease_out(a)):.0f})"><rect x="{x + 24}" y="{y + 180}" width="{w - 48}" height="150" rx="32" '
                 f'fill="#2c3350" stroke="{GREEN}" stroke-width="7"/>' + txt(x + w / 2, y + 278, "+ Зарплата", 62, GREEN, 900) + '</g>')
        o.append(day_chip(x + w / 2, y + 470, "ПТ", "#3d5fe0", 1 + 0.25 * bump(t, S(F("пятницу")), 0.4)))
        o.append(money_bar(x + 40, y + 620, w - 80, 1.0, t))
        o.append(wallet(x + w / 2, y + 860, 0.9 + 0.06 * math.sin(t * 8), t, 1.0))
    else:
        flip = clamp((t - S(F("понедельник")) + 0.1) / 0.25)
        day, col = ("ПТ", "#3d5fe0") if flip < 0.5 else ("ПН", RED)
        sq = abs(1 - 2 * flip) if flip < 1 else 1.0
        o.append(f'<g transform="translate({x + w / 2:.0f} {y + 330}) scale(1 {max(0.05, sq):.2f}) translate({-x - w / 2:.0f} {-y - 330})">'
                 + day_chip(x + w / 2, y + 330, day, col, 1.2) + '</g>')
        lev = clamp(1 - (t - t0) / max(0.3, S(F("денег")) - t0))
        o.append(money_bar(x + 40, y + 500, w - 80, lev, t))
        o.append(bills_fly(t, t0, x + w / 2, y + 760, 8, False, 300, 2, 0.9, 0.7))
        o.append(wallet(x + w / 2, y + 820, 0.85, t, lev))
    return "".join(o)


CART = [("Кофемашина", "coffee"), ("Кроссовки", None), ("Лампа", None), ("Рюкзак", None)]
GONE = (2, 3)


def cart_row(x, y, w, k, a, fade=0.0, keep=0.0, t=0.0):
    name, _ = CART[k]
    dx = (1 - ease_out(a)) * 360 + 420 * ease_io(fade)
    col = "#ffffff" if fade <= 0 else "#8a90a6"
    o = (f'<g transform="translate({dx:.0f} 0)" opacity="{a * (1 - 0.85 * fade):.2f}"><rect x="{x + 24}" y="{y}" width="{w - 48}" height="116" rx="24" '
         f'fill="#222a40" stroke="{GREEN if keep else "#222a40"}" stroke-width="6"/>' + ptext(x + 60, y + 74, w - 200, name, 44, col, 800)[0])
    if keep > 0:
        o += sr.check_mark(x + w - 80, y + 58, 34, keep)
    return o + '</g>'


def cart_icon(x, y, s, col="#ffffff"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-60,-40 L-40,-40 L-20,30 L50,30 L62,-20 L-30,-20" stroke="{col}" '
            f'stroke-width="9" fill="none" stroke-linejoin="round"/><circle cx="-14" cy="52" r="11" fill="{col}"/><circle cx="44" cy="52" r="11" fill="{col}"/></g>')


def day_ring(cx, cy, r, t, t0, t_zero=None, col=GREEN):
    """Таймер на сутки «24:00» → вниз (часы:минуты, быстро); t_zero — к этому моменту дошёл до «0:00»."""
    if t_zero is None:
        rem = min(24 * 60, max(0.0, 24 * 60 - (t - t0) * 40))
    else:
        rem = 24 * 60 * (1 - ease_io(clamp((t - t0) / max(0.1, t_zero - t0))))
    frac = rem / (24 * 60)
    a0 = -math.pi / 2
    a1 = a0 + 2 * math.pi * frac
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    arc = (f'<path d="M{cx:.0f},{cy - r:.0f} A{r},{r} 0 {1 if frac > 0.5 else 0} 1 {x1:.1f},{y1:.1f}" stroke="{col}" stroke-width="22" fill="none" stroke-linecap="round"/>'
           if 0.001 < frac < 0.999 else (f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{col}" stroke-width="22" fill="none"/>' if frac >= 0.999 else ""))
    m = int(round(rem))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#2c3350" stroke-width="22" fill="none"/>' + arc
            + txt(cx, cy + 30, f"{m // 60}:{m % 60:02d}", int(r * 0.62), "#ffffff", 900))


def scr_cart(x, y, w, h, t, t0):
    """«Теперь всё, что хочу, лежит в корзине»: вещи по одной въезжают в корзину."""
    o = [head(x, y, w, "Корзина"), cart_icon(x + w - 80, y + 72, 0.8, GOLD)]
    for k in range(4):
        a = clamp(pop(t, t0 + 0.12 + 0.2 * k, 0.22))
        if a > 0:
            o.append(cart_row(x, y + 190 + 132 * k, w, k, a))
    return "".join(o)


def scr_timer(x, y, w, h, t, t0):
    """«лежит в корзине сутки»: корзина сжата, большой таймер «24:00» пошёл."""
    o = [head(x, y, w, "Корзина"), cart_icon(x + w - 80, y + 72, 0.8, GOLD)]
    for k in range(4):
        o.append(f'<rect x="{x + 40 + k * ((w - 80) / 4):.0f}" y="{y + 180}" width="{(w - 80) / 4 - 14:.0f}" height="60" rx="14" fill="#222a40"/>')
    sc = 1 + 0.12 * bump(t, S(F("сутки")), 0.45)
    o.append(f'<g transform="translate({x + w / 2:.0f} {y + 520}) scale({sc:.3f}) translate({-x - w / 2:.0f} {-y - 520})">'
             + day_ring(x + w / 2, y + 520, 190, t, S(F("сутки")) - 0.1) + '</g>')
    a = clamp(pop(t, S(F("сутки")), 0.25))
    o.append(f'<g opacity="{a:.2f}">' + txt(x + w / 2, y + 860, "сутки", 72, GREEN, 900) + '</g>')
    return "".join(o)


def scr_after(x, y, w, h, t, t0):
    """«Через сутки половина вещей уже не нужна»: таймер добежал, две вещи тускнеют и уезжают, кофемашина с галочкой."""
    o = [head(x, y, w, "Корзина"), cart_icon(x + w - 80, y + 72, 0.8, GOLD)]
    o.append(day_ring(x + w / 2, y + 330, 120, t, t0, S(F("сутки", 2)) + 0.3))
    fade = clamp((t - S(F("половина")) - 0.05) / 0.5)
    keep = clamp(pop(t, S(F("нужна")), 0.25))
    for k in range(4):
        o.append(cart_row(x, y + 500 + 126 * k, w, k, 1.0, fade if k in GONE else 0.0, keep if k == 0 else 0.0, t))
    for k in GONE:
        if 0 < fade < 1:
            o.append(sr.cross_mark(x + w - 90, y + 558 + 126 * k, 40, 1 - fade))
    return "".join(o)


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: вечер в квартире, Макс с телефоном: «+ Зарплата», пятница, купюры фонтаном из экрана."""
    s, cy = 1.62, 676
    sl = math.sin(t * 9)
    ph = (505, 470, 450, 820)
    o = [defs(), sr.place_bg(t, "flat"), dust(t, 20, 1),
         maks(285, cy, s, t, "smirk" if t < HOOK_HIT else "wide", "hands", look=(0.9, 0.2), seed=2.0, shade=0.4,
              hands=[(-130, 420), (210 + 30 * sl, 300 - 30 * abs(sl))]),
         bills_fly(t, 0.0, 755, 700, 12, True, 420, 1, 1.1, 0.85),
         sr.phone(*ph, t, scr_bank(*ph, t, 0, 0), glow=1.0 + 0.4 * bump(t, HOOK_HIT, 0.5), col="#a0ffc8"),
         sr.speed_lines(t, 560, 1080, 380, 680, 6, "#a0ffc8", 0.25, 3)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def empty_face(t, t0, t1):
    """«денег уже нет!»: крупно Макс в шоке, перед ним пустой кошелёк, из него вылетает моль."""
    m = clamp((t - S(F("нет")) + 0.1) / 1.0)
    front = wallet(640, 1000 + 10 * math.sin(t * 6), 1.1, t, 0.0, m) + bills_fly(t, t0 - 0.4, 640, 960, 5, False, 500, 4, 1.0, 0.7)
    return face(t, t0, t1, "shock", (0.5, 0.5), "#ffb0a0", 0.14, spk="k", z=(1.02, 1.14), punches=[(S(F("денег")), 0.06), (S(F("нет")), 0.08)],
                place="flat", extra=front, s=2.0, cx=430, cy=680, dx=0.4)


def drops(t, t0, t1, n):
    """Коробки падают: n-я коробка (0 наушники, 1 кофемашина, 2 курс) прилетает на своём слове, прежние уже стоят горкой."""
    spots = [(770, 1110, -4), (690, 880, 5), (800, 660, -6)]
    items = ["phones", "coffee", "course"]
    words = [S(F("Наушники")), S(F("Кофемашина")), S(F("Курс"))]
    o = []
    for k in range(n + 1):
        x, y, r = spots[k]
        yy = drop_y(t, words[k] - 0.18, y) if k == n else y
        o.append(box(x, yy, 0.95, t, items[k], 0.0, r + (6 * math.sin(t * 7) if k == n else 0), f"box{k}"))
    hit = words[n] + 0.14
    a = bump(t, hit, 0.4)
    if a > 0:
        x, y, _ = spots[n]
        o.append(f'<ellipse cx="{x}" cy="{y + 110}" rx="{200 + 120 * a:.0f}" ry="{30 + 20 * a:.0f}" fill="#cfd6e6" opacity="{0.5 * a:.2f}"/>')
    mood = ["smirk", "wide", "smirk"][n]
    return stage(t, t0, t1, "flat", mood, front="".join(o), look=(0.9, -0.2), z=[(0.94, 1.04), (1.04, 0.94), (0.96, 1.06)][n], dx=[0.5, -0.5, 0.5][n],
                 pose="hands", hands=[(-120, 380), (200, 220 - 40 * abs(math.sin(t * 8)))], punches=[(hit, 0.07)], x=320)


def pile(t, t0, t1):
    """«Всё было очень нужно»: Макс гордо у горы коробок, на «нужно» — штамп «НУЖНО»."""
    spots = [(770, 1110, -4), (690, 880, 5), (800, 660, -6)]
    o = [rays(770, 860, t, GOLD, 0.12, 12, 700)]
    for k, it in enumerate(["phones", "coffee", "course"]):
        x, y, r = spots[k]
        o.append(box(x, y + 6 * math.sin(t * 4 + k), 0.95, t, it, 0.0, r + 2 * math.sin(t * 3 + k), f"box{k}"))
    b = clamp(pop(t, S(F("нужно")), 0.22))
    if b > 0:
        sc = 1.4 - 0.4 * ease_out(b)
        o.append(f'<g data-ck="label" data-n="stamp" opacity="{b:.2f}" transform="translate(760 430) rotate(-10) scale({sc:.3f})">'
                 f'<rect x="-200" y="-75" width="400" height="150" rx="18" fill="{PAPER}" stroke="{GREEN}" stroke-width="10"/>'
                 + txt(0, 32, "НУЖНО", 92, GREEN, 900) + '</g>')
    return stage(t, t0, t1, "flat", "smirk", front="".join(o), look=(0.9, -0.1), z=(1.04, 0.94), dx=-0.5, pose="hands",
                 hands=[(-120, 400), (240, 120 + 30 * math.sin(t * 6))], punches=[(S(F("очень")), 0.05), (S(F("нужно")), 0.07)], x=320)


def hug_box(t, t0, t1, part):
    """part 0 — «Каждая покупка радует»: Макс держит коробку, над ней сердечки; part 1 — «до открытия коробки»: клапаны
    раскрываются, внутри пусто от радости — сердечки лопаются, улыбка гаснет."""
    bx, by = 640, 1020
    lid = clamp((t - S(F("открытия")) + 0.05) / 0.35) if part else 0.0
    burst = clamp((t - S(F("коробки"))) / 0.3) if part else 0.0
    o = []
    for k in range(5):
        st = t0 + 0.1 + 0.16 * k
        if t < st:
            continue
        u = ((t - st) % 1.4) / 1.4
        hx, hy = bx - 140 + 70 * k + 30 * math.sin(u * 6 + k), by - 200 - 420 * ease_out(u)
        if burst > 0:
            o.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="{30 + 50 * burst:.0f}" fill="none" stroke="#ff6fa8" stroke-width="6" opacity="{(1 - burst) * 0.8:.2f}"/>')
        else:
            o.append(sr.heart(hx, hy, 34 + 8 * math.sin(u * 9), [RED, "#ff6fa8", ORANGE][k % 3], clamp(1.5 * (1 - u))))
    sh = 8 * math.sin(t * 30) * bump(t, S(F("открытия")), 0.4)
    o.append(box(bx + sh, by, 1.15, t, None, lid, -3 + 2 * math.sin(t * 3), "box_hug"))
    if lid > 0.6:
        o.append(f'<ellipse cx="{bx}" cy="{by - 130}" rx="150" ry="26" fill="#3a2a1a" opacity=".8"/>')
    mood = "smirk" if part == 0 else ("curious" if t < S(F("коробки")) else "tired")
    return stage(t, t0, t1, "flat", mood, front="".join(o), look=(0.7, 0.6), z=[(0.92, 1.04), (1.0, 1.1)][part], dx=[0.5, -0.4][part],
                 pose="hands", hands=[(150, 360), (300, 380)], punches=[(S(F("радует")), 0.05)] if part == 0 else [(S(F("открытия")), 0.05), (S(F("коробки")), 0.06)],
                 x=335, col="#ffb0c8" if part == 0 else "#cfe0ff")


def ask_face(t, t0, t1):
    """«Кофемашина?»: крупно Макс с хитрым прищуром, кофемашина светится сзади."""
    back = rays(690, 900, t, GOLD, 0.14, 12, 800) + coffee_machine(690, 920 + 8 * math.sin(t * 5), 1.05, t, 0.0, False)
    return face(t, t0, t1, "curious", (0.7, 0.3), "#ffe2b0", 0.18, spk="k", z=(1.02, 1.12), punches=[(S(F("Кофемашина", 2)), 0.06)],
                place="kitchen", extra_back=back, s=2.0, cx=400, cy=680, dx=0.6)


def counter(y=1130):
    return f'<rect x="-300" y="{y}" width="1700" height="40" rx="10" fill="#6b4a36"/><rect x="-300" y="{y + 40}" width="1700" height="400" fill="#3a2a22"/>'


def loop_shot(t, t0, t1, part=0):
    """«Её я всё-таки купил. Через сутки.»: кухня, кофемашина на столе, чашка дымится, Макс доволен — петля к хуку."""
    on = clamp((t - S(F("купил")) + 0.1) / 0.4)
    front = counter() + coffee_machine(790, 1010 - 14 * abs(math.sin(t * 9)) * on, 1.15, t, 0.3 + 0.7 * on) + sr.speed_lines(t, 560, 1080, 380, 900, 6, "#ffd890", 0.3, 9)
    front += "".join(sr.star(790 + 190 * math.cos(t * 2 + k * 1.57), 900 + 150 * math.sin(t * 2 + k * 1.57), 14 + 10 * abs(math.sin(t * 6 + k)), GOLD)
                     for k in range(4)) if on > 0 else ""
    st = clamp(pop(t, S(F("купил")), 0.22))
    if st > 0:
        sc = 1.3 - 0.35 * ease_out(st) + 0.03 * math.sin(t * 8)
        front += (f'<g data-ck="label" data-n="stamp" opacity="{st:.2f}" transform="translate(680 560) rotate({-10 + 3 * math.sin(t * 5):.1f}) scale({sc:.3f})">'
                  f'<rect x="-190" y="-72" width="380" height="144" rx="18" fill="{PAPER}" stroke="{GREEN}" stroke-width="10"/>'
                  + txt(0, 30, "КУПИЛ", 90, GREEN, 900) + '</g>')
    for k in range(6):                                  # пар от машины клубится вверх
        ph = (t * 0.9 + k / 6) % 1
        front += (f'<circle cx="{790 + 40 * math.sin(t * 3 + k) - 20:.0f}" cy="{860 - 320 * ph:.0f}" r="{24 + 40 * ph:.0f}" fill="#e8edf3" '
                  f'opacity="{0.35 * on * (1 - ph):.2f}"/>')
    front += f'<circle cx="790" cy="900" r="{240 + 30 * bump(t, S(F("купил")), 0.5):.0f}" fill="url(#rglow)" opacity="{0.3 * on:.2f}"/>'
    return stage(t, t0, t1, "kitchen", "smirk", front=front, look=(0.9, 0.3), z=[(0.92, 1.04), (1.12, 1.0)][part], dx=[0.8, -0.8][part], pose="hands",
                 hands=[(-130 + 30 * abs(math.sin(t * 7)), 420), (230, 300 - 60 * abs(math.sin(t * 6)))], punches=[(S(F("всё-таки")), 0.05), (S(F("купил")), 0.06)], x=320)


def cup_face(t, t0, t1):
    """«Через сутки.»: крупно довольный Макс с чашкой у лица, пар клубится, золотые лучи сзади; петля-якорь сверху."""
    back = rays(660, 820, t, GOLD, 0.16, 12, 900)
    cx, cy = 590 + 20 * math.sin(t * 3), 1010 - 30 * ease_out(clamp((t - t0) / 0.4)) + 12 * math.sin(t * 5)
    cup = (f'<g transform="translate({cx:.0f} {cy:.0f}) rotate({-6 + 5 * math.sin(t * 2.5):.1f}) scale(1.5)">'
           '<path d="M-50,-40 L50,-40 L42,40 L-42,40 Z" fill="#f4efe2" stroke="#101830" stroke-width="6"/>'
           '<path d="M50,-26 q30,8 0,36" stroke="#f4efe2" stroke-width="9" fill="none"/>')
    for k in range(4):
        ph = (t * 1.1 + k * 0.25) % 1
        cup += (f'<path d="M{-24 + 16 * k + 14 * math.sin(t * 4 + k):.0f},{-50 - 170 * ph:.0f} q18,-24 0,-48 q-18,-24 0,-48" stroke="#e8edf3" '
                f'stroke-width="9" fill="none" stroke-linecap="round" opacity="{0.85 * (1 - ph):.2f}"/>')
    cup += '</g>'
    return face(t, t0, t1, "smirk", (0.6, 0.5), "#ffe2b0", 0.18, spk="k", z=(1.0, 1.16), punches=[(S(F("сутки", 4)), 0.07), (T_END, 0.06)],
                place="kitchen", extra_back=back, extra=cup, s=2.0, cx=400, cy=680, dx=0.5)


def final_anchor(t):
    """Петля: «КОФЕМАШИНА / ЧЕРЕЗ СУТКИ» — как якорь хука сверху."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = []
    for k, (s_, c) in enumerate([("КОФЕМАШИНА", "#ffffff"), ("ЧЕРЕЗ СУТКИ", GREEN)]):
        row = f'<text x="540" y="{150 + 112 * k}" font-family="Onest" font-weight="900" font-size="100" text-anchor="middle" {sr.ST}><tspan fill="{c}">{s_}</tspan></text>'
        wd = nf_draw.font(100).getlength(s_) - 4 * len(s_) + 14
        if wd > 900:
            row = f'<g transform="translate(540 0) scale({900 / wd:.4f} 1) translate(-540 0)">{row}</g>'
        rows.append(row)
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("а")), p_hook),
        (C(F("а")), C(F("денег")), _side(lambda x, y, w, h, t, a: scr_bank(x, y, w, h, t, a, 1), "curious", (0.92, 1.04), 0.4,
                                          [(S(F("понедельник")), 0.06)], col="#ffb0a0", hands=lambda t: tap(t, 0.8, 11))),
        (C(F("денег")), C(L(2)), empty_face),
        (C(L(2)), C(F("Кофемашина")), lambda t, a, b: drops(t, a, b, 0)),
        (C(F("Кофемашина")), C(F("Курс")), lambda t, a, b: drops(t, a, b, 1)),
        (C(F("Курс")), C(F("Всё")), lambda t, a, b: drops(t, a, b, 2)),
        (C(F("Всё")), C(L(3)), pile),
        (C(L(3)), C(F("ровно")), lambda t, a, b: hug_box(t, a, b, 0)),
        (C(F("ровно")), C(L(4)), lambda t, a, b: hug_box(t, a, b, 1)),
        (C(L(4)), C(F("лежит")), _side(scr_cart, "smirk", (0.92, 1.04), 0.4, [(S(F("хочу")), 0.05)], col="#ffe2b0", hands=lambda t: tap(t, 1.0, 12),
                                       hx=325)),
        (C(F("лежит")), C(L(5)), _side(scr_timer, "focused", (1.04, 0.94), -0.4, [(S(F("корзине")), 0.05), (S(F("сутки")), 0.07)], col="#a0ffc8", hx=325)),
        (C(L(5)), C(L(6)), _side(scr_after, "smirk", (0.92, 1.06), 0.5, [(S(F("половина")), 0.06), (S(F("нужна")), 0.06)], col="#a0ffc8",
                                 hands=lambda t: tap(t, 0.7, 9), hx=325)),
        (C(L(6)), C(L(7)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="flat", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("попробовать")), S(F("покупкой"))), busy_xy=(900, 1040))),
        (C(L(7)), C(F("Её")), ask_face),
        (C(F("Её")), C(F("купил")), loop_shot),
        (C(F("купил")), C(F("Через", 2)), lambda t, a, b: loop_shot(t, a, b, 1)),
        (C(F("Через", 2)), DURATION, cup_face),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Зарплата"): GREEN, F("пятницу"): GREEN, F("понедельник"): RED, F("нет"): RED, F("нужно"): GREEN, F("радует"): GOLD,
        F("открытия"): ORANGE, F("корзине"): GOLD, F("сутки"): GREEN, F("половина"): ORANGE, F("КОТ"): ORANGE, F("купил"): GOLD,
        F("сутки", 4): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("ЗАРПЛАТА ПРИШЛА", "#ffffff")], [("ДЕНЕГ НЕТ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=120, dy=132, fit=900) + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def frame(t):
    sr.MESS[0] = 0.0
    return _frame(t)


WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("level_up", 0.12, "уведомление «+ Зарплата»"), ("typing", 0.45, "купюры фонтаном"),
         ("fast_glitch", HOOK_HIT, "«пятницу» — удар камерой"), ("riser", S(F("нет")) + 0.05, "пик на «нет»"),
         ("keyboard_soft", S(F("понедельник")), "ПТ → ПН"), ("typing", c[0] + 0.3, "деньги утекают"),
         ("oof", S(F("нет")) + 0.08, "пустой кошелёк"), ("keyboard_soft", S(F("нет")) + 0.5, "моль вылетает"),
         ("shock", S(F("Наушники")) + 0.1, "коробка с наушниками"), ("oof", S(F("Кофемашина")) + 0.1, "коробка с кофемашиной"),
         ("fast_glitch", S(F("Курс")) + 0.1, "коробка с курсом"), ("level_up", S(F("нужно")) + 0.02, "штамп «НУЖНО»"),
         ("keyboard_soft", S(F("Каждая")) + 0.1, "сердечки"), ("level_up", S(F("радует")) + 0.05, "радует"),
         ("keyboard_soft", S(F("открытия")), "клапаны"), ("oof", S(F("коробки")) + 0.05, "сердечки лопаются"),
         ("typing", c[8] + 0.12, "вещи в корзину"), ("keyboard_soft", S(F("хочу")), "«хочу»"),
         ("typing", S(F("сутки")) - 0.1, "таймер 24:00 пошёл"), ("fast_glitch", S(F("сутки")) + 0.05, "«сутки»"),
         ("typing", c[10] + 0.1, "таймер бежит"), ("shock", S(F("половина")) + 0.05, "половина тускнеет"),
         ("level_up", S(F("нужна")) + 0.05, "кофемашина остаётся"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("попробовать")), "сердечки"), ("level_up", S(F("покупкой")), "кот прыгает"),
         ("keyboard_soft", S(F("Кофемашина", 2)) + 0.05, "«Кофемашина?»"), ("level_up", S(F("купил")) + 0.05, "кофемашина включилась"),
         ("keyboard_soft", S(F("Через", 2)) + 0.05, "чашка с паром у лица"),
         ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
