"""Частые приёмы рилсов 101–136 одной строкой (студия; по желанию — своё рисовать можно и нужно).

    from engine import fx
    o.append(fx.spring_in(svg, x, y, t, W(5)))                 # появление с пружинкой (0 → перелёт 1,12 → 1)
    o.append(fx.type_text(t, W(5), "ПЯТЬ РАЗ", 540, 300, 90))  # печать по буквам (0,06 с на букву), жирный IDB
    o.append(fx.strike(t, W(7), 300, 520, 780, 520))           # зачёркивание красной линией от руки за 0,25 с
    o.append(fx.count_to(t, W(9), 5, 540, 400, 160, unit=" РАЗ"))  # число из текста фразы (правило 7/11: без бегущего счёта)
    o.append(fx.stamp(t, W(11), "ГОТОВО", 760, 420))           # штамп: падает с 1,6 и бьёт, рамка, наклон −8°
    dx, dy = fx.shake(t, W(3))                                 # тряска (сдвиг камеры), затухание 0,35 с
    o.append(fx.card_in(svg, t, W(4), 540, 700, side="right")) # влёт карточки сбоку с наклоном и дотягом

Время — моменты слов (W(i)) или t0 плана. Всё в мировых координатах сцены (камера двигает вместе с рисунком); надписи
регистрируются в layout как text (проверки TEXT_ON_FACE и числа на экране работают).
"""
import math

from lib import back_out, clamp, ease_out, line

def _text(s, x, y, size, fill="#fff", stroke="#111", sw=10.0, anchor="middle", op=1.0):
    """Жирная надпись h4.text (регистрирует рамку в layout); вне рилса (тесты) — простая."""
    try:
        from h4 import text
    except (ImportError, OSError):
        return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" fill="{fill}">{s}</text>'
    return text(s, x, y, size, fill=fill, stroke=stroke, sw=sw, anchor=anchor, op=op)


def _reg(s, x, y, size, k=1.0):
    """Рамка надписи, нарисованной внутри _tf (там h4.text видит только свои координаты): в мире сцены, для проверок."""
    try:
        import big_title
        from engine import layout
        w = big_title.text_w(str(s), size) * k
        layout.add("text", (x - w / 2, y - .74 * size * k, x + w / 2, y + .1 * size * k), str(s))
    except (ImportError, OSError, TypeError):
        pass


def _tf(svg, x, y, k=1.0, rot=0.0, op=1.0):
    o = f' opacity="{op:.3f}"' if op < 1 else ""
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({rot:.2f}) scale({k:.4f})"{o}>{svg}</g>'


def spring(t, t0, d=.32, over=2.4):
    """0 до t0, затем 0 → 1 с перелётом (back_out), d — длительность."""
    u = clamp((t - t0) / d)
    return 0.0 if t < t0 else (back_out(u, over) if u < 1 else 1.0)


def spring_in(svg, x, y, t, t0, d=.32, over=2.4):
    """svg в своих координатах (0, 0 — точка опоры) появляется в (x, y) с пружинкой."""
    s = spring(t, t0, d, over)
    return _tf(svg, x, y, s) if s > 1e-3 else ""


def type_text(t, t0, s, x, y, size, per=.06, fill="#FFD23F", stroke="#111", anchor="middle"):
    """Печать по буквам: видно столько букв, сколько успело напечататься (per с на букву)."""
    if t < t0:
        return ""
    n = min(len(s), int((t - t0) / per) + 1)
    return _text(s[:n], x, y, size, fill=fill, stroke=stroke, sw=size * .11, anchor=anchor)


def strike(t, t0, x0, y0, x1, y1, d=.25, w=12.0, col="#e2453a", seed=1):
    """Зачёркивание от руки: линия растёт от (x0, y0) к (x1, y1) за d с."""
    u = ease_out(clamp((t - t0) / d))
    if u <= 0:
        return ""
    xe, ye = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    mid = ((x0 + xe) / 2, (y0 + ye) / 2 - 6)
    return line([(x0, y0), mid, (xe, ye)], w, col, seed=seed)


def count_to(t, t0, n, x, y, size, unit="", fill="#FFD23F"):
    """Конечное число из текста фразы: выскакивает сразу целым (правило 7/11 STUDIO: бегущих счётчиков нет)."""
    s = spring(t, t0, .24)
    if s > .3:
        _reg(f"{n}{unit}", x, y, size, s)
    return _tf(_text(f"{n}{unit}", 0, 0, size, fill=fill, sw=size * .11), x, y, s) if s > 1e-3 else ""


