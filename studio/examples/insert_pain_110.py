"""Эталон 110, план s03 «переставлял его пять раз» — ВСТАВНОЙ КРУПНЫЙ ПЛАН ПРЕДМЕТА БОЛИ.
Что смотреть: фон-заливка (не комната) — один предмет на весь кадр; рука входит из-за края и ЖМЁТ кнопку на каждом
нажатии (presses — моменты из времени слов); счётчик ×n сбоку от будильника, не на циферблате (TEXT_ON_PROP);
пружинка счётчика bump(); тряска на ударном слове. AL — alarm.py кита (import alarm as AL)."""
# Код дословно из готового рилса (не запускать отсюда: помощники сцены — в его ext_a и common).


def press_hand(bx, by, u):
    """Рука снизу справа жмёт кнопку (u 0 — у края, 1 — палец на кнопке)."""
    sx, sy = 1260, 1800
    tx, ty = sx + (bx - sx) * u, sy + (by - sy) * u
    o = shape(lib.band([(sx + 200, sy + 400), (tx + 30, ty + 50)], 170, 120), "#d9a441", "", w=5, seed=5101)
    o += shape(lib.band([(tx + 120, ty + 200), (tx + 10, ty + 10)], 110, 70), "#ecc4a2", "", w=5, seed=5102)
    o += shape(ellipse_pts(tx, ty, 44, 52, 14), "#f7ddd0", "", w=4, seed=5103)
    return o


def frame_s03(t):
    """«А раньше переставлял его пять раз»: будильник крупно на тумбе у подушки, рука пять раз жмёт кнопку, счётчик ×1…×5, время ползёт."""
    a, b = T0("s03"), T1("s03")
    presses = [a + .15 + (W(11) - a - .2) * q / 4 for q in range(5)]
    n = sum(1 for q in presses if t >= q)
    pr = max((bump(t, q, .05, .12) for q in presses), default=0.0)
    o = [rect(-1400, -1400, 2600, 2900, "#3b3552")]
    o.append(PR.glow(540, 900, 700, .3, "#8fb7ff"))
    o.append(PR.pillow(220, 1500, 3.2, seed=1))
    o.append(shape(lib.rrect(380, 1260, 1000, 1900, 16), "#a8774a", "", w=5, seed=620))
    o.append(AL.alarm(640, 1030, 420, hh=7, mm=5 * n, ring=0.0 if pr > .2 else .6, t=t, press=pr, uid="al3"))
    bx, by = 640, 1030 - 230
    near = .85 + .15 * pr
    o.append(press_hand(bx + 20, by - 10, near if t > a + .05 else ramp(t, a - .1, .15)))
    if n:
        o.append(text(f"×{n}", 860, 520, 220 * (1 + .25 * bump(t, presses[n - 1], .04, .2)), fill="#e2453a", stroke="#111", sw=14))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(10), 10)
    return view("".join(o), 560 + dx, 1000 + dy, 1.0 + .06 * u, 0, bg="#3b3552", t=t)
