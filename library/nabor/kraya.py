"""Край вырезки: берётся заново с самой картинки по туши, а не из грубой маски.

python3 library/nabor/kraya.py ПАПКА [--iz ПАПКА_СЛОЁВ] [имя…]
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
import ogonek as O  # noqa: E402
from ogonek import KRUG, iz_lab, rezche, v_lab  # noqa: E402

with open(os.path.join(D, 'istoki.json'), encoding='utf8') as f_:
    IST = json.load(f_)
KR = json.load(open(os.path.join(D, 'kraya.json'), encoding='utf8')) if os.path.exists(os.path.join(D, 'kraya.json')) else {}



def klin(h, w, p):
    """линия, толщина которой плавно меняется от p[0][0] до p[0][1]: кончик уса"""
    P = np.array(p[1:], np.float64)
    q = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    t = np.linspace(0, q[-1], 50)
    Q = np.stack([np.interp(t, q, P[:, i]) for i in (0, 1)], 1)
    d = np.gradient(Q, axis=0)
    N = np.stack([-d[:, 1], d[:, 0]], 1) / np.hypot(*d.T)[:, None] * np.linspace(*p[0], 50)[:, None] / 2
    return cv2.GaussianBlur(O.poligon(h, w, np.concatenate([Q + N, (Q - N)[::-1]])).astype(np.float32), (0, 0), 0.6)

def ishod(n, h, w, zapas=0):
    """исходная картинка в точках слоя: увеличена ровно вдвое; zapas — сколько её взять ещё и за краем слоя"""
    f, (x, y) = IST[n]['f'], IST[n]['xy']
    if IST[n].get('m') == 1:
        x, y = 2 * x, 2 * y
    x, y, h, w = x + zapas, y + zapas, h + 2 * zapas, w + 2 * zapas
    with Image.open(os.path.join(D, '..', 'cat', 'originals', f)) as im:
        u = np.array(im.convert('RGB')).astype(np.float32)[:, :: -1 if IST[n].get('z') else 1]
    u = np.clip(cv2.resize(u, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4), 0, 255)
    o = np.full((h, w, 3), np.nan, np.float32)
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(w, x + u.shape[1]), min(h, y + u.shape[0])
    o[Y0:Y1, X0:X1] = u[Y0 - y : Y1 - y, X0 - x : X1 - x]
    net = np.isnan(o[..., 0])
    return np.where(net[..., None], 255, o), net


def chasti(m, sv=8):
    return cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=sv)


def dal(m):
    """расстояние до маски"""
    return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)


def rasti(c, tv):
    """цвет непрозрачных точек tv продолжить наружу: под мягким краем не остаётся бумаги"""
    k, l_ = cv2.distanceTransformWithLabels((~tv).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    t = np.zeros(int(l_.max()) + 1, np.int64)
    ys, xs = np.nonzero(tv)
    t[l_[ys, xs]] = ys * tv.shape[1] + xs
    o = c.reshape(-1, 3)[t[l_]].reshape(c.shape)
    o = np.where((k > 0)[..., None], cv2.GaussianBlur(o, (0, 0), 0.8), c)
    return o.astype(np.float32)


def prosvety(al, ot=40):
    """полупрозрачные пятна внутри слоя: сквозь мех виден фон, на белом это светлая крошка. Настоящий просвет между
    лапами прозрачен до конца, мягкий край связан с пустотой снаружи"""
    k, R = max(1, max(al.shape) / 1500), []
    c, l_, st, _ = chasti(np.pad(al < 225, 1, constant_values=True), 4)
    for i in sorted(range(1, c), key=lambda i: -st[i, 4]):
        x, y, w, h, s = (int(v) for v in st[i])
        if s < ot * k * k:
            break
        if i != l_[0, 0] and al[y - 1 : y - 1 + h, x - 1 : x - 1 + w][l_[y : y + h, x : x + w] == i].min() > 25:
            R.append(l_[1:-1, 1:-1] == i)
    return R


def zakryt(a):
    """просветы внутри меха закрываются тушью и мехом вокруг; нет просветов — тот же слой"""
    R = prosvety(a[..., 3], 30)
    if not R:
        return a
    R = np.any(R, 0)
    # мягкий край самого контура не трогается: иначе линия снаружи станет зубчатой
    _, l_, _, _ = chasti(np.pad(a[..., 3] < 225, 1, constant_values=True), 4)
    m = (cv2.dilate(R.astype(np.uint8), KRUG(5)) > 0) & ~(cv2.dilate((l_ == l_[0, 0]).astype(np.uint8), KRUG(5)) > 0)[1:-1, 1:-1] | R
    Y, X = np.nonzero(m)
    q = np.s_[max(0, Y.min() - 40) : Y.max() + 41, max(0, X.min() - 40) : X.max() + 41]
    c, o = a[q][..., :3], a.copy()
    c = rasti(c, (a[q][..., 3] > 236) & ~m[q] & (v_lab(c)[..., 0] < 60))
    o[q] = np.where(m[q][..., None], np.dstack([c, np.full(c.shape[:2], 255, np.float32)]), a[q])
    return o


def tonk(t, r):
    """тонкое: что исчезает, если маску размыкать кругом r"""
    return t & ~(cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_OPEN, KRUG(r)) > 0)


def ton(c, m):
    """цвет меха рядом: среднее по точкам m вокруг, в четверть размера — быстро"""
    h, w = m.shape
    f = lambda t: cv2.resize(t, (w // 4, h // 4), interpolation=cv2.INTER_AREA)  # noqa: E731
    q, v = f(m.astype(np.float32)), f(c * m[..., None])
    o, z = np.zeros_like(v), np.zeros(q.shape, np.float32)
    for s in (2.5, 7, 25):
        k = cv2.GaussianBlur(q, (0, 0), s)
        d = np.clip(k / 0.15, 0, 1) * (1 - z)
        o += cv2.GaussianBlur(v, (0, 0), s) / np.maximum(k, 1e-5)[..., None] * d[..., None]
        z += d
    return cv2.resize(o / np.maximum(z, 1e-3)[..., None], (w, h), interpolation=cv2.INTER_LINEAR)


def doyti(m, ot):
    """часть маски m, до которой можно дойти от точек ot"""
    k, l_, _, _ = chasti(m | ot, 4)
    z = np.zeros(k, bool)
    z[np.unique(l_[ot])] = True
    return z[l_]


def listy(u, a, L, C, P, Z, U):
    """листы на серой стене и полу: край — их контур тушью; стена и тень на полу уходят. Z — место, где лист точно есть, U — линия стены"""
    h, w = L.shape
    al, g = a[..., 3] / 255, cv2.GaussianBlur
    Lm, La = g(L, (0, 0), 1), v_lab(a[..., :3])[..., 0]
    tu = (L < 46) | ((cv2.morphologyEx(Lm, cv2.MORPH_CLOSE, KRUG(13)) - Lm > 20) & (L < 68))
    tu, bu, dm = (tu | ((al > 0.5) & (La < 56))) & ~U, (Lm > 88.6) & ~U, dal(al > 0.5)
    zp = cv2.dilate((tu | bu).astype(np.uint8), KRUG(7)) > 0
    sn = P & ~zp & ((dm > 24) | ((dal(~P) < 3) & (dm > 6)))
    V = P & ~((dal(doyti(P & ~zp, sn)) >= 4.2) | tu | bu)
    V |= P & ~bu & ~tu & (dal(sn) < 4.2)
    # тень: серое, до чего доходят от пола, не пересекая туши
    zt = cv2.dilate(tu.astype(np.uint8), KRUG(5)) > 0
    V |= P & ~tu & (dal(doyti(P & ~zt & (L < 86.5) & (L > 44) & (C < 13), V & ~zt)) < 3.2)
    S = P & ~V
    # контур прерван — бумага и тушь возвращаются; линия стены и плинтуса — торчит тонко и длинно
    S |= ((cv2.morphologyEx(S.astype(np.uint8), cv2.MORPH_CLOSE, KRUG(25)) > 0) & ((Lm > 83.5) | (L < 46)) | Z) & P & ~U
    k, l_, st, _ = chasti(tonk(S, 9) & (dal(~P) > 6), 8)
    S &= ~((np.hypot(st[:, 2], st[:, 3]) > 20) & (np.arange(k) > 0))[l_]
    # черта не толще 6 точек, темнее под ней — тень на полу
    telo = cv2.morphologyEx((S & ~((L < 62) & (al < 0.98) | (L < 46))).astype(np.uint8), cv2.MORPH_OPEN, KRUG(7)) > 0
    kot = cv2.morphologyEx(((al > 0.5) & (La < 56)).astype(np.uint8), cv2.MORPH_OPEN, KRUG(17)) > 0
    S &= (dal(telo) < 6.5) | (dal(kot) < 14)
    k, l_, st, _ = chasti(S, 8)
    S = l_ == np.argmax(np.r_[0, st[1:, 4]])
    k, l_, st, _ = chasti(~S & P, 4)
    d = np.zeros(k, bool)
    d[np.unique(l_[dal(~P) < 2])] = True
    S |= P & ~d[l_]
    N = rezche(g((S | ~P).astype(np.float32), (0, 0), 0.9), 0.3, 0.7)
    # цвет бумаги и туши — как в слое: отбелено одинаково по всей куче
    t = P & S & (cv2.erode((al > 0.98).astype(np.uint8), KRUG(11)) > 0)
    X, Y = np.c_[u[t], np.ones(t.sum())], a[t][:, :3]
    for _ in range(5):
        M = np.linalg.lstsq(X, Y, rcond=None)[0]
        o = np.abs(X @ M - Y).max(1)
        q = o < max(5, np.median(o) * 2)
        X, Y = X[q], Y[q]
    c = np.clip(np.dstack([u, np.ones((h, w))]) @ M, 0, 255).astype(np.float32)
    b = P & ((al < 0.98) | (dal(al < 0.98) < 5) | (dal(~S & P) < 7)) & ~((al > 0.98) & (La < 56) & (dal(al < 0.5) > 3))
    b = g(b.astype(np.float32), (0, 0), 0.8)
    return N, rasti(c, S), b


def vnutr(N, d, krome):
    """От бумаги внутрь край только плотнеет. Тушь на картинке зернистая, и светлая жилка внутри самой линии считалась
    просветом: на белом по всему контуру шла тонкая светлая нитка. d — сколько до бумаги, krome — щели между прядями"""
    h, w = N.shape
    y, x = np.mgrid[:h, :w]
    b, Y, X = d.copy(), y, x
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            v, t = np.clip(y + i, 0, h - 1), np.clip(x + j, 0, w - 1)
            k = d[v, t] < b
            b, Y, X = np.where(k, d[v, t], b), np.where(k, v, Y), np.where(k, t, X)
    for _ in range(7):
        N = np.where(krome, N, np.maximum(N, N[Y, X]))
    return N


def kray(n, a, k=1):
    """слой с новым краем и место правки (0…1); k — во сколько раз слой здесь крупнее, чем в наборе (записи kraya.json — в точках набора)"""
    h, w = a.shape[:2]
    q, k_ = KR.get(n, {}), k
    if k != 1:
        mn = [i for i, v in q.items() if isinstance(v, list) and i not in ('dyry', 'obr', 'chuzh', 'pryad', 'tak')]
        q = {i: [[[x * k, y * k] for x, y in p] for p in v] if i in mn else v for i, v in q.items()}
    u, net = ishod(n, h, w)
    al, g = a[..., 3] / 255, cv2.GaussianBlur
    m = al > 0.5
    U = O.kraska(u, a, cv2.erode((al > 0.98).astype(np.uint8), KRUG(7)) > 0)[0](u)
    Ls = v_lab(u)
    L, C = Ls[..., 0], np.hypot(Ls[..., 1], Ls[..., 2])
    # что прежняя маска испортила, берётся с картинки целиком, всё внутри контура тушью: вещь (угол телефона, лист) — kart,
    # она же с оттенком слоя — kart_svet, прядь или лапа — meh, только цвет — cvet
    pol = lambda x: np.maximum.reduce([O.poligon(h, w, p) for p in q.get(x, [])] + [np.zeros((h, w), np.float32)])  # noqa: E731
    syr, kr_, cv_, mh = map(pol, ('kart', 'kart_svet', 'cvet', 'meh'))
    chist, kt = np.maximum(syr, cv_), (syr > 0.5) | (kr_ > 0.5) | (mh > 0.5)
    # вещь со сплошным контуром тушью: всё светлое снаружи контура — бумага или тень
    tush = bool(q.get('tush'))
    vesh = (syr > 0.5) | (kr_ > 0.5) | tush
    dm, glub = dal(m), dal(~m)
    # свет и оттенок слоя относительно картинки: огонь на хвосте, общий тон
    LU, LA = v_lab(U), v_lab(a[..., :3])
    mk = (al > 0.98) & (glub > 1.5)
    for _ in range(2):
        v = mk.astype(np.float32)
        r, v = (cv2.resize(t, (w // 2, h // 2), interpolation=cv2.INTER_AREA) for t in ((LA - LU) * v[..., None], v))
        v = g(v, (0, 0), 2.6)
        r = g(r, (0, 0), 2.6) / np.maximum(v, 1e-3)[..., None] * np.clip(v / 0.05, 0, 1)[..., None]
        r = cv2.resize(r, (w, h), interpolation=cv2.INTER_LINEAR)
        mk &= np.abs(LA[..., 0] - LU[..., 0] - r[..., 0]) < 12
    # бумага: светлая и бесцветная, до неё можно дойти снаружи
    sn = (al < 0.02) & (dm > 4) & ~kt
    bl = sn & (dm < 40) & (L > 84) & ~net
    Lb, Cb = (float(np.median(L[bl])), float(np.median(C[bl]))) if bl.sum() > 2000 else (98.0, 1.5)
    pp = ((L > Lb - 6.5) & (C < Cb + 7)) | net
    k, l_, st, _ = chasti(pp, 4)
    nar = np.zeros(k, bool)
    nar[np.unique(l_[sn & pp])] = True
    # просвет внутри вещи (между звонком и будильником) снаружи не достать: точка в нём записана в dyry
    for x, y in q.get('dyry', []):
        nar[l_[y, x]] = True
    nar[0] = False
    Vk = nar[l_]
    # просвет между лапой и телом: в слое он прозрачный, на картинке там бумага
    pr = np.bincount(l_.ravel(), (al < 0.5).ravel(), k) / np.maximum(st[:, 4], 1)
    nar |= (pr > 0.5) & (st[:, 4] > 500)
    nar[0] = False
    V = nar[l_]
    # тень под лапами и светлая кайма — не кот: всё заметно светлее меха до самой туши, но не глубже 5 точек в прежнюю маску
    Lm = ton(Ls, m & (L < 50) & (C < 20) & (glub > 5))[..., 0]
    ten = ((L > 58) | ((L > np.maximum(48, Lm + 18)) & ~net)) & (C < Cb + 10) & (dm < 60)
    V, Vk = doyti(ten & (glub < 6), V), doyti(ten, Vk)
    # щель между прядями сужается: её серое дно — тоже бумага, но тает постепенно
    V0 = V
    V = V | (doyti((L > Lb - 22) & (C < Cb + 9), V) & (dal(V) < 30))
    V, V0 = np.where(kt, Vk, V), np.where(kt, Vk, V0)
    # за прядью бывает стол или пол: светлое и цветное, до чего можно дойти от границы обводки, — не мех
    mp = mh > 0.5
    if mp.any():
        ne = mp & ((L > np.maximum(56, Lm + 16)) | (C > 22))
        ne = doyti(ne, ne & (dal(~mp) < 2.5) & ~m)
        V, V0 = V | ne, V0 | ne
    if tush:
        # контур тёмный, какого бы цвета он ни был, и бывает с разрывами до 4 точек: сквозь них внутрь не заходим
        d = L > 46
        k, l_, _, _ = chasti(d, 4)
        zp = cv2.dilate((~d).astype(np.uint8), KRUG(5)) > 0
        V = doyti(~zp & ((glub < q.get('glub', 14)) | ~m), sn & ~zp)
        V = d & (dal(V) < 3.5) & ((glub < q.get('glub', 14)) | ~m)
        for x, y in q.get('dyry', []):
            assert l_[y, x], f'{n}: точка {x},{y} попала на контур, а не в просвет'
            V |= l_ == l_[y, x]
        V0 = V
    # где слой шире картинки больше чем на кайму — там он дорисован (тело, верх хвоста, огонёк): край прежний
    k, l_, st, _ = chasti(V & m, 8)
    gl = np.zeros(k)
    # сплошная чернота вместо бумаги — прежняя заплатка, белое — непрорезанная щель, а не рисунок
    mex = (LA[..., 0] > 13) & ((LA[..., 0] < 58) | (np.hypot(LA[..., 1], LA[..., 2]) > 12))
    np.maximum.at(gl, l_.ravel(), (glub * mex).ravel())
    svoe = ((gl > 8) & (np.arange(k) > 0) & (not tush))[l_]
    svoe = dal(svoe) < 9 if svoe.any() else svoe
    # и где внутри кота другой рисунок (убраны стол, скамейка, чужая лапа), картинка тоже не указ
    dr = (np.abs(g(LA[..., 0] - LU[..., 0] - r[..., 0], (0, 0), 1.5)) > 11) & (glub > 9) & (al > 0.98) & mex
    dr = cv2.morphologyEx(dr.astype(np.uint8), cv2.MORPH_OPEN, KRUG(5)) > 0
    k, l_, st, _ = chasti(dr, 8)
    dr &= (st[:, 4] > 150)[l_]
    svoe |= dal(dr) < 16 if dr.any() else dr
    # за котом не бумага, а вещь с картинки: там край тоже прежний
    ch = cv2.morphologyEx((~m & ~V & ~net).astype(np.uint8), cv2.MORPH_OPEN, KRUG(9)) > 0
    svoe |= dal(ch) < 10 if ch.any() else ch
    for p in q.get('ostav', []):
        svoe |= O.poligon(h, w, p) > 0.5
    # верх хвоста под огоньком уже собран с картинки в ogonek.py
    t, hv = O.HV.get(n, {}), np.zeros((h, w), bool)
    if 'noga' in t and not t.get('cel'):
        (X, Y), d = t['noga'], t.get('d', 200)
        hv[max(0, int(Y - 1.1 * d)) : int(Y + 0.5 * d), max(0, int(X - d)) : int(X + d)] = True
        svoe |= hv
    uz = pol('usy') > 0.5
    svoe &= ~kt & ~uz
    # кот по картинке: всё, что не бумага, не дальше 4 точек от прежней маски, и за ним снова бумага
    S = ~V & (m | kt | ((dm < 4) & (dal(V) < 5)))
    # ничья полоска туши между котом и бумагой — его контур
    S |= ~V & ~net & (dal(S) < 4) & (dal(V) < 4)
    # ус обрывался там, где кончалась маска: вести его по картинке до тонкого конца
    us = tonk(m, 11) & (glub > 0.9)
    # тонкая тёмная линия на светлом, а не сама тень
    nv = (cv2.morphologyEx(L, cv2.MORPH_CLOSE, KRUG(15)) - L > 22) & (L < Lb - 8)
    nv = tonk(nv & ~net, 13) & (~S | tonk(S, 11)) & ((dm < 60) | uz)
    # внутри usy всё тонкое и тёмное — ус, хоть он и упирается в чужую вещь
    lus = nv & uz & ~S
    lus &= doyti(nv & uz, dm < 8)
    S |= lus
    k, l_, st, _ = chasti(doyti(nv & ~uz, us & nv) & nv & ~S & ~uz, 8)
    d = np.zeros(k)
    np.maximum.at(d, l_.ravel(), dm.ravel())
    # конец уса, а не чужая линия: короткий и дальше не продолжается
    # линия тянется дальше вырезки: длинный ус (обведён в usy, идёт до кончика) или чужая вещь — пол, подушка, стол.
    # торчит её обрубок — точка в obr, и он убирается; не торчит ничего — точка в chuzh. Без решения слой не готов
    nn = np.arange(k) > 0
    dlin = nn & (d > 7) & ((st[:, 4] >= 420) | (d >= 56))
    if q.get('us', True):
        S |= (nn & (st[:, 4] > 5) & ~dlin)[l_]
    # решение (точка в obr или chuzh) относится ко всей линии: сколько от точки до самой линии, а не до её середины
    tch = {x: [(min(h - 1, round(v[1] * k_)), min(w - 1, round(v[0] * k_))) for v in KR.get(n, {}).get(x, [])] for x in ('obr', 'chuzh')}
    ryadom = lambda t, x: bool(tch[x]) and min(dal(t)[v] for v in tch[x]) < 14 * k_  # noqa: E731
    sered = lambda t: tuple(round(v / k_) for v in np.unravel_index(int(dal(~t).argmax()), t.shape)[::-1])  # noqa: E731
    chu, ogr, dl = np.zeros((h, w), bool), np.zeros((h, w), bool), []
    for i in np.nonzero(dlin)[0]:
        t = l_ == i
        if ryadom(t, 'obr'):
            chu |= t
        elif not ryadom(t, 'chuzh'):
            dl.append(sered(t))
    te = (L < 62) & (C < 24) & ~net
    if tch['obr']:
        k, l_, _, _ = chasti(te & ~S, 8)
        for y, x in tch['obr']:
            i = l_[max(0, y - 6) : y + 7, max(0, x - 6) : x + 7]
            chu |= np.isin(l_, np.unique(i[i > 0]))
    if chu.any():
        ogr = doyti(tonk(S, 13), dal(chu) < 2.5) & (dal(chu) < 30) & ~uz
        k, l_, st, _ = chasti(tonk(S & ~ogr, 13), 8)
        ryad = np.zeros(k, bool)
        ryad[np.unique(l_[dal(ogr) < 2])] = True
        ogr |= (ryad & (st[:, 4] < 70) & (np.arange(k) > 0))[l_] & ~uz
        S &= ~ogr
    # прядь, которую прежняя маска срезала: [x, y] или [x, y, R] в pryad возвращает всё тёмное, что в этой точке, не дальше R (60) от неё
    # и край прежней маски рядом с ней больше не указ
    pz = np.zeros((h, w), bool)
    k, l_, _, _ = chasti(te & (glub < 5), 8)
    for x, y, *R in KR.get(n, {}).get('pryad', []):
        ok = np.s_[max(0, round((y - 5) * k_)) : round((y + 5) * k_) + 1, max(0, round((x - 5) * k_)) : round((x + 5) * k_) + 1]
        i = l_[ok][l_[ok] > 0]
        assert len(i), f'{n}: у точки {x},{y} из pryad нет тёмного'
        t = np.ones((h, w), np.uint8)
        t[min(h - 1, round(y * k_)), min(w - 1, round(x * k_))] = 0
        pz |= (l_ == np.bincount(i).argmax()) & (cv2.distanceTransform(t, cv2.DIST_L2, 5) < (R[0] if R else 60) * k_)
    if pz.any():
        S |= pz
        svoe &= dal(pz) > 26 * k_
    # дырочки, которых на картинке нет, и совсем мелкие просветы между штрихами меха — тоже кот
    k, l_, st, _ = chasti(~S, 4)
    bum = np.bincount(l_.ravel(), pp.ravel(), k) / np.maximum(st[:, 4], 1)
    S |= ((st[:, 4] < 140) | ((st[:, 4] < 900) & (bum < 0.6)))[l_] & ~S
    # соринки: точки туши на бумаге рядом с котом и оторванные кусочки прежней маски
    k, l_, st, _ = chasti(S, 8)
    S &= ((st[:, 4] >= 60) | (np.arange(k) == 0) | (np.bincount(l_.ravel(), pz.ravel(), k) > 0))[l_]
    V &= ~S
    dV, dS = dal(V), dal(S)
    # у самой бумаги прозрачность — доля туши в точке: светлота между фоном рядом (бумага или тень) и чернилами
    gr = cv2.cvtColor((u / 255).astype(np.float32), cv2.COLOR_RGB2GRAY) * 255
    gb = ton(np.dstack([gr] * 3), V & (dS > 3.5) & (dS < 40))[..., 0]
    gb = np.where(gb > 120, gb, 250.0)
    gf = np.minimum(g(cv2.erode(np.where(S, gr, 255).astype(np.float32), KRUG(9)), (0, 0), 2), gb - 60)
    Lm = ton(Ls, S & (L < 56) & (C < 20) & (dV > 3))[..., 0]
    tt = np.clip((Lb - 4 - L) / np.maximum(Lb - 12 - Lm, 20), 0, 1)
    mt = np.clip((gb - 4 - gr) / (gb - 4 - gf), 0, 1)
    # где у края нет туши, прядь сравнивается с мехом рядом, а не с чернилами
    bez = np.clip((cv2.erode(np.where(S, L, 100).astype(np.float32), KRUG(9)) - Lm + 18) / 10, 0, 1)
    mt += (np.maximum(mt, tt) - mt) * bez * S
    # снаружи край только гаснет: тень рядом темнее бумаги, но это не кот
    N = np.where((dV < 4) & (dS < 3) & (S | V), mt * np.clip(2.6 - dS, 0, 1), S.astype(np.float32))
    # щель тает постепенно: пока в ней светлее меха рядом, сквозь неё видно фон
    sh = tonk(doyti((L > np.maximum(60, Lm + 16)) & (C < Cb + 9) & (dV < 26), V), 13) & S & (dV >= 1)
    shel = (cv2.morphologyEx(S.astype(np.uint8), cv2.MORPH_CLOSE, KRUG(21)) > 0) & ~S
    sh = (sh | (V & ~V0 & shel & (dm < 8))) & ~vesh
    sh &= cv2.morphologyEx((sh | V).astype(np.uint8), cv2.MORPH_OPEN, KRUG(3)) > 0
    N = vnutr(np.where(sh, tt, N).astype(np.float32), dV, sh)
    # где картинка не помогает — прежний край, но без зубцов
    gk = cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, KRUG(5)), cv2.MORPH_CLOSE, KRUG(5)).astype(np.float32)
    gk = rezche(g(gk, (0, 0), 1.8), 0.28, 0.72)
    zub = svoe & ~hv & (glub < 9) & (dm < 9) & (np.abs(gk - al) > 0.02) & (dal(tonk(m, 9)) > 3)
    N[svoe] = np.where(zub & q.get('gladko', True), gk, al)[svoe]
    # контур бывает с разрывами до 8 точек: бумага сквозь них внутрь не заходит. Внутри всё, что темнее бумаги, — мех, даже светлый
    Lm = ton(Ls, m & (L < 50) & (C < 20) & (glub > 5))[..., 0]
    tem = L < np.clip(Lm + 9, 38, 48)
    zap = cv2.dilate(tem.astype(np.uint8), KRUG(7)) > 0
    sna = (dal(doyti(~zap, sn & ~zap)) < 4.5) & ~tem
    sam = (m | (dm < 3)) & ~kt & ~vesh
    vn = ~sna & ~tem & sam & ~svoe & (L < Lb - 7) & (C < 60)
    k, l_, st, _ = chasti(vn, 4)
    eda = np.bincount(l_.ravel(), (N < 0.9).ravel(), k)
    # кусочек, отрезанный тушью от шерсти и светлый, — пол между лапой и её тенью, а не мех
    pod = (eda > 0.5 * st[:, 4]) & (np.bincount(l_.ravel(), ((L - Lm) * (N < 0.9)).ravel(), k) > 20 * np.maximum(eda, 1))
    vn &= ((st[:, 4] >= 10) & (eda >= 6) & ~pod)[l_]
    # разрыв шире — место записано в zalit
    zl = (pol('zalit') > 0.5) & (L < Lb - 7)
    # кончик пряди, где и на картинке дырка, — latka: светлое и пустое там становится мехом соседнего тона
    lat = pol('latka') > 0.5
    vn |= zl | lat
    if vn.any():
        zk = (dal(vn) < 7) & ((L < Lb - 7) | (N > 0.9) | lat)
        zk &= cv2.morphologyEx((vn | tem | (N > 0.9)).astype(np.uint8), cv2.MORPH_CLOSE, KRUG(9)) > 0
        N = np.maximum(N, rezche(g(zk.astype(np.float32), (0, 0), 1.1), 0.3, 0.7))
    # снаружи остаётся только тушь: серые обрывки под ней — тень
    kro = sna & (glub < 7) & (dm < 14) & ~kt & ~vesh & ~svoe & (L > np.maximum(41, Lm + 11)) & (C < Cb + 10) & (N > 0.02) & (dal(tem) > 1.8)
    # ус под светом телефона светлее туши, но это тонкая тёмная линия на светлом
    lin = (cv2.morphologyEx(L, cv2.MORPH_CLOSE, KRUG(15)) - L > 15) & tonk(N > 0.5, 13)
    kro &= dal(lin & (L < Lb - 20)) > 2.5
    # светлое нутро возвращённой пряди — не тень
    kro &= ~lat & (dal(pz) > 3 if pz.any() else True)
    k, l_, st, _ = chasti(kro, 8)
    kro &= ((st[:, 4] < 260) | (np.bincount(l_.ravel(), N.ravel(), k) < 0.6 * st[:, 4]))[l_]
    N = np.where(kro, N * (1 - np.clip((dal(tem) - 1.8) / 0.8, 0, 1)), N)
    # светлая вещь на светлой бумаге (пряди швабры): край — контур тушью с картинки, всё внутри него остаётся
    kn = pol('kontur') > 0.5
    if kn.any():
        os_ = (al > 0.5) | (kn & (L < 50))
        zp = cv2.dilate(os_.astype(np.uint8), KRUG(5)) > 0
        vnu = (dal(doyti(~zp, sn & ~zp & ~kn)) > 2.6) | (kn & (L < 50) & (dal(al > 0.5) < 16))
        N = np.where(kn, rezche(g(vnu.astype(np.float32), (0, 0), 0.9), 0.3, 0.7), N)
    # пол между прядями швабры: голубоватый, а пряди тёплые
    if q.get('pol'):
        pl = (pol('pol') > 0.5) & (g(Ls[..., 2], (0, 0), 1.2) < 0) & (L > 52)
        pl = cv2.morphologyEx(pl.astype(np.uint8), cv2.MORPH_OPEN, KRUG(3)) > 0
        pl = doyti(pl, (N < 0.05) & (dal(pl) < 2)) & pl
        k, l_, st, _ = chasti(pl, 4)
        N *= 1 - g(((st[:, 4] > 24)[l_] & pl).astype(np.float32), (0, 0), 0.7)
    N *= ~((dal(ogr) < 2) & ~S & ~lat) if ogr.any() else 1
    # ус — доля туши в точке над тем, что под ним (бумага, подушка); у самого края слоя он тает, а не обрывается
    zu = uz & (dal(lus) < 3.2) & (al < 0.5) if lus.any() else lus
    if zu.any():
        fon = g(cv2.morphologyEx(L.astype(np.float32), cv2.MORPH_CLOSE, KRUG(17)), (0, 0), 2)
        y, x = np.mgrid[:h, :w]
        tay = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 26, 0, 1)
        N = np.where(zu, np.clip((fon - L - 7) / np.maximum(fon - 34, 20), 0, 1) * tay, N)
    pl = pol('listy') > 0.5
    if pl.any():
        nl, cl, bl = listy(u, a, L, C, pl, pol('zalit') > 0.5, pol('ubrat') > 0.5)
        N = np.where(pl, nl, N)
        te &= ~pl
    N *= 1 - pol('ubrat')
    # контур тушью там, где картинка его не дала (его закрывала чужая вещь): [[толщина, толщина], точки…]; вторая меньше — сходит на нет
    lt = np.zeros((h, w), np.float32)
    for p in q.get('liniya', []):
        if p[0][0] != p[0][1]:
            lt = np.maximum(lt, klin(h, w, p))
            continue
        t = np.round(np.array(p[1:], np.float64) * 16).astype(np.int32)
        cv2.polylines(lt_ := np.zeros((h, w), np.uint8), [t], False, 255, max(1, round(p[0][0])), cv2.LINE_AA, 4)
        lt = np.maximum(lt, lt_ / 255)
    N = np.maximum(N, lt)
    # полупрозрачная соринка ни к чему не приросла — её нет
    k, l_, st, _ = chasti(N > 0.02, 8)
    N *= ((np.bincount(l_.ravel(), (N > 0.5).ravel(), k) >= 110) | (np.bincount(l_.ravel(), (uz | pz).ravel(), k) > 0))[l_]
    N *= ~((N < 0.6) & (dal(N > 0.6) > 2.6))
    # цвет края — рисунок с картинки, а свет и оттенок, как в слое: прежние крошки уходят
    # тушь остаётся тушью, а в kart и cvet цвет — только с картинки: в слое он там неверный
    r *= (rezche(LU[..., 0], 10, 32) * (1 - g(chist, (0, 0), 3)))[..., None]
    b = np.maximum(rezche(-dV, -22, -14) * ~svoe, ((~m & ~svoe) | kt).astype(np.float32))
    b = np.maximum(b, g(cv_, (0, 0), 2))
    b = np.maximum(b, g(((vn | kn) & (al < 0.98)).astype(np.float32), (0, 0), 1))
    syr = (g(syr, (0, 0), 1.5) * rezche(L, 30, 50))[..., None]
    c = a[..., :3] * (1 - b[..., None]) + (iz_lab(LU + r) * (1 - syr) + u * syr) * b[..., None]
    # прядь лежала на розовой или красной вещи и взяла её цвет: мех серый (рыжий отсвет огня — не она, он жёлтый)
    if pz.any() or mp.any():
        Lc = v_lab(c)
        kra = (pz | mp) & (Lc[..., 1] > 7) & (Lc[..., 2] < 1.4 * Lc[..., 1])
        mm = g((dal(kra) < 1.5).astype(np.float32), (0, 0), 0.8)[..., None] if kra.any() else np.zeros((h, w, 1), np.float32)
        Lc[..., 1:] *= 1 - 0.8 * mm
        c = c * (1 - mm) + iz_lab(Lc) * mm
    # белые просветы и блёклые кончики прядей у края внутри меха — в тон меха
    temn = (L < 56) & (C < 20) & (N > 0.5)
    sv = (N > 0.3) & (L > 60) & (C < Cb + 9) & (dV < 44) & (np.hypot(LA[..., 1], LA[..., 2]) < 18) & ~svoe & ~vesh & ~zl
    for p in q.get('svet', []):
        sv &= O.poligon(h, w, p) < 0.5
    k, l_, st, _ = chasti(sv, 4)
    M = np.zeros((h, w), bool)
    for i in np.nonzero(st[:, 4] <= 1500)[0]:
        x, y, ww, hh, _ = st[i]
        z = np.s_[max(0, y - 6) : y + hh + 6, max(0, x - 6) : x + ww + 6]
        t = l_[z] == i
        o = (cv2.dilate(t.astype(np.uint8), KRUG(7)) > 0) & ~sv[z] & (N[z] > 0.3)
        if o.sum() and temn[z][o].mean() > 0.7:
            M[z] |= t
    # бледное пятно на самой туши — туда же
    M |= (pol('temno') > 0.5) & (L > 40)
    if M.any():
        M = (cv2.dilate(M.astype(np.uint8), KRUG(5)) > 0) & ~svoe & (N > 0.02) & (L > 46)
        P = ton(c, temn & (L > 26) & (N > 0.98) & ~M) + (c - g(c, (0, 0), 4)) * 0.15
        mm = g(M.astype(np.float32), (0, 0), 0.7)[..., None]
        c = c * (1 - mm) + P * mm
    lat &= L > 54
    if lat.any():
        lat = cv2.dilate(lat.astype(np.uint8), KRUG(3)) > 0
        mm = g(lat.astype(np.float32), (0, 0), 0.7)[..., None]
        c = c * (1 - mm) + ton(c, (L > 26) & (L < 52) & (N > 0.98) & ~lat) * mm
    # след прежнего среза внутри меха (картинка обрезала кота по прямой): линия уходит, а тон меха по обе стороны сходится
    sh = pol('shov') > 0.5
    for p in q.get('shov', []):
        (x0, y0), (x1, y1) = np.min(p, 0).astype(int), np.max(p, 0).astype(int)
        t = np.zeros((h, w), np.uint8)
        t[y0:y1, x0:x1] = 1
        c = np.where(t[..., None] > 0, cv2.inpaint(np.clip(c, 0, 255).astype(np.uint8), t, 4, cv2.INPAINT_NS).astype(np.float32), c)
        z = np.s_[max(0, y0 - 24) : y1 + 24, x0:x1]
        Lc, y = v_lab(c[z]), np.arange(max(0, y0 - 24), min(h, y1 + 24))[:, None] + 0.5
        meh = ((N[z] > 0.98) & (Lc[..., 0] > 9) & (Lc[..., 0] < 40)).astype(np.float32)
        s1, s2 = ((t := meh * st_, cv2.GaussianBlur((t * Lc[..., 0]).sum(0)[None], (0, 0), 9), cv2.GaussianBlur(t.sum(0)[None], (0, 0), 9))
                  for st_ in ((y < y0) & (y > y0 - 12), (y > y1) & (y < y1 + 12)))  # fmt: skip
        rz = s2[1] / np.maximum(s2[2], 1e-3) - s1[1] / np.maximum(s1[2], 1e-3)
        shag = np.interp(y, [y0 - 18, y0, y1, y1 + 18], [0, 0.5, -0.5, 0])
        Lc[..., 0] += rz * shag * rezche(Lc[..., 0], 4, 9)
        kx = np.minimum(1, np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 10)[None, :, None]
        c[z] = c[z] * (1 - kx) + iz_lab(Lc) * kx
        sh[z] = True
    # вещь рядом с мехом осталась некрашеной: оттенок — как у неё же рядом
    ok = pol('okras') > 0.5
    if ok.any():
        Lc = v_lab(c)
        Cc = np.hypot(Lc[..., 1], Lc[..., 2])
        ok &= (Lc[..., 0] > 46) & (Cc < 26)
        ok = cv2.dilate(ok.astype(np.uint8), KRUG(3)) > 0
        mm = g(ok.astype(np.float32), (0, 0), 0.8)[..., None]
        Lc[..., 1:] = Lc[..., 1:] * (1 - mm) + ton(Lc, (Cc > 30) & (Lc[..., 0] > 55))[..., 1:] * mm
        c = iz_lab(Lc)
    # под мягким краем — цвет ближайшей туши, а не бумаги; ус тёмный весь, без светлой жилки
    tn = g((tonk(S, 11) & (dV < 5) & (C < 17) & ~svoe).astype(np.float32), (0, 0), 0.8)[..., None]
    c = c * (1 - tn) + np.minimum(c, cv2.erode(np.where((N > 0.55)[..., None], c, 255).astype(np.float32), KRUG(5)) + 6) * tn
    Lk = v_lab(c)[..., 0]
    tv = ((N > 0.6) & (Lk < 40)) | ((N > 0.97) & (dV > 3.5)) | (svoe & (N > 0.93))
    kr = (dV < 3.5) & ~svoe & ~(kn & (N > 0.97))
    c = np.where((tv | ~kr)[..., None], c, rasti(c, tv))
    c = c * (1 - lt[..., None]) + np.float32((24, 20, 19)) * lt[..., None]
    if zu.any():
        c = np.where(zu[..., None], np.median(u[lus & (L < 30)], 0) if (lus & (L < 30)).sum() > 20 else np.float32((24, 20, 19)), c)
    if pl.any():
        bl = (bl * pl)[..., None]
        c, b, kr = c * (1 - bl) + cl * bl, np.maximum(b, bl[..., 0]), kr & ~pl
        # дорисованный контур — поверх бумаги листа
        c = c * (1 - lt[..., None]) + np.float32((24, 20, 19)) * lt[..., None]
    # на картинке вплотную к коту тёмное, а в слое пусто: срезанная прядь, кончик хвоста, лапа. Чужая вещь — точка в chuzh
    k, l_, st, _ = chasti(te & (N < 0.3), 8)
    ot, dn = np.full(k, 99.0), np.full(k, 99.0)
    np.minimum.at(ot, l_.ravel(), dal(N > 0.5).ravel())
    np.minimum.at(dn, l_.ravel(), L.ravel())
    kus = []
    for i in np.nonzero((np.arange(k) > 0) & (st[:, 4] >= 40 * k_ * k_) & (ot < 3) & (dn < 42))[0]:
        t = l_ == i
        if not ryadom(t, 'chuzh') and not ryadom(t, 'obr'):
            kus.append(sered(t))
    # у вещи пропала краска внутри контура: программа зашла сквозь него
    k, l_, st, _ = chasti((al > 0.98) & (N < 0.1) & (C > Cb + 12) & (glub > 3) & (pol('ubrat') < 0.5) & tush, 8)
    kras = [sered(l_ == i) for i in np.nonzero((np.arange(k) > 0) & (st[:, 4] >= 60))[0]]
    # сквозь кончик пряди виден фон: на картинке там мех, пусть и бледный, а линии тушью между ним и пустотой нет
    dyra, tak = [], [(v[1] * k_, v[0] * k_) for v in KR.get(n, {}).get('tak', [])]
    if not tush:
        p = (cv2.morphologyEx((N > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, KRUG(29)) > 0) & (N < 0.745)
        p &= (dal(((L > Lb - 7) & (C < 9)) | net) > 2.2) & (pol('ubrat') < 0.5)
        k, l_, st, _ = chasti(p, 8)
        bez = ~(cv2.erode(L, KRUG(7)) < 32) & (N >= 0.745)
        for i in np.nonzero((np.arange(k) > 0) & (st[:, 4] >= 24))[0]:
            x, y, ww, hh, _ = st[i]
            z = np.s_[max(0, y - 3) : y + hh + 3, max(0, x - 3) : x + ww + 3]
            if (bez[z] & (cv2.dilate((l_[z] == i).astype(np.uint8), KRUG(3)) > 0)).sum() >= 7:
                v = sered(t := l_ == i)
                if not any(dal(t)[min(h - 1, round(q)), min(w - 1, round(s))] < 6 * k_ for q, s in tak):
                    dyra.append(v)
    o = np.dstack([c, N * 255]).astype(np.float32)
    W = np.maximum(np.maximum(b, M & ~svoe), np.maximum(ok | lat | sh | (lt > 0), np.abs(N - al) > 0.01))
    return o, np.maximum(W, kr & ~tv).astype(np.float32), dict(V=V, svoe=svoe, M=M, L=L, C=C, dl=dl, kus=kus, kras=kras, dyra=dyra)


def kray1(n, a):
    """слой в размере самой картинки: край считается вдвое крупнее и ужимается обратно"""
    h, w = a.shape[:2]
    p = a.copy()
    p[..., :3] = rasti(a[..., :3], a[..., 3] > 250)
    b = np.clip(cv2.resize(p, (2 * w, 2 * h), interpolation=cv2.INTER_CUBIC), 0, 255)
    o, W, d = kray(n, b, 2)
    al = o[..., 3:] / 255
    f = lambda t: cv2.resize(t, (w, h), interpolation=cv2.INTER_AREA)  # noqa: E731
    q = f(al)[..., None]
    c = np.where(q > 0.004, f(o[..., :3] * al) / np.maximum(q, 0.004), f(o[..., :3]))
    return np.dstack([c, q * 255]).astype(np.float32), f(W), d


def dlinnaya(a):
    """lapa_dl — та же лапа, предплечье продолжено своим же куском от чистого края до чистого края"""
    w, al = a.shape[1], a[..., 3] > 128
    ys, A, B, N = np.arange(380, 1150), 545, 1095, 3
    E = np.array([np.nonzero(t)[0][[0, -1]] if t.any() else (0, 0) for t in al[:1150]], np.float32)
    K = []
    for j, sg in ((0, 1), (1, -1)):
        v = np.ones(len(ys))
        for _ in range(40):
            c = np.polyfit(ys, E[ys, j], 2, w=v)
            v = np.where((E[ys, j] - np.polyval(c, ys)) * sg > 0, 1, 0.12)
        K.append(c)
    q, x = np.zeros((B + (B - A) * N, w, 4), np.float32), np.arange(w)[None]
    q[:B] = a[:B]
    lt, rt = (np.polyval(k, B) for k in K)
    pm = a * np.concatenate([a[..., 3:] / 255] * 3 + [np.ones_like(a[..., 3:])], 2)
    for n in range(N):
        y0, sy, d = B + n * (B - A), np.arange(A, B).astype(np.float32), np.arange(44)
        le, pr = (np.polyval(k, sy)[:, None] for k in K)
        mx = (le + (x - lt) / (rt - lt) * (pr - le)).astype(np.float32)
        t = cv2.remap(pm, mx, np.repeat(sy[:, None], w, 1), cv2.INTER_LINEAR, borderValue=0)
        t[..., :3] = np.clip(t[..., :3] / (np.maximum(t[..., 3:], 1) / 255), 0, 255)
        # стык: мех переходит плавно на 44 строках, край фигуры не двоится
        e = (1 - d / 44)[:, None, None] * (a[B + d][..., 3:] > 250)
        t[d, :, :3] = t[d, :, :3] * (1 - e) + a[B + d][..., :3] * e
        q[y0 : y0 + B - A] = t
    q[..., 3][q[..., 3] < 24] = 0
    return q


def para(n):
    """слои одного кота: сам, без зрачков, с закрытыми глазами — край у всех один"""
    return [x for x in (n, n + '_bz', 'zv_' + n) if x in O.NAB]


def shire(n, a):
    """pole — сколько точек добавить справа: ус на картинке уходил дальше края вырезки и обрывался по прямой"""
    return np.pad(a, ((0, 0), (0, KR.get(n, {}).get('pole', 0)), (0, 0)))


def semya(n, bylo, stalo, T=None):
    """Правка рисунка n — во все его слои: без зрачков и с закрытыми глазами тоже. Движок рисует кота именно с них, и правка одного
    главного слоя в ролике не видна. Где слой отличается от главного (глаза), остаётся он сам."""
    R = [(n, stalo)]
    for x in para(n)[1:]:
        a = O.chitat(x, T)
        k = (np.abs(a - bylo).max(2) < 3)[..., None]
        R.append((x, np.where(k, stalo, a)))
    return R


def svetloe(n, a):
    """бледные щёлочки между контуром и шерстью: где они и какого цвета там мех"""
    h, w = a.shape[:2]
    La, al = v_lab(a[..., :3]), a[..., 3]
    L, C = La[..., 0], np.hypot(La[..., 1], La[..., 2])
    r = cv2.distanceTransform((al >= 100).astype(np.uint8), cv2.DIST_L2, 5)
    sv = (L > 57) & (C < 16) & (al > 60)
    for k in ('svet', 'kart', 'kart_svet', 'ostav'):
        for p in KR.get(n, {}).get(k, []):
            sv &= O.poligon(h, w, p) < 0.5
    k, l_, st, _ = chasti(sv, 8)
    M = np.zeros((h, w), bool)
    for i in np.nonzero((st[:, 4] >= 4) & (st[:, 4] < 6000))[0]:
        x, y, ww, hh, _ = st[i]
        q = np.s_[max(0, y - 9) : y + hh + 9, max(0, x - 9) : x + ww + 9]
        t = l_[q] == i
        o = (cv2.dilate(t.astype(np.uint8), KRUG(15)) > 0) & ~t & (al[q] > 200)
        if r[q][t].min() <= 7 and o.sum() > 20 and np.median(L[q][o]) < 42:
            M[q] |= t
    if not M.any():
        return None
    M = (cv2.dilate(M.astype(np.uint8), KRUG(5)) > 0) & (L > 42) & (C < 24)
    f = (L > 20) & (L < 50) & (C < 24) & (al > 250) & ~M
    P = ton(a[..., :3], f) + (a[..., :3] - cv2.GaussianBlur(a[..., :3], (0, 0), 4)) * 0.12
    return P, cv2.GaussianBlur(M.astype(np.float32), (0, 0), 0.7)[..., None]


def krai(n, a, meh):
    """Весь край слоя: контур с картинки, у меха — ещё бледные щёлочки и просветы. Отдаёт слой, где правлено, и места,
    которые программа решить не смогла. Новая вырезка проходит его сразу (zhivoy/vyrezat.py)."""
    # у куклы исходной картинки нет: её край нарисован владельцем, правятся только бледные щёлочки
    o, W, i = (kray1 if IST[n].get('m') == 1 else kray)(n, a) if n in IST else (a, np.zeros(a.shape[:2], np.float32), {})
    sl = svetloe(n, o) if meh else None
    if sl:
        o = np.dstack([o[..., :3] * (1 - sl[1]) + sl[0] * sl[1], o[..., 3]])
        W = np.maximum(W, (sl[1][..., 0] > 0.01) * 1.0).astype(np.float32)
    if meh and (z := zakryt(o)) is not o:
        W = np.maximum(W, (np.abs(z - o).max(2) > 0) * 1.0).astype(np.float32)
        o = z
    return o, W, [(n, t, *v) for t in CHTO for v in i.get(t, [])]


def slit(a, o, W, k=None):
    """слой a, где правка W взята из o"""
    k = np.clip(W[..., None] if k is None else k, 0, 1)
    return np.dstack([a[..., :3] * (1 - k) + o[..., :3] * k, np.where(W > 0, o[..., 3], a[..., 3])])


def odin(q):
    n, T, KUDA = q
    R, lin = [], []
    o = W = a0 = None
    for x in para(n):
        a = shire(n, O.chitat(x, T))
        if o is None:
            a0 = a
            o, W, lin = krai(n, a, O.NAB[n]['p'] in ('koty', 'lapy'))
        # правка края общая; где слой отличается от главного (глаза), остаётся он сам
        sv = (np.abs(a - a0).max(2) > 2) & (a[..., 3] > 250)
        k = cv2.GaussianBlur(np.where(sv, 0, W).astype(np.float32), (0, 0), 0.6)[..., None] * ~sv[..., None] if x != n else W[..., None]
        r = slit(a, o, W, k)
        f = os.path.join(KUDA, x + '.png')
        Image.fromarray(np.clip(np.round(r), 0, 255).astype(np.uint8)).save(f, compress_level=1)
        R.append({'s': x, 'f': f})
    if KR.get(n, {}).get('pole') and 'zr_' + n in O.NAB:
        f = os.path.join(KUDA, f'zr_{n}.png')
        Image.fromarray(shire(n, O.chitat('zr_' + n, T)).astype(np.uint8)).save(f, compress_level=1)
        R.append({'s': 'zr_' + n, 'f': f})
    if n == 'lapa_kota':
        f = os.path.join(KUDA, 'lapa_dl.png')
        Image.fromarray(np.clip(np.round(dlinnaya(r)), 0, 255).astype(np.uint8)).save(f, compress_level=1)
        R.append({'s': 'lapa_dl', 'f': f})
    return R, lin


CHTO = {
    'dl': 'тонкая линия уходит дальше вырезки. Ус — обведи в usy; чужая вещь — точка в obr (обрубок убрать) или chuzh',
    'kus': 'на картинке здесь тёмное, а в слое пусто. Прядь или лапа — точка в pryad; чужая вещь — точка в chuzh',
    'kras': 'пропала краска внутри контура: контур здесь разорван — обведи место в zalit или дорисуй liniya',
    'dyra': 'сквозь шерсть виден фон. На картинке здесь мех — обведи в latka; клочок тени или дыма — в ubrat; '
    'просвет такой и на картинке — точка в tak',
}


def main():
    O.G.netronutye()
    A = sys.argv[1:]
    T = A.pop(A.index('--iz') + 1) if '--iz' in A else None
    A = [x for x in A if x != '--iz']
    # коты и лапы — все, у кого есть картинка; из вещей — только со сплошным контуром тушью, остальные правит veshchi.py
    svoi = [n for n in IST if O.NAB.get(n, {}).get('p') in ('koty', 'lapy') or KR.get(n, {}).get('tush')]
    svoi += [n for n in ('kot_ved', 'kot_ved_t', 'np_kot', 'np_kot_c') if n in O.NAB]
    KUDA, L = A[0], A[1:] or svoi
    os.makedirs(KUDA, exist_ok=True)
    with ProcessPoolExecutor(4) as e:
        R = list(e.map(odin, [(n, T, KUDA) for n in L]))
    lin, R = [x for _, v in R for x in v], [x for v, _ in R for x in v]
    with open(os.path.join(KUDA, 'spisok.json'), 'w', encoding='utf8') as f:
        json.dump(R, f, ensure_ascii=False, indent=0)
    print('слоёв:', len(R))
    for n, t, x, y in lin:
        print(f'{n} {x},{y}: {CHTO[t]}')
    if lin:
        raise SystemExit(1)


if __name__ == '__main__':
    cv2.setNumThreads(1)
    main()
