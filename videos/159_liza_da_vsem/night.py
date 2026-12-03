"""Рилс 159 «Сказала да всем» — Лиза от первого лица (batch_20.md). frame(t) → SVG 1080×1920.

Хук: якорь «СКАЗАЛА «ДА» / ВСЕМ / УТОНУЛА» кеглем 110 с кадра 0; Лиза с телефоном, в чатах трёх проектов одна за
другой летят её «Да, конечно!», снизу поднимается вода, влёт hook_cam на «трём» (плашка «×3»). Дальше: вода по
горло и пузыри на «утонула»; сообщение коллеги «Лиз, поможешь с презентацией?»; крупно «Конечно!»; секундомер «1 сек»
против календаря месяца, который заливается делами; новые просьбы и один ответ «Посмотрю, скажу завтра»; ночью
половина карточек уходит со штампом «НЕ В ЭТОТ РАЗ»; «КОТ»; петля — тот же чат, теперь «Скажу завтра», вода ушла.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import liza_scenes as lz  # noqa: E402
import series as sr  # noqa: E402
from liza_scenes import GREEN, ORANGE, RED, PANEL, bump, clamp, ease_io, ease_out, pop, txt  # noqa: E402

sr.setup(HERE)
sr.SHAKE = 2.0
sr.JUMP_Z = 1.0                                # толчок-склейка сдвигом вбок, без отхода: Лиза не мельчает ниже 45 %
sr.JUMP_DX = 25                                # сдвиг толчка вдвое меньше: панель не подходит к краю
F = sr.find
L = sr.line_start
S, E = sr.S, sr.E
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("трём")) + 0.05, 3)
HY = 620                                   # центр головы Лизы под якорем: макушка ниже якоря, Лиза ≥ 45 % кадра
T_END = E(LAST) + 0.06


def C(i):
    return S(i) - 0.06


def yes_chat(t, t0, gap=0.42, reply="Да, конечно!", title="Проекты", col=GREEN, n=3):
    """Чат трёх проектов: просьба — и сразу её «Да, конечно!», три раза подряд с t0."""
    msgs = []
    asks = ["Возьмёшь сайт?", "Ведёшь запуск?", "Поможешь с отчётом?"]
    for k in range(n):
        msgs.append((t0 + k * gap, asks[k], False))
        msgs.append((t0 + k * gap + 0.18, reply, True))
    x, y, w, h = PANEL
    return lz.chat(x, y, w, h, t, msgs[-4:] if t > t0 + 2 * gap else msgs, title=title, col=col, buzz=0.4 * bump(t, t0 + 2 * gap, 0.3), name="yes")


def p_hook(t, t0, t1):
    """Кадр 0: Лиза тычет в телефон-панель, её «Да, конечно!» летят в три чата, снизу поднимается вода; на «трём» — «×3»."""
    tap = abs(math.sin(t * 12))
    lvl = 1500 - 330 * ease_out(clamp(t / 2.2))
    badge_a = clamp(pop(t, HOOK_HIT, 0.25))
    x, y, w, h = PANEL
    badge = (f'<g transform="translate({x + w - 70} {y + 180}) rotate(12) scale({1.5 - 0.5 * ease_out(badge_a):.3f})" opacity="{badge_a:.2f}">'
             f'<circle r="78" fill="{RED}"/>' + txt(0, 26, "×3", 76, "#ffffff", 900) + '</g>') if badge_a > 0 else ""
    o = [sr.defs(), lz.home(t), lz.dust(t, 1),
         lz.liza(262 + 6 * math.sin(t * 5), HY, 1.3, t, "smirk" if t < HOOK_HIT + 0.4 else "shock", "hands", look=(0.8, 0.3), seed=1.0,
                 shade=0.42, hands=[(-150, 430), (190 + 40 * tap, 330 - 50 * tap)], talk=lz.talk(t)),
         yes_chat(t, -0.3, 0.38), badge, lz.water(t, lvl, 1.0, 0.6)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, HY - 127 * 1.3 - 5)


def p_drown(t, t0, t1):
    """«за один день и утонула»: вода выше, пузыри, телефон дрожит; на «утонула» — волна накрывает по плечи."""
    tu = S(F("утонула"))
    lvl = 1170 - 230 * ease_io(clamp((t - t0) / max(0.2, tu - t0 + 0.2)))
    return lz.side(t, t0, t1, yes_chat(t, t0 - 2.0, 0.38), "home", "panic" if t > tu - 0.1 else "shock", (0.6, 0.2), (0.9, 1.02), 0.5,
                   [(tu, 0.06)], hero_y=620, fy=455, extra=lz.water(t, lvl, 1.0, 1.0) + sr.sweat(330, 470, t, 1.0))


def p_ask(t, t0, t1):
    """Коллега пишет: «Лиз, поможешь с презентацией?» — сообщение вылетает, телефон вибрирует; Лиза поднимает глаза."""
    x, y, w, h = PANEL
    ph = lz.chat(x, y, w, h, t, [(S(F("Лиз")) - 0.05, "Лиз, поможешь с презентацией?", False)], title="Катя", buzz=0.3 + bump(t, S(F("Лиз")), 0.5),
                 name="ask")
    return lz.side(t, t0, t1, ph, "home", "curious", (0.8, 0.2), (0.9, 1.02), 0.5, [(S(F("презентацией")), 0.05)], spk=False)


def p_sure(t, t0, t1):
    """«Конечно!» — крупно Лиза сияет, ответ «Конечно!» вылетает пузырём над плечом, искры."""
    tk = S(F("Конечно")) - 0.02
    sp = "".join(lz.sparkle(540 + 380 * math.cos(k * 1.05), 600 + 300 * math.sin(k * 1.05), 34, t, k) for k in range(6))
    burst = "".join(lz.heart(540 + (200 + 260 * ease_out(clamp((t - tk) / 0.6))) * math.cos(k * 0.9 + 0.3),
                             640 + (160 + 220 * ease_out(clamp((t - tk) / 0.6))) * math.sin(k * 0.9 + 0.3), 30, [GREEN, ORANGE, "#ff6fa8"][k % 3],
                             clamp(1.5 - (t - tk) / 0.6) * (t > tk)) for k in range(7))
    return lz.face(t, t0, t1, "smirk", (0.3, 0.1), "home", z=(0.96, 1.08), punches=[(S(F("Конечно")), 0.07)], extra_back=sp + burst, cy=700, dx=0.5)


def p_second(t, t0, t1):
    """«„Да“ говорится за секунду»: секундомер щёлкает «1 СЕК», стрелка делает оборот, вспышка."""
    x, y, w, h = PANEL
    ts = S(F("секунду"))
    u = ease_out(clamp((t - t0) / max(0.2, ts - t0)))
    ang = -90 + 360 * u
    cx, cy, r = x + w / 2, y + 470, 210
    o = [f'<rect data-ck="panel" data-n="watch" x="{x}" y="{y + 100}" width="{w}" height="{h - 200}" rx="40" fill="#1c2236"/>',
         f'<rect x="{cx - 34}" y="{cy - r - 70}" width="68" height="50" rx="12" fill="#c9ccd4"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0c0e16" stroke="#c9ccd4" stroke-width="18"/>',
         f'<path d="M{cx},{cy} L{cx + (r - 30) * math.cos(math.radians(ang)):.0f},{cy + (r - 30) * math.sin(math.radians(ang)):.0f}" '
         f'stroke="{ORANGE}" stroke-width="14" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="16" fill="{ORANGE}"/>']
    a = clamp(pop(t, ts, 0.25))
    o.append(f'<g opacity="{0.3 + 0.7 * a:.2f}" transform="translate({cx} {y + 880}) scale({1 + 0.15 * bump(t, ts, 0.4):.3f})">'
             + txt(0, 0, "1 СЕК", 110, GREEN, 900) + '</g>')
    return lz.side(t, t0, t1, "".join(o), "home", "smirk", (0.8, 0.1), (0.9, 1.02), 0.5, [(ts, 0.06)])


def p_month(t, t0, t1):
    """«А делать его потом месяц»: календарь месяца заливается оранжевыми делами клетка за клеткой."""
    x, y, w, h = PANEL
    tm = S(F("месяц"))
    cw = (w - 60) / 7
    o = [f'<rect data-ck="panel" data-n="cal" x="{x}" y="{y + 60}" width="{w}" height="{h - 120}" rx="34" fill="#f4efe2"/>',
         f'<rect x="{x}" y="{y + 60}" width="{w}" height="150" rx="34" fill="{RED}"/>', txt(x + w / 2, y + 162, "МЕСЯЦ", 72, "#ffffff", 900)]
    for k in range(35):
        cx_, cy_ = x + 30 + (k % 7) * cw, y + 260 + (k // 7) * (cw + 30)
        a = clamp((t - t0 - 0.03 * k) / 0.15) if t < tm else 1.0
        o.append(f'<rect x="{cx_ + 5:.0f}" y="{cy_:.0f}" width="{cw - 10:.0f}" height="{cw + 20:.0f}" rx="10" fill="#e3dccb"/>')
        if a > 0:
            col = [ORANGE, RED, "#3d5fe0"][k % 3]
            o.append(f'<rect x="{cx_ + 5:.0f}" y="{cy_ + (cw + 20) * (1 - a):.0f}" width="{cw - 10:.0f}" height="{(cw + 20) * a:.0f}" rx="10" fill="{col}" opacity=".85"/>')
    return lz.side(t, t0, t1, "".join(o), "home_eve", "tired", (0.8, 0.3), (1.02, 0.9), -0.5, [(tm, 0.06)], head_drop=0.2,
                   extra=sr.sweat(330, 470, t, 0.9))


def p_requests(t, t0, t1):
    """«Теперь на любую просьбу…»: просьбы сыплются одна за другой."""
    x, y, w, h = PANEL
    msgs = [(t0 + 0.1, "Поможешь?", False), (t0 + 0.45, "Возьмёшь проект?", False), (t0 + 0.8, "Сделаешь к пятнице?", False)]
    return lz.side(t, t0, t1, lz.chat(x, y, w, h, t, msgs, title="Просьбы", buzz=0.5 * bump(t, t0 + 0.8, 0.4), name="req"), "home_morn", "curious",
                   (0.8, 0.2), (0.9, 1.02), 0.5, [(S(F("просьбу")), 0.05)])


def p_answer(t, t0, t1):
    """«…отвечаю одинаково: посмотрю и скажу завтра»: один ответ уходит на все, галочки «прочитано», Лиза спокойна."""
    x, y, w, h = PANEL
    tp = S(F("посмотрю"))
    msgs = [(t0 - 1, "Сделаешь к пятнице?", False), (tp - 0.05, "Посмотрю и скажу завтра", True)]
    ph = lz.chat(x, y, w, h, t, msgs, title="Просьбы", col=GREEN, name="ans")
    if t < tp - 0.05:                                          # «печатает…»: три точки прыгают до ответа
        ph += "".join(f'<circle cx="{x + w - 150 + k * 46}" cy="{y + 560 - 18 * abs(math.sin(t * 9 + k * 0.8)):.0f}" r="16" fill="#9cc0ff"/>' for k in range(3))
    ticks = sr.check_mark(x + w - 70, y + h - 120, 34, clamp(pop(t, S(F("завтра")), 0.25)))
    return lz.side(t, t0, t1, ph + ticks, "home_morn", "smirk", (0.8, 0.2), (1.02, 0.9), -0.5, [(tp, 0.05), (S(F("завтра")), 0.05)],
                   pose="hands", hands=[(-150, 430), (190 + 30 * abs(math.sin(t * 9)) * (t < tp), 330)])


REQ = ["Презентация", "Квиз Пете", "Переезд Оли", "Запуск сайта"]


def cards(x, y, w, t, flip, out):
    """Карточки просьб: нечётные на flip сереют, на out уезжают вправо, штамп «НЕ В ЭТОТ РАЗ»; чётные — с зелёной галочкой."""
    o = []
    for k, it in enumerate(REQ):
        ry = y + 140 + k * 190
        gone = k % 2 == 1
        f = clamp((t - flip - 0.12 * (k // 2)) / 0.25) if gone else 0.0
        u = ease_io(clamp((t - out - 0.1 * (k // 2)) / 0.45)) if gone else 0.0
        fill = "#2f3446" if f > 0.5 else "#222a40"
        col = "#7a8096" if f > 0.5 else "#ffffff"
        o.append(f'<g transform="translate({600 * u:.0f} 0) rotate({12 * u + 2.5 * math.sin(t * 5 + k):.1f} {x + w / 2:.0f} {ry + 70})" opacity="{1 - 0.8 * u:.2f}">'
                 f'<rect x="{x + 20}" y="{ry}" width="{w - 40}" height="150" rx="28" fill="{fill}" stroke="{GREEN if not gone and t > out else "#3d4156"}" stroke-width="6"/>'
                 + txt(x + 50, ry + 94, it, 52, col, 900, "start") + '</g>')
        if not gone and t > out:
            o.append(sr.check_mark(x + w - 70, ry + 75, 30, clamp(pop(t, out + 0.2, 0.25))))
    return "".join(o)


def p_night(t, t0, t1):
    """«За ночь половина «конечно»…»: ночь, луна, карточки просьб; на «половина» половина сереет."""
    x, y, w, h = PANEL
    panel = f'<rect data-ck="panel" data-n="cards" x="{x}" y="{y + 20}" width="{w}" height="{h - 60}" rx="34" fill="#141826"/>' + cards(x, y, w, t, S(F("половина")), 1e9)
    return lz.side(t, t0, t1, panel, "home", "curious", (0.8, 0.2), (0.9, 1.02), 0.5, [(S(F("половина")), 0.06)])


def p_notnow(t, t0, t1):
    """«…превращается в «не в этот раз»»: серые карточки уезжают, штамп «НЕ В ЭТОТ РАЗ», остаются две с галочкой."""
    x, y, w, h = PANEL
    tn = S(F("не"))
    panel = (f'<rect data-ck="panel" data-n="cards2" x="{x}" y="{y + 20}" width="{w}" height="{h - 60}" rx="34" fill="#141826"/>'
             + cards(x, y, w, t, t0 - 1, tn - 0.1))
    a = clamp(pop(t, tn, 0.25))
    stamp = (f'<g opacity="{a:.2f}" transform="translate({x + w / 2} {y + h - 170}) rotate(-8) scale({1.4 - 0.4 * ease_out(a):.3f})">'
             f'<rect x="-250" y="-120" width="500" height="200" rx="24" fill="none" stroke="{RED}" stroke-width="10"/>'
             + txt(0, -36, "НЕ В ЭТОТ", 64, RED, 900) + txt(0, 44, "РАЗ", 64, RED, 900) + '</g>') if a > 0 else ""
    return lz.side(t, t0, t1, panel + stamp, "home_morn", "smirk", (0.8, 0.3), (1.02, 0.9), -0.5, [(tn, 0.06), (S(F("раз")), 0.04)])


def p_loop(t, t0, t1):
    """Петля: тот же чат, что в хуке, но ответ «Скажу завтра», вода ушла; Лиза улыбается и откладывает телефон."""
    x, y, w, h = PANEL
    ts = S(F("Скажу"))
    msgs = [(t0 + 0.05, "Лиз, поможешь с презентацией?", False), (ts - 0.05, "Скажу завтра", True)]
    ph = lz.chat(x, y, w, h, t, msgs, title="Катя", col=GREEN, buzz=0.2 + bump(t, t0 + 0.05, 0.5), name="loop")
    sp = "".join(lz.sparkle(x + 60 + 110 * k, y + h - 80 - 120 * (k % 2), 28, t, k * 1.3, "#c8ffdc") for k in range(5))
    lvl = 1360 + 400 * ease_out(clamp((t - t0) / 1.2))
    hands = [(-150 + 20 * math.sin(t * 5), 420), (190 + 30 * abs(math.sin(t * 8)) * (t < ts), 330)]
    return lz.side(t, t0, t1, ph + sp, "home", "smirk", (0.8, 0.2), (0.9, 1.02), -0.3, [(ts, 0.05), (S(F("завтра", 2)), 0.05)],
                   pose="hands", hands=hands, extra=lz.water(t, lvl, 1.0 - clamp((t - t0) / 1.2)) + sr.confetti(t, S(F("завтра", 2)), 60))


def _plan():
    return [
        (0.0, C(F("за"))), (C(F("за")), C(L(2))), (C(L(2)), C(L(3))), (C(L(3)), C(L(4))), (C(L(4)), C(F("А"))),
        (C(F("А")), C(L(5))), (C(L(5)), C(F("отвечаю"))), (C(F("отвечаю")), C(L(6))), (C(L(6)), C(F("превращается"))),
        (C(F("превращается")), C(L(7))), (C(L(7)), C(L(8))), (C(L(8)), DURATION)]


FNS = [p_hook, p_drown, p_ask, p_sure, p_second, p_month, p_requests, p_answer, p_night, p_notnow,
       lambda t, a, b: lz.kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), "home", beats=(S(F("соглашаешься")), S(F("думаешь")))), p_loop]
PLAN = [(a, b, fn) for (a, b), fn in zip(_plan(), FNS)]
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("да"): GREEN, F("трём"): ORANGE, F("утонула"): RED, F("презентацией"): ORANGE, F("Конечно"): GREEN, F("секунду"): GREEN,
        F("месяц"): RED, F("одинаково"): ORANGE, F("завтра"): GREEN, F("половина"): ORANGE, F("раз"): RED, F("КОТ"): ORANGE,
        F("думаешь"): GREEN, F("завтра", 2): GREEN}
SUBS = lz.no_solo(sr.chunks(DURATION, KEYS, solo=True))


def overlay(t):
    return sr.anchor(t, [[("СКАЗАЛА «ДА»", "#ffffff")], [("ВСЕМ", ORANGE)], [("УТОНУЛА", RED)]], E(sr.line_end(1)),
                     hits=(HOOK_HIT,), y0=156, size=110, dy=110)


JUMPS = sr.jump_cuts(PLAN)
JUMPS.pop(1, None)                                                   # под якорем хука толчок-отход уводил бы Лизу ниже 45 %
JUMPS[len(PLAN) - 2] = [S(F("тоже")) - 0.06, S(F("быстрее")) - 0.06]
JUMPS[len(PLAN) - 1] = [S(F("Скажу")) - 0.06]
_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay, JUMPS)
T_ANCHOR = E(sr.line_end(1)) + 0.2


def frame(t):
    """Под якорем хука тряска камеры слабее: макушка Лизы не заходит под якорь и не опускается ниже 45 % кадра."""
    sr.SHAKE = 1.3 if t < T_ANCHOR else 2.6 - 0.6 * max([0.0] + [min(1.0, (t - a + 0.3) / 0.3, (b + 0.3 - t) / 0.3)
                                                        for a, b in [(24.4, 25.2)]])
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("typing", 0.05, "«Да, конечно!» летит в чат"), ("keyboard_soft", 0.5, "второе «да»"),
         ("keyboard_soft", 0.9, "третье «да»"), ("fast_glitch", HOOK_HIT, "«трём» — удар камерой, «×3»"),
         ("riser", S(F("утонула")), "интрига с 0 с: пик на «утонула»"),
         ("swoosh", c[0], "склейка: вода выше"), ("oof", S(F("утонула")) + 0.05, "волна накрыла"),
         ("fast_whoosh", c[1], "склейка: сообщение Кати"), ("keyboard_soft", S(F("Лиз")), "телефон вибрирует"),
         ("swoosh", c[2], "крупно: «Конечно!»"), ("level_up", S(F("Конечно")), "пузырь «Конечно!»"),
         ("swoosh_deep", c[3], "секундомер"), ("typing", c[3] + 0.15, "стрелка бежит"), ("shock", S(F("секунду")), "«1 сек»"),
         ("fast_whoosh", c[4], "календарь месяца"), ("typing", c[4] + 0.2, "клетки заливаются"), ("oof", S(F("месяц")), "«месяц»"),
         ("swoosh", c[5], "утро: просьбы"), ("keyboard_soft", c[5] + 0.15, "просьба"), ("keyboard_soft", c[5] + 0.5, "просьба"),
         ("fast_glitch", c[5] + 0.85, "третья просьба, вибрация"),
         ("fast_whoosh", c[6], "склейка: ответ"), ("typing", S(F("посмотрю")) - 0.1, "ответ печатается"), ("level_up", S(F("завтра")), "отправлено"),
         ("swoosh_deep", c[7], "ночь, карточки"), ("fast_glitch", S(F("половина")), "половина сереет"),
         ("swoosh", c[8], "склейка: карточки уезжают"), ("fast_whoosh", S(F("не")) - 0.1, "серые улетают"), ("shock", S(F("не")), "штамп «НЕ В ЭТОТ РАЗ»"),
         ("level_up", S(F("раз")) + 0.2, "две оставшиеся с галочкой"),
         ("swoosh", c[9], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("swoosh", S(F("тоже")) - 0.06, "толчок камеры"), ("level_up", S(F("соглашаешься")) + 0.1, "сердечки всплывают"),
         ("fast_whoosh", S(F("быстрее")) - 0.06, "толчок камеры"), ("keyboard_soft", S(F("думаешь")), "кот запрыгнул"),
         ("fast_whoosh", c[10], "петля: тот же чат"), ("keyboard_soft", c[10] + 0.1, "сообщение Кати"), ("typing", S(F("Скажу")) - 0.1, "«Скажу завтра»"),
         ("level_up", S(F("завтра", 2)), "отправлено, конфетти")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
