"""Рилс 150 «Хобби на три недели» — Макс от первого лица (формат «Никиты», как 145–148). Реплики — episode.py;
общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «ГИТАРА, БЕГ, ЯПОНСКИЙ / ВСЁ В ШКАФУ» с кадра 0; Макс открывает шкаф, на каждое слово оттуда вылетает своё:
гитара, кроссовки, учебник; влёт hook_cam, удар на «японский». Дальше: дверца шкафа захлопывается, «3 недели»; Макс горит
→ гаснет; сообщение друга «ну ты опять»; шкаф открыт — от каждого хобби что-то светится; три аккорда; кроссовки у двери и
субботы с галочками; костёр — ярко и коротко; «топливо», «провал» перечёркнут; Макс берёт одну вещь; пробежка в субботу;
«КОТ»; Макс кланяется шкафу «аригато» — якорь-петля «ГИТАРА, БЕГ, ЯПОНСКИЙ / ЧТО-ТО ОСТАЛОСЬ».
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
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 3.0, 0.5, 0.1
sr.CLOCK[0] = False
sr.MESS[0] = 0.0
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("японский")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"
WOOD, WOOD_D = "#8a5a32", "#5a3a22"


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk="k", head_drop=0.0, rot=0.0, col="#ffd890", walk=0.0):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, head_drop=head_drop, walk=walk)
    if rot:
        hero = f'<g transform="rotate({rot:.2f} {x} {cy + 500 * s:.0f})">{hero}</g>'
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return sr.cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def _side(scr, mood, z, dx, punches, col="#ffd890", glow=0.8, hands=None, place="flat", hx=None):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk="k", col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx)


# ---------------------------------------------------------------- предметы
def guitar(x, y, s, rot=0.0, glow=0.0):
    o = [f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})">']
    if glow:
        o.append(f'<circle r="230" fill="url(#oglow)" opacity="{glow:.2f}"/>')
    o.append('<rect x="-16" y="-300" width="32" height="250" rx="8" fill="#5a3a22"/><rect x="-26" y="-340" width="52" height="60" rx="10" fill="#3a2414"/>'
             f'<path d="M0,-70 C70,-70 80,-10 60,20 C110,50 110,150 0,160 C-110,150 -110,50 -60,20 C-80,-10 -70,-70 0,-70 Z" fill="{ORANGE}" stroke="#7a3a10" stroke-width="7"/>'
             '<circle cx="0" cy="40" r="28" fill="#3a2414"/>'
             + "".join(f'<line x1="{-9 + 6 * k}" y1="-330" x2="{-9 + 6 * k}" y2="120" stroke="#e8edf3" stroke-width="2"/>' for k in range(4))
             + '</g>')
    return "".join(o)


def sneaker(x, y, s, rot=0.0, col="#3d5fe0"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})">'
            f'<path d="M-110,20 L-100,-50 Q-60,-70 -20,-40 L60,-10 Q110,0 115,30 L115,50 L-110,50 Z" fill="{col}" stroke="#101830" stroke-width="7" stroke-linejoin="round"/>'
            '<rect x="-115" y="40" width="235" height="22" rx="10" fill="#e8edf3" stroke="#101830" stroke-width="6"/>'
            '<path d="M-40,-40 l20,22 M-20,-34 l20,22 M0,-28 l20,22" stroke="#e8edf3" stroke-width="6"/></g>')


def textbook(x, y, s, rot=0.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.3f})">'
            '<rect x="-110" y="-140" width="220" height="280" rx="12" fill="#d64545" stroke="#101830" stroke-width="7"/>'
            '<rect x="-110" y="-140" width="26" height="280" fill="#a83030"/><circle cx="14" cy="-30" r="52" fill="#ffffff"/>'
            '<circle cx="14" cy="-30" r="30" fill="#d64545"/>' + txt(14, 90, "Японский", 34, "#ffffff", 900) + '</g>')


def wardrobe(x, y, door, inner="", glow=0.0):
    """Шкаф: ширина 420, низ на y; door 0 — закрыт, 1 — открыт (створки к нам); inner — содержимое внутри."""
    w, h = 420, 700
    x0, y0 = x - w / 2, y - h
    o = [f'<rect x="{x0 - 14:.0f}" y="{y0 - 14:.0f}" width="{w + 28}" height="{h + 28}" rx="14" fill="{WOOD_D}"/>',
         f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{w}" height="{h}" fill="#1c1410"/>']
    if glow:
        o.append(f'<ellipse cx="{x:.0f}" cy="{y0 + h / 2:.0f}" rx="{w * 0.7:.0f}" ry="{h * 0.6:.0f}" fill="url(#oglow)" opacity="{glow:.2f}"/>')
    o.append(f'<rect x="{x0}" y="{y0 + h * 0.36:.0f}" width="{w}" height="12" fill="{WOOD_D}"/>')
    o.append(inner)
    dw = (w / 2) * (1 - 0.82 * door)
    for dx0 in (x0, x0 + w - dw):
        o.append(f'<rect x="{dx0:.0f}" y="{y0:.0f}" width="{dw:.0f}" height="{h}" fill="{WOOD}" stroke="{WOOD_D}" stroke-width="6"/>'
                 f'<circle cx="{dx0 + (dw - 24 if dx0 == x0 else 24):.0f}" cy="{y0 + h / 2:.0f}" r="10" fill="{GOLD}"/>')
    return "".join(o)


def fire(x, y, s, t, k=1.0):
    """Костёр: k — сила пламени 0…1.4."""
    w = 1 + 0.12 * math.sin(t * 17)
    o = [f'<g transform="translate({x:.0f} {y:.0f})">', '<rect x="-150" y="-10" width="300" height="40" rx="18" fill="#6b4a36" transform="rotate(8)"/>',
         '<rect x="-150" y="-10" width="300" height="40" rx="18" fill="#5a3a22" transform="rotate(-8)"/>']
    if k > 0.02:
        o.append(f'<circle cy="-120" r="{260 * k * s:.0f}" fill="url(#oglow)"/>'
                 f'<g transform="scale({s * k * w:.3f} {s * k:.3f})"><path d="M0,-260 C90,-140 120,-60 80,0 L-80,0 C-120,-60 -90,-140 0,-260 Z" fill="#ff6a1f"/>'
                 '<path d="M0,-150 C40,-80 50,-40 30,0 L-30,0 C-50,-40 -40,-80 0,-150 Z" fill="#ffd24a"/></g>')
    o.append('</g>')
    return "".join(o)


def smoke(x, y, t, a=1.0):
    return "".join(f'<circle cx="{x + 30 * math.sin(t * 3 + k):.0f}" cy="{y - 90 * k - 60 * ((t * 1.2 + k / 3) % 1):.0f}" r="{36 + 14 * k}" fill="#9aa6b8" '
                   f'opacity="{a * (0.5 - 0.12 * k):.2f}"/>' for k in range(3))


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: Макс распахивает шкаф, на «Гитара / бег / японский» вылетает гитара, кроссовки, учебник."""
    s, cy = 1.62, 676
    door = ease_out(clamp(t / 0.25))
    o = [defs(), sr.place_bg(t, "flat"), dust(t, 20, 1), wardrobe(800, 1300, door, glow=0.5)]
    items = [(S(F("Гитара")) - 0.15, lambda x, y, r: guitar(x, y, 0.75, r - 25)), (S(F("бег")) - 0.12, lambda x, y, r: sneaker(x, y, 1.0, r)),
             (S(F("японский")) - 0.12, lambda x, y, r: textbook(x, y, 0.85, r))]
    for k, (st, fn) in enumerate(items):
        u = clamp((t - st) / 0.5)
        if u <= 0:
            continue
        e = ease_out(u)
        tx, ty = [(690, 760), (900, 1170), (860, 860)][k]
        x, y = 800 + (tx - 800) * e, 1000 + (ty - 1000) * e - 260 * math.sin(math.pi * u)
        o.append(fn(x, y, 360 * (1 - e) * (1 if k % 2 else -1) + 8 * math.sin(t * 7 + k)))
    o.append(maks(290, cy, s, t, "wide" if t > S(F("Гитара")) else "smirk", "hands", look=(0.9, 0.3), seed=2.0, shade=0.4,
                  hands=[(-130, 420), (240 - 40 * door, 330 - 60 * abs(math.sin(t * 8)))]))
    o.append(sr.speed_lines(t, 560, 1080, 500, 1200, 7, "#ffd890", 0.3, 3))
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def slam_shot(t, t0, t1):
    """«и всё через три недели в шкафу!»: всё летит обратно в шкаф, дверцы хлопают, табличка «3 недели»."""
    ts = S(F("шкафу")) - 0.15
    door = 1 - ease_io(clamp((t - ts) / 0.22))
    inner = guitar(720, -40 + 1300 - 380, 0.55, -10) + sneaker(880, 1240, 0.8) + textbook(880, 1080, 0.6, 12)
    a = clamp(pop(t, S(F("три")) - 0.05, 0.25))
    sx = 10 * math.sin(t * 50) * bump(t, ts + 0.22, 0.4)
    tag = (f'<g opacity="{a:.2f}" transform="translate(780 {820 - 40 * (1 - ease_out(a)):.0f}) rotate(-4)"><rect data-ck="panel" data-n="weeks" x="-180" y="-70" '
           f'width="360" height="140" rx="24" fill="{PAPER}" stroke="#101830" stroke-width="7"/>' + txt(0, 26, "3 недели", 68, RED, 900) + '</g>')
    front = f'<g transform="translate({sx:.1f} 0)">' + wardrobe(800, 1300, door, inner) + '</g>' + tag
    return stage(t, t0, t1, "flat", "sad" if t > ts else "curious", front=front, look=(0.9, 0.3), z=(1.04, 0.94), dx=-0.4,
                 punches=[(S(F("недели")), 0.05), (ts + 0.22, 0.07)], pose="hands", hands=[(-130, 420), (230, 330)])


