"""Рилс 147 «Всё в последнюю ночь» — Макс, самостоятельная история для достигаторов (формат «Никиты», как 145–146).
Реплики — episode.py; общее — videos/nikita_common/ (series.py, max_kit.py). frame(t) → SVG 1080×1920.

Хук: якорь «2 НЕДЕЛИ НИЧЕГО / ЗА 1 НОЧЬ ПРЕМИЯ» с кадра 0; Макс у телефона, клетки двух недель выскакивают серыми «0 %»;
влёт hook_cam, удар на «начать». Дальше: часы ночного офиса летят 23:00 → 4:00, полоса проекта 0 → 100 %, «Премия»,
начальник хвалит; три проекта с одним и тем же узором «13 серых + 1 красная ночь»; ночь на адреналине — молнии; «Работает
же»; три дня как выжатый на диване; огонь в конце календаря; срок с замком, который не сдвинуть; срок переезжает на
среду 15:00, чат с коллегой; днём полоса растёт, кофе в три утра перечёркнут; «КОТ»; премия пришла — Макс выспался,
якорь-петля «СРОК РАНЬШЕ / ПРЕМИЯ И СОН».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import series as sr  # noqa: E402
import max_kit as mk  # noqa: E402
from series import (GREEN, ORANGE, RED, S, E, bump, cam, clamp, defs, dust, ease_io, ease_out, face, maks,  # noqa: E402
                    pop, rays, side, txt)

sr.setup(HERE)
sr.HERO = maks
sr.DUST_K, sr.DUST_R = 1.6, (7, 10, 14)
sr.JUMP_Z, sr.JUMP_DX = 0.9, 30
sr.PH, sr.SIDE_X, sr.SIDE_ZMIN, sr.OFFICE_X = (450, 300, 480, 1040), 290, 0.12, 640
sr.SHAKE, sr.ZOOM_MIN, sr.ZOOM_OUT_MIN = 2.5, 0.5, 0.1
F = sr.find
L = sr.line_start
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("начать")) + 0.1, 3)
T_END = E(LAST) + 0.06
GOLD = "#ffd24a"
GREYC = "#4a4f66"


def C(i):
    return S(i) - 0.06


def stage(t, t0, t1, place, mood, back="", front="", x=300, cy=600, s=1.38, pose="stand", hands=None, look=(0.5, 0.0), z=(0.92, 1.04),
          dx=0.4, punches=(), spk=None, jacket=0.0, head_drop=0.0, rot=0.0, col="#cfe0ff"):
    """Свой план: место, Макс слева крупно, предметы позади (back) и спереди (front)."""
    hero = maks(x + 6 * math.sin(t * 5.1), cy, s, t, mood, pose, look=look, seed=t0, light=(col, 0.1), shade=0.45,
                talk=sr.talk(t, spk) if spk else 0.0, hands=hands, jacket=jacket, head_drop=head_drop)
    if rot:
        hero = f'<g transform="rotate({rot:.2f} {x} {cy + 500 * s:.0f})">{hero}</g>'
    o = [defs(), sr.place_bg(t, place), back, dust(t, 18, int(t0 * 10)), hero, front]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=sr.SIDE_ZMIN)


def tap(t, k=1.0, f=13):
    """Кисти: левая внизу, правая тычет в экран справа."""
    return [(-140, 430), (220 + 40 * k * abs(math.sin(t * f)), 250 - 50 * k * abs(math.sin(t * f)))]


def head(x, y, w, title, col="#ffffff"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>' + txt(x + 44, y + 112, title, 50, col, 900, "start")


def bolt(x, y, s, a=1.0, col=GOLD):
    return (f'<path transform="translate({x:.0f} {y:.0f}) scale({s:.2f})" opacity="{a:.2f}" d="M10,-60 L-26,6 L-2,6 L-14,60 L28,-10 L4,-10 L18,-60 Z" '
            f'fill="{col}" stroke="#7a4a00" stroke-width="5" stroke-linejoin="round"/>')


def flame(x, y, s, t, a=1.0):
    w = 1 + 0.12 * math.sin(t * 17)
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s * w:.3f} {s:.3f})" opacity="{a:.2f}">'
            '<path d="M0,-60 C30,-20 44,0 30,30 C20,52 -20,52 -30,30 C-44,0 -20,-24 0,-60 Z" fill="#ff6a1f"/>'
            '<path d="M0,-20 C14,0 20,12 12,28 C6,40 -6,40 -12,28 C-20,12 -10,0 0,-20 Z" fill="#ffd24a"/></g>')


def days(x, y, w, t, t0, n=14, rate=0.07, red_last=False, fire=0.0, label=True):
    """Две недели клетками 7×2: выскакивают серыми «0» одна за другой; red_last — последняя красная «ночь»."""
    cw = (w - 12 * 6) / 7
    o = []
    for k in range(n):
        a = clamp(pop(t, t0 + rate * k, 0.18))
        if a <= 0:
            continue
        cx, cy = x + (k % 7) * (cw + 12), y + (k // 7) * (cw + 30)
        last = red_last and k == n - 1
        sc = 0.6 + 0.4 * ease_out(a)
        o.append(f'<g opacity="{a:.2f}" transform="translate({cx + cw / 2:.0f} {cy + cw / 2:.0f}) scale({sc:.3f}) translate({-cx - cw / 2:.0f} {-cy - cw / 2:.0f})">'
                 f'<rect x="{cx:.0f}" y="{cy:.0f}" width="{cw:.0f}" height="{cw:.0f}" rx="12" fill="{"#5a1a22" if last else "#262a36"}" '
                 f'stroke="{RED if last else GREYC}" stroke-width="{8 if last else 4}"/>'
                 + (bolt(cx + cw / 2, cy + cw / 2, cw / 150) if last else (txt(cx + cw / 2, cy + cw / 2 + 14, "0", 40, "#7a8096", 900) if label else ""))
                 + '</g>')
    if fire > 0:
        k = n - 1
        cx, cy = x + (k % 7) * (cw + 12), y + (k // 7) * (cw + 30)
        o.append(flame(cx + cw / 2, cy - 10, 1.4 * fire, t))
    return "".join(o)


def scr_days(x, y, w, h, t, t0, title="Проект", red_last=False, fire_at=None, rate=0.07):
    fire = clamp((t - fire_at) / 0.4) if fire_at else 0.0
    o = [head(x, y, w, title), days(x + 30, y + 230, w - 60, t, t0, 14, rate, red_last, fire)]
    pct = 0 if not red_last else int(100 * clamp((t - t0 - 0.9) / 0.4))
    o.append(txt(x + w / 2, y + h - 140, f"{pct} %", 110, RED if pct == 0 else GREEN, 900))
    return "".join(o)


def scr_progress(x, y, w, h, t, t0, t1, title="Проект", col=GREEN, sweat_=True):
    """Полоса проекта 0 → 100 % за (t0, t1), проценты прыгают."""
    g = ease_io(clamp((t - t0) / max(0.1, t1 - t0)))
    o = [head(x, y, w, title), f'<rect x="{x + 40}" y="{y + 420}" width="{w - 80}" height="90" rx="45" fill="#262a36"/>',
         f'<rect x="{x + 40}" y="{y + 420}" width="{(w - 80) * max(0.08, g):.0f}" height="90" rx="45" fill="{col}"/>',
         txt(x + w / 2, y + 330, f"{int(100 * g)} %", 110, col, 900)]
    for k in range(5):
        a = clamp(pop(t, t0 + (t1 - t0) * (k + 1) / 6, 0.2))
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 40}" y="{y + 580 + k * 80}" width="{w - 80 - 60 * (k % 3)}" height="22" rx="11" fill="#3d4156"/></g>')
    return "".join(o)


def scr_bonus(x, y, w, h, t, t0):
    """«Премия»: золотая карточка влетает, монеты сыплются."""
    a = clamp(pop(t, t0 + 0.08, 0.3))
    o = [head(x, y, w, "Банк"), rays(x + w / 2, y + 460, t, GOLD, 0.15 * a, 12, 500)]
    o.append(f'<g opacity="{a:.2f}" transform="translate({x + w / 2:.0f} {y + 450}) scale({0.6 + 0.4 * ease_out(a) + 0.05 * math.sin(t * 8):.3f}) '
             f'translate({-x - w / 2:.0f} {-y - 450})"><rect x="{x + 30}" y="{y + 330}" width="{w - 60}" height="240" rx="36" fill="#3a2f0c" '
             f'stroke="{GOLD}" stroke-width="10"/>' + txt(x + w / 2, y + 430, "Премия", 64, GOLD, 900)
             + txt(x + w / 2, y + 520, "+ бонус", 52, "#ffffff", 800) + '</g>')
    for k in range(8):
        u = (t - t0 - 0.1 * k) % 1.1 if t > t0 + 0.1 * k else -1
        if u < 0:
            continue
        cx = x + 60 + (k * 53) % (w - 120)
        o.append(f'<ellipse cx="{cx:.0f}" cy="{y + 620 + 360 * u:.0f}" rx="{30 * abs(math.cos(u * 9 + k)) + 6:.0f}" ry="30" fill="{GOLD}" '
                 f'stroke="#7a4a00" stroke-width="5" opacity="{clamp(1.5 * (1 - u)):.2f}"/>')
    return "".join(o)


def scr_cycle(x, y, w, h, t, t0):
    """«И так каждый проект»: три проекта, у каждого 13 серых клеток и одна красная ночь — узор повторяется."""
    o = [head(x, y, w, "Проекты")]
    cw = (w - 60 - 13 * 4) / 14
    for r in range(3):
        a = clamp(pop(t, t0 + 0.18 * r, 0.25))
        ry = y + 220 + r * 230
        o.append(f'<g opacity="{a:.2f}">' + txt(x + 30, ry, f"Проект {r + 1}", 44, "#ffffff", 800, "start"))
        for k in range(14):
            last = k == 13
            cx = x + 30 + k * (cw + 4)
            hh = 70 + (40 * (0.5 + 0.5 * math.sin(t * 12 + r)) if last else 0)
            o.append(f'<rect x="{cx:.0f}" y="{ry + 120 - hh:.0f}" width="{cw:.0f}" height="{hh:.0f}" rx="6" fill="{RED if last else "#3a3f55"}"/>')
        o.append('</g>')
    return "".join(o)


def deadline_card(x, y, s, t, text, sub, col=RED, lock=0.0, shake=0.0):
    sx = shake * 14 * math.sin(t * 50)
    o = [f'<g transform="translate({x + sx:.0f} {y:.0f}) scale({s:.3f})">',
         f'<rect x="-210" y="-150" width="420" height="300" rx="40" fill="#2a1d28" stroke="{col}" stroke-width="12"/>',
         txt(0, -40, text, 70, "#ffffff", 900), txt(0, 70, sub, 90, col, 900)]
    if lock > 0:
        o.append(f'<g transform="translate(170 -150)">' + mk.padlock(0, 0, 1.3, lock) + '</g>')
    o.append('</g>')
    return "".join(o)


def scr_week(x, y, w, h, t, t0, move_at):
    """Неделя: флажок срока стоит на ПТ, на «раньше» переезжает на СР и зеленеет."""
    o = [head(x, y, w, "Неделя")]
    labs = ["ПН", "ВТ", "СР", "ЧТ", "ПТ"]
    for k, lab in enumerate(labs):
        ry = y + 190 + k * 150
        o.append(f'<rect x="{x + 24}" y="{ry}" width="{w - 48}" height="130" rx="24" fill="#222a40"/>' + txt(x + 60, ry + 84, lab, 48, "#9aa0b6", 900, "start"))
    g = ease_io(clamp((t - move_at) / 0.45))
    ry = y + 190 + (4 - 2 * g) * 150
    col = RED if g < 0.5 else GREEN
    o.append(f'<rect x="{x + 160}" y="{ry + 14:.0f}" width="{w - 200}" height="102" rx="22" fill="{"#3a1a22" if g < 0.5 else "#183a30"}" stroke="{col}" stroke-width="7"/>'
             + txt(x + 190, ry + 82, "Срок" if g < 0.5 else "15:00", 46, col, 900, "start"))
    return "".join(o)


def scr_chat(x, y, w, h, t, t0):
    o = [head(x, y, w, "Коллега")]
    b1, h1 = mk.chat_bubble(x + 30, y + 200, w - 60, t, S(F("показать")), "Покажу черновик в среду в 15:00", True, "#3d5fe0", 44)
    b2, _ = mk.chat_bubble(x + 30, y + 240 + max(h1, 160), w - 160, t, S(F("три", 2)), "Жду!", False, "#2f3446", 50)
    return "".join(o) + b1 + b2


def coffee(x, y, s, t):
    st = "".join(f'<path d="M{-20 + 20 * k},-80 q14,-30 0,-60 q-14,-30 0,-60" stroke="#cfd6e4" stroke-width="7" fill="none" '
                 f'opacity="{0.4 + 0.3 * math.sin(t * 6 + k):.2f}" transform="translate(0 {-10 * ((t * 1.5 + k / 3) % 1):.0f})"/>' for k in range(3))
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">' + st
            + '<rect x="-70" y="-70" width="140" height="150" rx="20" fill="#e8edf3" stroke="#9aa6b8" stroke-width="6"/>'
              '<path d="M70,-40 q60,0 60,40 q0,40 -60,40" stroke="#e8edf3" stroke-width="18" fill="none"/>'
              '<rect x="-56" y="-56" width="112" height="24" rx="10" fill="#5a3a22"/></g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: Макс у телефона, клетки двух недель выскакивают серыми «0»; на «начать» — удар."""
    s, cy = 1.42, 660
    x, y, w, h = 450, 520, 500, 820
    pan = scr_days(x, y, w, h, t, -0.25, "Проект", rate=0.085)
    o = [defs(), sr.place_bg(t, "office"), dust(t, 20, 1),
         maks(300, cy, s, t, "focused" if t < HOOK_HIT else "panic", "hands", look=(0.9, 0.3), seed=2.0, shade=0.4, hands=tap(t, 1.0, 14)),
         sr.phone(x, y, w, h, t, pan, glow=0.8, name="days"), sr.sweat(470, cy - 120, t, 0.9)]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, cy - 92 * s * 1.5)


