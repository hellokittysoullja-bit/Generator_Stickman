"""SAVAGE, серия 4 «Теперь я понимаю» — финал заказного мини-сериала (brief.md), не канал «Напарник». Код кадра — общий
(videos/savage_common/kit.py); здесь сцены, план и звуки. Имя героя на экране не появляется. Сумм нет нигде:
показатели — число кандидатов и статусы, вознаграждение — «по условиям программы».
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import brand  # noqa: E402
import hero  # noqa: E402
import kit  # noqa: E402
from kit import GREEN, RED, cam, clamp, ease_out, esc, lerp, pop, prog  # noqa: E402

W = kit.Words(HERE)
WD = W.WD
s, e = W.s, W.e


def at(k, word):
    return W.at(k, word, exact=True)
DURATION = round(e(7) + 8.4, 2)
FIN0 = e(7) + 0.5


def p_laptop(mood, A=(560, 700, 1.02), B=(570, 690, 1.12), look=(0.45, 0.6), punches=()):
    def f(t, a, b):
        m = mood(t) if callable(mood) else mood
        return cam(kit.at_laptop(t, W, m, look, nod=True), t, a, b, A, B, punches=punches)
    return f


# ---------------------------------------------------------------- кабинет агента: показатели без денег
WIN = (140, 400, 800, 820)
TILES = [("Кандидаты", 5), ("Регистрации", 3), ("В команде", 2)]
ROWS = [("Кандидат 1", "В команде", GREEN), ("Кандидат 2", "Регистрация", GREEN), ("Кандидат 3", "Обучение", "#4f86ff"),
        ("Кандидат 4", "Ждёт ответа", "#8f9bbf")]
COND_T = at(1, "условий") - 0.1


def dash(t, t0=0.0, bars=False):
    x, y, w, h = WIN
    o = [kit.screen_bg(t, "#05070e"), kit.window(x, y, w, h, "Кабинет агента")]
    tw = (w - 100 - 40) / 3
    for k, (name, n) in enumerate(TILES):
        tx = x + 50 + k * (tw + 20)
        v = int(round(n * ease_out(prog(t, t0 + 0.2 + k * 0.15, 0.8))))
        o.append(f'<rect x="{tx:.0f}" y="{y + 120}" width="{tw:.0f}" height="170" rx="24" fill="#111a35" stroke="#24356a" stroke-width="3"/>'
                 f'<g data-ck="label" data-n="tile{k}"><text x="{tx + tw / 2:.0f}" y="{y + 215}" font-family="Onest" font-weight="900" font-size="72" '
                 f'fill="{GREEN if k == 2 else "#ffffff"}" text-anchor="middle">{v}</text>'
                 f'<text x="{tx + tw / 2:.0f}" y="{y + 265}" font-family="Onest" font-weight="700" font-size="28" fill="#8f9bbf" text-anchor="middle">{name}</text></g>')
    if bars:                                             # новые кандидаты по неделям — растут
        o.append(f'<g data-ck="label" data-n="bh"><text x="{x + 50}" y="{y + 360}" font-family="Onest" font-weight="800" font-size="34" fill="#ffffff">'
                 f'Новые кандидаты по неделям</text></g>')
        for k, hgt in enumerate((0.25, 0.45, 0.6, 1.0)):
            bh = 300 * hgt * ease_out(prog(t, t0 + 0.3 + k * 0.2, 0.6))
            bx = x + 90 + k * 170
            col = GREEN if k == 3 else "#4f86ff"
            o.append(f'<rect x="{bx}" y="{y + 720 - bh:.0f}" width="110" height="{bh:.0f}" rx="14" fill="{col}"/>'
                     f'<text x="{bx + 55}" y="{y + 770}" font-family="Onest" font-weight="700" font-size="26" fill="#8f9bbf" text-anchor="middle">нед. {k + 1}</text>')
        return "".join(o)
    for k, (name, st, col) in enumerate(ROWS):
        yy = y + 320 + k * 100
        a = clamp((t - t0 - 0.4 - k * 0.12) / 0.3)
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 50}" y="{yy}" width="{w - 100}" height="84" rx="20" fill="#111a35"/>'
                 f'<g data-ck="label" data-n="row{k}"><text x="{x + 80}" y="{yy + 54}" font-family="Onest" font-weight="700" font-size="32" fill="#ffffff">{name}</text></g>'
                 f'<rect x="{x + w - 330}" y="{yy + 16}" width="250" height="52" rx="26" fill="{col}" opacity=".2"/>'
                 f'<g data-ck="label" data-n="st{k}"><text x="{x + w - 205}" y="{yy + 52}" font-family="Onest" font-weight="800" font-size="28" fill="{col}" '
                 f'text-anchor="middle">{st}</text></g></g>')
    ca = pop(t, COND_T, 0.32)
    if ca > 0:                                          # вознаграждение — без суммы, по условиям программы
        cy = y + h - 120
        o.append(f'<g opacity="{clamp(ca * 2):.2f}" transform="translate(540 {cy + 40}) scale({0.7 + 0.3 * ca:.3f}) translate(-540 {-(cy + 40)})">'
                 f'<rect x="{x + 50}" y="{cy}" width="{w - 100}" height="84" rx="20" fill="#0f2e1f" stroke="{GREEN}" stroke-width="4"/>'
                 f'<g data-ck="label" data-n="cond"><text x="540" y="{cy + 54}" font-family="Onest" font-weight="800" font-size="32" fill="{GREEN}" '
                 f'text-anchor="middle">Вознаграждение: по условиям программы</text></g></g>')
    return "".join(o)


def p_dash(A, B, bars=False, punches=()):
    return lambda t, a, b: cam(dash(t, a if bars else 0.0, bars), t, a, b, A, B, punches=punches)


# ---------------------------------------------------------------- кто что делает
ROLE_T = (s(3) + 0.25, at(3, "модели") - 0.1)


def roles(t):
    o = [f'<rect data-ck="scene" {kit.FULL} fill="#071027"/>', f'<ellipse cx="540" cy="700" rx="760" ry="700" fill="url(#bluglow)" opacity=".3"/>']
    for k, (x, title, sub, t0) in enumerate([(300, "Агент", "поиск и привлечение", ROLE_T[0]), (780, "Модели 18+", "работают в команде", ROLE_T[1])]):
        a = pop(t, t0, 0.35)
        if a <= 0:
            continue
        y = 700
        o.append(f'<g opacity="{clamp(a * 2):.2f}" transform="translate({x} {y}) scale({0.6 + 0.4 * a:.3f}) translate({-x} {-y})">'
                 f'<rect x="{x - 210}" y="{y - 250}" width="420" height="520" rx="40" fill="#0f1a38" stroke="{"#4f86ff" if k == 0 else GREEN}" stroke-width="5"/>')
        if k == 0:
            o.append(f'<circle cx="{x}" cy="{y - 90}" r="100" fill="#1c2a4f"/>' + hero.face(x, y - 84, 0.72, t, "focused", (0.2, 0.1), 2.0, 0.08))
        else:
            o.append(kit.avatar(x, y - 90, 100, "person", col="#1f3a2e"))
        o.append(f'<g data-ck="label" data-n="role{k}"><text x="{x}" y="{y + 90}" font-family="Onest" font-weight="900" font-size="46" fill="#ffffff" text-anchor="middle">{title}</text>'
                 f'<text x="{x}" y="{y + 150}" font-family="Onest" font-weight="700" font-size="32" fill="#c9d4f2" text-anchor="middle">{sub}</text>'
                 + (f'<text x="{x}" y="{y + 200}" font-family="Onest" font-weight="900" font-size="32" fill="{RED}" text-anchor="middle">SAVAGE</text>' if k else "")
                 + '</g></g>')
    return "".join(o)


def p_roles(A, B, punches=()):
    return lambda t, a, b: cam(roles(t), t, a, b, A, B, punches=punches)


# ---------------------------------------------------------------- карточки по одной
CARDS = ["Готовая команда SAVAGE", "Персональная реферальная ссылка", "Помощь наставника", "Обучение с нуля",
         "Возможность получать вознаграждение за привлечённых моделей"]
CARD_T = [e(3) + 0.35 + k * 0.95 for k in range(5)]


def cards(t, glow_team=None):
    o = [f'<rect data-ck="scene" {kit.FULL} fill="#071027"/>', kit.sparks(t, 18, 4)]
    for k, txt in enumerate(CARDS):
        a = pop(t, CARD_T[k], 0.35)
        if a <= 0:
            continue
        y = 300 + k * 175
        x0 = 120 + 80 * (1 - ease_out(clamp(a)))
        hl = glow_team is not None and t >= glow_team and k in (0, 2)
        lines = kit.text_lines(txt.split(), 36, 620)
        o.append(f'<g opacity="{clamp(a * 2):.2f}" transform="translate({x0 - 120:.1f} 0)">'
                 f'<rect x="125" y="{y + 10}" width="840" height="150" rx="34" fill="#000" opacity=".45"/>'
                 f'<rect x="120" y="{y}" width="840" height="150" rx="34" fill="{"#123323" if hl else "#0f1a38"}" stroke="{GREEN if hl or k == 4 else "#24356a"}" stroke-width="4"/>'
                 f'<circle cx="205" cy="{y + 75}" r="44" fill="{GREEN}"/>'
                 f'<text x="205" y="{y + 90}" font-family="Onest" font-weight="900" font-size="40" fill="#05210f" text-anchor="middle">{k + 1}</text>'
                 f'<g data-ck="label" data-n="card{k}">')
        for li, ln in enumerate(lines):
            yy = y + 75 + (li - (len(lines) - 1) / 2) * 46 + 13
            o.append(f'<text x="280" y="{yy:.0f}" font-family="Onest" font-weight="800" font-size="36" fill="#ffffff">{esc(" ".join(ln))}</text>')
        o.append('</g></g>')
    return "".join(o)


def p_cards(A, B, glow_team=None, punches=()):
    return lambda t, a, b: cam(cards(t, glow_team), t, a, b, A, B, punches=punches)


# ---------------------------------------------------------------- герой на фоне логотипа
def p_logo_hero(A, B, punches=()):
    def f(t, a, b):
        o = [f'<rect data-ck="scene" {kit.FULL} fill="#060c1e"/>', kit.sparks(t, 30, 21),
             f'<ellipse cx="540" cy="300" rx="600" ry="320" fill="url(#redglow)" opacity="{0.45 + 0.08 * math.sin(t * 2.4):.2f}"/>',
             '<g>' + brand.logo(540, 300, 150, bar=1.0, glow=0.6) + '</g>',
             f'<ellipse cx="540" cy="1250" rx="300" ry="36" fill="#000" opacity=".55"/>']
        u = clamp((t - a) / 0.6)
        gx, gy = lerp(200, 280, ease_out(u)), lerp(330, 170, ease_out(u)) + 12 * math.sin(t * 3)
        o.append(hero.myavsik(540, 680, 0.66, t, "happy" if W.talk(t) == 0 else "smirk", "hands", look=(0.0, 0.0), seed=2.0,
                              hands=[(-170, 470), (gx, gy)], shade=0.35, face_shade=0.08, light=("#ffb0b0", 0.08), talk=W.talk(t)))
        return cam("".join(o), t, a, b, A, B, punches=punches)
    return f


# ---------------------------------------------------------------- финальные надписи по очереди
FINAL = [[("СТАНЬ АГЕНТОМ-СКАУТЕРОМ", GREEN)], [("ПРИСОЕДИНЯЙСЯ", "#ffffff"), ("К НАШЕЙ КОМАНДЕ", "#ffffff")],
         [("ПОЛУЧИ СВОЮ", "#ffffff"), ("РЕФЕРАЛЬНУЮ ССЫЛКУ", "#ffffff")], [("НАБОР ОТ 18 ЛЕТ", RED)],
         [("НАПИШИ НАМ, ЧТОБЫ", "#ffffff"), ("УЗНАТЬ ПОДРОБНОСТИ", "#ffffff")]]
LOGO_T = FIN0 + 0.05
FIN_T = [FIN0 + 0.85 + k * 1.05 for k in range(5)]


def p_final(t, a, b):
    z = 1.0 + 0.015 * (t - a)
    o = [f'<rect data-ck="scene" {kit.FULL} fill="#050a1a"/>', f'<ellipse cx="540" cy="680" rx="760" ry="820" fill="url(#bluglow)" opacity=".35"/>', kit.sparks(t)]
    pa = pop(t, LOGO_T, 0.3)
    sc = (0.6 + 0.4 * pa) * (1 + 0.06 * kit.bump(t, LOGO_T, 0.4))
    o.append(f'<circle cx="540" cy="250" r="{460 * clamp(pa):.0f}" fill="url(#redglow)" opacity="{0.5 * clamp(pa):.2f}"/>'
             f'<g transform="translate(540 250) scale({sc:.3f}) translate(-540 -250)" opacity="{clamp(pa * 2):.2f}">'
             + brand.logo(540, 250, 150, bar=ease_out(prog(t, LOGO_T + 0.1, 0.4)), glow=0.8) + '</g>')
    y = 470
    for k, item in enumerate(FINAL):
        o.append(kit.big_text(item, t, FIN_T[k], y, size=48, name=f"fin{k}", pitch=62))
        y += 62 * len(item) + 34
    return f'<g transform="translate(540 679) scale({z:.4f}) translate(-540 -679)">{"".join(o)}</g>'


# ---------------------------------------------------------------- субтитры и план
KEY = {"savage": GREEN, "реферальной": GREEN, "условий": GREEN, "программы": GREEN, "команды": GREEN, "командой": GREEN,
       "помогаем": GREEN, "направление": GREEN, "развиваться": GREEN, "пути": GREEN, "один": RED, "самостоятельно": RED, "не": None}
KEY = {k: v for k, v in KEY.items() if v}
SUBS = kit.Subs(WD, DURATION, KEY)


def _plan():
    T = [0.0, at(1, "привлечённых") - 0.1, at(1, "Размер") - 0.12, s(2) - 0.08, at(2, "самостоятельно") - 0.1, s(3) - 0.1,
         at(3, "а") - 0.1, e(3) + 0.25, CARD_T[3] - 0.1, s(4) - 0.08, at(4, "со") - 0.1, s(5) - 0.08, at(5, "и") - 0.1, s(6) - 0.08,
         at(6, "чем") - 0.1, at(6, "А") - 0.1, at(6, "котором") + 0.2, s(7) - 0.12, at(7, "возможно") - 0.1, FIN0]
    F = [p_dash((540, 800, 0.98), (540, 820, 1.04), punches=[(0.3, 0.03)]),
         p_laptop("focused", (560, 700, 1.02), (560, 690, 1.12)),
         p_dash((540, 860, 1.04), (540, 880, 1.1), punches=[(COND_T, 0.03)]),
         p_laptop("curious", (560, 660, 1.1), (560, 620, 1.26), look=(0.2, 0.4)),
         p_laptop("curious", (560, 710, 1.0), (560, 700, 1.08), look=(0.4, 0.6)),
         p_roles((540, 720, 0.94), (540, 680, 1.03), punches=[(ROLE_T[0], 0.03)]),
         p_roles((540, 720, 1.0), (540, 710, 1.05), punches=[(ROLE_T[1], 0.03)]),
         p_cards((540, 660, 0.94), (540, 700, 1.02), punches=[(x, 0.015) for x in CARD_T[:3]]),
         p_cards((540, 760, 1.0), (540, 770, 1.05), punches=[(x, 0.015) for x in CARD_T[3:]]),
         p_laptop("curious", (560, 700, 1.04), (560, 690, 1.12), look=(0.3, 0.5)),
         p_laptop("sad", (560, 630, 1.16), (560, 620, 1.26), look=(0.0, 0.4)),
         p_cards((540, 700, 0.98), (540, 690, 1.02), glow_team=at(5, "часть") - 0.05, punches=[(at(5, "часть"), 0.03)]),
         p_laptop("happy", (560, 720, 1.0), (560, 680, 1.16), look=(0.3, 0.5)),
         p_laptop("neutral", (560, 640, 1.12), (560, 630, 1.2), look=(0.2, 0.3)),
         p_laptop("tired", (560, 700, 1.04), (560, 710, 1.1), look=(0.3, 0.6)),
         p_dash((540, 800, 1.0), (540, 820, 1.06), bars=True),
         p_laptop("happy", (560, 630, 1.16), (560, 615, 1.28), look=(0.0, 0.1)),
         p_logo_hero((540, 720, 1.0), (540, 700, 1.05), punches=[(s(7), 0.02)]),
         p_logo_hero((540, 620, 1.08), (540, 610, 1.14)),
         p_final]
    T.append(DURATION)
    assert len(F) == len(T) - 1, (len(F), len(T))
    return [(T[i], T[i + 1], F[i]) for i in range(len(F))]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    return kit.compose(t, PLAN, [], SUBS, FIN0, DURATION)


def _sounds():
    sw = ["fast_whoosh", "swoosh"]
    lst = [(sw[k % 2], x, f"склейка {k + 1}") for k, x in enumerate(CUTS[:-1])]
    lst += [("swoosh_deep", 0.15, "вход: кабинет агента"), ("keyboard_soft", 0.35, "показатели считаются"),
            ("keyboard_soft", 0.75, "строки статусов"), ("level_up", COND_T, "«Вознаграждение: по условиям программы»"),
            ("typing", at(2, "самостоятельно"), "герой задумался"),
            ("keyboard_soft", ROLE_T[0], "карточка «Агент»"), ("keyboard_soft", ROLE_T[1], "карточка «Модели 18+»")]
    lst += [("keyboard_soft" if k < 4 else "level_up", x, f"карточка {k + 1}") for k, x in enumerate(CARD_T)]
    lst += [("level_up", at(5, "часть"), "«ты часть команды»: карточки команды зеленеют"),
            ("typing", s(6) + 0.3, "герой смотрит свои результаты"), ("keyboard_soft", CUTS[14] + 0.3, "столбики растут"),
            ("riser", s(7) - 0.1, "подъём к логотипу за героем"), ("shock", s(7) - 0.1, "логотип SAVAGE"),
            ("swoosh_deep", FIN0 - 0.2, "уход к финальным надписям"), ("shock", LOGO_T, "удар на логотипе")]
    lst += [("swoosh" if k % 2 else "keyboard_soft", x, f"финальная надпись {k + 1}") for k, x in enumerate(FIN_T)]
    lst += [("typing", at(2, "То") + 0.1, "герой печатает вопрос"), ("typing", s(5) + 0.4, "герой отвечает в чат"),
            ("keyboard_soft", s(6) + 1.0, "герой листает результаты"), ("keyboard_soft", CARD_T[4] + 0.9, "карточки собраны")]
    lst += [("level_up", FIN_T[0] + 0.1, "«СТАНЬ АГЕНТОМ-СКАУТЕРОМ»"), ("swoosh_deep", FIN_T[4] + 1.0, "финал держится"),
            ("riser", FIN_T[4] + 1.8, "последний подъём")]
    return kit.sounds(lst)


SOUNDS = _sounds()
