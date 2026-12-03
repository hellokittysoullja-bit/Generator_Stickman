"""Рилс 146 «На работе звезда, дома хаос» — Макс, самостоятельная история для достигаторов (формат «Никиты», как 145).
Реплики — episode.py; общее — videos/nikita_common/ (series.py, max_kit.py). frame(t) → SVG 1080×1920.

Хук: якорь «НА РАБОТЕ ЗВЕЗДА / ДОМА ХАОС» кеглем 112 с кадра 0; Макс в офисе поднимает золотую звезду, конфетти; влёт
hook_cam на «звезда». Дальше: гора посуды, пустой холодильник, начальник хвалит; дома Макс падает на диван в куртке,
счётчик «20 мин» у потолка; два облачка (офис ✓, дом ✗); сроки и люди держат, дома «никого»; «ЛЕНЬ» зачёркнута,
бак пустой; встреча в календаре, таймер 15:00, созвон с собой, будильник; не вся квартира, одна раковина — посуда тает;
«КОТ» с сердечками; петля — якорь «ДОМА ТОЖЕ / ЗВЕЗДА».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
import max_kit as mk  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, cam, clamp, defs, dust, ease_io, ease_out, face, maks,  # noqa: E402
                    pop, prog, rays, side, txt)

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
HOOK_HIT = round(S(F("звезда")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"


def C(i):
    return S(i) - 0.06


def gstar(x, y, r, rot=0.0, col=GOLD, a=1.0):
    """Звезда пятиконечная, золотая, с тёмной обводкой."""
    if r < 1:
        return ""
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        ang = -math.pi / 2 + k * math.pi / 5
        pts.append(f"{rr * math.cos(ang):.1f},{rr * math.sin(ang):.1f}")
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f})" opacity="{a:.2f}"><polygon points="{" ".join(pts)}" fill="{col}" '
            f'stroke="#7a4a00" stroke-width="{max(3, r * 0.08):.1f}" stroke-linejoin="round"/></g>')


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk=None, jacket=0.0, head_drop=0.0, rot=0.0, col="#cfe0ff"):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, jacket=jacket, head_drop=head_drop)
    if rot:
        hero = f'<g transform="rotate({rot:.2f} {x} {cy + 500 * s:.0f})">{hero}</g>'
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def p_hook(t, t0, t1):
    """Кадр 0: офис, Макс крупно поднимает золотую звезду, вокруг конфетти и искры; «звезда» — удар камерой."""
    s, cy = 1.42, 660
    lift = ease_out(clamp(t / 0.5))
    hx, hy = 150, 40 - 120 * lift
    sx_, sy_ = 300 + hx * s + 40, cy + hy * s - 120
    spin = 20 * math.sin(t * 6)
    o = [defs(), sr.place_bg(t, "office"), dust(t, 20, 1), rays(sx_, sy_, t, GOLD, 0.12 + 0.08 * bump(t, HOOK_HIT, 0.5), 14, 1100),
         maks(300, cy, s, t, "smirk", "hands", look=(0.6, -0.6), seed=2.0, shade=0.4, hands=[(-130, 420), (hx, hy)]),
         gstar(sx_, sy_, 120 * (1 + 0.18 * bump(t, HOOK_HIT, 0.4)) * (0.7 + 0.3 * lift), spin),
         sr.star(sx_ - 170, sy_ - 60, 34 * abs(math.sin(t * 7)), "#ffffff"), sr.star(sx_ + 150, sy_ + 80, 28 * abs(math.cos(t * 8)), "#ffffff"),
         sr.confetti(t, 0.0, 70, 9)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def bubbles(t, x0, y0, col, n=8):
    """Пузырьки / пар поднимаются и тают (холод холодильника, мыльная пена)."""
    o = []
    for k in range(n):
        u = (t * 0.9 + k / n) % 1.0
        x = x0 + 120 * math.sin(k * 2.3) + 30 * math.sin(t * 4 + k)
        o.append(f'<circle cx="{x:.0f}" cy="{y0 - 420 * u:.0f}" r="{14 + 10 * (k % 3) + 10 * u:.0f}" fill="none" stroke="{col}" stroke-width="5" '
                 f'opacity="{0.8 * (1 - u):.2f}"/>')
    return "".join(o)


def fridge(x, y, t, open_=1.0, flick=1.0):
    """Холодильник: дверца распахнута, внутри свет и пустые полки."""
    w, h = 380, 760
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="#dfe6f0" stroke="#9aa6b8" stroke-width="8"/>']
    if open_ > 0:
        o.append(f'<rect x="{x + 24}" y="{y + 24}" width="{w - 48}" height="{h - 48}" rx="18" fill="#fff7d6" opacity="{0.55 + 0.45 * flick:.2f}"/>')
        for k in range(3):
            o.append(f'<rect x="{x + 34}" y="{y + 200 + k * 180}" width="{w - 68}" height="12" rx="6" fill="#b9c2d0"/>')
        o.append(f'<ellipse cx="{x + w / 2}" cy="{y + 400}" rx="{w * 0.9}" ry="{h * 0.6}" fill="url(#lampg)" opacity="{0.8 * flick:.2f}"/>')
        dw = 300 * ease_out(clamp(open_))
        o.append(f'<path d="M{x + w},{y} L{x + w + dw:.0f},{y + 50} L{x + w + dw:.0f},{y + h - 50} L{x + w},{y + h} Z" fill="#c9d3e2" stroke="#9aa6b8" stroke-width="8"/>')
    return "".join(o)


def dishes_shot(t, t0, t1):
    """«гора посуды»: кухня, мойка с горой посуды качается, Макс в шоке."""
    sr.MESS[0] = 1.0
    shake = 8 * math.sin(t * 23) * bump(t, S(F("посуды")), 0.5)
    front = f'<g transform="translate({shake:.1f} 0)">' + sr.sink(720, 1060, t, 1.0, 0.0, 0.95) + '</g>'
    return stage(t, t0, t1, "kitchen", "shock", front=front, look=(0.9, 0.4), z=(1.04, 0.94), dx=-0.4, punches=[(S(F("гора")), 0.06)],
                 pose="hands", hands=[(-170, 300), (170, 300)], cy=645, s=1.5)


def fridge_shot(t, t0, t1, z=(0.92, 1.04), dx=0.4):
    """«пустой холодильник»: дверца распахивается, внутри пусто, свет мигает; Макс грустит."""
    op = ease_out(clamp((t - t0 - 0.05) / 0.3)) * (0.75 + 0.25 * math.sin(t * 9))
    flick = 0.6 + 0.4 * (1 if int(t * 9) % 3 else 0)
    back = fridge(560, 420, t, op, flick)
    return stage(t, t0, t1, "kitchen", "sad", back=back, front=bubbles(t, 760, 1000, "#e8f4ff", 7), x=325 + 7 * math.sin(t * 31), cy=640, look=(0.9, 0.2), z=z, dx=dx, punches=[(S(F("холодильник")), 0.03)],
                 col="#fff3c0")


def boss_shot(t, t0, t1):
    """«Макс, ты лучший в отделе!»: начальник за столом хвалит, Макс с медалью-звездой."""
    nod = bump(t, S(F("лучший")), 0.5)
    back = sr.person(800, 560, 1.15, t, "boss", sr.talk(t, "b"), nod, -0.8, 2.0) + sr.desk(1060, 520, 1300)
    front = gstar(300 + 20, 980, 70 * (1 + 0.25 * bump(t, S(F("лучший")), 0.4)), 10 * math.sin(t * 4))
    return stage(t, t0, t1, "office", "smirk", back=back, front=front, look=(0.9, -0.1), z=(1.04, 0.94), dx=-0.4,
                 punches=[(S(F("лучший")), 0.06)], s=1.4, x=290)


def sofa_fall(t, t0, t1):
    """«падает на диван в куртке»: Макс входит в куртке и валится на диван — летит вниз с наклоном, подушка пружинит."""
    tf = S(F("падает"))
    u = clamp((t - tf) / 0.3)
    fall = ease_io(u)
    sr.MESS[0] = 1.0
    back = sr.sofa(40, 1180, 1000)
    if t < tf:
        walk = clamp((tf - t) / (tf - t0 + 0.01))
        return stage(t, t0, t1, "flat", "tired", back=back, x=330 + 220 * walk, cy=600, pose="walk", jacket=1.0, look=(-0.4, 0.2),
                     z=(0.92, 1.04), dx=0.4, col="#ffd890")
    bounce = 26 * bump(t, tf + 0.3, 0.3)
    seat = (f'<rect x="80" y="{1150 + bounce:.0f}" width="920" height="240" rx="34" fill="#5a4e82"/>'
            f'<rect x="-20" y="1060" width="120" height="330" rx="44" fill="#3a3158"/><rect x="980" y="1060" width="120" height="330" rx="44" fill="#3a3158"/>')
    rot = -16 * math.sin(math.pi * u) - 5 * fall
    return stage(t, t0, t1, "flat", "tired", back=back, front=seat, x=470, cy=330 + 175 * fall + bounce, s=1.5, pose="sit",
                 head_drop=0.35 * fall + 0.1 * math.sin(t * 3.3), rot=rot + 2.5 * math.sin(t * 2.6) * fall, jacket=1.0 - 0.3 * fall + 0.3 * fall * math.sin(t * 4), look=(-0.3, -0.6), z=(0.94, 1.12), dx=1.0,
                 punches=[(tf + 0.28, 0.08), (S(F("куртке")), 0.05)], col="#ffd890")


def sofa_rest(t, t0, t1, z=(0.98, 1.1), dx=-1.0, punches=None):
    """«при СДВГ, и не только»: общий план — Макс так и сидит на диване в куртке, свет торшера мигает, телефон светит."""
    back = sr.sofa(40, 1180, 1000)
    seat = ('<rect x="80" y="1150" width="920" height="240" rx="34" fill="#5a4e82"/>'
            '<rect x="-20" y="1060" width="120" height="330" rx="44" fill="#3a3158"/><rect x="980" y="1060" width="120" height="330" rx="44" fill="#3a3158"/>')
    return stage(t, t0, t1, "flat", "tired", back=back, front=seat + bubbles(t, 760, 900, "#ffd890", 6), x=470, cy=505, s=1.5, pose="sit",
                 jacket=0.7 + 0.3 * math.sin(t * 4), head_drop=0.3 + 0.12 * math.sin(t * 3), rot=-5 + 3 * math.sin(t * 2.2), look=(-0.3, -0.6),
                 z=z, dx=dx, punches=[(S(F("СДВГ")), 0.05), (S(F("только")), 0.05)] if punches is None else punches, col="#ffd890")


def ceiling_shot(t, t0, t1):
    """«двадцать минут смотрит в потолок»: крупно, взгляд вверх; плашка «+N мин» тикает до 20."""
    a = clamp(pop(t, S(F("двадцать")), 0.25))
    n = int(clamp((t - S(F("двадцать"))) / 1.0) * 20)
    lab = (f'<g data-ck="label" data-n="mins" opacity="{a:.2f}"><rect x="330" y="200" width="300" height="140" rx="34" fill="#0c0e16" '
           f'stroke="{ORANGE}" stroke-width="8"/>' + txt(480, 300, f"{n} мин", 80, ORANGE, 900) + '</g>') if a > 0 else ""
    return face(t, t0, t1, "tired", (0.1, -1.0), "#ffd890", 0.1, z=(1.0, 1.16), punches=[(S(F("потолок")), 0.05)], place="flat",
                extra=lab, s=2.0, cx=470, cy=700, dx=0.4, jacket=1.0)


def bubble(x, y, r, t, good, a):
    """Облачко мысли: офис со звездой и галочкой (good) или комната с крестом."""
    if a <= 0:
        return ""
    sc = 0.6 + 0.4 * ease_out(clamp(a))
    o = [f'<g data-ck="icon" data-n="bub{int(good)}" opacity="{clamp(a):.2f}" transform="translate({x} {y}) scale({sc:.3f})">',
         f'<circle r="{r}" fill="#f4efe2" stroke="#24304f" stroke-width="8"/>']
    if good:
        o.append(gstar(-r * 0.25, -r * 0.1, r * 0.45, 8 * math.sin(t * 5)) + sr.check_mark(r * 0.4, r * 0.35, r * 0.3, 1.0))
    else:
        o.append(f'<rect x="{-r * 0.6:.0f}" y="{-r * 0.2:.0f}" width="{r * 0.8:.0f}" height="{r * 0.4:.0f}" rx="10" fill="#9aa6b8"/>'
                 + sr.cross_mark(r * 0.4, r * 0.35, r * 0.34, 1.0))
    o.append('</g>')
    return "".join(o)


def why_shot(t, t0, t1, good):
    """«Почему на работе я могу всё, а дома ничего?»: крупно Макс говорит; облачко офиса ✓, потом дома ✗."""
    a = clamp(pop(t, t0 + 0.08, 0.3))
    x = 290 if good else 800
    ex = bubble(x, 260 + 8 * math.sin(t * 3), 100, t, good, a) + f'<circle cx="{x + (80 if good else -80)}" cy="390" r="20" fill="#f4efe2" opacity="{a:.2f}"/>'
    return face(t, t0, t1, "curious" if good else "sad", (-0.5 if good else 0.5, -0.4), "#cfe0ff", 0.12, spk="k",
                z=(1.0, 1.14) if good else (1.14, 1.0), punches=[(S(F("всё")) if good else S(F("ничего")), 0.06)],
                place="office" if good else "flat", extra=ex, s=2.0, cy=680, dx=0.4 if good else -0.4)


def scr_deadlines(x, y, w, h, t, t0):
    """Сроки: строки задач с красными датами, пульсируют."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Сроки", 50, "#ffffff", 900, "start")]
    rows = [("Отчёт", "пт 18:00"), ("Клиент", "сегодня"), ("Слайды", "завтра")]
    for k, (a_, b_) in enumerate(rows):
        a = clamp(pop(t, t0 + 0.1 * k, 0.22))
        ry = y + 190 + k * 170
        pulse = 0.5 + 0.5 * math.sin(t * 10 + k)
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="140" rx="28" fill="#2a1d28" stroke="{RED}" '
                 f'stroke-width="{4 + 5 * pulse:.1f}"/>' + txt(x + 56, ry + 62, a_, 46, "#ffffff", 800, "start")
                 + txt(x + 56, ry + 116, b_, 42, RED, 900, "start") + '</g>')
    o.append(sr.alarm_clock(x + w / 2, y + h - 170, 0.7, t, 1.0))
    return "".join(o)