def clock_shot(t, t0, t1):
    """«а за одну ночь»: ночной офис, часы на стене летят 23:00 → 4:00, Макс за столом под лампой."""
    u = ease_io(clamp((t - t0) / 0.8))
    mins = int(23 * 60 + u * 5 * 60) % (24 * 60)
    sr.LAMP[0] = 1.0
    ck = (f'<g transform="translate(0 {6 * math.sin(t * 40) * (1 - u):.1f})"><rect data-ck="panel" data-n="wallclock" x="620" y="470" width="320" height="150" rx="26" '
          f'fill="#0c0e16" stroke="#3a4a80" stroke-width="8"/>' + txt(780, 580, f"{mins // 60}:{mins % 60:02d}", 96, RED if u >= 1 else "#ffffff", 900) + '</g>')
    front = sr.desk(1120, 400, 1500) + mk.desk_lamp(880, 1120, 1.0, t, 1.0)
    return stage(t, t0, t1, "office_night", "focused", back=ck, front=front, look=(0.9, -0.3), z=(0.92, 1.06), dx=0.6, pose="hands",
                 hands=[(-130 + 40 * abs(math.sin(t * 15)), 420), (190 + 50 * abs(math.sin(t * 13)), 380)], s=1.44,
                 punches=[(S(F("ночь")), 0.06)], col="#ffd890")


