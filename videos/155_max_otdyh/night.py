"""Рилс 155 «Отдых со стыдом» — Макс от первого лица (формат «Никиты», как 145–148). Реплики — episode.py;
общее — videos/nikita_common/. frame(t) → SVG 1080×1920.

Хук: якорь «ВЫХОДНОЙ / А ВНУТРИ СТЫДНО» с кадра 0; Макс на диване с пультом, над ним растёт красный пузырь «ДОЛЖЕН»;
влёт hook_cam, удар на «диване». Дальше: пузырь кричит «ТЫ ДОЛЖЕН РАБОТАТЬ!»; почта «на минутку», часы крутят час;
понедельник, батарея пустая, хотя суббота и воскресенье на диване; пузырь «ДОЛЖЕН» съедает заряд батареи; календарь
«Суббота: отдых», галочка; пузырь лопается; «КОТ»; суббота на диване — якорь-петля «СУББОТА. ОТДЫХ / ВЫПОЛНЕНО».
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
sr.PH, sr.SIDE_X, sr.SIDE_ZMIN, sr.OFFICE_X = (450, 300, 480, 1040), 305, 0.12, 640
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 2.5, 0.5, 0.1
sr.CLOCK[0] = False
sr.MESS[0] = 0.0
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("диване")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
PAPER = "#f4efe2"
INK = "#24304f"


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=320, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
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


def _side(scr, mood, z, dx, punches, col="#ffd890", glow=0.8, hands=None, place="flat", hx=325):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk="k", col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None, hero_x=hx)


# ---------------------------------------------------------------- предметы
def sofa_back(x=-120, y=1010, w=1320):
    return f'<rect x="{x}" y="{y - 300}" width="{w}" height="340" rx="60" fill="#4a3f6e"/><rect x="{x + 20}" y="{y - 280}" width="{w - 40}" height="40" rx="20" fill="#5a4e82"/>'


def sofa_front(x=-120, y=1010, w=1320):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="420" rx="40" fill="#5a4e82"/><rect x="{x}" y="{y}" width="{w}" height="30" rx="15" fill="#6d61a0"/>'
            f'<rect x="{x - 40}" y="{y - 140}" width="150" height="560" rx="50" fill="#3a3158"/>')


def remote(x, y, s=1.0, rot=0.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})"><rect x="-26" y="-80" width="52" height="160" rx="18" fill="#1c2236" stroke="#0c0e16" stroke-width="5"/>'
            f'<circle cx="0" cy="-50" r="10" fill="{RED}"/><circle cx="-10" cy="-10" r="7" fill="#9aa6b8"/><circle cx="10" cy="-10" r="7" fill="#9aa6b8"/>'
            '<circle cx="-10" cy="16" r="7" fill="#9aa6b8"/><circle cx="10" cy="16" r="7" fill="#9aa6b8"/></g>')


def tv_light(t, k=1.0):
    """Свет телевизора перед диваном: голубые всполохи на всю сцену (Макс смотрит телевизор)."""
    a = k * (0.05 + 0.07 * abs(math.sin(t * 13)) * abs(math.sin(t * 3.7 + 1)))
    return f'<rect x="-1500" y="-1500" width="4080" height="4400" fill="#9cc0ff" opacity="{a:.3f}"/>'


def bubble(x, y, sc, t, text="ДОЛЖЕН", size=84, a=1.0, mouth=0.0, tail=(-150, 200), name="bubble", pulse=1.0):
    """Красный пузырь-голос: облако с хвостиком к голове; mouth 0…1 — открывает пасть (ест заряд)."""
    if a <= 0 or sc <= 0.01:
        return ""
    k = 1 + 0.04 * pulse * math.sin(t * 11)
    o = [f'<g opacity="{a:.2f}" transform="translate({x:.0f} {y:.0f}) scale({sc * k:.3f})">']
    o.append(f'<circle cx="{tail[0] * 0.55:.0f}" cy="{tail[1] * 0.55:.0f}" r="26" fill="{RED}"/><circle cx="{tail[0] * 0.85:.0f}" cy="{tail[1] * 0.85:.0f}" r="16" fill="{RED}"/>')
    o.append(f'<path data-ck="panel" data-n="{name}" d="M-230,10 C-260,-90 -150,-150 -70,-120 C-30,-190 90,-190 120,-120 C210,-150 280,-60 230,20 '
             f'C280,100 170,160 100,120 C50,170 -80,170 -110,120 C-200,150 -280,90 -230,10 Z" fill="{RED}" stroke="#5a0f18" stroke-width="10"/>')
    if mouth > 0:
        m = mouth * (0.5 + 0.5 * abs(math.sin(t * 14)))
        o.append(f'<path d="M-120,40 Q0,{40 + 110 * m:.0f} 120,40 Q0,{40 + 30 * m:.0f} -120,40 Z" fill="#2a060a"/>'
                 + "".join(f'<path d="M{-100 + 40 * j},40 l18,{20 * m + 6:.0f} l18,{-20 * m - 6:.0f} Z" fill="#ffffff"/>' for j in range(6))
                 + txt(0, -10, text, int(size * 0.8), "#ffffff", 900))
    else:
        o.append(txt(0, size * 0.36, text, size, "#ffffff", 900))
    o.append('</g>')
    return "".join(o)


def pop_burst(x, y, t, t0, col=RED, n=10, r=260):
    u = clamp((t - t0) / 0.5)
    if u <= 0 or u >= 1:
        return ""
    o = [f'<circle cx="{x}" cy="{y}" r="{80 + r * ease_out(u):.0f}" fill="none" stroke="{col}" stroke-width="{14 * (1 - u):.1f}" opacity="{1 - u:.2f}"/>']
    for k in range(n):
        ang = k * 2 * math.pi / n
        d = 60 + r * ease_out(u)
        o.append(f'<circle cx="{x + d * math.cos(ang):.0f}" cy="{y + d * math.sin(ang):.0f}" r="{18 * (1 - u) + 4:.0f}" fill="{col}" opacity="{1 - u:.2f}"/>')
    return "".join(o)


def wall_clock(x, y, r, t, turns=0.0, col="#ffffff"):
    """Круглые часы: минутная стрелка делает turns оборотов (час — один оборот), часовая — 1/12 от неё."""
    am = 2 * math.pi * turns - math.pi / 2
    ah = 2 * math.pi * (2 + turns) / 12 - math.pi / 2
    return (f'<circle data-ck="panel" data-n="clock" cx="{x}" cy="{y}" r="{r}" fill="#f4efe2" stroke="#24304f" stroke-width="14"/>'
            + "".join(f'<path d="M{x + r * 0.82 * math.cos(k * math.pi / 6):.0f},{y + r * 0.82 * math.sin(k * math.pi / 6):.0f} L{x + r * 0.92 * math.cos(k * math.pi / 6):.0f},'
                      f'{y + r * 0.92 * math.sin(k * math.pi / 6):.0f}" stroke="#24304f" stroke-width="8"/>' for k in range(12))
            + f'<path d="M{x},{y} L{x + r * 0.5 * math.cos(ah):.0f},{y + r * 0.5 * math.sin(ah):.0f}" stroke="#24304f" stroke-width="16" stroke-linecap="round"/>'
            + f'<path d="M{x},{y} L{x + r * 0.78 * math.cos(am):.0f},{y + r * 0.78 * math.sin(am):.0f}" stroke="{RED}" stroke-width="10" stroke-linecap="round"/>'
            + f'<circle cx="{x}" cy="{y}" r="14" fill="#24304f"/>')


def day_chip(x, y, text, col, sc=1.0, w=180):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({sc:.3f})"><rect x="{-w / 2}" y="-56" width="{w}" height="112" rx="24" fill="{col}" stroke="#101830" '
            f'stroke-width="7"/>' + txt(0, 28, text, 74, "#ffffff", 900) + '</g>')


def mini_sofa(x, y, s):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-70" y="-40" width="140" height="50" rx="16" fill="#5a4e82"/>'
            '<rect x="-80" y="0" width="160" height="40" rx="14" fill="#6d61a0"/><rect x="-90" y="-10" width="26" height="60" rx="10" fill="#3a3158"/>'
            '<rect x="64" y="-10" width="26" height="60" rx="10" fill="#3a3158"/></g>')


# ---------------------------------------------------------------- экраны
def scr_mail(x, y, w, h, t, t0):
    """«Открыл почту «на минутку»»: письма въезжают, сверху бирка «на минутку»."""
    o = [head(x, y, w, "Почта")]
    a = clamp(pop(t, S(F("на", 2)) - 0.05, 0.25))
    o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {y + 250}) rotate({-4 + 2 * math.sin(t * 6):.1f}) scale({0.7 + 0.3 * ease_out(a):.3f})">'
             f'<rect x="-190" y="-55" width="380" height="110" rx="26" fill="#ffe2b0" stroke="{ORANGE}" stroke-width="6"/>' + txt(0, 20, "на минутку", 54, INK, 900) + '</g>')
    for k in range(5):
        ry = y + 360 + k * 128
        b = clamp(pop(t, t0 + 0.1 + 0.12 * k, 0.2))
        o.append(f'<g transform="translate({(1 - ease_out(b)) * 400:.0f} 0)" opacity="{b:.2f}"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="108" rx="24" fill="#222a40"/>'
                 + mk.envelope(x + 90, ry + 54, 0.6, ["#e8edf3", "#ffd24a", "#9cc0ff"][k % 3])
                 + f'<rect x="{x + 150}" y="{ry + 30}" width="{w - 230 - (k * 53) % 100}" height="18" rx="8" fill="#4a4f66"/>'
                   f'<rect x="{x + 150}" y="{ry + 62}" width="{w - 280 - (k * 31) % 80}" height="14" rx="7" fill="#3d4156"/></g>')
    return "".join(o)


def scr_week(x, y, w, h, t, t0):
    """«хотя два дня не работал»: суббота и воскресенье — диван, без ноутбука; понедельник — пустая батарея."""
    o = [head(x, y, w, "Неделя")]
    for k, (d, at) in enumerate([("СБ", S(F("два")) - 0.1), ("ВС", S(F("дня")) - 0.05)]):
        a = clamp(pop(t, at, 0.22))
        cy = y + 300 + 270 * k
        o.append(f'<g opacity="{a:.2f}" transform="translate({(1 - ease_out(a)) * 300:.0f} 0)"><rect x="{x + 24}" y="{cy - 110}" width="{w - 48}" height="220" rx="28" fill="#222a40"/>'
                 + day_chip(x + 130, cy, d, "#3d5fe0", 0.9) + mini_sofa(x + 330, cy + 10, 1.1 + 0.05 * math.sin(t * 6 + k)) + '</g>')
    b = clamp(pop(t, S(F("работал")), 0.25))
    if b > 0:
        o.append(f'<g opacity="{b:.2f}">' + txt(x + w / 2, y + 860, "не работал", 60, GREEN, 900) + '</g>')
    return "".join(o)


def cal_row(x, y, w, t, check=0.0, glow=0.0):
    o = (f'<rect x="{x + 24}" y="{y}" width="{w - 48}" height="230" rx="28" fill="#183a30" stroke="{GREEN}" stroke-width="{6 + 6 * glow:.0f}"/>'
         + txt(x + 60, y + 80, "Суббота", 50, "#ffffff", 900, "start") + txt(x + 60, y + 170, "Отдых", 70, GREEN, 900, "start")
         + f'<rect x="{x + w - 150}" y="{y + 75}" width="80" height="80" rx="18" fill="none" stroke="{GREEN if check else "#9aa6b8"}" stroke-width="8"/>')
    if check > 0:
        o += sr.check_mark(x + w - 110, y + 115, 48, check)
    return o


def scr_cal(x, y, w, h, t, t0, mode=0):
    """Календарь: mode 0 — строка «Суббота: отдых» ложится в неделю; mode 1 — крупно, галочка ставится на «галочкой»."""
    o = [head(x, y, w, "Календарь")]
    if mode == 0:
        for k in range(3):
            o.append(f'<rect x="{x + 24}" y="{y + 190 + 120 * k}" width="{w - 48}" height="96" rx="20" fill="#222a40"/>'
                     f'<rect x="{x + 60}" y="{y + 226 + 120 * k}" width="{w - 220 - 40 * k}" height="22" rx="10" fill="#3d4156"/>')
        a = clamp(pop(t, S(F("календаре")) - 0.1, 0.3))
        o.append(f'<g opacity="{a:.2f}" transform="translate(0 {(1 - ease_out(a)) * -260:.0f})">' + cal_row(x, y + 560, w, t, 0.0, bump(t, S(F("календаре")) + 0.2, 0.5)) + '</g>')
    else:
        sc = 1 + 0.06 * bump(t, S(F("задача")), 0.4)
        o.append(f'<g transform="translate({x + w / 2:.0f} {y + 420}) scale({sc:.3f}) translate({-x - w / 2:.0f} {-y - 420})">'
                 + cal_row(x, y + 300, w, t, clamp(pop(t, S(F("галочкой")), 0.25)), bump(t, S(F("галочкой")), 0.5)) + '</g>')
        b = clamp(pop(t, S(F("задача")), 0.25))
        o.append(f'<g opacity="{b:.2f}">' + txt(x + w / 2, y + 720, "как задача", 62, "#ffffff", 900) + '</g>')
    return "".join(o)


# ---------------------------------------------------------------- планы
def couch(t, t0, t1, mood, bub=None, extra_front="", z=(0.92, 1.04), dx=0.4, punches=(), look=(0.7, -0.4), hands=None, place="flat", x=330, back="", tv=1.0):
    """Макс на диване (спинка сзади, сиденье и подлокотник спереди); bub — пузырь над ним."""
    hands = hands or [(-120, 380), (190 + 20 * math.sin(t * 3), 300)]
    front = sofa_front() + remote(330 + 190 * 1.38 + 10 * math.sin(t * 3), 1020, 1.1, -30 + 6 * math.sin(t * 4)) + tv_light(t, tv) + (bub or "") + extra_front
    return stage(t, t0, t1, place, mood, back=sofa_back() + back, front=front, look=look, z=z, dx=dx, punches=punches, pose="hands", hands=hands, x=x)


def p_hook(t, t0, t1):
    """Кадр 0: выходной, Макс на диване с пультом, над ним растёт красный пузырь «ДОЛЖЕН»."""
    s, cy, x = 1.62, 676, 300 + 14 * math.sin(t * 7)
    g = ease_out(clamp(t / 1.2))
    bub = bubble(740, 560 + 10 * math.sin(t * 7), 0.55 + 0.25 * g + 0.12 * bump(t, HOOK_HIT, 0.5), t, "ДОЛЖЕН", 84, clamp(t / 0.15 + 0.4), tail=(-260, 160))
    sl = math.sin(t * 6)
    o = [defs(), sr.place_bg(t, "flat"), dust(t, 20, 1), sofa_back(-160, 1100, 1400),
         maks(x, cy, s, t, "tired" if t < HOOK_HIT else "wide", "hands", look=(0.8, -0.5), seed=2.0, shade=0.4,
              hands=[(-120, 380), (190 + 30 * sl, 290 - 20 * abs(sl))]),
         sofa_front(-160, 1100, 1400), remote(x + 190 * s + 30 * sl, 1150, 1.3, -30 + 10 * sl), tv_light(t, 1.6), bub,
         sr.speed_lines(t, 560, 1080, 380, 700, 6, "#ffb0a0", 0.25, 3)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def voice_face(t, t0, t1, part):
    """part 0 — «а внутри голос»: крупно Макс, пузырь растёт над головой; part 1 — «ты должен работать!»: пузырь кричит."""
    if part == 0:
        g = ease_out(clamp((t - t0) / 0.5))
        b = bubble(540, 540, 0.42 + 0.14 * g, t, "ДОЛЖЕН", 84, 1.0, tail=(-240, 60))
        return face(t, t0, t1, "tired", (0.5, -0.6), "#ffb0a0", 0.14, spk="k", z=(1.02, 1.14), punches=[(S(F("голос")), 0.06)],
                    place="flat", extra=b, s=2.0, cx=400, cy=700, dx=0.4)
    sc = 0.56 + 0.06 * bump(t, S(F("должен")), 0.4) + 0.08 * bump(t, S(F("работать")), 0.45)
    sh = 10 * math.sin(t * 50)
    b = (f'<g transform="translate({sh:.1f} 0)">' + bubble(540, 570, sc, t, "РАБОТАТЬ!", 62, 1.0, tail=(-240, 60)) + '</g>'
         + "".join(f'<path d="M{540 + d * (190 + 25 * k)},{500} q{d * 30},70 0,140" stroke="{RED}" stroke-width="10" fill="none" '
                   f'opacity="{0.4 + 0.5 * abs(math.sin(t * 14 + k)):.2f}"/>' for d in (-1, 1) for k in range(2)))
    return face(t, t0, t1, "panic", (0.4, -0.6), "#ffb0a0", 0.16, spk="k", z=(1.1, 1.0), punches=[(S(F("должен")), 0.07), (S(F("работать")), 0.08)],
                place="flat", extra=b, extra_back=f'<rect x="-500" y="-500" width="2100" height="2600" fill="{RED}" opacity="{0.12 + 0.08 * abs(math.sin(t * 8)):.2f}"/>',
                s=2.0, cx=360, cy=740, dx=-0.5)


def hour_shot(t, t0, t1):
    """«Минутка заняла час»: часы на стене, минутная стрелка делает полный оборот, на «час» — «1 ЧАС»."""
    u = ease_io(clamp((t - t0) / max(0.3, S(F("час")) - t0 + 0.15)))
    back = wall_clock(770, 620, 230, t, u) + sr.speed_lines(t, 560, 1000, 380, 860, 5, "#ffd890", 0.3 * (1 - u) + 0.05, 4)
    a = clamp(pop(t, S(F("час")), 0.22))
    front = ""
    if a > 0:
        sc = 1.4 - 0.4 * ease_out(a)
        front = (f'<g data-ck="label" data-n="stamp" opacity="{a:.2f}" transform="translate(770 1000) rotate(-8) scale({sc:.3f})">'
                 f'<rect x="-170" y="-70" width="340" height="140" rx="18" fill="{PAPER}" stroke="{RED}" stroke-width="10"/>' + txt(0, 30, "1 ЧАС", 88, RED, 900) + '</g>')
    return stage(t, t0, t1, "flat", "shock" if t > S(F("заняла")) else "focused", back=back, front=front, look=(0.9, -0.3), z=(1.04, 0.94), dx=-0.5,
                 pose="hands", hands=[(-130, 420), (220 + 30 * abs(math.sin(t * 10)), 260)], punches=[(S(F("Минутка")), 0.05), (S(F("час")), 0.07)])


def monday(t, t0, t1):
    """«В понедельник я уставший»: офис утром, Макс еле стоит, батарея над ним пустая мигает, «ПН»."""
    back = (day_chip(780, 470, "ПН", RED, 1.1 + 0.15 * bump(t, S(F("понедельник")), 0.4))
            + f'<g transform="translate(0 {8 * math.sin(t * 6):.0f})">' + mk.battery(620, 640, 300, 150, max(0.02, 0.25 - (t - t0) * 0.3), t) + '</g>')
    return stage(t, t0, t1, "office", "tired", back=back, look=(0.4, 0.3), z=(0.92, 1.06), dx=0.5, head_drop=0.4 + 0.1 * math.sin(t * 2),
                 punches=[(S(F("понедельник")), 0.05), (S(F("уставший")), 0.07)])


def eat_battery(t, t0, t1):
    """«Отдых не работает, если ты весь отдых себя ругаешь»: заряд батареи растёт, пузырь «ДОЛЖЕН» открывает пасть и съедает его."""
    charge = clamp((t - t0) / 0.8) * 0.85
    eat = clamp((t - S(F("себя")) + 0.2) / 0.9)
    lev = max(0.03, charge * (1 - eat))
    bx, by = 620, 900
    back = mk.battery(bx, by, 330, 160, lev, t)
    if lev > 0.1 and eat <= 0:
        back += f'<path d="M{bx + 180},{by + 30} l-40,60 l40,0 l-30,60" stroke="#ffffff" stroke-width="12" fill="none" stroke-linejoin="round"/>'
    near = ease_io(clamp((t - S(F("если")) + 0.1) / 0.8))
    mx, my = 790 - 10 * near, 470 + 260 * near
    bub = bubble(mx, my + 8 * math.sin(t * 8), 0.55 + 0.1 * near, t, "ДОЛЖЕН", 84, 1.0, mouth=near, tail=(-260, 0))
    crumbs = "".join(f'<rect x="{bx + 60 + 40 * k + 20 * math.sin(t * 9 + k):.0f}" y="{by - 40 - 120 * ((t * 1.5 + k * 0.2) % 1):.0f}" width="22" height="22" rx="4" '
                     f'fill="{GREEN}" opacity="{eat * (1 - (t * 1.5 + k * 0.2) % 1):.2f}"/>' for k in range(5)) if 0 < eat < 1 else ""
    return stage(t, t0, t1, "flat", "sad" if eat > 0 else "tired", back=sofa_back() + back, front=sofa_front() + bub + crumbs, look=(0.9, -0.2),
              z=(0.92, 1.06), dx=0.6, pose="hands", hands=[(-120, 380), (190, 300 + 10 * math.sin(t * 4))],
              punches=[(S(F("работает")), 0.05), (S(F("ругаешь")), 0.07)], x=330)


def tick_shot(t, t0, t1):
    """«Поставил галочку, значит, сделал»: крупная строка «Суббота · Отдых», галочка встаёт, Макс выдыхает."""
    a = clamp(pop(t, S(F("галочку")) - 0.05, 0.25))
    back = ((rays(680, 715, t, GREEN, 0.14, 12, 700) if a > 0 else "")
            + f'<g data-ck="panel" data-n="calrow">{cal_row(470, 600, 420, t, a, bump(t, S(F("сделал")), 0.5))}</g>')
    return couch(t, t0, t1, "curious" if a < 1 else "smirk", "", "", z=(1.04, 0.94), dx=-0.5, look=(0.9, 0.0),
                 punches=[(S(F("галочку")), 0.06), (S(F("сделал")), 0.06)], hands=[(-120, 380), (200 + 40 * abs(math.sin(t * 6)), 160)], back=back)


def burst_shot(t, t0, t1):
    """«Ругать себя не за что»: пузырь «ДОЛЖЕН» дрожит, сдувается и лопается брызгами; Макс улыбается."""
    tp = S(F("что")) - 0.1
    shrink = clamp((t - S(F("не", 3)) + 0.1) / max(0.2, tp - S(F("не", 3)) + 0.1))
    bub = bubble(760, 470, 0.7 * (1 - 0.6 * ease_io(shrink)), t, "ДОЛЖЕН", 84, 1.0 if t < tp else 0.0, tail=(-240, 180)) if t < tp else ""
    bub += pop_burst(760, 470, t, tp) + (rays(760, 470, t, GOLD, 0.12, 12, 600) if t > tp else "")
    return couch(t, t0, t1, "curious" if t < tp else "smirk", bub, "", z=(0.92, 1.06), dx=0.5, look=(0.8, -0.5),
                 punches=[(S(F("Ругать")), 0.05), (tp, 0.08)])


def _has(w, k):
    try:
        F(w, k)
        return True
    except KeyError:
        return False


def sat_face(t, t0, t1):
    """«Суббота.»: крупно Макс на диване, сзади — чип «СБ» и окно с солнцем."""
    back = day_chip(700, 540, "СБ", "#3d5fe0", 1.0 + 0.2 * bump(t, S(F("Суббота")), 0.4)) + rays(700, 540, t, GOLD, 0.14, 12, 700)
    return face(t, t0, t1, "smirk", (0.6, -0.3), "#ffe2b0", 0.18, spk="k", z=(1.02, 1.14), punches=[(S(F("Суббота")), 0.06)],
                place="flat", extra_back=back, s=2.0, cx=400, cy=700, dx=0.6)


def loop_shot(t, t0, t1):
    """«Отдых. Выполнено.»: Макс на диване с чашкой, над ним вместо пузыря — зелёная галочка «Выполнено»."""
    a = clamp(pop(t, S(F("Выполнено")) - 0.05, 0.25))
    b = clamp(pop(t, S(F("Отдых", 2)), 0.25))
    extra = (f'<g opacity="{b:.2f}" transform="translate(770 {500 + 6 * math.sin(t * 5):.0f}) scale({0.7 + 0.3 * ease_out(b):.3f})">'
             f'<circle data-ck="panel" data-n="done" r="170" fill="#183a30" stroke="{GREEN}" stroke-width="12"/>' + sr.check_mark(0, 0, 110, a if a > 0 else 0.001)
             + '</g>') + (sr.confetti(t, S(F("Выполнено"))) if a > 0 else "") + rays(770, 500, t, GREEN, 0.12 * b, 12, 700)
    return couch(t, t0, t1, "smirk", extra, "", z=(0.94, 1.08), dx=0.6, look=(0.9, -0.5),
                 punches=[(S(F("Отдых", 2)), 0.05), (S(F("Выполнено")), 0.07)], hands=[(-120, 380), (200 + 30 * abs(math.sin(t * 5)), 260 - 30 * abs(math.sin(t * 5)))])


def final_anchor(t):
    """Петля: «СУББОТА. ОТДЫХ / ВЫПОЛНЕНО» — как якорь хука сверху."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.06 - 0.08 * ease_out(a) + 0.015 * math.sin(t * 6)
    rows = []
    for k, (s_, c) in enumerate([("СУББОТА. ОТДЫХ", "#ffffff"), ("ВЫПОЛНЕНО", GREEN)]):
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
        (C(F("а")), C(F("ты")), lambda t, a, b: voice_face(t, a, b, 0)),
        (C(F("ты")), C(L(2)), lambda t, a, b: voice_face(t, a, b, 1)),
        (C(L(2)), C(F("Минутка")), _side(scr_mail, "curious", (0.92, 1.04), 0.4, [(S(F("почту")), 0.05), (S(F("минутку")), 0.06)],
                                         col="#cfe0ff", hands=lambda t: tap(t, 0.8, 11))),
        (C(F("Минутка")), C(L(3)), hour_shot),
        (C(L(3)), C(F("хотя")), monday),
        (C(F("хотя")), C(L(4)), _side(scr_week, "tired", (1.04, 0.94), -0.4, [(S(F("два")), 0.05), (S(F("работал")), 0.06)], col="#ffb0a0")),
        (C(L(4)), C(L(5)), eat_battery),
        (C(L(5)), C(F("Как")), _side(lambda x, y, w, h, t, a: scr_cal(x, y, w, h, t, a, 0), "focused", (0.92, 1.04), 0.4, [(S(F("календаре")), 0.06)],
                                     col="#a0ffc8", hands=lambda t: tap(t, 0.8, 9))),
        (C(F("Как")), C(L(6)), _side(lambda x, y, w, h, t, a: scr_cal(x, y, w, h, t, a, 1), "smirk", (1.04, 0.94), -0.4,
                                     [(S(F("задача")), 0.05), (S(F("галочкой")), 0.07)], col="#a0ffc8", hands=lambda t: tap(t, 1.0, 12))),
        (C(L(6)), C(F("Ругать")), tick_shot),
        (C(F("Ругать")), C(L(7)), burst_shot),
        (C(L(7)), C(L(8)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="flat", z=(0.94, 1.04), busy=True,
                                                  spk="k", beats=(S(F("тоже")), S(F("стыда"))), busy_xy=(900, 1040))),
        (C(L(8)), C(F("Отдых", 2)), sat_face),
        (C(F("Отдых", 2)), DURATION, loop_shot),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Выходной"): GOLD, F("диване"): GOLD, F("должен"): RED, F("работать"): RED, F("минутку"): ORANGE,
        F("час"): RED, F("уставший"): RED, F("два"): GREEN, F("ругаешь"): RED, F("календаре"): GREEN, F("галочкой"): GREEN,
        F("сделал"): GREEN, F("КОТ"): ORANGE, F("Суббота"): GOLD, F("Выполнено"): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("ВЫХОДНОЙ", "#ffffff")], [("А ВНУТРИ СТЫДНО", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=190, size=120, dy=132, fit=900) + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def frame(t):
    sr.MESS[0] = 0.0
    sr.OFFICE[:] = ["9:00", "#ffffff"]
    return _frame(t)


WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    tp = S(F("что")) - 0.1
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("keyboard_soft", 0.2, "пульт щёлкает"), ("fast_glitch", HOOK_HIT, "«диване» — удар камерой"),
         ("riser", S(F("работать")) + 0.1, "пик на «работать»"), ("oof", S(F("голос")), "пузырь над головой"),
         ("shock", S(F("должен")), "пузырь кричит"), ("fast_glitch", S(F("работать")), "«работать!»"),
         ("typing", c[2] + 0.2, "письма въезжают"), ("keyboard_soft", S(F("почту")) + 0.4, "«на минутку»"),
         ("typing", S(F("Минутка")), "стрелка крутится"), ("oof", S(F("час")) + 0.05, "«1 ЧАС»"),
         ("keyboard_soft", S(F("понедельник")), "«ПН»"), ("oof", S(F("уставший")) + 0.05, "пустая батарея"),
         ("keyboard_soft", S(F("два")) - 0.1, "суббота"), ("keyboard_soft", S(F("дня")), "воскресенье"), ("level_up", S(F("работал")), "«не работал»"),
         ("level_up", c[6] + 0.3, "заряд растёт"), ("typing", S(F("если")), "пасть открывается"), ("fast_glitch", S(F("ругаешь")), "пузырь съедает заряд"),
         ("typing", S(F("календаре")) - 0.1, "строка в календарь"), ("keyboard_soft", S(F("задача")), "«как задача»"),
         ("level_up", S(F("галочкой")) + 0.05, "галочка"), ("level_up", S(F("галочку")) + 0.05, "галочка встала"),
         ("keyboard_soft", S(F("сделал")), "«сделал»"), ("shock", S(F("Ругать")) + 0.05, "пузырь дрожит"), ("fast_glitch", tp, "пузырь лопается"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("тоже")), "сердечки"), ("level_up", S(F("стыда")), "кот прыгает"),
         ("keyboard_soft", S(F("Суббота")) + 0.05, "«СБ»"), ("keyboard_soft", S(F("Отдых", 2)) + 0.05, "круг на диване"),
         ("level_up", S(F("Выполнено")) + 0.05, "галочка «Выполнено»"),
         ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
