"""Кот-ведущий набора: наша кукла, та же, что всегда обращалась к зрителю. Рисунок один в один — картинка владельца
library/cat/originals/2026-10-25_neutral_2fe4c340.png — разобран на жёсткую голову и тело: в покое слои совпадают с эталоном,
голова наклоняется на шее, хвост, уши, глаза и огонёк живут.

python3 library/nabor/kukla.py ПАПКА     слои kot_ved*, ogon_ved* в PNG; дальше library/nabor/upakovat.py"""

import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, os.path.join(R, 'scripts'))
TUSH = np.array([3, 3, 4], np.float32)
# линия подбородка в точках рисунка ×2: выше — голова, ниже — тело. Идёт сразу под штрихами туши
POD = [(-50, 1470), (440, 1450), (505, 1402), (538, 1378), (556, 1360), (566, 1360), (577, 1369), (592, 1379), (607, 1386),
       (622, 1388), (636, 1385), (648, 1394), (664, 1409), (690, 1428), (716, 1437), (742, 1437), (757, 1428), (775, 1438),
       (800, 1449), (830, 1458), (857, 1459), (874, 1451), (892, 1455), (925, 1454), (948, 1446), (965, 1453), (985, 1471),
       (1010, 1487), (1040, 1490), (1065, 1488), (1096, 1484), (1112, 1471), (1142, 1469), (1200, 1466), (1260, 1460),
       (1300, 1455), (1340, 1453), (1364, 1456), (1402, 1444), (1414, 1436), (1440, 1437), (1476, 1430), (1508, 1415),
       (1531, 1400), (1538, 1408), (1552, 1413), (1578, 1407), (1598, 1390), (1606, 1372), (1618, 1356), (1628, 1347),
       (1634, 1362), (1650, 1370), (1720, 1380), (1850, 1400), (2008, 1410)]  # fmt: skip
GR_ = 2008  # правее этой черты — хвост: усы заходят на него и дорисованы на голове отдельно
SHEYA = (1095, 1452)
# огонёк: что выше этой линии — пламя, а не кончик хвоста
OG = [(1985, 480), (1985, 900), (2050, 908), (2084, 932), (2110, 944), (2130, 946.5), (2150, 945.5), (2165, 943.5),
      (2178, 944.5), (2187, 949), (2201, 940), (2216, 924), (2228, 908), (2240, 897), (2262, 888), (2300, 880),
      (2340, 860), (2340, 480)]  # fmt: skip
GLAZA = [(755.5, 892.5, 194, 194, 0), (1418.5, 894.5, 197, 193, 0)]


def x2(a):
    """вдвое крупнее той же нейросетью, что и картинки роликов; под прозрачным — тушь, чтобы край не посветлел"""
    import upscale as U

    al = a[..., 3:].astype(np.float32) / 255
    rgb = np.where(al > 0.02, a[..., :3].astype(np.float32), TUSH)

    def f(x):
        b = cv2.resize(x, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        s = U.session()
        return np.clip(U._waifu2x(x, s, b), 0, 255) if s else np.clip(b, 0, 255)

    return np.dstack([f(rgb.round().astype(np.uint8)), f(np.repeat(a[..., 3:], 3, 2)).mean(2)]).round().astype(np.uint8)


def krasota(p):
    k = os.path.join('/dev/shm/w/ku', os.path.basename(p)[:-4] + '_x2.png')
    if os.path.exists(k):
        return np.array(Image.open(k).convert('RGBA'))
    a = x2(np.array(Image.open(p).convert('RGBA')))
    if os.path.isdir(os.path.dirname(k)):
        Image.fromarray(a).save(k)
    return a


def poligon(h, w, P, s=4):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(P, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def gladko(P, n=14):
    """плавная кривая через точки"""
    P = [np.array(p, np.float64) for p in P]
    P = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]
    o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1 : i + 3]
        for j in range(n):
            t = j / n
            o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(o + [P[-2]])