def _side(scr, place, mood, z, dx, punches, spk=None, col="#9cc0ff", glow=0.8, hands=None, extra="", extra_back=""):
    return lambda t, a, b: side(t, a, b, lambda x, y, w, h: scr(x, y, w, h, t, a), place, mood, (0.8, 0.3), z, dx, punches, glow=glow,
                                spk=spk, col=col, pose="hands" if hands else "stand", hands=hands(t) if hands else None,
                                extra=extra(t) if extra else "", extra_back=extra_back(t) if extra_back else "")


def boss_shot(t, t0, t1):
    """«Отличная работа, как всегда!»: начальник хвалит, у Макса золотая монета-медаль."""
    nod = bump(t, S(F("всегда")), 0.5)
    back = sr.person(800, 560, 1.15, t, "boss", sr.talk(t, "b"), nod, -0.8, 2.0) + sr.desk(1060, 520, 1300)
    front = (f'<g transform="translate(330 980) rotate({12 * math.sin(t * 5):.1f})"><circle r="{62 * (1 + 0.25 * bump(t, S(F("Отличная")), 0.4)):.0f}" '
             f'fill="{GOLD}" stroke="#7a4a00" stroke-width="7"/>' + txt(0, 22, "₽", 66, "#7a4a00", 900) + '</g>')
    return stage(t, t0, t1, "office", "smirk", back=back, front=front, look=(0.9, -0.1), z=(1.04, 0.94), dx=-0.4,
                 punches=[(S(F("Отличная")), 0.06), (S(F("всегда")), 0.05)], s=1.42, x=290)