def scr_home(x, y, w, h, t, t0):
    """Дома: «Встреч 0», «Сроков 0», «Ждут: никто» — всё серое, пусто."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Дома", 50, "#ffffff", 900, "start")]
    rows = [("Встречи", "0"), ("Сроки", "0"), ("Ждут", "никто")]
    for k, (a_, b_) in enumerate(rows):
        a = clamp(pop(t, t0 + 0.12 * k, 0.25))
        ry = y + 200 + k * 160
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="130" rx="26" fill="#262a36" stroke="#4a4f66" '
                 f'stroke-width="5" stroke-dasharray="16 12"/>' + txt(x + 56, ry + 84, a_, 46, "#9aa0b6", 800, "start")
                 + txt(x + w - 56, ry + 84, b_, 50, "#9aa0b6", 900, "end") + '</g>')
    b = clamp(pop(t, S(F("некому")), 0.3))
    o.append(f'<g opacity="{b:.2f}" transform="translate({x + w / 2:.0f} {y + h - 200}) scale({0.7 + 0.3 * ease_out(b):.3f})">'
             f'<circle r="90" fill="#2a1d28" stroke="{RED}" stroke-width="8"/>' + txt(0, 30, "0", 90, RED, 900) + '</g>')
    return "".join(o)


def lazy_shot(t, t0, t1):
    """«Это не лень»: рядом с Максом красная «ЛЕНЬ» трясётся, на «лень» её перечёркивает белая черта."""
    tl = S(F("лень"))
    a = clamp(pop(t, t0 + 0.04, 0.25))
    cut = ease_out(clamp((t - tl) / 0.25))
    sh = 6 * math.sin(t * 40) * (1 - cut)
    lab = (f'<g data-ck="label" data-n="lazy" opacity="{a * (1 - 0.4 * cut):.2f}" transform="translate({sh:.1f} 0)">'
           + txt(770, 620, "ЛЕНЬ", 130, RED, 900, extra='stroke="#070b18" stroke-width="14" paint-order="stroke"')
           + f'<path d="M{600:.0f},{600:.0f} L{600 + 340 * cut:.0f},{600 - 70 * cut:.0f}" stroke="#ffffff" stroke-width="22" stroke-linecap="round"/></g>')
    return stage(t, t0, t1, "flat", "neutral", front=lab, look=(0.9, -0.2), z=(0.92, 1.04), dx=0.4, punches=[(tl + 0.05, 0.07)],
                 jacket=1.0, col="#ffd890")


def scr_tank(x, y, w, h, t, t0):
    """Бак: стрелка падает к «E», полоса мигает красным."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Бак", 50, "#ffffff", 900, "start")]
    cx, cy, r = x + w / 2, y + 560, 190
    o.append(f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" stroke="#2c3350" stroke-width="40" fill="none"/>'
             f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx - r * 0.7:.0f},{cy - r * 0.71:.0f}" stroke="{RED}" stroke-width="40" fill="none" '
             f'opacity="{0.5 + 0.5 * abs(math.sin(t * 9)):.2f}"/>')
    o.append(txt(cx - r - 10, cy + 70, "E", 54, RED, 900) + txt(cx + r + 10, cy + 70, "F", 54, "#9aa0b6", 900))
    u = ease_io(clamp((t - t0) / max(0.2, S(F("бак")) - t0)))
    ang = math.radians(-60 - 110 * u + 3 * math.sin(t * 20) * u)
    o.append(f'<path d="M{cx:.0f},{cy:.0f} L{cx + r * 0.85 * math.cos(ang):.0f},{cy + r * 0.85 * math.sin(ang):.0f}" stroke="#ffffff" stroke-width="14" '
             f'stroke-linecap="round"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="24" fill="#ffffff"/>')
    o.append(mk.battery(x + 90, y + 720, w - 200, 130, 0.9 - 0.85 * u, t))
    return "".join(o)


