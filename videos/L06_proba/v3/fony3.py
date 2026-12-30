"""Починка фонов: шкаф снаружи (стенка, свитер, полка), шкаф изнутри (полка), плед за котом. Латки от вырезанного — вон, на их месте краска и тушь."""

import sys
from risovka import *

V2 = os.path.join(D, '..', 'v2', 'sloi')
F2 = lambda n: np.array(Image.open(os.path.join(V2, n + '.png')).convert('RGB')).astype(
    np.float32
)
lab = lambda a: cv2.cvtColor(
    np.clip(a, 0, 255).astype(np.float32) / 255, cv2.COLOR_RGB2LAB
)


def W(n, a):
    Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(
        os.path.join(S, n + '.png'), compress_level=4
    )
    print(n, a.shape[1], a.shape[0], flush=True)


def nalozh(a, s):
    """слой рисовалки (половинный размер ×2) поверх картинки"""
    A = np.clip(s.a, 0, 1)[..., None]
    return a * (1 - A) + s.c * A


def zap(m):
    c, _ = cv2.findContours(
        m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
    )
    o = np.zeros(m.shape, np.uint8)
    cv2.drawContours(o, [q for q in c if cv2.contourArea(q) > 900], -1, 1, -1)
    return o > 0


def shkaf():
    a = F2('shk2_fon')
    h, w = a.shape[:2]
    L = lab(a)
    yy, xx = np.mgrid[:h, :w]
    tush = L[..., 0] < 52
    # свитер: правая половина цела, левая — её отражение
    ax = 2446
    y0, y1 = 690, 1330
    k = min(ax - 2160, 2692 - ax)
    a[y0:y1, ax - k : ax] = a[y0:y1, ax : ax + k][:, ::-1]
    L = lab(a)
    tush = L[..., 0] < 52
    krem = (
        (L[..., 2] > 12.5)
        & (L[..., 0] > 74)
        & (xx > 2170)
        & (yy > 640)
        & (yy < 1330)
        & (xx < 2694)
    )
    kv = cv2.morphologyEx(
        krem.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)
    )
    sin_ = (L[..., 2] < -1) & (yy > 600) & (yy < 1400) & (xx < 1120)
    zel = (L[..., 1] < -2.5) & (L[..., 2] > 4) & (yy > 600) & (yy < 1320) & (xx < 1230)
    zel = cv2.morphologyEx(
        zel.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)
    )
    der = (L[..., 1] > 9) & (L[..., 2] > 21) & (yy > 600) & (yy < 830)
    met = (
        (np.abs(L[..., 2]) < 5)
        & (L[..., 0] < 86)
        & (yy < 690)
        & ((np.abs(xx - 888) < 40) | (np.abs(xx - 1084) < 40) | (np.abs(xx - ax) < 40))
    )
    PO = np.array(
        [
            (286, 128),
            (330, 150),
            (365, 128),
            (402, 130),
            (428, 163),
            (460, 195),
            (486, 245),
            (506, 320),
            (520, 400),
            (531, 480),
            (534, 560),
            (534, 650),
            (531, 714),
            (505, 723),
            (460, 726),
            (434, 716),
            (431, 738),
            (404, 752),
            (340, 757),
            (286, 757),
        ],
        np.float32,
    ) + (2160, 560)
    po = np.zeros((h, w), np.uint8)
    cv2.fillPoly(po, [PO.astype(np.int32)], 1)
    cv2.fillPoly(
        po, [np.stack([2 * ax - PO[:, 0] - 1, PO[:, 1]], 1).astype(np.int32)], 1
    )
    po = po > 0
    v = ((kv > 0) | po | sin_ | (zel > 0) | der | met).astype(np.uint8)
    v = cv2.morphologyEx(v, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    bl = cv2.dilate(v, np.ones((25, 25), np.uint8)) > 0
    v = ((v > 0) | (tush & bl)).astype(np.uint8)
    v = cv2.morphologyEx(v, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    v = zap(v > 0)
    v = cv2.morphologyEx(v.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    v = zap(v > 0)
    # у свитера — только его контур (рядом тёмный бок шкафа); у вешалки с шарфом — целое плечо
    sv = (xx > 2150) & (yy > 690) & ~po & ~((np.abs(xx - ax) < 92) & (yy < 770))
    v = v.astype(np.uint8)
    v[sv] = 0
    cv2.fillPoly(
        v,
        [
            np.array(
                [
                    (1088, 662),
                    (1126, 670),
                    (1188, 740),
                    (1219, 770),
                    (1223, 792),
                    (1208, 811),
                    (1182, 786),
                    (1172, 764),
                    (1094, 720),
                ],
                np.int32,
            )
        ],
        1,
    )
    v = v > 0
    for x, y, x1, y1 in ((1156, 1000, 1199, 1034), (1166, 1078, 1201, 1108)):
        g_ = np.clip(np.minimum.reduce([xx - x, x1 - xx, yy - y, y1 - yy]) / 6.0, 0, 1)[
            ..., None
        ]
        a = a * (1 - g_) + np.roll(a, (58, 0), (0, 1)) * g_
    # задняя стенка заново: тень под палкой, светлее книзу, доски
    s = Sloi(w / 2, h / 2)
    X0, X1, Y0, Y1 = 668, 2632, 628, 1594
    prof = [
        (Y0, (188, 171, 163)),
        (690, (206, 189, 179)),
        (752, (228, 211, 199)),
        (830, (234, 218, 205)),
        (1050, (232, 215, 202)),
        (Y1, (227, 208, 195)),
    ]
    s.zaliv(
        pr(X0 / 2 - 4, Y0 / 2 - 4, (X1 - X0) / 2 + 8, (Y1 - Y0) / 2 + 8),
        '#e8d8cb',
        kray=0,
        volna=0.018,
        pigm=1.25,
    )
    s.c *= 1
    y = np.arange(h)
    g = np.stack(
        [np.interp(y, [p[0] for p in prof], [p[1][i] for p in prof]) for i in range(3)],
        1,
    ).astype(np.float32) / hexc('#e8d8cb')
    s.c *= g[:, None]
    for i, x in enumerate((774, 1000, 1236, 1464, 1692, 1922, 2154, 2358, 2552)):
        s.liniya(
            [(x / 2, Y0 / 2 + 4), (x / 2 + 0.6, (Y0 + Y1) / 4), (x / 2, Y1 / 2)],
            2.1,
            '#8d7a71',
            zhiv=0.8,
            suho=0.7,
            a=0.8,
        )
        s.liniya(
            [(x / 2 + 2.4, Y0 / 2 + 4), (x / 2 + 2.8, Y1 / 2)],
            2,
            '#f1e4d8',
            zhiv=0.6,
            suho=0.7,
            a=0.5,
        )
    st = s.c
    t = np.roll(cv2.GaussianBlur(v.astype(np.float32), (0, 0), 9), (20, 12), (0, 1))
    t = np.clip(t * 1.15 - 0.12, 0, 1) * (1 + (pole('kraska', h, w, 4) - 1) * 2)
    st = st * (
        1
        - 0.27
        * np.clip(t, 0, 1)[..., None]
        * (1 - np.array([150, 138, 140], np.float32) / 255)
    )
    vnutr = ((xx >= X0) & (xx <= X1) & (yy >= Y0) & (yy <= Y1)).astype(np.float32)
    kraya = np.clip(np.minimum.reduce([xx - X0, X1 - xx, yy - Y0, Y1 - yy]) / 6.0, 0, 1)
    m = (vnutr * kraya * (1 - cv2.GaussianBlur(v.astype(np.float32), (0, 0), 0.9)))[
        ..., None
    ]
    # палку, крючки и низ коробки не трогаем
    a = a * (1 - m) + st * m
    s = Sloi(w / 2, h / 2)
    s.liniya(
        [(X0 / 2 - 9, Y1 / 2), (X1 / 2 + 3, Y1 / 2)],
        3,
        '#4d4039',
        zhiv=0.8,
        suho=0.6,
        a=0.9,
    )
    a = nalozh(a, s)
    # полка внизу: сучки и красные крошки — вон, остаётся ровная доска
    for x, y, r, ry in (
        (2230, 1660, 60, 22),
        (960, 1652, 34, 20),
        (1470, 1646, 24, 16),
        (1990, 1646, 24, 16),
        (2316, 1652, 46, 20),
        (1180, 1690, 30, 14),
        (1386, 1686, 34, 12),
    ):
        d = np.clip(1.25 - np.hypot((xx - x) / r, (yy - y) / ry), 0, 0.25) * 4
        q = np.roll(a, (0, r * 2 + 60), (0, 1))
        a = a * (1 - d[..., None]) + q * d[..., None]
    W('shk3_fon', a)
    return a, v


def vnutri():
    """изнутри: полка под сверток ровная"""
    a = F2('shk_ram2')
    h, w = a.shape[:2]
    y0 = 1629
    xs = np.arange(w)
    # чистое дерево слева, отражениями; края вклеены плавно
    l0, l1 = 330, 800
    q = l1 - l0
    t = (xs - l0) % (2 * q)
    src = np.where(t < q, l0 + t, l0 + 2 * q - 1 - t).astype(int)
    f = a[y0:, src]
    r0, r1 = 2520, 2990
    q2 = r1 - r0
    t = (xs - r0) % (2 * q2)
    src2 = np.where(t < q2, r0 + t, r0 + 2 * q2 - 1 - t).astype(int)
    g = a[y0:, src2]
    k = np.clip((xs - 1100) / 1200, 0, 1)[None, :, None]
    z = f * (1 - k) + g * k
    # медленные перепады — свои у каждой стороны, поэтому середина ровно светлеет
    m = (np.clip((xs - 740) / 110, 0, 1) * np.clip((2590 - xs) / 110, 0, 1))[
        None, :, None
    ]
    a[y0:] = a[y0:] * (1 - m) + z * m
    W('shk3_ram', a)


def pled():
    a = F2('tyl_b2')
    h, w = a.shape[:2]
    K = [
        (586, 637),
        (612, 650),
        (642, 672),
        (672, 702),
        (700, 740),
        (718, 771),
        (726, 792),
    ]
    K = np.array(K, np.float32)
    t = np.linspace(0, 1, 60)
    i = np.linspace(0, 1, len(K))
    P = np.stack([np.interp(t, i, K[:, j]) for j in (0, 1)], 1)
    P = cv2.GaussianBlur(
        np.pad(P, ((8, 8), (0, 0)), 'edge').astype(np.float32), (1, 15), 3
    )[8:-8]
    vne = np.concatenate([P, [(790, 792), (790, 600), (586, 600)]])
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(vne * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    sin_ = np.clip((-(lab(a)[..., 2]) - 1) / 4, 0, 1)
    sin_ = cv2.dilate(sin_.astype(np.float32), np.ones((9, 9), np.uint8))
    m = m.astype(np.float32) / 255 * sin_
    st = np.roll(a, (0, 150), (0, 1)) * 0 + a[600:800, 800:1000].mean((0, 1))
    st = st * (1 + (pole('kraska', h, w, 2) - 1) * 0.35)[..., None]
    a = a * (1 - m[..., None]) + st * m[..., None]
    s = Sloi(w / 2, h / 2)
    s.liniya([(x / 2, y / 2) for x, y in P], 4.2, '#231d20', zhiv=0.8, suho=0.5)
    a = nalozh(a, s)
    W('tyl_b3', a)


if __name__ == '__main__':
    V = dict(shkaf=shkaf, vnutri=vnutri, pled=pled)
    for n in sys.argv[1:] or V:
        V[n]()