def adrenaline(t, t0, t1):
    """«потом ночь на адреналине»: ночной офис, Макс в упор, молнии бьют вокруг, линии скорости."""
    o = [sr.speed_lines(t, 0, 1080, 200, 1300, 12, "#ffd890", 0.35, 3)]
    for k in range(4):
        st = S(F("адреналине")) - 0.3 + 0.12 * k
        a = clamp(pop(t, st, 0.15)) * (0.6 + 0.4 * abs(math.sin(t * 20 + k)))
        if a > 0:
            o.append(bolt([200, 880, 160, 900][k], [380, 420, 900, 880][k], 1.4, a))
    return face(t, t0, t1, "panic", (0.4, 0.0), "#ffd890", 0.16, z=(1.0, 1.18), punches=[(S(F("ночь", 2)), 0.05), (S(F("адреналине")), 0.07)],
                place="office_night", extra="".join(o) + sr.sweat(700, 560, t, 1.0), s=2.0, cy=690, dx=0.6)


def sofa(t):
    back = sr.sofa(40, 1180, 1000)
    seat = ('<rect x="80" y="1150" width="920" height="240" rx="34" fill="#5a4e82"/>'
            '<rect x="-20" y="1060" width="120" height="330" rx="44" fill="#3a3158"/><rect x="980" y="1060" width="120" height="330" rx="44" fill="#3a3158"/>')
    return back, seat