def scr_calendar(x, y, w, h, t, t0):
    """Календарь вечера: серые часы, на «встречу» влетает зелёная встреча «Дом · 15 мин» в 19:00."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Вечер", 50, "#ffffff", 900, "start")]
    for k, hh in enumerate(["18:00", "19:00", "20:00", "21:00"]):
        ry = y + 200 + k * 170
        o.append(txt(x + 40, ry + 40, hh, 40, "#7a8096", 800, "start") + f'<rect x="{x + 170}" y="{ry + 20}" width="{w - 200}" height="4" fill="#2c3350"/>')
    a = clamp(pop(t, S(F("встречу")), 0.3))
    if a > 0:
        ry = y + 200 + 170 - 20
        dy = -260 * (1 - ease_out(a))
        o.append(f'<g transform="translate(0 {dy:.0f})" opacity="{a:.2f}"><rect x="{x + 160}" y="{ry}" width="{w - 190}" height="150" rx="26" fill="#183a30" '
                 f'stroke="{GREEN}" stroke-width="7"/>' + txt(x + 196, ry + 66, "Дом", 50, GREEN, 900, "start")
                 + txt(x + 196, ry + 122, "15 мин", 42, "#ffffff", 800, "start") + '</g>')
    pt = t0 + 0.1
    fx = x + w - 120 + 30 * math.sin(t * 6)
    o.append(f'<circle cx="{fx:.0f}" cy="{y + 420 + 160 * clamp((t - pt) / 0.6):.0f}" r="36" fill="#ffffff" opacity=".3"/>')
    return "".join(o)


def alarm_shot(t, t0, t1):
    """«с будильником»: будильник звенит рядом с Максом, Макс кивает."""
    front = sr.alarm_clock(800, 820, 1.7, t, 1.0)
    return stage(t, t0, t1, "flat", "smirk", front=front, look=(0.9, 0.0), z=(0.92, 1.04), dx=0.4, punches=[(S(F("будильником")), 0.07)],
                 pose="hands", hands=[(-130, 420), (220, 200 + 20 * math.sin(t * 9))], col="#ffd890")


def mess_shot(t, t0, t1):
    """«Не вся квартира»: на полу вещи, коробка; красный крест на всё сразу."""
    sr.MESS[0] = 1.0
    a = clamp(pop(t, S(F("квартира")), 0.25))
    junk = "".join(f'<rect x="{560 + 110 * k}" y="{1150 + 30 * (k % 2) + 18 * math.sin(t * 6 + k):.0f}" width="{90 + 20 * (k % 3)}" height="70" rx="10" '
                   f'fill="{["#b9895a", "#3d5fe0", "#e8edf3", "#d64545"][k % 4]}" transform="rotate({(k * 17) % 30 - 15} {600 + 110 * k} 1180)"/>' for k in range(5))
    front = junk + (sr.cross_mark(820, 860, 260, a) if a > 0 else "")
    back = sr.sofa(520, 1040, 700, "#3f3760")
    return stage(t, t0, t1, "flat", "neutral", back=back, front=front, look=(0.9, 0.3), z=(1.04, 0.94), dx=-0.4, punches=[(S(F("квартира")), 0.06)],
                 col="#ffd890", jacket=0.0)


def sink_shot(t, t0, t1, final=False):
    """«Только одна раковина»: посуда тает, мойка сверкает; финал — Макс со звездой у чистой мойки."""
    if final:
        dirty, clean = 0.0, 1.0
    else:
        u = clamp((t - S(F("раковина")) + 0.2) / 1.2)
        dirty, clean = 1.0 - u, u
    front = sr.sink(740, 1060, t, dirty, clean, 0.95)
    sc = 1 + 0.2 * bump(t, S(F("тоже", 2)), 0.4) if final else 1.0
    if final:
        front += gstar(820, 560 + 30 * math.sin(t * 5), 90 * sc, 25 * math.sin(t * 4)) + sr.confetti(t, t0, 50, 4)
    back = rays(820, 600, t, GOLD, 0.12) if final else ""
    wash = 70 * math.sin(t * 12)
    if not final:
        front += bubbles(t, 820, 1000, "#ffffff", 9)
    return stage(t, t0, t1, "kitchen", "smirk", back=back, front=front, look=(0.8, 0.4) if not final else (0.6, -0.4), z=(0.92, 1.04) if not final else (1.04, 0.94),
                 dx=0.4 if not final else -0.4, punches=[(S(F("раковина")), 0.06)] if not final else [(S(F("пятнадцать")), 0.05)],
                 pose="hands", hands=[(-120, 420), (230 + wash, 330)] if not final else [(-130, 420), (200, 120)],
                 spk="k" if final else None, col="#fff3c0")


def final_anchor(t):
    """Петля: якорь возвращается — «ДОМА ТОЖЕ / ЗВЕЗДА»."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.25 - 0.25 * ease_out(a) + 0.02 * math.sin(t * 6)
    rows = [f'<text x="540" y="210" font-family="Onest" font-weight="900" font-size="116" text-anchor="middle" {sr.ST}><tspan fill="#ffffff">ДОМА ТОЖЕ</tspan></text>',
            f'<text x="540" y="345" font-family="Onest" font-weight="900" font-size="116" text-anchor="middle" {sr.ST}><tspan fill="{GOLD}">ЗВЕЗДА</tspan></text>']
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 270) scale({sc:.3f}) translate(-540 -270)">'
            + "".join(rows) + '</g>')


