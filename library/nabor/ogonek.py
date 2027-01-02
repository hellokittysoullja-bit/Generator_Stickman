"""Огонёк на хвосте: пламя целиком, с ножкой, и кончик хвоста, из которого оно растёт.

Раньше пламя было срезано снизу ровной чертой и стояло на хвосте наклейкой. На картинках владельца у огонька узкая ножка: контур
сходится книзу, две чёрточки уходят в мех, шерсть вокруг подсвечена рыжим. Отсюда и берётся и пламя, и верх хвоста — с одной картинки.

python3 library/nabor/ogonek.py ПАПКА [--iz ПАПКА_ГЛАЗ] [имя…]    пламя (ogon_n, ogon_z, ogon_g) и коты с настоящим верхом хвоста — слои
в PNG, spisok.json для library/nabor/upakovat.py и pozy.json с точкой, где растёт огонёк. --iz — откуда брать слои, которые уже
поправил glaza.py (иначе — из набора). Новый кот с огоньком: запись в hvosty.json, дальше всё само.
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
import glaza as G  # noqa: E402
from glaza import faktura  # noqa: E402
from kukla import gladko, shtrih  # noqa: E402

# картинка владельца; нога — где ножка пламени входит в мех, w — ширина пламени
ISTOK, NOGA, SH = '2026-12-10_owner_kot_noutbuk_telefon_3b886d30.png', (193.6, 417.5), 80.0
TUSH = np.array([16, 13, 13], np.float32)


def poligon(h, w, P, k=1.0, x0=0.0, y0=0.0):
    """многоугольник с мягким краем; точки — на картинке, k — увеличение, x0 и y0 — начало вырезки"""
    m, q = np.zeros((h, w), np.uint8), 16
    cv2.fillPoly(m, [np.round((((np.array(P, np.float64) - [x0, y0]) + 0.5) * k - 0.5) * q).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def lab(a):
    L = cv2.cvtColor(np.clip(a[..., :3], 0, 255).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    return L[..., 0], L[..., 1], L[..., 2]


def KRUG(n):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))


def istok():
    with Image.open(os.path.join(D, '..', 'cat', 'originals', ISTOK)) as im:
        return np.array(im.convert('RGB')).astype(np.float32)


def rezche(x, a, b):
    """x ниже a — 0, выше b — 1, между ними плавно"""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ryadom(a, m, s):
    """где маска пуста — цвет от ближайших закрашенных мест, где полна — рисунок как есть"""
    o, z = np.zeros_like(a), np.zeros(a.shape[:2], np.float32)
    for k in (1, 2.2, 5, 12):
        q = cv2.GaussianBlur(m, (0, 0), s * k)
        v = cv2.GaussianBlur(a * m[..., None], (0, 0), s * k) / np.maximum(q, 1e-5)[..., None]
        d = np.clip(q / 0.2, 0, 1) * (1 - z)
        o, z = o + v * d[..., None], z + d
    m = cv2.GaussianBlur(m, (0, 0), s * 0.35)[..., None] * (m > 0)[..., None]
    return a * m + (o + v * (1 - z)[..., None]) * (1 - m)


def plamya(K=5):
    """пламя с ножкой с картинки владельца, увеличенное в K раз: чистый контур тушью, прозрачный фон, ножка тает в меху.
    Отдаёт рисунок и точку ножки на нём"""
    x0, y0, x1, y1 = 148, 296, 248, 430
    a = cv2.resize(istok()[y0:y1, x0:x1], None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
    h, w = a.shape[:2]
    L, u, v = lab(a)
    # фон — бумага, до которой можно дойти снаружи; мех хвоста отрезан по ножке
    nozhka = poligon(
        h,
        w,
        [(148, 296), (248, 296), (248, 413), (203.4, 413), (200.4, 415.4), (201.6, 418), (206, 421), (206, 426), (177, 426)]
        + [(177, 420.5), (185.6, 417.6), (186.8, 415.4), (185.6, 413), (148, 413)],
        K,
        x0,
        y0,
    )
    bum = ((L > 70) & (np.hypot(u, v) < 20)) | (nozhka < 0.5)
    _, l_ = cv2.connectedComponents(bum.astype(np.uint8))
    bum = np.isin(l_, np.unique(np.concatenate([l_[0], l_[:, 0], l_[:, -1]]))) & bum
    F = (~bum).astype(np.uint8)
    n, l_, st, _ = cv2.connectedComponentsWithStats(F)
    F = (l_ == 1 + int(st[1:, 4].argmax())).astype(np.uint8)
    # рваные обрывки туши снаружи внизу слева
    z = np.s_[int((390 - y0) * K) : int((411 - y0) * K), : int((176 - x0) * K)]
    q = cv2.morphologyEx(F, cv2.MORPH_OPEN, KRUG(int(9 * K) | 1))
    F[z] = (cv2.GaussianBlur(q.astype(np.float32), (0, 0), 1.6 * K) > 0.47)[z]
    sd = cv2.distanceTransform(F, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - F, cv2.DIST_L2, 5)
    sd = cv2.GaussianBlur(sd, (0, 0), 0.42 * K)
    al = rezche(sd, -0.2 * K, 0.2 * K)
    # контур: тушь до внутреннего края, без бумаги и без серой полосы; внутри — рисунок как есть
    tu = rezche(-cv2.GaussianBlur(L, (0, 0), 0.12 * K), -46, -26) * (sd < 6.2 * K)
    tu = np.maximum(tu, 1 - rezche(sd, 0.7 * K, 1.4 * K))
    chern = poligon(h, w, [(228, 364), (233.4, 364), (233.4, 382), (226, 382)], K, x0, y0) > 0.5  # лишний штрих справа внутри пламени
    tu = np.where(chern & (sd > 3.3 * K), 0, tu)
    tu[z] = np.maximum(tu, 1 - rezche(sd, 2.6 * K, 3.4 * K))[z]
    zh = (L > 50) & (np.hypot(u, v) > 40) & (sd > 2.4 * K) & ~chern
    zh = cv2.erode(zh.astype(np.uint8), KRUG(int(0.9 * K) | 1)) | ((sd > 7 * K) & ~chern)
    f = ryadom(a, zh.astype(np.float32), 0.7 * K)
    o = f * (1 - tu[..., None]) + TUSH * tu[..., None]
    # ножка тает в меху: ниже меха остаётся только рыжее, которое уже есть на хвосте
    y = (np.arange(h, dtype=np.float32)[:, None] + 0.5) / K - 0.5 + y0
    al = al * np.minimum(nozhka * 1.02, 1) * (1 - rezche(y, 418.5, 423.5))
    X0, X1 = int((155.5 - x0) * K), int((240.5 - x0) * K)
    Y0, Y1 = int((303 - y0) * K), int((424.5 - y0) * K)
    o = np.dstack([o, al * 255])[Y0:Y1, X0:X1]
    return o, ((NOGA[0] - x0 + 0.5) * K - 0.5 - X0, (NOGA[1] - y0 + 0.5) * K - 0.5 - Y0)


def cveta(p, dL, kC, du, dv, sm=0.0):
    """другое состояние огонька: светлее или темнее, насыщеннее, краснее или желтее; тушь остаётся тушью"""
    q = cv2.cvtColor(np.clip(p[..., :3], 0, 255).astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    m = rezche(q[..., 0], 18, 48)
    L = q[..., 0] + (dL + sm * (q[..., 0] - 70)) * m
    q = np.dstack([np.clip(L, 0, 99), q[..., 1] * (1 + (kC - 1) * m) + du * m, q[..., 2] * (1 + (kC - 1) * m) + dv * m])
    o = p.copy()
    o[..., :3] = np.clip(cv2.cvtColor(q.astype(np.float32), cv2.COLOR_LAB2RGB) * 255, 0, 255)
    return o


# Верх хвоста возвращается с исходной картинки: когда-то он был срезан вместе с пламенем и дорисован грубо. f, dx, dy — картинка и её сдвиг
# в слое (масштаб ровно 2), duga — по середине линии туши через место, где стояло пламя, sh — где этой линии на картинке не видно,
# noga — куда встаёт ножка, yama — что осталось от пламени внутри меха: закрывается мехом рядом. Всё — в точках слоя
with open(os.path.join(D, 'hvosty.json'), encoding='utf8') as f_, open(os.path.join(G.ISH, 'nabor.json'), encoding='utf8') as g_:
    HV, NAB = json.load(f_), json.load(g_)


def chitat(n, T=None):
    """слой из папки T, а если его там нет — из набора"""
    f = os.path.join(T, n + '.png') if T else ''
    if os.path.exists(f):
        with Image.open(f) as im:
            return np.array(im.convert('RGBA')).astype(np.float32)
    return G.sloy(n).astype(np.float32)


def ishod(n, h, w):
    """исходная картинка в точках слоя"""
    q = HV[n]
    if q['f'][-4] != '.':
        # тот же кот с настоящим огоньком есть в наборе
        a = G.sloy(q['f']).astype(np.float32)
        return a[..., :3] * a[..., 3:] / 255 + 255 * (1 - a[..., 3:] / 255)
    with Image.open(os.path.join(D, '..', 'cat', 'originals', q['f'])) as im:
        u = np.array(im.convert('RGB')).astype(np.float32)
    u = np.clip(cv2.resize(u, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4), 0, 255)
    o, (x, y) = np.full((h, w, 3), 255, np.float32), (q['dx'], q['dy'])
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(w, x + u.shape[1]), min(h, y + u.shape[0])
    o[Y0:Y1, X0:X1] = u[Y0 - y : Y1 - y, X0 - x : X1 - x]
    return o


def v_lab(a):
    return cv2.cvtColor((np.clip(a, 0, 255) / 255).astype(np.float32), cv2.COLOR_RGB2LAB)


def iz_lab(a):
    return np.clip(cv2.cvtColor(a.astype(np.float32), cv2.COLOR_LAB2RGB) * 255, 0, 255)


def kraska(u, a, m):
    """цвета картинки → цвета слоя (слой когда-то подкрашен): светлота — плавной кривой по парам точек соседнего меха, серый мех — того же
    оттенка, что в слое; рыжий свет остаётся рыжим, чуть сочнее"""
    U, A = (v_lab(cv2.GaussianBlur(t[..., :3], (0, 0), 1.6)[::2, ::2])[m[::2, ::2]] for t in (u, a))
    k = (np.hypot(U[:, 1], U[:, 2]) < 14) & (U[:, 0] < 72)
    x, y, w = U[k, 0] / 100, A[k, 0], np.ones(k.sum())
    F = np.stack([np.ones_like(x), x, x * x], 1)
    for _ in range(5):
        c = np.linalg.solve((F * w[:, None]).T @ F + np.diag([1e-3, 1e-3, 40]), (F * w[:, None]).T @ y)
        w = 1 / (1 + (np.abs(F @ c - y) / 3) ** 2)
    s = [float(np.median((A[k, i] - U[k, i])[w > 0.5])) for i in (1, 2)]
    sr = [float(np.median(U[k, i][w > 0.5])) for i in (1, 2)]

    def f(t):
        q = v_lab(t)
        L = q[..., 0] / 100
        # выше серого меха кривая идёт дальше прямой: светлое и рыжее не темнеет и не выгорает
        L1 = np.clip(L, 0, 0.62)
        o = c[0] + c[1] * L1 + c[2] * L1 * L1 + np.clip(L - 0.62, 0, 1) * 80
        ca, cb = q[..., 1] - sr[0], q[..., 2] - sr[1]
        n = 1 + 0.22 * rezche(np.hypot(ca, cb), 8, 30)
        return iz_lab(np.dstack([np.clip(o, 0, 99), sr[0] + s[0] + ca * n, sr[1] + s[1] + cb * n]))

    return f, float(np.median(np.abs(F @ c - y)))


def mehom(V, M, zn, seed=3):
    """закрыть место M мехом: цвет — от краёв места, штрихи и зерно — с меха рядом (zn)"""
    g = cv2.GaussianBlur
    n = ryadom(g(V, (0, 0), 1.2), ((~M) & zn).astype(np.float32), 5)
    q = (zn & ~M).astype(np.float32)
    sr = g(V * q[..., None], (0, 0), 7) / np.maximum(g(q, (0, 0), 7), 1e-3)[..., None]
    f = faktura((V - sr) * q[..., None], cv2.erode(q.astype(np.uint8), KRUG(9)) > 0, M, seed)
    return n + f


def verh_hvosta(n, a):
    """верх хвоста с исходной картинки: цвет, прозрачность и где он ложится в слой (0…1); координаты куска"""
    q, (h, w) = HV[n], a.shape[:2]
    (X, Y), d = q['noga'], q.get('d', 200)
    x0, y0, x1, y1 = (max(0, int(X - 2.1 * d)), max(0, int(Y - 1.2 * d)), min(w, int(X + 2.1 * d)), min(h, int(Y + 2.2 * d)))
    u = ishod(n, h, w)
    m = cv2.erode((a[..., 3] > 250).astype(np.uint8), KRUG(7)) > 0
    m[max(0, int(Y - 2 * d)) : int(Y + 0.35 * d), max(0, int(X - 1.2 * d)) : int(X + 1.2 * d)] = 0
    ok = np.s_[max(0, int(Y - 0.5 * d)) : int(Y + 2.6 * d), max(0, int(X - 2 * d)) : int(X + 2 * d)]
    cv_, osh = kraska(u[ok], a[ok], m[ok])
    S = np.s_[y0:y1, x0:x1]
    U = u[S]
    H, W = U.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    L, ca, cb = lab(U)
    C = np.hypot(ca, cb)
    dg = gladko(np.array(q['duga'], np.float64) - [x0, y0])
    # выше дуги — пламя, дым и свет на бумаге: не хвост
    vr = np.array(q.get('verh', np.array(gladko(q['duga'])) - [0, q.get('tol', 3.2)]), np.float64) - [x0, y0]
    lv, pr = (e if g is None else g - x0 for g, e in zip(q.get('gr', (None, None)), (vr[0, 0], vr[-1, 0]), strict=True))
    nad = (xx >= lv) & (xx <= pr) & (yy < np.interp(xx, vr[:, 0], vr[:, 1]))
    bum = np.median(U[(L > 80) & (C < 24)], 0) if ((L > 80) & (C < 24)).sum() > 500 else np.array([250, 248, 245.0])
    Lb = float(v_lab(bum[None, None])[0, 0, 0])
    M = np.zeros((H, W), np.float32)
    for p in q.get('yama', []):
        M = np.maximum(M, poligon(H, W, p, 1, x0, y0))
    F = (L < (Lb + 12) * 0.62) | ((C > 30) & (yy > np.interp(xx, dg[:, 0], dg[:, 1]))) | (M > 0.5)
    for p in q.get('bez', []):  # чужая вещь на картинке вплотную к хвосту
        F &= poligon(H, W, p, 1, x0, y0) < 0.5
    sem = min(H - 1, int(Y - y0 + 0.28 * d)), int(X - x0)
    l_ = cv2.connectedComponents(F.astype(np.uint8))[1]
    # усы, ухо, паутина рядом — свои куски туши, которые есть и в слое: их не трогать. Линии внутри старого пламени — не они
    est = (v_lab(a[S][..., :3])[..., 0] < 62) & (a[S][..., 3] > 150)
    vne = (np.abs(xx - X + x0) > 0.62 * d) | (yy > Y - y0 + 0.3 * d)
    n_, v_, w_ = (np.bincount(l_.ravel(), t, l_.max() + 1) for t in (None, est.ravel(), vne.ravel()))
    chuzhoe = F & (l_ != l_[sem]) & ((v_ > 0.7 * n_) & (n_ > 70) & (w_ > 0.35 * n_))[l_]
    F &= ~nad
    l_ = cv2.connectedComponents(F.astype(np.uint8))[1]
    F = l_ == l_[sem]
    # светлые точки внутри меха — мех, а не дырки
    k, l_, st, _ = cv2.connectedComponentsWithStats((~F).astype(np.uint8))
    F |= (st[l_, 4] < 60) & (l_ > 0)
    sd = cv2.distanceTransform(F.astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((~F).astype(np.uint8), cv2.DIST_L2, 5)
    sd = cv2.GaussianBlur(sd, (0, 0), 0.9)
    al = rezche(sd, -0.9, 1.1)
    V = cv_(U)
    if q.get('ryzh') or q.get('ton'):
        # рыжего на картинке больше, чем на остальном коте, — дальше от огонька оно гаснет; ton — поворот оттенка
        t = v_lab(V)
        k_ = 1 - (1 - q.get('ryzh', 1)) * rezche(np.hypot(xx - X + x0, (yy - Y + y0) * 1.3), 0.25 * d, 0.95 * d)
        c_, s_ = np.cos(np.radians(q.get('ton', 0))), np.sin(np.radians(q.get('ton', 0)))
        V = iz_lab(np.dstack([t[..., 0], (t[..., 1] * c_ - t[..., 2] * s_) * k_, (t[..., 1] * s_ + t[..., 2] * c_) * k_]))
    if q.get('yama'):
        M = cv2.dilate(M, KRUG(2 * int(q.get('shire', 0.035) * d) + 1)) * (yy > np.interp(xx, dg[:, 0], dg[:, 1]) - 2)
        zn = (sd > 9) & (np.abs(xx - X + x0) < 1.1 * d) & (yy < Y - y0 + 0.75 * d)
        N = mehom(V, M > 0.02, zn)
        M = cv2.GaussianBlur(M, (0, 0), 2.2)[..., None]
        V = V * (1 - M) + N * M
    # край: цвет берётся на полтора-два пикселя глубже, чтобы бумага не светилась каймой
    gl = (sd > 1.9).astype(np.uint8)
    _, bl = cv2.distanceTransformWithLabels(1 - gl, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    gde = np.zeros((bl.max() + 1, 2), int)
    gde[bl[gl > 0]] = np.argwhere(gl > 0)
    bz = V[gde[bl][..., 0], gde[bl][..., 1]]
    t = rezche(sd, 1.2, 2.6)[..., None]
    R = np.dstack([V * t + bz * (1 - t), al * 255])
    a_, b_ = q['sh']
    P = dg[(dg[:, 0] >= a_ - x0) & (dg[:, 0] <= b_ - x0)]
    tl = q.get('tl', 6)
    R = shtrih(R, P[:: max(1, len(P) // 12)], [[0, tl * 0.4], [0.25, tl], [0.75, tl], [1, tl * 0.4]], 3, TUSH)
    if q.get('svet'):
        R = osvetit(R, X - x0, Y - y0, d, q)
    return R, S, osh, chuzhoe


def kray_sverhu(al, X, d):
    """верхний край хвоста плавной кривой: высота для каждого столбца куска; пряди и кончики не в счёт"""
    H, W = al.shape
    x = np.arange(max(0, int(X - 0.85 * d)), min(W, int(X + 0.85 * d)))
    k = al[:, x] > 128
    y = np.where(k.any(0), k.argmax(0), H).astype(np.float64)
    t, w = (x - X) / d, (y < H - 1).astype(np.float64) * np.exp(-(((x - X) / (0.5 * d)) ** 2))
    F = np.stack([np.ones_like(t), t, t * t, t**3], 1)
    for _ in range(8):
        c = np.linalg.solve((F * w[:, None]).T @ F + np.diag([1e-6, 1e-4, 1e-4, 1e-2]), (F * w[:, None]).T @ y)
        w = w * 0 + np.exp(-(((x - X) / (0.5 * d)) ** 2)) / (1 + ((F @ c - y) / (0.03 * d)) ** 2)
    t = np.clip((np.arange(W) - X) / d, -0.85, 0.85)
    return (np.stack([np.ones_like(t), t, t * t, t**3], 1) @ c).astype(np.float32)


_SVET = {}


def svet():
    """тёплый свет огонька на мехе — мазки с картинки владельца (кот у постели, z_pos): цвет и плотность в долях ширины пламени"""
    if not _SVET:
        R, S = verh_hvosta('z_pos', G.sloy('z_pos').astype(np.float32))[:2]
        q = HV['z_pos']
        X, d = q['noga'][0] - S[1].start, q['d']
        y = kray_sverhu(R[..., 3], X, d)
        u, v = np.meshgrid(np.linspace(-0.8, 0.8, 641, dtype=np.float32), np.linspace(-0.06, 0.54, 241, dtype=np.float32))
        mx = X + u * d
        t = cv2.remap(R[..., :3].astype(np.float32), mx, np.interp(mx, np.arange(len(y)), y).astype(np.float32) + v * d, cv2.INTER_CUBIC)
        q = v_lab(t)
        k = rezche(np.hypot(q[..., 1], q[..., 2]), 14, 56) * (q[..., 0] > 24)
        # сквозь линии туши свет продолжается: плотность и цвет — от соседних мест
        m = (q[..., 0] > 30).astype(np.float32)
        k = ryadom(np.repeat(k[..., None], 3, 2).astype(np.float32), m, 3)[..., 0]
        c = ryadom(t, (k > 0.45).astype(np.float32) * m, 4)
        k *= rezche(0.8 - np.abs(u), 0, 0.25) * (1 - rezche(v, 0.3, 0.52))
        _SVET['v'] = np.dstack([c, k])
    return _SVET['v']


def osvetit(R, X, Y, d, q):
    """положить тёплый свет на мех под огоньком: мазки идут вдоль края хвоста, тушь остаётся тушью. X, Y — ножка, d — ширина пламени;
    svet — сила, svet_d — ширина, svet_h — высота мазков"""
    H, W = R.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # только сам хвост: прядь щеки или уха рядом — отдельный кусок, на него свет не ложится
    m = (R[..., 3] > 128) & (np.abs(xx - X) < 0.86 * d) & (yy > Y - 0.3 * d) & (yy < Y + 0.62 * d)
    l_ = cv2.connectedComponents(m.astype(np.uint8))[1]
    m = l_ == l_[min(H - 1, int(Y + 0.14 * d)), int(X)]
    y, d = kray_sverhu(m * 255, X, d), d * q.get('svet_d', 1)
    u, v = (xx - X) / d, (yy - y[None]) / (d * q.get('svet_h', 1))
    t = cv2.remap(svet(), (u + 0.8) * 400, (v + 0.06) * 400, cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    L = v_lab(R[..., :3])[..., 0]
    k = (t[..., 3] * q.get('svet', 1) * rezche(L, 14, 30) * cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1))[..., None]
    o = R.copy()
    o[..., :3] = R[..., :3] * (1 - k) + np.clip(t[..., :3] * (0.72 + 0.28 * np.clip(L / 42, 0.5, 1.5))[..., None], 0, 255) * k
    return o


def chistyj_fon(A, al, m, dal):
    """фон картинки у хвоста (ближе dal) без старых чёрточек: что темнее соседней бумаги или обивки — берётся рядом"""
    L = v_lab(A[..., :3])[..., 0]
    sv = ((al < 4) & (L > 45)).astype(np.float32)
    f = cv2.GaussianBlur(L * sv, (0, 0), 24) / np.maximum(cv2.GaussianBlur(sv, (0, 0), 24), 1e-3)
    r = cv2.distanceTransform((al < 128).astype(np.uint8), cv2.DIST_L2, 5)
    plo = cv2.dilate(((L < f - 6) & (al < 250) & (r < dal) & m).astype(np.uint8), KRUG(9)) > 0
    ok = ~plo & (al < 4) & (L > f - 14)
    zer = (A[..., :3] - cv2.GaussianBlur(A[..., :3], (0, 0), 5)) * ok[..., None]
    zer = faktura(zer, cv2.erode(ok.astype(np.uint8), KRUG(21)) > 0, plo)
    return np.where(plo[..., None], ryadom(A[..., :3], ok.astype(np.float32), 5) + zer, A[..., :3])


def zakryt(V, M, zn):
    """закрыть место M стеной или бумагой рядом (zn): цвет плавно от краёв, зерно настоящее"""
    q = (zn & ~M).astype(np.float32)
    zer = faktura((V - cv2.GaussianBlur(V, (0, 0), 6)) * q[..., None], cv2.erode(q.astype(np.uint8), KRUG(25)) > 0, M)
    m = cv2.GaussianBlur(cv2.dilate(M.astype(np.uint8), KRUG(7)).astype(np.float32), (0, 0), 3)[..., None]
    return V * (1 - m) + (ryadom(cv2.GaussianBlur(V, (0, 0), 3), cv2.erode(q, KRUG(9)), 12) + zer) * m


def nochyu(n, a):
    """ночная картинка целиком: пламя убрано с исходника — выше линии хвоста стена, ниже мех, сама линия проведена"""
    q, (h, w) = HV[n], a.shape[:2]
    (X, Y), d = q['noga'], q['d']
    S = np.s_[max(0, int(Y - 2.2 * d)) : min(h, int(Y + 1.2 * d)), max(0, int(X - 1.7 * d)) : min(w, int(X + 1.7 * d))]
    y0, x0 = S[0].start, S[1].start
    U = ishod(n, h, w)[S]
    H, W = U.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dg = gladko(np.array(q['duga'], np.float64) - [x0, y0])
    niz = yy - np.interp(xx, dg[:, 0], dg[:, 1])
    P, M = (np.maximum.reduce([poligon(H, W, p, 1, x0, y0) for p in q[k]]) > 0.5 for k in ('plam', 'yama'))
    L = v_lab(cv2.GaussianBlur(U, (0, 0), 2))[..., 0]
    st = L > float(np.median(L[(niz < -0.3 * d) & ~P])) - 9
    V = zakryt(U, P & (niz < 1), cv2.erode((st & (niz < -3)).astype(np.uint8), KRUG(5)) > 0)
    M = (M | (P & (niz > -1))) & (niz > -3)
    m = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 2)[..., None]
    V = V * (1 - m) + mehom(U, M, (niz > 7) & (niz < 0.7 * d) & (np.abs(xx - X + x0) < 1.1 * d)) * m
    a_, b_ = q['sh']
    t, tl = dg[(dg[:, 0] >= a_ - x0) & (dg[:, 0] <= b_ - x0)], q.get('tl', 6)
    R = np.dstack([V, np.full((H, W), 255, np.float32)])
    R = shtrih(R, t[:: max(1, len(t) // 12)], [[0, tl * 0.4], [0.25, tl], [0.75, tl], [1, tl * 0.4]], 3, TUSH)
    return S, R, cv2.GaussianBlur(poligon(H, W, q['gde'], 1, x0, y0), (0, 0), 5)


def hvost(n, T=None):
    """поза с настоящим верхом хвоста: отдаёт место в слое, кусок рисунка и где он ложится (0…1); остальной слой не тронут"""
    a = chitat(n, T)
    q = HV[n]
    if q.get('cel'):
        # верх хвоста на слое настоящий: к нему добавляется только тёплый свет
        (X, Y), d, (h, w) = q['noga'], q['d'], a.shape[:2]
        S = np.s_[max(0, int(Y - 0.6 * d)) : min(h, int(Y + 1.2 * d)), max(0, int(X - 1.1 * d)) : min(w, int(X + 1.1 * d))]
        R = osvetit(a[S], X - S[1].start, Y - S[0].start, d, q)
        return S, R, np.ones(R.shape[:2], np.float32)
    if q.get('plam'):
        return nochyu(n, a)
    R, S, _, chuzhoe = verh_hvosta(n, a)
    A, (X, Y), d = a[S], (q['noga'][0] - S[1].start, q['noga'][1] - S[0].start), q['d']
    H, W = A.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lv, pr, vv, vn = q.get('mesto', (1.9, 1.9, 1.05, 1.9))  # сколько брать влево, вправо, вверх и вниз — в ширинах пламени
    myag = rezche(np.minimum(xx - X + lv * d, X + pr * d - xx), 0, 0.25 * d) * rezche(Y + vn * d - yy, 0, 0.35 * d) * (yy > Y - vv * d)
    gde = (myag > 0) & ~cv2.dilate(chuzhoe.astype(np.uint8), KRUG(7)).astype(bool)
    for p in q.get('ostav', []):  # вещь рядом, которая на слое уже хорошая
        gde &= poligon(H, W, p, 1, S[1].start, S[0].start) < 0.5

    def g(t):
        k = t[..., 3:] / 255
        return cv2.GaussianBlur(t[..., :3] * k + 128 * (1 - k), (0, 0), 1.5)

    if (A[..., 3] > 250).mean() > 0.995:
        # картинка целиком: под хвостом — чистый фон
        fon = chistyj_fon(A, R[..., 3], gde, q.get('dal', 0.2) * d)
        k = R[..., 3:] / 255
        R = np.dstack([R[..., :3] * k + fon * (1 - k), np.full((H, W), 255, np.float32)])
    m = ((np.abs(g(R) - g(A)).max(-1) > 10) & gde).astype(np.uint8)
    l_ = cv2.connectedComponents(cv2.dilate(m, KRUG(9)))[1]
    m = np.isin(l_, np.unique(l_[(np.abs(xx - X) < 0.8 * d) & (yy < Y + 0.3 * d) & (m > 0)])) & (l_ > 0)
    w = cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8), KRUG(13)).astype(np.float32), (0, 0), 4) * gde * myag
    return S, R, w


def polozhit(a, S, R, w):
    """кусок R в слой a: цвет складывается вместе с прозрачностью, каймы нет"""
    o, A = a.copy(), a[S]
    al = A[..., 3] * (1 - w) + R[..., 3] * w
    c = A[..., :3] * (A[..., 3] * (1 - w))[..., None] + R[..., :3] * (R[..., 3] * w)[..., None]
    o[S] = np.dstack([np.where((al > 0.5)[..., None], c / np.maximum(al, 0.5)[..., None], R[..., :3]), al])
    return o


def sdelat(arg):
    """все слои одной позы (сам кот, без зрачков, с закрытыми глазами) — с одним и тем же верхом хвоста"""
    n, iz, T = arg
    S, R, w = hvost(n, iz)
    sl = []
    for m in (n, n + '_bz', 'zv_' + n):
        if m not in NAB:
            continue
        o = polozhit(chitat(m, iz), S, R, w)
        for p in HV[n].get('chist', []):  # обрывок старого дыма рядом
            q = np.array(p)
            C = np.s_[max(0, int(q[:, 1].min()) - 90) : int(q[:, 1].max()) + 90, max(0, int(q[:, 0].min()) - 90) : int(q[:, 0].max()) + 90]
            k = o[C]
            M = poligon(*k.shape[:2], p, 1, C[1].start, C[0].start) > 0.5
            k[..., :3] = zakryt(k[..., :3], M, v_lab(k[..., :3])[..., 0] > 25)
        Image.fromarray(np.clip(o, 0, 255).round().astype(np.uint8)).save(os.path.join(T, m + '.png'), compress_level=1)
        sl.append({'s': m, 'f': os.path.join(T, m + '.png')})
    return n, sl


if __name__ == '__main__':
    cv2.setNumThreads(1)  # до первого вызова: иначе потоки OpenCV повисают в дочерних процессах
    G.netronutye()
    A = sys.argv[1:]
    iz = os.path.abspath(A.pop(A.index('--iz') + 1)) if '--iz' in A else None
    A = [t for t in A if t != '--iz']
    T, im_ = os.path.abspath(A[0]), A[1:] or list(HV)
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(G.ISH, 'pozy.json'), encoding='utf8') as f:
        POZ = json.load(f)
    SP = []
    if len(A) == 1:
        p, nog = plamya()
        print('пламя', p.shape, 'ножка', [round(t, 1) for t in nog])
        for n, q in (('ogon_n', p), ('ogon_z', cveta(p, -15, 0.92, 6, -14, 0.25)), ('ogon_g', cveta(p, 6, 1.02, -17, 12))):
            Image.fromarray(np.clip(q, 0, 255).round().astype(np.uint8)).save(os.path.join(T, n + '.png'), compress_level=1)
            SP.append({'s': n, 'f': os.path.join(T, n + '.png')})
            POZ[n] = {'noga': [round(t, 1) for t in nog]}
    svet()
    with ProcessPoolExecutor(int(os.environ.get('POTOKI', '4'))) as ex:
        for n, sl in ex.map(sdelat, [(n, iz, T) for n in im_]):
            SP += sl
            POZ[n]['hv']['o'] = HV[n]['noga']
            POZ[n]['hv'].pop('ox', None)
    with open(os.path.join(T, 'pozy.json'), 'w', encoding='utf8') as f:
        st = [json.dumps(n) + ':' + json.dumps(p, ensure_ascii=False, separators=(',', ':')) for n, p in POZ.items()]
        f.write('{\n' + ',\n'.join(st) + '\n}\n')
    with open(os.path.join(T, 'spisok.json'), 'w', encoding='utf8') as f:
        json.dump(SP, f, ensure_ascii=False, indent=0)
    print('слоёв:', len(SP))