def squeezed(t, t0, t1):
    """«три дня как выжатый»: Макс обмяк на диване, над ним батарея мигает пустой, дни «1 2 3» выскакивают."""
    back, seat = sofa(t)
    lvl = 0.5 * (1 - ease_io(clamp((t - S(F("выжатый"))) / 0.4))) + 0.03
    o = [f'<g data-ck="icon" data-n="bat" transform="translate(0 {8 * math.sin(t * 3):.0f})">' + mk.battery(700, 300, 240, 120, lvl, t) + '</g>']
    for k in range(3):
        a = clamp(pop(t, S(F("три")) + 0.12 * k, 0.2))
        o.append(f'<g opacity="{a:.2f}"><rect x="{640 + k * 120}" y="480" width="100" height="100" rx="16" fill="#262a36" stroke="{GREYC}" stroke-width="5"/>'
                 + txt(690 + k * 120, 548, str(k + 1), 56, "#9aa0b6", 900) + '</g>')
    return stage(t, t0, t1, "flat", "tired", back=back, front=seat + "".join(o), x=390, cy=505, s=1.5, pose="sit", head_drop=0.35 + 0.15 * math.sin(t * 2.5),
                 rot=-6 + 3 * math.sin(t * 2.2), look=(-0.3, -0.6), z=(0.98, 1.1), dx=0.5, punches=[(S(F("выжатый")), 0.07)], col="#ffd890")


def night_work(t, t0, t1):
    """«Ночь работает»: ночной офис, лампа, Макс бешено печатает, полоса проекта мелькает."""
    sr.LAMP[0] = 1.0
    o = [defs(), sr.place_bg(t, "office_night"), dust(t, 18, 7, "#ffe2b0", 0.6), sr.desk(1100, 400, 1500),
         mk.desk_lamp(860, 1100, 1.1, t, 1.0),
         maks(330, 600, 1.42, t, "focused", "hands", look=(0.9, 0.3), seed=5.0, shade=0.5,
              hands=[(-130 + 40 * abs(math.sin(t * 15)), 420), (190 + 50 * abs(math.sin(t * 13)), 380)], light=("#ffd890", 0.14)),
         sr.speed_lines(t, 600, 1080, 300, 1000, 8, "#ffd890", 0.3, 5)]
    return cam("".join(o), t, t0, t1, 0.94, 1.1, fx=520, fy=700, dx=0.6, punches=[(S(F("работает")), 0.06)], zmin=0.12)


def push_card(t, t0, t1):
    """«который нельзя сдвинуть»: Макс толкает красную карточку «Сдать 9:00», она не сдвигается, замок защёлкивается."""
    lk = clamp((t - S(F("нельзя"))) / 0.25)
    push = abs(math.sin(t * 8))
    card = deadline_card(760, 760, 0.9, t, "Сдать", "9:00", RED, lk, 0.6 + 0.4 * push)
    return stage(t, t0, t1, "office_night", "angry", front=card, x=345, look=(0.9, 0.2), z=(1.04, 0.94), dx=-0.4, pose="hands",
                 hands=[(-120, 420), (240 + 40 * push, 260)], punches=[(S(F("нельзя")), 0.06), (S(F("сдвинуть")), 0.05)], col="#ffb0a0")


def day_shot(t, t0, t1):
    """«Только днём»: светлый офис, солнце в окне — лучи, Макс спокойно работает."""
    back = rays(860, 360, t, GOLD, 0.16, 14, 1100) + f'<circle cx="860" cy="360" r="{90 + 6 * math.sin(t * 4):.0f}" fill="{GOLD}"/>'
    return stage(t, t0, t1, "office", "smirk", back=back, look=(0.8, -0.4), z=(0.92, 1.06), dx=0.6, pose="hands", hands=tap(t, 0.6, 9),
                 punches=[(S(F("днём")), 0.06)], col="#ffe2b0")


