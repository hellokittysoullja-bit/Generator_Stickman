"""Рилс 205 «ЗАВТРА ТАК И НЕ ПРИШЛО» (вид Н): все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только
из shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Места: гостиная с диваном (вечер — боль, день — решение), кухня утром (Дима-завтра в пижаме), прихожая с большим зеркалом,
лаборатория Стэнфорда (коридор кита со столом и монитором), комната со столом, улица с почтовым ящиком.
Дима-завтра — тот же Дима в голубой пижаме. Папка налоговой — без надписей (синяя, с красной наклейкой); на экране только
«×30» из речи."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402
import room as RM  # noqa: E402

HIT = stress(0, .3)           # ударный слог хука
FLR = PL.FLOOR                # пол мест кита (1500)
RED = "#e2453a"
GOLD = "#f2c14e"
PJ = dict(TOP="#9cc3e6", TOP_SH="#7aa3c8", TOP_SH2="#5f87ad", FOLD="#4a6f94", LEGS="#8fb6dc", LEGS_SH="#6f96bc", LEGS_SEAM="#b8d3ee",
          SHOE="#e2a0b0", SHOE_SH="#c27a8c")        # пижама и тапки Димы-завтра


# ───────────── общие помощники ─────────────
def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def probe(fn):
    """Рисует фигуру, не оставляя её рамки в реестре (для замера головы/рук)."""
    n0 = len(layout.REG["world"])
    f = fn()
    del layout.REG["world"][n0:]
    return f


def pajama(fn):
    """Дима-завтра: та же фигура в голубой пижаме и розовых тапках."""
    pal0 = people.PAL["dima"]
    people.PAL["dima"] = dict(pal0, **PJ)
    try:
        return fn()
    finally:
        people.PAL["dima"] = pal0


def dusk(u=1.0):
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .26 * u)


def popu(t, t0, d=.28):
    if t < t0:
        return 0.0
    q = clamp((t - t0) / d)
    return ease_out(q) * (1 + .18 * math.sin(math.pi * q))


def folder(x, y, k=1.0, rot=0.0, seed=0, fat=1.0):
    """Толстая папка налоговой (центр): синяя картонная, торчат листы, красная круглая наклейка, резинка. Без букв."""
    h = 150 + 30 * fat
    o = ""
    for j in range(3):                                 # листы торчат сверху
        o += shape(lib.rect_pts(-150 + 26 * j, -h - 26 + 8 * j, 130 + 14 * j, -h + 40), "#fbf8f1",
                   line([(-120 + 26 * j, -h - 6 + 8 * j), (60 + 14 * j, -h - 6 + 8 * j)], 2.4, "#c9c2b2", seed=seed + 30 + j), w=3, seed=seed + 20 + j)
    o += shape(lib.rrect(-190, -h, 190, h, 16), "#4f78b5", blob(lib.rect_pts(130, -h, 190, h), "#3d6399", .8)
               + blob(lib.rect_pts(-190, h - 30, 190, h), "#3d6399", .6), w=5, seed=seed + 1)
    o += blob(lib.rect_pts(-12, -h, 12, h), "#1d2448", .55)                   # резинка
    o += shape(ellipse_pts(-80, -20, 52, 52, 18), RED, shape(ellipse_pts(-80, -20, 30, 30, 14), "#ff8a7a", "", w=2.6, seed=seed + 3),
               w=4, seed=seed + 2)                                            # красная наклейка «срочно» — без букв
    return tf(o, x, y, k, rot)


def envelope(x, y, k=1.0, rot=0.0, seed=0, bow=0.0, papers=0.0):
    """Большой конверт (центр); papers — бумаги торчат сверху (входят внутрь при papers → 0), bow — красный бант-подарок."""
    o = ""
    if papers > 0:
        for j in range(3):
            yy = -120 - 150 * papers + 10 * j
            o += shape(lib.rect_pts(-150 + 20 * j, yy, 140 + 10 * j, yy + 220), "#fbf8f1",
                       line([(-120 + 20 * j, yy + 30), (90, yy + 30)], 2.4, "#c9c2b2", seed=seed + 60 + j), w=3, seed=seed + 50 + j)
    o += shape(lib.rect_pts(-200, -130, 200, 130), "#f3e2c0", line([(-200, 130), (-50, 10)], 3, "#c8b08a", seed=seed + 3)
               + line([(200, 130), (50, 10)], 3, "#c8b08a", seed=seed + 4), w=5, seed=seed + 1)
    o += shape([(-200, -130, 1), (0, 20, 1), (200, -130, 1)], "#ead2a6", "", w=4, seed=seed + 2)
    if bow > 0:
        s = lib.back_out(clamp(bow), 2.0) if bow < 1 else 1.0
        rb = (blob(lib.rect_pts(-200, -14, 200, 14), RED) + blob(lib.rect_pts(-14, -130, 14, 130), RED)
              + shape([(0, -130), (-90, -200), (-110, -120)], RED, "", w=4, seed=seed + 7)
              + shape([(0, -130), (90, -200), (110, -120)], RED, "", w=4, seed=seed + 8)
              + shape(ellipse_pts(0, -130, 22, 20, 10), "#c0392b", "", w=4, seed=seed + 9))
        o += f'<g transform="scale({s:.3f})">{rb}</g>'
    return tf(o, x, y, k, rot)


def coin(x, y, k=1.0, rot=0.0, seed=0):
    o = shape(ellipse_pts(0, 0, 34, 34, 18), GOLD, shape(ellipse_pts(0, 0, 22, 22, 14), "#f7d77a", "", w=2.4, seed=seed + 2)
              + blob(ellipse_pts(-10, -12, 7, 5, 8), "#ffffff", .7), w=4, seed=seed + 1)
    return tf(o, x, y, k, rot)


def piggy(x, y, k=1.0, rot=0.0, seed=0, sq=0.0):
    """Розовая копилка (низ ножек в (x, y)), щель сверху; sq — подпрыгивает от монеты."""
    o = shape(ellipse_pts(0, -130, 170, 120, 22), "#f4a9b8", blob(ellipse_pts(-60, -190, 50, 26, 12), "#ffffff", .5)
              + shape(lib.rrect(-40, -246, 40, -234, 6), "#7a3a4a", "", w=2, seed=seed + 2), w=5, seed=seed + 1)
    o += shape(ellipse_pts(172, -130, 34, 40, 14), "#f08ea2", blob(ellipse_pts(166, -142, 6, 8, 6), "#7a3a4a")
               + blob(ellipse_pts(180, -118, 6, 8, 6), "#7a3a4a"), w=4, seed=seed + 3)
    o += shape([(80, -230), (110, -290), (130, -220)], "#f08ea2", "", w=4, seed=seed + 4)
    o += shape(ellipse_pts(110, -160, 9, 11, 8), INK, "", w=2, seed=seed + 5)
    for q, lx in enumerate((-100, -40, 50, 110)):
        o += shape(lib.rrect(lx - 22, -40, lx + 22, 0, 8), "#f08ea2", "", w=4, seed=seed + 6 + q)
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({k * (1 + .06 * sq):.3f} {k * (1 - .08 * sq):.3f})">{o}</g>'


def flying_coin(t, t0, x0, y0, x1, y1, d=.45, seed=0, k=1.0):
    if t < t0:
        return ""
    u = min(1.0, (t - t0) / d)
    if u >= 1:
        return ""
    return coin(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 200 * math.sin(math.pi * u), k * (1.0 - .25 * u), 400 * u, seed=seed)


# ───────────── отрывной календарь ─────────────
def tear_sheet(x, y, k=1.0, rot=0.0, seed=0):
    """Листок без чисел: строчки-клетки."""
    o = shape(lib.rrect(-200, -150, 200, 230, 8), "#fffdf6", "", w=4, seed=6000 + seed % 7)
    for j in range(3):
        o += line([(-140, -60 + 90 * j), (140, -60 + 90 * j)], 5, "#d8cfbd", taper=0, wmin=1, seed=6010 + j)
    o += shape(ellipse_pts(0, 40, 70, 70, 16), "#f4e9d0", "", w=3, seed=6020 + seed % 5)
    return tf(o, x, y, k, rot)


def tear_calendar(x, y, t, times, k=1.0):
    """Отрывной календарь (центр): красная шапка, стопка листов; листы слетают в моменты times."""
    n_off = sum(1 for q in times if t >= q)
    left = max(0.0, 1.0 - n_off / max(1, len(times)) * .7)
    o = [shape(lib.rrect(-230, -290, 230, 260, 14), "#c9b28a", "", w=4, seed=6100)]
    o.append(shape(lib.rrect(-230, -290, 230, -180, 14), "#d8453a", "", w=4, seed=6101))
    for j in (-90, 90):
        o.append(shape(ellipse_pts(j, -290, 12, 18, 10), "#9aa0aa", "", w=3, seed=6102 + (j > 0)))
    for j in range(int(2 + 4 * left)):                      # толщина стопки тает
        o.append(blob(lib.rect_pts(-196, 222 + 5 * j, 196, 227 + 5 * j), "#e6dcc6"))
    o.append(tear_sheet(0, -10, seed=n_off))
    for j, q in enumerate(times):
        u = (t - q) / .5
        if 0 <= u < 1:
            fx_ = (160 + 90 * (j % 3)) * u * (1 if j % 2 else -1)
            fy = -10 - 260 * u + 900 * u * u
            o.append(f'<g opacity="{1 - u:.3f}">{tear_sheet(fx_, fy, 1 - .3 * u, (40 if j % 2 else -40) * u, seed=j)}</g>')
    return tf("".join(o), x, y, k)


def sheet_times(a, b, n):
    return [a + (b - a) * j / max(1, n - 1) for j in range(n)]


# ───────────── гостиная с диваном ─────────────
SOFA_X, SK = 480.0, .9
SEAT = FLR - 310 * SK
CAL = (235.0, 860.0, .52)     # календарь на стене справа над столиком
TBL = (990.0, FLR)            # круглый столик справа


def living(t, tod="evening", v=0, cal_times=(), cal=True):
    """Гостиная: стена, окно со шторами, картина, полка, ковёр, диван, торшер, столик; календарь над столиком."""
    o = [PL.wall(PL._pick(PL.WALLS, 3 + v), PL._pick(PL.FLOORS, 1 + v), seed=310 + v)]
    o.append(PL.sky_window(-230, 1060, 360, 470, tod, t, 1.0, PL._pick(PL.CURTS, 2 + v), seed=7 + v))
    o.append(PL.picture(640, 690, 2 + v, seed=41 + v))
    o.append(PL.shelf(1250, 900, 260, 1 + v, seed=61 + v))
    o.append(PL.rug(560, FLR + 80, 560, PL._pick(PL.RUGS, 2 + v), seed=81 + v))
    o.append(RM.floor_lamp(-10, FLR, 1.0, mode="day", on=1.0 if tod in ("evening", "night") else 0.0))
    o.append(PR.houseplant(1300, FLR, .8, t=t, seed=3 + v))
    o.append(RM.side_table(TBL[0], TBL[1], mode="day"))
    if cal:
        o.append(tear_calendar(CAL[0], CAL[1], t, cal_times, CAL[2]))
        PL._dec("календарь", (CAL[0] - 130, CAL[1] - 160, CAL[0] + 130, CAL[1] + 145))
    sf = RM.sofa(SOFA_X, FLR, SK, mode="day", seed=2, col=("#4a6fa5", "#8a5a7a")[v % 2])
    o.append(sf["back"])
    if tod == "evening":
        o.append(dusk())
        o.append(PR.glow(-10, FLR - 800, 420, .55, "#ffd58a"))
    PL._dec("диван", (SOFA_X - 410 * SK, FLR - 640 * SK, SOFA_X + 410 * SK, FLR))
    return o, sf


def sofa_dima(t, expr, x=470.0, k=.68, lean=0.0, head_add=0.0, arms=None, pj=False, flip=False):
    hip = SEAT - 4
    feet = {"n": ((x + 230 * k, FLR - 10), 0.0), "f": ((x + 180 * k, FLR - 16), 0.0)}

    def fn(arms_=None):
        kw = {"arms": arms_} if arms_ else {}
        return people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, lean_add=lean, head_add=head_add, flip=flip, **kw)
    if pj:
        return pajama(lambda: fn(arms))
    return fn(arms)


def sofa_dima_reach(t, expr, n=None, f=None, x=470.0, k=.68, lean=0.0, head_add=0.0):
    hip = SEAT - 4
    feet = {"n": ((x + 230 * k, FLR - 10), 0.0), "f": ((x + 180 * k, FLR - 16), 0.0)}
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, lean_add=lean, head_add=head_add, arms=arms),
                      n=n, f=f)


def tbl_top():
    return TBL[0], TBL[1] - 300


def pile_on_table(t, extra_=0.0, wob=0.0):
    """Стопка старых конвертов и папок на столике (сверху кладут ещё)."""
    tx, ty = tbl_top()
    o = ""
    for j in range(4):
        o += envelope(tx - 10 + 8 * (j % 2), ty - 30 - 34 * j, .42, (-6 + 4 * j) + wob * 3 * math.sin(t * 20 + j), seed=200 + 10 * j)
    return o


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Вечер: Дима на диване машет рукой «завтра» и отодвигает папку на столик со стопкой; над ним календарь сбрасывает
    листки; кот на диване подскакивает."""
    o, sf = living(t, "evening", cal_times=[-.5 + .32 * j for j in range(14)])
    tx, ty = tbl_top()
    o.append(pile_on_table(t))
    push = ease_out(clamp((t + .35) / .6))                  # в кадре 0 папка уже едет
    fx_, fy = 720 + (tx - 30 - 720) * push, ty - 230 - 80 * math.sin(math.pi * push) + 60 * push
    wave = math.sin(t * 9)
    hx, hy = probe(lambda: sofa_dima(t, "smug", x=450, k=.74))["head"]
    f = sofa_dima_reach(t, "smug" if t > .4 else "sly", n=(fx_ - 120, fy + 10), f=(hx - 210 + 40 * wave, hy + 40 + 30 * wave),
                        x=450, k=.74, lean=-.08, head_add=-.06 + .03 * wave)
    o.append(f["svg"])
    o.append(folder(fx_, fy, .62, -8 + 10 * push, seed=1))
    o.append(sf["arm_r"])
    jump = bump(t, HIT, .04, .3)
    o.append(cat(200, SEAT + 6 - 70 * jump, .55, t, dict(look=(.8, -.6), perk=1.0, legs=.6 * jump, tail=20 * math.sin(t * 7), smile=0.0)))
    o.append(PR.speed_arcs(fx_ - 230, fy, .9, .8 * (1 - push), t, seed=5, n=3))
    if mark:
        layout.prop("Дима, папка и календарь", camera.union([hero_box(), (fx_ - 130, fy - 130, fx_ + 130, fy + 120),
                                                            (CAL[0] - 130, CAL[1] - 160, CAL[0] + 130, CAL[1] + 145)]))
    return "".join(o)


