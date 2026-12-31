"""Общее для слоёв новой версии L05: рисовалка пробы L06, белая бумага, вырезка с белого, увеличение. Слои — в v2/sloi, увеличенные картинки — в /dev/shm."""

import json, os, subprocess, sys

V5 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R5 = os.path.abspath(os.path.join(V5, '..', '..', '..'))
L6 = os.path.join(R5, 'videos', 'L06_proba')
for p in (os.path.join(R5, 'scripts'), L6, os.path.join(L6, 'v3')):
    sys.path.insert(0, p)
os.environ.setdefault('UPSCALE_THREADS', '3')
import risovka  # noqa: E402

S5 = os.path.join(V5, 'sloi')
os.makedirs(S5, exist_ok=True)
risovka.S = S5
from ekran import *  # noqa: E402,F401,F403
from ekran import KR, Sloi, P, cv2, krug, kart, math, np, pr, shr, Image  # noqa: E402,F401
import narezka as nz  # noqa: E402

# фигура целиком за краем листа — не рисуем, а не падаем
_zal, _lin = Sloi.zaliv, Sloi.liniya


def _vne(s, P, z=0):
    b = s._box(P, z)
    return b[2] - b[0] < 1 or b[3] - b[1] < 1


Sloi.zaliv = lambda s, P, *a, **k: s if _vne(s, P) else _zal(s, P, *a, **k)
Sloi.liniya = lambda s, P, *a, **k: s if _vne(s, P) else _lin(s, P, *a, **k)

X5 = os.environ.get('L05_X2', '/dev/shm/l5n/x2')
FR = os.path.join(V5, '..', 'frames')
risovka.S = S5


def sv(a, n):
    im = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8))
    im.save(os.path.join(S5, n + '.png'), compress_level=6)
    print(n, im.size, flush=True)
    return im


def belo(a, tol=26):
    """бумага картинки → чисто белая: делим на плавную карту её же цвета"""
    import canvas as cv

    a = a.astype(np.float32)
    h, w = a.shape[:2]
    k = max(1, round(max(h, w) / 1536))
    m = cv2.resize(a, (w // k, h // k), interpolation=cv2.INTER_AREA)
    col, _ = cv.paper_color(m)
    mp = cv.paper_map(m, col)
    mp = cv2.resize(mp, (w, h), interpolation=cv2.INTER_LINEAR)
    return np.clip(a / mp * 255.0, 0, 255)


def x2(n):
    return np.asarray(Image.open(os.path.join(X5, n + '.png')).convert('RGB'))


def lib(q):
    """картинка владельца из библиотеки по куску имени"""
    return np.asarray(kart(q))


def vyrez(a, dyrki=(), shchel=9, minpl=9000, ten=True, belo_=True, box=None):
    """фигура с белого листа → RGBA, самый большой кусок (или все крупные)"""
    if belo_:
        a = belo(a).round().astype(np.uint8)
    if box:
        a = a[box[1] : box[3], box[0] : box[2]]
        dyrki = [(x - box[0], y - box[1]) for x, y in dyrki]
    o = nz.alfa(a, ten, dyrki, shchel)
    B, lab = nz.kuski(o, minpl)
    return o, B, lab


def kusok(o, B, lab, i, pole=0):
    x, y, w, h, k = B[i]
    q = o[y : y + h, x : x + w].copy()
    q[..., 3][lab[y : y + h, x : x + w] != k] = 0
    return q, (int(x), int(y), int(w), int(h))
