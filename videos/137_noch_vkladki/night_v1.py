"""ВЕРСИЯ 1 (сохранена 29.11 перед v2 по ТЗ удержания). Рилс 137 «Ночь и вкладки» — тест нового формата «ночь» (scripts/night_format). frame(t) → SVG 1080×1920.

Тайминг — пословно из voice/words_fixed.json (nf_words.py: начала слов выставлены по огибающей). Планы меняются каждые
1,2–3 с; камера всегда в движении (наезд, дрейф, удары на событиях).
"""
import json
import math
import os

from nf_draw import (desk_and_top, GREEN, ORANGE, RED, base_bg, bump, card, cat, cam, chip, clamp, dima, ease_out, grid, header, name_tag,
                     phone_frame, plate, pop, prog, red_flash, room, stamp, subtitle, svg, txt, week)

HERE = os.path.dirname(os.path.abspath(__file__))
WD = json.load(open(os.path.join(HERE, "voice_v1", "words_fixed.json")))   # версия 1: свой голос в voice_v1/


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


DURATION = round(E(101) + 0.75, 2)

# ---------------------------------------------------------------- субтитры: куски (индексы слов), ключевые слова и цвет
CHUNKS = [((0, 4), {3: ORANGE}), ((5, 10), {8: RED, 9: RED}), ((11, 14), {12: ORANGE, 13: ORANGE, 14: ORANGE}),
          ((15, 16), {16: ORANGE}), ((17, 18), {}), ((19, 24), {24: ORANGE}), ((25, 29), {27: RED, 28: RED, 29: RED}),
          ((30, 34), {34: ORANGE}), ((35, 37), {37: RED}), ((38, 40), {40: ORANGE}), ((41, 44), {43: GREEN, 44: GREEN}),
          ((45, 49), {}), ((50, 52), {52: GREEN}), ((53, 55), {55: ORANGE}), ((56, 61), {56: GREEN, 57: GREEN}),
          ((62, 68), {67: GREEN, 68: GREEN}), ((69, 71), {71: ORANGE}), ((72, 75), {75: RED}), ((76, 80), {80: GREEN}),
          ((81, 83), {83: ORANGE}), ((84, 87), {86: RED, 87: RED}), ((88, 91), {90: GREEN, 91: GREEN}),
          ((92, 96), {94: ORANGE, 95: ORANGE}), ((97, 101), {99: GREEN})]


def _chunks():
    out = []
    for (a, b), key in CHUNKS:
        words = [(WD[i]["word"].replace("«", "«").strip(), S(i)) for i in range(a, b + 1)]
        out.append(dict(t0=S(a) - 0.05, words=words, key={i - a: c for i, c in key.items()}, end=E(b)))
    for k, c in enumerate(out):
        nxt = out[k + 1]["t0"] if k + 1 < len(out) else DURATION
        c["t1"] = min(nxt, c["end"] + 0.7)
    return out


SUBS = _chunks()

LABELS = ["Курсовая: черновик", "как начать курсовую", "10 фактов о котах", "Новости", "почему я не могу начать",
          "кроссовки скидки", "Курсовая: план", "видео: продуктивность", "погода завтра", "мемы", "методичка.pdf",
          "как писать введение"]


def tabs_at(t):
    if t < E(4):
        return int(round(40 * ease_out(prog(t, 0.0, E(4) - 0.05))))
    if t < S(19):
        return 40
    if t < S(30):                                       # «каждый вечер…» — заново с 3 до 18
        return 3 + int(15 * prog(t, S(19), E(29) - S(19)))
    if t < S(34):
        return 18 + int(22 * prog(t, S(30), S(34) - S(30)))
    if t < S(97):
        return 40
    return 1