def burn_face(t, t0, t1, out):
    """«Каждый раз с головой» — Макс горит, языки пламени вокруг головы; out — «потом стыдно»: пламя гаснет, дым."""
    if not out:
        k = 0.6 + 0.5 * bump(t, S(F("головой")), 0.5) + 0.1 * math.sin(t * 9)
        back = "".join(fire(540 + 330 * math.cos(a), 760 + 160 * math.sin(a), 0.8, t + a, k) for a in (-2.4, -0.7))
        back += rays(540, 520, t, ORANGE, 0.14, 14, 1000)
        return face(t, t0, t1, "wide", (0.0, -0.3), "#ffb070", 0.2, spk="k", z=(1.02, 1.12), punches=[(S(F("головой")), 0.07)], place="flat",
                    extra_back=back, s=2.0, cy=680, dx=0.6)
    u = clamp((t - t0) / 0.5)
    back = "".join(fire(540 + 330 * math.cos(a), 760 + 160 * math.sin(a), 0.8, t + a, 0.9 * (1 - u)) + smoke(540 + 300 * math.cos(a), 700, t, u)
                   for a in (-2.4, -0.7))
    return face(t, t0, t1, "sad", (-0.3, 0.5), "#cfe0ff", 0.12, spk="k", z=(1.12, 1.02), punches=[(S(F("стыдно")), 0.06)], place="flat",
                extra_back=back, s=2.0, cx=600, cy=680, dx=-0.6, head_drop=0.15 * u)