def shtrih(a, P, w, seed=1, cv=TUSH, kray=1.0):
    """живой штрих тушью по плавной кривой: w — толщина по ходу [[доля, px], …]; ложится и на прозрачное"""
    Q = gladko(P)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
    t = L / L[-1]
    r = np.random.default_rng(seed)
    X = np.arange(0, L[-1] + 30, 15)
    n = np.interp(L, X, np.convolve(r.standard_normal(len(X) + 2), [0.25, 0.5, 0.25], 'valid'))
    W = np.interp(t, *np.array(w, np.float64).T) * (1 + 0.16 * n)
    d = np.gradient(Q, axis=0)
    d /= np.hypot(*d.T)[:, None] + 1e-9
    N = np.stack([-d[:, 1], d[:, 0]], 1)
    poly = np.concatenate([Q + N * W[:, None] / 2, (Q - N * W[:, None] / 2)[::-1]])
    m = cv2.GaussianBlur(poligon(*a.shape[:2], poly), (0, 0), kray * 0.6) * 0.98
    A = a[..., 3] / 255
    o = m + A * (1 - m)
    q = o > 1e-4
    a[q, :3] = ((cv * m[..., None] + a[..., :3] * (A * (1 - m))[..., None])[q]) / o[q][..., None]
    a[..., 3] = o * 255
    return a