def chips(t, n, x_right=1010, y_bottom=700, show=5):
    o = []
    frac = 0.0
    for k in range(show):
        idx = n - 1 - k
        if idx < 0:
            break
        lab = LABELS[idx % len(LABELS)]
        w = 300 + len(lab) * 13
        y = y_bottom - k * 92
        a = 1.0 - k * 0.17
        o.append(chip(x_right - w - (k % 2) * 26, y, w, lab, a))
    del frac
    return "".join(o)


# ---------------------------------------------------------------- планы
def room_dima(t, mood="sad", extra="", glow=1.0):
    g = (f'<circle cx="745" cy="1000" r="{560 * glow:.0f}" fill="url(#phoneglow)"/>')
    face = '<circle cx="560" cy="900" r="260" fill="url(#faceglow)"/>'
    return room(t) + g + dima(477, 872, 1.0, t, mood) + face + extra


def p_hook(t):
    """0 с: влёт в комнату — с 50 % дальше за 0,22 с, перелёт, поворот −3°; вкладки сыплются с первого кадра."""
    n = tabs_at(t)
    body = room_dima(t, "sad", chips(t, max(1, n)))
    e = prog(t, 0, 0.24)
    z = 1.5 - 0.5 * ease_out(e) - 0.05 * math.sin(math.pi * prog(t, 0.24, 0.3))
    rot = -3 * (1 - ease_out(prog(t, 0, 0.4)))
    z += 0.08 * bump(t, S(3), 0.35)                     # «сорок» — удар камерой
    z += 0.03 * prog(t, 0.5, 1.6)
    inner = f'<g transform="translate(540 820) rotate({rot:.2f}) scale({z:.4f}) translate(-540 -820)">{body}</g>'
    return inner, dict(tabs=n, done=0, tabs_pop=bump(t, S(3), 0.3))


def p_zero(t):
    body = room_dima(t, "worried", chips(t, 40, show=3))
    c = cam(body, t, 1.95, 3.95, 1.22, 1.3, cx=560, cy=880, dx=-30, punches=[(S(8), 0.06)])
    return c, dict(tabs=40, done=0, done_pop=bump(t, S(8), 0.4), flash=0.9 * bump(t, S(8), 0.6) + 0.5 * bump(t, S(10), 0.5))


def p_lazy(t, t0, t1):
    a = pop(t, S(11), 0.3)
    st = prog(t, S(14) - 0.05, 0.25)
    body = (grid(t) + card(140, 640, 800, "«Я просто ленивый»", "x", a=clamp(a), sc=0.6 + 0.4 * a, strike=st, h=120))
    return cam(body, t, t0, t1, 1.0, 1.07, cy=700, dx=20, punches=[(S(14), 0.05)]), dict(tabs=None, done=None, time=False)


def p_name(t, t0, t1):
    a = pop(t, S(16), 0.3)
    tag = name_tag(90, 690, "ДИМА, 20", 400, 800, a=clamp(a)) if t >= S(16) else ""
    body = room_dima(t, "sad", chips(t, 40, show=4) + tag)
    return cam(body, t, t0, t1, 1.04, 1.12, cx=477, cy=860, dx=24, punches=[(S(16), 0.05), (S(17), 0.03)]), dict(tabs=40, done=0)


def p_week(t, t0, t1):
    d = int(clamp((t - S(19)) / (E(24) - S(19))) * 6.99)
    a = pop(t, S(19) + 0.05, 0.3)
    wk = week(70, 300, d, d + 1, a=clamp(a))
    body = room_dima(t, "sad", chips(t, tabs_at(t)) + f'<g transform="rotate(-5 165 400)">{wk}</g>')
    return cam(body, t, t0, t1, 1.0, 1.08, cx=520, cy=760, dx=-26, punches=[(S(24), 0.04)]), dict(tabs=tabs_at(t), done=0, tabs_pop=0)