def _side(scr, place, mood, z, dx, punches, spk=None, col="#9cc0ff", glow=0.8):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk=spk, col=col)


def _plan():
    return [
        (0.0, C(F("дома")), p_hook),
        (C(F("дома")), C(F("холодильник")) - 0.12, dishes_shot),
        (C(F("холодильник")) - 0.12, C(L(2)), fridge_shot),
        (C(L(2)), C(L(3)), boss_shot),
        (C(L(3)), C(F("куртке")) - 0.25, sofa_fall),
        (C(F("куртке")) - 0.25, C(F("И")), lambda t, a, b: sofa_rest(t, a, b, (1.22, 1.34), 1.0, [(S(F("куртке")), 0.06)])),
        (C(F("И")), C(L(4)), ceiling_shot),
        (C(L(4)), C(F("а", 2)), lambda t, a, b: why_shot(t, a, b, True)),
        (C(F("а", 2)), C(L(5)), lambda t, a, b: why_shot(t, a, b, False)),
        (C(L(5)), C(F("люди")), _side(scr_deadlines, "office", "focused", (0.9, 1.04), 0.4, [(S(F("сроки")), 0.06)], col="#ffb0a0")),
        (C(F("люди")), C(F("А", 2)), _side(lambda x, y, w, h, t, a: mk.scr_call(x, y, w, h, t, a, 4), "office", "smirk", (1.04, 0.94), -0.4,
                                          [(S(F("люди")), 0.05)])),
        (C(F("А", 2)), C(L(6)), _side(scr_home, "flat", "sad", (0.9, 1.04), 0.4, [(S(F("некому")), 0.06)], col="#ffd890")),
        (C(L(6)), C(F("при")), lambda t, a, b: face(t, a, b, "sad", (0.0, 0.4), "#ffd890", 0.14, z=(1.2, 1.0), punches=[(S(F("часто")), 0.05)],
                                                    place="flat", s=2.0, cy=670, dx=-1.0, jacket=1.0, head_drop=0.15 + 0.15 * math.sin(t * 2.4),
                                                    extra=sr.sweat(700, 520, t, 0.9))),
        (C(F("при")), C(F("Это")), lambda t, a, b: sofa_rest(t, a, b)),
        (C(F("Это")), C(F("это")), lazy_shot),
        (C(F("это")), C(L(7)), _side(scr_tank, "flat", "tired", (1.04, 0.94), -0.4, [(S(F("бак")), 0.07)], col="#ffb0a0")),
        (C(L(7)), C(F("Пятнадцать")), _side(scr_calendar, "flat", "focused", (0.9, 1.04), 0.4, [(S(F("встречу")), 0.06)], col="#a0ffc8")),
        (C(F("Пятнадцать")), C(F("как")), _side(lambda x, y, w, h, t, a: mk.timer_ring(x + w / 2, y + 470, 200, t, a + 0.1, 15 * 60, 30.0)
                                                 + txt(x + 44, y + 112, "Дом", 50, "#ffffff", 900, "start"), "flat", "smirk", (1.04, 0.94), -0.4,
                                                 [(S(F("минут", 2)), 0.05)], col="#a0ffc8")),
        (C(F("как")), C(F("с")), _side(lambda x, y, w, h, t, a: mk.scr_call(x, y, w, h, t, a, 1, "Созвон: дом", GREEN), "flat", "smirk",
                                         (0.9, 1.04), 0.4, [(S(F("созвон")), 0.06)])),
        (C(F("с")), C(L(8)), alarm_shot),
        (C(L(8)), C(F("Только")), mess_shot),
        (C(F("Только")), C(L(9)), sink_shot),
        (C(L(9)), C(L(10)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="flat", z=(0.94, 1.04), busy=True,
                                                    beats=(S(F("тоже")), S(F("держишься")), S(F("работе", 4))))),
        (C(L(10)), C(F("Хотя")), lambda t, a, b: face(t, a, b, "smirk", (0.3, -0.2), "#ffe2b0", 0.14, spk="k", z=(1.0, 1.14),
                                                     punches=[(S(F("Звезда")), 0.07)], place="kitchen", s=2.0, cy=740,
                                                     extra_back=rays(540, 600, t, GOLD, 0.12),
                                                     extra=gstar(760, 340, 80 * (1 + 0.2 * bump(t, S(F("Звезда")), 0.4)), 15 * math.sin(t * 5)))),
        (C(F("Хотя")), DURATION, lambda t, a, b: sink_shot(t, a, b, True)),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("звезда"): GOLD, F("посуды"): RED, F("холодильник"): RED, F("лучший"): GOLD, F("куртке"): ORANGE, F("потолок"): ORANGE,
        F("всё"): GREEN, F("ничего"): RED, F("сроки"): ORANGE, F("люди"): ORANGE, F("некому"): RED, F("лень"): RED, F("бак"): ORANGE,
        F("встречу"): GREEN, F("Пятнадцать"): GREEN, F("будильником"): GREEN, F("раковина"): GREEN, F("КОТ"): ORANGE, F("Звезда"): GOLD,
        F("пятнадцать"): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("НА РАБОТЕ ЗВЕЗДА", GOLD)], [("ДОМА ХАОС", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,),
                      y0=200, size=112, fit=900) + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def frame(t):
    sr.OFFICE[:] = ["9:00", "#ffffff"]
    sr.LAMP[0] = 1.0
    sr.MESS[0] = 1.0
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры к звезде на 0 с"), ("level_up", 0.3, "звезда поднимается"), ("typing", 0.05, "конфетти сыплется с 0 с"),
         ("fast_glitch", HOOK_HIT, "«звезда» — удар камерой"), ("riser", c[0] + 0.05, "интрига: пик на склейке «дома»"),
         ("swoosh", c[0], "склейка: гора посуды"), ("shock", S(F("посуды")), "посуда качается"),
         ("fast_whoosh", c[1], "склейка: холодильник распахнулся"), ("oof", S(F("холодильник")) + 0.15, "пусто"),
         ("swoosh_deep", c[2], "склейка: начальник"), ("level_up", S(F("лучший")), "«лучший» — звезда"), ("keyboard_soft", S(F("отделе")), "кивок"),
         ("fast_whoosh", c[3], "дома: Макс входит"), ("swoosh_deep", S(F("падает")) + 0.1, "падает на диван"), ("oof", S(F("падает")) + 0.4, "плюх"),
         ("swoosh", c[4], "ближе: сидит в куртке"), ("keyboard_soft", S(F("куртке")) + 0.05, "«в куртке»"),
         ("swoosh", c[5], "крупно: потолок"), ("typing", S(F("двадцать")), "минуты тикают"), ("keyboard_soft", S(F("потолок")), "20 мин"),
         ("fast_whoosh", c[6], "облачко офиса"), ("level_up", S(F("всё")), "«всё» — галочка"),
         ("swoosh", c[7], "облачко дома"), ("fast_glitch", S(F("ничего")), "«ничего» — крест"),
         ("swoosh_deep", c[8], "склейка: сроки"), ("keyboard_soft", c[8] + 0.15, "сроки пульсируют"), ("shock", S(F("сроки")) + 0.05, "«сроки»"),
         ("fast_whoosh", c[9], "склейка: люди на созвоне"), ("keyboard_soft", c[9] + 0.12, "лица созвона"),
         ("swoosh", c[10], "дома пусто"), ("oof", S(F("некому")), "«некому» — ноль"),
         ("swoosh_deep", c[11], "мягкий план"), ("fast_whoosh", c[12], "общий план: всё ещё на диване"), ("keyboard_soft", S(F("только")), "«и не только»"),
         ("fast_whoosh", c[13], "«ЛЕНЬ»"), ("fast_glitch", S(F("лень")) + 0.05, "«лень» зачёркнута"),
         ("swoosh", c[14], "бак"), ("typing", c[14] + 0.1, "стрелка падает"), ("shock", S(F("бак")), "«пустой бак»"),
         ("swoosh_deep", c[15], "календарь вечера"), ("level_up", S(F("встречу")) + 0.1, "встреча «Дом» влетает"),
         ("fast_whoosh", c[16], "таймер 15:00"), ("typing", c[16] + 0.12, "таймер пошёл"),
         ("swoosh", c[17], "созвон с собой"), ("keyboard_soft", S(F("созвон")), "«созвон»"),
         ("fast_whoosh", c[18], "будильник"), ("fast_glitch", S(F("будильником")) + 0.05, "будильник звенит"),
         ("swoosh_deep", c[19], "квартира в вещах"), ("shock", S(F("квартира")) + 0.05, "крест на всё"),
         ("fast_whoosh", c[20], "одна раковина"), ("riser", S(F("раковина")) + 0.2, "посуда тает: пик на «раковина»"),
         ("level_up", S(F("раковина")) + 0.5, "мойка сверкает"),
         ("swoosh", c[21], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("keyboard_soft", S(F("тоже")), "сердечки"), ("level_up", S(F("держишься")), "кот прыгает"), ("keyboard_soft", S(F("работе", 4)), "сердечки"),
         ("swoosh_deep", c[22], "«Звезда дома тоже»"), ("level_up", S(F("Звезда")) + 0.05, "звезда"),
         ("fast_whoosh", c[23], "чистая мойка"), ("keyboard_soft", S(F("пятнадцать")), "«пятнадцать»"),
         ("shock", T_END + 0.02, "якорь-петля «ДОМА ТОЖЕ ЗВЕЗДА»"), ("level_up", T_END + 0.25, "золотая строка")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
