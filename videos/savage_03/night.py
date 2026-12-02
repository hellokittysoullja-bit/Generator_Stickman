"""SAVAGE, серия 3 «Первый результат» — заказной мини-сериал (brief.md), не канал «Напарник». Код кадра — общий
(videos/savage_common/kit.py); здесь сцены, план монтажа и звуки. Имя героя на экране и в субтитрах не появляется.
Денег и выплат за регистрацию на экране нет.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import hero  # noqa: E402
import kit  # noqa: E402
from kit import GREEN, RED, cam, clamp, ease_out, esc, lerp, pop, prog  # noqa: E402

W = kit.Words(HERE)
WD = W.WD
s, e, at = W.s, W.e, W.at
DURATION = round(e(12) + 5.0, 2)
FIN0 = e(12) + 0.5


def p_laptop(mood, A=(560, 700, 1.02), B=(570, 690, 1.12), look=(0.45, 0.6), hands=None, punches=()):
    def f(t, a, b):
        m = mood(t) if callable(mood) else mood
        if hands is None:
            body = kit.at_laptop(t, W, m, look)
        else:                                            # руки вверх над ноутбуком (радость)
            u = ease_out(prog(t, hands, 0.3))
            hy = lerp(372, 40, u) + 14 * math.sin(t * 9) * u
            body = (kit.room(t) + kit.laptop_back(560, 1030, 1.0, glow=1.0, front=False, t=t)
                    + hero.myavsik(560, 700, 0.95, t, m, "hands", look=look, seed=2.0, hands=[(lerp(-180, -270, u), hy), (lerp(200, 270, u), hy)],
                                   shade=0.4, face_shade=0.12, light=("#7dffb0", 0.25 * u), talk=W.talk(t))
                    + kit.laptop_back(560, 1030, 1.0, glow=1.0, back=False) + kit.desk(1.0)
                    + f'<circle cx="560" cy="560" r="{420 * u:.0f}" fill="url(#grnglow)" opacity="{0.4 * u * (1 - prog(t, hands + 0.4, 1.2)):.2f}"/>')
        return cam(body, t, a, b, A, B, punches=punches)
    return f


def p_hphone(mood, A=(540, 640, 1.0), B=(540, 620, 1.08), look=(0.0, 0.75)):
    def f(t, a, b):
        m = mood(t) if callable(mood) else mood
        return cam(kit.hero_phone(t, W, m, look), t, a, b, A, B, punches=[(a + 0.05, 0.02)])
    return f


# ---------------------------------------------------------------- 1. обучение: уроки и подсказки наставника
WIN = (140, 400, 800, 760)
LESSONS = [("Как устроена команда SAVAGE", True), ("Где искать кандидатов", False), ("Как правильно общаться", False), ("Честные условия", False)]
TIPS = [("Находи тех, кому интересно", at(1, "находить")), ("Расскажи о команде", at(1, "рассказывать")), ("Предложи присоединиться", at(1, "предлагать"))]


def lessons(t, dim=0.0):
    x, y, w, h = WIN
    o = [kit.screen_bg(t, "#05070e"), kit.window(x, y, w, h, "Обучение SAVAGE"), f'<g opacity="{1 - 0.9 * dim:.2f}">']
    o.append(f'<g data-ck="label" data-n="lhead"><text x="{x + 50}" y="{y + 150}" font-family="Onest" font-weight="900" font-size="42" fill="#ffffff">'
             f'Курс агента</text></g>')
    pr = 0.25 + 0.1 * clamp((t - 2) / 10)
    o.append(f'<rect x="{x + 50}" y="{y + 180}" width="{w - 100}" height="16" rx="8" fill="#1b2747"/>'
             f'<rect x="{x + 50}" y="{y + 180}" width="{(w - 100) * pr:.0f}" height="16" rx="8" fill="{GREEN}"/>')
    for k, (name, done) in enumerate(LESSONS):
        yy = y + 240 + k * 120
        a = clamp((t - 0.1 - k * 0.12) / 0.3)
        cur = k == 1
        o.append(f'<g opacity="{a:.2f}"><rect x="{x + 50}" y="{yy}" width="{w - 100}" height="96" rx="22" fill="{"#16224a" if cur else "#111a35"}" '
                 f'stroke="{GREEN if done else ("#4f86ff" if cur else "#1f2c52")}" stroke-width="3"/>'
                 f'<circle cx="{x + 100}" cy="{yy + 48}" r="24" fill="{GREEN if done else "#1f2c52"}"/>'
                 f'<text x="{x + 100}" y="{yy + 60}" font-family="Onest" font-weight="900" font-size="30" fill="#05210f" text-anchor="middle">{"✓" if done else ""}</text>'
                 f'<g data-ck="label" data-n="les{k}"><text x="{x + 145}" y="{yy + 60}" font-family="Onest" font-weight="700" font-size="34" fill="#ffffff">'
                 f'{k + 1}. {esc(name)}</text></g></g>')
    return "".join(o) + '</g>'


def tip(x, y, text, t, t0, name, col="#4f86ff"):
    a = pop(t, t0, 0.32)
    if a <= 0:
        return ""
    w = kit.nf_draw.font(36).getlength(text) * 0.95 + 70
    cx = x + w / 2
    return (f'<g transform="translate({cx:.0f} {y + 40}) scale({0.6 + 0.4 * a:.3f}) translate({-cx:.0f} {-(y + 40)})" opacity="{clamp(a * 2):.2f}">'
            f'<rect x="{x + 5}" y="{y + 9}" width="{w:.0f}" height="80" rx="24" fill="#000" opacity=".5"/>'
            f'<rect x="{x}" y="{y}" width="{w:.0f}" height="80" rx="24" fill="#0f1f45" stroke="{col}" stroke-width="4"/>'
            f'<g data-ck="label" data-n="{name}"><text x="{x + 35}" y="{y + 53}" font-family="Onest" font-weight="800" font-size="36" fill="#ffffff">{esc(text)}</text></g></g>')


def p_lessons(A, B, tips=False, punches=()):
    def f(t, a, b):
        o = lessons(t, clamp((t - TIPS[0][1] + 0.1) / 0.3) if tips else 0.0)
        if tips:                                         # подсказки наставника поверх уроков (уроки гаснут)
            for k, (txt, t0) in enumerate(TIPS):
                o += tip(150 + 50 * k, 560 + k * 130, txt, t, t0, f"tip{k}")
        return cam(o, t, a, b, A, B, punches=punches)
    return f


MENTOR = kit.Chat([
    dict(who="z", text="Ничего страшного. Мы поможем тебе разобраться и покажем, как правильно общаться.", ta=s(3) - 0.1, green={"поможем"}),
    dict(who="z", text="Отлично! Это твой первый результат в команде SAVAGE.", ta=s(12) - 0.1, green={"первый", "результат"}),
], head=("team", "V", "Наставник", "в сети"), box=(140, 330, 800, 900), frame="window", maxw=600)


def p_mentor(A, B, punches=()):
    return lambda t, a, b: cam(kit.screen_bg(t, "#05070e") + MENTOR.draw(t)
                               + '<rect data-ck="panel" data-n="lap" x="112" y="302" width="856" height="956" rx="30" fill="none" stroke="#2a3150" stroke-width="8"/>',
                               t, a, b, A, B, punches=punches)


# ---------------------------------------------------------------- 2. переписка с кандидаткой (аватар без фото)
CAND = kit.Chat([
    dict(who="m", text="Привет! Ты рассматриваешь возможность онлайн-работы моделью?", ta=s(4) + 0.15),
    dict(who="f", text="А что для этого нужно?", ta=s(5) - 0.1),
    dict(who="m", text="Могу рассказать подробнее и познакомить с командой SAVAGE.", ta=at(6, "и") - 0.1, green={"savage."}),
    dict(who="f", text="Хорошо, расскажите.", ta=s(7) - 0.1, green={"хорошо,"}),
], head=("person", "", "Кандидатка, 18+", "в сети"))
CAND.msgs[3]["green"] = {"хорошо"}


def p_cand(A, B, rot=0.0, punches=()):
    return lambda t, a, b: cam(kit.screen_bg(t) + CAND.draw(t), t, a, b, A, B, punches=punches, rot=rot, enter=0.015)


# ---------------------------------------------------------------- 3. советы наставника
ADV = [("Не дави на человека", at(10, "уговаривать") - 0.2), ("Отвечай честно", at(10, "честно")),
       ("Объясняй условия заранее", at(10, "условиях")), ("Оставляй человеку право выбора", at(10, "Решение"))]


def advice(t, focus=None):
    o = [f'<rect data-ck="scene" {kit.FULL} fill="#071027"/>',
         f'<ellipse cx="540" cy="700" rx="760" ry="700" fill="url(#bluglow)" opacity="{0.3 + 0.05 * math.sin(t * 2):.2f}"/>']
    o.append('<g data-ck="label" data-n="advh"><text x="540" y="300" font-family="Onest" font-weight="900" font-size="56" fill="#ffffff" text-anchor="middle">'
             'Как говорить с кандидатом</text></g>')
    for k, (txt, t0) in enumerate(ADV):
        a = pop(t, t0, 0.35)
        if a <= 0:
            continue
        y = 400 + k * 190
        x0 = 120 + 60 * (1 - ease_out(clamp(a)))
        hl = k == focus
        o.append(f'<g opacity="{clamp(a * 2):.2f}" transform="translate({x0 - 120:.1f} 0)">'
                 f'<rect x="125" y="{y + 10}" width="840" height="150" rx="34" fill="#000" opacity=".45"/>'
                 f'<rect x="120" y="{y}" width="840" height="150" rx="34" fill="{"#123323" if hl else "#0f1a38"}" stroke="{GREEN if hl else "#24356a"}" stroke-width="4"/>'
                 f'<circle cx="200" cy="{y + 75}" r="42" fill="{GREEN}"/>'
                 f'<path d="M180,{y + 76} l14,14 l26,-28" stroke="#05210f" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<g data-ck="label" data-n="adv{k}"><text x="270" y="{y + 90}" font-family="Onest" font-weight="800" font-size="38" fill="#ffffff">{esc(txt)}</text></g></g>')
    return "".join(o)


def p_adv(A, B, focus=None, punches=()):
    return lambda t, a, b: cam(advice(t, focus(t) if callable(focus) else focus), t, a, b, A, B, punches=punches)


def _focus(t):
    k = None
    for i, (_, t0) in enumerate(ADV):
        if t >= t0:
            k = i
    return k


# ---------------------------------------------------------------- 4. переход по ссылке → регистрация подтверждена
CLICK_T = e(10) + 0.45
REG_T = e(10) + 1.55


def dash(t):
    x, y, w, h = 140, 520, 800, 700
    o = [kit.screen_bg(t, "#05070e"), kit.window(x, y, w, h, "Кабинет агента")]
    o.append(f'<g data-ck="label" data-n="dh"><text x="{x + 50}" y="{y + 150}" font-family="Onest" font-weight="900" font-size="40" fill="#ffffff">Мои кандидаты</text></g>')
    rows = [("Переход по ссылке", t >= CLICK_T, "#4f86ff"), ("Регистрация", t >= REG_T, GREEN)]
    for k, (name, on, col) in enumerate(rows):
        yy = y + 200 + k * 130
        a = clamp((t - (CLICK_T if k == 0 else REG_T)) / 0.25) if on else 0.0
        o.append(f'<rect x="{x + 50}" y="{yy}" width="{w - 100}" height="104" rx="24" fill="#111a35" stroke="{col if on else "#1f2c52"}" stroke-width="{3 + 2 * a:.1f}"/>'
                 f'<g data-ck="label" data-n="row{k}"><text x="{x + 90}" y="{yy + 66}" font-family="Onest" font-weight="700" font-size="36" fill="#ffffff">{name}</text></g>'
                 f'<circle cx="{x + w - 110}" cy="{yy + 52}" r="30" fill="{col if on else "#1f2c52"}" opacity="{0.35 + 0.65 * a:.2f}"/>'
                 f'<text x="{x + w - 110}" y="{yy + 64}" font-family="Onest" font-weight="900" font-size="34" fill="#05210f" text-anchor="middle" opacity="{a:.2f}">✓</text>')
    o.append(kit.notif(160, 1000 + 0, 760, "Кабинет агента · сейчас", "Переход по твоей ссылке", t, CLICK_T, name="nclick",
                       gone=prog(t, REG_T - 0.25, 0.25)))
    o.append(kit.notif(160, 1000, 760, "SAVAGE · сейчас", f'<tspan fill="{GREEN}">Регистрация подтверждена</tspan>', t, REG_T, kind="good", name="nreg"))
    if t >= REG_T:
        o.append(f'<circle cx="540" cy="1060" r="{600 * clamp((t - REG_T) / 0.5):.0f}" fill="url(#grnglow)" opacity="{0.5 * (1 - prog(t, REG_T, 1.4)):.2f}"/>')
    return "".join(o)


def p_dash(A, B, punches=()):
    return lambda t, a, b: cam(dash(t), t, a, b, A, B, punches=punches)


# ---------------------------------------------------------------- надписи, субтитры, план
CAPS = [
    ([[("Перед", None), ("началом", None), ("работы", None)], [("обучение", GREEN)]], 0.15, 3.6),
    ([[("Первый", GREEN), ("кандидат", None)], [("прошёл", None), ("регистрацию", GREEN)]], REG_T + 0.25, s(12) - 0.2),
]
KEY = {"savage": GREEN, "команде": GREEN, "командой": GREEN, "помогем": GREEN, "поможем": GREEN, "честно": GREEN, "решение": GREEN,
       "получается": GREEN, "получилось": GREEN, "первый": GREEN, "результат": GREEN, "уговаривать": RED, "никогда": RED, "вознаграждений": GREEN}
SUBS = kit.Subs(WD, DURATION, KEY)


def _plan():
    T = [0.0, at(1, "находить") - 0.35, at(1, "рассказывать") - 0.1, at(1, "предлагать") + 0.9, s(2) - 0.08, s(3) - 0.15, at(3, "покажем") - 0.1, e(3) + 0.4,
         s(4) - 0.1 + 1.6, s(5) - 0.15, s(6) - 0.08, at(6, "и") - 0.15, s(8) - 0.08, s(9) - 0.08, at(9, "что") - 0.1, ADV[0][1] - 0.1, ADV[2][1] - 0.1, at(10, "помочь") - 0.1,
         at(10, "Решение") - 0.15, e(10) + 0.25, REG_T + 1.2, s(12) - 0.12, at(12, "Но") - 0.1, at(12, "система") - 0.1, FIN0]
    F = [p_lessons((540, 820, 0.98), (540, 800, 1.04)),
         p_lessons((540, 800, 1.0), (540, 815, 1.05), tips=True, punches=[(TIPS[0][1], 0.02)]),
         p_lessons((540, 860, 1.05), (540, 880, 1.1), tips=True, punches=[(t0, 0.02) for _, t0 in TIPS[1:]]),
         p_laptop("focused", (560, 700, 1.0), (560, 690, 1.1)),
         p_laptop("tired", (560, 620, 1.18), (560, 610, 1.28), look=(0.0, 0.3)),
         p_mentor((540, 720, 1.0), (540, 740, 1.05), punches=[(s(3) - 0.1, 0.02)]),
         p_laptop(lambda t: "smirk", (560, 690, 1.06), (560, 680, 1.14), look=(0.3, 0.6)),
         p_cand((540, 700, 1.0), (540, 690, 1.06), punches=[(s(4) + 0.15, 0.03)]),
         p_hphone("focused", (550, 590, 1.06), (540, 610, 1.14), look=(0.1, 0.8)),
         p_cand((540, 690, 1.02), (540, 700, 1.07), rot=-1.0, punches=[(s(5) - 0.1, 0.03)]),
         p_hphone("smirk", (540, 620, 1.0), (540, 600, 1.08)),
         p_cand((540, 700, 1.0), (540, 690, 1.06), punches=[(s(7) - 0.1, 0.03)]),
         p_hphone("happy", (540, 580, 1.08), (540, 560, 1.2), look=(0.0, 0.3)),
         p_laptop("curious", (560, 700, 1.04), (560, 690, 1.12), look=(0.3, 0.5)),
         p_laptop("focused", (560, 610, 1.2), (560, 600, 1.3), look=(0.0, 0.2)),
         p_adv((540, 700, 0.96), (540, 690, 1.01), focus=_focus, punches=[(ADV[0][1], 0.02), (ADV[1][1], 0.02)]),
         p_adv((540, 820, 1.0), (540, 840, 1.05), focus=_focus, punches=[(ADV[2][1], 0.02)]),
         p_laptop("focused", (560, 700, 1.06), (560, 690, 1.14), look=(0.4, 0.6)),
         p_adv((540, 700, 0.95), (540, 690, 0.99), focus=_focus, punches=[(ADV[3][1], 0.03)]),
         p_dash((540, 800, 1.0), (540, 820, 1.06), punches=[(CLICK_T, 0.02), (REG_T, 0.04)]),
         p_laptop("amazed", (560, 690, 1.04), (560, 680, 1.12), look=(0.0, 0.3), hands=REG_T + 1.25),
         p_mentor((540, 820, 1.0), (540, 840, 1.06), punches=[(s(12) - 0.1, 0.02)]),
         p_laptop("happy", (560, 650, 1.12), (560, 640, 1.2), look=(0.3, 0.5)),
         p_laptop("curious", (560, 720, 1.0), (560, 700, 1.08), look=(0.4, 0.6)),
         lambda t, a, b: kit.teaser(t, a, FIN0, "ПРОДОЛЖЕНИЕ СЛЕДУЕТ…", FIN0 + 1.55, FIN0 + 2.25,
                                    [("ЧАСТЬ 4", RED), ("КАК АГЕНТ", "#ffffff"), ("ПОЛУЧАЕТ ДЕНЬГИ?", "#ffffff")])]
    T.append(DURATION)
    assert len(F) == len(T) - 1, (len(F), len(T))
    return [(T[i], T[i + 1], F[i]) for i in range(len(F))]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    return kit.compose(t, PLAN, CAPS, SUBS, FIN0, DURATION)


def _sounds():
    sw = ["fast_whoosh", "swoosh"]
    lst = [(sw[k % 2], x, f"склейка {k + 1}") for k, x in enumerate(CUTS[:-1])]
    lst += [("swoosh_deep", 0.15, "вход: окно обучения"), ("typing", 0.3, "надпись «Перед началом работы — обучение»"),
            ("keyboard_soft", 0.5, "уроки встают по одному")]
    lst += [("keyboard_soft", t0, f"подсказка наставника {k + 1}") for k, (_, t0) in enumerate(TIPS)]
    lst += [("keyboard_soft", s(3) - 0.1, "сообщение наставника"),
            ("typing", s(4) - 0.6, "герой печатает кандидатке"), ("keyboard_soft", s(4) + 0.15, "сообщение героя"),
            ("typing", s(5) - 0.9, "кандидатка печатает…"), ("keyboard_soft", s(5) - 0.1, "ответ кандидатки"),
            ("keyboard_soft", at(6, "и") - 0.1, "сообщение героя"), ("typing", s(7) - 0.9, "кандидатка печатает…"),
            ("keyboard_soft", s(7) - 0.1, "«Хорошо, расскажите»"), ("level_up", s(8) + 0.1, "«Кажется, получается!»")]
    lst += [("keyboard_soft", t0, f"совет {k + 1}") for k, (_, t0) in enumerate(ADV)]
    lst += [("fast_glitch", CLICK_T, "уведомление: переход по ссылке"), ("riser", REG_T, "подъём к подтверждению"),
            ("level_up", REG_T, "«Регистрация подтверждена»"), ("swoosh", REG_T + 0.25, "надпись «Первый кандидат…»"),
            ("shock", REG_T + 1.3, "«Ничего себе!»: руки вверх"),
            ("keyboard_soft", s(12) - 0.1, "сообщение наставника"), ("typing", at(12, "Но"), "наставник печатает про вознаграждения"),
            ("swoosh_deep", FIN0 - 0.2, "затемнение"), ("typing", FIN0 + 0.05, "«ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» печатается"),
            ("riser", FIN0 + 1.55, "подъём к логотипу"), ("shock", FIN0 + 1.55, "удар на логотипе"), ("swoosh", FIN0 + 2.25, "«ЧАСТЬ 4»")]
    return kit.sounds(lst)


SOUNDS = _sounds()
