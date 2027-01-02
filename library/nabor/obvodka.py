"""Линия тушью по краю вещи: вырезка не должна оставлять её на картинке.

Вещь вырезали по краске, и там, где рядом лежало похожее (стол, чёрный кот, экран), обводка оставалась на
картинке: у ноутбука не было всей нижней линии, у руки с часами — правой, у рыбки — половины хвоста (02.01, край
«местами неровный»). Здесь слой сверяется со своей картинкой: srez — где линия осталась на ней, vernut — вернуть её.

istoki_v.json: вещь → {"f": картинка из library/cat/originals, "xy": где её угол в точках слоя (картинка вдвое крупнее),
"m": 1 — слой в размер картинки, "t": толщина линии, если рядом тёмное и по слою её не узнать, "shire": [[x0, y0, x1, y1,
на сколько точек наружу искать линию]…] — где отрублен кусок самой вещи, "krome": [[[x, y]…]…] — здесь не править,
"tak": почему сверять не с чем}. Своя вещь ролика — в istoki_v.json его папки слоёв.

python3 library/nabor/obvodka.py [имя…]              что оставлено на картинках
python3 library/nabor/obvodka.py --nayti [имя…]      найти картинку вещи, у которой записи ещё нет, и дописать istoki_v.json"""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image
from skimage.segmentation import watershed

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import kraya as K  # noqa: E402
import ogonek as O  # noqa: E402

FI, ORIG = os.path.join(D, 'istoki_v.json'), os.path.join(D, '..', 'cat', 'originals')
IV = {}
if os.path.exists(FI):
    with open(FI, encoding='utf8') as h_:
        IV = json.load(h_)
TUSH, G, P = 52, 30, 16
NE_VESHCH = {'koty', 'lapy', 'logo', 'telefon', 'noutbuk', 'kartiny', 'obshee'}


def nado(n):
    """сверяется ли вещь с картинкой"""
    return n in IV and 'tak' not in IV[n]


def zapisat(n, q, meh=False):
    """запомнить, с какой картинки слой: вещи — istoki_v.json, коты и лапы — istoki.json (по нему kraya.py ведёт край)"""
    T, F = (K.IST, os.path.join(D, 'istoki.json')) if meh and 'tak' not in q else (IV, FI)
    T[n] = q
    with open(F, 'w', encoding='utf8') as h:
        L = sorted(T) if T is IV else T
        h.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(T[k], ensure_ascii=False)}' for k in L) + '\n}\n')


def serye(c):
    return cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)


def kartina(n, a, zap):
    """Картинка под слоем с запасом zap вокруг, насколько сошлось, и где она кончилась. Место уточняется: у готового слоя
    могло прибавиться поле"""
    q, (h, w) = IV[n], a.shape[:2]
    with Image.open(os.path.join(ORIG, q['f'])) as im:
        u = np.array(im.convert('RGB')).astype(np.float32)
    if q.get('m') != 1:
        u = np.clip(cv2.resize(u, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), 0, 255)
    Z = zap + 2 * P
    vn = np.pad(np.ones(u.shape[:2], bool), Z)
    u = np.pad(u, ((Z, Z), (Z, Z), (0, 0)), mode='edge')
    x, y = Z - q['xy'][0], Z - q['xy'][1]
    r = 2 * P - 2
    z = serye(u[y - r : y + h + r, x - r : x + w + r])
    m = (a[..., 3] > 250).astype(np.float32)
    o = cv2.matchTemplate(z, serye(a[..., :3]), cv2.TM_CCOEFF_NORMED, mask=m)
    o[~np.isfinite(o)] = -1
    _, v, _, (i, j) = cv2.minMaxLoc(o)
    x, y = x - r + i, y - r + j
    q = np.s_[y - zap : y + h + zap, x - zap : x + w + zap]
    return u[q], v, vn[q]


def kontur(a):
    """точки края, толщина туши под каждой и куда смотрит наружу"""
    al = a[..., 3:] / 255
    L = np.pad(K.v_lab(a[..., :3] * al + 255 * (1 - al))[..., 0], G, constant_values=100)
    m = np.pad((a[..., 3] > 128).astype(np.uint8), G)
    c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(c, key=len)[:, 0].astype(np.float32)
    d = cv2.GaussianBlur(cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5), (0, 0), 3)
    gy, gx = np.gradient(d)
    i = c.astype(int)
    N = -np.stack([gx[i[:, 1], i[:, 0]], gy[i[:, 1], i[:, 0]]], 1)
    N /= np.hypot(*N.T)[:, None] + 1e-6
    t = luch(L, c, -N, range(G - 2)) < TUSH
    st = np.argmax(t[:, :4], 1)
    w = np.array([np.argmin(np.append(q[s:], False)) if q[:4].any() else 0 for q, s in zip(t, st, strict=True)], np.float32)
    return c - G, np.median(np.stack([np.roll(w, z) for z in range(-4, 5)]), 0), N