def p_tabs(t, t0, t1):
    n = tabs_at(t)
    pp = 0.0
    for i in (26, 27, 29):
        pp = max(pp, bump(t, S(i), 0.3))
    body = room_dima(t, "worried", chips(t, n, show=6) + f'<g transform="rotate(-5 165 400)">{week(70, 300, 6, 7)}</g>')
    return cam(body, t, t0, t1, 1.12, 1.2, cx=600, cy=620, dx=24, punches=[(S(27), 0.04), (S(29), 0.05)]), dict(tabs=n, done=0, tabs_pop=pp)


def p_forty(t, t0, t1):
    n = tabs_at(t)
    body = room_dima(t, "worried", chips(t, n))
    return (cam(body, t, t0, t1, 1.0, 1.06, cx=540, cy=820, dx=20, punches=[(S(34), 0.09)]),
            dict(tabs=n, done=0, tabs_pop=bump(t, S(34), 0.4)))


def p_nol(t, t0, t1):
    body = room_dima(t, "shock" if t > S(37) else "worried", chips(t, 40, show=3))
    return (cam(body, t, t0, t1, 1.38, 1.48, cx=500, cy=880, dx=-20, punches=[(S(37), 0.08)]),
            dict(tabs=40, done=0, done_pop=bump(t, S(37), 0.45), flash=0.95 * bump(t, S(37), 0.7)))


def p_rule(t, t0, t1, num, i_num, gridded):
    bg = grid(t, 0.7) if gridded else ""
    a = pop(t, S(i_num) - 0.05, 0.3)
    big = ""
    if t >= S(i_num) - 0.05:
        big = (f'<g transform="translate(540 900) scale({0.3 + 0.7 * a:.3f})" opacity="{clamp(a * 2):.2f}">'
               f'<circle cx="0" cy="-60" r="300" fill="url(#orangeglow)" opacity=".5"/>'
               + txt(0, 40, num, 300, ORANGE, 900) + '</g>')
    body = bg + big
    return cam(body, t, t0, t1, 1.0, 1.08, cy=900, dx=0), dict(tabs=None, done=None, time=False, plate=(num, S(i_num)))


def p_cards1(t, t0, t1):
    o = grid(t, 0.25, lines=False)
    a1, a2, a3 = pop(t, S(41), 0.3), pop(t, S(42), 0.3), pop(t, S(43), 0.32)
    o += card(130, 520, 820, "«Сорок вкладок»", "x", a=clamp(a1), sc=0.7 + 0.3 * a1, strike=prog(t, S(41) + 0.15, 0.3))
    o += card(130, 650, 820, "«Всё сразу»", "x", a=clamp(a2), sc=0.7 + 0.3 * a2, strike=prog(t, S(42) + 0.15, 0.3))
    o += card(130, 780, 820, "Одна вкладка, одно дело", "ok", a=clamp(a3), sc=0.7 + 0.3 * a3, glow=prog(t, S(44), 0.3))
    return cam(o, t, t0, t1, 1.0, 1.07, cy=700, dx=-16, punches=[(S(44), 0.04)]), dict(tabs=None, done=None, time=False, plate=("№1", -9))


