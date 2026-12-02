"""SAVAGE, серия 2 «Ты теперь в команде» — заказной мини-сериал (brief.md), не канал «Напарник». Код кадра — общий
(videos/savage_common/kit.py, вынесен из серии 1); здесь только сцены, план монтажа и звуки.

Имя героя только звучит (в репликах серии 2 его нет); на экране и в субтитрах — никогда. Тайминг — voice/words_fixed.json
(build_voice.py).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import brand  # noqa: E402
import hero  # noqa: E402
import kit  # noqa: E402
from kit import GREEN, RED, cam, clamp, ease_io, ease_out, esc, lerp, pop, prog  # noqa: E402

W = kit.Words(HERE)
WD = W.WD
s, e, at = W.s, W.e, W.at
DURATION = round(e(10) + 5.0, 2)
FIN0 = e(10) + 0.5

# ---------------------------------------------------------------- переписка на телефоне (продолжение серии 1)
PHONE = kit.Chat([
    dict(who="z", text="Всё расскажу. У нас есть обучение, наставник и личная реферальная ссылка для агентов.", ta=-9),
    dict(who="m", text="А как всё это работает?", ta=-5),
    dict(who="m", text="Ладно, рассказывай. Что вообще делает агент?", ta=0.45),
    dict(who="z", text="Ты присоединяешься к нашей команде SAVAGE.", ta=s(2) - 0.1, green={"savage"}),
    dict(who="z", text="Твоя задача: помогать нам находить совершеннолетних девушек, заинтересованных в работе моделями.",
         ta=at(2, "Твоя") - 0.1, green={"совершеннолетних"}),
])

TEAM_T = [at(5, "У") + 0.2, s(5) + 3.2, s(5) + 4.6]
TEAM = kit.Chat([
    dict(who="z", text="Поможем разобраться с процессом", ta=TEAM_T[0], typing=False),
    dict(who="z", text="Покажем, где искать кандидатов", ta=TEAM_T[1], typing=False),
    dict(who="z", text="Объясним, как правильно общаться", ta=TEAM_T[2], typing=False),
    dict(who="z", text="Да, согласно условиям нашей программы.", ta=s(8) - 0.1, green={"условиям", "программы"}),
    dict(who="z", text="Вот этому и будем учиться. Начнём с самого главного.", ta=s(10) - 0.1, green={"учиться"}),
], head=("team", "V", "Команда SAVAGE", "наставник в сети"), box=(140, 330, 800, 900), frame="window", sender="Наставник", maxw=600)


def p_phone(A, B, rot=0.0, punches=()):
    return lambda t, a, b: cam(kit.screen_bg(t) + PHONE.draw(t), t, a, b, A, B, punches=punches, rot=rot, enter=0.015)


def p_hphone(mood, A=(540, 640, 1.0), B=(540, 620, 1.08), look=(0.0, 0.75)):
    def f(t, a, b):
        m = mood(t) if callable(mood) else mood
        return cam(kit.hero_phone(t, W, m, look), t, a, b, A, B, punches=[(a + 0.05, 0.02)])
    return f


def p_laptop(mood, A=(560, 700, 1.02), B=(570, 690, 1.12), look=(0.45, 0.6), hy=None, punches=()):
    def f(t, a, b):
        m = mood(t) if callable(mood) else mood
        h = hy(t) if callable(hy) else hy
        return cam(kit.at_laptop(t, W, m, look, hy=h), t, a, b, A, B, punches=punches)
    return f


# ---------------------------------------------------------------- «Ты присоединяешься к уже существующей команде»
JOIN_T = at(2, "заинтересованных") - 0.3


def p_join(t, a, b):
    o = kit.screen_bg(t, "#060c1e")
    o += kit.big_text([("Ты присоединяешься", "#ffffff"), ("к уже существующей", "#ffffff"), ("команде SAVAGE", GREEN)], t, a + 0.05, 330, 70, "join")
    # команда: пять участников по дуге, шестой (новый агент) влетает в круг и загорается зелёным
    for k in range(5):
        ang = math.pi * (0.15 + 0.175 * k)
        x, y = 540 - 330 * math.cos(ang), 1000 - 190 * math.sin(ang)
        o += f'<g opacity="{clamp((t - a - 0.2 - k * 0.08) / 0.25):.2f}">' + kit.avatar(round(x), round(y), 54, "person", col="#22305a") + '</g>'
    u = ease_out(prog(t, a + 0.7, 0.5))
    nx, ny = lerp(540, 540, u), lerp(1300, 1040, u)
    glow = clamp((t - a - 1.1) / 0.3)
    o += (f'<circle cx="{nx:.0f}" cy="{ny:.0f}" r="{86 + 10 * math.sin(t * 5):.0f}" fill="url(#grnglow)" opacity="{glow:.2f}"/>'
          f'<circle cx="{nx:.0f}" cy="{ny:.0f}" r="64" fill="#0f2e1f" stroke="{GREEN}" stroke-width="{2 + 4 * glow:.1f}"/>'
          + hero.face(nx, ny + 4, 0.5, t, "smirk", (0, 0.2), 2.0, 0.08))
    return cam(o, t, a, b, (540, 700, 0.98), (540, 720, 1.06), punches=[(a + 1.1, 0.03)])


# ---------------------------------------------------------------- логотип и схема
LOGO_T = e(2) + 0.17
SCH = dict(agent=(250, 720), link=(540, 720), model=(830, 720), team=(540, 1090))
SCH_T = dict(agent=s(3) + 0.45, a1=at(3, "отдельно"), link=at(3, "отдельно") + 0.2, a2=at(3, "Ты", ) + 0.0, model=0, a3=0, team=0)
SCH_T["a2"] = at(3, "становишься") - 0.3
SCH_T["model"] = SCH_T["a2"] + 0.35
SCH_T["a3"] = at(3, "действующей") - 0.1
SCH_T["team"] = SCH_T["a3"] + 0.3
SCH_T["join"] = at(3, "привлекать")


def p_logo(t, a, b):
    o = f'<rect data-ck="scene" {kit.FULL} fill="#050a1a"/>' + kit.sparks(t)
    pa = pop(t, LOGO_T, 0.3)
    sc = (0.6 + 0.4 * pa) * (1 + 0.06 * kit.bump(t, LOGO_T, 0.4))
    o += f'<circle cx="540" cy="640" r="{560 * clamp(pa):.0f}" fill="url(#redglow)" opacity="{0.55 * clamp(pa):.2f}"/>'
    o += (f'<g transform="translate(540 640) scale({sc:.3f}) translate(-540 -640)" opacity="{clamp(pa * 2):.2f}">'
          + brand.logo(540, 640, 170, bar=ease_out(prog(t, LOGO_T + 0.1, 0.4)), glow=1.0) + '</g>')
    return cam(o, t, a, b, (540, 680, 1.0), (540, 680, 1.12), punches=[(LOGO_T, 0.05)])


def arrow(x0, y0, x1, y1, u, col="#8fa6e0", name="ar"):
    if u <= 0:
        return ""
    xe, ye = lerp(x0, x1, u), lerp(y0, y1, u)
    ang = math.atan2(y1 - y0, x1 - x0)
    hx = [xe - 26 * math.cos(ang - 0.5), xe - 26 * math.cos(ang + 0.5)]
    hy = [ye - 26 * math.sin(ang - 0.5), ye - 26 * math.sin(ang + 0.5)]
    return (f'<path d="M{x0:.0f},{y0:.0f} L{xe:.1f},{ye:.1f}" stroke="{col}" stroke-width="8" stroke-dasharray="18 12" '
            f'stroke-dashoffset="{-60 * u:.0f}" stroke-linecap="round"/>'
            f'<path d="M{hx[0]:.1f},{hy[0]:.1f} L{xe:.1f},{ye:.1f} L{hx[1]:.1f},{hy[1]:.1f}" stroke="{col}" stroke-width="8" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def node(x, y, t, t0, label, inner, col="#1c2a4f", ring="#4f86ff", name="nd"):
    a = pop(t, t0, 0.35)
    if a <= 0:
        return ""
    sc = 0.5 + 0.5 * a
    return (f'<g transform="translate({x} {y}) scale({sc:.3f}) translate({-x} {-y})" opacity="{clamp(a * 2):.2f}">'
            f'<circle cx="{x}" cy="{y}" r="118" fill="#000" opacity=".45" transform="translate(6 10)"/>'
            f'<circle cx="{x}" cy="{y}" r="118" fill="{col}" stroke="{ring}" stroke-width="6"/>' + inner +
            f'<g data-ck="label" data-n="{name}"><text x="{x}" y="{y + 175}" font-family="Onest" font-weight="900" font-size="40" fill="#ffffff" '
            f'text-anchor="middle">{label}</text></g></g>')


def link_icon(x, y, s=1.0, col="#ffffff"):
    return (f'<g transform="translate({x} {y}) rotate(-40) scale({s})"><rect x="-62" y="-22" width="70" height="44" rx="22" fill="none" stroke="{col}" stroke-width="12"/>'
            f'<rect x="-8" y="-22" width="70" height="44" rx="22" fill="none" stroke="{col}" stroke-width="12"/></g>')


def task_text(t):
    """Текст задачи агента — поверх схемы, в кадре (не едет с камерой), по словам."""
    o = ['<rect x="0" y="0" width="1080" height="420" fill="url(#topsh)"/>']
    # текст задачи — сверху, по словам
    words = "Задача агента: находить девушек 18+, заинтересованных в работе моделью, и направлять их в SAVAGE".split()
    lines = kit.text_lines(words, 48, 900)
    o.append('<g data-ck="label" data-n="task">')
    k = 0
    for li, ln in enumerate(lines):
        sp = []
        for wd in ln:
            a = clamp((t - (s(3) + 0.05 + k * 0.06)) / 0.2)
            col = GREEN if wd.startswith(("SAVAGE", "18+")) else ("#ffffff" if k > 1 else "#ff8a8a")
            sp.append(f'<tspan fill="{col}" fill-opacity="{a:.2f}">{esc(wd)}</tspan>')
            k += 1
        o.append(f'<text x="540" y="{150 + li * 62}" font-family="Onest" font-weight="800" font-size="48" text-anchor="middle">{" ".join(sp)}</text>')
    o.append('</g>')
    return "".join(o)


def schema(t):
    o = [f'<rect data-ck="scene" {kit.FULL} fill="#071027"/>']
    for k in range(-12, 26):                             # сетка-чертёж
        o.append(f'<path d="M{k * 90},-1500 L{k * 90},2900" stroke="#13214a" stroke-width="2"/>')
        o.append(f'<path d="M-1500,{k * 90} L2600,{k * 90}" stroke="#13214a" stroke-width="2"/>')
    T = SCH_T
    ax, ay = SCH["agent"]
    lx, ly = SCH["link"]
    mx, my = SCH["model"]
    tx, ty = SCH["team"]
    o.append(arrow(ax + 125, ay, lx - 130, ly, ease_io(prog(t, T["a1"], 0.4))))
    o.append(arrow(lx + 125, ly, mx - 130, my, ease_io(prog(t, T["a2"], 0.4))))
    o.append(arrow(mx - 60, my + 120, tx + 230, ty - 40, ease_io(prog(t, T["a3"], 0.45)), GREEN))
    o.append(node(ax, ay, t, T["agent"], "Агент", hero.face(ax, ay + 6, 0.78, t, "focused", (0.4, 0.1), 2.0, 0.08), name="n_agent"))
    o.append(node(lx, ly, t, T["link"], "Ссылка", link_icon(lx + 14, ly + 4, 1.1), ring="#ffffff", name="n_link"))
    o.append(node(mx, my, t, T["model"], "Модель 18+", kit.avatar(mx, my, 88, "person", col="#2a3b6b"), name="n_model"))
    # команда SAVAGE: плашка с участниками, агент добавляется на «привлекать»
    ta = pop(t, T["team"], 0.35)
    if ta > 0:
        g = clamp((t - T["join"]) / 0.3)
        o.append(f'<g opacity="{clamp(ta * 2):.2f}" transform="translate({tx} {ty}) scale({0.6 + 0.4 * ta:.3f}) translate({-tx} {-ty})">'
                 f'<rect x="{tx - 300}" y="{ty - 70}" width="600" height="230" rx="40" fill="#0c1f1a" stroke="{GREEN}" stroke-width="{5 + 3 * g:.1f}"/>'
                 f'<ellipse cx="{tx}" cy="{ty + 40}" rx="420" ry="230" fill="url(#grnglow)" opacity="{0.35 * g:.2f}"/>'
                 + brand.logo(tx, ty - 2, 64, bar=1.0) +
                 ''.join('<g>' + kit.avatar(tx - 200 + 80 * j, ty + 98, 30, "person", col="#22305a") + '</g>' for j in range(5)) +
                 f'<g opacity="{g:.2f}">' + kit.avatar(tx + 200, ty + 98, 30, "letter", "+", col="#1f7a4a") + '</g></g>')
    return "".join(o)


def p_schema(A, B, punches=(), task=True):
    return lambda t, a, b: cam(schema(t), t, a, b, A, B, punches=punches) + (task_text(t) if task else "")


# ---------------------------------------------------------------- реферальная ссылка в кабинете агента
CLICK = at(6, "Через") + 0.05
WIN = (140, 540, 800, 640)


def link_screen(t):
    x, y, w, h = WIN
    o = [kit.screen_bg(t, "#05070e"), kit.window(x, y, w, h, "Кабинет агента")]
    o.append(f'<g data-ck="label" data-n="lhead"><text x="{x + 50}" y="{y + 160}" font-family="Onest" font-weight="800" font-size="40" fill="#ffffff">'
             f'Твоя реферальная ссылка</text></g>')
    ok = clamp((t - CLICK - 0.08) / 0.2)
    fx, fy, fw, fh = x + 50, y + 210, w - 100, 110
    o.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="24" fill="#101c3a" stroke="{GREEN if ok > 0 else "#2d3d6b"}" stroke-width="{4 + 3 * ok:.1f}"/>'
             + link_icon(fx + 60, fy + 56, 0.5, "#8fa6e0") +
             f'<g data-ck="label" data-n="lfield"><text x="{fx + 120}" y="{fy + 72}" font-family="Onest" font-weight="700" font-size="44" fill="#dfe6ff">'
             f'savage…/ref/••••••</text></g>')
    if ok > 0:
        o.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="24" fill="{GREEN}" opacity="{0.25 * (1 - prog(t, CLICK + 0.1, 0.7)):.2f}"/>')
    bx, by, bw, bh = x + 50, y + 370, w - 100, 120
    press = kit.bump(t, CLICK, 0.25)
    fill = GREEN if ok > 0 else "#4f86ff"
    label = "Скопировано  ✓" if ok > 0 else "Скопировать"
    o.append(f'<g transform="translate({bx + bw / 2} {by + bh / 2}) scale({1 - 0.06 * press:.3f}) translate({-(bx + bw / 2)} {-(by + bh / 2)})">'
             f'<rect x="{bx}" y="{by + 10}" width="{bw}" height="{bh}" rx="30" fill="#000" opacity=".45"/>'
             f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="30" fill="{fill}"/>'
             f'<g data-ck="label" data-n="lbtn"><text x="{bx + bw / 2}" y="{by + 78}" font-family="Onest" font-weight="900" font-size="50" fill="{"#05210f" if ok > 0 else "#ffffff"}" '
             f'text-anchor="middle">{label}</text></g></g>')
    # курсор едет к кнопке и щёлкает
    u = ease_io(prog(t, CLICK - 0.9, 0.8))
    cx, cy = lerp(900, bx + bw * 0.7, u), lerp(1260, by + 70, u)
    o.append(kit.cursor(cx, cy, prog(t, CLICK, 0.4) if t >= CLICK else 0.0))
    # всплывашка «Ссылка скопирована» поднимается от кнопки
    if t >= CLICK + 0.1:
        a = pop(t, CLICK + 0.1, 0.3) * (1 - prog(t, CLICK + 1.6, 0.3))
        yy = by + 230 - 30 * clamp(a)
        o.append(f'<g data-ck="label" data-n="toast" opacity="{clamp(a):.2f}"><rect x="290" y="{yy:.0f}" width="500" height="90" rx="45" fill="#0f2e1f" stroke="{GREEN}" stroke-width="4"/>'
                 f'<text x="540" y="{yy + 60:.0f}" font-family="Onest" font-weight="800" font-size="38" fill="{GREEN}" text-anchor="middle">Ссылка скопирована</text></g>')
    return "".join(o)


def p_link(A, B, punches=()):
    return lambda t, a, b: cam(link_screen(t), t, a, b, A, B, punches=punches)


def p_team(A, B, punches=()):
    return lambda t, a, b: cam(kit.screen_bg(t, "#05070e") + TEAM.draw(t)
                               + '<rect data-ck="panel" data-n="lap" x="112" y="302" width="856" height="956" rx="30" fill="none" stroke="#2a3150" stroke-width="8"/>',
                               t, a, b, A, B, punches=punches)


# ---------------------------------------------------------------- надписи сцен
CAPS = [
    ([[("У", None), ("каждого", None), ("агента", None)], [("есть", None), ("личная", GREEN)], [("реферальная", GREEN), ("ссылка", GREEN)]],
     s(6) - 0.1, at(6, "Через") - 0.75),
]

KEY = {"savage": GREEN, "команде": GREEN, "совершеннолетних": GREEN, "команды": GREEN, "поддержку": GREEN, "вместе": GREEN,
       "наставник": GREEN, "реферальную": GREEN, "ссылку": GREEN, "условиям": GREEN, "программы": GREEN, "учиться": GREEN,
       "агент": RED, "отдельно": RED, "главного": RED}
SUBS = kit.Subs(W.WD, DURATION, KEY)


def _mood_l1(t):
    return "smirk" if t < at(1, "Что") else "curious"


def _plan():
    T = [0.0, 1.75, s(2) - 0.06, at(2, "Твоя") + 1.0, JOIN_T, e(2) + 0.15, s(3) + 0.35, at(3, "становишься") - 0.45, SCH_T["a3"] - 0.35,
         at(3, "привлекать") - 0.2, s(4) - 0.08, s(5) - 0.06, at(5, "который") - 0.1, TEAM_T[1] - 0.12, s(6) - 0.12, at(6, "Через") - 0.85, CLICK + 0.65,
         s(7) - 0.08, at(7, "я") - 0.2, s(8) - 0.12, s(9) - 0.1, at(9, "А") - 0.15, s(10) - 0.12, at(10, "Начнём") - 0.12, FIN0]
    F = [p_phone((540, 700, 1.04), (540, 690, 1.1), punches=[(0.45, 0.03)]),
         p_hphone(_mood_l1),
         p_phone((540, 690, 1.0), (540, 700, 1.06), rot=-1.0, punches=[(s(2) - 0.1, 0.03)]),
         p_hphone("focused", (550, 590, 1.08), (540, 610, 1.18), look=(0.1, 0.8)),
         p_join,
         p_logo,
         p_schema((540, 640, 0.92), (540, 630, 0.98)),
         p_schema((540, 630, 1.0), (540, 620, 1.06), punches=[(SCH_T["model"], 0.03)]),
         p_schema((540, 960, 1.08), (540, 990, 1.15), punches=[(SCH_T["team"], 0.04)], task=False),
         p_schema((540, 640, 0.96), (540, 630, 1.02), punches=[(SCH_T["join"], 0.03)]),
         p_hphone("curious", (540, 600, 1.06), (540, 590, 1.14)),
         p_laptop("focused", (560, 720, 0.98), (560, 700, 1.08), look=(0.4, 0.7)),
         p_team((540, 720, 1.0), (540, 740, 1.05), punches=[(TEAM_T[0], 0.02)]),
         p_team((540, 800, 1.06), (540, 830, 1.1), punches=[(TEAM_T[1], 0.02), (TEAM_T[2], 0.02)]),
         p_link((540, 700, 0.95), (540, 715, 1.0)),
         p_link((540, 880, 1.02), (540, 900, 1.08), punches=[(CLICK, 0.04)]),
         p_laptop("smirk", (560, 700, 1.04), (560, 690, 1.12), look=(0.45, 0.6)),
         p_laptop("curious", (560, 610, 1.2), (560, 600, 1.3), look=(0.0, 0.1)),
         p_schema((540, 820, 1.0), (540, 840, 1.06), punches=[(at(7, "я"), 0.03)], task=False),
         p_team((540, 840, 1.02), (540, 870, 1.06), punches=[(s(8) - 0.1, 0.02)]),
         p_laptop("smirk", (540, 700, 1.06), (560, 680, 1.14), look=(0.2, 0.3)),
         p_laptop("curious", (560, 620, 1.18), (560, 600, 1.28), look=(0.0, 0.2)),
         p_team((540, 860, 1.02), (540, 880, 1.07), punches=[(s(10) - 0.1, 0.02)]),
         p_laptop("smirk", (560, 680, 1.1), (560, 660, 1.2), look=(0.3, 0.5)),
         lambda t, a, b: kit.teaser(t, a, FIN0, "В СЛЕДУЮЩЕЙ СЕРИИ…", FIN0 + 1.55, FIN0 + 2.25,
                                    [("ЧАСТЬ 3", RED), ("ПЕРВЫЕ ПРИВЛЕЧЁННЫЕ", "#ffffff"), ("МОДЕЛИ", "#ffffff")])]
    T.append(DURATION)
    assert len(F) == len(T) - 1, (len(F), len(T))
    return [(T[i], T[i + 1], F[i]) for i in range(len(F))]


PLAN = _plan()
CUTS = [a for a, _, _ in PLAN[1:]]


def frame(t):
    return kit.compose(t, PLAN, CAPS, SUBS, FIN0, DURATION)


def _sounds():
    c = CUTS
    sw = ["fast_whoosh", "swoosh"]
    lst = [(sw[k % 2], x, f"склейка {k + 1}") for k, x in enumerate(c[:-1]) if x not in (c[4], c[5])]
    lst += [("swoosh_deep", 0.2, "вход: экран переписки"),
            ("keyboard_soft", 0.45, "вопрос героя уходит"),
            ("typing", s(2) - 0.9, "наставник печатает…"), ("keyboard_soft", s(2) - 0.1, "сообщение: команда SAVAGE"),
            ("keyboard_soft", at(2, "Твоя") - 0.1, "сообщение: задача"),
            ("swoosh_deep", JOIN_T, "надпись «Ты присоединяешься…»"), ("level_up", JOIN_T + 1.1, "новый участник загорается зелёным"),
            ("riser", LOGO_T, "подъём к логотипу"), ("shock", LOGO_T, "удар на логотипе SAVAGE"),
            ("typing", s(3) + 0.1, "текст задачи агента печатается"),
            ("fast_whoosh", SCH_T["a1"] + 0.2, "стрелка агент → ссылка"), ("keyboard_soft", SCH_T["link"], "узел «Ссылка»"),
            ("fast_whoosh", SCH_T["a2"] + 0.2, "стрелка ссылка → модель"), ("keyboard_soft", SCH_T["model"], "узел «Модель 18+»"),
            ("swoosh_deep", SCH_T["team"], "команда SAVAGE"), ("level_up", SCH_T["join"] + 0.05, "агент добавлен в команду"),
            ("keyboard_soft", TEAM_T[0], "чат команды: 1"), ("keyboard_soft", TEAM_T[1], "чат команды: 2"), ("keyboard_soft", TEAM_T[2], "чат команды: 3"),
            ("swoosh", s(6) - 0.05, "надпись «У каждого агента…»"),
            ("keyboard_soft", CLICK, "щелчок «Скопировать»"), ("level_up", CLICK + 0.1, "ссылка скопирована"),
            ("keyboard_soft", s(8) - 0.1, "ответ наставника"), ("typing", s(10) - 0.9, "наставник печатает…"),
            ("keyboard_soft", s(10) - 0.1, "«Вот этому и будем учиться»"),
            ("swoosh_deep", FIN0 - 0.2, "затемнение"), ("typing", FIN0 + 0.05, "«В СЛЕДУЮЩЕЙ СЕРИИ…» печатается"),
            ("riser", FIN0 + 1.55, "подъём к логотипу"), ("shock", FIN0 + 1.55, "удар на логотипе"), ("swoosh", FIN0 + 2.25, "«ЧАСТЬ 3»")]
    return kit.sounds(lst)


SOUNDS = _sounds()