def stamp(t, t0, word, x, y, size=90, col="#d23a2f", rot=-8.0):
    """Штамп: падает с масштаба 1,6 за 0,12 с, удар (лёгкий отскок), рамка вокруг слова цветом штампа."""
    if t < t0:
        return ""
    u = clamp((t - t0) / .12)
    k = 1.6 - .6 * u * u if u < 1 else 1.0 + .06 * math.exp(-(t - t0 - .12) / .06) * math.cos(40 * (t - t0 - .12))
    _reg(word, x, y + size * .1, size, k)
    w = size * .62 * len(word) + size * .7
    box = (f'<rect x="{-w / 2:.1f}" y="{-size * .9:.1f}" width="{w:.1f}" height="{size * 1.3:.1f}" rx="{size * .15:.1f}" '
           f'fill="none" stroke="{col}" stroke-width="{size * .1:.1f}"/>')
    return _tf(box + _text(word, 0, size * .1, size, fill=col, stroke=col, sw=.01), x, y, k, rot, min(1.0, .4 + 3 * u))


def shake(t, t0, amp=10.0, dur=.35, f=11.0):
    """(dx, dy) тряски с затуханием — добавить к центру камеры view()."""
    if t0 is None or t < t0 or t > t0 + dur * 3:
        return 0.0, 0.0
    u = t - t0
    e = math.exp(-u / dur * 2.5)
    return amp * e * math.sin(2 * math.pi * f * u), amp * .6 * e * math.cos(2 * math.pi * f * .8 * u)


def card_in(svg, t, t0, x, y, side="right", d=.35, dist=900.0, rot=12.0):
    """Карточка влетает сбоку (side right/left/top) с наклоном rot°, тормозит и выравнивается с дотягом."""
    if t < t0:
        return ""
    u = clamp((t - t0) / d)
    e = back_out(u, 1.6) if u < 1 else 1.0
    sx = {"right": 1, "left": -1}.get(side, 0)
    sy = -1 if side == "top" else 0
    return _tf(svg, x + sx * dist * (1 - e), y + sy * dist * (1 - e), 1.0, sx * rot * (1 - e) or rot * (1 - e))


# ─── акцентные предметы-эмоции: на смысловое слово эмоции, одной строкой (появляются пружинкой на t0, живут dur с) ───
def _accent(svg_fn, x, y, t, t0, dur, k):
    if t < t0 or (dur and t > t0 + dur + .25):
        return ""
    s = spring(t, t0, .28) * (1.0 - clamp((t - t0 - dur) / .25) if dur else 1.0)
    return _tf(svg_fn(), x, y, k * s) if s > 1e-3 else ""


def idea(x, y, t, t0, dur=1.4, k=1.0):
    """Лампочка-идея над головой («я поменял», «понял», «придумал»): загорается и светит лучами."""
    import props as PR
    return _accent(lambda: PR.idea_bulb(0, 0, 1.0, on=clamp((t - t0) / .2), t=t), x, y, t, t0, dur, k)


def zzz(x, y, t, t0, dur=0.0, k=1.0):
    """Сон: три Z поднимаются над головой («спал», «разбитым», «клюю носом»)."""
    import props as PR
    return _accent(lambda: PR.zzz(0, 0, 1.0, t=t), x, y, t, t0, dur, k)


def sweat(x, y, t, t0, dur=1.2, k=1.0):
    """Капля пота у виска («опоздал», «паника», «страшно»): скатывается вниз."""
    import props as PR
    return _accent(lambda: PR.sweat(0, 18 * clamp((t - t0) / max(dur, .5)), 1.4), x, y, t, t0, dur, k)


def sparks(x, y, t, t0, dur=0.8, k=1.0, seed=0):
    """Искры удачи вокруг точки («получилось», «вовремя», итог)."""
    import props as PR
    return _accent(lambda: PR.sparkles(0, 0, 1.6, 1.0, t, seed=seed, n=6, r=140), x, y, t, t0, dur, k)


def heart(x, y, t, t0, dur=1.2, k=1.0):
    """Сердечко («люблю», «нравится», кот рад): толчок на слове."""
    import props as PR
    return _accent(lambda: PR.heart(0, 0, 1.0, beat=max(0.0, 1 - (t - t0) / .4)), x, y, t, t0, dur, k)


def exclaim(x, y, t, t0, dur=1.0, k=1.0, col="#e2453a"):
    """«!» — испуг, внезапность («опять!», «звонок!»)."""
    return _accent(lambda: _text("!", 0, 40, 170, fill=col), x, y, t, t0, dur, k)


def question(x, y, t, t0, dur=1.2, k=1.0):
    """«?» — недоумение («почему?», «как?»): дорисовывается."""
    import props as PR
    return _accent(lambda: PR.question_mark(0, 0, 1.2, u=clamp((t - t0) / .4)), x, y, t, t0, dur, k)


def steam(x, y, t, t0=0.0, dur=0.0, k=1.0):
    """Пар над кружкой или чайником: завитки поднимаются и колышутся."""
    import props as PR
    return _accent(lambda: PR.smoke_curls(0, 0, .6, 1.0, t, col="#e8ecf2"), x, y, t, t0, dur, k)