def p_note(t, t0, t1):
    o = grid(t, 0.25, lines=False)
    o += (f'<rect x="120" y="330" width="840" height="760" rx="28" fill="#22242d" stroke="#3a3d4a" stroke-width="5"/>'
          f'<path d="M150,330 h300 a20,20 0 0 1 20,20 v50 h-320 v-50 a20,20 0 0 1 20,-20 Z" fill="#33364a"/>'
          + txt(175, 388, "Курсовая.docx", 30, "#ffffff", 700, "start") +
          '<rect x="120" y="400" width="840" height="6" fill="#33364a"/>')
    for k in range(7):
        o += f'<rect x="180" y="{470 + k * 70}" width="{620 - (k * 53) % 220}" height="22" rx="8" fill="#3a3d4c"/>'
    items = ["10 фактов о котах", "Новости", "кроссовки скидки"]
    t_note = S(50)
    na = pop(t, t_note - 0.05, 0.32)
    if t >= t_note - 0.05:
        o += (f'<g transform="translate(780 900) rotate(4) scale({0.4 + 0.6 * na:.3f}) translate(-780 -900)" opacity="{clamp(na * 2):.2f}">'
              f'<rect x="590" y="700" width="380" height="400" fill="#ffe27a"/><rect x="590" y="700" width="380" height="40" fill="#f2cf55"/>'
              + txt(620, 800, "ПОТОМ:", 40, "#3a2e12", 900, "start") + '</g>')
    for k, lab in enumerate(items):
        ta = S(46 + k)
        if t < ta:
            continue
        ap = pop(t, ta, 0.25)
        x0, y0 = 300 + k * 40, 560 + k * 110
        tf = t_note + 0.1 + k * 0.17
        f = ease_out(prog(t, tf, 0.35))
        x1, y1 = 615, 850 + k * 64
        x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        if f < 1:
            w = 300 + len(lab) * 13
            o += f'<g transform="translate({x:.0f} {y:.0f}) scale({(0.6 + 0.4 * ap) * (1 - 0.5 * f):.3f})">{chip(0, 0, w, lab, clamp(ap) * (1 - f))}</g>'
        if f > 0.6:
            o += f'<g transform="rotate(4 780 900)">{txt(625, y1 + 30, "• " + lab, 32, "#3a2e12", 700, "start")}</g>'
    return cam(o, t, t0, t1, 1.0, 1.08, cx=600, cy=760, dx=18, punches=[(t_note, 0.04)]), dict(tabs=None, done=None, time=False, plate=("№1", -9))


def p_cards2(t, t0, t1):
    o = grid(t, 0.25, lines=False)
    a1, a2 = pop(t, S(56), 0.3), pop(t, S(60), 0.32)
    o += card(130, 600, 820, "«Сяду на весь вечер»", "x", a=clamp(a1), sc=0.7 + 0.3 * a1, strike=prog(t, S(61), 0.3))
    o += card(130, 740, 820, "Две минуты прямо сейчас", "ok", a=clamp(a2), sc=0.7 + 0.3 * a2, glow=prog(t, S(60) + 0.2, 0.3))
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=16, punches=[(S(60), 0.05)]), dict(tabs=None, done=None, time=False, plate=("№2", -9))


