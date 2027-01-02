"""Цвет, который съела прежняя правка, возвращается с картинки.

Мех котов когда-то приводили к одному серому, и тусклое рыжее сочли мехом в тёплом свете. Серыми пятнами стали середина ушей,
тень на языке, ручка швабры. Здесь цвет этих мест берётся с исходной картинки: светлота и оттенок — как у всего слоя, рисунок —
свой. Делается раньше глаз, огня и краёв, поэтому зовёт её zanovo.py сразу после исходных слоёв.

python3 library/nabor/cveta.py ПАПКА_ИСХОДНЫХ [имя…] [--v КУДА]    без --v правит webp в самой папке, с --v кладёт PNG рядом
cveta.json: «ushi» — у каких ушей (номера из pozy.json) вернуть рыжую середину, она находится сама;
«krasit» — многоугольники, где цвет целиком с картинки; «teploe» — то же, но только рыжее и розовое, мех между ними остаётся;
«meh» — мех, освещённый чужой лампой: тон как у меха рядом (не светлее «svetlee»), штрихи с картинки, а внутри «svoi» — со слоя.
Потерянный цвет находит osmotr.py (находка «цвет»).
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

g, lab, iz = cv2.GaussianBlur, O.v_lab, O.iz_lab
with open(os.path.join(D, 'cveta.json'), encoding='utf8') as h_:
    ZAP = json.load(h_)


def seredina(Lu, al, q):
    """рыжая середина уха q на картинке и насколько она теплее меха вокруг"""
    h, w = al.shape
    (x, y), (rx, ry) = q['c'], q['r']
    e = cv2.ellipse(np.zeros((h, w), np.uint8), (x, y), (int(rx * 1.35), int(ry * 1.35)), 0, 0, 360, 1, -1) > 0
    L, A, C = Lu[..., 0], Lu[..., 1], np.hypot(Lu[..., 1], Lu[..., 2])
    e &= al > 250
    cf = float(np.median(C[e & (L > 15)]))
    t = (e & (L > 20) & (A > 7) & (C > max(17, cf + 4))).astype(np.uint8)
    t = cv2.morphologyEx(cv2.morphologyEx(t, cv2.MORPH_OPEN, O.KRUG(7)), cv2.MORPH_CLOSE, O.KRUG(15))
    k, l_, st, _ = cv2.connectedComponentsWithStats(t)
    if k < 2:
        raise SystemExit(f'рыжей середины уха не видно: {q}')
    m = l_ == 1 + int(np.argmax(st[1:, 4]))
    return m, cf


def vernut(n, a):
    """слой n с цветом картинки там, где он потерян"""
    z = ZAP[n]
    h, w = a.shape[:2]
    # у слоя без своей картинки возвращать нечего, но чужой свет с меха снимается и с него
    u = K.ishod(n, h, w)[0] if n in K.IST else a[..., :3].copy()
    al = a[..., 3]
    U = O.kraska(u, a, cv2.erode((al > 250).astype(np.uint8), O.KRUG(7)) > 0)[0](u)
    Lu, Lk, La = lab(g(u, (0, 0), 1.2)), lab(U), lab(a[..., :3])
    Ck, Ca, Cu = (np.hypot(t[..., 1], t[..., 2]) for t in (Lk, La, Lu))
    with open(os.path.join(D, 'pozy.json'), encoding='utf8') as f:
        P = json.load(f)
    pol = lambda p: O.poligon(h, w, p)  # noqa: E731
    mesta, uh, dolya = [], np.zeros((h, w), bool), 0.35
    for i in z.get('ushi', []):
        m, cf = seredina(lab(g(u, (0, 0), 2.5)), al, P[n]['ushi'][i])
        s = g((cv2.dilate(m.astype(np.uint8), O.KRUG(45)) > 0).astype(np.float32), (0, 0), 2)
        mesta.append((None, s * O.rezche(Cu, cf + 2, cf + 9) * O.rezche(Lu[..., 1], 3, 7)))
        # у обоих ушей оттенок один: он берётся с того уха, где цвет уцелел лучше
        celo = m & (Ck > 16) & (Ca > 0.8 * Ck)
        if celo.sum() > dolya * m.sum():
            uh, dolya = celo, celo.sum() / m.sum()
    for p in z.get('teploe', []):
        s = g(pol(p), (0, 0), 1.2) * O.rezche(Cu, 14, 22) * O.rezche(Lu[..., 1], 3, 7)
        mesta.append((s > 0.9, s))
    for p in z.get('krasit', []):
        s = g(pol(p), (0, 0), 1.2)
        mesta.append((s > 0.9, s))
    # где цвет уцелел, видно, как слой отличается от картинки: насколько светлее и куда повёрнут оттенок (подушечки стали розовыми).
    # так же и остальное в этом месте; цвет умножается, а не прибавляется, — тень на подушечке остаётся тенью
    W, dL, q = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.ones((h, w), np.complex64)
    # подушечки перекрашивали, поэтому у них уцелевшее — всё, что не серое
    ck, ca = (t[..., 1] + 1j * t[..., 2] for t in (Lk, La))
    for m, s in mesta:
        v = uh if m is None else m & (Ck > 16) & (Ca > np.minimum(24, 0.8 * Ck))
        v = v if v.sum() > 250 else uh
        if v.sum() > 250:
            r = ca[v] / ck[v]
            dL[s > W] = np.median((La - Lk)[..., 0][v])
            q[s > W] = np.median(r.real) + 1j * np.median(r.imag)
        W = np.maximum(W, s)
    ck = ck * q
    Lk = np.dstack([Lk[..., 0] + dL * O.rezche(Ck, 8, 20), ck.real, ck.imag]).astype(np.float32)
    c = a[..., :3] * (1 - W[..., None]) + iz(Lk) * W[..., None]
    if z.get('meh'):
        m = np.maximum.reduce([pol(p) for p in z['meh']]) * (1 - np.maximum.reduce([pol(p) for p in z.get('krasit', [])] + [W * 0]))
        # где на картинке перед котом чужая вещь (её на слое уже нет), штрихи — самого слоя
        svoi = np.maximum.reduce([pol(p) for p in z.get('svoi', [])] + [W * 0])[..., None]
        L, A, B = lab(u * (1 - svoi) + a[..., :3] * svoi).transpose(2, 0, 1)
        C = np.hypot(A, B)
        # не мех: глаза, нос и язык, оранжевые полоски
        chuzh = ((A < -8) & (B > 18)) | ((A > 9) & (A > 0.8 * B)) | ((C > 44) & (A > 18))
        chuzh = cv2.dilate(cv2.morphologyEx(chuzh.astype(np.uint8), cv2.MORPH_OPEN, O.KRUG(5)), O.KRUG(7)) > 0
        bum = cv2.dilate(((L > 74) & (C < 14)).astype(np.uint8), O.KRUG(5)) > 0
        meh = (al > 250) & ~chuzh & ~bum
        Lc = lab(c)
        ryad = meh & (m < 0.01) & (Lc[..., 0] > 20) & (Lc[..., 0] < z.get('svetlee', 44)) & (np.hypot(Lc[..., 1], Lc[..., 2]) < 9)
        osn = K.ton(Lc, ryad)
        v = (meh & (L > 22)).astype(np.float32)
        niz = g(L * v, (0, 0), 7) / np.maximum(g(v, (0, 0), 7), 1e-3)
        sht = (L - niz) * np.clip(34 / np.maximum(niz, 1), 0.45, 1)
        o = np.dstack([np.clip(osn[..., 0] + sht, 2, 99), osn[..., 1], osn[..., 2]])
        k = (g(m, (0, 0), 9) * g(meh.astype(np.float32), (0, 0), 1.2))[..., None]
        c = c * (1 - k) + iz(o) * k
    return np.dstack([np.clip(c, 0, 255), al]).round().astype(np.uint8)


def odin(z):
    n, T, V = z
    p = O.NAB[n]['p']
    f = os.path.join(T, p, n + '.webp')
    b = Image.fromarray(vernut(n, O.chitat(n)))
    if V:
        b.save(os.path.join(V, n + '.png'), compress_level=1)
    else:
        b.save(f, lossless=True, quality=30, method=2, exact=True)
    return n


def main():
    O.G.netronutye()
    A = sys.argv[1:]
    V = A.pop(A.index('--v') + 1) if '--v' in A else None
    A = [x for x in A if x != '--v']
    if V:
        os.makedirs(V, exist_ok=True)
    with ProcessPoolExecutor(4) as e:
        L = list(e.map(odin, [(n, os.path.abspath(A[0]), V) for n in A[1:] or ZAP]))
    print('цвет возвращён:', len(L))


if __name__ == '__main__':
    cv2.setNumThreads(1)
    main()