def coffee_shot(t, t0, t1):
    """«без кофе в три утра»: кружка и часы «3:00», на «кофе» — красный крест."""
    a = clamp(pop(t, S(F("кофе")), 0.25))
    front = (coffee(800, 900, 1.6 + 0.1 * math.sin(t * 6), t)
             + f'<g data-ck="label" data-n="three"><rect x="600" y="420" width="280" height="140" rx="26" fill="#0c0e16" stroke="#3a4a80" stroke-width="8"/>'
             + txt(740, 522, "3:00", 92, "#ffffff", 900) + '</g>' + (sr.cross_mark(800, 860, 230, a) if a > 0 else ""))
    return stage(t, t0, t1, "office", "smirk", front=front, look=(0.9, 0.2), z=(1.04, 0.94), dx=-0.6,
                 punches=[(S(F("кофе")), 0.06), (S(F("утра")), 0.05)], col="#ffe2b0")


def bed_shot(t, t0, t1):
    """«И я выспался»: утро, Макс потягивается в кровати, солнце, конфетти — петля к якорю."""
    st = ease_out(clamp((t - S(F("выспался"))) / 0.5))
    hands = [(-170 - 60 * st, 300 - 380 * st), (170 + 60 * st, 300 - 380 * st)]
    back = rays(880, 330, t, GOLD, 0.14, 14, 1200)
    front = sr.blanket(t, 1150) + sr.confetti(t, T_END - 0.2, 40, 6)
    return stage(t, t0, t1, "morning", "smirk", back=back, front=front, x=420, cy=620, s=1.42, pose="hands", hands=hands, spk="k",
                 look=(0.4, -0.5), z=(1.04, 0.94), dx=-0.4, punches=[(S(F("выспался")), 0.06)], col="#ffe2b0")


def final_anchor(t):
    """Петля: якорь возвращается — «СРОК РАНЬШЕ / ПРЕМИЯ И СОН»."""
    if t < T_END:
        return ""
    a = clamp(pop(t, T_END, 0.25))
    sc = 1.25 - 0.25 * ease_out(a) + 0.02 * math.sin(t * 6)
    rows = [f'<text x="540" y="210" font-family="Onest" font-weight="900" font-size="112" text-anchor="middle" {sr.ST}><tspan fill="#ffffff">СРОК РАНЬШЕ</tspan></text>',
            f'<text x="540" y="345" font-family="Onest" font-weight="900" font-size="112" text-anchor="middle" {sr.ST}><tspan fill="{GREEN}">ПРЕМИЯ И СОН</tspan></text>']
    return (f'<g data-ck="label" data-n="anchor_end" opacity="{clamp(a * 2):.2f}" transform="translate(540 270) scale({sc:.3f}) translate(-540 -270)">'
            + "".join(rows) + '</g>')


