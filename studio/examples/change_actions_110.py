"""Эталон 110, решение s09–s11 — КАЖДЫЙ ПЛАН РЕШЕНИЯ С ДЕЙСТВИЕМ. Плашка «ВОТ ЧТО Я ПОМЕНЯЛ» висит на всех этих планах
(label: t_in = W(начало «Вот что я поменял»), t_out = W(начало призыва)). Что смотреть: шторы едут (curt=cu) вместе со
сменой позы Димы; солнце заливает (sun), Дима садится и щурится; кот прыгает по дуге (sin) на подушку, пыль на
приземлении. В студии рука к шторе — pose.reach (см. reach_studio.py)."""
# Код дословно из готового рилса (не запускать отсюда: помощники сцены — в его ext_a и common).


def frame_s09(t):
    """«Шторы открыты с вечера»: вечер, Дима у окна раздвигает шторы."""
    a, b = T0("s09"), T1("s09")
    cu = ease_io(ramp(t, W(38) - .2, .6))
    o = bedroom(t, curt=cu, night=True)
    o.append(empty_bed(t))
    o.append(overlay(t, night=.6))
    f = stand(WIN[0] + 10, t, "calm82", "d82_shrug" if cu > .3 else "d82_hold", head_add=-.15)
    o.append(f["svg"])
    o.append(PR.sparkles(WIN[0], WIN[1] - 300, 1.4, bump(t, W(40), .05, .5), t, seed=61, n=4, r=200))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(38), 6)
    return view("".join(o), WIN[0] + dx, 980 + dy, 1.2 + .06 * u, 0, bg="#1d2448", t=t)


def frame_s10(t):
    """«и свет будит вместе со звонком»: утро, солнце заливает комнату через открытое окно, будильник звенит, Дима садится и щурится."""
    a, b = T0("s10"), T1("s10")
    sun = ease_io(ramp(t, W(42) - .2, .6))
    o = bedroom(t, sun=1.0)
    o.append(pillow_cat(t, look=(.6, -.6)))
    o.append(in_bed(t, sit=ease_out(ramp(t, W(46) - .4, .4)), expr="squint82" if sun > .5 else "awake73")["svg"])
    o.append(clock_on_stand(t, ring=1.0 if t > W(44) else 0.0))
    o.append(overlay(t, sun=.3 + .9 * sun))
    o.append(PR.sparkles(WIN[0], WIN[1] - 260, 2.0, bump(t, W(42), .05, .6), t, seed=71, n=6, r=260))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, W(46), 8)
    return bview(o, t, .05 + .05 * u, dx, dy, cy=1100)


def frame_s11(t):
    """«А кот садится на подушку»: Дима встал (на краю кадра), кот запрыгивает с пола на подушку и садится."""
    a, b = T0("s11"), T1("s11")
    tl = W(51)
    o = bedroom(t, sun=1.0)
    o.append(empty_bed(t))
    j = ease_io(ramp(t, W(48) - .2, tl - W(48) + .2))
    x = 760 + (PIL[0] + 10 - 760) * j
    y = BFL + (MAT - 6 - BFL) * j - 260 * math.sin(math.pi * j)
    o.append(cat(x, y, .5, t, dict(look=(-.8, -.2), legs=1.0 if 0 < j < 1 else 0.0, perk=1.0, smile=.8 * ramp(t, tl, .2),
                                  tail=14 * math.sin(t * 5))))
    if t > tl:
        o.append(PR.dust_puff(PIL[0] + 20, MAT, .7, ramp(t, tl, .4), seed=5))
    f = stand(780, t, "calm82", "d82_rest", flip=True)
    o.append(f["svg"])
    o.append(overlay(t, sun=.5))
    u = ease_io(ramp(t, a, b - a))
    dx, dy = shake(t, tl, 9)
    return bview(o, t, .03 * u, dx, dy, cx=580)