HOOK_CAM = (600, 1080, 1.05)


def frame_s01(t):
    """ХУК: Дима отодвигает папку налоговой «на завтра», листки календаря слетают, кот подскакивает."""
    dx, dy = shake(t, HIT, 9)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s20(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0."""
    tt = t - T1("s20")
    return loop_view(hook_body(tt, mark=False), t, T0("s20"), T1("s20"), HIT, *HOOK_CAM)


# ───────────── боль ─────────────
def table_bg(col="#a8774a", wall="#e9d6b8"):
    o = [PL.wall(wall, "#8a6038", seed=310)]
    o.append(rect(-1400, 1180, 2600, 2900, col))
    o.append(line([(-1400, 1180), (2600, 1180)], 5, seed=34))
    return "".join(o)


def frame_s02(t):
    """«отложил налоговую на завтра»: вставка — рука Димы толкает толстую папку на стопку старых конвертов, стопка качается;
    сзади на стене слетает листок календаря."""
    a, b = T0("s02"), T1("s02")
    o = [table_bg("#9b6c42", "#efe2c8"), dusk(.6), PR.glow(560, 1000, 700, .35, "#ffd58a")]
    o.append(tear_calendar(860, 560, t, [a + .2, W(6)], .5))
    wob = bump(t, W(4), .03, .6)
    for j in range(4):
        o.append(envelope(700 + 10 * (j % 2), 1170 - 70 * j, .9, (-5 + 4 * j) + 6 * wob * math.sin(t * 25 + j), seed=300 + 10 * j))
    push = ease_out(ramp(t, a, W(4) - a + .05))
    fx_ = 330 + (700 - 330) * push
    fy = 830 - 120 * math.sin(math.pi * push) * (push < 1)
    rot = -4 + 8 * math.sin(t * 22) * wob
    o.append(folder(fx_, fy, 1.4, rot, seed=1))
    hand_x = fx_ - 270 + 30 * bump(t, W(6), .05, .3)
    o.append(people.hand_svg("dima", (hand_x - 160, fy + 120), (.95, -.3), k=2.4, curl=(.1, .1, .15, .2), spread=.15, thumb=.3, seed=81))
    o.append(PR.speed_arcs(fx_ - 340, fy - 40, 1.2, 1.0 - push, t, seed=7, n=3))
    layout.prop("папка налоговой", (fx_ - 270, fy - 320, fx_ + 270, fy + 260))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(4), 8)
    return view("".join(o), 560 + dx, 1000 + dy, 1.0 + .07 * u, -.8 * u, bg="#efe2c8", t=t)


def frame_s03(t):
    """«а завтра так и не пришло»: Дима на диване под календарём, листки слетают пачкой, «×30»; на «не пришло» Дима
    разводит руками, кот смотрит вверх."""
    a, b = T0("s03"), T1("s03")
    times = sheet_times(a + .05, W(12), 12)
    o, sf = living(t, "evening", cal=False)
    C3 = (850.0, 900.0, .6)
    o.append(tear_calendar(C3[0], C3[1], t, times, C3[2]))
    shrug = ease_out(ramp(t, W(11), .3))
    hx0, hy0 = probe(lambda: sofa_dima(t, "glassy", x=470, k=.74))["head"]
    f = sofa_dima_reach(t, "doubt" if t > W(11) else "glassy", x=470, k=.74, lean=-.04, head_add=-.03,
                        n=(hx0 + 170 + 40 * shrug, hy0 + 330 - 170 * shrug), f=(hx0 - 170 - 40 * shrug, hy0 + 330 - 170 * shrug))
    o.append(f["svg"])
    o.append(sf["arm_r"])
    o.append(cat(200, SEAT + 6, .55, t, dict(look=(.1, -1.0), perk=1.0, tail=14 * math.sin(t * 4), smile=0.0)))
    if t >= a + .1:
        s = 1 + .2 * bump(t, W(12), .05, .3)
        o.append(text("×30", C3[0], C3[1] + 300, 150 * s * min(1.0, popu(t, a + .1)), fill="#FFD23F"))
    layout.prop("календарь и Дима", camera.union([hero_box(), (C3[0] - 140, C3[1] - 175, C3[0] + 140, C3[1] + 160)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(12), 7)
    return view("".join(o), 560 + dx, 1110 + dy, 1.06 + .04 * u, 0, t=t)


def mini_dima(x, y, k, t, expr="calm82", pj=True, pose_="d82_rest", **kw):
    """Маленький Дима-завтра стоя для облачка (без рамки героя)."""
    hip = y - (people.LEG_LEN - 12) * k - 6
    fn = (lambda: people.dima82(x, hip, k, expr, pose_, t=t, feet="stand", **kw))
    return probe(lambda: pajama(fn) if pj else fn())


def frame_s04(t):
    """«вечер одно: завтрашний Дима разберётся»: Дима развалился на диване, машет рукой; облачко — Дима-завтра в пижаме держит
    папку; кот на подлокотнике закатывает глаза."""
    a, b = T0("s04"), T1("s04")
    o, sf = living(t, "evening", cal=True)
    o.append(pile_on_table(t))
    wave = math.sin(t * 8) * ramp(t, W(16), .2)
    f = sofa_dima(t, "smug", x=440, lean=-.16, head_add=-.08,
                  arms={"n": ("ang", -.2 + .4 * wave, -1.6), "f": ("ang", 2.4, .8)})
    o.append(f["svg"])
    o.append(sf["arm_r"])
    hx, hy = f["head"]
    u = popu(t, W(16) - .05, .3)
    cx, cy = hx + 320, hy - 190
    if u > 0:
        m = mini_dima(cx - 30, cy + 125, .2, t, "puzzled82")
        inner = m["svg"] + folder(cx + 50, cy + 10, .25, -6, seed=7)
        o.append(PR.thought_cloud(cx, cy, 1.0, w=360, h=320, u=u, seed=4, inner=tf(inner, -cx, -cy)))
    o.append(cat(SOFA_X + 340, FLR - 150 * SK - 120, .5, t, dict(look=(-.6, -1.0), squint=.5, perk=.4, tail=10 * math.sin(t * 3), smile=0.0)))
    o.append(fx.sparks(cx, cy - 120, t, W(18), dur=.7, k=.7, seed=3))
    layout.prop("Дима и облачко", camera.union([hero_box(), (cx - 200, cy - 180, cx + 200, cy + 180)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 - 20 * uu, 1040, 1.16 + .05 * uu, 0, t=t)


# ───────────── кухня, утро ─────────────
def kitchen(t):
    P = PL.kitchen(t, tod="morning", v=1)
    return P, P["a"], [P["svg"]]


def frame_s05(t):
    """«А завтрашний Дима открывает почту»: утро, кухня; помятый Дима в пижаме у стола открывает ноутбук, на экране
    выскакивает конверт; зевает; кот на табурете."""
    a, b = T0("s05"), T1("s05")
    P, A, o = kitchen(t)
    tx, ty = A["table"]
    lx = tx + 40
    open_ = ease_out(ramp(t, W(22) - .2, .35))
    o.append(PR.laptop(lx, ty - 10, .8, open_=.15 + .85 * open_, screen="dark" if open_ < .9 else "page", t=t, seed=3, glow=.6 * open_))
    if t >= W(23):
        o.append(tf('<rect x="-60" y="-40" width="120" height="80" rx="10" fill="#fff" stroke="#111" stroke-width="5"/>'
                    '<path d="M-58 -36 L0 8 L58 -36" fill="none" stroke="#111" stroke-width="5"/>'
                    f'<circle cx="54" cy="-40" r="18" fill="{RED}" stroke="#111" stroke-width="4"/>', lx, ty - 130, .8 * popu(t, W(23))))
    hx_ = tx - 330
    kk = .9
    hold = (lx - 60, ty - 30 - 120 * open_)
    f = pajama(lambda: pose.reach(lambda arms: stand(hx_, t, "sleepy", "d82_rest", k=kk, fl=FLR, arms=arms, lean_add=.1), n=hold))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.zzz(hx - 40, hy - 200, t, a - .3, dur=0.0, k=.8))
    st = A["stool"]
    o.append(cat(st[0] - 40, st[1] - 20, .5, t, dict(look=(.7, -.3), perk=.6, tail=10 * math.sin(t * 3), smile=0.0)))
    layout.prop("Дима и ноутбук", camera.union([hero_box(), (lx - 200, ty - 260, lx + 200, ty)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), (hx_ + lx) / 2, 1030, 1.12 + .05 * u, 0, t=t)


def frame_s06(t):
    """«и снова закрывает»: вставка — ноутбук крупно, на экране конверт с красной точкой; на «закрывает» рука захлопывает
    крышку, хлоп, капля пота."""
    a, b = T0("s06"), T1("s06")
    o = [table_bg("#c9a47a", "#f3dcc0"), PR.glow(540, 1000, 700, .35, "#fff1b0")]
    close = ease_io(ramp(t, W(25), W(26) - W(25) + .15))
    lx, ly = 540, 1220
    o.append(PR.laptop(lx, ly, 2.0, open_=1.0 - close, screen="page", lines=.5, t=t, seed=5, glow=.6 * (1 - close)))
    if close < .35:
        s = 1 - close / .35
        o.append(tf('<rect x="-60" y="-40" width="120" height="80" rx="10" fill="#fff" stroke="#111" stroke-width="5"/>'
                    '<path d="M-58 -36 L0 8 L58 -36" fill="none" stroke="#111" stroke-width="5"/>'
                    f'<circle cx="54" cy="-40" r="{18 + 3 * math.sin(t * 9):.1f}" fill="{RED}" stroke="#111" stroke-width="4"/>', lx, ly - 330, 1.6 * s))
    top_y = ly - 620 * (1 - close) - 30
    o.append(people.hand_svg("dima", (lx + 380, top_y - 90), (-.8, .55), k=2.4, curl=(.1, .1, .1, .15), spread=.1, thumb=.3, seed=83))
    o.append(fx.sweat(820, 640, t, W(26), dur=1.0, k=1.4))
    layout.prop("ноутбук", (lx - 420, ly - 640, lx + 420, ly + 40))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(26) + .1, 10)
    return view("".join(o), 540 + dx, 1000 + dy, 1.0 + .07 * u, .8 * u, bg="#f3dcc0", t=t)


# ───────────── прихожая ─────────────
def hall(t):
    P = PL.hall(t, tod="evening", v=0)
    return P, P["a"], [P["svg"]]


def paper_tower(x, y, n, t, wob=0.0, seed=0):
    """Стопка папок в руках (низ в (x, y)), n — сколько; wob — качается."""
    o = ""
    for j in range(int(n)):
        dx = wob * 14 * j * math.sin(t * 9)
        o += folder(x + dx + 6 * ((j * 37 + seed) % 3 - 1), y - 46 * j, .32, (-6 + 5 * ((j * 13) % 3)) + wob * 4 * math.sin(t * 9 + j), seed=400 + j)
    return o


def frame_s07(t):
    """«почему так легко свалить дело на себя завтрашнего?»: прихожая; Дима (сегодня) сваливает папки на руки Диме-завтра в
    пижаме, стопка растёт, тот шатается и потеет; кот впереди к зрителю с «?»."""
    a, b = T0("s07"), T1("s07")
    P, A, o = hall(t)
    k = .74
    n_add = sum(1 for q in (W(31), W(32), W(34), W(35)) if t >= q)
    n = 3 + n_add
    wob = .3 + .7 * bump(t, W(35), .05, .7)
    tx2 = 760
    sway = .08 * math.sin(t * 6) * (.4 + wob)
    f2 = pajama(lambda: stand(tx2, t, "strain" if t > W(31) else "puzzled82", "d82_hold", k=k, fl=FLR, flip=True, lean_add=sway))
    o.append(f2["svg"])
    hx2, hy2 = f2["head"]
    wx = (f2["wrist"]["n"][0] + f2["wrist"]["f"][0]) / 2
    wy = min(f2["wrist"]["n"][1], f2["wrist"]["f"][1])
    o.append(paper_tower(wx, wy + 10, n, t, wob))
    top = wy + 10 - 46 * n
    toss = (t - max([q for q in (a, W(31), W(32), W(34), W(35)) if t >= q] or [a])) / .3
    f1 = pose.reach(lambda arms: stand(330, t, "smug", "d82_rest", k=k, fl=FLR, arms=arms, lean_add=.1), n=(wx - 120 + 40 * clamp(toss), top - 20))
    o.append(f1["svg"])
    if 0 <= toss < 1:
        o.append(folder(wx - 120 + 120 * toss, top - 40 - 60 * math.sin(math.pi * toss), .32, -20 + 20 * toss, seed=440))
    o.append(fx.sweat(hx2 - 60, hy2 - 30, t, W(35), dur=1.2, k=1.0))
    hop = bump(t, W(28), .05, .3)
    o.append(cat(560, FLR + 10, .62, t, dict(look=(0.0, .1), perk=1.0, smile=.6, tilt=8 * ease_io(ramp(t, W(28), .3)), legs=.4 * hop,
                                            tail=16 * math.sin(t * 4))))
    o.append(fx.question(560, FLR - 330, t, W(28) - .1, dur=2.2, k=.9))
    layout.prop("два Димы и стопка", camera.union([hero_box(), (wx - 140, top - 60, wx + 140, wy + 20)]))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(31), 6)
    return view("".join(o), 560 + dx, 1050 + dy, 1.08 + .05 * u, 0, t=t)


MIR = (720.0, 1000.0, 230.0, 330.0)     # большое зеркало: центр, полуоси


def mirror_frame(o_inner, gray=0.0, t=0.0):
    """Зеркало в деревянной раме, внутри — отражение (обрезано по стеклу); gray — отражение серое и тает в силуэт."""
    mx, my, rx, ry = MIR
    cid = f"mr{int(rx)}"
    clip = f'<clipPath id="{cid}"><ellipse cx="{mx}" cy="{my}" rx="{rx - 10}" ry="{ry - 10}"/></clipPath>'
    flt = '<filter id="gr205"><feColorMatrix type="saturate" values="0"/></filter>'
    o = shape(ellipse_pts(mx, my, rx + 34, ry + 34, 40), "#8a5a32", blob(ellipse_pts(mx + 20, my + 20, rx + 28, ry + 28, 30), "#6b4422", .5),
              w=5, seed=7001)
    o += shape(ellipse_pts(mx, my, rx, ry, 40), "#cfe3ee", "", w=4, seed=7002)
    refl = f'<g filter="url(#gr205)">{o_inner}</g>' if gray > .5 else o_inner
    o += f'<defs>{clip}{flt}</defs><g clip-path="url(#{cid})">{blob(ellipse_pts(mx, my, rx, ry, 30), "#dbe9f1")}{refl}'
    if gray > 0:
        o += blob(ellipse_pts(mx, my, rx, ry, 30), "#c8ced6", .55 * gray)
    o += line([(mx - rx * .6, my - ry * .4), (mx - rx * .3, my - ry * .75)], 8, "#ffffff", seed=7003, op=.8)
    o += '</g>'
    PL._dec("зеркало", (mx - rx - 34, my - ry - 34, mx + rx + 34, my + ry + 34))
    return o


def reflection(t, k, x, expr, touch=0.0):
    """Отражение Димы в зеркале (смотрит на Диму, flip); touch — тянет ладонь к стеклу навстречу."""
    hip = FLR + 200 - (people.LEG_LEN - 12) * k - 6
    if touch > 0:
        f = probe(lambda: pose.reach(lambda arms: people.dima82(x, hip, k, expr, "d82_rest", t=t, feet="stand", flip=True, arms=arms),
                                     n=(x - 230 * touch, hip - 330)))
    else:
        f = probe(lambda: people.dima82(x, hip, k, expr, "d82_rest", t=t, feet="stand", flip=True))
    return f["svg"]


def frame_s08(t):
    """«Себя через месяц голова видит»: прихожая, Дима стоит перед большим зеркалом, отражение повторяет и машет."""
    a, b = T0("s08"), T1("s08")
    P, A, o = hall(t)
    wave = ease_io(ramp(t, W(39) - .2, .4))
    o.append(mirror_frame(reflection(t, .8, MIR[0] + 60, "calm_smile", wave)))
    f = pose.reach(lambda arms: stand(330, t, "calm_smile", "d82_rest", k=.8, fl=FLR, arms=arms, head_add=.04),
                   n=(330 + 130 + 150 * wave, 1100 - 60 * wave))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(cat(1030, FLR, .5, t, dict(look=(-.8, -.3), perk=1.0, tail=12 * math.sin(t * 4), smile=.3)))
    layout.prop("Дима и зеркало", camera.union([hero_box(), (MIR[0] - MIR[2], MIR[1] - MIR[3], MIR[0] + MIR[2], MIR[1] + MIR[3])]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600 + 20 * u, 1040, 1.02 + .05 * u, 0, t=t)


def frame_s09(t):
    """«почти как чужого человека»: крупно — Дима у зеркала по пояс, отражение на «чужого» сереет и тает, «?»; Дима
    наклоняет голову."""
    a, b = T0("s09"), T1("s09")
    P, A, o = hall(t)
    g = ramp(t, W(43) - .1, .25)
    o.append(mirror_frame(reflection(t, .8, MIR[0] + 60, "puzzled82" if g < .5 else "numb"), gray=g, t=t))
    if g > .3:
        o.append(fx.question(MIR[0] + 30, MIR[1] - 120, t, W(43), dur=1.6, k=1.3))
    f = stand(330, t, "puzzled82", "d82_rest", k=.8, fl=FLR, head_add=.08 * ramp(t, a, .4))
    o.append(f["svg"])
    hx, hy = f["head"]
    gl = bump(t, W(43), .03, .3)
    layout.prop("зеркало", (MIR[0] - MIR[2], MIR[1] - MIR[3], MIR[0] + MIR[2], MIR[1] + MIR[3]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540 + 12 * gl * math.sin(t * 60), 1060, 1.38 + .05 * u, 0, t=t)


# ───────────── Стэнфорд ─────────────
def glasses(x, y, k):
    o = ""
    for s in (-1, 1):
        o += f'<circle cx="{x + s * 30 * k:.1f}" cy="{y:.1f}" r="{24 * k:.1f}" fill="#ffffff" fill-opacity=".25" stroke="#111" stroke-width="{6 * k:.1f}"/>'
    o += f'<line x1="{x - 6 * k:.1f}" y1="{y:.1f}" x2="{x + 6 * k:.1f}" y2="{y:.1f}" stroke="#111" stroke-width="{6 * k:.1f}"/>'
    return o


def clipboard(x, y, k, rot=0.0, u=0.0):
    o = shape(lib.rrect(-60, -80, 60, 80, 8), "#a8774a", "", w=4, seed=9200)
    o += shape(lib.rect_pts(-48, -64, 48, 72), "#fbf8f1", "", w=3, seed=9201)
    o += shape(lib.rrect(-24, -92, 24, -70, 5), "#9aa0aa", "", w=3, seed=9202)
    for i in range(3):
        if u * 3 > i:
            o += PR.check_mark(-10, -36 + 34 * i, .5, clamp(u * 3 - i), seed=9210 + i)
    return tf(o, x, y, k, rot)


def sci_cat(x, y, k, t, st, write=0.0, ticks=0.0):
    """Кот-учёный: очки и планшет в лапе."""
    o = cat(x, y, k, t, st)
    o += glasses(x - 12 * k / .6, y - 230 * k, k / .6)
    o += clipboard(x + 120 * k, y - 120 * k, k * 1.3, rot=-10 + 3 * math.sin(t * 9) * write, u=ticks)
    return o


def face_portrait(x, y, k, age=1.0, expr="calm82"):
    """Портрет Димы: голова и плечи худи (для экрана монитора); age — состаренное лицо (aging.py)."""
    people.C = people.PAL["dima"]
    ex = dict(people.EXPR["dima"][expr])
    if age > 1.0:
        ex["age"] = age
    o = shape([(-210, 330), (-170, 200), (-60, 150), (60, 150), (170, 200), (210, 330)], "#d4a23e",
              blob([(-60, 150), (0, 210), (60, 150)], "#a97b25"), w=5, seed=7101)
    o += shape(lib.rect_pts(-40, 90, 40, 170), "#ecc4a2", "", w=4, seed=7102)
    o += people.dima_head(ex)
    return tf(o, x, y, k)


def monitor(x, y, k, inner="", glow=.6):
    """Монитор на подставке (низ подставки (x, y)); inner — экран в мировых координатах (центр экрана — (x, y − 330k))."""
    sx, sy = x, y - 330 * k
    w, h = 300 * k, 220 * k
    o = shape(lib.rect_pts(x - 30 * k, y - 120 * k, x + 30 * k, y), "#5a606e", "", w=4, seed=7201)
    o += shape(lib.rrect(x - 110 * k, y - 16 * k, x + 110 * k, y + 6, 8), "#4a4f5c", "", w=4, seed=7202)
    o += shape(lib.rrect(sx - w - 22 * k, sy - h - 22 * k, sx + w + 22 * k, sy + h + 22 * k, 18 * k), "#2a2e38", "", w=5, seed=7203)
    cid = f"mon{int(x)}{int(k * 100)}"
    o += (f'<defs><clipPath id="{cid}"><rect x="{sx - w:.1f}" y="{sy - h:.1f}" width="{2 * w:.1f}" height="{2 * h:.1f}"/></clipPath></defs>'
          f'<rect x="{sx - w:.1f}" y="{sy - h:.1f}" width="{2 * w:.1f}" height="{2 * h:.1f}" fill="#cfe0f2"/>'
          f'<g clip-path="url(#{cid})">{inner}</g>')
    if glow > 0:
        o = PR.glow(sx, sy, 420 * k, .35 * glow, "#cfe3ff") + o
    return o


LAB_DESK = (600, FLR - 330)


def lab(t):
    P = PL.corridor(t, tod="day", v=2, number="")
    o = [P["svg"]]
    dx_, ty = LAB_DESK
    o.append(PR.desk(dx_, ty, w=640, depth=100, leg_h=320, seed=21))
    o.append(chair(300, FLR - 240, 1.0))
    A2 = {"desk": LAB_DESK, "desk_top": ty, "chair": (300, FLR - 240)}
    return A2, o


def lab_sitter(A2, t, expr, n=None, f=None, head_add=0.0, lean=.12, k=.8):
    cx_, cy_ = A2["chair"]
    x, hip = cx_, cy_ - 10
    feet = people.sit_kw(x, hip, k)["feet"]
    sx, sy = A2["desk"][0] - 60, A2["desk_top"] - 10
    n = n or (sx + 40 + 12 * math.sin(t * 16), sy - 10)
    f = f or (sx - 70, sy - 2)
    return pose.reach(lambda arms: people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=feet, head_add=head_add, lean_add=lean, arms=arms),
                      n=n, f=f)


def frame_s10(t):
    """«В Стэнфорде людям показали их лица»: лаборатория; Дима за столом, на мониторе его лицо (на «показали» выскакивает);
    кот-учёный в очках с планшетом."""
    a, b = T0("s10"), T1("s10")
    A2, o = lab(t)
    dx_, ty = LAB_DESK
    mx = dx_ + 140
    show = popu(t, W(48) - .05)
    inner = face_portrait(mx, ty - 330 * .9 - 10, .55 * max(.01, show), 1.0, "calm82") if show > 0 else ""
    o.append(monitor(mx, ty - 6, .9, inner, glow=.4 + .6 * show))
    fig = lab_sitter(A2, t, "wow82" if t > W(48) else "focus", head_add=.04, lean=.06)
    o.append(fig["svg"])
    o.append(sci_cat(1000, FLR, .8, t, dict(look=(-.8, -.2), perk=1.0, smile=.5, tail=12 * math.sin(t * 4)), write=1.0, ticks=ramp(t, W(48), 1.0)))
    o.append(fx.sparks(mx, ty - 600, t, W(48), dur=.8, k=.9, seed=5))
    layout.prop("Дима и монитор", camera.union([hero_box(), (mx - 300, ty - 560, mx + 300, ty)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 20 * u, 1080, 1.1 + .05 * u, 0, t=t)


def frame_s11(t):
    """«состаренные на компьютере»: вставка — монитор крупно, лицо Димы стареет по шагам: седина, морщины, борода; полосы
    помех на каждом шаге; рука на мышке."""
    a, b = T0("s11"), T1("s11")
    o = [table_bg("#8a8f9a", "#dfe6e9"), PR.glow(540, 960, 700, .4, "#cfe3ff")]
    steps = [a, W(51) + .25, W(53), W(53) + .35]
    ages = [1.0, 1.8, 2.5, 3.0]
    n = sum(1 for q in steps if t >= q) - 1
    age = ages[max(0, n)]
    gl = max(bump(t, q, .02, .2) for q in steps[1:])
    inner = face_portrait(540 + 10 * gl * math.sin(t * 70), 860, 1.45, age, "wow82" if n < 3 else "calm82")
    for j in range(4):
        if gl > .1:
            yy = 700 + 160 * j + 40 * math.sin(t * 50 + j)
            inner += f'<rect x="200" y="{yy:.1f}" width="700" height="14" fill="#ffffff" opacity="{.6 * gl:.2f}"/>'
    o.append(monitor(540, 1500, 1.55, inner, glow=.8))
    o.append(fx.sparks(860, 560, t, W(53), dur=.8, k=1.0, seed=6))
    layout.prop("монитор", (540 - 500, 1500 - 900, 540 + 500, 1500))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(53), 6)
    return view("".join(o), 540 + dx, 1000 + dy, 1.0 + .06 * u, 0, bg="#dfe6e9", t=t)


def frame_s12(t):
    """«и они стали больше откладывать на будущее»: Дима за столом лаборатории кидает монеты в копилку (каждая со звоном),
    копилка подпрыгивает; на мониторе — седой Дима; кот-учёный ставит галочки."""
    a, b = T0("s12"), T1("s12")
    A2, o = lab(t)
    dx_, ty = LAB_DESK
    mx = dx_ + 210
    o.append(monitor(mx, ty - 6, .9, face_portrait(mx, ty - 330 * .9 - 10, .55, 3.0, "calm82"), glow=.5))
    px, py = dx_ - 40, ty - 4
    drops = [W(56), W(58), W(60)]
    sq = max(bump(t, q + .4, .03, .25) for q in drops)
    o.append(piggy(px, py, .5, seed=11, sq=sq))
    n_in = sum(1 for q in drops if t >= q)
    hand = (px - 60, py - 220 - 30 * math.sin(t * 6))
    fig = lab_sitter(A2, t, "relief" if n_in else "focus", n=hand, head_add=.03, lean=.08)
    o.append(fig["svg"])
    for j, q in enumerate(drops):
        o.append(flying_coin(t, q, hand[0] + 10, hand[1] - 20, px, py - 130, d=.4, seed=20 + j, k=.9))
        if t < q:
            pass
    if n_in < 3:
        o.append(coin(hand[0] + 14, hand[1] - 10, .8, 20, seed=30))
    for j in range(n_in):
        o.append(fx.sparks(px, py - 150, t, drops[j] + .4, dur=.5, k=.6, seed=40 + j))
    o.append(sci_cat(1000, FLR, .8, t, dict(look=(-.9, .1), perk=1.0, smile=.7, tail=14 * math.sin(t * 4)), write=1.0, ticks=n_in / 3))
    layout.prop("Дима и копилка", camera.union([hero_box(), (px - 100, py - 300, px + 120, py)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 20 * u, 1060, 1.14 + .05 * u, 0, t=t)


# ───────────── решение ─────────────
def frame_s13(t):
    """«Поэтому теперь Дима представляет завтрашнего»: днём на диване; лампочка-идея на «Поэтому», на «представляет»
    облачко с Димой-завтра (пока бледным); кот на диване смотрит вверх."""
    a, b = T0("s13"), T1("s13")
    o, sf = living(t, "day", v=1, cal=False)
    f = sofa_dima(t, "resolve" if t < W(64) else "thoughtful", lean=.0, head_add=.04)
    o.append(f["svg"])
    o.append(sf["arm_r"])
    hx, hy = f["head"]
    o.append(fx.idea(hx - 20, hy - 230, t, W(61), dur=1.4, k=1.0))
    u = popu(t, W(64), .3)
    cx, cy = hx + 320, hy - 180
    if u > 0:
        m = mini_dima(cx - 10, cy + 130, .2, t, "calm82")
        inner = f'<g opacity=".55">{m["svg"]}</g>'
        o.append(PR.thought_cloud(cx, cy, 1.0, w=340, h=320, u=u, seed=6, inner=tf(inner, -cx, -cy)))
    o.append(cat(780, SEAT + 6, .6, t, dict(look=(-.3, -1.0), perk=1.0, smile=.5, tail=16 * math.sin(t * 4))))
    layout.prop("Дима и мысль", camera.union([hero_box(), (cx - 190, cy - 180, cx + 190, cy + 180)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1040, 1.12 + .05 * uu, 0, t=t)


def frame_s14(t):
    """«Диму живым и дарит ему»: крупнее — облачко, Дима-завтра в нём оживает: цветной, улыбается и машет, сердечко;
    на «дарит» Дима протягивает к облачку конверт с бантом; кот улыбается."""
    a, b = T0("s14"), T1("s14")
    o, sf = living(t, "day", v=1, cal=False)
    give = ease_out(ramp(t, W(69) - .1, .35))
    hx, hy = probe(lambda: sofa_dima(t, "warm"))["head"]
    cx, cy = hx + 310, hy - 170
    ex, ey = hx + 170 + 90 * give, hy + 120 - 200 * give
    f = sofa_dima_reach(t, "warm", n=(ex - 60, ey + 40), lean=.04 - .08 * give, head_add=.05)
    o.append(f["svg"])
    o.append(envelope(ex, ey, .3, -10, seed=500, bow=1.0))
    o.append(sf["arm_r"])
    live = ramp(t, W(67) - .1, .3)
    wave = math.sin(t * 10) * live
    m = mini_dima(cx - 10, cy + 130, .2, t, "laugh82" if live > .5 else "calm82",
                  arms={"n": ("ang", -.5 - .7 * live + .3 * wave, -1.0)} if live > 0 else {})
    inner = f'<g opacity="{.55 + .45 * live:.2f}">{m["svg"]}</g>'
    o.append(PR.thought_cloud(cx, cy, 1.0 + .05 * bump(t, W(67), .05, .3), w=340, h=320, u=1.0, seed=6, inner=tf(inner, -cx, -cy)))
    o.append(fx.heart(cx + 140, cy - 130, t, W(67), dur=1.2, k=.8))
    o.append(fx.sparks(cx, cy, t, W(67), dur=.8, k=.9, seed=8))
    o.append(cat(800, SEAT + 6, .6, t, dict(look=(-.4, -.8), perk=1.0, smile=1.0, tail=20 * math.sin(t * 5))))
    layout.prop("Дима, конверт и облачко", camera.union([hero_box(), (cx - 200, cy - 190, cx + 200, cy + 190)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640, 1020, 1.12 + .05 * uu, 0, t=t)


def frame_s15(t):
    """«первый шаг уже сегодня»: комната со столом днём; Дима за столом вкладывает бумаги в большой конверт, на «шаг» на
    конверте выскакивает бант-подарок, на «сегодня» искры; кот на столе придерживает конверт лапой."""
    a, b = T0("s15"), T1("s15")
    P = PL.study(t, tod="day", v=1, laptop=False, lamp=0.0)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    dx_, ty = A["desk"]
    ex, ey = dx_ - 10, ty - 80
    papers = 1.0 - ease_io(ramp(t, a + .05, W(72) - a - .1))
    bow = popu(t, W(72), .3)
    k = .8
    cx_, cy_ = A["chair"]
    hip = cy_ - 10
    feet = people.sit_kw(cx_, hip, k)["feet"]
    fig = pose.reach(lambda arms: people.dima82(cx_, hip, k, "focus_smile" if bow < .5 else "bliss", "sit_desk", t=t, feet=feet, lean_add=.12,
                                                arms=arms), n=(ex - 60, ey - 120 - 140 * papers), f=(ex - 160, ey + 20))
    o.append(fig["svg"])
    o.append(envelope(ex, ey, .55, -3, seed=600, bow=bow, papers=papers))
    o.append(fx.sparks(ex, ey - 120, t, W(74), dur=.9, k=1.0, seed=9))
    st = dict(look=(-.9, .3), perk=1.0, smile=.8, tail=16 * math.sin(t * 4))
    st.update(pose.paw(ex + 230, ty - 14, .5, (ex + 100, ey + 10)))
    o.append(cat(ex + 230, ty - 14, .5, t, st))
    layout.prop("Дима и конверт", camera.union([hero_box(), (ex - 130, ey - 150, ex + 130, ey + 80)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), (cx_ + ex) / 2 + 40, 1000, 1.25 + .05 * u, 0, t=t)


def mailbox(x, y, k=1.0, slot=0.0, seed=0):
    """Синий почтовый ящик на столбе (низ столба (x, y)); slot — щель подсвечена (письмо вошло). Без надписей."""
    o = shape(lib.rect_pts(x - 18 * k, y - 560 * k, x + 18 * k, y), "#5a606e", "", w=4, seed=seed + 1)
    o += shape(lib.rrect(x - 170 * k, y - 900 * k, x + 170 * k, y - 540 * k, 30 * k), "#3f6fb0",
               blob(lib.rect_pts(x + 100 * k, y - 900 * k, x + 170 * k, y - 540 * k), "#335a92", .8), w=5, seed=seed + 2)
    o += shape([(x - 180 * k, y - 900 * k), (x, y - 990 * k), (x + 180 * k, y - 900 * k)], "#335a92", "", w=5, seed=seed + 3)
    o += shape(lib.rrect(x - 110 * k, y - 820 * k, x + 110 * k, y - 790 * k, 10), "#1d2448", "", w=3, seed=seed + 4)
    if slot > 0:
        o += PR.glow(x, y - 805 * k, 160 * k, .6 * slot, "#fff1a8")
    o += shape(ellipse_pts(x, y - 680 * k, 46 * k, 46 * k, 16), "#FFD23F", "", w=4, seed=seed + 5)   # жёлтый кружок-знак
    PL._dec("почтовый ящик", (x - 180 * k, y - 990 * k, x + 180 * k, y))
    return o


def frame_s16(t):
    """«Налоговая отправлена»: улица днём, Дима у почтового ящика опускает конверт в щель на «отправлена», искры, Дима
    радуется."""
    a, b = T0("s16"), T1("s16")
    P = PL.street(t, tod="day", v=2)
    sfl = P["a"]["floor"]
    o = [P["svg"]]
    mx = 760
    o.append(mailbox(mx, sfl, .9, slot=bump(t, W(76) + .1, .05, .5), seed=900))
    slot = (mx, sfl - 805 * .9)
    drop = ease_io(ramp(t, a + .1, W(76) + .1 - a - .1))
    ex, ey = slot[0] - 150 + 150 * drop, slot[1] - 100 + 100 * drop
    f = pose.reach(lambda arms: stand(420, t, "focus_smile" if drop < 1 else "proud82", "d82_rest", k=.8, fl=sfl, arms=arms, lean_add=.06),
                   n=(ex - 90, ey + 10))
    o.append(f["svg"])
    if drop < .98:
        o.append(envelope(ex, ey, .34, 90 * drop - 10, seed=700, bow=1.0))
    o.append(fx.sparks(slot[0], slot[1] - 80, t, W(76) + .15, dur=.9, k=1.0, seed=11))
    o.append(cat(180, sfl, .5, t, dict(look=(.8, -.5), perk=1.0, smile=.8, tail=18 * math.sin(t * 5))))
    layout.prop("Дима и почтовый ящик", camera.union([hero_box(), (mx - 180, sfl - 990 * .9, mx + 180, sfl)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, sfl - 470, 1.08 + .05 * u, 0, t=t)


def receipts(x, y, k=1.0, seed=0):
    """Стопка сложенных квитанций (низ по центру)."""
    o = ""
    for j in range(7):
        o += shape(lib.rect_pts(-150 + 6 * (j % 3), -22 - 22 * j, 150 - 4 * (j % 2), -22 * j), ("#fbf8f1", "#f2ecdc")[j % 2],
                   line([(-120, -12 - 22 * j), (100, -12 - 22 * j)], 2, "#c9c2b2", seed=seed + 40 + j), w=3, seed=seed + j)
    return tf(o, x, y, k)


def sleep_scene(t, eye=0.0, expr="relief"):
    o, sf = living(t, "evening", v=0, cal=False)
    o.append(PR.glow(560, FLR - 500, 700, .25, "#ffd58a"))
    f = sofa_dima(t, expr, x=380, lean=-.06, head_add=.03, arms={"n": ("ang", .6, -1.4)})
    o.append(f["svg"])
    hx, hy = f["head"]
    rx, ry = 790, SEAT + 30
    o.append(receipts(rx, ry, 1.0, seed=800))
    o.append(sf["arm_r"])
    o.append(CT.curl(rx, ry - 150, .5, dict(eye=eye, breath=1.3, turn=.3 * eye), t))
    return o, f, (rx, ry)


def frame_s17(t):
    """«а кот спит на сложенных квитанциях»: вечер, уютно; кот клубком спит на стопке квитанций на диване, Z; Дима
    рядом с кружкой улыбается."""
    a, b = T0("s17"), T1("s17")
    o, f, (rx, ry) = sleep_scene(t)
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.1, col="red", coffee=True, steam=1.0, t=t, seed=3))
    o.append(fx.zzz(rx - 60, ry - 330, t, W(79) - .1, dur=0.0, k=1.0))
    o.append(fx.heart(rx + 120, ry - 300, t, W(82), dur=1.0, k=.7))
    layout.prop("кот на квитанциях", (rx - 260, ry - 300, rx + 240, ry + 10))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 40 * u, 1060, 1.18 + .06 * u, 0, t=t)


def frame_s18(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает."""
    return cta_code(t, T0("s18"), T1("s18"))


def frame_s19(t):
    """«если ты тоже всё оставляешь завтрашнему себе»: диван, Дима машет зрителю, кот приоткрывает глаз и машет хвостом;
    «СТАРТ» в углу."""
    a, b = T0("s19"), T1("s19")
    eye = ease_out(ramp(t, W(88), .3))
    o, f, (rx, ry) = sleep_scene(t, eye=eye, expr="smile_cam")
    o.append(fx.heart(rx + 100, ry - 300, t, W(89), dur=1.2, k=.8))
    layout.prop("Дима и кот на квитанциях", camera.union([hero_box(), (rx - 260, ry - 300, rx + 240, ry + 10)]))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600, 1060, 1.1 + .04 * u, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
