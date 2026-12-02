"""Рилс 143 «Никита. Часть 3 — Неделя до врача» (формат части 1). Сценарий — videos/nikita_common/series_2_4.md,
дословно; общее — videos/nikita_common/series.py. frame(t) → SVG 1080×1920.

Хук: якорь «НЕДЕЛЯ / БЕЗ ОПОЗДАНИЙ?» кеглем 110 с кадра 0 до конца первой фразы; Никита решительно сжимает кулаки перед
календарём на 7 дней, влёт hook_cam (правила 28–29), удар на «ни разу». Дальше по дням: ПН — 9 будильников смахнуты,
крест; один будильник на шкафу и бег через комнату; ВТ — ключи, крючок у двери; телефон в кроссовок; ПТ — офис, 8:55
зелёным, галочки ВТ–ПТ; «КОТ»; понедельник — дверь кабинета; «ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» → «ЧАСТЬ 4 — РАЗГОВОР».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, cam, clamp, defs, dust, ease_io, ease_out, face, nikita,  # noqa: E402
                    pop, prog, rays, side, txt)

sr.setup(HERE)
sr.DUST_K = 3.6                 # больше пылинок в утреннем свете (части 2 — 2,6): движение над субтитрами ≥ 6
sr.JUMP_Z, sr.JUMP_DX = 0.86, 70     # отход на склейке внутри плана заметнее, чем в части 2
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 1.7, 0.5, 0.22         # рука оператора и наезд плана сильнее, чем в части 2
sr.OFFICE[:] = ["8:55", GREEN]
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 2.6, 2)
HOOK_HIT = round(S(F("разу")) + 0.05, 3)


def C(i):
    return S(i) - 0.06


def week(t, marks, pops=None, x=200, y=980, w=680):
    return '<g data-ck="panel" data-n="weekp">' + sr.week_strip(x, y, w, t, marks, pops=pops) + '</g>'


def p_hook(t, t0, t1):
    """Никита сжимает кулаки перед календарём на неделю; на «ни разу» — кулак вверх."""
    s, cy = 1.45, 650
    up = ease_out(prog(t, HOOK_HIT - 0.15, 0.25))
    hl = int(clamp(t / max(0.1, S(F("решил")))) * 6.99)
    o = [defs(), sr.bedroom(t, True), dust(t, 22, 1, "#ffd8b0", 0.75),
         nikita(540, cy, s, t, "focused" if t < HOOK_HIT else "smirk", "hands", look=(0.0, 0.2), seed=2.0, shade=0.4,
                hands=[(-190, 330 + 12 * math.sin(t * 9)), (190, 330 - 320 * up)]),
         week(t, [None] * 7),
         f'<rect x="{200 + 680 / 7 * hl + 6:.0f}" y="1046" width="{680 / 7 - 12:.0f}" height="{680 / 7 - 12:.0f}" rx="16" fill="none" stroke="{ORANGE}" stroke-width="10"/>']
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def p_alarms(t, t0, t1):
    """«Понедельник. Девять будильников.»: телефон, будильники смахиваются один за другим."""
    def scr(x, y, w, h):
        return sr.scr_alarms(x, y, w, h, (t - t0) * 0.9)
    return side(t, t0, t1, scr, "morning", "sleepy", (0.8, 0.4), (0.82, 1.04), 0.4, [(S(F("будильников")), 0.05)], glow=1.0)


def p_overslept(t, t0, t1):
    """«Проспал.»: Никита в панике крупно, в календаре на ПН встаёт красный крест."""
    tx = S(F("Проспал")) + 0.1
    return face(t, t0, t1, "panic", (0.0, 0.7), "#cfe0ff", 0.12, z=(1.08, 1.0), punches=[(tx, 0.07)], place="morning",
                extra=week(t, ["x"] + [None] * 6, pops=[tx] + [None] * 6) + sr.sweat(700, 380, t, 1.1), s=1.9, cy=640, dx=-0.5), \
        {"flash": 0.35 * bump(t, tx, 0.5)}


def wardrobe(x, y, t, clock=0.0, ring=0.0):
    o = [f'<rect x="{x}" y="{y}" width="300" height="760" rx="12" fill="#3d2a24"/><rect x="{x + 148}" y="{y + 20}" width="6" height="720" fill="#24160f"/>'
         f'<circle cx="{x + 128}" cy="{y + 380}" r="10" fill="#d9b36a"/><circle cx="{x + 174}" cy="{y + 380}" r="10" fill="#d9b36a"/>']
    if clock > 0:
        o.append(sr.alarm_clock(x + 150, y - 90 + 200 * (1 - ease_out(clamp(clock))), 0.8, t, ring=ring))
    return "".join(o)


def p_place(t, t0, t1):
    """«Тогда он поставил один будильник»: Никита ставит будильник на шкаф у дальней стены."""
    put = clamp((t - S(F("поставил"))) / 0.35)
    o = [defs(), sr.bedroom(t, True), dust(t, 18, 3, "#ffd8b0", 0.75), wardrobe(700, 520, t, clock=max(0.01, put)),
         nikita(380, 600, 1.35, t, "focused", "hands", look=(0.8, -0.5), seed=3.0, shade=0.4, hands=[(-130, 400), (220 + 60 * put, 50 - 60 * put)])]
    if t >= S(F("один")):
        a = clamp(pop(t, S(F("один")), 0.25))
        o.append(f'<g data-ck="label" data-n="one" transform="translate(850 300) scale({a:.2f})"><circle r="70" fill="{ORANGE}" stroke="#070b18" stroke-width="8"/>'
                 + txt(0, 32, "1", 92, "#ffffff", 900) + '</g>')
    return cam("".join(o), t, t0, t1, 0.9, 1.06, fx=560, fy=640, dx=0.6, punches=[(S(F("один")), 0.05)], zmin=0.16)


def p_run(t, t0, t1):
    """«Но на другом конце комнаты»: будильник звенит на шкафу, Никита бежит через всю комнату."""
    u = prog(t, t0, t1 - t0)
    hx = 340 + 250 * ease_io(u)
    o = [defs(), sr.bedroom(t, True), dust(t, 18, 24, "#ffd8b0", 0.75), sr.speed_lines(t, -100, 1180, 300, 1300, 9, a=0.25, seed=4),
         wardrobe(740, 520, t, clock=1.0, ring=1.0 - clamp((u - 0.85) / 0.15)),
         nikita(hx, 620, 1.3, t, "panic", "walk", look=(0.8, -0.3), seed=4.0, walk=t * 2.6, shade=0.4), sr.sweat(hx + 140, 450, t, 1.0)]
    return cam("".join(o), t, t0, t1, 1.04, 0.9, fx=560, fy=640, dx=1, punches=[(S(F("конце")), 0.05)], sy=640)


def p_tuesday(t, t0, t1):
    """«Вторник. Встал.»: Никита у двери в куртке, на ВТ встаёт зелёная галочка."""
    tv = S(F("Встал"))
    return face(t, t0, t1, "smirk", (0.0, 0.2), GREEN, 0.1, z=(1.12, 0.98), punches=[(tv, 0.05)], place="hall", extra_back=rays(540, 600, t, GREEN, 0.07),
                extra=week(t, ["x", "v"] + [None] * 5, pops=[None, tv + 0.05] + [None] * 5), s=1.9, cy=640, dx=0.5, jacket=1.0)


def p_pockets(t, t0, t1):
    """«Но ключи…»: хлопает по карманам — пусто, над головой вопросы."""
    pat = math.sin(t * 22) * 30
    o = []
    for k, (x, y) in enumerate([(820, 300), (220, 330), (900, 560)]):
        a = clamp(pop(t, t0 + 0.12 + k * 0.15, 0.25))
        if a > 0:
            o.append(f'<g transform="translate({x} {y + 8 * math.sin(t * 6 + k)}) scale({a:.2f})">' +
                     txt(0, 0, "?", 140, RED, 900, extra='stroke="#070b18" stroke-width="10" paint-order="stroke"') + '</g>')
    return face(t, t0, t1, "panic", (0.0, 0.6), "#cfe0ff", 0.1, z=(1.0, 1.16), punches=[(S(F("ключи")), 0.06)], place="hall",
                extra_back=rays(540, 600, t, RED, 0.06),
                extra="".join(o), s=1.7, cy=640, dx=-0.5, pose="hands",
                hands=[(-170, 470 + pat), (170, 470 - pat)], jacket=1.0)


def hammer(x, y, t, t_hits):
    ang = -50
    for th in t_hits:
        if th - 0.2 <= t < th + 0.12:
            u = (t - th + 0.2) / 0.32
            ang = -50 + 60 * math.sin(math.pi * min(1, u * 1.6)) if u < 0.62 else 10 - 60 * (u - 0.62) / 0.38
    return (f'<g transform="translate({x} {y}) rotate({ang:.1f})"><rect x="-10" y="0" width="20" height="200" rx="8" fill="#8a5a3a"/>'
            f'<rect x="-60" y="-30" width="120" height="50" rx="8" fill="#9aa6b8"/></g>')


def p_hook_nail(t, t0, t1):
    """«Он вбил у двери крючок»: Никита молотком прибивает крючок у двери."""
    hits = [S(F("вбил")) + 0.1, S(F("двери")) + 0.05, S(F("крючок")) + 0.1]
    o = [defs(), sr.hallway(t, door=0.0), rays(640, 640, t, ORANGE, 0.06), dust(t, 22, 21, "#ffd890", 0.7), sr.key_hook(640, 640, 1.2, t, hung=0.0),
         nikita(330, 600, 1.3, t, "focused", "hands", look=(0.9, 0.2), seed=5.0, shade=0.45, hands=[(-120, 420), (190, 90)]),
         hammer(600, 560, t, hits)]
    for th in hits:
        b = bump(t, th + 0.08, 0.3)
        if b > 0:
            o.append(f'<circle cx="640" cy="640" r="{40 + 120 * (1 - b):.0f}" fill="none" stroke="{ORANGE}" stroke-width="10" opacity="{b:.2f}"/>')
    return cam("".join(o), t, t0, t1, 1.0, 1.14, fx=520, fy=620, dx=0.6, punches=[(h, 0.035) for h in hits], sy=620)


def p_keys_live(t, t0, t1):
    """«Ключи живут только там»: ключи прилетают на крючок, зелёная галочка."""
    th = S(F("Ключи"))
    ok = S(F("там"))
    o = [defs(), sr.hallway(t), rays(660, 680, t, GREEN, 0.04 + 0.06 * clamp(t - S(F("там")))), dust(t, 22, 22, "#ffd890", 0.7), sr.key_hook(640, 600, 1.4, t, hung=clamp((t - th) / 0.35), glow=0.6 * bump(t, ok, 0.6) + 0.2),
         nikita(300, 600, 1.3, t, "smirk", "hands", look=(0.9, 0.0), seed=6.0, shade=0.45, hands=[(-120, 420), (200, 120 + 100 * clamp((t - th) / 0.3))]),
         sr.check_mark(850, 420, 80, clamp(pop(t, ok, 0.3)))]
    return cam("".join(o), t, t0, t1, 1.1, 0.94, fx=520, fy=620, dx=-0.5, punches=[(ok, 0.05)], sy=620)


def sneaker(x, y, s=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><path d="M-150,40 Q-150,-30 -90,-40 L-20,-90 Q20,-100 40,-60 L60,-20 Q150,-10 160,30 '
            f'L160,60 L-150,60 Z" fill="#e8edf3"/><rect x="-150" y="48" width="310" height="22" rx="10" fill="#d64545"/>'
            f'<path d="M-40,-60 l60,10 M-55,-40 l60,10 M-70,-20 l60,10" stroke="#9aa6b8" stroke-width="8" stroke-linecap="round"/></g>')


def p_shoe(t, t0, t1, morning=False):
    """«Телефон в обувь с вечера»: вечер, телефон падает в кроссовок. «Без него из дома не уйдёшь»: утро, нога в кроссовке
    — телефон на месте, Никита улыбается."""
    o = [defs(), sr.hallway(t, door=0.0), rays(700, 1100, t, "#9cc0ff", 0.06), dust(t, 22, 23, "#ffd890", 0.7)]
    if not morning:
        o.append('<rect x="-1500" y="-1500" width="4080" height="4400" fill="#000" opacity=".25"/>')
        drop = ease_io(clamp((t - S(F("обувь")) + 0.25) / 0.4))
        px, py = 700, 620 + 440 * drop
        o.append(nikita(300, 620, 1.3, t, "focused", "hands", look=(0.8, 0.8), seed=7.0, shade=0.5, hands=[(-120, 420), (260, 30 + 120 * min(1, drop * 3))]))
        o.append(sneaker(720, 1150, 1.3))
        o.append(f'<g transform="translate({px} {py:.0f}) rotate({60 * drop:.0f})"><circle r="120" fill="url(#scr)"/>'
                 f'<rect x="-46" y="-80" width="92" height="160" rx="16" fill="#0c0e16" stroke="#9cc0ff" stroke-width="6"/></g>')
        o.append(sneaker(720, 1150, 1.3).replace('fill="#e8edf3"/>', 'fill="#e8edf3" opacity="0"/>', 1) if False else "")
        o.append('<path d="M570,1150 L870,1150 L880,1200 L560,1200 Z" fill="#e8edf3"/>' if drop > 0.95 else "")
        return cam("".join(o), t, t0, t1, 1.06, 1.0, fx=560, fy=700, dx=0.5, punches=[(S(F("вечера")), 0.04)], sy=700)
    got = clamp((t - S(F("уйдёшь")) + 0.3) / 0.3)
    o.append(nikita(420, 600, 1.3, t, "smirk" if got > 0.5 else "curious", "hands", look=(0.5, 0.6), seed=8.0, shade=0.45, jacket=1.0,
                    hands=[(-140, 420), (190, 420 - 260 * got)]))
    o.append(sneaker(700, 1160, 1.3))
    if got > 0:
        o.append(f'<g transform="translate(690 {660 - 40 * got:.0f}) scale({got:.2f})"><circle r="140" fill="url(#gglow)"/>'
                 f'<rect x="-46" y="-80" width="92" height="160" rx="16" fill="#0c0e16" stroke="{GREEN}" stroke-width="6"/></g>')
    return cam("".join(o), t, t0, t1, 1.12, 0.98, fx=540, fy=700, dx=-0.5, punches=[(S(F("уйдёшь")), 0.05)], sy=700)


def p_friday(t, t0, t1):
    """«Пятница. Пришёл на пять минут раньше.»: офис, часы 8:55 зелёным, галочки ВТ–ПТ."""
    tg = S(F("раньше"))
    col = GREEN if t >= S(F("пять")) else "#ffffff"
    clock = "8:55" if t >= S(F("пять")) else "8:5" + str(int(t * 7) % 5)
    pops = [None, None, None, t0 + 0.1, tg] + [None, None]
    o = [defs(), sr.office(t, clock, col), dust(t, 22, 4),
         nikita(300 + 6 * math.sin(t * 4), 600, 1.3, t, "shock" if t < tg else "smirk", "stand", look=(0.8, -0.6), seed=9.0, shade=0.4, talk=sr.talk(t, "k")),
         f'<g transform="translate(500 840) scale(0.6)">' + sr.week_strip(0, 0, 800, t, ["x", "v", "v", "v", "v", None, None], pops=pops) + '</g>']
    if t >= S(F("пять")):
        o.insert(2, rays(790, 220, t, GREEN, 0.12))
        o.append(f'<circle cx="790" cy="220" r="{240 * (0.8 + 0.2 * math.sin(t * 6)):.0f}" fill="url(#gglow)" opacity=".8"/>')
    return cam("".join(o), t, t0, t1, 0.84, 1.02, fx=540, fy=700, dx=0.4, punches=[(S(F("пять")), 0.05), (tg, 0.04)], zmin=0.16)


def p_me(t, t0, t1):
    """«Это вообще я?»: крупно, Никита не верит себе, зелёные лучи."""
    return face(t, t0, t1, "wide", (0.0, 0.0), GREEN, 0.14, spk="k", z=(1.0, 0.98), punches=[(S(F("я")), 0.07)], place="office",
                extra_back=rays(540, 600, t, GREEN, 0.12), s=2.9, cy=720)


def corridor(t, door=0.0):
    """Коридор поликлиники: дверь кабинета с зелёным крестом, лавка, лампа."""
    o = ['<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#cwall)"/>', sr.wall_light(), sr.decor(t, "doctor"),
         '<rect x="-1500" y="1180" width="4080" height="900" fill="#0d1e2b"/>',
         '<rect x="560" y="330" width="380" height="860" fill="#e9f3f6"/>',
         f'<rect x="560" y="330" width="{380 * (1 - 0.8 * door):.0f}" height="860" fill="#9fb8c4" stroke="#0a1a26" stroke-width="10"/>',
         f'<circle cx="{560 + 380 * (1 - 0.8 * door) - 40:.0f}" cy="780" r="16" fill="#d9b36a"/>',
         '<rect x="550" y="320" width="400" height="880" fill="none" stroke="#0a1a26" stroke-width="20"/>',
         f'<g transform="translate(750 240)"><circle r="70" fill="#0d1e2b"/><rect x="-14" y="-44" width="28" height="88" rx="6" fill="{GREEN}"/>'
         f'<rect x="-44" y="-14" width="88" height="28" rx="6" fill="{GREEN}"/></g>',
         '<rect x="-100" y="1000" width="420" height="40" rx="10" fill="#6b4a36"/><rect x="-60" y="1040" width="20" height="140" fill="#4a3226"/>'
         '<rect x="260" y="1040" width="20" height="140" fill="#4a3226"/>']
    return "".join(o)


def p_door(t, t0, t1):
    """«А в понедельник Никита пошёл к врачу»: Никита идёт к двери кабинета, дверь приоткрывается, свет."""
    u = prog(t, t0, t1 - t0)
    hx = 300 + 140 * ease_io(u)
    op = clamp((t - S(F("врачу"))) / 0.5)
    o = [defs(), corridor(t, door=op), rays(760, 760, t, GREEN, 0.06 + 0.12 * op), dust(t, 22, 8, "#e9f3f6", 0.7),
         nikita(hx, 620, 1.3, t, "curious", "walk", look=(0.8, -0.2), seed=10.0, walk=t * 1.6, shade=0.45),
         f'<g transform="translate(140 1010) scale(0.62)">' + sr.week_strip(0, 0, 800, t, ["rec"] + [None] * 6, pops=[S(F("понедельник")) + 0.1] + [None] * 6) + '</g>']
    return cam("".join(o), t, t0, t1, 0.9, 1.05, fx=560, fy=700, dx=0.6, punches=[(S(F("врачу")), 0.05)], zmin=0.15)


def p_end(t, t0, t1, last=False):
    s, cy = 2.3, 830
    top = cy - 92 * s * 1.5
    o = [defs(), corridor(t, 0.6), '<rect x="-1500" y="-1500" width="4080" height="4400" fill="#000" opacity=".45"/>',
         f'<circle cx="820" cy="700" r="{520 + 40 * math.sin(t * 5):.0f}" fill="url(#gglow)"/>', rays(760, 700, t, GREEN, 0.15), dust(t, 22, 25, "#e9f3f6", 0.7),
         nikita(470, cy, s, t, "curious" if not last else "focused", "stand", look=(0.7, -0.2), seed=12.0, light=(GREEN, 0.12), shade=0.6)]
    return cam("".join(o), t, t0, t1, 1.0, 1.15, fx=470, fy=top, dx=0.6 if last else -0.6, punches=[(t0 + 0.05, 0.05)], sy=top + 6)


def _plan():
    return [
        (0.0, C(F("решил")), p_hook),
        (C(F("решил")), C(L(2)), lambda t, a, b: face(t, a, b, "angry", (0.0, 0.0), ORANGE, 0.12, z=(1.12, 1.0), punches=[(HOOK_HIT, 0.07)],
                                                       place="morning", extra_back=rays(540, 620, t, ORANGE, 0.14) + sr.speed_lines(t, -100, 1180, 200, 1300, 8, a=0.2, seed=2, vert=True), s=2.3, cy=820, dx=-0.5)),
        (C(L(2)), C(F("Проспал")), p_alarms),
        (C(F("Проспал")), C(L(3)), p_overslept),
        (C(L(3)), C(F("Но")), p_place),
        (C(F("Но")), C(L(4)), p_run),
        (C(L(4)), C(F("Но", 2)), p_tuesday),
        (C(F("Но", 2)), C(L(5)), p_pockets),
        (C(L(5)), C(F("Ключи")), p_hook_nail),
        (C(F("Ключи")), C(L(6)), p_keys_live),
        (C(L(6)), C(F("Без")), p_shoe),
        (C(F("Без")), C(L(7)), lambda t, a, b: p_shoe(t, a, b, True)),
        (C(L(7)), C(F("Это")), p_friday),
        (C(F("Это")), C(L(8)), p_me),
        (C(L(8)), C(F("взять")), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")))),
        (C(F("взять")), C(L(9)), lambda t, a, b: face(t, a, b, "smirk", (0.6, 0.4), "#cfe0ff", 0.14, z=(1.16, 1.0), punches=[(S(F("приём")), 0.05)],
                                                      extra=f'<g transform="translate(0 {200 * (1 - ease_out(clamp((t - a - 0.05) / 0.3))) + 18 * abs(math.sin(t * 7)):.0f})">' + sr.cat(640, 1030, 0.8, t, look=-1) + '</g>' + sr.key_hook(700, 420, 1.0, t, 1.0), s=1.6, cx=380, cy=660,
                                                      extra_back=rays(700, 900, t, ORANGE, 0.08))),
        (C(L(9)), E(LAST) + 0.06, p_door),
        (E(LAST) + 0.06, E(LAST) + 1.3, p_end),
        (E(LAST) + 1.3, DURATION, lambda t, a, b: p_end(t, a, b, True)),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Неделя"): ORANGE, F("разу"): RED, F("Девять"): ORANGE, F("Проспал"): RED, F("один"): ORANGE, F("конце"): ORANGE,
        F("Встал"): GREEN, F("ключи"): RED, F("крючок"): ORANGE, F("там"): GREEN, F("обувь"): ORANGE, F("уйдёшь"): GREEN,
        F("раньше"): GREEN, F("я"): ORANGE, F("КОТ"): ORANGE, F("приём"): GREEN, F("врачу"): GREEN}
SUBS = sr.chunks(DURATION, KEYS)


def overlay(t):
    return (sr.anchor(t, [[("НЕДЕЛЯ ", ORANGE), ("БЕЗ", "#ffffff")], [("ОПОЗДАНИЙ?", "#ffffff")]], E(sr.line_end(1)), hits=(HOOK_HIT,), y0=200, size=110)
            + sr.final_text(t, PLAN[-2][0], PLAN[-1][0], "ЧАСТЬ 4", "РАЗГОВОР"))


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры к Никите перед календарём"), ("riser", HOOK_HIT, "интрига с 0 с: пик на «ни разу»"),
         ("keyboard_soft", 0.4, "рамка дня ползёт по календарю"), ("keyboard_soft", 0.9, "рамка дня — следующий день"),
         ("fast_glitch", HOOK_HIT, "«ни разу» — кулак вверх, удар камерой"),
         ("swoosh", c[0], "склейка: лицо крупно"), ("fast_whoosh", c[1], "склейка: понедельник, будильники"),
         ("keyboard_soft", c[1] + 0.25, "будильник смахнут"), ("keyboard_soft", c[1] + 0.55, "будильник смахнут"),
         ("keyboard_soft", c[1] + 0.85, "будильник смахнут"), ("swoosh_deep", c[2], "склейка: проспал"),
         ("shock", S(F("Проспал")) + 0.1, "«Проспал» — красный крест на ПН"), ("fast_whoosh", c[3], "склейка: один будильник"),
         ("oof", S(F("поставил")) + 0.3, "будильник встал на шкаф"), ("swoosh", c[4], "склейка: бег через комнату"),
         ("typing", c[4] + 0.15, "топот через комнату"), ("fast_glitch", S(F("конце")), "«конце» — будильник звенит"),
         ("swoosh_deep", c[5], "склейка: вторник"), ("level_up", S(F("Встал")) + 0.05, "«Встал» — галочка ВТ"),
         ("fast_whoosh", c[6], "хлопает по карманам"), ("oof", S(F("ключи")), "«ключи» — пусто"),
         ("swoosh", c[7], "склейка: молоток"), ("fast_glitch", S(F("вбил")) + 0.18, "удар молотка"), ("fast_glitch", S(F("двери")) + 0.13, "удар молотка"),
         ("shock", S(F("крючок")) + 0.18, "удар: крючок вбит"), ("fast_whoosh", c[8], "ключи летят на крючок"),
         ("keyboard_soft", S(F("Ключи")) + 0.3, "ключи повисли"), ("level_up", S(F("там")), "«там» — зелёная галочка"),
         ("swoosh_deep", c[9], "вечер: телефон к кроссовку"), ("oof", S(F("обувь")) + 0.15, "телефон падает в кроссовок"),
         ("swoosh", c[10], "утро: кроссовок"), ("level_up", S(F("уйдёшь")), "телефон нашёлся"),
         ("fast_whoosh", c[11], "склейка: офис, пятница"), ("keyboard_soft", S(F("пять")), "часы 8:55 зелёным"),
         ("level_up", S(F("раньше")), "«раньше» — галочка ПТ"), ("swoosh_deep", c[12], "крупно: «это вообще я?»"),
         ("fast_glitch", S(F("я")), "«я?» — удар камерой"), ("swoosh", c[13], "склейка на комментарии"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("fast_whoosh", c[14], "кот рядом с Никитой"),
         ("level_up", S(F("приём")), "«приём» — свет"), ("swoosh_deep", c[15], "коридор поликлиники"),
         ("typing", c[15] + 0.2, "шаги по коридору"), ("riser", S(F("врачу")), "интрига: пик на «врачу»"),
         ("oof", S(F("врачу")) + 0.1, "дверь кабинета открывается"),
         ("swoosh_deep", c[16], "затемнение"), ("typing", c[16] + 0.1, "«ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» печатается"),
         ("shock", c[17], "удар: «ЧАСТЬ 4»"), ("swoosh", c[17] + 0.3, "«РАЗГОВОР»")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