def luch(L, c, N, R):
    """значения L вдоль лучей из точек c"""
    h, w = L.shape
    i = lambda v, k: np.clip(np.round(v).astype(int), 0, k - 1)  # noqa: E731
    return np.stack([L[i(c[:, 1] + N[:, 1] * t, h), i(c[:, 0] + N[:, 0] * t, w)] for t in R], 1)


def polosy(m, shov, kor):
    """куски вдоль края: разрывы до shov точек закрыты, куски короче kor не в счёт"""
    k = len(m)
    q = np.tile(m, 3).astype(np.uint8)[None]
    q = cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((1, shov), np.uint8))
    q = cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((1, kor), np.uint8))
    return q[0, k : 2 * k] > 0


def srez(n, a, u=None):
    """точки края, где линия осталась на картинке: (все точки, какие из них, обычная толщина линии)"""
    u = kartina(n, a, G)[0] if u is None else u
    c, w, N = kontur(a)
    t = IV[n].get('t') or (np.median(w[w > 2]) if (w > 2).any() else 0)
    L = K.v_lab(u)[..., 0]
    q = luch(L, c + G, N, range(1, 15)) < TUSH
    est = q[:, :5].any(1) & (q.sum(1) >= 3) & ((q.sum(1) <= 12) | bool(IV[n].get('t')))
    return c, polosy((w < 0.4 * t) & est, 13, 9), float(t)


def vernut(n, a):
    """слой с линией, взятой с картинки: правится только то место, где она потеряна; поле прибавляется, если линия вышла за край слоя"""
    c, r, t = srez(n, a)
    if not r.any():
        return a
    u, _, vn = kartina(n, a, P)
    h, w = a.shape[:2]
    b = np.pad(a, ((P, P), (P, P), (0, 0)))
    M = b[..., 3] > 128
    M0 = cv2.morphologyEx(cv2.morphologyEx(M.astype(np.uint8), cv2.MORPH_CLOSE, K.KRUG(9)), cv2.MORPH_OPEN, K.KRUG(9)) > 0
    # изнутри и снаружи вода поднимается к самой тёмной линии рядом с краем: там и проходит середина обводки
    L = K.v_lab(u)[..., 0]
    shir = np.full(M.shape, 20.0)
    for x0, y0, x1, y1, k in IV[n].get('shire', []):
        shir[max(0, y0 + P) : y1 + P, max(0, x0 + P) : x1 + P] = k
    zn = np.where(K.dal(~M0) > 9, 1, np.where(K.dal(M0) > shir, 2, 0)).astype(np.int32)
    ob = watershed(cv2.GaussianBlur(100 - L, (0, 0), 1.1), zn) == 1
    R = ob & (cv2.erode(ob.astype(np.uint8), K.KRUG(3)) == 0)
    # где на картинке линии нет, край остаётся какой был
    est = cv2.erode(L, K.KRUG(5)) < TUSH
    liniya = cv2.blur(K.rasti(np.dstack([est * 1.0] * 3).astype(np.float32), R)[..., 0], (9, 9)) > 0.5
    N = np.where(liniya, ob | ((K.dal(ob) <= 0.62 * t + 2.5) & (L < 60)), M0) & vn
    N = cv2.morphologyEx(cv2.morphologyEx(N.astype(np.uint8), cv2.MORPH_CLOSE, K.KRUG(7)), cv2.MORPH_OPEN, K.KRUG(5)) > 0
    _, lb, st, _ = K.chasti(N)
    N = lb == int(st[1:, 4].argmax()) + 1
    # Краска — от слоя, тушь — с картинки, между ними — насколько темна картинка. Крайние точки слоя не годятся: это
    # полупрозрачный обрезанный край, он оставил бы вдоль линии светлую нитку
    tv = (b[..., 3] > 250) & (cv2.erode(M.astype(np.uint8), K.KRUG(7)) > 0) & ~(liniya & (K.dal(R) <= 0.62 * t + 4))
    o = b[..., :3].copy()
    # кусок самой вещи, который вырезка отрубила (рукав срезали по прямой): с картинки, в цвете слоя
    daleko = ob & ~tv & (K.dal(M0) > 6)
    o[daleko] = np.clip(u + cv2.GaussianBlur(K.rasti(b[..., :3] - u, tv), (0, 0), 6), 0, 255)[daleko]
    tv |= daleko
    Ls = K.v_lab(o)[..., 0]
    sr = cv2.GaussianBlur(Ls * tv, (0, 0), 9) / np.maximum(cv2.GaussianBlur(tv.astype(np.float32), (0, 0), 9), 1e-3)
    kr = tv & (Ls > sr - 3)  # без чёрточек рисунка у края: они размазались бы вдоль линии
    chern = K.rasti(u, (L <= np.percentile(L[R & liniya], 50) + 2) & (K.dal(R) <= 0.62 * t + 1))
    krask, Lk = K.rasti(o, kr), K.rasti(np.dstack([sr] * 3).astype(np.float32), kr)[..., 0]
    k = np.clip((L - 34) / np.maximum(Lk - 42, 6), 0, 1) * ob
    nov = N & ~tv
    o[nov] = (chern * (1 - k[..., None]) + krask * k[..., None])[nov]
    al = 255 * np.clip(1.5 * cv2.GaussianBlur(N.astype(np.float32), (0, 0), 0.9) - 0.25, 0, 1) * vn
    o = np.where((al > 0)[..., None] & ~N[..., None], K.rasti(o, N), o)
    # где край и так на месте, слой остаётся каким был
    X = cv2.morphologyEx((N & ~M).astype(np.uint8), cv2.MORPH_OPEN, K.KRUG(3))
    X = cv2.morphologyEx(cv2.dilate(X, K.KRUG(2 * round(t) + 13)), cv2.MORPH_CLOSE, K.KRUG(31)) > 0
    for g in IV[n].get('krome', []):
        X &= O.poligon(*M.shape, np.add(g, P)) < 0.5
    z = np.where(X[..., None], np.dstack([o, al]), b).astype(np.float32)
    ys, xs = np.nonzero(z[..., 3] > 8)
    return z[min(P, ys.min()) : max(P + h, ys.max() + 1), min(P, xs.min()) : max(P + w, xs.max() + 1)]


