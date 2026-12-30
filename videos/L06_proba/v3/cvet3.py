"""Цвета кота — как на картинках владельца (замер по 12 картинкам): полоски ярче и рыжее, подушечки розовые, тушь чёрная."""

import os, sys
import numpy as np, cv2
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(D, 'sloi')
os.makedirs(S, exist_ok=True)
POZY = 'kot_spina kot_skuka kot_kosit kot_tel1 kot_tel2 kot_led dvoe_kot kot_dumaet kot_plechi shk_kot kot_otdyh kot_shkaf golova_kota lapa_kota hvost_shk hvost_dl glazami_telefona kot_lico lapa_bol'.split()
# подушечки лап: рамки в точках слоя (остальное тёплое — уши и полоски)
LAPY = {
    'kot_skuka': [(300, 700, 600, 914), (800, 700, 1100, 914)],
    'kot_kosit': [(280, 880, 620, 1116), (820, 880, 1130, 1116)],
    'kot_tel1': [(300, 900, 1000, 1316)],
    'kot_tel2': [(300, 950, 1000, 1373)],
    'kot_led': [(1060, 930, 1360, 1040)],
    'dvoe_kot': [(300, 1150, 1100, 1540)],
    'kot_dumaet': [(200, 1120, 1000, 1447)],
    'kot_plechi': [(0, 640, 200, 860), (860, 640, 1060, 860), (200, 1080, 900, 1297)],
    'shk_kot': [(0, 1100, 500, 1509), (1050, 1100, 1500, 1509)],
    'kot_otdyh': [(200, 900, 900, 1300)],
    'kot_shkaf': [(400, 1080, 560, 1230), (860, 1080, 1000, 1230)],
    'lapa_bol': [(0, 0, 1150, 1082)],
    'glazami_telefona': [(500, 1100, 2600, 1882)],
}


def put(n):
    for d in ('v2/sloi', 'sloi'):
        p = os.path.join(D, '..', d, n + '.png')
        if os.path.exists(p):
            return p


def kot_cvet(a, lapy=(), lico=None):
    """a — RGBA uint8; возвращает RGBA и карту: 1 полоски, 2 подушечки"""
    A = a[..., 3]
    L = cv2.cvtColor(a[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    l, C, H = (
        L[..., 0],
        np.hypot(L[..., 1], L[..., 2]),
        np.degrees(np.arctan2(L[..., 2], L[..., 1])),
    )
    m = ((C > 24) & (l > 38) & (H > 18) & (H < 76) & (A > 120)).astype(np.uint8)
    k, lb, s, _ = cv2.connectedComponentsWithStats(m, 8)
    vid = np.zeros(k, np.uint8)
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    for i in range(1, k):
        x, y, w, h, ar = s[i]
        if ar < 90:
            continue
        cx, cy = x + w / 2, y + h / 2
        if any(q[0] <= cx <= q[2] and q[1] <= cy <= q[3] for q in lapy):
            vid[i] = 2
            continue
        c = lb[y : y + h, x : x + w] == i
        tol = dt[y : y + h, x : x + w][c].max()
        r = cv2.minAreaRect(np.argwhere(c)[:, ::-1].astype(np.float32))[1]
        el = max(r) / max(1, min(r))
        med = np.median(H[y : y + h, x : x + w][c])
        cm = np.median(C[y : y + h, x : x + w][c])
        if el > 1.9 and tol < max(9, 0.02 * max(a.shape)) and med > 47 and cm > 30:
            vid[i] = 1
    v = vid[lb]
    mk = lambda i: cv2.GaussianBlur(
        cv2.dilate((v == i).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(
            np.float32
        ),
        (0, 0),
        1.6,
    )
    te = np.clip((C - 10) / 12, 0, 1) * ((H > 8) & (H < 88))
    p1, p2 = mk(1) * te, mk(2) * te
    C2, H2, L2 = C.copy(), H.copy(), l.copy()
    C2 = C2 * (1 + 0.5 * p1) * (1 - 0.20 * p2)
    C2 = np.minimum(C2, 92)
    H2 = H2 + p1 * 3
    if (v == 2).any():
        H2 = H2 - p2 * (np.median(H[v == 2]) - 34)
        L2 = L2 + p2 * (72 - np.median(l[v == 2])) * 0.85
    gl = np.clip((C - 28) / 14, 0, 1) * ((H > 88) & (H < 130))
    L2 = L2 - 4.5 * gl
    H2 = H2 + 1.5 * gl
    t = np.clip(1 - l / 24, 0, 1)
    L2 = np.maximum(0, L2 - 4 * t)
    o = np.dstack(
        [L2, C2 * np.cos(np.radians(H2)), C2 * np.sin(np.radians(H2))]
    ).astype(np.float32)
    o = np.clip(cv2.cvtColor(o, cv2.COLOR_LAB2RGB) * 255, 0, 255)
    # белая кайма: светлые точки у прозрачного края темнеют до соседней туши
    if (A < 128).mean() > 0.02:
        kr = (cv2.erode((A > 200).astype(np.uint8), np.ones((7, 7), np.uint8)) == 0) & (
            A > 0
        )
        sv = kr & (L2 > 62) & (C2 < 16)
        bl = cv2.erode(o.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
        o = np.where(sv[..., None], bl, o)
    return np.dstack([o.round().astype(np.uint8), A]), v


if __name__ == '__main__':
    N = [n for n in (sys.argv[1:] or POZY)]
    L = []
    for n in N:
        for q in (n, 'zv_' + n):
            p = put(q)
            if not p:
                continue
            a = np.array(Image.open(p).convert('RGBA'))
            o, v = kot_cvet(a, LAPY.get(n, ()))
            Image.fromarray(o).save(os.path.join(S, q + '.png'), compress_level=3)
            if q == n:
                print(n, a.shape[:2], 'полоски', int((v == 1).sum()), 'подушечки', int((v == 2).sum()), flush=True)
