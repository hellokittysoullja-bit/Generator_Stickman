"""Рилс 145 «40 задач, 0 главных» — Макс, самостоятельная история для достигаторов (формат «Никиты»: ночь, интерфейсы,
три голоса). Реплики — episode.py; общее — videos/nikita_common/ (series.py, max_kit.py). frame(t) → SVG 1080×1920.

Хук: якорь «40 ЗАДАЧ / 0 ГЛАВНЫХ» кеглем 116 с кадра 0; Макс бешено тычет в список, галочки летят, счётчик 1 → 40,
внизу серая нетронутая строка «ПРОЕКТ»; влёт hook_cam, удар на «главное». Дальше: склейки по словам (почта, созвон,
отчёт, созвон), офис ночью — часы крутятся до 21:40, «ПРОЕКТ 0 мин» красным, Макс гасит лампу; утром список снова
растёт; две шкалы; замок на почте и таймер 25:00; шкала проекта обгоняет месяц; «КОТ»; Макс смахивает «Задачу 41» —
и якорь возвращается: «40 ЗАДАЧ / 1 ГЛАВНАЯ».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
import max_kit as mk  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, cam, clamp, defs, dust, ease_io, ease_out, face, maks,  # noqa: E402
                    pop, prog, ptext, rays, side, txt)

sr.setup(HERE)
sr.HERO = maks
sr.DUST_K, sr.DUST_R = 1.6, (7, 10, 14)          # пылинки как в части 1 «Никиты» (142–144 читались снегом)
sr.JUMP_Z, sr.JUMP_DX = 0.9, 30
sr.PH, sr.SIDE_X, sr.SIDE_ZMIN, sr.OFFICE_X = (450, 300, 480, 1040), 290, 0.12, 640
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 1.8, 0.5, 0.1     # отход не мельчит Макса: ≥ 45 % кадра
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("главное")) + 0.1, 3)
T_END = E(LAST) + 0.06                         # с этого момента — якорь-петля «40 ЗАДАЧ / 1 ГЛАВНАЯ»


def C(i):
    return S(i) - 0.06


def tap_hands(t, k=1.0):
    """Кисти тычут в экран справа (Макс закрывает задачи)."""
    return [(-140, 430), (230 + 40 * k * abs(math.sin(t * 13)), 250 - 50 * k * abs(math.sin(t * 13)))]


def p_hook(t, t0, t1):
    """Кадр 0: Макс крупно слева бешено тычет в список, галочки летят, счётчик 1 → 40, строка «ПРОЕКТ» серая."""
    s, cy = 1.42, 660
    done = 1 + 39 * clamp(t / (HOOK_HIT - 0.05)) ** 0.85
    x, y, w, h = 430, 530, 530, 820
    pan = mk.scr_tasks(x, y, w, h, t, done)
    o = [defs(), sr.place_bg(t, "office"), dust(t, 20, 1),
         maks(300, cy, s, t, "focused" if t < HOOK_HIT else "sad", "hands", look=(0.9, 0.3), seed=2.0, shade=0.4,
              hands=[(-130, 420), (190 + 30 * abs(math.sin(t * 14)), 220 - 40 * abs(math.sin(t * 14)))]),
         sr.phone(x, y, w, h, t, pan, glow=0.8, name="tasks"),
         sr.sweat(470, cy - 120, t, 0.9)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def tasks_side(t, t0, t1, done, mood, project=0.0, red=0.0, place="office", z=(0.9, 1.04), dx=0.4, punches=(), spk=None, extra="",
               hands=None, notif=None, col="#9cc0ff", extra_back="", ph=None):
    def scr(x, y, w, h):
        o = mk.scr_tasks(x, y, w, h, t, done(t) if callable(done) else done, project=project(t) if callable(project) else project,
                         project_red=red)
        if notif:
            o += mk.notif(x + 24, y + 170, w - 48, t, *notif)
        return o
    return side(t, t0, t1, scr, place, mood, (0.8, 0.3), z, dx, punches, glow=0.8, spk=spk, extra=extra,
                pose="hands" if hands else "stand", hands=hands, col=col, extra_back=extra_back, ph=ph)


def scr_report(x, y, w, h, t, t0):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Отчёт", 50, "#ffffff", 900, "start")]
    for k in range(5):
        hh = 140 + 90 * ((k * 37) % 5)
        a = ease_out(clamp((t - t0 - 0.05 * k) / 0.3))
        bx = x + 60 + k * (w - 120) / 5
        o.append(f'<rect x="{bx:.0f}" y="{y + h - 260 - hh * a:.0f}" width="{(w - 120) / 5 - 18:.0f}" height="{hh * a:.0f}" rx="12" '
                 f'fill="{[GREEN, ORANGE, "#3d5fe0", GREEN, RED][k]}"/>')
    o.append(f'<rect x="{x + 40}" y="{y + h - 256}" width="{w - 80}" height="8" fill="#4a4f66"/>')
    for k in range(3):
        o.append(f'<rect x="{x + 50}" y="{y + 190 + k * 50}" width="{w - 140 - k * 90}" height="20" rx="10" fill="#3d4156"/>')
    return "".join(o)


def scr_timesheet(x, y, w, h, t, t0):
    """Табель дня: «Почта 3 ч», «Созвоны 5 ч», «Отчёты 4 ч», затем «ПРОЕКТ 0 мин» красным, пульсирует."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Сегодня", 50, "#ffffff", 900, "start")]
    rows = [("Почта", "3 ч"), ("Созвоны", "5 ч"), ("Отчёты", "4 ч")]
    for k, (a_, b_) in enumerate(rows):
        a = clamp(pop(t, t0 + 0.08 * k, 0.2))
        ry = y + 190 + k * 140
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="120" rx="26" fill="#222a40"/>'
                 + txt(x + 60, ry + 78, a_, 50, "#ffffff", 800, "start") + txt(x + w - 60, ry + 78, b_, 54, GREEN, 900, "end") + '</g>')
    a = clamp(pop(t, S(F("Ноль")), 0.3))
    ry = y + 190 + 3 * 140 + 30
    pulse = 0.5 + 0.5 * math.sin(t * 12)
    sc = 1 + 0.12 * bump(t, S(F("Ноль")) + 0.05, 0.4)
    o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {ry + 80}) scale({sc:.3f}) translate({-x - w / 2:.0f} {-ry - 80})">'
             f'<rect x="{x + 24}" y="{ry}" width="{w - 48}" height="160" rx="30" fill="#3a1a22" stroke="{RED}" stroke-width="{6 + 6 * pulse:.1f}"/>'
             + txt(x + 50, ry + 98, "ПРОЕКТ", 50, RED, 900, "start") + txt(x + w - 50, ry + 98, "0 мин", 50, RED, 900, "end") + '</g>')
    return "".join(o)


