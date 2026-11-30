"""Позы по цели (студия): рука Димы или лапа кота тянется к точке — плечо, локоть и кисть считаются сами, с изгибом.
Против «руки палкой» (рилсы 121, 125: вытянутая прямая длиннее тела).

Дима (любой people.*, который принимает arms=…):
    f = pose.reach(lambda arms: people.dima82(x, hip, k, "calm82", "d82_rest", t=t, feet="stand", arms=arms),
                   n=(720, 980))                 # ближняя рука к точке мира; f=(…) — дальняя; flip=True, если фигура отражена
    f["reach"]["n"]  -> {"target": …, "asked": …, "clamped": bool, "ratio": доля длины руки}
Кот:
    st.update(pose.paw(x, y, k, target=(900, 1300)))            # правая (от зрителя) лапа; side="l" — левая
Цель дальше, чем дотянется рука (ext — доля полной длины, по умолчанию 0.86: локоть всегда согнут), — точка
подтягивается к плечу, clamped=True: подвиньте героя ближе, а не тяните руку.
"""
import math

UPPER, FORE = 265.0, 230.0     # people.py: плечо и предплечье в единицах рисунка (голова ≈ 300)
EXT = 0.86


def _shoulder(fig, side):
    """Плечо в мире по прямой руке вниз ('ang', 0, 0): локоть и запястье на одной прямой от плеча."""
    ex, ey = fig["elbow"][side]
    wx, wy = fig["wrist"][side]
    r = UPPER / FORE
    return ex - (wx - ex) * r, ey - (wy - ey) * r


def reach(draw, n=None, f=None, ext=EXT, flip=False, base=None, bend="down"):
    """draw(arms) -> fig людей (people.dima82, h4.stand, …). n / f — цели ближней и дальней руки (мир) или None.
    base — руки по умолчанию для той, что без цели. bend: "down" — локоть вниз (естественно), "up" — вверх."""
    targets = {k: v for k, v in (("n", n), ("f", f)) if v is not None}
    arms = dict(base or {"f": ("ang", 0.18, 0.18), "n": ("ang", -0.1, 0.25)})
    probe = dict(arms)
    for s in targets:
        probe[s] = ("ang", 0.0, 0.0)
    from . import layout as _L
    nw, ns = len(_L.REG["world"]), len(_L.REG["screen"])
    fig0 = draw(probe)
    del _L.REG["world"][nw:], _L.REG["screen"][ns:]        # пробная фигура не рисуется: её рамки — не в кадре
    sc = fig0.get("scale", .5)
    info = {}
    for s, tgt in targets.items():
        sx, sy = _shoulder(fig0, s)
        dx, dy = tgt[0] - sx, tgt[1] - sy
        d = math.hypot(dx, dy)
        lmax = (UPPER + FORE) * sc * ext
        lmin = abs(UPPER - FORE) * sc + 0.25 * FORE * sc
        cl = False
        if d > lmax:
            k = lmax / d
            tgt = (sx + dx * k, sy + dy * k)
            cl = True
        elif d < lmin and d > 1e-6:
            k = lmin / d
            tgt = (sx + dx * k, sy + dy * k)
        u0 = (tgt[0] - sx) / max(1e-6, math.hypot(tgt[0] - sx, tgt[1] - sy))
        if flip:
            u0 = -u0
        side = -1 if u0 >= 0 else 1          # ik2: perp = (u1, −u0)·side → локоть ниже линии плечо-цель
        if bend == "up":
            side = -side
        arms[s] = ("ik", tuple(tgt), side)
        info[s] = {"target": tuple(tgt), "asked": tuple(targets[s]), "clamped": cl, "ratio": round(min(d, lmax) / ((UPPER + FORE) * sc), 3)}
    fig = draw(arms)
    fig["reach"] = info
    return fig


# ─── кот ───
CX, CBOT = 836.0, 1306.0        # cat.py
PAW_MAX = 150.0                 # лапа от плеча до подушечки, единицы рисунка кота (норма: paw .9, paw_dx 70 → ≈120)


def paw(x, y, k, target, side="r", rot=0.0):
    """Поднять лапу кота к точке мира target. Возвращает dict для st: paw/paw_dx (правая) или paw_l/paw_l_dx (левая) и
    "_reach": {"clamped", "tip"}. Кот стоит в (x, y) низа, масштаб k (как cat.draw)."""
    sx = 1 if side == "r" else -1
    fx = CX + sx * 25
    tx = CX + (target[0] - x) / k
    ty = CBOT + (target[1] - y) / k
    shx, shy = fx, 1236.0
    dx, dy = tx - shx, ty - shy
    d = math.hypot(dx, dy)
    cl = False
    if d > PAW_MAX:
        tx, ty = shx + dx * PAW_MAX / d, shy + dy * PAW_MAX / d
        cl = True
    pw = min(1.0, max(.05, (1306 - ty) / 150.0))
    pdx = (tx - fx) / (1.6 * pw)
    pdx = max(-110.0, min(110.0, pdx * sx))
    tip = (fx + sx * pdx * pw * 1.6, 1306 - 150 * pw)
    wt = (x + (tip[0] - CX) * k, y + (tip[1] - CBOT) * k)
    if side == "r":
        return {"paw": pw, "paw_dx": pdx, "_reach": {"clamped": cl, "tip": wt}}
    return {"paw_l": pw, "paw_l_dx": pdx, "_reach": {"clamped": cl, "tip": wt}}


def paw_tip(x, y, k, st, side="r"):
    """Где подушечка поднятой лапы в мире (для предмета в лапе, касания)."""
    sx = 1 if side == "r" else -1
    pw = st.get("paw" if side == "r" else "paw_l", 0.0)
    pdx = st.get("paw_dx" if side == "r" else "paw_l_dx", 70.0) * sx
    fx = CX + sx * 25
    tip = (fx + pdx * pw * 1.6, 1306 - 150 * pw) if pw > .02 else (fx, 1306.0)
    return x + (tip[0] - CX) * k, y + (tip[1] - CBOT) * k
