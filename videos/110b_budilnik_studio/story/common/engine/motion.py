"""Вторичная анимация для любого предмета или фигуры (студия): дыхание, замах перед ударом, пружинка после удара,
покачивание, тень на полу. Всё — чистые функции времени t (секунды ролика), ничего не хранят.

    o.append(motion.shadow(x, RFL, 180, lift=h))                             # тень под предметом (мельче, если он поднят)
    o.append(motion.secondary(svg_mug, x, y, t, breath=.02, sway=2, hit=W(5)))   # дыхание + покачивание + удар на слове
    k = 1 + motion.spring(t, W(5))            # пружинка масштаба после события (0 до события, затухает)
    a = motion.windup(t, W(5), back=-12, fwd=20)   # угол: замах назад перед словом, удар вперёд на слове, возврат
"""
import math


def breathe(t, amp=.015, period=3.2, phase=0.0):
    """Множитель масштаба по вертикали: 1 ± amp, период period с."""
    return 1 + amp * math.sin(2 * math.pi * t / period + phase)


def sway(t, deg=2.0, period=2.6, phase=0.0):
    return deg * math.sin(2 * math.pi * t / period + phase)


def spring(t, t0, amp=.18, freq=3.0, damp=6.0):
    """Затухающая пружинка после события t0: 0 до него, амплитуда amp, частота freq Гц."""
    if t0 is None or t < t0:
        return 0.0
    u = t - t0
    return amp * math.exp(-damp * u) * math.sin(2 * math.pi * freq * u + math.pi / 2) * min(1.0, u / .04)


def windup(t, t_hit, back=-10.0, fwd=18.0, pre=.22, post=.35):
    """Замах: за pre с до t_hit отклонение плавно уходит в back, на t_hit — рывком в fwd, дальше затухает к 0."""
    if t_hit is None:
        return 0.0
    if t < t_hit - pre:
        return 0.0
    if t < t_hit:
        u = (t - (t_hit - pre)) / pre
        return back * (1 - math.cos(math.pi * u)) / 2
    u = t - t_hit
    if u < .06:
        return back + (fwd - back) * (u / .06)
    return fwd * math.exp(-(u - .06) / post * 3) * math.cos(2 * math.pi * 2.2 * (u - .06))


def bob(t, amp=8.0, period=.5, phase=0.0):
    """Подпрыгивание (y вверх отрицательный): 0…−amp по модулю синуса."""
    return -amp * abs(math.sin(math.pi * t / period + phase))


def shadow(x, y, w, lift=0.0, op=.22, col="#2a1c18"):
    """Мягкая тень-эллипс на полу (y — линия пола): чем выше предмет (lift, px мира), тем тень мельче и бледнее."""
    k = 1.0 / (1.0 + max(0.0, lift) / 400.0)
    rx, ry = w / 2 * k, w * .09 * k
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" opacity="{op * k:.3f}"/>'


def secondary(svg, x, y, t, breath=0.0, sway_deg=0.0, hit=None, pop=.0, period=3.0, phase=0.0, sway=None):
    """Обернуть SVG предмета, нарисованного вокруг опорной точки (x, y) (низ предмета): дыхание (масштаб по y от низа),
    покачивание вокруг низа, пружинка масштаба после события hit (pop — её сила)."""
    if sway is not None:
        sway_deg = sway
    sy = breathe(t, breath, period, phase) if breath else 1.0
    r = globals()["sway"](t, sway_deg, period * .8, phase) if sway_deg else 0.0
    k = 1.0 + (spring(t, hit, pop) if hit is not None and pop else 0.0)
    return (f'<g transform="translate({x:.2f} {y:.2f}) rotate({r:.2f}) scale({k:.4f} {k * sy:.4f}) translate({-x:.2f} {-y:.2f})">'
            f'{svg}</g>')
