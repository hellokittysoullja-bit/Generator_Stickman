"""Глаза кота: зрачок целиком, один блик и чистая радужка под ними.

Кот из набора смотрит куда надо: движок рисует глаз без зрачка (слой _bz) и поверх него зрачок (слой zr_). На исходном рисунке
зрачок почти всегда прикрыт веком или краем глаза. Если просто вырезать видимую часть, при другом взгляде покажется ровный срез,
а у края глаза останется чёрный след. Поэтому зрачок не вырезается, а восстанавливается: по видимой дуге находится весь овал,
радужка под ним закрашивается тем же зелёным с той же фактурой.

python3 library/nabor/glaza.py ПАПКА [имя…]     слои _bz и zr_ в PNG, spisok.json и новый zrachki.json;
дальше library/nabor/upakovat.py ПАПКА/spisok.json --zanovo и zrachki.json — на место.
Новый кот: рамка каждого глаза [x, y, rx, ry, 0] — в zrachki.json на глаз, остальное найдётся само; прикрытый глаз — линия века в VEKO.
"""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
# исходные вырезки, до всех правок (их достаёт zanovo.py): обработка всегда начинается с них, а не с уже обработанного слоя
ISH = os.environ.get('NABOR_ISH', D)

# нижний край века, точки рисунка слева направо: у прикрытого глаза верх — не овал, а веко
VEKO = {
    'k_boks': ([(985, 543), (1047, 574), (1105, 599), (1155, 618)], [(1307, 602), (1385, 535), (1428, 498)]),
    'k_dumal': ([(725, 719), (840, 711), (900, 703), (960, 691)], [(1160, 653), (1240, 644), (1300, 633), (1357, 619)]),
    'k_ochered': ([(643, 563), (750, 563.5), (812, 558), (842, 552)], [(960, 537), (1000, 535), (1058, 526), (1112, 511)]),
    'k_podush': ([(745, 594), (858, 583), (968, 562), (1000, 555)], [(1090, 538), (1153, 532), (1248, 516), (1280, 509)]),
    'z_056': ([(930, 995), (970, 986), (1010, 972), (1035, 960)], [(1278, 950), (1320, 962), (1362, 973)]),
    'z_nau': ([(1378, 1046), (1440, 1084), (1505, 1124)], [(1708, 1112), (1770, 1064), (1842, 1021)]),
}
# линия века рядом с бровью сливалась с мехом над ней и становилась толще: её настоящая толщина
VEKO_T = {'k_boks': 11.5}
# где блик, если белых пятен в глазу несколько: правило канала — один блик на глаз
BLIK = {'k_zaval': ((613, 503), (948, 502)), 'z_nbt': ((1163, 767), (1526, 717))}
# ниже этой строки перед мордой предмет: закрытый глаз его не трогает
NIZ = {'z_nau': (1267, None)}
# бровь лежит прямо на контуре глаза: её нижний край. Глаз закрывается, бровь остаётся целой
BROV = {
    'dvoe_kot': (
        [(714, 541), (740, 538), (762, 532), (780, 525), (800, 514), (815, 508), (832, 499), (850, 485), (866, 462)],
        [(984, 417), (1005, 431), (1030, 439), (1055, 441), (1085, 440), (1105, 432), (1122, 423)],
    ),
    'k_cheshet': ([(340, 449), (370, 451), (402, 451), (425, 448), (440, 442), (460, 434), (480, 420), (497, 402)], None),
}
# складки у глаза толще обычных, с тенью
SKLADKA = {'k_zaval': 0.1}
# вокруг зрачка нарисована тень: на сколько точек шире закрасить
TEN = {'k_stul': 30, 'k_bar': 14, 'z_bodr': 10}
# контур глаза был обведён толсто и с буграми: рисуется заново ровной линией такой толщины
KOLCO = {'k_park': 8, 'k_noch': 12.5}
# картинки, у которых слоёв глаз ещё не было: рамки радужки на глаз — x, y, полуоси, наклон
NOVYE = {'kot_lico': [[579, 589, 180, 162, 0], [1184, 659, 177, 180, 0]]}
# кукла-ведущий собирается в kukla.py, там глаза уже такие
SVOI = {'kot_ved'}


def znak(m):
    """расстояние до края маски: внутри плюс, снаружи минус"""
    m = (m > 0).astype(np.uint8)
    return cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)


def KRUG(n):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))


def chitat(f):
    with open(os.path.join(ISH, f), encoding='utf-8') as h:
        return json.load(h)