def scr_lanes(x, y, w, h, t, t0, focus):
    """Две шкалы: мелкие — галочки вспыхивают все сразу; главная — дорожка до далёкого флажка «через месяц»."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Галочки", 50, "#ffffff", 900, "start")]
    a0 = 1.0 if focus == 0 else 0.45
    o.append(f'<g opacity="{a0:.2f}">' + mk.lane(x + 40, y + 260, w - 80, t, "Мелкие: сразу", GREEN, 5) + '</g>')
    a1 = clamp(pop(t, t0 + 0.05, 0.3)) if focus == 1 else 0.45
    scroll = (t - t0) * 260 if focus == 1 else 0.0
    o.append(f'<g opacity="{a1:.2f}">' + mk.lane(x + 40, y + 560, w - 80, t, "Главная:", ORANGE, 0, flag=True, scroll=scroll) + '</g>')
    if focus == 1:
        b = clamp(pop(t, S(F("месяц")), 0.3))
        o.append(f'<g opacity="{b:.2f}">' + txt(x + w - 60, y + 720, "через месяц", 48, ORANGE, 900, "end") + '</g>')
        dot = x + 70 + 60 * math.sin(t * 2.0) ** 2
        o.append(f'<circle cx="{dot:.0f}" cy="{y + 607}" r="22" fill="#ffffff"/>')
    return "".join(o)


def scr_timer(x, y, w, h, t, t0):
    """Утро: таймер 25:00 убывает, почта под замком, строка «ПРОЕКТ» зеленеет полосой."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "Утро", 50, "#ffffff", 900, "start"),
         mk.timer_ring(x + w / 2, y + 400, 190, t, S(F("Двадцать")) + 0.1)]
    ry = y + 650
    g = clamp((t - t0) / max(0.1, E(sr.line_end(7)) - t0))
    o.append(f'<rect x="{x + 24}" y="{ry}" width="{w - 48}" height="130" rx="28" fill="#183a30" stroke="{GREEN}" stroke-width="6"/>'
             f'<rect x="{x + 24}" y="{ry}" width="{(w - 48) * (0.15 + 0.85 * g):.0f}" height="130" rx="28" fill="{GREEN}" opacity=".35"/>'
             + txt(x + 60, ry + 86, "ПРОЕКТ", 56, GREEN, 900, "start"))
    a = clamp(pop(t, S(F("почты")), 0.3))
    o.append(f'<g opacity="{0.5 + 0.5 * a:.2f}"><rect x="{x + 24}" y="{ry + 150}" width="{w - 48}" height="100" rx="24" fill="#262a36"/>'
             + mk.envelope(x + 90, ry + 200, 0.5) + txt(x + 150, ry + 216, "Почта", 46, "#7a8096", 800, "start")
             + f'<g transform="translate({x + w - 80} {ry + 196}) scale({0.5 + 0.12 * bump(t, S(F("почты")), 0.4):.3f}) translate({-x - w + 80} {-ry - 196})">'
             + mk.padlock(x + w - 80, ry + 196, 1.0, 1.0) + '</g></g>')
    return "".join(o)


