"""Рилс 183 «ОТЛОЖИЛ И ГРЫЗЁТ СЕБЯ»: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из
shots.json и voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана).
Место — комната со столом кита (study v0): вечером (самоедство, «бывает», отчёт двигается) и утром/днём (следующий день,
исследование в Канаде). Самоедство — грозовая туча над головой Димы с молнией; отчёт — жёлтая папка «ОТЧЁТ»."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, fx, layout, motion, pose  # noqa: E402,F401
import places as PL  # noqa: E402
from studio_props import paper  # noqa: E402
from studio_props import speech  # noqa: E402

HIT = stress(1, .3)           # ударный слог хука: «отложил»
FLR = PL.FLOOR
SV = 0                        # комната: стол справа (x 380…980), стул слева, окно справа, шкаф слева
CAT_DESK = (930, 1162)        # кот сидит на правом краю стола


# ───────────── общее ─────────────
def room(t, tod="evening", laptop=True):
    return PL.study(t, tod=tod, v=SV, laptop=laptop)


def dusk(P, u=1.0):
    """Вечер без черноты: лёгкая синева и тёплый круг лампы на столе."""
    dx_, ty = P["a"]["desk"]
    return rect(-1400, -1400, 2600, 2900, "#2a2f5c", .18 * u) + PR.glow(dx_ + 230, ty - 160, 520, .55 * u, "#ffd58a")


def base(t, tod="evening", laptop=True, chair_=True):
    P = room(t, tod, laptop)
    A = P["a"]
    o = [P["svg"], P["fg"]]
    if tod == "evening":
        o.append(dusk(P))
    if chair_:
        o.append(chair(A["chair"][0], A["chair"][1], 1.0))
    return P, A, o


def dstand(x, t, expr="proud82", pose_="d82_rest", k=.84, lift=0.0, **kw):
    return stand(x, t, expr, pose_, k=k, fl=FLR - lift, **kw)


def hero_box():
    return next(b["box"] for b in reversed(layout.REG["world"]) if b["kind"] == "hero")


def drop_hero():
    layout.REG["world"][:] = [q for q in layout.REG["world"] if q["kind"] != "hero"]


def at_desk(A, t, expr, hands=None, head_add=0.0, lean=0.0, k=.8):
    cx_, cy_ = A["chair"]
    hip = cy_ - 10

    def mk(arms):
        kw = {"arms": arms} if arms else {}
        return people.dima82(cx_, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(cx_, hip, k)["feet"],
                             head_add=head_add, lean_add=lean, **kw)
    return pose.reach(mk, **hands) if hands else mk(None)


def folder(x, y, k=.4, rot=0.0, grey=0.0):
    o = paper.folder(x, y, k, "ОТЧЁТ", rot)
    if grey > 0:
        o += f'<g opacity="{.55 * grey:.3f}">' + tf(shape([(-172, -152, 1), (172, -152, 1), (172, 122, 1), (-172, 122, 1)], "#6f7480", "", w=0.1, seed=1), x, y, k, rot) + "</g>"
    return o


def storm_over(x, y, t, flash=0.0, w=420, h=200, s=1.0, seed=0):
    """Грозовая туча над головой (x, y — центр дна), чуть качается."""
    return PR.storm(x + 8 * math.sin(t * 2.3 + seed), y + 6 * math.sin(t * 3.1), w, h, s, s, seed=seed, flash=flash)


def desk_cat(t, st=None, k=.45):
    s = dict(look=(-.8, -.2), perk=.8, smile=.4, tail=10 * math.sin(t * 3))
    s.update(st or {})
    return cat(CAT_DESK[0], CAT_DESK[1], k, t, s)


# ───────────── хук и петля ─────────────
def hook_body(t, mark=True):
    """Дима за столом: папка «ОТЧЁТ» уже отлетает по столу от его толчка, Дима бьёт себя ладонью по лбу, над ним туча с молнией;
    кот на столе отпрянул."""
    P, A, o = base(t, "evening", laptop=True)
    dx_, ty = A["desk"]
    slide = ease_out(clamp((t + .3) / .45))
    fxp = dx_ - 160 + 190 * slide
    o.append(folder(fxp, ty - 40, .42, rot=-8 + 20 * slide))
    probe = at_desk(A, t, "wince")
    hx, hy = probe["head"]
    drop_hero()
    slap = bump(t, HIT, .06, .3)
    near = clamp((t + .25) / .3)
    tgt = (hx + 50 + 140 * (1 - near) + 20 * (1 - slap), hy - 10 + 90 * (1 - near))
    f = at_desk(A, t, "wince", hands={"n": tgt, "f": (fxp - 120 + 40 * (1 - slide), ty - 40)}, head_add=-.08 * slap - .04)
    o.append(desk_cat(t, dict(look=(-.9, -.4), perk=1.0, smile=0.0, legs=.4 * bump(t, .05, .05, .3), tilt=-8)))
    o.append(f["svg"])
    fx_, fy_ = f["head"]
    o.append(storm_over(fx_ + 10, fy_ - 120, t, flash=bump(t, HIT, .05, .3), w=380, h=170))
    o.append(PR.bolt(fx_ - 40, fy_ - 130, fx_ - 10, fy_ - 70, u=ramp(t, HIT - .05, .7), w=30, seed=2))
    o.append(fx.exclaim(fx_ + 170, fy_ - 40, t, -1.0, dur=9.0, k=.7))
    if mark:
        layout.prop("Дима под тучей и папка", camera.union([hero_box(), (fx_ - 200, fy_ - 280, fx_ + 210, fy_ - 110), (fxp - 80, ty - 100, fxp + 80, ty + 20)]))
    return "".join(o)


HOOK_CAM = (600, 900, 1.12)


def frame_s01(t):
    """ХУК: Дима отпихнул папку «ОТЧЁТ» и бьёт себя по лбу под грозовой тучей."""
    dx, dy = shake(t, HIT, 10)
    return hook_view(hook_body(t), t, HIT, *HOOK_CAM, 0, dx=dx, dy=dy)


def frame_s16(t):
    """ПЕТЛЯ: кадр хука, время хука идёт к его кадру 0, камера разгоняется к первому кадру."""
    tt = t - T1("s16")
    return loop_view(hook_body(tt, mark=False), t, T0("s16"), T1("s16"), HIT, *HOOK_CAM)


# ───────────── боль ─────────────
def frame_s02(t):
    """«а потом весь вечер ругал себя»: Дима ходит по комнате, туча над ним, на «ругал» — молния, кот следит со стола."""
    a, b = T0("s02"), T1("s02")
    P, A, o = base(t, "evening")
    dx_, ty = A["desk"]
    o.append(folder(dx_ + 20, ty - 40, .4, rot=12))
    ph = (t - a) / .9
    x = 250 + 320 * (.5 - .5 * math.cos(math.pi * clamp((t - a) / (b - a))))
    if t < W(10):
        f = people.dima82_walk(x, FLR - (people.LEG_LEN - 12) * .84 - 6, .84, ph % 1, t=t, expr="upset", mug=False)
    else:
        f = dstand(x, t, "wince", "d82_hold", k=.84, head_add=-.06)
    o.append(desk_cat(t, dict(look=(-.9, -.1), perk=1.0, smile=0.0)))
    o.append(f["svg"])
    fx_, fy_ = f["head"]
    zap = W(10)
    o.append(storm_over(fx_ + 10, fy_ - 110, t, flash=bump(t, zap, .05, .3), w=380, h=170, seed=3))
    o.append(PR.bolt(fx_ - 30, fy_ - 120, fx_ + 10, fy_ - 60, u=ramp(t, zap - .05, .8), w=34, seed=5))
    o.append(PR.bolt(fx_ + 90, fy_ - 120, fx_ + 70, fy_ - 60, u=ramp(t, W(11) - .05, .8), w=28, seed=6))
    o.append(fx.sweat(fx_ - 70, fy_ - 10, t, zap, dur=1.0, k=1.0))
    layout.prop("Дима под тучей", camera.union([hero_box(), (fx_ - 200, fy_ - 300, fx_ + 210, fy_ - 100)]))
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, zap, 9)
    return view("".join(o), 560 + dx, 700 + dy, .88 + .03 * uu, 0, t=t)


def frame_s03(t):
    """«На следующий день браться за отчёт»: утро, Дима сел за стол и медленно тянется дрожащей рукой к папке."""
    a, b = T0("s03"), T1("s03")
    P, A, o = base(t, "morning", laptop=False)
    dx_, ty = A["desk"]
    fxp, fyp = dx_ - 60, ty - 40
    o.append(folder(fxp, fyp, .45, rot=-4 + 2 * math.sin(t * 9)))
    u = ease_io(ramp(t, a, W(17) + .2 - a))
    shiver = 6 * math.sin(t * 30)
    f = at_desk(A, t, "nervous", hands={"n": (fxp - 160 + 110 * u, fyp - 20 + shiver)}, lean=.05 * u)
    o.append(desk_cat(t, dict(look=(-.8, .1), perk=.7, smile=.2)))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 70, hy - 10, t, W(15), dur=1.4, k=.9))
    layout.prop("Дима и папка", camera.union([hero_box(), (fxp - 80, fyp - 70, fxp + 80, fyp + 60)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600 + 20 * uu, 1050, 1.05 + .06 * uu, 0, t=t)


def frame_s04(t):
    """«было ещё страшнее»: вставка — папка «ОТЧЁТ» растёт и нависает над столом, Дима отпрянул за спинку стула, пот."""
    a, b = T0("s04"), T1("s04")
    P, A, o = base(t, "morning", laptop=False, chair_=False)
    dx_, ty = A["desk"]
    grow = ease_out(ramp(t, a - .1, W(19) - a + .3))
    big = .45 + 1.25 * grow
    o.append(PR.glow(dx_ - 40, ty - 300, 600, .3 * grow, "#5a5f73"))
    o.append(folder(dx_ - 40, ty - 60 - 260 * grow, big, rot=-6 + 4 * math.sin(t * 7)))
    cx_, cy_ = A["chair"]
    x = cx_ - 140 - 60 * grow
    o.append(chair(cx_, cy_, 1.0))
    f = dstand(x, t, "scared", "d82_hold", k=.84, head_add=.05 * math.sin(t * 16))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(fx.sweat(hx - 70, hy - 20, t, W(19), dur=1.2, k=1.2))
    o.append(fx.exclaim(hx + 40, hy - 220, t, W(20), dur=1.0, k=.9))
    layout.prop("папка ОТЧЁТ нависает", (dx_ - 40 - 175 * big, ty - 60 - 260 * grow - 155 * big, dx_ - 40 + 175 * big, ty - 60 - 260 * grow + 125 * big),
                text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(20), 10)
    return view("".join(o), 480 + 20 * uu + dx, 960 + dy, 1.0 + .06 * uu, 0, t=t)


# ───────────── почему ─────────────
def frame_s05(t):
    """«Знаешь, почему»: кот на столе поворачивается к Диме (Дима сидит, папка отодвинута), над котом «?»."""
    a, b = T0("s05"), T1("s05")
    P, A, o = base(t, "evening")
    dx_, ty = A["desk"]
    o.append(folder(dx_ - 80, ty - 40, .4, rot=6))
    f = at_desk(A, t, "look_cat74", head_add=.05)
    turn = ease_io(ramp(t, a, .4))
    hop = bump(t, W(22), .05, .3)
    o.append(f["svg"])
    o.append(cat(CAT_DESK[0] - 40, CAT_DESK[1] - 30 * hop, .55, t, dict(look=(-.9 * turn + .3 * (1 - turn), -.3), perk=1.0, smile=.7,
                                                                       tilt=10 * turn, paw=.6 * ramp(t, W(22), .25), legs=.4 * hop)))
    o.append(fx.question(CAT_DESK[0] - 20, CAT_DESK[1] - 300, t, W(22), dur=2.2, k=1.0))
    layout.prop("кот и Дима", camera.union([hero_box(), (CAT_DESK[0] - 160, CAT_DESK[1] - 330, CAT_DESK[0] + 140, CAT_DESK[1])]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640 + 20 * uu, 1030, 1.08 + .05 * uu, 0, t=t)


def frame_s06(t):
    """«тем дольше откладываешь»: Дима отодвигает папку к самому краю стола, туча над ним темнеет."""
    a, b = T0("s06"), T1("s06")
    P, A, o = base(t, "evening")
    dx_, ty = A["desk"]
    push = ease_io(ramp(t, a, W(28) + .2 - a))
    fxp = dx_ - 100 + 260 * push
    o.append(folder(fxp, ty - 40, .4, rot=6 + 10 * push))
    f = at_desk(A, t, "side_eye", hands={"n": (fxp - 70, ty - 50)}, lean=.12 * push)
    o.append(desk_cat(t, dict(look=(-.9, -.1), perk=.8)))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(storm_over(hx + 10, hy - 140, t, flash=0.0, w=380 + 80 * push, h=180 + 40 * push, seed=7))
    layout.prop("Дима и папка", camera.union([hero_box(), (fxp - 80, ty - 100, fxp + 80, ty + 20)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 20 * uu, 1010, 1.05 + .05 * uu, 0, t=t)


def frame_s07(t):
    """«Дело, за которое себя грызёшь»: Дима встал и держит папку на вытянутой руке, над папкой своя тучка."""
    a, b = T0("s07"), T1("s07")
    P, A, o = base(t, "evening")
    x = 420
    probe = dstand(x, t, "grimace_ok", "d82_rest", k=.86)
    hx, hy = probe["head"]
    drop_hero()
    arm = ease_out(ramp(t, a, .4))
    tgt = (hx + 260 + 40 * arm, hy + 140)
    f = pose.reach(lambda arms: dstand(x, t, "grimace_ok", "d82_rest", k=.86, arms=arms, head_add=-.06), n=tgt)
    o.append(desk_cat(t, dict(look=(-.9, -.2), perk=1.0, smile=.2)))
    o.append(f["svg"])
    wx, wy = f["wrist"]["n"] if isinstance(f.get("wrist"), dict) else tgt
    o.append(folder(wx + 70, wy + 10, .42, rot=8 * math.sin(t * 4)))
    o.append(storm_over(wx + 70, wy - 90, t, w=230, h=110, s=ease_out(ramp(t, W(33), .4)), seed=9))
    layout.prop("Дима с папкой", camera.union([hero_box(), (wx - 30, wy - 190, wx + 170, wy + 80)]), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600 + 20 * uu, 1000, 1.0 + .05 * uu, 0, t=t)


def frame_s07b(t):
    """«становится неприятным»: вставка — папка «ОТЧЁТ» в руке сереет, над ней тучка с молнией, линии неприятного запаха."""
    a, b = T0("s07b"), T1("s07b")
    o = [rect(-1400, -1400, 2600, 2900, "#d9d2c4")]
    g = ease_io(ramp(t, a, W(36) + .3 - a))
    cx, cy = 560, 1000
    o.append(folder(cx, cy, 1.6, rot=-4 + 3 * math.sin(t * 8), grey=g))
    for i in range(3):
        xx = cx - 160 + 160 * i
        o.append(line([(xx + 20 * math.sin(t * 5 + i + q * .8), cy - 260 - 40 * q) for q in range(5)], 7, "#7c8a5a", op=.8 * g, seed=60 + i))
    o.append(storm_over(cx, cy - 460, t, flash=bump(t, W(36), .05, .3), w=520, h=230, seed=11))
    o.append(PR.bolt(cx - 40, cy - 470, cx - 10, cy - 300, u=ramp(t, W(36) - .05, .8), w=36, seed=12))
    layout.prop("папка ОТЧЁТ сереет", (cx - 280, cy - 250, cx + 280, cy + 200), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    dx, dy = fx.shake(t, W(36), 8)
    return view("".join(o), 560 + dx, 900 + dy, 1.0 + .05 * uu, 0, bg="#d9d2c4", t=t)


def write_hand(tip, side=1, pen=False):
    """Рука входит справа снизу, кисть в tip (держит предмет); pen — с ручкой."""
    tx, ty = tip
    o = shape(lib.band([(tx + 520, ty + 560), (tx + 200, ty + 180)], 170, 130), "#e8b33c", "", w=5, seed=5101)
    o += shape(lib.band([(tx + 220, ty + 200), (tx + 70, ty + 50)], 120, 92), "#ecc4a2", "", w=5, seed=5102)
    if pen:
        o += PR.pen(tx + 20, ty + 20, 1.5, rot=-45)
    o += shape(ellipse_pts(tx + 60, ty + 54, 46, 40, 14), "#ecc4a2", "", w=4, seed=5103)
    return o


def frame_s08(t):
    """«и голова от него убегает»: Дима убегает от стола влево, папка остаётся на столе, кот смотрит вслед."""
    a, b = T0("s08"), T1("s08")
    P, A, o = base(t, "evening")
    dx_, ty = A["desk"]
    o.append(folder(dx_ - 40, ty - 40, .42, rot=-5, grey=.6))
    o.append(storm_over(dx_ - 40, ty - 130, t, w=230, h=110, seed=9))
    u = ramp(t, a + .1, b - a)
    x = 560 - 520 * lib.ease_in(u)
    f = people.dima82_run(x, FLR - (people.LEG_LEN - 12) * .82 - 6, .82, (t * 2.4) % 1, t=t, flip=True, boot=False, sandwich=False, expr="rush82")
    o.append(desk_cat(t, dict(look=(-1.0, -.1), perk=1.0, smile=.3, tilt=-10)))
    o.append(f["svg"])
    hx, hy = f["head"]
    o.append(PR.speed_arcs(hx + 170, hy + 220, 1.0, t=t, seed=3, ang=0.0))
    layout.prop("Дима убегает от папки", camera.union([hero_box(), (dx_ - 120, ty - 200, dx_ + 60, ty + 20)]), text_ok=True)
    return view("".join(o), 500, 1010, .92, 0, t=t)


# ───────────── исследование ─────────────
def books(x, y, k=1.0, web=0.0):
    o = ""
    for i, c in enumerate(("#c96f4a", "#4f7bb0", "#6f9a5a", "#e2453a")):
        o += shape(lib.rrect(x - 110 * k + 6 * (i % 2) * k, y - 40 * k * (i + 1), x + 110 * k, y - 40 * k * i, 6 * k), c,
                   line([(x - 90 * k, y - 40 * k * i - 20 * k), (x + 90 * k, y - 40 * k * i - 20 * k)], 2.4, "#f7f1e3", taper=0, wmin=1, seed=70 + i),
                   w=3.6, seed=60 + i)
    if web > 0:
        o += f'<g opacity="{web:.3f}">' + PR.cobweb(x + 70 * k, y - 160 * k, .9 * k, seed=3) + "</g>"
    return o


def lazy_student(A, t, a, look_phone=True):
    """Дима-студент откинулся на стуле с телефоном."""
    cx_, cy_ = A["chair"]
    hip = cy_ - 10
    probe = people.dima82(cx_, hip, .8, "screen80", "sit_desk", t=t, feet=people.sit_kw(cx_, hip, .8)["feet"], lean_add=-.18)
    hx, hy = probe["head"]
    drop_hero()
    ph = (hx + 120, hy + 150 + 6 * math.sin(t * 5))
    f = pose.reach(lambda arms: people.dima82(cx_, hip, .8, "screen80", "sit_desk", t=t, feet=people.sit_kw(cx_, hip, .8)["feet"],
                                              lean_add=-.18, arms=arms), n=ph)
    return f, ph


def frame_s09(t):
    """«В Канаде студенты перед первым экзаменом»: светлый день, Дима-студент откинулся на стуле с телефоном, рядом стопка учебников."""
    a, b = T0("s09"), T1("s09")
    P, A, o = base(t, "day", laptop=False)
    dx_, ty = A["desk"]
    o.append(books(dx_ - 30, ty - 6, .8))
    f, ph = lazy_student(A, t, a)
    o.append(f["svg"])
    o.append(PR.phone_flat(ph[0] + 20, ph[1] - 10, 1.0, rot=-60, face_down=False, glow_=.6))
    hx, hy = f["head"]
    o.append(PR.thought_cloud(hx - 40, hy - 260, .9, w=260, h=150, u=ramp(t, W(46), .3), seed=4,
                              inner=tf(books(0, 60, .45), 0, 0, 1)))
    layout.prop("студент и учебники", camera.union([hero_box(), (dx_ - 150, ty - 200, dx_ + 90, ty)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 30 * uu, 1040, 1.05 + .05 * uu, 0, t=t)


def frame_s09b(t):
    """«откладывали подготовку»: Дима ногой отодвигает учебники и листает телефон, на учебниках паутинка."""
    a, b = T0("s09b"), T1("s09b")
    P, A, o = base(t, "day", laptop=False)
    dx_, ty = A["desk"]
    sl = ease_out(ramp(t, W(49), .4))
    o.append(books(dx_ - 30 + 180 * sl, ty - 6, .8, web=sl))
    f, ph = lazy_student(A, t, a)
    o.append(f["svg"])
    o.append(PR.phone_flat(ph[0] + 20, ph[1] - 10, 1.0, rot=-60, face_down=False, glow_=.8))
    hx, hy = f["head"]
    o.append(fx.heart(ph[0] + 60, ph[1] - 140, t, a + .3, dur=1.0, k=.6))
    layout.prop("студент и учебники", camera.union([hero_box(), (dx_ - 150 + 180 * sl, ty - 200, dx_ + 90 + 180 * sl, ty)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 600 + 20 * uu, 1040, 1.02 + .04 * uu, 0, t=t)


def frame_s10(t):
    """«Те, кто потом простил себе это»: Дима стоит, кладёт ладонь на грудь и выдыхает, туча над ним тает, сердечко."""
    a, b = T0("s10"), T1("s10")
    P, A, o = base(t, "day", laptop=False)
    dx_, ty = A["desk"]
    o.append(books(dx_ - 30, ty - 6, .8))
    x = 420
    probe = dstand(x, t, "relief", "d82_rest", k=.86)
    hx, hy = probe["head"]
    drop_hero()
    f = pose.reach(lambda arms: dstand(x, t, "relief" if t > W(53) else "calm82", "d82_rest", k=.86, arms=arms, head_add=.06 * ramp(t, W(53), .4)),
                   n=(hx + 30, hy + 230))
    o.append(f["svg"])
    melt = ease_io(ramp(t, W(53) - .1, .7))
    o.append(storm_over(hx + 10, hy - 150, t, w=420, h=200, s=1 - .9 * melt, seed=13))
    o.append(fx.heart(hx + 60, hy - 200, t, W(53), dur=1.4, k=1.0))
    o.append(fx.sparks(hx + 10, hy - 200, t, W(54), dur=.9, k=.9, seed=3))
    layout.prop("Дима выдыхает", camera.union([hero_box(), (hx - 220, hy - 360, hx + 230, hy - 150)]))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 560 + 20 * uu, 1000, 1.0 + .05 * uu, 0, t=t)


def frame_s11(t):
    """«перед следующим экзаменом откладывали меньше»: Дима открыл учебник и пишет, на листе выскакивают галочки."""
    a, b = T0("s11"), T1("s11")
    P, A, o = base(t, "day", laptop=False)
    dx_, ty = A["desk"]
    o.append(books(dx_ + 230, ty - 6, .6))
    o.append(PR.book_open(dx_ - 120, ty - 30, 1.0))
    checks = sum(1 for q in (W(57), W(58), W(60)) if t >= q)
    u = clamp((t - max([q for q in (W(57), W(58), W(60)) if t >= q] or [a])) / .25)
    o.append(PR.checklist(dx_ + 80, ty - 110, 1.0, rot=-6, checks=checks, u=u, seed=2))
    wob = 6 * math.sin(t * 22)
    f = at_desk(A, t, "focus_smile", hands={"n": (dx_ + 60 + wob, ty - 120 + 30 * checks), "f": (dx_ - 140, ty - 40)}, lean=.12)
    o.append(f["svg"])
    wx, wy = f["hold"]
    o.append(PR.pen(wx + 8, wy + 6, .8, rot=-30))
    if t >= W(60):
        o.append(fx.sparks(dx_ + 80, ty - 260, t, W(60), dur=.9, k=1.0, seed=5))
    layout.prop("учебник и галочки", (dx_ - 220, ty - 230, dx_ + 170, ty + 10))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 580 + 20 * uu, 1030, 1.12 + .05 * uu, 0, t=t)


# ───────────── теперь ─────────────
def frame_s12(t):
    """«Поэтому теперь Дима говорит себе «бывает»»: вечер, Дима у стола пожимает плечами и улыбается, пузырь «Бывает», кот кивает."""
    a, b = T0("s12"), T1("s12")
    P, A, o = base(t, "evening")
    dx_, ty = A["desk"]
    o.append(folder(dx_ - 40, ty - 40, .4, rot=-4))
    say = W(64)                # пузырь на «говорит»: «Бывает» читается до конца плана
    f = dstand(470, t, "calm_smile" if t > say else "calm82", "d82_shrug" if t > say - .1 else "d82_rest", k=.86, head_add=.05 * math.sin(t * 3))
    nod = bump(t, say + .2, .08, .25)
    o.append(desk_cat(t, dict(look=(-.9, -.2 + .5 * nod), perk=1.0, smile=.9)))
    o.append(f["svg"])
    hx, hy = f["head"]
    if t >= say - .05:
        uu_ = lib.back_out(clamp((t - say + .05) / .3), 2.0)
        o.append(speech.bubble(hx + 250, hy - 220, 340, 170, uu_, "Бывает", tail=(-110, 80), size=62))
    o.append(fx.idea(hx - 130, hy - 150, t, W(61), dur=1.2, k=.8))
    layout.prop("Дима говорит себе", camera.union([hero_box(), (hx + 60, hy - 330, hx + 430, hy - 100)]), text_ok=True)
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 20 * uu, 1000, 1.0 + .05 * uu, 0, t=t)


def frame_s13(t):
    """«и делает по отчёту одну маленькую вещь»: Дима сел за ноутбук, папка открыта рядом, на экране появляется одна строчка."""
    a, b = T0("s13"), T1("s13")
    P, A, o = base(t, "evening", laptop=False)
    dx_, ty = A["desk"]
    o.append(folder(dx_ + 210, ty - 40, .36, rot=8))
    ln = ramp(t, W(68), W(73) - W(68)) / 7
    o.append(PR.laptop(dx_ + 20, ty - 10, .8, open_=1.0, screen="lines", lines=ln, t=t, seed=1, glow=.3))
    tap = 8 * math.sin(t * 22) * (t > W(68))
    f = at_desk(A, t, "focus", hands={"n": (dx_ + 10, ty - 30 + tap), "f": (dx_ - 50, ty - 34 - tap)}, lean=.08)
    o.append(desk_cat(t, dict(look=(-.8, .2), perk=1.0, smile=.6)))
    o.append(f["svg"])
    if t >= W(73):
        o.append(fx.sparks(dx_ + 20, ty - 260, t, W(73), dur=.8, k=.8, seed=6))
    layout.prop("ноутбук с отчётом", (dx_ - 150, ty - 260, dx_ + 190, ty))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 20 * uu, 1040, 1.1 + .05 * uu, 0, t=t)


def frame_s14(t):
    """«Отчёт двигается»: вставка — экран ноутбука крупно, строчки прибывают одна за другой."""
    a, b = T0("s14"), T1("s14")
    o = [rect(-1400, -1400, 2600, 2900, "#e9dcc4"), shape(lib.rect_pts(-200, 1250, 1300, 1700), "#a8774a", "", w=5, seed=3)]
    ln = (1 + 6 * ramp(t, a, b - a)) / 7
    o.append(PR.laptop(540, 1250, 2.2, open_=1.0, screen="lines", lines=ln, t=t, seed=1, glow=.4))
    layout.prop("экран отчёта", (140, 560, 940, 1260))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 960, 1.0 + .06 * uu, 0, bg="#e9dcc4", t=t)


def frame_s14b(t):
    """«а кот кивает каждой новой строчке»: Дима печатает, на экране строчки, кот на столе кивает на каждой строчке."""
    a, b = T0("s14b"), T1("s14b")
    P, A, o = base(t, "evening", laptop=False)
    dx_, ty = A["desk"]
    o.append(folder(dx_ + 210, ty - 40, .36, rot=8))
    ln = (3 + 4 * ramp(t, a, b - a)) / 7
    o.append(PR.laptop(dx_ + 20, ty - 10, .8, open_=1.0, screen="lines", lines=ln, t=t, seed=1, glow=.3))
    tap = 8 * math.sin(t * 22)
    f = at_desk(A, t, "focus_smile", hands={"n": (dx_ + 10, ty - 30 + tap), "f": (dx_ - 50, ty - 34 - tap)}, lean=.08)
    nod = max(bump(t, q, .08, .22) for q in (W(78), W(80), W(81)))
    o.append(desk_cat(t, dict(look=(-.7, -.1 + .7 * nod), perk=1.0, smile=1.0, tilt=-6 * nod), k=.5))
    o.append(f["svg"])
    layout.prop("ноутбук и кот", (dx_ - 150, ty - 300, CAT_DESK[0] + 120, ty))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 640 + 20 * uu, 1030, 1.08 + .05 * uu, 0, t=t)


# ───────────── призыв ─────────────
def frame_s15(t):
    """ПРИЗЫВ: поле комментария, «СТАРТ» крупно, Дима, кот прыгает к нему."""
    return cta_code(t, T0("s15"), T1("s15"))


def frame_s15b(t):
    """«грызёшь себя за отложенные дела»: Дима спокойно печатает, туч нет, кот на столе кивает и смотрит на зрителя."""
    a, b = T0("s15b"), T1("s15b")
    P, A, o = base(t, "evening", laptop=False)
    dx_, ty = A["desk"]
    o.append(folder(dx_ + 210, ty - 40, .36, rot=8))
    o.append(PR.laptop(dx_ + 20, ty - 10, .8, open_=1.0, screen="lines", lines=1.0, t=t, seed=1, glow=.3))
    tap = 8 * math.sin(t * 22)
    f = at_desk(A, t, "calm_smile", hands={"n": (dx_ + 10, ty - 30 + tap), "f": (dx_ - 50, ty - 34 - tap)}, lean=.06)
    nod = bump(t, a + .5, .08, .25)
    o.append(desk_cat(t, dict(look=(-.2, .2 + .5 * nod), perk=1.0, smile=1.0, paw=.5 * ramp(t, a + .3, .3)), k=.5))
    o.append(f["svg"])
    o.append(fx.heart(CAT_DESK[0] - 30, CAT_DESK[1] - 300, t, a + .6, dur=1.2, k=.8))
    layout.prop("ноутбук и кот", (dx_ - 150, ty - 300, CAT_DESK[0] + 120, ty))
    uu = ease_io(ramp(t, a, b - a))
    return view("".join(o), 620 + 20 * uu, 1040, 1.02 + .05 * uu, 0, t=t)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