def scr_friend(x, y, w, h, t, t0):
    o = [head(x, y, w, "Друг"), mk.mini_face(x + w - 90, y + 75, 46, t, 3.0, False)]
    b1 = ""
    b2, _ = mk.chat_bubble(x + 30, y + 300, w - 80, t, S(F("ну")) - 0.05, "ну ты опять", False, "#2f3446", 60)
    for k in range(3):                                  # «печатает…» до сообщения
        if t < S(F("ну")) - 0.05:
            b1 += f'<circle cx="{x + 90 + 40 * k}" cy="{y + 350 - 14 * abs(math.sin(t * 8 + k)):.0f}" r="14" fill="#9aa0b6"/>'
    roll = clamp(pop(t, S(F("опять")), 0.3))
    eyes = (f'<g opacity="{roll:.2f}" transform="translate({x + w / 2:.0f} {y + 780})"><circle cx="-60" r="50" fill="#fff"/><circle cx="60" r="50" fill="#fff"/>'
            f'<circle cx="{-60 + 14 * math.sin(t * 6):.0f}" cy="-26" r="20" fill="#101830"/><circle cx="{60 + 14 * math.sin(t * 6):.0f}" cy="-26" r="20" fill="#101830"/></g>')
    return "".join(o) + b1 + b2 + eyes


