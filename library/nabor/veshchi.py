"""Предметы: край там, где вещь вырезали грубо, — по картинке или по её же линии тушью.

python3 library/nabor/veshchi.py ПАПКА [имя…]      исправленные слои в PNG и spisok.json
"""

import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import kraya as K  # noqa: E402
import ogonek as O  # noqa: E402
from glaza import faktura  # noqa: E402
from kontur import zerno  # noqa: E402
from kukla import shtrih  # noqa: E402

CHERN = np.array([27, 23, 22], np.float32)
KORICHN = np.array([52, 30, 18], np.float32)
VOLOS = np.array([30, 20, 17], np.float32)
# z_park: камень-двойник и соринки
KAMEN = [[2060, 1775], [2280, 1775], [2285, 1850], [2050, 1850]]
SORINKI = (
    [[2362, 1096], [2392, 1096], [2392, 1128], [2362, 1128]],
    [[1846, 1598], [1894, 1598], [1894, 1626], [1846, 1626]],
    [[1704, 1604], [1850, 1604], [1850, 1630], [1704, 1630]],
)


def pol(a, P):
    return O.poligon(*a.shape[:2], P)


def svetl(a):
    return K.v_lab(a[..., :3])[..., 0]


def prosvet(a, P, t0=34.0, t1=74.0):
    """просвет между линиями тушью: светлое внутри P прозрачно, тушь остаётся с мягким краем"""
    L, m = svetl(a), pol(a, P)
    k = np.clip((L - t0) / (t1 - t0), 0, 1) * m
    tush = (k < 0.05) & (a[..., 3] > 240)
    c = K.rasti(a[..., :3], tush)
    z = np.clip(m * 4, 0, 1)[..., None] * (k > 0.02)[..., None]
    return np.dstack([a[..., :3] * (1 - z) + c * z, a[..., 3] * (1 - k)])


def ubrat(a, P):
    a = a.copy()
    a[..., 3] *= 1 - pol(a, P)
    return a


def s_kartinki(n, a, P, obl, bum=9.0):
    """кусок P заново с картинки, в цвете слоя (цвет подобран по области obl); бумага снаружи контура прозрачна"""
    h, w = a.shape[:2]
    u, net = K.ishod(n, h, w)
    x0, y0, x1, y1 = obl
    t = np.zeros((h, w), bool)
    t[y0:y1, x0:x1] = True
    t &= (cv2.erode((a[..., 3] > 250).astype(np.uint8), np.ones((9, 9))) > 0) & ~net
    X, Y = np.c_[u[t], np.ones(t.sum())], a[t][:, :3]
    for _ in range(4):
        M = np.linalg.lstsq(X, Y, rcond=None)[0]
        o = np.abs(X @ M - Y).max(1)
        g = o < max(6, np.median(o) * 2.5)
        X, Y = X[g], Y[g]
    c = np.clip(np.dstack([u, np.ones((h, w))]) @ M, 0, 255).astype(np.float32)
    L, m = svetl(u), pol(a, P)
    Lb = np.percentile(L[(m > 0.5)], 97)
    nar = (m < 0.5) & (a[..., 3] < 128)
    k_, l_, _, _ = K.chasti(((L > Lb - bum) & (m >= 0.5)) | nar, 4)
    sn = np.zeros(k_, bool)
    sn[np.unique(l_[nar])] = True
    sn[0] = False
    V = sn[l_]
    # за границей куска край слоя прежний: на стыке с непрозрачным шва нет
    al = cv2.GaussianBlur(np.where(m < 0.5, a[..., 3] / 255, 1 - V).astype(np.float32), (0, 0), 0.8)
    al = np.where(V, np.minimum(al, np.clip((Lb - 2 - L) / 30, 0, 1)), np.maximum(al, 0.0))
    c = K.rasti(c, ~V & (K.dal(V) > 1.5))
    z = m[..., None]
    return np.dstack([a[..., :3] * (1 - z) + c * z, a[..., 3] * (1 - m) + al * 255 * m])


def karandash(n):
    """корпус доходит до резного края дерева: между ними были три прозрачных клина"""
    a = O.chitat(n)
    d, s = a[1179:1210].copy(), a[1147:1178][::-1].copy()
    # полоски граней кончаются раньше: в клиньях только цвет самой грани
    for x0, x1, xc in ((90, 102, 84), (138, 153, 130)):
        s[:, x0:x1] = s[:, [xc]]
    vn = np.zeros(d.shape[:2], bool)
    vn[:, 66:178] = True
    k = (1 - d[..., 3:] / 255) * vn[..., None]
    a[1179:1210] = np.dstack([d[..., :3] * (1 - k) + s[..., :3] * k, np.where(vn, 255, d[..., 3])])
    return a


def polka(n):
    a = O.chitat(n)
    # моя прежняя чёрная черта по правому краю нижней полки: край — тонкая линия доски с картинки
    a = ubrat(a, [[707.5, 380.5], [717, 380.5], [717, 386.5], [730, 386.5], [730, 672], [707.5, 672]])
    a[476:494, 696:708] = a[456:474, 696:708]
    a = ubrat(a, [[941, 144], [960, 144], [960, 174], [941, 174]])
    return s_kartinki(n, a, [[948, 140], [1108, 140], [1108, 327], [948, 327]], (800, 140, 1000, 325))