def meh(a, M, ot, sg=40, seed=4, sila=1.0, zerno=None):
    """закрыть место мехом без шва: зерно — с чистого куска ot (или готовое zerno одним куском), общий тон — плавно от соседей"""
    x0, y0, x1, y1 = ot
    k = a[y0:y1, x0:x1, :3].copy()
    k -= cv2.GaussianBlur(k, (0, 0), 24, borderType=cv2.BORDER_REFLECT)
    r = np.random.default_rng(seed)
    H, W = a.shape[:2]
    ys, xs = np.nonzero(M > 0.01)
    by, bx, ey, ex = max(0, ys.min() - 3 * sg), max(0, xs.min() - 3 * sg), min(H, ys.max() + 3 * sg), min(W, xs.max() + 3 * sg)
    f, m = a[by:ey, bx:ex, :3].copy(), M[by:ey, bx:ex]
    h, w = m.shape
    p = min(k.shape[0], k.shape[1], 96)
    ok = np.hanning(p + 2)[1:-1, None] * np.hanning(p + 2)[None, 1:-1] + 1e-3
    T, N = np.zeros((h + p, w + p, 3), np.float32), np.zeros((h + p, w + p, 1), np.float32)
    for i in range(0, h, p // 2):
        for j in range(0, w, p // 2):
            yy, xx = r.integers(0, k.shape[0] - p + 1), r.integers(0, k.shape[1] - p + 1)
            q = k[yy : yy + p, xx : xx + p]
            T[i : i + p, j : j + p] += (q[:, ::-1] if r.random() < 0.5 else q) * ok[..., None]
            N[i : i + p, j : j + p] += ok[..., None] ** 2
    T = (T / np.sqrt(np.maximum(N, 1e-3)))[:h, :w] * sila
    if zerno is not None:
        zz = zerno[: ys.max() + 2 - ys.min(), : xs.max() + 2 - xs.min()]
        T = np.zeros((h, w, 3), np.float32)
        v, u = ys.min() - by, xs.min() - bx
        T[v : v + zz.shape[0], u : u + zz.shape[1]] = (zz * sila * k.std() / zz.std())[: h - v, : w - u]
    lum = f.mean(2)
    wt = ((m < 0.02) & (a[by:ey, bx:ex, 3] > 250) & (lum > 36) & (lum < 118) & ((f.max(2) - f.min(2)) < 42)).astype(np.float32)
    niz = None
    for g in (sg * 7, sg * 3, sg):
        u = max(1, int(g // 12))
        fs, ws = (cv2.resize(v, (w // u, h // u), interpolation=cv2.INTER_AREA) for v in (f * wt[..., None], wt))
        nz = cv2.GaussianBlur(ws, (0, 0), g / u) + 1e-6
        z = cv2.resize(cv2.GaussianBlur(fs, (0, 0), g / u) / nz[..., None], (w, h), interpolation=cv2.INTER_CUBIC)
        q = np.clip(cv2.resize(nz, (w, h), interpolation=cv2.INTER_LINEAR) * 9 - 0.35, 0, 1)[..., None]
        niz = z if niz is None else niz * (1 - q) + z * q
    a[by:ey, bx:ex, :3] = f * (1 - m[..., None]) + np.clip(niz + T, 0, 255) * m[..., None]
    a[by:ey, bx:ex, 3] = np.maximum(a[by:ey, bx:ex, 3], m * 255)
    return a


def podborodok(h, w):
    """прозрачность головы: выше линии 1, под ней гаснет — на штрихах туши коротко, в середине мягко"""
    G = gladko(POD, 6)
    P = [(-60, -60), *G, (GR_, -60)]
    M = poligon(h, w, P) > 0.5
    d = cv2.distanceTransform((~M).astype(np.uint8), cv2.DIST_L2, 5)
    X = np.arange(w, dtype=np.float32)
    f = np.interp(X, [560, 860, 930, 1000, 1120, 1180, 1290, 1400, 1640], [3.5, 5, 12, 9, 10, 20, 14, 4, 3])[None]
    k = np.clip(1 - d / f, 0, 1)
    return k * k * (3 - 2 * k), M


# усы, что лежат поверх хвоста: пиксели в просвете — голове (многоугольник), кончик на самом хвосте — своим штрихом
USY = [dict(pr=[(1985, 1010), (2030, 1018), (2058, 1024), (2058, 1044), (2030, 1044), (1985, 1042)],
            ub=[(1985, 1008), (2040, 1016), (2082, 1025), (2076, 1031), (2070, 1036), (2064, 1042), (2040, 1046), (1985, 1046)],
            konec=[(2046, 1032.5), (2058, 1034.5), (2070, 1036), (2080, 1037.5), (2095, 1040.5), (2110, 1044), (2123, 1047.5)],
            w=[[0, 5.5], [0.12, 6.6], [0.35, 6.2], [0.6, 5.2], [0.8, 4], [1, 1]], ter=[(2088, 1039), (2105, 1043), (2126, 1049)]),
       dict(pr=[(1985, 1136), (2000, 1147), (2012, 1154), (2012, 1173), (2000, 1171), (1985, 1167)],
            ub=[(1985, 1136), (2008, 1152), (2016, 1162), (2024, 1165), (2034, 1169), (2032, 1178), (2015, 1177), (1985, 1168)],
            konec=[(2002, 1158.5), (2012, 1162.5), (2024, 1168), (2036, 1173), (2048, 1178), (2060, 1184), (2072, 1191)],
            w=[[0, 6.5], [0.12, 7.6], [0.35, 7], [0.6, 5.6], [0.8, 4], [1, 1]],
            ter=[(2046, 1177), (2060, 1184), (2076, 1193)])]  # fmt: skip


def razobrat(e):
    """e — эталон ×2; отдаёт голову и тело с хвостом"""
    h, w = e.shape[:2]
    e = e.astype(np.float32)
    al, M = podborodok(h, w)
    al[:, GR_:] = 0
    us = [np.minimum(poligon(h, w, u['pr']), 1) for u in USY]
    for m in us:
        al = np.maximum(al, m)
    g = e.copy()
    g[..., 3] *= al
    for u in USY:
        g = shtrih(g, u['konec'], u['w'], 5, kray=1.1)
    # тело: убрать усы с хвоста, огонёк и голову
    t = e.copy()
    u_ = np.zeros((h, w), np.uint8)
    for u in USY:
        cv2.polylines(u_, [np.round(gladko(u['ter']) * 16).astype(np.int32)], False, 255, 13, cv2.LINE_AA, 4)
    k = (slice(980, 1240), slice(2000, 2200))
    tu = t[k][..., :3].max(2) < 30  # контур хвоста тушью не трогаем
    ob = (u_[k] > 60) & ~(cv2.morphologyEx(tu.astype(np.uint8), cv2.MORPH_OPEN, np.ones((13, 13), np.uint8)) > 0)
    t[k][..., :3] = cv2.inpaint(t[k][..., :3].round().astype(np.uint8)[..., ::-1].copy(), ob.astype(np.uint8), 4, cv2.INPAINT_TELEA)[
        ..., ::-1
    ]
    for u in USY:
        t[..., 3] *= 1 - poligon(h, w, u['ub'])
    t = shtrih(t, [(2037, 1158), (2032, 1174), (2029, 1188), (2028, 1200)], [[0, 3], [0.4, 6], [1, 3]], 3)
    t[..., 3] *= 1 - poligon(h, w, OG)
    t[..., 3][M] = 0
    # шея под головой: мех вверх от линии подбородка и контур плеч — видна, когда голова наклонилась
    sl = [(578, 1388), (580, 1372), (586, 1356), (593, 1340), (602, 1322), (614, 1303), (630, 1284), (652, 1264)]
    sp = [(1624, 1388), (1617, 1370), (1614, 1352), (1612, 1335), (1608, 1318), (1601, 1300), (1590, 1282), (1572, 1264)]
    sh = poligon(h, w, [*gladko(sl), *gladko(sp)[::-1], (1624, 1400), (1400, 1500), (1000, 1520), (700, 1470), (578, 1400)]) * M
    vn = cv2.distanceTransform(M.astype(np.uint8), cv2.DIST_L2, 5)
    n = t.copy()
    n[..., 3] = np.maximum(t[..., 3], sh * 255)
    n = meh(n, M.astype(np.float32) * (sh > 0), (870, 1200, 1300, 1370), 44)
    n[..., 3] = np.maximum(t[..., 3], sh * 255)
    n[..., :3] *= np.where(M, 1 - 0.14 * np.clip(vn / 80, 0, 1), 1)[..., None]
    n = shtrih(n, sl, [[0, 17], [0.2, 19], [0.6, 17], [1, 7]], 7)
    n = shtrih(n, sp, [[0, 18], [0.2, 22], [0.6, 18], [1, 7]], 9)
    q = (~M) & (t[..., 3] > 250)
    n[q] = t[q]  # ниже линии всё как в эталоне точка в точку
    return g, n


def oval(h, w, e, k=1.0, d=0.0):
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(
        m,
        (int(e[0] * 16), int(e[1] * 16)),
        (int((e[2] * k + d) * 16), int((e[3] * k + d) * 16)),
        math.degrees(e[4]),
        0,
        360,
        255,
        -1,
        cv2.LINE_AA,
        4,
    )
    return m.astype(np.float32) / 255


def glaza(g):
    """зрачки с бликом отдельно, глаз без зрачков, голова с закрытыми глазами"""
    h, w = g.shape[:2]
    lab = cv2.cvtColor(np.clip(g[..., :3], 0, 255).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    bz, zr, zv = g.copy(), np.zeros_like(g), g.copy()
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    rng = np.random.default_rng(3)
    for e in GLAZA:
        V = oval(h, w, e, 0.955) > 0.5
        t = cv2.morphologyEx((V & (L < 52) & (C < 36)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        _, lb, st, _ = cv2.connectedComponentsWithStats(t, 8)
        t = lb == 1 + int(np.argmax(st[1:, 4]))
        bl = cv2.morphologyEx((V & (L > 78) & (C < 26)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
        z = cv2.morphologyEx((t | bl).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
        z2 = cv2.dilate(z, np.ones((3, 3), np.uint8))
        a = cv2.GaussianBlur(z2.astype(np.float32), (0, 0), 1.0)
        # цвет края — от ближайшей чистой точки: зрачок не тащит за собой зелень, блик не сереет
        ch = (t & (L < 26)) | (cv2.erode(bl.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (L > 90)
        _, nb = cv2.distanceTransformWithLabels((~ch).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        T_ = np.zeros((nb.max() + 1, 3), np.float32)
        T_[nb[ch]] = g[..., :3][ch]
        c = T_[nb]
        q = a > 0.002
        zr[q, :3] = c[q]
        zr[q, 3] = a[q] * 255
        gr = V & (C > 30) & (L > 45) & (cv2.dilate(z, np.ones((11, 11), np.uint8)) == 0) & (oval(h, w, e, 0.9) > 0.5)
        A = np.stack([np.ones(int(gr.sum())), xx[gr] - e[0], yy[gr] - e[1]], 1)
        f = np.stack(
            [
                (lambda v: v[0] + v[1] * (xx - e[0]) + v[2] * (yy - e[1]))(np.linalg.lstsq(A, g[..., j][gr], rcond=None)[0])
                for j in range(3)
            ],
            2,
        )
        n = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 2.2)
        m = (cv2.GaussianBlur(cv2.dilate(z, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 1.6) * oval(h, w, e, 0.955))[..., None]
        bz[..., :3] = bz[..., :3] * (1 - m) + f * (1 + n / n.std() * 0.006)[..., None] * m
        k = oval(h, w, (e[0], e[1], e[2] + 27, e[3] + 27, 0))
        k = np.maximum(k, oval(h, w, (967 if e[0] < 1000 else 1213, 985, 26, 44, 0)))  # второй штрих обводки у переносицы
        zv = meh(zv, cv2.GaussianBlur(k, (0, 0), 2.2), (860, 1200, 1300, 1370), 60, 11, 0.72)
    return bz, zr, zv


def ogonek(e):
    """живое пламя эталона: низ тает на кончике хвоста; точка опоры — середина низа, 16 px от края"""
    h, w = e.shape[:2]
    m = poligon(h, w, OG)
    y = np.arange(h, dtype=np.float32)[:, None]
    os_ = poligon(h, w, [(2184, 900), (2184, 962), (2250, 962), (2250, 890)])
    f = np.clip((958 - y) / 30, 0, 1)
    m = np.maximum(m, os_) * np.where(os_ > 0, f * f * (3 - 2 * f), 1)
    o = e.astype(np.float32).copy()
    o[..., 3] *= m
    return o[500:960, 1995:2335]


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)

    def sv(a, n):
        Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(os.path.join(out, n + '.png'), compress_level=3)
        print(n, a.shape[1], a.shape[0], flush=True)

    e = krasota(os.path.join(D, '..', 'cat', 'originals', '2026-10-25_neutral_2fe4c340.png'))
    g, t = razobrat(e)
    sv(t, 'kot_ved_t')
    sv(g, 'kot_ved')
    bz, zr, zv = glaza(g)
    sv(bz, 'kot_ved_bz')
    sv(zr, 'zr_kot_ved')
    sv(zv, 'zv_kot_ved')
    sv(ogonek(e), 'ogon_ved')
    # покой: слои вместе против эталона
    A = t[..., 3:] / 255
    B = g[..., 3:] / 255
    o = B + A * (1 - B)
    c = (g[..., :3] * B + t[..., :3] * A * (1 - B)) / np.maximum(o, 1e-4)
    og = poligon(*e.shape[:2], OG) > 0.01
    v = np.abs((c * o + 255 * (1 - o)) - (e[..., :3] * (e[..., 3:] / 255.0) + 255 * (1 - e[..., 3:] / 255.0))).max(2)
    v[og] = 0
    print('отличие от эталона в покое: среднее %.3f, точек сильнее 12 — %d' % (v.mean(), (v > 12).sum()))
    cv2.imwrite(os.path.join(out, 'raznica.png'), np.clip(v * 4, 0, 255).astype(np.uint8))