def _plan():
    return [
        (0.0, C(F("а")), p_hook),
        (C(F("а")), C(F("сделал")), clock_shot),
        (C(F("сделал")), C(F("получил")), _side(lambda x, y, w, h, t, a: scr_progress(x, y, w, h, t, a, a + 0.7), "office_night", "focused",
                                                (0.92, 1.04), 0.4, [(S(F("сделал")) + 0.3, 0.05)], col="#a0ffc8", hands=lambda t: tap(t, 1.2, 16),
                                                extra=lambda t: sr.sweat(470, 420, t, 1.0))),
        (C(F("получил")), C(L(2)), _side(scr_bonus, "office_night", "shock", (0.92, 1.04), -0.4, [(S(F("премию")), 0.07)], col="#ffe2b0", glow=1.0)),
        (C(L(2)), C(L(3)), boss_shot),
        (C(L(3)), C(F("Две", 2)), _side(scr_cycle, "office", "curious", (0.92, 1.04), 0.4, [(S(F("каждый")), 0.06)])),
        (C(F("Две", 2)), C(F("потом")), _side(lambda x, y, w, h, t, a: scr_days(x, y, w, h, t, a - 0.3, "Проект", rate=0.05), "flat", "tired",
                                               (1.04, 0.94), -0.4, [(S(F("тишины")), 0.05)], col="#ffd890", hands=lambda t: tap(t, 0.5, 6))),
        (C(F("потом")), C(L(4)), adrenaline),
        (C(L(4)), C(F("Зачем")), lambda t, a, b: face(t, a, b, "smirk", (0.3, -0.2), "#cfe0ff", 0.12, spk="k", z=(1.0, 1.14),
                                                      punches=[(S(F("Работает")), 0.06)], place="office", s=2.0, cy=690, dx=0.6)),
        (C(F("Зачем")), C(L(5)), lambda t, a, b: face(t, a, b, "curious", (-0.4, -0.3), "#cfe0ff", 0.12, spk="k", z=(1.14, 1.0),
                                                      punches=[(S(F("менять")), 0.06)], place="office", s=2.0, cx=600, cy=680, dx=-0.8)),
        (C(L(5)), C(F("И", 2)), squeezed),
        (C(F("И", 2)), C(L(6)), _side(lambda x, y, w, h, t, a: scr_days(x, y, w, h, t, a - 0.5, "Следующий", True, S(F("пожара")), 0.05),
                                      "flat", "sad", (0.92, 1.04), 0.4, [(S(F("пожара")), 0.07)], col="#ffb0a0")),
        (C(L(6)), C(F("потому")), night_work),
        (C(F("потому")), C(F("который")), _side(lambda x, y, w, h, t, a: head(x, y, w, "Срок")
                                                 + deadline_card(x + w / 2, y + 520, 1.0 + 0.08 * bump(t, S(F("срок")), 0.4), t, "Сдать", "9:00", RED, 0.0,
                                                                 0.3 * bump(t, S(F("срок")), 0.5))
                                                 + sr.alarm_clock(x + w / 2, y + h - 170, 0.7, t, 1.0),
                                                 "office_night", "shock", (0.92, 1.04), 0.4, [(S(F("срок")), 0.07)], col="#ffb0a0")),
        (C(F("который")), C(L(7)), push_card),
        (C(L(7)), C(F("Пообещал")), _side(lambda x, y, w, h, t, a: scr_week(x, y, w, h, t, a, S(F("раньше"))), "office", "focused",
                                          (0.92, 1.04), 0.4, [(S(F("раньше")) + 0.2, 0.07)], col="#a0ffc8", hands=lambda t: tap(t, 0.7, 8))),
        (C(F("Пообещал")), C(F("среду")), _side(scr_chat, "office", "smirk", (0.92, 1.04), 0.4, [(S(F("черновик")), 0.05)], col="#9cc0ff",
                                               hands=lambda t: tap(t, 1.0, 12))),
        (C(F("среду")), C(L(8)), _side(lambda x, y, w, h, t, a: head(x, y, w, "Среда")
                                       + deadline_card(x + w / 2, y + 520, 1.0 + 0.1 * bump(t, S(F("три", 2)), 0.4), t, "Черновик", "15:00", GREEN)
                                       + sr.check_mark(x + w / 2, y + 860, 70, clamp(pop(t, S(F("три", 2)) + 0.1, 0.3))),
                                       "office", "smirk", (1.04, 0.94), -0.4, [(S(F("три", 2)), 0.06)], col="#a0ffc8")),
        (C(L(8)), C(F("как", 3)), _side(lambda x, y, w, h, t, a: scr_progress(x, y, w, h, t, a, a + 1.4, "Черновик"), "office", "focused",
                                         (0.92, 1.04), 0.4, [(S(F("человеку")), 0.05), (S(F("сработало")), 0.05)], col="#a0ffc8",
                                         hands=lambda t: tap(t, 0.8, 10))),
        (C(F("как", 3)), C(F("Только")), lambda t, a, b: face(t, a, b, "smirk", (0.5, -0.2), "#ffe2b0", 0.14, z=(1.0, 1.14),
                                                                                  punches=[(S(F("ночь", 3)), 0.06)], place="office", s=2.0, cy=690, dx=0.6,
                                                                                  extra_back=rays(540, 600, t, GOLD, 0.1))),
        (C(F("Только")), C(F("без")), day_shot),
        (C(F("без")), C(L(9)), coffee_shot),
        (C(L(9)), C(L(10)), lambda t, a, b: sr.p_kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), place="office", z=(0.94, 1.04), busy=True,
                                                    beats=(S(F("назначить")), S(F("срок", 3)), S(F("пожара", 2))), busy_xy=(900, 1040))),
        (C(L(10)), C(F("И", 3)), _side(scr_bonus, "office", "smirk", (0.92, 1.04), 0.4, [(S(F("премия")), 0.07), (S(F("пришла")), 0.05)],
                                       spk="k", col="#ffe2b0", glow=1.0)),
        (C(F("И", 3)), DURATION, bed_shot),
    ]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("недели"): ORANGE, F("начать"): RED, F("ночь"): ORANGE, F("премию"): GOLD, F("Отличная"): GOLD, F("каждый"): ORANGE,
        F("тишины"): RED, F("адреналине"): ORANGE, F("Работает"): ORANGE, F("выжатый"): RED, F("пожара"): RED, F("срок"): ORANGE,
        F("нельзя"): RED, F("раньше"): GREEN, F("коллеге"): GREEN, F("среду"): GREEN, F("человеку"): GREEN, F("днём"): GREEN,
        F("кофе"): RED, F("КОТ"): ORANGE, F("раньше", 2): GREEN, F("премия"): GOLD, F("выспался"): GREEN}