def p_timer(t, t0, t1):
    o = grid(t, 0.25, lines=False)
    o += phone_frame(230, 330, 620, 860, "Таймер", "одно дело")
    ts = S(63)
    left = 120 - max(0.0, t - ts) * 1.0
    m, s = int(left // 60), int(left % 60)
    frac = clamp((t - ts) / 120)
    r = 190
    circ = 2 * math.pi * r
    o += (f'<circle cx="540" cy="760" r="{r}" fill="none" stroke="#33364a" stroke-width="26"/>'
          f'<circle cx="540" cy="760" r="{r}" fill="none" stroke="{ORANGE}" stroke-width="26" stroke-linecap="round" '
          f'stroke-dasharray="{circ * (1 - frac) * (t >= ts):.1f} {circ:.1f}" transform="rotate(-90 540 760)"/>')
    sc = 1 + 0.1 * bump(t, ts, 0.3)
    o += f'<g transform="translate(540 790) scale({sc:.3f})">{txt(0, 0, f"{m}:{s:02d}", 110, "#ffffff", 900)}</g>'
    if t >= ts:
        o += txt(540, 1080, "идёт", 36, GREEN, 800)
    o += stamp(560, 600, "НАЧАЛ", t, S(67) - 0.08, rot=-13, size=120)
    return cam(o, t, t0, t1, 1.0, 1.07, cy=760, dx=-14, punches=[(S(67), 0.07)]), dict(tabs=None, done=None, time=False, plate=("№2", -9))


def p_alone(t, t0, t1):
    o = grid(t, 0.45, lines=False) + '<rect x="0" y="1330" width="1080" height="590" fill="#090a14"/>'
    o += '<circle cx="420" cy="900" r="420" fill="url(#phoneglow)" opacity=".5"/>'
    o += dima(420, 880, 0.9, t, "sad", phone=False, look=(0.0, 0.03), body_to=1330)
    a = pop(t, S(75), 0.3)
    if t >= S(75):
        o += (f'<g transform="translate(700 640) scale({a:.3f})"><circle r="48" fill="{RED}"/>'
              f'<path d="M-18,-18 l36,36 m0,-36 l-36,36" stroke="#fff" stroke-width="10" stroke-linecap="round"/></g>')
    return cam(o, t, t0, t1, 1.12, 1.02, cx=420, cy=900, dx=-20, punches=[(S(75), 0.05)]), dict(tabs=None, done=None, time=False, plate=("№3", -9))


def p_cat(t, t0, t1):
    o = grid(t, 0.45, lines=False) + '<rect x="0" y="1330" width="1080" height="590" fill="#090a14"/>'
    o += '<circle cx="330" cy="900" r="380" fill="url(#phoneglow)" opacity=".45"/>'
    o += dima(330, 880, 0.9, t, "smile" if t >= S(79) else "sad", phone=False, look=(0.07, 0.02), body_to=1330)
    ta = S(76)
    j = prog(t, ta, 0.42)
    jy = -260 * math.sin(math.pi * j) * (1 - j)
    jx = 260 * (1 - ease_out(j))
    o += f'<circle cx="790" cy="1080" r="{330 * clamp(j * 1.5):.0f}" fill="url(#greenglow)" opacity=".7"/>'
    o += f'<g transform="translate({jx:.0f} {jy:.0f})">{cat(780, 1190, 0.95, t, look=-1)}</g>'
    a = pop(t, S(80), 0.3)
    if t >= S(80):
        o += (f'<g transform="translate(560 560) scale({a:.3f})"><circle r="58" fill="url(#greenglow)"/><circle r="44" fill="{GREEN}"/>'
              f'<path d="M-19,2 l13,14 l26,-30" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=900, dx=24, punches=[(S(76) + 0.4, 0.04), (S(80), 0.05)]), dict(tabs=None, done=None, time=False, plate=("№3", -9))


def p_kot(t, t0, t1):
    o = grid(t, 0.25, lines=False)
    o += phone_frame(150, 300, 780, 940, "Комментарии", "")
    for k in range(3):
        y = 470 + k * 140
        o += (f'<circle cx="230" cy="{y}" r="34" fill="#3d4152"/><rect x="290" y="{y - 26}" width="{360 - k * 60}" height="20" rx="8" fill="#3d4152"/>'
              f'<rect x="290" y="{y + 8}" width="{460 - k * 90}" height="18" rx="8" fill="#33364a"/>')
    o += '<rect x="190" y="1060" width="700" height="130" rx="65" fill="#2f3240" stroke="#4a4e60" stroke-width="4"/>'
    word = "КОТ"
    ts = S(83) - 0.12
    nshow = sum(1 for k in range(3) if t >= ts + k * 0.09)
    if nshow:
        sc = 1 + 0.18 * bump(t, ts + 0.18, 0.35)
        o += f'<g transform="translate(260 1160) scale({sc:.3f}) translate(-260 -1160)">{txt(260, 1160, word[:nshow], 96, ORANGE, 900, "start")}</g>'
    elif int(t * 2.5) % 2 == 0:
        o += '<rect x="262" y="1090" width="6" height="70" fill="#ffffff"/>'
    o += '<circle cx="830" cy="1125" r="44" fill="#3d5fe0"/><path d="M812,1125 l36,0 m-14,-14 l14,14 l-14,14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>'
    return cam(o, t, t0, t1, 1.0, 1.08, cx=540, cy=1000, dx=14, punches=[(S(83), 0.06)]), dict(tabs=None, done=None, time=False)


def p_merge(t, t0, t1, zoom=(1.0, 1.07)):
    o = grid(t, 0.5)
    ta, tm = S(86) - 0.05, S(89)
    f = ease_out(prog(t, tm, 0.5))
    for k in range(40):
        a = pop(t, ta + k * 0.012, 0.25)
        if a <= 0:
            continue
        gx, gy = 120 + (k % 5) * 175, 360 + (k // 5) * 92
        x, y = gx + (440 - gx) * f, gy + (760 - gy) * f
        o += (f'<g opacity="{clamp(a) * (1 - f):.2f}" transform="translate({x:.0f} {y:.0f}) scale({0.6 + 0.4 * a:.3f})">'
              f'<rect width="150" height="62" rx="20" fill="#3d5fe0"/><circle cx="30" cy="31" r="11" fill="#fff" opacity=".85"/>'
              f'<rect x="52" y="24" width="70" height="14" rx="6" fill="#fff" opacity=".6"/></g>')
    if t >= S(90) - 0.05:
        a = pop(t, S(90) - 0.05, 0.32)
        o += card(130, 700, 820, "Одно закрытое дело", "ok", a=clamp(a), sc=0.5 + 0.5 * a, glow=prog(t, S(90), 0.3), h=120)
    return cam(o, t, t0, t1, zoom[0], zoom[1], cx=540, cy=760, dx=-18, punches=[(S(90), 0.06)]), dict(tabs=None, done=None, time=False)


def p_final(t, t0, t1, zoom=(1.08, 1.0), c=(540, 860)):
    mood = "smile" if t >= S(99) else "sad"
    body = room_dima(t, mood, chips(t, 1, show=1) if t >= S(97) else chips(t, 40)) + cat(860, 1235, 0.55, t, look=-1)
    return (cam(body, t, t0, t1, zoom[0], zoom[1], cx=c[0], cy=c[1], dx=-20, punches=[(S(99), 0.05)]),
            dict(tabs=tabs_at(t), done=1 if t >= S(99) else 0, done_col=GREEN if t >= S(99) else RED, done_pop=bump(t, S(99), 0.45),
                 tabs_pop=bump(t, S(97), 0.35)))


def _plan():
    c = [0.0, 1.95, S(11) - 0.06, S(15) - 0.06, S(19) - 0.06, S(26) - 0.06, S(30) - 0.06, S(35) - 0.06, S(38) - 0.06, S(41) - 0.06,
         S(45) - 0.06, S(53) - 0.06, S(56) - 0.06, S(62) - 0.06, S(69) - 0.06, S(72) - 0.06, S(76) - 0.06, S(81) - 0.06, S(86) - 0.12,
         S(90) - 0.06, S(92) - 0.06, S(97) - 0.06, DURATION]
    fns = [lambda t, a, b: p_hook(t), lambda t, a, b: p_zero(t), p_lazy, p_name, p_week, p_tabs, p_forty, p_nol,
           lambda t, a, b: p_rule(t, a, b, "№1", 40, False), p_cards1, p_note,
           lambda t, a, b: p_rule(t, a, b, "№2", 55, True), p_cards2, p_timer,
           lambda t, a, b: p_rule(t, a, b, "№3", 71, True), p_alone, p_cat, p_kot, p_merge, lambda t, a, b: p_merge(t, a, b, (1.16, 1.22)), p_final,
           lambda t, a, b: p_final(t, a, b, (1.22, 1.3), (560, 900))]
    return [(c[i], c[i + 1], fns[i]) for i in range(len(fns))]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    for a, b, fn in PLAN:
        if a <= t < b or b == DURATION:
            body, hd = fn(t, a, b)
            break
    out = [base_bg(), body]
    out.append(desk_and_top())
    out.append('<rect width="1080" height="1920" fill="url(#vign)"/>')
    out.append(red_flash(clamp(hd.get("flash", 0.0))))
    if hd.get("plate"):
        num, tn = hd["plate"]
        out.append(plate(540, 215, "ПРАВИЛО", num, sc=1 + 0.12 * bump(t, tn, 0.3)))
    out.append(header(t, hd.get("tabs"), hd.get("done"), hd.get("done_col", RED), hd.get("done_pop", 0.0), hd.get("tabs_pop", 0.0),
                      time_str="НОЧЬ · 01:47" if hd.get("time", True) else None))
    for c in SUBS:
        if c["t0"] <= t < c["t1"]:
            out.append(subtitle(t, c))
            break
    return svg("".join(out))


# ---------------------------------------------------------------- звуки владельца (assets/sfx/reels/library.json): пик — на событие
def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры в комнату на 0 с"), ("riser", S(5) - 0.3, "интрига с 0 с: пик перед «и не закончил»"),
         ("keyboard_soft", S(2), "«открыл» — вкладки сыплются"), ("fast_whoosh", S(3), "«сорок» — удар камерой по счётчику"),
         ("fast_glitch", S(8), "«ни одной» — красная вспышка, СДЕЛАНО 0"),
         ("swoosh", c[1], "склейка на сетку «не в лени»"), ("oof", S(14), "«лени» — карточка зачёркнута"),
         ("swoosh", c[2], "склейка в комнату, «Это Дима»"), ("fast_whoosh", S(16), "метка «ДИМА, 20» со стрелкой"),
         ("swoosh", c[3], "склейка, листок недели"), ("keyboard_soft", S(24), "«за курсовую» — садится печатать"),
         ("fast_whoosh", c[4], "склейка ближе к вкладкам"), ("typing", S(26), "«открывает вкладку за вкладкой»"),
         ("swoosh", c[5], "склейка, «к двум ночам»"), ("shock", S(34), "«сорок» — счётчик 40"),
         ("fast_whoosh", c[6], "склейка на лицо"), ("oof", S(37), "«ноль» — красная вспышка"),
         ("swoosh_deep", c[7], "новая часть: правило №1"), ("fast_glitch", S(40), "«один» — №1 встаёт"),
         ("fast_whoosh", S(41), "карточка ✗ «Сорок вкладок»"), ("fast_whoosh", S(42) + 0.05, "карточка ✗ «Всё сразу»"),
         ("level_up", S(44), "«одно дело» — зелёная галочка"),
         ("swoosh", c[9], "склейка на браузер"), ("keyboard_soft", S(47), "лишние вкладки лезут"), ("typing", S(50) + 0.1, "«записывай» — пишется на бумажку"),
         ("swoosh_deep", c[10], "правило №2"), ("fast_glitch", S(55), "«два» — №2"),
         ("fast_whoosh", S(56), "карточка ✗ «весь вечер»"), ("level_up", S(60) + 0.1, "✓ «Две минуты прямо сейчас»"),
         ("swoosh", c[12], "склейка на таймер"), ("keyboard_soft", S(63), "«таймер» — запуск"), ("fast_glitch", S(67) - 0.02, "штамп «НАЧАЛ»"),
         ("swoosh_deep", c[13], "правило №3"), ("fast_glitch", S(71), "«три» — №3"),
         ("swoosh", c[14], "склейка, Дима один"), ("oof", S(75), "«в одиночку» — красный крест"),
         ("swoosh_deep", S(76) + 0.1, "кот запрыгивает рядом"), ("level_up", S(80), "«проще» — зелёная галочка"),
         ("swoosh", c[16], "склейка на комментарии"), ("typing", S(83) - 0.12, "«КОТ» печатается в поле"),
         ("fast_whoosh", S(86), "сорок вкладок высыпали"), ("swoosh", S(89), "вкладки слетаются в одну"),
         ("level_up", S(90), "«закрытым делом» — зелёная карточка"),
         ("swoosh", c[19], "склейка в комнату, вторая часть"), ("fast_whoosh", S(97), "вкладок стало 1"),
         ("level_up", S(99), "«сделал» — СДЕЛАНО 1 зелёным")]
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
