"""Эталон 110, итог s16–s17 «в восемь я уже пил кофе, а не бежал на остановку» — ИТОГ С ДЕТАЛЬЮ ИЗ ЖИЗНИ.
Что смотреть: кружка в руке через f["hold"] (точка ладони, её даёт любая поза *_mug / d82_hold); часы 8:00 вспыхивают на
слове; пар и искры — движение помимо камеры; за окном уходит автобус (контраст «а не бежал»); кот на подоконнике.
Надпись итога «8:00 И КОФЕ» — label2 в plan.py, сама сцена её не рисует."""
# Код дословно из готового рилса (не запускать отсюда: помощники сцены — в его ext_a и common).


def frame_s16(t):
    """«Сегодня в восемь я уже пил кофе»: кухня, часы на 8:00, Дима за столом с кружкой кофе, пар; кот на подоконнике."""
    a, b = T0("s16"), T1("s16")
    o = kitchen(t)
    o.append(street_window(t, 760, 900, 460, 460, run=False))
    ah, am = PR.clock_hm(8, 0)
    o.append(PR.clock(230, 900, 90 * (1 + .1 * bump(t, W(73), .05, .3)), ah, am, seed=3))
    ty = KFL - 330
    k = .62
    hip = ty + 20
    f = people.dima82(330, hip, k, "proud82", "d82_mug", t=t, feet=people.sit_kw(330, hip, k)["feet"], head_add=-.04)
    o.append(PR.stool(330, hip + 40, .62, seed=1))
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.3, col="red", coffee=True, steam=1.0, t=t))
    o.append(PR.desk(560, ty, w=520, depth=90, leg_h=320, seed=9))
    o.append(PR.coffee_pot(700, ty - 40, .8) if hasattr(PR, "coffee_pot") else "")
    o.append(cat(900, 900, .5, t, dict(look=(-.8, .2), smile=.8, tail=10 * math.sin(t * 3))))
    o.append(PR.sparkles(230, 900, 1.4, bump(t, W(73), .05, .5), t, seed=95, n=5, r=160))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(73), 8)
    return view("".join(o), 500 + dx, 1100 + dy, 1.35 + .06 * u, 0, t=t)


def frame_s17(t):
    """«а не бежал на остановку»: Дима с кружкой у окна; за окном люди бегут к автобусу, автобус уезжает; Дима улыбается."""
    a, b = T0("s17"), T1("s17")
    o = kitchen(t)
    bu = ease_io(ramp(t, W(80) - .3, 1.2))
    o.append(street_window(t, 620, 1060, 700, 640, bus_u=bu))
    k = .82
    hip = KFL - (people.LEG_LEN - 12) * k - 6
    f = people.dima82(260, hip, k, "proud82", "d82_mug", t=t, feet="stand", head_add=-.05)
    o.append(f["svg"])
    mx, my = f["hold"]
    o.append(PR.mug(mx + 10, my + 30, 1.4, col="red", coffee=True, steam=1.0, t=t))
    o.append(cat(900, 1110, .5, t, dict(look=(-.3, -.2), smile=1.0, tail=12 * math.sin(t * 3))))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(80), 7)
    return view("".join(o), 540 + dx, 1000 + dy, 1.15 + .06 * u, 0, t=t)
