"""Поле комментария с цифрой.
Вынуто из сцен рилсов 123 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import comment
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


# ── из рилса 123 ──
def comment_field(x, y, digit, t, t_d, k=1.0):
    """Поле комментария с крупной жёлтой цифрой (печатная цифра выскакивает на t_d)."""
    box = f'<rect x="-420" y="-150" width="840" height="300" rx="40" fill="#ffffff" stroke="#111" stroke-width="7"/>' + f'<path d="M-240 146 l-40 90 l120 -90 z" fill="#ffffff" stroke="#111" stroke-width="7" stroke-linejoin="round"/>' + f'<rect x="-416" y="110" width="832" height="36" fill="#ffffff"/>' + plain('комментарий', -360, -90, 40, fill='#9aa0aa')
    o = tf(box, x, y, k, -1.5)
    o += word_print(t, t_d, x, y + 95 * k, 260 * k, digit)
    return o
