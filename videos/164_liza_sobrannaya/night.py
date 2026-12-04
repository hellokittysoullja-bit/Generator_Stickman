"""Рилс 164 «Все думают, что я собранная» — Лиза от первого лица (batch_20.md). frame(t) → SVG 1080×1920.

Хук: якорь «ВСЕ: ТЫ ТАКАЯ / СОБРАННАЯ / Я: ХАОС» кеглем 110 с кадра 0; офис, Лиза с идеальной папкой (закладки ровно),
вокруг всплывают сердечки-лайки коллег, влёт hook_cam на «собранная»; на «а дома» — дома в куртке среди вещей, вещи летят
из шкафа, на «хаосе» — удар. Коллега (вторая девушка, голос female3): «Как ты всё успеваешь?» — звёздочки. Крупно маска
улыбки на лице Лизы, на «успеваю» сползает; в офисе держит маску и жонглирует бумагами; дома снимает маску — та падает.
Батарея «МАСКА» садится к вечеру; две батареи: «РАБОТА» против «МАСКА». Мягкий крупный план; «И не только» — силуэты
с масками. Переписка с Аней: «Мне сложно.» → «И мне. Давай вместе.», два сердечка. Карточка «СОВЕТ» зачёркнута; Лиза и
Аня рядом. «КОТ»; петля — тот же офис, из папки торчит носок, на «нормально» конфетти.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nikita_common"))
import liza as lzm  # noqa: E402
import liza_scenes as lz  # noqa: E402
import series as sr  # noqa: E402
from liza_scenes import GREEN, ORANGE, PANEL, RED, YEL, bump, clamp, ease_out, pop, txt  # noqa: E402

sr.setup(HERE)
sr.SHAKE = 2.0
sr.CLOCK[0] = False                            # настенных часов офиса нет: в хуке они легли бы под якорь
lz.SWAY = 3.4
lz.PARALLAX = 1800
sr.JUMP_Z = 1.0                                # толчок-склейка сдвигом вбок, без отхода: Лиза не мельчает ниже 45 %
sr.JUMP_DX = 25
F = sr.find
L = sr.line_start
S, E = sr.S, sr.E
LAST = len(sr.WD) - 1
DURATION = round(E(LAST) + 1.3, 2)
HOOK_HIT = round(S(F("собранная")) + 0.05, 3)
HY = 620
T_ANCHOR = E(sr.line_end(1)) + 0.2
INK = "#14121a"


def C(i):
    return S(i) - 0.06


# ---------------------------------------------------------------- вторая девушка (коллега / подруга Аня)
_ANYA = dict(HAIR="#2a1d16", HAIR_SH="#160e0a", HAIR_HI="#5a4030", TOP="#4fa88a", TOP_SH="#357a63", TOP_LINE="#86d6b8")


def anya(cx, cy, s, t, mood="smirk", look=(-0.8, 0.1), hands=None, talk_=None, seed=4.0):
    """Вторая девушка: та же рисовка, тёмное каре и зелёный свитер (глобалы liza.py подменяются на время вызова)."""
    old = {k: getattr(lzm, k) for k in _ANYA}
    oldd = lzm._arm.__defaults__
    for k, v in _ANYA.items():
        setattr(lzm, k, v)
    lzm._arm.__defaults__ = (1.0, _ANYA["TOP"], _ANYA["TOP_SH"])
    try:
        return lzm.liza(cx, cy, s, t, mood, "hands" if hands else "stand", look=look, seed=seed, hands=hands, shade=0.42,
                        talk=sr.talk(t, "f") if talk_ is None else talk_)
    finally:
        for k, v in old.items():
            setattr(lzm, k, v)
        lzm._arm.__defaults__ = oldd


# ---------------------------------------------------------------- предметы
def folder(x, y, s, t, rot=0.0, mess=0.0, sock=0.0):
    """Идеальная папка: синяя обложка, цветные закладки ровным рядом; mess — закладки вкривь, sock — из папки торчит носок."""
    tabs = "".join(
        f'<rect x="{120 - 8 * mess * (k % 2)}" y="{-150 + k * 62 + 14 * mess * math.sin(k * 2.3)}" width="{58 + 26 * mess * (k % 3)}" height="40" rx="8" '
        f'fill="{c}" transform="rotate({mess * (18 * math.sin(k * 1.7 + t * 3)):.1f} 130 {-130 + k * 62})"/>'
        for k, c in enumerate([RED, YEL, GREEN, "#5b8cff", "#ff7fb0"]))
    sk = (f'<g transform="translate(-30 {-190 - 60 * sock}) rotate({-20 + 14 * math.sin(t * 5):.1f})" opacity="{clamp(sock * 3):.2f}">'
          + lz.sock(0, 0, 0.9, 80) + '</g>') if sock > 0 else ""
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s:.2f})">{sk}{tabs}'
            f'<rect x="-140" y="-190" width="280" height="380" rx="18" fill="#2d4fb0"/>'
            f'<rect x="-140" y="-190" width="280" height="380" rx="18" fill="none" stroke="#1a2f70" stroke-width="10"/>'
            f'<rect x="-90" y="-110" width="180" height="70" rx="10" fill="#e8edf3"/>'
            f'<rect x="-60" y="-86" width="120" height="10" rx="5" fill="#9aa6b8"/><rect x="-60" y="-64" width="80" height="10" rx="5" fill="#9aa6b8"/></g>')


def mask(x, y, r, rot=0.0, a=1.0, tired=0.0):
    """Маска улыбки: светлый овал, глаза-дуги «радостные», широкая улыбка, румянец; tired — улыбка кривится."""
    if a <= 0:
        return ""
    sm = 0.32 * (1 - tired)
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({r / 100:.3f})" opacity="{a:.2f}">'
            f'<path d="M-104,-20 L-150,-30 M104,-20 L150,-30" stroke="#c9b48a" stroke-width="6"/>'
            f'<ellipse rx="100" ry="112" fill="#f6f1e6" stroke="#d8cdb6" stroke-width="7"/>'
            f'<path d="M-62,-26 Q-40,-52 -18,-26 M18,-26 Q40,-52 62,-26" stroke="{INK}" stroke-width="10" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="-58" cy="14" rx="20" ry="11" fill="#f08a8a" opacity=".55"/><ellipse cx="58" cy="14" rx="20" ry="11" fill="#f08a8a" opacity=".55"/>'
            f'<path d="M-52,34 Q0,{34 + 100 * sm:.0f} 52,{34 - 14 * tired:.0f}" stroke="{INK}" stroke-width="10" fill="#ffffff" stroke-linecap="round"/></g>')


def battery(x, y, w, h, level, label, col, t, flash=0.0, size=64):
    """Батарея с подписью сверху: level 0…1, цвет заряда; flash — красное мигание пустой батареи."""
    lv = clamp(level)
    fill = col if lv > 0.25 else RED
    blink = 0.55 + 0.45 * math.sin(t * 16) if flash > 0 else 1.0
    return (txt(x + w / 2, y - 28, label, size, "#ffffff", 900)
            + f'<rect x="{x + w / 2 - 50:.0f}" y="{y - 4}" width="100" height="30" rx="8" fill="#9aa6b8"/>'
            f'<rect x="{x}" y="{y + 20}" width="{w}" height="{h}" rx="30" fill="#0c0e16" stroke="#9aa6b8" stroke-width="12"/>'
            f'<rect x="{x + 18}" y="{y + 38 + (h - 36) * (1 - lv):.0f}" width="{w - 36}" height="{(h - 36) * lv:.0f}" rx="16" fill="{fill}" opacity="{blink:.2f}"/>'
            + txt(x + w / 2, y + 20 + h / 2 + 24, f"{round(lv * 100)}%", 68, "#ffffff", 900, extra='stroke="#070b18" stroke-width="10" paint-order="stroke"'))


def card(inner, name="card", col="#1c2236"):
    x, y, w, h = PANEL
    return (f'<rect data-ck="panel" data-n="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="46" fill="{col}" stroke="#9cc0ff" stroke-opacity=".5" stroke-width="7"/>'
            + inner)


def flying(t, t0, n=8, x0=540, y0=200, seed=1.0, spread=480, cols=("#e0574a", "#5b8cff", YEL, "#7fe0a8", "#ff7fb0", "#c9ccd4", "#b04ad9")):
    """Вещи (свитера, носки) летят дугами из точки и падают на пол."""
    o = []
    for k in range(n):
        st = t0 + k * 0.12
        u = clamp((t - st) / 0.7)
        if u <= 0:
            continue
        ex = x0 + spread * math.sin(k * 2.4 + seed)
        ey = 1180 + 60 * math.sin(k * 1.3)
        px = x0 + (ex - x0) * u
        py = y0 + (ey - y0) * u - 300 * math.sin(math.pi * u)
        o.append(f'<rect x="{px - 64:.0f}" y="{py - 26:.0f}" width="128" height="52" rx="18" fill="{cols[k % len(cols)]}" '
                 f'transform="rotate({(1 - u) * 320 + k * 31 + 6 * math.sin(t * 4 + k):.0f} {px:.0f} {py:.0f})"/>')
    return "".join(o)


def silhouette(x, y, s, col, a, t, k):
    """Силуэт человека с маской улыбки на лице: «и не только» — таких много."""
    if a <= 0:
        return ""
    sc = s * (0.6 + 0.4 * ease_out(clamp(a)))
    bob = 10 * math.sin(t * 5 + k)
    return (f'<g transform="translate({x:.0f} {y + bob:.0f}) scale({sc:.2f})" opacity="{clamp(a * 2):.2f}">'
            f'<path d="M-110,330 Q-110,140 0,140 Q110,140 110,330 Z" fill="{col}"/><circle cy="40" r="92" fill="{col}"/>'
            + mask(0, 44, 70) + '</g>')


# ---------------------------------------------------------------- планы
def p_hook(t, t0, t1):
    """Кадр 0: офис, Лиза держит идеальную папку и улыбается, папка подпрыгивает, сердечки-лайки коллег всплывают с кадра 0."""
    hx = 262 + 6 * math.sin(t * 5)
    hand = (hx + 200 * 1.3, HY + 330 * 1.3)
    bob = 22 * abs(math.sin(t * 6))
    o = [sr.defs(), lz.office(t), lz.dust(t, 1), lz.kot_busy(t, -1.2, 860, 1180, 11),
         lz.liza(hx, HY, 1.3, t, "smirk", "hands", look=(0.7, 0.2), seed=1.0, shade=0.42,
                 hands=[(-150, 430), (200 + 12 * math.sin(t * 6), 330 - bob / 1.3)], talk=lz.talk(t)),
         folder(hand[0] + 40, hand[1] - 70 - bob, 0.95 + 0.08 * bump(t, HOOK_HIT, 0.4), t, -8 + 6 * math.sin(t * 6)),
         "".join(lz.sparkle(820 + 120 * math.cos(k * 2.1 + t), 760 + 200 * math.sin(k * 1.7 + t * 1.3), 30, t, k, YEL) for k in range(4))]
    return sr.hook_view("".join(o), t, t1, HOOK_HIT, HY - 127 * 1.3 - 5)


def p_chaos(t, t0, t1):
    """«а дома я в хаосе»: спальня, шкаф распахнут, вещи летят на пол; Лиза в куртке, руки вверх, голова поникла."""
    sp = clamp((t - t0) / 1.0)
    th = S(F("хаосе"))
    hands = [(-200 + 40 * math.sin(t * 9), -60 + 50 * math.sin(t * 8)), (210, -40 + 60 * abs(math.sin(t * 7)))]
    return lz.stage(t, t0, t1, "closet", "panic" if t > th - 0.1 else "shock", (0.6, 0.6), x=320, y=660, pose="hands", hands=hands,
                    head_drop=0.25 * clamp((t - th) / 0.3), jacket=1.0, bg=lz.closet(t, sp, 1.0),
                    extra=flying(t, t0 + 0.05, 8, 860, 600, 1.0, 360), z=(0.92, 1.02), dx=0.5, punches=[(th, 0.07)])


def p_colleague(t, t0, t1):
    """Коллега Аня восхищённо: «Как ты всё успеваешь?» — руки у груди, звёздочки вокруг; Лиза с папкой улыбается и молчит."""
    stars = "".join(lz.sparkle(800 + 190 * math.cos(k * 1.6 + t * 2), 470 + 130 * math.sin(k * 1.6 + t * 2), 30 + 8 * bump(t, S(F("успеваешь")), 0.4), t, k, YEL)
                    for k in range(5))
    col = anya(790, 640, 1.12, t, "wide", (-0.8, 0.1), hands=[(-70, 300 + 20 * math.sin(t * 8)), (70, 300 + 20 * math.sin(t * 8 + 1))])
    fo = folder(330 + 170 * 1.3, 590 + 330 * 1.3 - 70, 0.85, t, -6 + 4 * math.sin(t * 5))
    return lz.stage(t, t0, t1, "office", "smirk", (0.8, 0.0), x=300, y=600, pose="hands", hands=[(-140, 430), (170, 330)], spk=False,
                    extra=col + stars, front=fo, z=(1.02, 0.92), dx=-0.5, punches=[(S(F("успеваешь")), 0.06)])


def p_mask(t, t0, t1):
    """«Я не успеваю»: крупно — на лице маска улыбки; на «успеваю» маска сползает и под ней усталые глаза."""
    tu = S(F("успеваю"))
    u = ease_out(clamp((t - tu + 0.05) / 0.35))
    hx = 540 + 2 * 2.6 * math.sin(t * 1.3 + t0 * 3)
    m = mask(hx + 40 * u, 730 + 260 * u + 6 * math.sin(t * 4), 232, 14 * u + 3 * math.sin(t * 3), 1.0, u)
    return lz.face(t, t0, t1, "tired", (0.0, 0.3), "home_eve", z=(0.94, 1.02), punches=[(tu, 0.04)], extra=m, cy=740, dx=0.5)


def p_try(t, t0, t1):
    """«Я просто очень стараюсь»: офис, Лиза держит маску у лица одной рукой, другой жонглирует бумагами; капли пота."""
    r = 1.3 * 92
    m = mask(330 + 4 * math.sin(t * 7), 600 + 14, r * 0.98, 2 * math.sin(t * 5))
    papers = []
    for k in range(3):
        ph = t * 3.2 + k * 2.09
        px, py = 760 + 150 * math.cos(ph), 760 - 260 * abs(math.sin(ph))
        papers.append(f'<g transform="translate({px:.0f} {py:.0f}) rotate({ph * 60:.0f})"><rect x="-60" y="-80" width="120" height="160" rx="8" fill="#f4f1ea" stroke="#9aa6b8" stroke-width="5"/>'
                      f'<rect x="-36" y="-46" width="72" height="9" rx="4" fill="#9aa6b8"/><rect x="-36" y="-22" width="54" height="9" rx="4" fill="#9aa6b8"/></g>')
    hands = [(-60, 120), (230 + 50 * math.cos(t * 6.4), 280 - 60 * abs(math.sin(t * 6.4)))]
    return lz.stage(t, t0, t1, "office", "focused", (0.8, 0.1), x=330, y=600, pose="hands", hands=hands, spk=False,
                    extra=m + "".join(papers) + sr.sweat(470, 470, t, 1.2), z=(0.92, 1.02), dx=0.5, punches=[(S(F("стараюсь")), 0.06)])


def p_off(t, t0, t1):
    """«чтобы никто не заметил»: дома вечером Лиза снимает маску — рука уводит её вниз, на «заметил» маска падает на пол."""
    tz = S(F("заметил"))
    lift = ease_out(clamp((t - t0 - 0.2) / 0.6))
    fall = clamp((t - tz + 0.25) / 0.35)
    mx = 330 + 230 * lift
    my = 600 + 14 + 260 * lift + 420 * fall * fall
    m = mask(mx, my, 1.3 * 92 * 0.98, 40 * lift + 160 * fall, 1.0, lift)
    hand = (-60 + 200 * lift, 120 + 220 * lift)
    return lz.stage(t, t0, t1, "home_eve", "tired" if lift > 0.4 else "neutral", (0.5, 0.6), x=330, y=600, pose="hands",
                    hands=[(-140, 430), hand], head_drop=0.3 * lift, extra=m, z=(1.02, 0.92), dx=-0.5, punches=[(tz, 0.06)])


def p_battery(t, t0, t1):
    """«Держать маску весь день»: батарея «МАСКА» садится от 100 % к вечеру, часы под ней бегут 9:00 → 19:00."""
    x, y, w, h = PANEL
    u = clamp((t - t0 - 0.1) / (t1 - t0 - 0.2))
    hr = 9 + int(10 * u)
    inner = (battery(x + 110, y + 180, w - 220, 560, 1 - 0.85 * u, "МАСКА", GREEN, t, flash=u > 0.8)
             + txt(x + w / 2, y + h - 110, f"{hr}:00", 90, ORANGE, 900))
    return lz.side(t, t0, t1, card(inner, "bat"), "home_eve", "tired", (0.8, 0.3), (0.9, 1.02), 0.5, [(S(F("день")), 0.05)], head_drop=0.15 * u)


def p_compare(t, t0, t1):
    """«устаёшь сильнее, чем от самой работы»: две батареи — «РАБОТА» ещё половина, «МАСКА» пустая и мигает красным."""
    x, y, w, h = PANEL
    ts = S(F("сильнее"))
    a = clamp(pop(t, t0 + 0.15, 0.3))
    inner = (battery(x + 25, y + 170, 200, 520, 0.08, "МАСКА", GREEN, t, flash=1.0, size=52)
             + f'<g opacity="{a:.2f}">' + battery(x + 295, y + 170, 200, 520, 0.55, "РАБОТА", GREEN, t, size=52) + '</g>'
             + f'<g transform="translate({x + w / 2} {y + h - 150}) scale({1 + 0.25 * bump(t, ts, 0.4):.2f})">' + txt(0, 30, "УСТАЛА", 72, RED, 900) + '</g>')
    return lz.side(t, t0, t1, card(inner, "cmp"), "home_eve", "sad", (0.8, 0.3), (1.02, 0.9), -0.5, [(ts, 0.07)], head_drop=0.2,
                   extra=sr.sweat(330, 470, t, 1.0))


def p_soft(t, t0, t1):
    """«Так часто бывает при СДВГ»: мягкий крупный план, тёплый свет, ладонь на груди, пузырьки света медленно плывут."""
    glow = "".join(f'<circle cx="{540 + 360 * math.sin(k * 1.9 + t * 0.7):.0f}" cy="{(1300 - (t * 90 + k * 160) % 1100):.0f}" r="{14 + 6 * (k % 3)}" '
                   f'fill="#ffe7b0" opacity=".45"/>' for k in range(8))
    return lz.face(t, t0, t1, "neutral", (0.2, 0.2), "home_eve", z=(0.94, 1.04), punches=[(S(F("СДВГ")), 0.03)], extra_back=glow, cy=740, dx=-0.4,
                   pose="hands", hands=[(-40, 300 + 10 * math.sin(t * 3)), (140, 420)], light=("#ffd9a0", 0.14))


def p_many(t, t0, t1):
    """«И не только»: за Лизой один за другим встают силуэты с такими же масками улыбки."""
    cols = ["#3a4a80", "#4d3753", "#2b5a6e", "#5a3d2e"]
    sil = "".join(silhouette(620 + k * 120, 760 - (k % 2) * 60, 0.95, cols[k], clamp(pop(t, t0 + 0.05 + k * 0.12, 0.3)), t, k) for k in range(4))
    return lz.stage(t, t0, t1, "home_eve", "curious", (0.9, 0.0), x=300, y=600, extra_back=sil, z=(0.92, 1.02), dx=0.5,
                    punches=[(S(F("только")), 0.06)])


def _chat(t, msgs, name, buzz=0.0, typing=None):
    x, y, w, h = PANEL
    ph = lz.chat(x, y, w, h, t, msgs, title="Аня", col=GREEN, buzz=buzz, name=name)
    if typing is not None and t >= typing:
        d = "".join(f'<circle cx="{x + w - 190 + k * 46}" cy="{y + h - 140 - 12 * abs(math.sin(t * 8 + k))}" r="14" fill="#ffffff"/>' for k in range(3))
        ph += f'<rect x="{x + w - 230}" y="{y + h - 190}" width="180" height="96" rx="32" fill="#3d5fe0"/>' + d
    return ph


def p_typing(t, t0, t1):
    """«Однажды я сказала подруге честно»: чат с Аней — «Как ты?», Лиза печатает, точки прыгают; на «честно» телефон вздрагивает."""
    tc = S(F("честно"))
    ph = _chat(t, [(t0 + 0.15, "Как ты?", False)], "typ", buzz=0.4 * bump(t, tc, 0.4), typing=t0 + 0.5)
    tap = abs(math.sin(t * 11))
    return lz.side(t, t0, t1, ph, "home_eve", "curious", (0.8, 0.3), (0.9, 1.02), 0.5, [(tc, 0.05)], pose="hands",
                   hands=[(-140, 420), (170 + 30 * tap, 330 - 40 * tap)])


def p_sent(t, t0, t1):
    """«мне сложно»: своё сообщение «Мне сложно.» уходит синим пузырём; Лиза грустно смотрит в телефон."""
    ts = S(F("мне"))
    ph = _chat(t, [(t0 - 3.0, "Как ты?", False), (ts - 0.05, "Мне сложно.", True)], "sent", buzz=0.3 * bump(t, ts, 0.4))
    return lz.side(t, t0, t1, ph, "home_eve", "sad", (0.8, 0.4), (1.02, 0.9), -0.5, [(S(F("сложно")), 0.06)], head_drop=0.15)


def p_reply(t, t0, t1):
    """Аня: «И мне. Давай вместе.» — ответ приходит, на «вместе» два сердечка выпрыгивают из телефона; Лиза поднимает глаза."""
    tv = S(F("вместе"))
    x, y, w, h = PANEL
    ph = _chat(t, [(t0 - 3.0, "Как ты?", False), (t0 - 2.0, "Мне сложно.", True), (S(L(7)) - 0.05, "И мне. Давай вместе.", False)], "rep",
               buzz=0.5 * bump(t, S(L(7)), 0.5))
    a = clamp(pop(t, tv, 0.3))
    hearts = "".join(lz.heart(x + w / 2 + dx_ - 0 * a, y + h - 230 - 120 * ease_out(a) - 14 * abs(math.sin(t * 6 + dx_)), 62 * (0.5 + 0.5 * ease_out(a)), c, clamp(a * 2))
                     for dx_, c in ((-90, RED), (90, "#ff6fa8"))) if a > 0 else ""
    return lz.side(t, t0, t1, ph, "home_eve", "smirk" if t > S(L(7)) + 0.3 else "curious", (0.8, 0.2), (0.9, 1.02), 0.5,
                   [(S(F("мне", 2)), 0.05), (tv, 0.06)], spk=False, extra=hearts)


def p_advice(t, t0, t1):
    """«Стало легче не от совета»: карточка «СОВЕТ» прилетает и на «совета» перечёркивается красным крестом, Лиза выдыхает."""
    tc = S(F("совета"))
    a = clamp(pop(t, t0 + 0.1, 0.3))
    x0, y0 = 720, 720 + 10 * math.sin(t * 4)
    k = ease_out(clamp((t - tc) / 0.3))
    cardv = (f'<g transform="translate({x0:.0f} {y0:.0f}) rotate({-6 + 3 * math.sin(t * 3):.1f}) scale({0.7 + 0.3 * ease_out(a):.2f})" opacity="{clamp(a * 2):.2f}">'
             f'<rect data-ck="panel" data-n="advice" x="-200" y="-120" width="400" height="240" rx="26" fill="#f4f1ea" stroke="#9aa6b8" stroke-width="8"/>'
             + txt(0, 26, "СОВЕТ", 84, "#26346a", 900)
             + (f'<path d="M-170,-90 L{-170 + 340 * k:.0f},{-90 + 180 * k:.0f} M170,-90 L{170 - 340 * k:.0f},{-90 + 180 * k:.0f}" stroke="{RED}" stroke-width="22" '
                f'stroke-linecap="round"/>' if k > 0 else "") + '</g>')
    return lz.stage(t, t0, t1, "home_eve", "neutral" if t < tc else "smirk", (0.8, 0.2), x=310, y=600, extra=cardv, z=(1.02, 0.92), dx=-0.5,
                    punches=[(S(F("легче")), 0.05), (tc, 0.06)])


def p_together(t, t0, t1):
    """«а от того, что больше не одна»: Лиза и Аня рядом, плечом к плечу, сердечки между ними, тёплые лучи — один раз за рилс."""
    to = S(F("одна"))
    hearts = lz.kot_busy(t, t0, 560, 900, 7)
    fr = anya(770, 640, 1.2, t, "smirk", (-0.6, 0.2), hands=[(-150, 380), (110, 420)], talk_=0.0)
    return lz.stage(t, t0, t1, "home_eve", "smirk", (0.7, 0.2), x=330, y=600, pose="hands", hands=[(-140, 430), (160, 380)],
                    extra_back=sr.rays(560, 700, t * 0.8, YEL, 0.10 + 0.06 * bump(t, to, 0.5)), extra=fr + hearts,
                    z=(0.92, 1.04), dx=0.5, punches=[(S(F("больше")), 0.05), (to, 0.07)])


def p_loop(t, t0, t1):
    """Петля: тот же офис, что в хуке, та же папка; из папки торчит носок, закладки вкривь на «Иногда»; на «нормально» — конфетти."""
    ti, tn = S(F("Иногда")), S(F("нормально"))
    mess = ease_out(clamp((t - ti) / 0.4))
    hx = 300 + 6 * math.sin(t * 5)
    bob = 18 * abs(math.sin(t * 6))
    fo = folder(hx + 200 * 1.3 + 40, 600 + 330 * 1.3 - 70 - bob, 0.95 + 0.06 * bump(t, tn, 0.4), t, -8 + 6 * math.sin(t * 6), mess, mess)
    return lz.stage(t, t0, t1, "office", "smirk", (0.8, 0.3), x=hx, y=600, pose="hands", hands=[(-150, 430), (200, 330 - bob / 1.3)],
                    front=fo + sr.confetti(t, tn, 60), z=(0.92, 1.04), dx=-0.3, punches=[(S(F("Собранная")), 0.05), (ti, 0.05), (tn, 0.06)])


def _plan():
    return [
        (0.0, C(F("а"))), (C(F("а")), C(L(2))), (C(L(2)), C(L(3))), (C(L(3)), C(F("Я", 2))), (C(F("Я", 2)), C(F("чтобы"))),
        (C(F("чтобы")), C(L(4))), (C(L(4)), C(F("устаёшь"))), (C(F("устаёшь")), C(L(5))), (C(L(5)), C(F("И"))), (C(F("И")), C(L(6))),
        (C(L(6)), C(F("мне"))), (C(F("мне")), C(L(7))), (C(L(7)), C(L(8))), (C(L(8)), C(F("а", 2))), (C(F("а", 2)), C(L(9))),
        (C(L(9)), C(L(10))), (C(L(10)), DURATION)]


FNS = [p_hook, p_chaos, p_colleague, p_mask, p_try, p_off, p_battery, p_compare, p_soft, p_many, p_typing, p_sent, p_reply, p_advice,
       p_together, lambda t, a, b: lz.kot(t, a, b, S(F("КОТ")) - 0.12, S(F("КОТ")), "home_eve", beats=(S(F("держишь")), S(F("последних")))), p_loop]
PLAN = [(a, b, fn) for (a, b), fn in zip(_plan(), FNS)]
CUTS = [a for a, _, _ in PLAN[1:]]
KEYS = {F("собранная"): GREEN, F("хаосе"): RED, F("успеваешь"): ORANGE, F("успеваю"): RED, F("заметил"): ORANGE, F("маску"): ORANGE,
        F("сильнее"): RED, F("СДВГ"): ORANGE, F("только"): GREEN, F("честно"): ORANGE, F("сложно"): RED, F("вместе"): GREEN,
        F("легче"): GREEN, F("одна"): GREEN, F("КОТ"): ORANGE, F("последних"): RED, F("Иногда"): ORANGE, F("нормально"): GREEN}
SUBS = lz.no_solo(sr.chunks(DURATION, KEYS, solo=True))


def overlay(t):
    return sr.anchor(t, [[("ВСЕ: ", "#ffffff"), ("ТЫ ТАКАЯ", "#ffffff")], [("СОБРАННАЯ", GREEN)], [("Я: ", "#ffffff"), ("ХАОС", RED)]],
                     E(sr.line_end(1)), hits=(HOOK_HIT, S(F("хаосе"))), y0=156, size=110, dy=110)


JUMPS = sr.jump_cuts(PLAN)
JUMPS.pop(1, None)
JUMPS.pop(8, None)                                                   # мягкий крупный план: толчок уводил голову к краю
JUMPS.pop(12, None)                                                  # толчок в плане ответа Ани уводил Лизу к краю
JUMPS.pop(len(PLAN) - 2, None)                                       # и в призыве — телефон к краю
JUMPS[len(PLAN) - 1] = [S(F("Иногда")) - 0.06, S(F("И", 3)) - 0.06]
_frame = sr.make_frame(PLAN, DURATION, SUBS, overlay, JUMPS)


def frame(t):
    """Под якорем хука тряска камеры слабее: макушка Лизы не заходит под якорь и не опускается ниже 45 % кадра."""
    ramp = min(1.0, max(0.0, (t - T_ANCHOR) / 0.4))
    lz.SWAY = 2.6 + 0.8 * ramp
    sr.SHAKE = 1.3 + ramp * 1.3
    return _frame(t)


def _sounds():
    c = CUTS
    s = [("swoosh_deep", 0.10, "влёт камеры на 0 с"), ("level_up", 0.05, "сердечки-лайки всплывают"), ("keyboard_soft", 0.55, "папка подпрыгнула"),
         ("fast_glitch", HOOK_HIT, "«собранная» — удар камерой"), ("riser", S(F("хаосе")), "интрига с 0 с: пик на «хаосе»"),
         ("swoosh", c[0], "склейка: дома"), ("typing", c[0] + 0.15, "вещи летят из шкафа"), ("oof", S(F("хаосе")), "«хаосе» — удар"),
         ("fast_whoosh", c[1], "коллега"), ("level_up", S(F("успеваешь")), "звёздочки восхищения"),
         ("swoosh_deep", c[2], "крупно: маска"), ("shock", S(F("успеваю")), "маска сползает"),
         ("fast_whoosh", c[3], "офис: держит маску"), ("typing", S(F("очень")), "бумаги жонглируются"),
         ("swoosh", c[4], "дома: снимает маску"), ("oof", S(F("заметил")), "маска упала"),
         ("swoosh_deep", c[5], "батарея маски"), ("typing", S(F("весь")), "заряд уходит"),
         ("fast_whoosh", c[6], "две батареи"), ("shock", S(F("сильнее")), "«МАСКА» пустая, мигает"), ("keyboard_soft", c[6] + 0.15, "батарея «РАБОТА»"),
         ("swoosh", c[7], "мягкий крупный план"), ("keyboard_soft", S(F("СДВГ")), "«СДВГ» — мягкий толчок"),
         ("fast_whoosh", c[8], "силуэты"), ("level_up", S(F("только")), "силуэты с масками встали"),
         ("swoosh_deep", c[9], "чат с Аней"), ("keyboard_soft", c[9] + 0.15, "«Как ты?»"), ("typing", c[9] + 0.5, "Лиза печатает"),
         ("fast_glitch", S(F("честно")), "телефон вздрогнул"),
         ("swoosh", c[10], "отправлено"), ("keyboard_soft", S(F("мне")), "«Мне сложно.» ушло"),
         ("fast_whoosh", c[11], "ответ Ани"), ("keyboard_soft", S(L(7)), "сообщение пришло"), ("level_up", S(F("вместе")), "два сердечка"),
         ("swoosh_deep", c[12], "карточка «СОВЕТ»"), ("shock", S(F("совета")), "совет перечёркнут"),
         ("swoosh", c[13], "вдвоём"), ("level_up", S(F("одна")), "«не одна» — лучи"),
         ("swoosh", c[14], "склейка на комментарии"), ("typing", S(F("КОТ")) - 0.12, "«КОТ» печатается"), ("keyboard_soft", S(F("последних")), "кот запрыгнул"),
         ("fast_whoosh", c[15], "петля: тот же офис"), ("oof", S(F("Иногда")), "закладки съехали, носок"), ("level_up", S(F("нормально")), "конфетти")]
    for j in sorted(x for js in JUMPS.values() for x in js):
        if min(abs(a - j) for _, a, _ in s) > 0.5:
            s.append(("swoosh", j, "толчок камеры"))
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in s]


SOUNDS = _sounds()
