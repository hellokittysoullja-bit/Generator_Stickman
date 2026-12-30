"""Пометки карандашом для третьей пробы: «когда какой пиксель написан» (R — номер кадра, A — нажим)."""

import json, os, sys

sys.path.insert(0, '/home/user/Generator_Stickman/scripts')
import numpy as np
import writeon as w
from PIL import Image

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sloi')
P = {'ch6': ('6 часов', 150), 'ch37': ('37 минут', 150)}
inf = {}
for k, (txt, sz) in P.items():
    W, H = 1500, 460
    L = w.layout(txt, sz, W, H, W / 2, H / 2, seed=4, max_w=W * 0.95)
    ev, T = w.plan(L, 30)
    ink = w.Ink(L, ev, H, W)
    n = int(T * 30) + 4
    tm = np.full((H, W), 255, np.uint8)
    for f in range(n):
        ink.advance(f / 30)
        a = ink.alpha()
        tm[(tm == 255) & (a > 0.12)] = f
    for _ in range(3):
        ink.advance(T + 1)
    a = ink.alpha()
    ys, xs = np.nonzero(a > 0.02)
    y0, y1, x0, x1 = (
        max(0, ys.min() - 4),
        ys.max() + 5,
        max(0, xs.min() - 4),
        xs.max() + 5,
    )
    o = np.dstack([np.minimum(tm, n), (a * 255).astype(np.uint8)])[y0:y1, x0:x1]
    Image.fromarray(o, 'LA').save(os.path.join(S, 'pom_%s.png' % k))
    inf[k] = {'w': int(x1 - x0), 'h': int(y1 - y0), 'n': n, 'sec': round(T, 2)}
    print(k, inf[k])
json.dump(inf, open(os.path.join(S, 'pometki.json'), 'w'))