def scr_bars(x, y, w, h, t, t0):
    """Шкала проекта: «месяц до» — короткая серая, «эта неделя» — зелёная растёт и обгоняет."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, "ПРОЕКТ", 50, GREEN, 900, "start")]
    bw = w - 100
    o.append(txt(x + 50, y + 260, "Месяц до", 46, "#9aa0b6", 800, "start")
             + f'<rect x="{x + 50}" y="{y + 290}" width="{bw * 0.22:.0f}" height="70" rx="18" fill="#4a4f66"/>')
    g = ease_io(clamp((t - S(F("сдвинулся"))) / 1.0))
    o.append(txt(x + 50, y + 470, "Эта неделя", 46, "#ffffff", 800, "start")
             + f'<rect x="{x + 50}" y="{y + 500}" width="{bw * (0.08 + 0.8 * g):.0f}" height="70" rx="18" fill="{GREEN}"/>')
    if g > 0.3:
        o.append(f'<path d="M{x + 50 + bw * 0.22:.0f},{y + 280} L{x + 50 + bw * 0.22:.0f},{y + 590}" stroke="#ffffff" stroke-width="6" stroke-dasharray="14 10" opacity=".7"/>')
    o.append(sr.check_mark(x + w - 90, y + 720, 60, clamp(pop(t, S(F("больше")), 0.3))))
    return "".join(o)


def lamp_shot(t, t0, t1):
    """«Завтра точно начну»: ночной офис, Макс у стола тянется к лампе; на «начну» свет гаснет."""
    toff = S(F("начну")) + 0.05
    on = 1.0 - clamp((t - toff) / 0.12)
    sr.LAMP[0] = 0.15 + 0.85 * on
    reach = ease_io(clamp((t - t0) / max(0.2, toff - t0)))
    o = [defs(), sr.place_bg(t, "office_night"), dust(t, 18, 9, "#ffe2b0", 0.6), sr.desk(1100, 400, 1500),
         mk.desk_lamp(820, 1100, 1.1, t, on),
         maks(330, 600, 1.38, t, "tired", "hands", look=(0.9, 0.0), seed=5.0, shade=0.55, talk=sr.talk(t, "k"),
              hands=[(-130, 420), (180 + 180 * reach, 300 + 60 * reach)], light=("#ffd890", 0.12 * on))]
    if on < 1:
        o.append(f'<rect x="-1500" y="-1500" width="4080" height="4400" fill="#02040c" opacity="{0.5 * (1 - on):.2f}"/>')
    return cam("".join(o), t, t0, t1, 0.94, 1.12, fx=520, fy=700, dx=0.4, punches=[(toff, 0.06)], zmin=0.18)


def clock_shot(t, t0, t1):
    """«Двенадцать часов»: ночной офис, часы на стене крутятся 9:00 → 21:40 и встают красным; Макс без сил."""
    u = ease_io(clamp((t - t0) / 0.9))
    mins = int(9 * 60 + u * (12 * 60 + 40))
    sr.CLOCK[0] = False
    sr.LAMP[0] = 1.0
    ck = (f'<g transform="translate(0 {6 * math.sin(t * 40) * (1 - u):.1f})"><rect data-ck="panel" data-n="wallclock" x="380" y="240" width="300" height="140" rx="26" '
          f'fill="#0c0e16" stroke="#3a4a80" stroke-width="8"/>' + txt(530, 342, f"{mins // 60}:{mins % 60:02d}", 92, RED if u >= 1 else "#ffffff", 900) + '</g>')
    return face(t, t0, t1, "tired", (0.6, -0.7), "#ffd890", 0.1, z=(1.04, 1.16), punches=[(S(F("часов")), 0.05)], place="office_night",
                s=2.0, cx=440, cy=710, dx=0.4, extra=sr.sweat(560, 640, t, 0.8), extra_back=ck)


def lazy_project(t, t0, t1):
    """«ради которого его наняли»: над Максом серая строка-пропуск «ПРОЕКТ» с пунктиром — висит и не тронута."""
    sr.OFFICE[:] = ["21:40", RED]
    a = clamp(pop(t, t0 + 0.05, 0.3))
    y = 300 + 10 * math.sin(t * 3)
    lab = (f'<g data-ck="label" data-n="proj" opacity="{a:.2f}"><rect x="290" y="{y - 100:.0f}" width="500" height="140" rx="30" fill="#262a36" '
           f'stroke="#7a8096" stroke-width="8" stroke-dasharray="20 14"/>' + txt(540, y + 2, "ПРОЕКТ", 90, "#7a8096", 900) + '</g>')
    return face(t, t0, t1, "sad", (0.0, -0.6), "#ffd890", 0.1, z=(1.12, 1.0), punches=[(S(F("наняли")), 0.05)], place="office_night",
                extra=lab, s=2.0, cy=700, dx=-0.4)


def flood_face(t, t0, t1):
    """«сорок задач»: у головы Макса со всех сторон влетают карточки задач (без букв), он в панике."""
    o = []
    for k in range(10):
        st = t0 + 0.05 * k
        u = clamp((t - st) / 0.5)
        if u <= 0:
            continue
        ang = k * 2.4
        r0, r1 = 900, 520 + 60 * (k % 3)
        rr = r0 + (r1 - r0) * ease_out(u)
        x, y = 540 + rr * math.cos(ang), 760 + 0.7 * rr * math.sin(ang)
        o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({(k * 23) % 40 - 20 + 8 * math.sin(t * 5 + k):.0f})">'
                 f'<rect x="-110" y="-46" width="220" height="92" rx="20" fill="#2c3350" stroke="#9cc0ff" stroke-width="5"/>'
                 f'<rect x="-86" y="-18" width="36" height="36" rx="8" fill="none" stroke="#7a8096" stroke-width="5"/>'
                 f'<rect x="-36" y="-10" width="{120 - (k * 17) % 50}" height="16" rx="8" fill="#7a8096"/></g>')
    return face(t, t0, t1, "panic", (0.0, 0.0), "#cfe0ff", 0.12, z=(1.0, 1.18), punches=[(S(F("задач", 2)), 0.06)], place="office",
                extra="".join(o), s=2.0, cy=710, dx=0.4)


def final_anchor(t):
    """Петля: в конце якорь возвращается — «40 ЗАДАЧ / 1 ГЛАВНАЯ»."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.25 - 0.25 * ease_out(a) + 0.02 * math.sin(t * 6)
    rows = [f'<text x="540" y="210" font-family="Onest" font-weight="900" font-size="116" text-anchor="middle" {sr.ST}><tspan fill="#ffffff">40 ЗАДАЧ</tspan></text>',
            f'<text x="540" y="345" font-family="Onest" font-weight="900" font-size="116" text-anchor="middle" {sr.ST}><tspan fill="{GREEN}">1 ГЛАВНАЯ</tspan></text>']
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 270) scale({sc:.3f}) translate(-540 -270)">'
            + "".join(rows) + '</g>')