def open_shot(t, t0, t1):
    """«от каждого хобби что-то осталось»: шкаф распахнут, вещи внутри по очереди загораются."""
    door = ease_out(clamp((t - t0 - 0.1) / 0.35))
    gl = [clamp(pop(t, S(F("каждого")) + 0.18 * k, 0.3)) for k in range(3)]
    inner = ((f'<circle cx="720" cy="900" r="150" fill="url(#oglow)" opacity="{gl[0]:.2f}"/>' + guitar(720, 1000 - 30, 0.55, -10))
             + (f'<circle cx="880" cy="1220" r="120" fill="url(#gglow)" opacity="{gl[1]:.2f}"/>' + sneaker(880, 1240, 0.8))
             + (f'<circle cx="880" cy="1060" r="120" fill="url(#oglow)" opacity="{gl[2]:.2f}"/>' + textbook(880, 1080, 0.6, 12)))
    stars = "".join(sr.star(800 + 260 * math.cos(k * 1.4 + t * 1.5), 1000 + 300 * math.sin(k * 1.4 + t * 1.5), 18 + 12 * abs(math.sin(t * 6 + k)) * max(gl), GOLD)
                    for k in range(5) if max(gl) > 0)
    return stage(t, t0, t1, "flat", "curious" if t < S(F("осталось")) else "smirk", front=wardrobe(800, 1300, door, inner, 0.3 + 0.4 * max(gl)) + stars,
                 look=(0.9, 0.3), z=(0.92, 1.06), dx=0.5, punches=[(S(F("заметил")), 0.05), (S(F("осталось")), 0.06)], pose="hands",
                 hands=[(-130, 420), (230, 300)])


def chord(x, y, s, name, dots, a=1.0):
    o = [f'<g opacity="{a:.2f}" transform="translate({x:.0f} {y:.0f}) scale({s:.3f})"><rect data-ck="panel" data-n="chord_{name}" x="-90" y="-150" width="180" height="270" rx="16" '
         f'fill="{PAPER}" stroke="#101830" stroke-width="6"/>' + txt(0, -100, name, 52, INK, 900)]
    for k in range(4):
        o.append(f'<line x1="-60" y1="{-60 + 40 * k}" x2="60" y2="{-60 + 40 * k}" stroke="#9aa6b8" stroke-width="4"/>')
    for k in range(4):
        o.append(f'<line x1="{-60 + 40 * k}" y1="-60" x2="{-60 + 40 * k}" y2="60" stroke="#9aa6b8" stroke-width="4"/>')
    for cx, cy in dots:
        o.append(f'<circle cx="{-60 + 40 * cx}" cy="{-40 + 40 * cy}" r="15" fill="{ORANGE}"/>')
    o.append('</g>')
    return "".join(o)


def chords_shot(t, t0, t1):
    """«Три аккорда»: Макс с гитарой, три карточки аккордов выскакивают по очереди."""
    st = [S(F("Три")) - 0.05 + 0.16 * k for k in range(3)]
    cards = "".join(chord(780, 470 + 300 * k, 0.95 + 0.08 * bump(t, st[k] + 0.1, 0.35), n, d, clamp(pop(t, st[k], 0.2)))
                    for k, (n, d) in enumerate([("Am", [(1, 1), (2, 1), (1, 0)]), ("C", [(1, 1), (2, 1), (0, 0)]), ("G", [(0, 2), (3, 2), (1, 1)])]))
    strum = 30 * abs(math.sin(t * 11))
    gt = guitar(420, 1000, 0.8, -55)
    return stage(t, t0, t1, "flat", "smirk", front=gt + cards, x=280, look=(0.9, 0.1), z=(1.04, 0.94), dx=-0.5,
                 punches=[(S(F("аккорда")), 0.06)], pose="hands", hands=[(-60, 380), (100 + strum, 470)])


def scr_saturdays(x, y, w, h, t, t0):
    """«Привычка бегать по субботам»: четыре субботы, в каждой зелёная галочка и кроссовок."""
    o = [head(x, y, w, "Субботы")]
    for k in range(4):
        ry = y + 200 + k * 200
        a = clamp(pop(t, S(F("бегать")) + 0.14 * k, 0.25))
        o.append(f'<rect x="{x + 24}" y="{ry}" width="{w - 48}" height="170" rx="28" fill="#222a40"/>' + txt(x + 60, ry + 108, "СБ", 60, "#9aa0b6", 900, "start"))
        if a > 0:
            o.append(f'<g opacity="{a:.2f}">' + sneaker(x + w / 2 + 10, ry + 90, 0.55 * (0.7 + 0.3 * ease_out(a)), 6 * math.sin(t * 6 + k), GREEN)
                     + sr.check_mark(x + w - 90, ry + 85, 50, a) + '</g>')
    return "".join(o)