def nayti(n):
    """какая картинка библиотеки дала эту вещь"""
    a = O.chitat(n)
    g, B, L = serye(a[..., :3]), (-1,), []
    for s in (2, 1):
        k = 0.25 / s
        t = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        m = (cv2.resize(a[..., 3], None, fx=k, fy=k, interpolation=cv2.INTER_AREA) > 250).astype(np.float32)
        if m.sum() > 60:
            L.append((s, t, m))
    for f in sorted(os.listdir(ORIG)):
        try:
            with Image.open(os.path.join(ORIG, f)) as im:
                p = cv2.resize(np.array(im.convert('L')).astype(np.float32), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        except OSError:
            continue
        for s, t, m in L:
            if p.shape[0] >= t.shape[0] and p.shape[1] >= t.shape[1]:
                r = cv2.matchTemplate(p, t, cv2.TM_CCOEFF_NORMED, mask=m)
                r[~np.isfinite(r)] = -1
                _, v, _, (x, y) = cv2.minMaxLoc(r)
                if v > B[0]:
                    B = (v, s, f, x * 4 * s, y * 4 * s)
    return n, ({'f': B[2], 'xy': [-B[3], -B[4]], **({'m': 1} if B[1] == 1 else {})} if B[0] > 0.8 else None), round(float(B[0]), 3)


def odin(n):
    a = O.chitat(n, os.environ.get('SLOI'))
    c, r, t = srez(n, a)
    x, y = (c[r].min(0), c[r].max(0)) if r.any() else ((0, 0), (0, 0))
    return n, int(r.sum()), len(c), round(t, 1), (*map(int, x), *map(int, y))


def main():
    L = [x for x in sys.argv[1:] if not x.startswith('--')]
    with ProcessPoolExecutor(3, initializer=cv2.setNumThreads, initargs=(1,)) as e:
        if '--nayti' in sys.argv:
            L = L or [n for n, q in O.NAB.items() if q['p'] not in NE_VESHCH and not q.get('ot') and n not in IV]
            for n, q, v in e.map(nayti, L):
                print(n, v, q['f'] if q else 'нет')
                if q:
                    zapisat(n, q)
            return
        for n, k, v, t, b in e.map(odin, L or sorted(filter(nado, IV))):
            if k:
                print(f'{n}: линия осталась на картинке, {k} из {v} точек края, толщина {t}, место {b}')


if __name__ == '__main__':
    main()