def stupeni(n):
    a = O.chitat(n)
    a = prosvet(a, [[984, 482], [1003, 482], [1003, 588], [984, 590.5]])
    a = ubrat(a, [[984, 480.5], [995, 480.5], [995, 585], [984, 588.5]])
    # левый конец второй доски и стенка под ней были отрезаны ровно, а верх первой обведён толстой прямой: всё с картинки
    dosk = (620, 600, 1000, 840)
    a = s_kartinki(n, a, [[566, 590], [680, 590], [680, 806], [566, 806]], dosk)
    a = ubrat(a, [[104, 780], [594, 780], [594, 811], [552, 812], [420, 816], [300, 820], [255, 821], [176, 840], [104, 863]])
    a = s_kartinki(n, a, [[104, 810], [292, 800], [292, 825], [256, 825.5], [236, 829], [216, 835], [176, 845], [104, 869]], dosk)
    a = s_kartinki(n, a, [[556, 800], [612, 800], [612, 846], [596, 846], [596, 818], [556, 818]], dosk)
    return shtrih(a, [[286, 821], [380, 818], [450, 816], [520, 813.5], [562, 812.5]], [[0, 6], [0.5, 6.5], [1, 6]], 7, CHERN)


def zerkalo(n):
    return prosvet(O.chitat(n), [[1171, 1138], [1251, 1523], [1145, 1521]])


def urna(n):
    """бугорок на контуре у дна"""
    a = O.chitat(n)
    return ubrat(a, [[112, 823], [123, 829.5], [141, 838.5], [160, 844.5], [180, 851], [180, 862], [112, 862]])


def nout(n):
    """контур у шарнира шёл буграми и разрывами"""
    a = O.chitat(n)
    P = [[330, 520], [474, 430], [478.5, 440], [467, 480], [457, 508], [447, 538], [436, 545.5], [400, 548.5], [372, 551], [330, 556.5]]
    Q = [[322, 557], [352, 554], [400, 549.5], [442, 545], [453, 524], [463, 497], [471.5, 470], [480.5, 431]]
    return shtrih(ubrat(a, P), Q, [[0, 2], [0.28, 5.5], [0.5, 8], [1, 8.5]], 5, CHERN)