def p_swipe(t, t0, t1):
    """«Подождёт»: Макс смахивает уведомление «Задача 41»; список 40/40, «ПРОЕКТ» зелёный."""
    ts = S(F("Подождёт"))
    sw = ease_io(clamp((t - ts) / 0.3))
    hands = [(-140, 430), (200 + 160 * sw, 200 - 30 * math.sin(math.pi * sw))]
    return tasks_side(t, t0, t1, 40, "smirk" if t > ts else "curious", project=1.0, z=(1.04, 0.94), dx=-0.4, punches=[(ts + 0.1, 0.05)],
                      spk="k", hands=hands, notif=("Задача 41", S(F("Сорок", 2)), ts + 0.1), ph=(450, 420, 480, 920))


def _plan():
    return [
        (0.0, C(F("опять")), p_hook),
        (C(F("опять")), E(F("начал")) - 0.04, lambda t, a, b: tasks_side(t, a, b, 40, "sad", red=1.0, z=(1.0, 1.04), punches=[(S(F("начал")), 0.03)],
                                                                                 ph=(450, 470, 480, 880))),
        (E(F("начал")) - 0.04, C(F("созвон")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: mk.scr_inbox(x, y, w, h, t, a), "office", "focused", (0.8, 0.3),
                                                         (0.92, 1.04), 0.4, [(S(F("Почта")), 0.05)], glow=0.8, spk="k")),
        (C(F("созвон")), C(F("отчёт")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: mk.scr_call(x, y, w, h, t, a, 4), "office", "focused",
                                                               (0.8, 0.2), (1.04, 0.94), -0.4, [(S(F("созвон")), 0.05)], glow=0.8, spk="k")),
        (C(F("отчёт")), C(F("ещё")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_report(x, y, w, h, t, a), "office", "focused",
                                                            (0.8, 0.3), (0.92, 1.04), 0.4, [(S(F("отчёт")), 0.05)], glow=0.8, spk="k")),
        (C(F("ещё")), C(F("Я")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: mk.scr_call(x, y, w, h, t, a, 6, "Ещё созвон"), "office", "angry",
                                                        (0.8, 0.2), (1.04, 0.94), -0.4, [(S(F("созвон", 2)), 0.06)], glow=0.8, spk="k", buzz=0.5)),
        (C(F("Я")), C(L(3)), lambda t, a, b: face(t, a, b, "angry", (0.3, 0.0), "#cfe0ff", 0.12, spk="k", z=(1.0, 1.16), punches=[(S(F("пашу")), 0.07)],
                                                  place="office", extra=sr.sweat(700, 560, t, 1.0), s=2.0, cy=700)),
        (C(L(3)), C(F("Ноль")), clock_shot),
        (C(F("Ноль")), C(F("ради")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_timesheet(x, y, w, h, t, a), "office_night", "sad",
                                                            (0.8, 0.4), (0.9, 1.04), 0.4, [(S(F("Ноль")) + 0.05, 0.06)], glow=0.9, col="#ffb0a0")),
        (C(F("ради")), C(L(4)), lazy_project),
        (C(L(4)), C(L(5)), lamp_shot),
        (C(L(5)), C(F("сорок", 1)), lambda t, a, b: tasks_side(t, a, b, lambda tt: 0.0, "shock", z=(0.9, 1.04), punches=[(S(F("ещё", 2)), 0.05)],
                                                              notif=("+40 задач", a + 0.15, None, RED))),
        (C(F("сорок", 1)), C(L(6)), flood_face),
        (C(L(6)), C(F("А")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_lanes(x, y, w, h, t, a, 0), "office", "curious", (0.8, 0.3),
                                                    (0.9, 1.04), 0.4, [(S(F("сразу")), 0.05)], glow=0.8, col="#a0ffc8")),
        (C(F("А")), C(L(7)), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_lanes(x, y, w, h, t, a, 1), "office", "sad", (0.8, 0.3),
                                                    (1.04, 0.94), -0.4, [(S(F("месяц")), 0.05)], glow=0.8, col="#ffc890")),
        (C(L(7)), C(F("первым")), lambda t, a, b: tasks_side(t, a, b, 0.0, "focused", project=lambda tt: clamp((tt - S(F("главное", 2))) / 0.4),
                                                             z=(0.9, 1.04), punches=[(S(F("главное", 2)), 0.06)], col="#ffe2b0")),
        (C(F("первым")), C(F("Двадцать")), lambda t, a, b: side(t, a, b, lambda x, y, w, h: mk.scr_inbox(x, y, w, h, t, a - 0.6, lock=clamp((t - a - 0.15) / 0.3)),
                                                                  "office", "smirk", (0.8, 0.3), (1.04, 0.94), -0.4, [(S(F("делом")), 0.06)], glow=0.8)),
        (C(F("Двадцать")), C(L(8)), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_timer(x, y, w, h, t, a), "office", "focused", (0.8, 0.3),
                                                           (0.9, 1.04), 0.4, [(S(F("минут", 2)), 0.05)], glow=0.9, col="#a0ffc8")),
        (C(L(8)), C(F("А", 2)), lambda t, a, b: side(t, a, b, lambda x, y, w, h: mk.scr_inbox(x, y, w, h, t, a, 12), "office", "smirk", (0.8, 0.3),
                                                       (1.04, 0.94), -0.4, [(S(F("делась")), 0.05)], glow=0.8)),
        (C(F("А", 2)), C(L(9)), lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr_bars(x, y, w, h, t, a), "office", "smirk", (0.8, 0.3),
                                                       (0.9, 1.04), 0.4, [(S(F("больше")), 0.06)], glow=1.0, col="#a0ffc8",
                                                       extra_back=rays(700, 700, t, GREEN, 0.1))),
        (C(L(9)), C(L(10)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="office", z=(1.04, 0.94))),
        (C(L(10)), C(F("Подождёт")), lambda t, a, b: tasks_side(t, a, b, 40, "curious", project=1.0, z=(0.9, 1.04), punches=[(S(F("задача")), 0.05)],
                                                                spk="k", notif=("Задача 41", S(F("Сорок", 2)), None))),
        (C(F("Подождёт")), DURATION, p_swipe),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("Сорок"): ORANGE, F("главное"): RED, F("пашу"): ORANGE, F("Двенадцать"): ORANGE, F("Ноль"): RED, F("наняли"): RED,
        F("сорок"): RED, F("сразу"): GREEN, F("месяц"): ORANGE, F("первым"): GREEN, F("Двадцать"): GREEN, F("неделю"): GREEN,
        F("больше"): GREEN, F("КОТ"): ORANGE, F("главного"): GREEN, F("Подождёт"): ORANGE}