def campfire(t, t0, t1, part):
    """part 0 — «горит ярко и коротко»: костёр вспыхивает и быстро садится; part 1 — «топливо, а не провал»."""
    if part == 0:
        u = clamp((t - S(F("ярко"))) / 0.35)
        d = clamp((t - S(F("коротко"))) / 0.5)
        k = 0.35 + 1.0 * ease_out(u) - 1.05 * ease_io(d)
        front = fire(800, 1180, 1.25, t, max(0.05, k)) + (smoke(800, 900, t, d) if d > 0 else "")
        return stage(t, t0, t1, "flat", "wide" if d < 0.5 else "sad", front=front, look=(0.9, 0.5), z=(0.92, 1.06), dx=0.5,
                     punches=[(S(F("ярко")), 0.07), (S(F("коротко")), 0.05)], pose="hands", hands=[(-130, 420), (220, 340)],
                     col="#ffb070")
    a = clamp(pop(t, S(F("топливо")), 0.25))
    b = clamp(pop(t, S(F("провал")), 0.25))
    logs = "".join(f'<g transform="translate({800 + 20 * k} {1000 - 60 * k - 140 * (1 - ease_out(clamp((t - S(F("топливо")) - 0.1 * k) / 0.35)))})">'
                   f'<rect x="-120" y="-24" width="240" height="48" rx="22" fill="{WOOD}" transform="rotate({12 - 24 * (k % 2)})"/></g>'
                   for k in range(3) if t > S(F("топливо")) + 0.1 * k)
    cards = (f'<g opacity="{a:.2f}"><rect data-ck="panel" data-n="fuel" x="590" y="380" width="360" height="130" rx="24" fill="#183a30" stroke="{GREEN}" stroke-width="7"/>'
             + txt(770, 468, "топливо", 64, GREEN, 900) + '</g>'
             + f'<g opacity="{b:.2f}"><rect data-ck="panel" data-n="fail" x="640" y="560" width="320" height="110" rx="22" fill="#2a1d28" stroke="#7a8096" stroke-width="6"/>'
             + txt(800, 635, "провал", 56, "#7a8096", 900) + '</g>' + (sr.cross_mark(800, 615, 90, b) if b > 0 else ""))
    front = fire(800, 1180, 1.0, t, 0.7 + 0.1 * math.sin(t * 5)) + logs + cards
    return stage(t, t0, t1, "flat", "smirk", front=front, look=(0.9, 0.0), z=(1.04, 0.94), dx=-0.5, punches=[(S(F("топливо")), 0.06), (S(F("провал")), 0.06)],
                 col="#ffb070")