def kruzhok(R, fon, galstuk=False, kolco=0.085):
    """аватарка: мордочка нашей куклы в круге радиуса R — крупная, целая, с ушами; считается вчетверо крупнее и ужимается"""
    K4, r = 4, R * 4
    S = int(2 * r + 8 * K4)
    c0, T = S / 2, os.environ.get('SLOI')
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    d = np.hypot(x - c0, y - c0)
    o = np.array(fon, np.float32) + zerno(S, S, 7, 1.1)
    # голова и плечи куклы: середина лица — в середине круга
    k = 1.52 * r / 1460
    M = np.float32([[k, 0, c0 - 1075 * k], [0, k, c0 - 772 * k]])
    for n in ('kot_ved_t', 'kot_ved'):
        a = O.chitat(n, T)
        a[..., :3] *= a[..., 3:] / 255
        # ужимаем в два шага: мелкие шерстинки не рябят
        b = cv2.resize(a, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        b = cv2.warpAffine(b, M @ np.diag([2, 2, 1]).astype(np.float32), (S, S), flags=cv2.INTER_AREA)
        o = o * (1 - b[..., 3:] / 255) + b[..., :3]
    q = np.dstack([o, np.clip(r + 0.5 - d, 0, 1) * 255]).astype(np.float32)
    if galstuk:
        krasn, tu = np.array([226, 74, 68], np.float32), 0.05 * r
        uz = [[-0.15, 0.6], [0.15, 0.6], [0.1, 0.79], [-0.1, 0.79]]
        hv = [[-0.1, 0.79], [0.1, 0.79], [0.24, 1.14], [0, 1.33], [-0.24, 1.14]]
        q = cv2.copyMakeBorder(q, 0, int(0.42 * r), 0, 0, cv2.BORDER_CONSTANT)
    # кольцо тушью: рука ведёт его почти ровно, толщина чуть гуляет
    u = np.arctan2(y - c0, x - c0)
    nar, vnu = (r * (1 + 0.005 * np.sin(3 * u + 1)), r * (1 - kolco + 0.007 * np.sin(2 * u + 0.5) + 0.003 * np.sin(5 * u)))
    m = (np.clip(nar + 0.5 - d, 0, 1) * np.clip(d - vnu + 0.5, 0, 1))[..., None]
    q[:S, :, :3] = q[:S, :, :3] * (1 - m) + CHERN * m
    q[:S, :, 3] = np.clip(nar + 0.5 - d, 0, 1) * 255
    if galstuk:
        for P in (uz, hv):
            P = [[c0 + a * r, c0 + b * r] for a, b in P]
            m = pol(q, P)[..., None]
            q = np.dstack([q[..., :3] * (1 - m) + krasn * m, np.maximum(q[..., 3:], m * 255)]).astype(np.float32)
            for a, b in zip(P, P[1:] + P[:1], strict=True):
                q = shtrih(q, [a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], b], [[0, tu], [1, tu]], 5, CHERN)
    q[..., :3] *= q[..., 3:] / 255
    q = cv2.resize(q, (q.shape[1] // K4, q.shape[0] // K4), interpolation=cv2.INTER_AREA)
    q[..., :3] = np.where(q[..., 3:] > 0.5, q[..., :3] * 255 / np.maximum(q[..., 3:], 0.5), 0)
    return q


def avatarka(n):
    return kruzhok(200, (255, 217, 160))


def akkaunt(n):
    """карточка «Я обычный» / «Я рабочий»: вместо котика из треугольников — лицо нашей куклы"""
    a = O.chitat(n)
    rab = n == 'te_akk1'
    q = kruzhok(112, (164, 203, 240) if rab else (255, 217, 160), rab)
    h, w = q.shape[:2]
    x, y = 185 - w // 2, 179 - w // 2
    t = a[y : y + h, x : x + w]
    al = q[..., 3:] / 255
    t[..., :3] = t[..., :3] * (1 - al) + q[..., :3] * al
    return a


def zakras(a, P, tus=None, seed=3, iz=None):
    """место P — краской и зерном того, что вокруг (или только внутри iz): ни следа старого пятна, ни ровной заливки.
    tus — светлее чего краска, а не линия"""
    a, h, w = a.copy(), *a.shape[:2]
    m = P if np.shape(P) == (h, w) else pol(a, P)  # P — точки контура или готовая маска
    Y, X = np.nonzero(m > 0.02)
    x0, y0, x1, y1 = max(0, X.min() - 70), max(0, Y.min() - 70), min(w, X.max() + 71), min(h, Y.max() + 71)
    q = np.s_[y0:y1, x0:x1]
    c, mm, L = a[q][..., :3], m[q], svetl(a[q])
    d = cv2.dilate((mm > 0.02).astype(np.uint8), K.KRUG(5)) > 0
    ryad = (a[q][..., 3] > 250) & ~d & (L > (38 if tus is None else tus))
    if iz:
        ryad &= pol(a, iz)[q] > 0.5
    bl = ryad & (K.dal(d) < 24)
    v = np.median(L[bl if bl.sum() > 40 else ryad])
    ryad = cv2.erode((ryad & (np.abs(L - v) < 14)).astype(np.uint8), np.ones((3, 3))) > 0
    t = K.ton(c, ryad)
    hf = np.where(ryad[..., None], c - t, 0)
    lim = 2.2 * hf[ryad].std(0)
    o = t + faktura(np.clip(hf, -lim, lim), ryad, d, seed)
    al = np.maximum(a[q][..., 3], 255 * mm * (a[q][..., 3] > 0))
    a[q] = np.dstack([c * (1 - mm[..., None]) + np.clip(o, 0, 255) * mm[..., None], al])
    return a


def kajma(a, por=42):
    """всё, что снаружи контура тушью, — чужой фон: убирается от прозрачного до самой линии"""
    L, al = svetl(a), a[..., 3]
    M = np.pad((L > por) | (al < 128), 1, constant_values=True)
    k, l_, _, _ = K.chasti(M, 4)
    sn = np.zeros(k, bool)
    sn[np.unique(l_[np.pad(al < 20, 1, constant_values=True) & M])] = True
    sn[0] = False
    V = sn[l_][1:-1, 1:-1]
    c = K.rasti(a[..., :3], ~V & (al > 128))
    return np.dstack([c, np.minimum(al, 255 * cv2.GaussianBlur((~V).astype(np.float32), (0, 0), 0.7))])


def lisa(n):
    """на картинке у лисы два носа: остаётся тот, что над ртом, кончик морды — просто щека"""
    a = zakras(O.chitat(n), [[138, 104], [143, 99], [150, 97.5], [155, 100], [155, 106], [152, 112], [145, 112], [139, 110]], 55)
    Q = [[139, 93.5], [147, 94.6], [153.3, 98.5], [155.4, 104.5], [154, 109.8], [151.8, 114]]
    return shtrih(a, Q, [[0, 2.6], [0.5, 3.4], [1, 2.6]], 3, KORICHN, 0.9)


def nosok(n):
    """розовые полоски не заезжают на контур"""
    Q = [[262, 118], [259.5, 139], [256.8, 159], [254.9, 180], [254, 200], [254.2, 220], [257.6, 240]]
    return shtrih(O.chitat(n), Q, [[0, 13], [0.15, 14.6], [0.85, 15], [1, 13]], 5, CHERN)


def volosy(n):
    """светлая дырка в пряди у уха"""
    P = [[662, 339], [664, 330], [668, 320], [672, 315], [676, 317], [678.5, 328], [678.5, 337], [672, 341], [665, 342]]
    a = zakras(O.chitat(n), P, 12)
    return shtrih(a, [[652, 347], [660, 345.5], [669, 343], [676, 339.5], [683, 335]], [[0, 2.5], [0.5, 4.2], [1, 2.5]], 3, VOLOS, 0.9)


def telefon_na_stole(n):
    """у телефона на парте верхний край был стёрт краской стола"""
    a, t = O.chitat(n), O.chitat('um_0')
    korp = [[272, 318], [300, 300], [318, 306], [336, 302], [330, 310], [308, 324], [280, 322]]
    t = zakras(t, [[299.5, 294.2], [304, 290.4], [309, 289.6], [321, 292.4], [321, 294.6], [304.5, 294.4], [300.5, 296]], 45, iz=korp)
    t = shtrih(t, [[297, 294.4], [302, 291.2], [307.5, 289.4], [314, 290.4], [323, 292.6]], [[0, 1.8], [0.3, 2.3], [1, 2]], 3, CHERN, 0.8)
    # свитер перекрашивали вместе с кусочком телефона: телефон у всех один
    m = pol(a, [[262, 318], [300, 290], [308, 286.5], [345, 294], [349, 302], [340, 312], [312, 334], [300, 334], [264, 326]])[..., None]
    return a * (1 - m) + t * m


def ruka_s_karandashom(n):
    """кайма чужого фона вокруг руки и обрывки линий на её краю"""
    a = ubrat(kajma(O.chitat(n)), [[285, 201], [300, 205], [297, 213], [291, 210.6], [284, 207]])
    for P in (
        [[159.8, 45.5], [167, 45.5], [171, 56], [165.5, 55.5], [162.3, 49.5]],
        [[183.2, 92], [190, 92], [190, 99], [186, 99]],
        [[143, 152], [154, 152], [154, 157.2], [148, 155.8], [143, 155]],
        [[101, 29], [105.6, 29], [107, 34], [101, 34]],
        [[341.5, 305], [338, 314], [335.2, 322], [333, 331], [331.2, 341], [329.9, 350], [328.8, 360], [350, 360], [350, 305]],
    ):
        a = ubrat(a, P)
    return a


def most(n):
    """под мостом у левой опоры тень обрывалась белым: там лежала доска. Тень продолжается тем же цветом и зерном, край мягкий"""
    a = O.chitat(n)
    c, L = a[..., :3], svetl(a)
    P = [[170, 1660], [230, 1622], [330, 1602], [520, 1606], [640, 1590], [800, 1570], [1000, 1560], [1300, 1575], [1420, 1600]]
    P += [[1420, 1770], [1300, 1772], [1000, 1752], [760, 1742], [560, 1735], [400, 1728], [280, 1714], [200, 1696]]
    x0, y0, w, h = 150, 1540, 1290, 260
    q, r = np.s_[y0 : y0 + h, x0 : x0 + w], np.s_[1620:1700, 1450:2150]
    ten = np.median(c[r].reshape(-1, 3), 0)
    zer = c[r] - cv2.GaussianBlur(c[r], (0, 0), 12)
    zer = np.tile(np.vstack([zer, zer[::-1]]), (2, 2, 1))[:h, :w]
    m = cv2.GaussianBlur(pol(a, P), (0, 0), 7)[q]
    # кладём только на пустую бумагу: где тень уже есть, она своя
    g = cv2.GaussianBlur(L, (0, 0), 8)[q]
    lt = float(np.median(L[r]))
    pusto = np.clip((g - lt) / max(1.0, 99 - lt), 0, 1) * (cv2.erode((L[q] > 86).astype(np.uint8), K.KRUG(7)) > 0)
    k = (m * cv2.GaussianBlur(pusto.astype(np.float32), (0, 0), 2))[..., None]
    c[q] = c[q] * (1 - k) + np.clip(ten + zer, 0, 255) * k
    return a


def kotenok(n):
    """белый кот из телевизора: на картинке живот заслоняли волны, и на нём осталась синяя заплата"""
    V = [[113, 176], [120, 168], [131, 165], [144, 168], [158, 165], [172, 164], [190, 167], [209, 170], [206, 176], [196, 184]]
    a = zakras(O.chitat(n), [*V, [184, 191], [172, 195.5], [158, 199.5], [140, 201], [126, 196.5], [119, 187]], 70)
    return shtrih(a, [[125, 199], [140, 203.5], [158, 203], [174, 199]], [[0, 1.5], [0.3, 4], [0.7, 4.2], [1, 4.5]], 3, CHERN, 0.9)


def stena56(n):
    """стена за хвостом: вставка с прямыми швами и жирный штрих вместо края доски"""
    a = O.chitat(n, os.environ.get('SLOI'))
    st = [[446, 962], [520, 948], [620, 944], [704, 944], [704, 1056], [640, 1060], [612, 1050], [500, 1048], [446, 1060]]
    V = [[490, 945], [530, 938], [570, 934], [634, 932], [634, 946], [616, 956], [616, 1038], [560, 1036], [498, 1042], [498, 956]]
    a = zakras(a, V, 60, iz=st)
    a = zakras(a, [[490, 937], [530, 932], [570, 928], [630, 926], [630, 931], [570, 934], [530, 938], [490, 943]], 84)
    V = [[486, 942.5], [506, 940], [530, 937], [560, 934], [600, 932.3], [640, 931.6]]
    a = shtrih(a, V, [[0, 4.5], [0.3, 5.5], [0.7, 5], [1, 4.5]], 5, CHERN)
    a = zakras(a, [[598, 896], [622, 896], [622, 924], [598, 924]], 86)  # обрубок снятого огонька
    return shcheka56(a)


def shcheka56(a):
    """правая щека: оттиск букв на нижней полоске, её конец за краем морды, белые соринки у полосок"""
    mebel, telo = [[1452, 1112], [1500, 1127], [1500, 1150], [1454, 1137]], [[1366, 1106], [1412, 1117], [1412, 1130], [1368, 1118]]
    a = zakras(a, [[1441.6, 1121], [1451, 1123], [1451, 1141], [1435, 1138], [1439, 1131], [1441.6, 1126]], 45, iz=mebel)
    a = zakras(a, [[1417, 1119.5], [1430, 1123], [1438, 1126], [1434, 1138], [1417, 1133.5]], 40, iz=telo)
    V = [[1440.3, 1110], [1441.2, 1119], [1440.6, 1126], [1437.5, 1133], [1432, 1141]]
    a = shtrih(a, V, [[0, 1.5], [0.5, 2], [1, 1.5]], 5, CHERN, 0.9)
    for P, tus, iz in (
        ([[1426, 1081.6], [1443, 1076.4], [1456, 1075.2], [1457, 1081], [1440, 1083]], 22,
         [[1440, 1084], [1464, 1080], [1450, 1094], [1440, 1094]]),
        ([[1472.5, 1058], [1502, 1062], [1502, 1068], [1472.5, 1068]], 45, [[1475, 1044], [1502, 1048], [1502, 1060], [1475, 1057]]),
        ([[1473, 1074.5], [1483, 1074.5], [1483, 1082], [1473, 1082]], 45, [[1472, 1082], [1500, 1078], [1500, 1095], [1472, 1095]]),
        ([[843, 1117], [862, 1117], [862, 1127], [843, 1127]], 22, None),
    ):
        a = zakras(a, P, tus, iz=iz)
    return a


# z_nbt: где на груди стояли отдельные штрихи и какие пряди рисуются вместо них
STEZHKI = (
    (924, 1095, 966, 1128), (978, 1112, 1011, 1147), (1033, 1122, 1054, 1157), (1073, 1125, 1104, 1162), (1127, 1125, 1140, 1154),
    (1158, 1121, 1186, 1158), (1204, 1114, 1224, 1149), (1085, 1228, 1098, 1254), (1136, 1211, 1149, 1236),
)
PRYADI = (
    ([[922, 1096], [938, 1106], [962, 1114]], 2.6), ([[950, 1105], [968, 1118], [996, 1127]], 2.5),
    ([[986, 1119], [1005, 1131], [1034, 1137]], 2.4), ([[1024, 1130], [1044, 1140], [1074, 1142]], 2.2),
    ([[1232, 1101], [1214, 1113], [1190, 1119]], 2.3), ([[1200, 1112], [1182, 1125], [1154, 1132]], 2.4),
    ([[1164, 1125], [1144, 1136], [1114, 1140]], 2.2),
)


def grud(n):
    """грудь под телефоном: на месте снятого телефона штрихи стояли в ряд, как стежки; низ морды — пряди внахлёст, как на щеке"""
    a = O.chitat(n, os.environ.get('SLOI'))
    for x0, y0, x1, y1 in STEZHKI:
        L, m = svetl(a)[y0:y1, x0:x1], np.zeros(a.shape[:2], np.float32)
        m[y0:y1, x0:x1] = cv2.dilate((L < np.median(L) - 7).astype(np.uint8), K.KRUG(7))
        a = zakras(a, cv2.GaussianBlur(m, (0, 0), 1.2), 20)
    for j, (P, w) in enumerate(PRYADI):
        a = shtrih(a, P, [[0, 0.5], [0.45, w], [1, 0.4]], 20 + j, CHERN, 0.8)
    return a


def kusok(a, x0, x1, y0, y1, sd, dy):
    """столбцы x0…x1 — кусок на sd правее; dy — на сколько его опустить у левого и правого края"""
    X, Y = np.arange(x0, x1), np.arange(y0, y1)
    gx, gy = np.meshgrid(X + sd, Y)
    o = cv2.remap(a, gx.astype(np.float32), (gy - np.interp(X, [x0, x1], dy)[None]).astype(np.float32), cv2.INTER_LINEAR)
    k = np.minimum(np.clip((X - x0) / 20, 0, 1), np.clip((x1 - 1 - X) / 20, 0, 1))[None, :, None]
    k = k * np.minimum(np.clip((Y - y0) / 20, 0, 1), np.clip((y1 - 1 - Y) / 20, 0, 1))[:, None, None]
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - k) + o * k
    return a


def park(n):
    """следы достроенного фона на дорожке и в небе: зеркальный кустик, камень-двойник, соринки"""
    a = O.chitat(n)
    # край дорожки ведётся дальше куском справа: там он чистый и идёт с тем же уклоном
    a = kusok(a, 2205, 2365, 1560, 1760, 125, (4, 3))
    a = kusok(a, 1990, 2265, 1560, 1760, 335, (14, 5))
    for P in (KAMEN, *SORINKI):
        a = zakras(a, P, 60)
    return a


RUK = (930, -190, 1790, 770)  # r_rukav: место на листе руки — x, y, ширина, высота (столько же в zhivoy/detali.js)
RUK_V = [[930, 23.5], [960, 10], [1010, -12], [1100, -45], [1300, -80], [1700, -112], [2200, -140], [2740, -162]]
RUK_N = [[930, 364.5], [960, 364], [1010, 355], [1100, 360], [1300, 388], [1700, 440], [2200, 500], [2740, 562]]
SKLADKI = (
    [[1066, 350], [1122, 312], [1172, 262], [1190, 214]],
    [[1330, -76], [1322, -10], [1350, 58]],
    [[1424, 396], [1500, 346], [1548, 270], [1556, 196]],
    [[1496, -92], [1470, -20], [1476, 20]],
    [[1880, -118], [1836, -20], [1858, 110], [1872, 150]],
    [[2040, 474], [2100, 420], [2180, 300]],
    [[2420, -146], [2390, -30], [2420, 60]],
)


def duga(P, n=40):
    """плавная линия через точки"""
    P, t = np.array([P[0], *P, P[-1]], float), np.linspace(0, 1, n, endpoint=False)[:, None]
    L = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        L.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.vstack([*L, P[-1:]]) - RUK[:2]


def tkan(k, sh, v, rng, q=62):
    """зерно ткани с картинки на полотно любого размера: куски внахлёст, без повтора и без стежков шва"""
    shov = cv2.GaussianBlur(k.mean(2), (0, 0), 1.6) < 0.935
    chis = 1 - cv2.dilate(shov.astype(np.float32), np.ones((7, 7)))[..., None]
    g = np.exp(-(((np.arange(q) - q / 2 + 0.5) / (q * 0.24)) ** 2))
    g = (g[:, None] * g[None])[..., None].astype(np.float32) ** 3
    z, w = np.full((v, sh, 3), 1e-3, np.float32), np.full((v, sh, 1), 1e-3, np.float32)
    for y in range(-q // 2, v, 17):
        for x in range(-q // 2, sh, 17):
            x_, y_ = x + int(rng.integers(-5, 6)), y + int(rng.integers(-5, 6))
            sy, sx, fl = int(rng.integers(20, k.shape[0] - 20 - q)), int(rng.integers(0, k.shape[1] - q)), int(rng.choice([-1, 1]))
            x0, y0, x1, y1 = max(0, x_), max(0, y_), min(sh, x_ + q), min(v, y_ + q)
            if x1 <= x0 or y1 <= y0:
                continue
            o = np.s_[y0 - y_ : y1 - y_, x0 - x_ : x1 - x_]
            m = (g * chis[sy : sy + q, sx : sx + q][::fl])[o] * rng.uniform(0.2, 1) ** 4
            z[y0:y1, x0:x1] += k[sy : sy + q, sx : sx + q][::fl][o] * m
            w[y0:y1, x0:x1] += m
    return z / w


def rukav(n):
    """Рукав дальше края картинки. Раньше его дорисовывал движок плоской заливкой: другой зелёный и шов у запястья (владелец: «артефакты»).
    Теперь ткань, цвет по высоте и контур — с самой картинки, первые 80 точек — она сама."""
    a, rng, (rx, ry, sh, v) = O.chitat('r_pust'), np.random.default_rng(5), RUK
    L = [duga(P) for P in (RUK_V, RUK_N)]
    for p in L:  # рука художника: линия чуть гуляет
        k = len(p) // 14 + 2
        p[:, 1] += np.interp(np.arange(len(p)), np.arange(k) * 14, rng.uniform(-1.6, 1.6, k)) * np.clip((p[:, 0] - 60) / 60, 0, 1)
    k = a[14:352, 940:1008, :3].astype(np.float32)
    c = cv2.GaussianBlur(k.mean(1, keepdims=True), (0, 0), 14, borderType=cv2.BORDER_REPLICATE)
    yy = np.arange(v)[:, None]
    ve, ni = (np.interp(np.arange(sh), p[:, 0], p[:, 1])[None] for p in L)
    t = np.clip((yy - ve) / (ni - ve), 0, 1) * (len(c) - 1)
    im = np.stack([np.interp(t, np.arange(len(c)), c[:, 0, i]) for i in range(3)], -1) * tkan(k / c, sh, v, rng)

    def shtr(P, tol):
        m, p = np.zeros((v * 2, sh * 2), np.float32), duga(P)
        for i in range(len(p) - 1):
            r = max(1, round(2 * tol * np.sin(np.pi * (i + 0.5) / (len(p) - 1)) ** 0.6))
            cv2.line(m, *(tuple(int(round(2 * q)) for q in s) for s in p[i : i + 2]), 1, r, cv2.LINE_AA)
        return cv2.resize(m, (sh, v), interpolation=cv2.INTER_AREA)

    for P in SKLADKI:
        im *= 1 - 0.13 * np.clip(cv2.GaussianBlur(shtr([[x + 16, y + 6] for x, y in P], 26), (0, 0), 11), 0, 1)[..., None]
        m = 0.72 * shtr(P, 4.5)[..., None]
        im = im * (1 - m) + np.array([78, 72, 48]) * m
    # слева — сама картинка, дальше её подхватывает ткань
    s, q = np.zeros_like(im), 1010 - rx
    s[2 - ry : 366 - ry, :q] = a[2:366, rx:1010, :3]
    m = np.clip((q - 4 - np.arange(sh)) / 26, 0, 1)[None] * np.clip((yy - ve - 12) / 14, 0, 1) * np.clip((ni - 10 - yy) / 14, 0, 1)
    im = im * (1 - m[..., None]) + s * m[..., None]
    al, kn = np.zeros((v * 4, sh * 4), np.uint8), np.zeros((v * 4, sh * 4), np.uint8)
    cv2.fillPoly(al, [np.round(np.vstack([L[0], L[1][::-1]]) * 4).astype(np.int32)], 255)
    cv2.polylines(kn, [np.round(p * 4).astype(np.int32) for p in L], False, 255, 38, cv2.LINE_AA)
    al, kn = (cv2.resize(m, (sh, v), interpolation=cv2.INTER_AREA)[..., None] / 255.0 for m in (np.maximum(al, kn), kn))
    return np.dstack([im * (1 - kn) + np.array([45, 35, 30]) * kn, al * 255])


def kist(n):
    """рука без обрезанного конца рукава: дальше его продолжает r_rukav"""
    a = O.chitat(n)
    a[:, 962:] = 0
    return a


# z_stik: старая полоска (это место снова станет мехом), ось новой и её полуширина у начала и у конца
POLOSKI = (
    (
        [[1248, 984], [1260, 971], [1270, 977], [1313, 1002], [1311, 1008], [1304, 1021], [1288, 1012], [1260, 998]],
        [[1256, 980.5], [1306.5, 1010.5]],
        (5, 5.4),
    ),
    (
        [[1216, 1004], [1221, 989], [1234, 991], [1278, 1038], [1274, 1044], [1260, 1047], [1246, 1034]],
        [[1224, 998.5], [1267.5, 1041.5]],
        (4.8, 5.2),
    ),
    (
        [[991, 851], [998, 846], [1012, 850], [1019, 855], [1020, 862], [1014, 867], [1003, 861]],
        [[996.5, 852.5], [1016, 859.5]],
        (3, 4.2),
    ),
    (
        [[978, 886], [986, 878], [1006, 877], [1017, 882], [1018, 888], [1008, 893], [1009, 906], [1002, 906], [1001, 892], [980, 892]],
        [[983.5, 886.8], [1014, 884.8]],
        (3.4, 4.4),
    ),
)


def poloska(a, P, b, e, w0, w1, cv, seed, tus=22):
    """рыжая полоска на щеке заново: место P — мех, на нём ровная полоска от b до e, полширины w0 и w1"""
    a = zakras(a, P, tus)
    b, e = np.array(b), np.array(e)
    u = (e - b) / np.hypot(*(e - b))
    v = np.array([-u[1], u[0]])
    # край полоски чуть скошен, как у остальных котов
    c, w = (b + e) / 2, (w0 + w1) / 2
    m = pol(a, [b + v * w0 - u * 0.8, b - v * w0 + u * 0.8, c - v * w * 1.04, e - v * w1 - u, e + v * w1 + u, c + v * w])
    m = cv2.GaussianBlur(m, (0, 0), 0.6)[..., None]
    a[..., :3] = a[..., :3] * (1 - m) + (cv + zerno(*a.shape[:2], seed, 2.2)) * m
    return a


def stik(n):
    """на самой картинке: рыжая звёздочка на кончике уха, рваные полоски на щеках, обрубок усика на стене"""
    a = O.chitat(n, os.environ.get('SLOI'))
    L = K.v_lab(a[..., :3])
    oran = (L[..., 0] > 52) & (L[..., 1] > 30) & (L[..., 2] > 35)
    cv = np.median(a[oran & (pol(a, POLOSKI[0][0]) > 0.5)][:, :3], 0)
    # середина уха кончается уголком: рыжее снаружи уголка — мех, внутри — тон самой середины
    ser = [[1362, 772], [1390, 760], [1420, 750], [1441, 745], [1441, 790], [1436, 822], [1400, 822]]
    a = zakras(a, [[1422, 752], [1428, 746], [1441.5, 744.5], [1441.5, 772], [1432, 772]], 30, iz=ser)
    a = zakras(a, [[1426, 745.5], [1436, 733], [1447, 733], [1462, 740], [1462, 754], [1449, 764], [1443, 774], [1442, 744.5]], 22)
    V = [[1388, 756.5], [1404, 750.5], [1422, 746.2], [1434, 744.3], [1443.5, 743.5]]
    a = shtrih(a, V, [[0, 1.2], [0.4, 2.3], [1, 1.8]], 3, CHERN, 0.9)
    a = shtrih(a, [[1443, 743.5], [1442.6, 757], [1441, 772], [1439, 788], [1436.5, 802]], [[0, 1.8], [0.4, 2.4], [1, 1.4]], 5, CHERN, 0.9)
    for j, (P, (b, e), (w0, w1)) in enumerate(POLOSKI):
        a = poloska(a, P, b, e, w0, w1, cv, 11 + j)
    a = zakras(a, [[963.5, 868.6], [971, 868.6], [971, 879], [963.5, 879]], 80)
    # ус под нижней полоской уходил вместе с ней
    return shtrih(a, [[966, 894], [978, 892.8], [992, 891.6], [1005, 890.8], [1016, 890.3]], [[0, 1.6], [0.5, 2], [1, 1]], 3, CHERN, 0.9)


ZNACHOK = {'d_sdat1': (150, 280, 560, 700), 'ek_gotovo': (110, 210, 470, 550)}
GALKA = np.array([[-0.5, 0.0], [-0.06, 0.3], [0.52, -0.42]])  # середина галочки в долях радиуса кружка


def znachok(n):
    """зелёный кружок с галочкой: контур шёл пунктиром, а с двух сторон галочки его не было вовсе"""
    a, (x0, y0, x1, y1) = O.chitat(n), ZNACHOK[n]
    L = K.v_lab(a[y0:y1, x0:x1, :3])
    l_, st = K.chasti((L[..., 0] < 60) | (np.hypot(L[..., 1], L[..., 2]) > 35))[1:3]
    c = cv2.findContours((l_ == 1 + st[1:, 4].argmax()).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    c = max(c, key=cv2.contourArea)
    (cx, cy), r = cv2.minEnclosingCircle(c)
    # галочка: полоса ровной ширины вдоль ломаной, углы острые
    P = GALKA * r + (cx, cy)
    d1, d2 = ((v / np.hypot(*v)) for v in np.diff(P, axis=0))
    n1, n2 = (np.array([-v[1], v[0]]) for v in (d1, d2))
    u = (n1 + n2) / (1 + n1 @ n2)
    G = np.array([P[0] + n1, P[1] + u, P[2] + n2, P[2] - n2, P[1] - u, P[0] - n1])
    G = np.array([P[[0, 1, 2, 2, 1, 0]][i] + (G[i] - P[[0, 1, 2, 2, 1, 0]][i]) * 0.088 * r for i in range(6)])
    # прежняя галочка уходит под зелёное: краска и зерно — соседние, и только там, где была она сама
    Q = np.array([P[0] - d1 * 0.17 * r, P[1], P[2] + d2 * 0.17 * r, P[2] + d2 * 0.17 * r, P[1], P[0] - d1 * 0.17 * r])
    Q += np.array([n1, u, n2, -n2, -u, -n1]) * 0.24 * r + (x0, y0)
    L = svetl(a)
    b = (pol(a, Q) > 0.5) & ((L < 66) | (L > 90))
    b = cv2.GaussianBlur((cv2.dilate(b.astype(np.uint8), K.KRUG(19)) > 0).astype(np.float32), (0, 0), 2)[..., None]
    a = a * (1 - b) + zakras(a, Q, 60) * b
    k4, q = 4, a[y0:y1, x0:x1]
    m = np.zeros(((y1 - y0) * k4, (x1 - x0) * k4), np.uint8)
    kr, ga = m.copy(), m.copy()
    cv2.fillPoly(kr, [np.round((c + 0.5) * k4).astype(np.int32)], 1)
    kr = (cv2.GaussianBlur(kr.astype(np.float32), (0, 0), 5 * k4) > 0.5).astype(np.uint8)
    cv2.fillPoly(ga, [np.round(G * k4 * 16).astype(np.int32)], 1, shift=4)
    kol = (kr > 0) & (cv2.distanceTransform(kr, cv2.DIST_L2, 5) < 0.09 * r * k4)
    obv = cv2.distanceTransform(1 - ga, cv2.DIST_L2, 5) < 0.068 * r * k4
    f = lambda t: cv2.resize(t.astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)[..., None]  # noqa: E731
    for t, cv in ((kol | obv, CHERN), (ga, np.array([253, 252, 249], np.float32) + zerno(y1 - y0, x1 - x0, 3, 0.8))):
        q[..., :3] = q[..., :3] * (1 - f(t)) + cv * f(t)
    return a


def noch(n):
    """на ночной картинке в углах между прядями осталась белая бумага: стена доходит до самой шерсти"""
    a = O.chitat(n, os.environ.get('SLOI'))
    Lab, ugol = K.v_lab(a[..., :3]), [[2030, 930], [2500, 930], [2500, 1230], [2030, 1230]]
    L, C, sin = Lab[..., 0], np.hypot(Lab[..., 1], Lab[..., 2]), Lab[..., 2]
    st = (pol(a, [[2110, 930], [2500, 930], [2500, 1230], [2230, 1230], [2200, 1160]]) > 0.5) & (L > 50) & (L < 72)
    Ls, Cs = np.median(L[st]), np.median(C[st])
    # белее стены и без её синевы; тонкие светлые штрихи самой стены и шерсти не трогаем
    bel = (pol(a, [[2020, 930], [2250, 930], [2250, 1262], [2110, 1262], [2110, 1080], [2020, 965]]) > 0.5) & (L > Ls + 7) & (C < Cs - 2)
    k, l_, t, _ = K.chasti(bel, 8)
    bel &= (t[:, 4] > 60)[l_]
    # вокруг бумаги — только стена и граница с тушью: в саму прядь краска стены не заходит
    d = K.doyti(((L > 60) | (sin < -3)) & (K.dal(bel) < 8), bel)
    d = cv2.dilate(d.astype(np.uint8), K.KRUG(5)).astype(np.float32)
    o = zakras(a, d, tus=Ls - 10, iz=ugol)[..., :3]
    # на границе краски столько, сколько было бумаги
    f = np.where(K.dal(L < 24) < 4, np.clip((L - 18) / (Ls - 18), 0, 1) ** 1.5, 1)[..., None]
    m = cv2.GaussianBlur(d, (0, 0), 1)[..., None]
    a[..., :3] = a[..., :3] * (1 - m) + (K.rasti(a[..., :3], L < 18) * (1 - f) + o * f) * m
    # клякса на стене у самой пряди, белая крошка в её контуре и клочок бумаги в соседней пряди
    a = zakras(a, [[2094, 955], [2114, 955], [2114, 972.5], [2104, 972.5], [2098, 970], [2094, 967]], Ls - 10, iz=ugol)
    tush = [[2068, 963], [2092, 969], [2092, 975], [2068, 969]]
    a = zakras(a, [[2091, 973], [2098, 972.5], [2104, 975.5], [2101, 978.5], [2092, 977.5]], 0, iz=tush)
    return zakras(a, [[2128.5, 1148.5], [2135, 1149.5], [2144, 1152.5], [2145, 1154.5], [2138, 1155], [2131, 1153]], 20)


def kn_b(n):
    """на кончике пряди щеки была бумага: след от неё уходит под мех"""
    return zakras(O.chitat(n, os.environ.get('SLOI')), [[367, 532.5], [391, 532.5], [391, 541], [381, 541], [369, 536.5]], 20)


PRED = {'karand': karandash, 'karand_z': karandash, 'm_polka': polka, 'stupeni': stupeni, 'zerk_rama': zerkalo}
PRED |= {'o56_lisa': lisa, 'sh_nosok': nosok, 'uf_1': volosy, 'p57_ruka': ruka_s_karandashom, 'most0': most, 'z_park': park}
PRED |= {'z_056': stena56, 'z_nbt': grud, 'z_stik': stik, 'sg_mu_kot': kotenok, 'r_rukav': rukav, 'r_pust': kist, 'r_tel': kist}
PRED |= {n: telefon_na_stole for n in ('um_0', 'um_3', 'um_6')} | {n: znachok for n in ZNACHOK}
PRED |= {'d_urna_p': urna, 'nb_bok': nout, 'ava_kot': avatarka, 'te_akk0': akkaunt, 'te_akk1': akkaunt, 'k_noch': noch, 'kn_b': kn_b}


def main():
    KUDA, L = sys.argv[1], sys.argv[2:] or list(PRED)
    os.makedirs(KUDA, exist_ok=True)
    R = []
    T = os.environ.get('SLOI')
    for n in L:
        o = PRED[n](n)
        # у кота с глазами слоёв три: правка расходится на все
        for x, b in K.semya(n, O.chitat(n, T), o, T) if len(K.para(n)) > 1 else [(n, o)]:
            f = os.path.join(KUDA, x + '.png')
            Image.fromarray(np.clip(np.round(b), 0, 255).astype(np.uint8)).save(f, compress_level=1)
            R.append({'s': x, 'f': f})
    with open(os.path.join(KUDA, 'spisok.json'), 'w', encoding='utf8') as f:
        json.dump(R, f, ensure_ascii=False, indent=0)
    print('слоёв:', len(R))


if __name__ == '__main__':
    main()