SUBS = sr.chunks(DURATION, KEYS, solo=True, two=2.5)


def overlay(t):
    return (sr.anchor(t, [[("2 НЕДЕЛИ ", "#ffffff"), ("НИЧЕГО", RED)], [("ЗА 1 НОЧЬ ", "#ffffff"), ("ПРЕМИЯ", GOLD)]], E(sr.line_end(1)),
                      hits=(HOOK_HIT,), y0=200, size=112, fit=900) + final_anchor(t))


_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay)


def frame(t):
    night = t < C(L(2)) or C(F("потом")) <= t < C(L(4)) or C(L(6)) <= t < C(L(7))
    sr.CLOCK[0] = False
    sr.OFFICE[:] = ["23:40", RED] if night else ["9:00", "#ffffff"]
    sr.LAMP[0] = 1.0
    return _frame(t)


WH = ["swoosh", "fast_whoosh", "swoosh_deep"]


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры к телефону на 0 с"), ("typing", 0.05, "клетки дней выскакивают с 0 с"),
         ("keyboard_soft", 0.6, "клетки дней"), ("fast_glitch", HOOK_HIT, "«начать» — удар камерой"),
         ("riser", S(F("премию")) + 0.1, "интрига: пик на «премию»"),
         ("typing", c[0] + 0.1, "часы летят"), ("shock", S(F("ночь")), "«ночь»"),
         ("typing", c[1] + 0.05, "полоса 0 → 100"), ("level_up", c[1] + 0.7, "100 %"),
         ("level_up", S(F("премию")) + 0.05, "премия"), ("keyboard_soft", S(F("премию")) + 0.4, "монеты"),
         ("keyboard_soft", S(F("Отличная")), "монета-медаль"), ("level_up", S(F("всегда")), "«как всегда»"),
         ("typing", c[4] + 0.05, "три проекта"), ("fast_glitch", S(F("каждый")), "красные ночи"),
         ("keyboard_soft", c[5] + 0.2, "серые дни"), ("oof", S(F("тишины")), "«тишины»"),
         ("shock", S(F("адреналине")), "молнии"), ("fast_glitch", S(F("ночь", 2)), "«ночь» — молния"),
         ("keyboard_soft", S(F("Работает")), "«Работает же»"), ("oof", S(F("менять")), "«Зачем менять?»"),
         ("oof", S(F("выжатый")), "батарея пустая"), ("keyboard_soft", S(F("три")), "дни 1 2 3"),
         ("riser", S(F("пожара")) + 0.1, "огонь: пик на «пожара»"), ("fast_glitch", S(F("пожара")) + 0.1, "огонь вспыхнул"),
         ("typing", c[11] + 0.05, "печатает ночью"), ("shock", S(F("срок")) + 0.05, "«срок»"),
         ("fast_glitch", S(F("нельзя")) + 0.05, "замок щёлкнул"), ("oof", S(F("сдвинуть")), "не сдвигается"),
         ("level_up", S(F("раньше")) + 0.3, "срок переехал на среду"), ("keyboard_soft", S(F("показать")), "сообщение ушло"),
         ("keyboard_soft", S(F("три", 2)) - 0.05, "«Жду!»"), ("level_up", S(F("три", 2)) + 0.15, "галочка среды"),
         ("typing", c[17] + 0.05, "черновик растёт"), ("level_up", S(F("ночь", 3)), "«как та ночь»"),
         ("level_up", S(F("днём")), "солнце"), ("fast_glitch", S(F("кофе")) + 0.05, "кофе перечёркнут"),
         ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("назначить")), "сердечки"),
         ("level_up", S(F("срок", 3)), "кот прыгает"), ("keyboard_soft", S(F("пожара", 2)), "сердечки"),
         ("level_up", S(F("премия")) + 0.05, "премия пришла"), ("keyboard_soft", S(F("пришла")), "монеты"),
         ("level_up", S(F("выспался")), "потянулся"), ("shock", T_END + 0.02, "якорь-петля"), ("level_up", T_END + 0.25, "зелёная строка")]
    s += [(WH[k % 3], a, "склейка") for k, a in enumerate(c)]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(s, key=lambda x: x[1])]


SOUNDS = _sounds()