SUBS = sr.chunks(DURATION, KEYS, solo=True)


def overlay(t):
    return (sr.anchor(t, [[("40 ЗАДАЧ", "#ffffff")], [("0 ГЛАВНЫХ", RED)]], E(sr.line_end(1)), hits=(HOOK_HIT,), y0=200, size=116)
            + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)
NIGHT = (C(L(4)), C(L(5)))                     # ночной офис: часы 21:40 видны; днём часов нет (не спорят с панелью и якорем)


def frame(t):
    night = NIGHT[0] <= t < NIGHT[1]
    sr.CLOCK[0] = night
    sr.OFFICE[:] = ["21:40", RED] if night else ["9:00", "#ffffff"]
    sr.LAMP[0] = 1.0
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры к списку на 0 с"), ("typing", 0.05, "галочки летят с 0 с"), ("riser", HOOK_HIT + 0.35, "интрига: пик после «главное»"),
         ("keyboard_soft", 0.55, "галочка"), ("typing", 1.0, "галочки"), ("fast_glitch", HOOK_HIT, "«главное» — удар камерой"),
         ("swoosh", c[0], "склейка: серая строка «ПРОЕКТ»"), ("oof", S(F("начал")), "«не начал»"),
         ("fast_whoosh", c[1], "склейка: почта"), ("keyboard_soft", c[1] + 0.15, "письма влетают"),
         ("swoosh", c[2], "склейка: созвон"), ("keyboard_soft", c[2] + 0.12, "лица созвона"),
         ("fast_whoosh", c[3], "склейка: отчёт"), ("typing", c[3] + 0.1, "столбики растут"),
         ("swoosh_deep", c[4], "склейка: ещё созвон"), ("fast_glitch", S(F("созвон", 2)), "телефон дрожит"),
         ("swoosh", c[5], "крупно: «Я же пашу!»"), ("shock", S(F("пашу")), "«пашу» — удар"),
         ("fast_whoosh", c[6], "ночь, офис"), ("typing", c[6] + 0.1, "часы крутятся"), ("fast_glitch", c[6] + 0.9, "21:40 встаёт красным"),
         ("swoosh_deep", c[7], "склейка: табель"), ("shock", S(F("Ноль")) + 0.05, "«ПРОЕКТ 0 мин»"),
         ("swoosh", c[8], "серый «ПРОЕКТ» над головой"), ("oof", S(F("наняли")), "«наняли»"),
         ("fast_whoosh", c[9], "склейка: лампа"), ("keyboard_soft", S(F("начну")) + 0.05, "щёлк — свет гаснет"),
         ("swoosh_deep", c[10], "утро: список снова"), ("typing", c[10] + 0.2, "задачи сыплются"),
         ("fast_glitch", S(F("ещё", 2)), "«+40 задач»"),
         ("fast_whoosh", c[11], "задачи влетают к голове"), ("shock", S(F("задач", 2)), "«сорок задач» — паника"),
         ("swoosh", c[12], "склейка: две шкалы"), ("level_up", S(F("галочку")), "галочки вспыхивают"),
         ("keyboard_soft", S(F("сразу")), "«сразу»"),
         ("fast_whoosh", c[13], "главная шкала"), ("riser", S(F("месяц")) + 0.1, "далёкий флажок: пик на «месяц»"),
         ("swoosh_deep", c[14], "утро: «Тогда»"), ("level_up", S(F("главное", 2)) + 0.1, "«ПРОЕКТ» зеленеет"),
         ("fast_whoosh", c[15], "склейка: почта"), ("keyboard_soft", c[15] + 0.3, "замок защёлкнулся"),
         ("swoosh", c[16], "таймер 25:00"), ("typing", c[16] + 0.15, "таймер пошёл"),
         ("keyboard_soft", S(F("почты")), "почта под замком"),
         ("fast_whoosh", c[17], "почта никуда не делась"), ("oof", S(F("делась")), "«не делась» — улыбка"),
         ("swoosh_deep", c[18], "шкала проекта"), ("riser", S(F("больше")) + 0.1, "шкала растёт: пик на «больше»"),
         ("level_up", S(F("больше")) + 0.15, "галочка проекта"),
         ("fast_whoosh", c[19], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"),
         ("keyboard_soft", S(F("главного")), "кот запрыгнул"),
         ("swoosh", c[20], "«Сорок первая задача?»"), ("fast_glitch", S(F("Сорок", 2)) + 0.05, "уведомление влетает"),
         ("swoosh_deep", c[21], "смахнул"), ("fast_whoosh", S(F("Подождёт")) + 0.1, "уведомление улетает"),
         ("shock", T_END + 0.02, "якорь-петля «1 ГЛАВНАЯ»"), ("level_up", T_END + 0.25, "зелёная строка")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
