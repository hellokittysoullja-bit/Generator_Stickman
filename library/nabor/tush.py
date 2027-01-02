"""Сплошная линия туши.

На картинках контур местами идёт бусинами: две тонкие тёмные кромки, а между ними светлые клетки. Прежняя правка контраста
зачернила только тёмное, и линия стала пунктиром. Здесь просветы внутри самой линии закрашиваются тушью того же тона. Место между
двумя разными линиями не трогается: просвет короткий, а закрытая линия не толще обычной.

python3 library/nabor/tush.py КУДА [имя…]     слои читает из SLOI или NABOR_ISH (их ставит zanovo.py), кладёт PNG в КУДА
tush.json: слой → {"r": полширины линии в точках слоя, "dl": самый длинный просвет, "krome": [[x0, y0, x1, y1]…] — где не трогать,
"chern": true — линия бурая от прежней правки: вернуть ей чёрный, как у остальных}
Где линия идёт пунктиром, видно на листе осмотра (osmotr.py --list); у котов не нужно: между прядями меха просветы настоящие.
"""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import kraya as K  # noqa: E402
import ogonek as O  # noqa: E402

with open(os.path.join(D, 'tush.json'), encoding='utf8') as h_:
    ZAP = json.load(h_)


def prosvety(a, r, dl, krome=(), tem=40):
    """светлые клетки внутри линий туши; и тон самой туши рядом: темнее tem — линия, светлее — уже мех"""
    al = a[..., 3] / 255
    f = a[..., :3] * al[..., None] + 255 * (1 - al[..., None])
    L = K.v_lab(f)[..., 0]
    T = np.clip(100 - L, 0, 100).astype(np.float32)
    C = cv2.morphologyEx(T, cv2.MORPH_CLOSE, K.KRUG(2 * r + 1))
    B = C > 42
    # полтолщины закрытой линии: между двумя разными линиями она больше
    t = cv2.distanceTransform(np.pad(B, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
    U = B & (C - cv2.morphologyEx(C, cv2.MORPH_OPEN, K.KRUG(2 * r + 9)) > 14)
    k, l_, st, _ = K.chasti(U & (C - T > 12), 4)
    mx = np.zeros(k, np.float32)
    np.maximum.at(mx, l_.ravel(), t.ravel())
    ok = (st[:, 4] >= 3) & (np.maximum(st[:, 2], st[:, 3]) <= dl) & (mx <= r + 1.6)
    ok[0] = False
    F = ok[l_]
    for x0, y0, x1, y1 in krome:
        F[y0:y1, x0:x1] = False
    F |= (cv2.dilate(F.astype(np.uint8), K.KRUG(7)) > 0) & U & (C - T > 4) & (t <= r + 1.6)
    return F, f, (L < tem) & (al > 0.9) & B


def splosh(a, r, dl, krome=(), chern=False):
    a = a.astype(np.float32)
    if chern:
        q = K.v_lab(a[..., :3])
        q[..., 1:] *= 1 - 0.8 * np.clip((30 - q[..., :1]) / 12, 0, 1)
        a[..., :3] = np.where(a[..., 3:] > 0, K.iz_lab(q), a[..., :3])
    F, f, ch = prosvety(a, r, dl, krome, 16 if chern else 40)
    w = cv2.GaussianBlur((cv2.dilate(F.astype(np.uint8), K.KRUG(3)) > 0).astype(np.float32), (0, 0), 0.8)
    T = K.ton(f, ch)
    o = a.copy()
    o[..., :3] = a[..., :3] * (1 - w[..., None]) + T * w[..., None]
    o[..., 3] = np.maximum(a[..., 3], 255 * w * (cv2.dilate((a[..., 3] > 127).astype(np.uint8), K.KRUG(5)) > 0))
    return o


def odin(q):
    n, V = q
    cv2.setNumThreads(1)
    z = ZAP[n]
    # линия у самого края слоя продолжается за ним
    b, T = 2 * z['r'] + 10, os.environ.get('SLOI')
    a0 = O.chitat(n, T)
    a = cv2.copyMakeBorder(a0, b, b, b, b, cv2.BORDER_REPLICATE)
    o = splosh(a, z['r'], z['dl'], [[x + b for x in p] for p in z.get('krome', [])], z.get('chern', False))[b:-b, b:-b]
    for x, t in K.semya(n, a0, o, T):
        Image.fromarray(np.clip(np.round(t), 0, 255).astype(np.uint8)).save(os.path.join(V, x + '.png'), compress_level=1)
    return n


def main():
    O.G.netronutye()
    V = sys.argv[1]
    os.makedirs(V, exist_ok=True)
    with ProcessPoolExecutor(4) as e:
        L = list(e.map(odin, [(n, V) for n in sys.argv[2:] or ZAP]))
    print('линии сплошные:', len(L))


if __name__ == '__main__':
    main()