def pick_shot(t, t0, t1):
    """«беру из хобби одну вещь»: шкаф открыт, Макс достаёт кроссовки, остальное гаснет."""
    u = ease_io(clamp((t - S(F("одну"))) / 0.5))
    inner = guitar(720, 970, 0.55, -10) + textbook(880, 1080, 0.6, 12)
    sx, sy = 880 + (560 - 880) * u, 1240 + (760 - 1240) * u
    front = (wardrobe(800, 1300, 1.0, inner, 0.15) + f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{130 + 30 * u:.0f}" fill="url(#gglow)"/>'
             + sneaker(sx, sy, 0.8 + 0.3 * u, 10 * math.sin(t * 5)))
    return stage(t, t0, t1, "flat", "focused" if u < 0.5 else "smirk", front=front, look=(0.9, 0.4 - 0.5 * u), z=(0.92, 1.04), dx=0.4,
                 punches=[(S(F("одну")), 0.06), (S(F("вещь")), 0.05)], pose="hands", hands=[(-130, 420), (300 - 60 * u, 330 - 160 * u)])


def run_shot(t, t0, t1):
    """«и оставляю её себе»: суббота, Макс бежит по утренней улице в тех самых кроссовках, «СБ» с галочкой."""
    a = clamp(pop(t, S(F("себе")), 0.25))
    tag = (f'<g opacity="{a:.2f}"><rect data-ck="panel" data-n="sat" x="660" y="420" width="300" height="130" rx="24" fill="#183a30" stroke="{GREEN}" stroke-width="7"/>'
           + txt(770, 508, "СБ", 70, GREEN, 900) + '</g>' + (sr.check_mark(900, 485, 40, a) if a > 0 else ""))
    hero = maks(380, 600 + 8 * abs(math.sin(t * 9)), 1.38, t, "smirk", "walk", look=(0.6, 0.0), seed=t0, light=("#ffe2b0", 0.1), shade=0.45,
                talk=sr.talk(t, "k"), walk=t * 2.6)
    o = [defs(), sr.place_bg(t, "street"), dust(t, 14, 4, "#fff4d8", 0.5), sr.speed_lines(t, -100, 300, 500, 1200, 6, "#ffffff", 0.35, 2), hero, tag]
    return sr.cam("".join(o), t, t0, t1, 1.04, 0.94, fx=540, fy=700, dx=-0.15, punches=[(S(F("оставляю")), 0.05), (S(F("себе")), 0.06)], zmin=sr.SIDE_ZMIN)


def bow_shot(t, t0, t1):
    """«Японский? Я помню «аригато»»: Макс кланяется шкафу, учебник выглядывает из створки, «аригато» облачком."""
    bow = bump(t, S(F("аригато")) + 0.15, 0.9)
    inner = textbook(800, 1080, 0.7, 10 * math.sin(t * 4))
    a = clamp(pop(t, S(F("аригато")), 0.25))
    cloud = (f'<g opacity="{a:.2f}" transform="translate(560 {430 - 20 * ease_out(a):.0f})"><rect data-ck="panel" data-n="arigato" x="-210" y="-70" width="420" height="130" rx="60" '
             f'fill="{PAPER}" stroke="#101830" stroke-width="6"/>' + txt(0, 22, "аригато", 64, INK, 900) + '</g>')
    return stage(t, t0, t1, "flat", "curious" if t < S(F("Я")) else "smirk", front=wardrobe(820, 1300, 0.55, inner, 0.3) + cloud, x=345, look=(0.9, 0.5 * bow),
                 head_drop=0.5 * bow, rot=14 * bow, z=(0.94, 1.04), dx=0.2, punches=[(S(F("Японский")), 0.05), (S(F("аригато")), 0.06)],
                 pose="hands", hands=[(-90, 430), (90, 430)])


def final_anchor(t):
    """Петля: «ГИТАРА, БЕГ, ЯПОНСКИЙ / ЧТО-ТО ОСТАЛОСЬ»."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = []
    for k, (s_, c) in enumerate([("ГИТАРА, БЕГ, ЯПОНСКИЙ", "#ffffff"), ("ЧТО-ТО ОСТАЛОСЬ", GREEN)]):
        row = f'<text x="540" y="{150 + 112 * k}" font-family="Onest" font-weight="900" font-size="96" text-anchor="middle" {sr.ST}><tspan fill="{c}">{s_}</tspan></text>'
        wd = nf_draw.font(96).getlength(s_) - 4 * len(s_) + 14
        if wd > 900:
            row = f'<g transform="translate(540 0) scale({900 / wd:.4f} 1) translate(-540 0)">{row}</g>'
        rows.append(row)
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 190) scale({sc:.3f}) translate(-540 -190)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("всё")), p_hook),
        (C(F("всё")), C(L(2)), slam_shot),
        (C(L(2)), C(F("Каждый", 2)), lambda t, a, b: burn_face(t, a, b, False)),
        (C(F("Каждый", 2)), C(L(3)), lambda t, a, b: burn_face(t, a, b, True)),
        (C(L(3)), C(L(4)), _side(scr_friend, "sad", (0.92, 1.04), 0.4, [(S(F("опять")), 0.07)], col="#cfe0ff", hx=325,
                                 hands=lambda t: [(-140, 430), (210, 300)])),
        (C(L(4)), C(F("Три")), open_shot),
        (C(F("Три")), C(F("Привычка")), chords_shot),
        (C(F("Привычка")), C(L(5)), _side(scr_saturdays, "smirk", (0.92, 1.04), 0.4, [(S(F("субботам")), 0.06)], col="#a0ffc8", hx=325)),
        (C(L(5)), C(F("интерес")), lambda t, a, b: face(t, a, b, "curious", (0.4, -0.3), "#ffd890", 0.14, spk="k", z=(1.02, 1.12),
                                                        punches=[(S(F("часто")), 0.05), (S(F("бывает")), 0.04)], place="flat", s=2.0, cy=680, dx=0.6,
                                                        extra_back=rays(760, 520, t, ORANGE, 0.08))),
        (C(F("интерес")), C(F("Это")), lambda t, a, b: campfire(t, a, b, 0)),
        (C(F("Это")), C(L(6)), lambda t, a, b: campfire(t, a, b, 1)),
        (C(L(6)), C(F("оставляю")), pick_shot),
        (C(F("оставляю")), C(L(7)), run_shot),
        (C(L(7)), C(L(8)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="flat", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("тебя")), S(F("шкаф"))), busy_xy=(900, 1040))),
        (C(L(8)), DURATION, bow_shot),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Гитара"): ORANGE, F("бег"): GREEN, F("японский"): RED, F("шкафу"): RED, F("три"): RED, F("головой"): ORANGE, F("стыдно"): RED,
        F("опять"): RED, F("каждого"): GOLD, F("осталось"): GREEN, F("аккорда"): ORANGE, F("субботам"): GREEN, F("ярко"): ORANGE,
        F("коротко"): RED, F("топливо"): GREEN, F("провал"): RED, F("одну"): GREEN, F("себе"): GREEN, F("КОТ"): ORANGE, F("аригато"): GOLD}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("ГИТАРА, БЕГ, ЯПОНСКИЙ", "#ffffff")], [("ВСЁ В ШКАФУ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=112, dy=130, fit=920) + final_anchor(t))


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)
WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("fast_glitch", 0.06, "дверцы шкафа распахнулись"),
         ("keyboard_soft", S(F("Гитара")) + 0.1, "гитара вылетела"), ("keyboard_soft", S(F("бег")) + 0.1, "кроссовки"),
         ("shock", HOOK_HIT, "«японский» — удар камерой, учебник"), ("riser", S(F("шкафу")) + 0.05, "пик на «шкафу»"),
         ("level_up", S(F("три")), "«3 недели»"), ("oof", S(F("шкафу")) + 0.1, "дверцы хлопнули"),
         ("typing", c[1] + 0.1, "пламя разгорается"), ("level_up", S(F("головой")), "«с головой»"), ("oof", S(F("стыдно")), "«стыдно»"),
         ("keyboard_soft", S(F("сказал")) - 0.05, "сообщение"), ("fast_glitch", S(F("опять")), "«опять» — закатил глаза"),
         ("keyboard_soft", S(F("заметил")), "шкаф открылся"), ("level_up", S(F("каждого")) + 0.1, "вещи светятся"),
         ("level_up", S(F("осталось")), "«осталось»"), ("keyboard_soft", S(F("Три")), "аккорд"), ("keyboard_soft", S(F("Три")) + 0.32, "аккорд"),
         ("shock", S(F("аккорда")), "третий аккорд"), ("typing", S(F("бегать")), "субботы с галочками"), ("level_up", S(F("субботам")), "«по субботам»"),
         ("keyboard_soft", S(F("часто")), "«часто бывает»"), ("riser", S(F("ярко")) + 0.05, "пик на «ярко»"), ("shock", S(F("ярко")), "костёр вспыхнул"),
         ("oof", S(F("коротко")) + 0.1, "костёр сел"), ("level_up", S(F("топливо")), "«топливо»"), ("fast_glitch", S(F("провал")) + 0.05, "«провал» перечёркнут"),
         ("keyboard_soft", S(F("беру")), "Макс тянется в шкаф"), ("level_up", S(F("вещь")), "кроссовки в руке"),
         ("typing", c[11] + 0.1, "бег"), ("level_up", S(F("себе")), "«СБ» с галочкой"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("keyboard_soft", S(F("тебя")), "сердечки"), ("level_up", S(F("шкаф")), "кот прыгает"), ("keyboard_soft", S(F("Японский", 1)) + 0.05, "учебник"),
         ("level_up", S(F("аригато")) + 0.1, "поклон"), ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
