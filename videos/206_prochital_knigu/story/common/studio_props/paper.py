"""Бумаги: папки, самолётики.
Вынуто из сцен рилсов 117, 121, 131, 133 инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import paper
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401


# ── из рилса 117 ──
def case_folder(x, y, k, close, stamp_t=None, t=0.0):
    """Папка «ДЕЛО»: створка закрывается (close 0…1), штамп «ЗАКРЫТО»."""
    o = shape(lib.rect_pts(-260, -180, 260, 180), '#e3c79a', plain('ДЕЛО №1', 0, -60, 60, fill='#5a3a20', anchor='middle') + plain('«потом»', 0, 30, 56, fill='#5a3a20', anchor='middle'), w=5, seed=3280)
    sx = 1 - 2 * clamp(close)
    if close < 1:
        o += f'<g transform="translate(-260 0) scale({sx:.3f} 1) translate(260 0)">' + shape(lib.rect_pts(-260, -180, 260, 180), '#d9b98a', '', w=5, seed=3281) + '</g>'
    if stamp_t is not None and t > stamp_t:
        s = 1.0 + 1.4 * (1 - ease_out(clamp((t - stamp_t) / 0.25)))
        o += f'<g transform="rotate(-12) scale({s:.3f})"><rect x="-230" y="-60" width="460" height="120" rx="14" fill="none" stroke="#d8352a" stroke-width="12"/>' + text('ЗАКРЫТО', 0, 34, 84, fill='#d8352a', stroke='#d8352a', sw=0.01) + '</g>'
    return tf(o, x, y, k)

_r131_INK2 = '#1d2448'

# ── из рилса 131 ──
def folder(x, y, k, label='ОТЧЁТ', rot=0.0, web=0.0):
    o = shape([(-170, -120, 1), (-60, -120, 1), (-40, -150, 1), (60, -150, 1), (80, -120, 1), (170, -120, 1), (170, 120, 1), (-170, 120, 1)], '#f2c14e', '', w=5, seed=8400)
    o += text(label, 0, 22, 66, fill=_r131_INK2, stroke='#f2c14e', sw=0.01)
    o = tf(o, x, y, k, rot)
    if web > 0:
        o += PR.cobweb(x - 150 * k, y - 120 * k, 0.9 * k, seed=3)
    return o

# ── из рилса 121 ──
def plane(x, y, k, rot=0.0):
    o = '<path d="M-60 0 L60 -30 L-10 40 Z" fill="#ffffff" stroke="#111" stroke-width="5" stroke-linejoin="round"/>'
    o += '<path d="M-10 40 L0 6 L60 -30" fill="none" stroke="#111" stroke-width="4"/>'
    o += text('?', -2, -10, 46, fill='#2f8fe0', stroke='#ffffff', sw=2)
    return tf(o, x, y, k, rot)

# ── из рилса 133 ──
def paper_plane(x, y, k, rot=0.0):
    o = shape([(-90, 10, 1), (100, -40, 1), (-40, 60, 1)], '#ffffff', blob([(-40, 60), (100, -40), (-10, 30)], '#dbe4f2'), w=4, seed=9100)
    o += shape([(-40, 60, 1), (100, -40, 1), (-30, 90, 1)], '#eef2f8', '', w=3.6, seed=9101)
    return tf(o, x, y, k, rot)