def sloy(n, N=None):
    """слой набора целиком: заплатка вместе с основой, как в zhivoy/sloy.js"""
    N = N or chitat('nabor.json')
    e = N[n]
    a = np.array(Image.open(os.path.join(ISH, e['p'], n + '.webp')).convert('RGBA'))
    if 'ot' not in e:
        return a
    o, y = sloy(e['ot'], N).copy(), 0
    for x0, y0, w, h in e['r']:
        o[y0 : y0 + h, x0 : x0 + w] = a[y : y + h, :w]
        y += h
    return o


def lab(a):
    L = cv2.cvtColor(a[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    return L[..., 0], L[..., 1], L[..., 2]


def promah(E, P):
    """расстояние точек P до овала E (формат cv2), в точках рисунка"""
    (x, y), (a, b), t = E
    c, s = np.cos(np.radians(t)), np.sin(np.radians(t))
    X, Y = (P[:, 0] - x) * c + (P[:, 1] - y) * s, (P[:, 1] - y) * c - (P[:, 0] - x) * s
    q = np.hypot(2 * X / a, 2 * Y / b) + 1e-9
    return np.abs(q - 1) * np.hypot(X, Y) / q


def oval(P, goden, por=2.2, raz=500, n=8, seed=1):
    """овал по дуге точек: чужие точки (веко, усы, соседний зрачок) не мешают"""
    r, b = np.random.default_rng(seed), None
    for _ in range(raz):
        Q = P[r.choice(len(P), min(n, len(P)), replace=False)].astype(np.float32)
        try:
            E = cv2.fitEllipseDirect(Q)
        except cv2.error:
            continue
        if np.isfinite(E[1]).all() and min(E[1]) > 4 and goden(E):
            k = (promah(E, P) < por).sum()
            if b is None or k > b[0]:
                b = (k, E)
    if b is None:
        return None
    E = b[1]
    for _ in range(4):
        q = promah(E, P) < por
        if q.sum() < 8:
            break
        E2 = cv2.fitEllipseDirect(P[q].astype(np.float32))
        if not goden(E2):
            break
        E = E2
    return E


def maska(sh, E, d=0.0, ss=8):
    """овал с мягким краем; d — на сколько точек шире"""
    m = np.zeros((sh[0] * ss, sh[1] * ss), np.uint8)
    (x, y), (a, b), t = E
    cv2.ellipse(m, (((x + 0.5) * ss - 0.5, (y + 0.5) * ss - 0.5), ((a + 2 * d) * ss, (b + 2 * d) * ss), t), 255, -1)
    return cv2.resize(m, (sh[1], sh[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def pod_vekom(sh, V, x0, y0):
    """на сколько точек ниже края века (внутри глаза плюс); за концами линия продолжается прямо; века нет — большое число"""
    if not V:
        return np.full(sh, 1e3, np.float32)
    P = np.array(V, np.float64) - [x0, y0]
    k = np.polyfit(P[:, 0], P[:, 1], 2 if len(P) > 3 else 1)
    x = np.arange(sh[1], dtype=np.float64)
    y, a, b = np.polyval(k, x), P[0, 0], P[-1, 0]
    for q, m in ((a, x < a), (b, x > b)):
        y[m] = np.polyval(k, q) + np.polyval(np.polyder(k), q) * (x[m] - q)
    nak = np.polyval(np.polyder(k), np.clip(x, a, b))
    return ((np.arange(sh[0])[:, None] - y[None]) / np.hypot(1, nak)[None]).astype(np.float32)


def rovno(rgb, w, E):
    """цвет радужки без зрачка: тянется вдоль глаза сильнее, чем поперёк — тень под веком остаётся полосой"""
    s, o, z = min(E[1]) / 100, np.zeros_like(rgb), np.zeros(rgb.shape[:2], np.float32)
    for k in (4, 9, 18, 40):
        q = cv2.GaussianBlur(w, (0, 0), k * 2.2 * s, None, k * s * 0.7)
        v = cv2.GaussianBlur(rgb * w[..., None], (0, 0), k * 2.2 * s, None, k * s * 0.7) / np.maximum(q, 1e-5)[..., None]
        d = np.clip(q / 0.25, 0, 1) * (1 - z)
        o, z = o + v * d[..., None], z + d
    return o + v * (1 - z)[..., None]


def faktura(h, zn, dyra, seed=5):
    """мазки и зерно бумаги для закрашенного места берутся с открытой части рядом: каждый раз тот сдвиг, что закрывает больше всего
    ещё пустого, ближний — первым"""
    r, o, n, H, W = np.random.default_rng(seed), np.zeros_like(h), ~dyra, *dyra.shape
    K, m8 = 6, lambda m: cv2.resize(m.astype(np.float32), (W // 6, H // 6), interpolation=cv2.INTER_AREA)
    z8 = m8(zn)
    S = [(int(r.integers(-W, W)), int(r.integers(-H, H))) for _ in range(900)]
    V = np.stack([cv2.warpAffine(z8, np.float32([[1, 0, a / K], [0, 1, b / K]]), z8.shape[::-1]).ravel() for a, b in S])
    dal = np.array([np.hypot(a, b) for a, b in S]) * 0.02
    for _ in range(40):
        i = int((V @ m8(~n).ravel() * K * K - dal).argmax())
        M = np.float32([[1, 0, S[i][0]], [0, 1, S[i][1]]])
        V[i] = 0
        q = (cv2.warpAffine(zn.astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST) > 0) & ~n
        if q.sum() < 12:
            continue
        m = cv2.GaussianBlur(q.astype(np.float32), (0, 0), 1.5)[..., None] * q[..., None]
        o = o * (1 - m) + cv2.warpAffine(h, M, (W, H)) * m
        n |= q
        if n.all():
            break
    return o


def okno_(Gz, F, E, vek, zr, zakr, s0):
    """край радужки: расстояние до него, внутри плюс; и толщина контура рядом. Где радужка видна до самой туши — по ней самой; где
    закрыта зрачком — по наружному краю контура (он виден везде) минус толщина. Овал нужен только как основа: поправка к нему гладкая"""
    sh = Gz.shape
    dz, dzr = (cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) for m in (zakr, zr))
    sE, sF = znak(maska(sh, E) > 0.5), znak(F)
    # наружный край радужки: полоска между зрачком и контуром не даёт ложного края со стороны зрачка
    U = cv2.morphologyEx((Gz.astype(bool) | zakr).astype(np.uint8), cv2.MORPH_CLOSE, KRUG(9))
    k = max(cv2.findContours(U, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
    dG = cv2.distanceTransform((Gz == 0).astype(np.uint8), cv2.DIST_L2, 5)
    X, Y = k[:, 0], k[:, 1]
    k = k[(dzr[Y, X] > 5) & (dG[Y, X] < 1.5) & (np.abs(sE[Y, X]) < 0.12 * s0) & (vek[Y, X] > 4)]
    wt, w, g = (np.zeros(sh, np.float32) for _ in range(3))
    wt[k[:, 1], k[:, 0]] = 1
    # тёмная шерсть рядом сливается с тушью и только прибавляет толщины — берём по нижней границе
    t = float(np.percentile(sF[wt > 0], 25))
    sT = np.minimum(sF, 1.4 * t)
    tol = np.full(sh, np.median(sT[wt > 0]), np.float32)
    for q in (0.5, 0.22):
        b = cv2.GaussianBlur(wt, (0, 0), q * s0)
        p = np.clip(b / (0.02 * b.max()), 0, 1)
        tol = tol * (1 - p) + cv2.GaussianBlur(wt * sT, (0, 0), q * s0) / np.maximum(b, 1e-9) * p
    v = (sF > tol) & (vek > 0)
    o = (sE > 0) & (vek > 0)
    shozh = (v & o).sum() / (v | o).sum()
    skr = (np.abs(sF - tol) < 0.8) & (dzr < 14) & (np.abs(sE) < 0.1 * s0)
    if shozh < 0.88:  # тушь вокруг глаза не читается (ночь, тень) — верим овалу
        skr &= False
    w[skr] = 0.35
    w[wt > 0] = 1
    g[w > 0] = -sE[w > 0]
    sd = np.zeros(sh, np.float32)
    for q, h in ((0.6, w), (0.2, w), (0.07, wt)):
        b = cv2.GaussianBlur(h, (0, 0), q * s0)
        p = np.clip(b / (0.03 * b.max()), 0, 1)
        sd = sd * (1 - p) + cv2.GaussianBlur(h * g, (0, 0), q * s0) / np.maximum(b, 1e-9) * p
    z = np.clip((22 - dz) / 14, 0, 1)
    return znak(Gz) * (1 - z) + np.minimum(sE + sd, vek) * z, tol, shozh


def glaz(a, e, star, veko=None, blik=None, ten=0, veko_t=None):
    """a — рисунок, e — рамка глаза, star — альфа прежнего слоя зрачков (или None). Отдаёт место, глаз без зрачка, зрачок и овал глаза"""
    R = max(e[2], e[3]) * 1.55
    x0, y0 = max(0, int(e[0] - R)), max(0, int(e[1] - R))
    A = a[y0 : int(e[1] + R), x0 : int(e[0] + R)]
    sh, rgb = A.shape[:2], A[..., :3].astype(np.float32)
    L, u, v = lab(A)
    ser = np.hypot(u, v)
    yy, xx = np.mgrid[: sh[0], : sh[1]].astype(np.float32)
    vn = ((xx + x0 - e[0]) / e[2]) ** 2 + ((yy + y0 - e[1]) / e[3]) ** 2
    zel = ((u < -7) & (v > 14) & (L > 42)).astype(np.uint8)
    n, l_, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(zel, cv2.MORPH_OPEN, np.ones((3, 3))))
    G = np.zeros(sh, np.uint8)
    for i in range(1, n):
        if st[i][4] > 60 and (vn[l_ == i] < 1.3).mean() > 0.5:
            G |= (l_ == i).astype(np.uint8)
    Gz = cv2.morphologyEx(G, cv2.MORPH_CLOSE, np.ones((5, 5)))
    # прежний зрачок и блик — всё не зелёное внутри рамки: по ним отличаем край зрачка от края глаза
    st_ = star[y0 : int(e[1] + R), x0 : int(e[0] + R)] > 90 if star is not None else (G == 0) & (vn < 0.72)
    d = cv2.distanceTransform((~st_).astype(np.uint8), cv2.DIST_L2, 5)
    C = np.concatenate([c[:, 0] for c in cv2.findContours(G, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0] if len(c) > 12])
    K, s0 = C[d[C[:, 1], C[:, 0]] > 7].astype(np.float32), max(e[2], e[3])
    E = oval(K, lambda q: max(q[1]) < s0 * 3.1 and min(q[1]) > s0 * 0.9 and min(q[1]) / max(q[1]) > 0.5)
    if E is None:
        raise SystemExit('глаз не найден')
    vek = pod_vekom(sh, veko, x0, y0)
    # весь глаз вместе с тушью контура
    nutro = (maska(sh, E, -0.05 * s0) > 0.5) & (vek > 0)
    bel_ = ((L > 60) & (ser < 30) & (maska(sh, E, 0.1 * s0) > 0.5)).astype(np.uint8)
    _, l_ = cv2.connectedComponents(bel_)  # белое и бледное — часть глаза, только если соприкасается с радужкой; лист бумаги рядом — нет
    bel_ = (l_ > 0) & np.isin(l_, np.unique(l_[cv2.dilate((nutro | (G > 0)).astype(np.uint8), np.ones((5, 5))) > 0]))
    F = (L < 23) | (Gz > 0) | nutro | (cv2.dilate(bel_.astype(np.uint8), np.ones((3, 3))) > 0)
    F = (F & (maska(sh, E, 0.16 * s0) > 0.5)).astype(np.uint8)
    F = cv2.morphologyEx(cv2.morphologyEx(F, cv2.MORPH_CLOSE, KRUG(2 * int(0.08 * s0) + 1)), cv2.MORPH_OPEN, KRUG(2 * int(0.12 * s0) + 1))
    _, l_ = cv2.connectedComponents(F)
    F = (l_ == np.bincount(l_[Gz > 0]).argmax()).astype(np.uint8)
    Gz = cv2.morphologyEx((G | bel_ & (vek > 0)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5)))  # бледное у края — та же радужка
    # первый проход: закрыто всё не зелёное; второй, точный: закрыто только зрачком и бликом
    zakr = st_ | (cv2.morphologyEx(((maska(sh, E) > 0.5) & (vek > 0) & (Gz == 0)).astype(np.uint8), cv2.MORPH_OPEN, KRUG(13)) > 0)
    zr_, Q, bE = zakr, None, None
    for _ in range(2):
        sd, tol, shozh = okno_(Gz, F, E, vek, zr_, zakr, s0)
        # блик
        n, l_, st, ce = cv2.connectedComponentsWithStats(((L > 76) & (ser < 18) & (sd > -3)).astype(np.uint8))
        B, bE = np.zeros(sh, bool), None
        dz = cv2.distanceTransform((~zakr).astype(np.uint8), cv2.DIST_L2, 5)
        k = [i for i in range(1, n) if st[i][4] > 20 and dz[l_ == i].min() < 4]
        vse = np.isin(l_, k)
        if k:
            i = min(k, key=lambda i: np.hypot(*(ce[i] + [x0, y0] - blik))) if blik else max(k, key=lambda i: st[i][4])
            B = l_ == i
            bE = blik_oval(B, sd, s0, blik and (blik[0] - x0, blik[1] - y0))
        # зрачок: весь овал по той дуге, что видна на зелёном
        tem = (L < 36) & (sd > 0) & ~vse
        gr = (cv2.dilate(zel, np.ones((3, 3))) > 0) & (cv2.dilate(tem.astype(np.uint8), np.ones((3, 3))) > 0) & (dz < 12) & (sd > 5)
        gr &= cv2.distanceTransform((~vse).astype(np.uint8), cv2.DIST_L2, 5) > 4
        Q = zrachok(np.stack(np.nonzero(gr)[::-1], 1).astype(np.float32), E) or Q
        if Q is None:
            raise SystemExit('зрачок не найден')
        zr_ = (maska(sh, Q, 2) > 0.5) | ((sd > 0) & tem & (maska(sh, Q, 0.12 * s0) > 0.5))
        zakr = zr_ | vse
    okno = np.clip(cv2.GaussianBlur(sd, (0, 0), 1.2) + 0.5, 0, 1)
    # радужка без зрачка
    chuzh = ((L < 42) | vse | (ser < 16) | (ser < 30) & (L > 80)) & (sd > 2.5) | zakr | bel_ & (sd > -1)
    dyra = (cv2.dilate(chuzh.astype(np.uint8), KRUG(9 + 2 * ten)) > 0) & (okno > 0)
    # узкая полоска между зрачком и контуром — туда же, иначе от неё остаётся нитка
    q = cv2.morphologyEx((dyra | (okno == 0)).astype(np.uint8), cv2.MORPH_CLOSE, KRUG(2 * int(0.07 * s0) + 1)) > 0
    dyra |= q & (okno > 0) & (cv2.distanceTransform((~zakr).astype(np.uint8), cv2.DIST_L2, 5) < 0.25 * s0)
    zn = (G > 0) & ~dyra & (sd > 3.5)
    osn = np.zeros_like(rgb)
    if veko:  # тень под веком идёт полосой вдоль него: цвет по расстоянию до века
        q = np.clip(vek, 0, 60).astype(int)
        b = np.stack([np.bincount(q[zn], rgb[zn][:, i], 61) for i in range(3)] + [np.bincount(q[zn], None, 61)], 1).astype(np.float32)
        b = cv2.sepFilter2D(b, -1, np.ones(1), cv2.getGaussianKernel(15, 2.5))
        osn = (b[:, :3] / np.maximum(b[:, 3:], 1e-3))[q]
    f = osn + rovno(rgb - osn, zn.astype(np.float32), E)
    hf = np.where(zn[..., None], rgb - f, 0)
    if ten:  # нарисованная тень зрачка — не фактура: оставляем только зерно
        q = cv2.GaussianBlur(zn.astype(np.float32), (0, 0), 3)[..., None]
        hf = np.where(zn[..., None], hf - cv2.GaussianBlur(hf, (0, 0), 3) / np.maximum(q, 1e-3), 0)
    hf -= rovno(hf, zn.astype(np.float32), E) * zn[..., None]
    q = 2.2 * hf[zn].std(0)
    f = np.clip(f + faktura(np.clip(hf, -q, q), zn, dyra), 0, 255)
    # место прежнего зрачка и блика перерисовывается целиком: внутри окна радужка, вокруг — тушь контура до его наружного края
    m = cv2.dilate((zakr & (sd > -0.25 * s0) | bel_).astype(np.uint8), KRUG(9)) | dyra.astype(np.uint8)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))).astype(np.float32), (0, 0), 1.2)
    m = m * np.clip(np.maximum(znak(F) - 0.5, okno), 0, 1)
    m = (m * np.where(vek < 6, 1, np.clip(sd + tol + 1.5, 0, 1)))[..., None]  # тушь — не толще соседней
    if veko_t:
        m *= np.clip(vek + veko_t + 0.5, 0, 1)[..., None]
    # светлые крошки внутри самой туши контура
    q = (sd < -0.5) & (sd > -np.minimum(tol, 0.1 * s0) + 1) & (L > 48) & (znak(F) > 1)
    q = (cv2.dilate(q.astype(np.uint8), np.ones((3, 3))) * (sd < 0)).astype(np.float32)
    m = np.maximum(m, cv2.GaussianBlur(q, (0, 0), 0.7)[..., None])
    o_ = okno[..., None]
    bz = rgb * (1 - m) + (np.array([15, 13, 12], np.float32) * (1 - o_) + f * o_) * m
    # зрачок и блик — целиком, с фактурой видимой части
    qa = maska(sh, Q)
    chist = tem & (ser < 9) & (cv2.erode(tem.astype(np.uint8), np.ones((5, 5))) > 0) & (qa > 0.9) & (sd > 2)
    sr = np.median(rgb[chist], 0) if chist.sum() > 30 else np.array([14, 12, 12], np.float32)
    zer = np.zeros_like(rgb) + sr
    X, Y = np.clip(np.round(2 * Q[0][0] - xx), 0, sh[1] - 1).astype(int), np.clip(np.round(2 * Q[0][1] - yy), 0, sh[0] - 1).astype(int)
    for ist, gde in ((rgb[Y, X], chist[Y, X]), (rgb, chist)):
        k = cv2.GaussianBlur(cv2.erode(gde.astype(np.uint8), np.ones((3, 3))).astype(np.float32), (0, 0), 1.5)[..., None]
        zer = zer * (1 - k) + ist * k
    al = qa
    if bE:
        ba = maska(sh, bE, 0.8)
        bel = np.median(rgb[B & (cv2.erode(B.astype(np.uint8), np.ones((3, 3))) > 0)], 0) if B.sum() > 60 else np.array([250, 250, 248])
        zer = zer * (1 - ba[..., None]) + np.maximum(bel, 236) * ba[..., None]
        al = np.maximum(qa, ba)
    return dict(x0=x0, y0=y0, bz=bz, m=m[..., 0], zr=zer, al=al, E=E, Q=Q, bE=bE, sd=sd, tol=tol, vek=vek, F=F, shozh=shozh, zakr=zakr)


def zrachok(P, E):
    """овал зрачка по точкам его видимого края"""
    m0, m1 = sorted(E[1])
    if len(P) < 21:
        return None
    return oval(P, lambda q: max(q[1]) < m1 * 0.9 and m0 * 0.22 < min(q[1]) < m0 * 0.95 and min(q[1]) / max(q[1]) > 0.36)


def blik_oval(B, sd, s0, tochka=None):
    """круглый блик по видимой части; tochka — если он слился с отсветом рядом: берём круг, который помещается вокруг неё"""
    c = max(cv2.findContours(B.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0].astype(np.float32)
    q = c[sd[c[:, 1].astype(int), c[:, 0].astype(int)] > 3.5]
    o = oval(q, lambda t: max(t[1]) < s0 * 0.5 and min(t[1]) / max(t[1]) > 0.66 and min(t[1]) > 5, 1.6, 250, 7) if len(q) > 12 else None
    if tochka:
        x, y = int(tochka[0]), int(tochka[1])
        q = cv2.distanceTransform(B.astype(np.uint8), cv2.DIST_L2, 5)[y - 9 : y + 10, x - 9 : x + 10]
        r, (b, a) = q.max(), np.unravel_index(q.argmax(), q.shape)
        if B.sum() > 1.5 * np.pi * r * r:
            o = ((float(x - 9 + a), float(y - 9 + b)), (2.06 * r, 2.06 * r), 0.0)
    if o is None:
        (x, y), r = cv2.minEnclosingCircle(c)
        o = ((x, y), (1.9 * r, 1.9 * r), 0.0)
    return o


def zakryt(a, bz, r, glaza, niz=None, skladka=0.056, brov=None):
    """закрытый глаз: на месте глаза с контуром — та же шерсть, что вокруг (цвет и мазки); всё остальное — рисунок как есть,
    поэтому при моргании не пропадают нос, брови и полоски. Линия века у прикрытого глаза остаётся целиком — это бровь или складка.
    a — рисунок, bz — он же с чистыми глазами без зрачков, glaza — места всех глаз, niz — ниже этой строки предмет перед мордой,
    skladka — до какой толщины (в долях глаза) линия у глаза считается складкой, а не бровью.
    Отдаёт готовый вырез"""
    h, w = r['sd'].shape
    s = np.s_[r['y0'] : r['y0'] + h, r['x0'] : r['x0'] + w]
    A, rgb, s0 = a[s], a[s][..., :3].astype(np.float32), max(r['E'][1]) / 2
    sd, tol, vek = r['sd'], np.minimum(r['tol'], 0.16 * s0), r['vek']
    mozhno = vek > -1.5
    if niz:
        mozhno &= (np.arange(h)[:, None] + r['y0']) < niz
    if brov:
        X = np.arange(w) + r['x0']
        y = np.interp(X, *np.array(brov, np.float64).T, left=-1e4, right=-1e4)
        mozhno &= np.arange(h)[:, None] + r['y0'] > y[None] + 1
    M = (cv2.GaussianBlur(sd + tol, (0, 0), 1.5) > -2.5) & mozhno
    L, u, v = lab(A)
    d = cv2.distanceTransform((~M).astype(np.uint8), cv2.DIST_L2, 5)
    zn = (d > 1) & (d < 0.75 * s0) & (A[..., 3] > 250) & ~glaza[s]
    for por in (20, 13):  # шерсть — то, чего вокруг глаза больше всего: без туши, полосок, носа и белого
        m = [np.median(q[zn]) for q in (L, u, v)]
        zn &= (np.abs(L - m[0]) < por) & (np.hypot(u - m[1], v - m[2]) < por)
    zn = cv2.morphologyEx(zn.astype(np.uint8), cv2.MORPH_OPEN, KRUG(5)) > 0
    # складки и усики туши, приросшие к контуру глаза, уходят вместе с ним; длинные линии рядом (нос, край головы, полоски) — нет
    ryzh = cv2.dilate(((u > 12) & (v > 20) & (L > 42)).astype(np.uint8), KRUG(9)) > 0
    n, l_ = cv2.connectedComponents(((L < m[0] - 9) & ~M & mozhno & (d < 0.8 * s0)).astype(np.uint8))
    for i in range(1, n):
        q = l_ == i
        if d[q].min() < 3:
            tolsh = cv2.distanceTransform(q.astype(np.uint8), cv2.DIST_L2, 5).max() / s0  # бровь толще складки — она остаётся
            M |= q & ((d < 0.06 * s0) | (d[q].max() < 0.62 * s0 and ryzh[q].mean() < 0.08 and tolsh < skladka))
    M = cv2.dilate(M.astype(np.uint8), KRUG(5)) * mozhno.astype(np.uint8)
    f = rovno(rgb, zn.astype(np.float32), ((0, 0), (160 * s0 / 100, 160 * s0 / 100), 0))
    hf = np.where(zn[..., None], rgb - rovno(rgb, zn.astype(np.float32), ((0, 0), (0.6 * s0, 0.6 * s0), 0)), 0)
    q = 3 * hf[zn].std(0)
    krug = cv2.distanceTransform(1 - M, cv2.DIST_L2, 5)
    dyra = krug < 0.17 * s0
    f = np.clip(f + faktura(np.clip(hf, -q, q), zn & (krug > 3), dyra), 0, 255)
    # нарисованная вокруг глаза тень сходит на нет плавно, иначе от глаза остаётся кольцо
    t = np.clip((0.16 * s0 - krug) / (0.13 * s0), 0, 1) * cv2.GaussianBlur((zn & mozhno).astype(np.float32), (0, 0), 1.5)
    m = np.clip(np.maximum(cv2.GaussianBlur(M.astype(np.float32), (0, 0), 1.2), t), 0, 1)
    # линия века — сплошная тушь до самого низа, без зелёной каймы от открытого глаза
    k = ((vek <= -1.5) & (sd > -3)).astype(np.float32)
    k = (cv2.GaussianBlur(cv2.dilate(k, np.ones((3, 3))), (0, 0), 0.8) * (vek < 1))[..., None]
    f = (bz[s][..., :3] * (1 - m[..., None]) + f * m[..., None]) * (1 - k) + np.array([15, 13, 12], np.float32) * k
    return f


def kraj(sd, x0, y0, za=1.0):
    """край радужки ломаной линией — по нему движок обрезает зрачок; za — на сколько точек заходит под тушь"""
    q = cv2.resize(cv2.GaussianBlur(sd, (0, 0), 1.5), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    c = max(cv2.findContours((q > -za).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    c = cv2.approxPolyDP(c, 1.3, True)[:, 0].astype(np.float64)
    return [[round(float((x + 0.5) / 4 - 0.5 + x0), 1), round(float((y + 0.5) / 4 - 0.5 + y0), 1)] for x, y in c]


def ramka(E, x0, y0):
    """овал cv2 → [x, y, rx, ry, угол]: rx — та ось, что ближе к горизонтали"""
    (x, y), (a, b), t = E
    t = (t + 90) % 180 - 90
    if abs(t) > 45:
        a, b, t = b, a, t - 90 * np.sign(t)
    return [round(float(v), 3) for v in (x + x0, y + y0, a / 2, b / 2, np.radians(t))]


def kolco(bz, zv, r, t):
    """контур глаза — ровная линия толщиной t вокруг радужки; дальше — та же шерсть, что у закрытого глаза"""
    sd = cv2.GaussianBlur(r['sd'], (0, 0), 1.2)
    w, v = np.clip(sd + t + 0.5, 0, 1)[..., None], np.clip(0.5 - sd, 0, 1)[..., None]
    return bz * (1 - v) + (zv * (1 - w) + np.array([15, 13, 12], np.float32) * w) * v


def so_zrachkom(bz, zr, R):
    """сам рисунок: чистые глаза и зрачок на своём месте. Прежний глаз не остаётся нигде — ни второго блика, ни обрезка зрачка"""
    o = bz.copy()
    for s, r in R:
        k = (zr[s][..., 3] / 255 * np.clip(cv2.GaussianBlur(r['sd'], (0, 0), 1.5) + 1.5, 0, 1))[..., None]
        o[s][..., :3] = (o[s][..., :3] * (1 - k) + zr[s][..., :3] * k).round().astype(np.uint8)
    return o


def kot(n):
    """слои кота n: сам рисунок, _bz — глаза без зрачков, zr_ — зрачки, zv_ — глаза закрыты; и рамки его глаз"""
    N, Z = chitat('nabor.json'), NOVYE | chitat('zrachki.json')
    a = sloy(n, N)
    star = sloy('zr_' + n, N)[..., 3] if 'zr_' + n in N else None
    bz, zr, g, R = a.copy(), np.zeros_like(a), [], []
    vse = np.zeros(a.shape[:2], bool)
    for i, e in enumerate(Z[n]):
        r = glaz(a, e, star, VEKO.get(n, (None,) * 9)[i], BLIK.get(n, (None,) * 9)[i], TEN.get(n, 0), VEKO_T.get(n))
        if n in KOLCO:  # бугорки на краю радужки — от той же грубой обводки
            r['sd'] = znak(cv2.morphologyEx((r['sd'] > 0).astype(np.uint8), cv2.MORPH_OPEN, KRUG(61))).astype(np.float32)
        h, w = r['al'].shape
        s = np.s_[r['y0'] : r['y0'] + h, r['x0'] : r['x0'] + w]
        # соседний глаз в вырезке не трогаем: пишем только то, что перерисовано
        bz[s][..., :3] = np.where(r['m'][..., None] > 0, r['bz'], bz[s][..., :3]).round().astype(np.uint8)
        k = r['al'] > zr[s][..., 3] / 255
        zr[s][k] = np.dstack([r['zr'], r['al'] * 255]).round().astype(np.uint8)[k]
        g.append([*ramka(r['E'], r['x0'], r['y0']), kraj(r['sd'], r['x0'], r['y0'])])
        vse[s] |= r['sd'] > -np.minimum(r['tol'], 0.16 * max(r['E'][1]) / 2) - 4
        R.append((s, r))
    zv = bz.copy()
    net = (None,) * len(R)
    for (s, r), niz, brov in zip(R, NIZ.get(n, net), BROV.get(n, net), strict=True):
        zv[s][..., :3] = zakryt(a, zv, r, vse, niz, SKLADKA.get(n, 0.056), brov).round().astype(np.uint8)
    for s, r in R if n in KOLCO else ():
        bz[s][..., :3] = kolco(bz[s][..., :3], zv[s][..., :3], r, KOLCO[n]).round().astype(np.uint8)
    return so_zrachkom(bz, zr, R), bz, zr, zv, g


def _odin(q):
    n, T = q
    im, bz, zr, zv, g = kot(n)
    for s, b in ((n, im), (n + '_bz', bz), ('zr_' + n, zr), ('zv_' + n, zv)):
        Image.fromarray(b).save(os.path.join(T, s + '.png'), compress_level=1)
    return n, g


def netronutye():
    """Каждый шаг начинает с нетронутых вырезок. Без них он взял бы слой из набора, где тот уже правлен, и правка легла бы
    поверх правки: вторая линия рядом с первой, съеденная по контуру краска."""
    if os.path.abspath(ISH) == D:
        f = os.path.basename(sys.argv[0])
        raise SystemExit(f'{f}: нужны нетронутые вырезки. Весь путь — python3 library/nabor/zanovo.py ПАПКА; потом один шаг '
                         'отдельно — с NABOR_ISH=ПАПКА/ish, а SLOI — папка предыдущего шага')


def main():
    netronutye()
    T = os.path.abspath(sys.argv[1])
    os.makedirs(T, exist_ok=True)
    N, Z = chitat('nabor.json'), NOVYE | chitat('zrachki.json')
    L = sys.argv[2:] or [n for n in Z if n in N and n not in SVOI]
    with ProcessPoolExecutor(4) as ex:
        for n, g in ex.map(_odin, [(n, T) for n in L]):
            Z[n] = g
    with open(os.path.join(T, 'zrachki.json'), 'w', encoding='utf-8') as h:
        h.write('{\n' + ',\n'.join(f'"{k}":{json.dumps(v, separators=(",", ":"))}' for k, v in Z.items()) + '\n}\n')
    with open(os.path.join(T, 'spisok.json'), 'w', encoding='utf-8') as h:
        # остальные слои хранятся заплатками к самому рисунку
        S = [s for n in L for s in (n, n + '_bz', 'zr_' + n, 'zv_' + n)]
        json.dump([{'s': s, 'f': os.path.join(T, s + '.png')} for s in S], h)
    print('глаз готово:', len(L), 'котов')


if __name__ == '__main__':
    main()
