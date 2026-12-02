"""Рилс 144 «Никита. Часть 4 — Разговор» (формат части 1, финал сериала). Сценарий — videos/nikita_common/series_2_4.md,
дословно; общее — videos/nikita_common/series.py. frame(t) → SVG 1080×1920.

Хук: якорь «КАБИНЕТ / ВРАЧА» кеглем 120 с кадра 0 до конца первой фразы; Никита крупно слева с блокнотом, врач за столом
справа; влёт hook_cam (правила 28–29), удар на «врачу». Дальше: врач кивает, «ЛЕНИВЫЙ» трескается и рассыпается, офис —
разговор с начальником, «10:00» и зелёная галочка на «Попробуем», утренняя улица (один будильник, ключи на крючке), «КОТ»,
Никита машет — «КОНЕЦ ИСТОРИИ».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, cam, clamp, defs, dust, ease_io, ease_out, face, nikita,  # noqa: E402
                    pop, prog, ptext, rays, side, txt)

sr.setup(HERE)
sr.OFFICE_X = 710
sr.DUST_K = 3.6
sr.JUMP_Z, sr.JUMP_DX = 0.86, 70
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 1.8, 0.5, 0.22
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 2.4, 2)
HOOK_HIT = round(S(F("врачу")) + 0.1, 3)
ITEMS = ["Опоздания", "Ключи", "Телефон", "Сто вкладок"]


def C(i):
    return S(i) - 0.06


def two_shot(t, t0, t1, who="doctor", place="doctor", mood="curious", look=(0.8, -0.1), spk=None, wtalk=None, nod=0.0,
             z=(0.9, 1.04), dx=0.4, punches=(), extra="", extra_back="", hx=280, hero_pose="stand", hands=None):
    """Никита крупно слева (≥ 45 % кадра), второй персонаж за столом справа. Часы офиса: «9:00», после «десять» —
    «10:00» оранжевым, после «Попробуем» — зелёным."""
    sr.OFFICE[:] = (["10:00", GREEN] if t >= S(F("Попробуем")) + 0.15 else ["10:00", ORANGE] if t >= S(F("десять")) - 0.05 else ["9:00", "#ffffff"])
    o = [defs(), sr.place_bg(t, place), extra_back or rays(820, 620, t, GREEN if place == "doctor" else "#9cc0ff", 0.07), dust(t, 26, int(t0 * 7), "#e9f3f6" if place == "doctor" else "#cfe0ff", 0.75),
         sr.person(820, 640, 1.05, t, who, talk_=sr.talk(t, wtalk) if wtalk else 0.0, nod=nod, look=-1.0, seed=3.0),
         sr.desk(1060, 560, 1300, monitor=(880, 220) if who == "boss" else None, t=t),
         nikita(hx + 6 * math.sin(t * 4.3), 600, 1.3, t, mood, hero_pose, look=look, seed=t0, shade=0.45, talk=sr.talk(t, spk) if spk else 0.0,
                hands=hands), extra]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=dx, punches=punches, sy=700, zmin=0.24)


def p_hook(t, t0, t1):
    """Никита с блокнотом в руках у стола врача, врач напротив поднимает взгляд."""
    s, cy = 1.45, 640
    nb = (f'<g transform="translate(470 820) rotate({-8 + 3 * math.sin(t * 3):.1f})"><rect x="-10" y="-150" width="250" height="300" rx="16" fill="#f4efe2"/>'
          f'<rect x="-10" y="-150" width="22" height="300" rx="8" fill="#e0574a"/>'
          + "".join(f'<rect x="30" y="{-110 + k * 60}" width="{170 - (k % 2) * 50}" height="16" rx="8" fill="#24304f" opacity=".7"/>' for k in range(4)) + '</g>')
    o = [defs(), sr.doctor_room(t), dust(t, 20, 1, "#e9f3f6", 0.7),
         sr.person(860, 600, 1.0, t, "doctor", nod=0.4 * bump(t, HOOK_HIT, 0.5), look=-1.0, seed=2.0), sr.desk(1040, 620, 1300),
         nikita(330, cy, s, t, "focused", "hands", look=(0.8, 0.1), seed=2.0, shade=0.4, hands=[(-120, 420), (150, 250)]), nb]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def p_list(t, t0, t1):
    """«всё, что записал за неделю»: блокнот крупно справа, пункты недели отмечаются по очереди."""
    tk = [S(F("всё")), S(F("записал")), S(F("за")), S(F("неделю"))]

    def shown(k):
        return 1.0 if k < 2 else (t - tk[k]) / 0.4
    nb = sr.notebook(450, 330, 540, 860, t, ITEMS, shown, title="НЕДЕЛЯ:")
    ticks = "".join(sr.check_mark(930, 540 + 96 * k, 30, clamp(pop(t, tk[k] + 0.1, 0.25))) for k in range(4))
    o = [defs(), sr.doctor_room(t), dust(t, 20, 2, "#e9f3f6", 0.7),
         nikita(262 + 5 * math.sin(t * 5), 600, 1.3, t, "focused", "hands", look=(0.8, 0.4), seed=4.0, shade=0.45, talk=0.0,
                hands=[(-120, 420), (190, 330)]), nb, ticks]
    return cam("".join(o), t, t0, t1, 0.86, 1.0, fx=540, fy=700, dx=0.3, punches=[(S(F("неделю")), 0.04)], zmin=0.16)


def p_lazy(t, t0, t1, crack=False):
    """«Но впервые Никиту не назвали ленивым»: над головой «ЛЕНИВЫЙ»; на «ленивым» оно трескается и рассыпается."""
    tc = S(F("ленивым")) - 0.1
    mood = "sad" if not crack else ("smirk" if t > tc + 0.5 else "curious")
    lw = sr.lazy_word(560, 470, t, "crack" if crack else "show", tc, 104)
    return face(t, t0, t1, mood, (0.0, -0.6), GREEN if crack else "#cfe0ff", 0.12, z=(1.12, 1.0), punches=[(tc + 0.3, 0.06)] if crack else [],
                place="doctor", extra=lw, extra_back=rays(540, 700, t, GREEN if crack else RED, 0.1 * clamp((t - tc) / 0.4) if crack else 0.06), s=1.9, cy=800, dx=0.4)


def scr_visits(x, y, w, h, t, t0):
    """«Не за одну встречу»: запись — несколько визитов отмечаются по очереди."""
    o = [ptext(x + 30, y + 150, w - 60, "Приёмы", 56, "#ffffff", 900, "middle")[0]]
    for k, lab in enumerate(["1 встреча", "2 встреча", "3 встреча"]):
        ty = y + 290 + k * 170
        a = clamp(pop(t, t0 + 0.1 + k * 0.22, 0.25))
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 30}" y="{ty - 70}" width="{w - 60}" height="140" rx="28" fill="#183a30"/>'
                 + sr.check_mark(x + 96, ty, 38, a) + ptext(x + 155, ty + 16, w - 210, lab, 46, "#ffffff", 800)[0] + '</g>')
    return "".join(o)


def p_boss_enter(t, t0, t1):
    """«Потом был разговор с начальником»: офис, Никита входит, начальник за столом поднимает голову."""
    u = prog(t, t0, 0.8)
    return two_shot(t, t0, t1, "boss", "office", "focused", (0.8, -0.1), hx=230 + 60 * ease_out(u), hero_pose="walk" if u < 1 else "stand",
                    z=(1.04, 0.9), dx=-0.6, punches=[(S(F("начальником")), 0.05)],
                    extra=sr.speed_lines(t, -100, 1100, 300, 1200, 6, a=0.18 * (1 - u), seed=3))


def p_talk(t, t0, t1, mood, extra="", z=(0.9, 1.04), dx=0.4, punches=(), col=ORANGE):
    return two_shot(t, t0, t1, "boss", "office", mood, (0.8, -0.1), spk="k", z=z, dx=dx, punches=punches, extra=extra,
                    extra_back=rays(300, 600, t, col, 0.08),
                    hero_pose="hands", hands=[(-150, 420), (200, 260 + 40 * math.sin(t * 6))])


def ten(t):
    """«в десять?»: вспышка вокруг часов, когда на них встаёт 10:00."""
    b = bump(t, S(F("десять")) - 0.05, 0.5)
    return f'<circle cx="710" cy="220" r="{160 + 120 * b:.0f}" fill="url(#oglow)" opacity="{b:.2f}"/>' if b > 0 else ""


def p_ok(t, t0, t1):
    """«Попробуем.»: начальник кивает, над ним зелёная галочка, Никита выдыхает."""
    tk = S(F("Попробуем"))
    return two_shot(t, t0, t1, "boss", "office", "smirk" if t > tk + 0.3 else "curious", (0.8, -0.1), wtalk="b",
                    nod=0.7 * abs(math.sin(math.pi * clamp((t - tk) / 0.6) * 2)), z=(1.04, 0.9), dx=-0.5, punches=[(tk + 0.2, 0.06)],
                    extra=sr.check_mark(820, 330, 80, clamp(pop(t, tk + 0.15, 0.3))), extra_back=rays(820, 500, t, GREEN, 0.1 * clamp((t - tk) / 0.3)))


def p_street(t, t0, t1, icons=False):
    """Утренняя улица: Никита идёт, улица плывёт; icons — у головы один будильник и ключи на крючке."""
    o = [defs(), sr.street(t, (t - t0) * 1.8 + t0), dust(t, 26, int(t0), "#ffe7b0", 0.75),
         nikita(480, 600, 1.35, t, "smirk", "walk", look=(0.6, -0.2), seed=8.0, walk=t * 1.8, shade=0.3, light=("#ffe7b0", 0.1))]
    if icons:
        a = clamp(pop(t, S(F("перестал")) - 0.1, 0.3))
        b = clamp(pop(t, S(F("воевать")), 0.3))
        if a > 0:
            o.append(f'<g transform="translate(850 380) scale({a:.2f})"><circle r="110" fill="#f4efe2" opacity=".9"/></g>' + sr.alarm_clock(850, 390, 0.7 * a, t))
        if b > 0:
            o.append(f'<g transform="translate(220 400) scale({b:.2f})"><circle r="110" fill="#f4efe2" opacity=".9"/></g>' + sr.key_hook(200, 330, 0.9 * b, t, 1.0))
    return cam("".join(o), t, t0, t1, 0.92, 1.06, fx=520, fy=700, dx=0.4 if icons else -0.4, punches=[(S(F("собой")), 0.05)] if icons else [],
               zmin=0.14)


def p_wave(t, t0, t1, cat=False, last=False):
    """Финал: Никита машет зрителю на утренней улице; кот рядом."""
    wv = 50 * math.sin(t * 9)
    o = [defs(), sr.street(t, 0.9 * t), dust(t, 26, 31, "#ffe7b0", 0.75), rays(540, 520, t, ORANGE, 0.12),
         nikita(440, 640 + (130 if last else 0), 1.5, t, "smirk", "hands", look=(0.2, 0.0), seed=9.0, shade=0.3, light=("#ffe7b0", 0.1),
                hands=[(-150, 420), (230 + wv, -60 + 0.3 * wv)])]
    if cat:
        a = clamp(pop(t, t0 + 0.1, 0.4))
        o.append(f'<g transform="translate(0 {220 * (1 - a) + 16 * abs(math.sin(t * 7)) * a:.0f})">' + sr.cat(760, 1060, 0.75, t, look=-1) + '</g>')
    o.append(sr.confetti(t, S(L(9)) - 0.1, n=90))
    if last:
        o.append('<rect x="-1500" y="-1500" width="4080" height="4400" fill="#000" opacity=".35"/>')
    return cam("".join(o), t, t0, t1, 1.0 if not last else 1.06, 1.1 if not last else 1.0, fx=480, fy=560, dx=0.4 if not last else -0.4,
               punches=[(t0 + 0.05, 0.05)], sy=560, zmin=0.1)


def _plan():
    return [
        (0.0, C(F("всё")), p_hook),
        (C(F("всё")), C(L(2)), p_list),
        (C(L(2)), C(F("Давайте")), lambda t, a, b: two_shot(t, a, b, "doctor", "doctor", "curious", wtalk="d", punches=[(S(F("пришли")), 0.04)])),
        (C(F("Давайте")), C(L(3)), lambda t, a, b: two_shot(t, a, b, "doctor", "doctor", "smirk", wtalk="d", nod=0.5 + 0.5 * math.sin(t * 5),
                                                             z=(1.04, 0.9), dx=-0.5, punches=[(S(F("спокойно")), 0.05)])),
        (C(L(3)), C(F("Но")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_visits(x, y, w, h, t, a), "doctor", "curious", (0.8, 0.3),
                                                   (1.0, 0.84), 0.4, [(S(F("встречу")), 0.04)], glow=0.9, col=GREEN)),
        (C(F("Но")), C(F("назвали")), p_lazy),
        (C(F("назвали")), C(L(4)), lambda t, a, b: p_lazy(t, a, b, True)),
        (C(L(4)), C(L(5)), p_boss_enter),
        (C(L(5)), C(F("Я")), lambda t, a, b: p_talk(t, a, b, "sad", punches=[(S(F("опозданиями")), 0.04)], col=RED)),
        (C(F("Я")), C(F("Можно")), lambda t, a, b: p_talk(t, a, b, "focused", z=(1.04, 0.9), dx=-0.5, punches=[(S(F("работаю")), 0.04)], col=GREEN)),
        (C(F("Можно")), C(L(6)), lambda t, a, b: p_talk(t, a, b, "curious", extra=ten(t), punches=[(S(F("десять")), 0.05)])),
        (C(L(6)), C(L(7)), p_ok),
        (C(L(7)), C(F("Он")), p_street),
        (C(F("Он")), C(L(8)), lambda t, a, b: p_street(t, a, b, True)),
        (C(L(8)), C(F("перестать")), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), z=(1.0, 0.84))),
        (C(F("перестать")), C(L(9)), lambda t, a, b: face(t, a, b, "smirk", (0.6, 0.4), "#cfe0ff", 0.14, z=(1.08, 1.0),
                                                          punches=[(S(F("собой", 2)), 0.05)], extra=sr.cat(640, 1030, 0.8, t, look=-1),
                                                          extra_back=rays(700, 900, t, ORANGE, 0.08), s=1.6, cx=380, cy=660, dx=-0.4)),
        (C(L(9)), C(F("Чью")), p_wave),
        (C(F("Чью")), E(LAST) + 0.06, lambda t, a, b: p_wave(t, a, b, cat=True)),
        (E(LAST) + 0.06, E(LAST) + 1.1, lambda t, a, b: p_wave(t, a, b, cat=True)),
        (E(LAST) + 1.1, DURATION, lambda t, a, b: p_wave(t, a, b, cat=True, last=True)),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("врачу"): ORANGE, F("неделю"): ORANGE, F("спокойно"): GREEN, F("одну"): ORANGE, F("впервые"): GREEN, F("ленивым"): RED,
        F("начальником"): ORANGE, F("трудно"): RED, F("работаю"): GREEN, F("десять"): ORANGE, F("Попробуем"): GREEN,
        F("другим"): ORANGE, F("воевать"): RED, F("КОТ"): ORANGE, F("воевать", 2): RED, F("Никиты"): ORANGE, F("следующей"): ORANGE}
SUBS = sr.chunks(DURATION, KEYS)


def overlay(t):
    return (sr.anchor(t, [[("КАБИНЕТ", "#ffffff")], [("ВРАЧА", ORANGE)]], E(sr.line_end(1)), hits=(HOOK_HIT,), y0=200, size=120)
            + sr.final_text(t, PLAN[-1][0], PLAN[-1][0], "КОНЕЦ", "ИСТОРИИ", cont=False))


frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры в кабинет врача на 0 с"), ("riser", HOOK_HIT + 0.4, "интрига с 0 с: пик после «врачу»"),
         ("keyboard_soft", 0.4, "страница блокнота"), ("fast_glitch", HOOK_HIT, "«врачу» — удар камерой"),
         ("swoosh", c[0], "склейка: блокнот крупно"), ("typing", S(F("записал")), "пункт отмечен"), ("level_up", S(F("неделю")) + 0.1, "все пункты недели"),
         ("fast_whoosh", c[1], "склейка: врач говорит"), ("keyboard_soft", S(F("пришли")), "врач откладывает ручку"),
         ("swoosh", c[2], "ближе: врач кивает"), ("level_up", S(F("спокойно")), "«спокойно» — Никита выдыхает"),
         ("swoosh_deep", c[3], "склейка: приёмы"), ("keyboard_soft", c[3] + 0.15, "встреча 1"), ("keyboard_soft", c[3] + 0.37, "встреча 2"),
         ("keyboard_soft", c[3] + 0.59, "встреча 3"), ("fast_whoosh", c[4], "склейка: «ЛЕНИВЫЙ» над головой"),
         ("oof", S(F("впервые")), "«впервые»"), ("swoosh", c[5], "ближе"), ("shock", S(F("ленивым")) + 0.1, "«ЛЕНИВЫЙ» трескается"),
         ("fast_glitch", S(F("ленивым")) + 0.4, "буквы рассыпаются"),
         ("swoosh_deep", c[6], "офис: Никита входит"), ("typing", c[6] + 0.1, "шаги"), ("keyboard_soft", S(F("начальником")), "начальник поднимает голову"),
         ("fast_whoosh", c[7], "склейка: «мне трудно»"), ("oof", S(F("опозданиями")), "трудно сказать"),
         ("swoosh", c[8], "склейка: «я работаю»"), ("level_up", S(F("работаю")), "«работаю»"),
         ("fast_whoosh", c[9], "склейка: просьба"), ("fast_glitch", S(F("десять")), "«10:00» встаёт"), ("riser", S(F("Попробуем")), "пауза перед ответом: пик на «Попробуем»"),
         ("swoosh_deep", c[10], "склейка: ответ начальника"), ("level_up", S(F("Попробуем")) + 0.15, "зелёная галочка"),
         ("fast_whoosh", c[11], "утро, улица"), ("typing", c[11] + 0.2, "шаги по улице"), ("swoosh", c[12], "ближе: один будильник"),
         ("keyboard_soft", S(F("перестал")), "будильник у головы"), ("keyboard_soft", S(F("воевать")) + 0.05, "ключи на крючке"),
         ("level_up", S(F("собой")), "«с собой» — свет"),
         ("swoosh_deep", c[13], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("fast_whoosh", c[14], "кот рядом"), ("level_up", S(F("собой", 2)), "«с собой»"),
         ("swoosh", c[15], "Никита машет"), ("oof", S(F("Никиты")), "«Никиты» — улыбка"),
         ("fast_whoosh", c[16], "кот запрыгивает"), ("riser", S(F("следующей")) + 0.3, "вопрос зрителю: пик на «следующей»"),
         ("keyboard_soft", S(F("следующей")), "вопрос"), ("swoosh", c[17], "финальный план"),
         ("shock", c[18], "удар: «КОНЕЦ ИСТОРИИ»"), ("swoosh_deep", c[18] + 0.35, "затемнение")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
