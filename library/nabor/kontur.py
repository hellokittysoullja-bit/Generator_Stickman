#!/usr/bin/env python3
"""Ровный край и сплошной контур у предметов набора.

Маленький предмет, вырезанный из картинки, при увеличении показывал брак: контур бусинами, зубцы по краю, крошки и
белая бумага снаружи туши (владелец 01.01 о пуфе: «буквально края неровные»). Здесь по шагам: вдвое крупнее нейросетью →
линии сглажены вдоль самих себя → снаружи туши всё снято → край гладкий → тушь по краю сплошная.

python3 library/nabor/kontur.py ПАПКА имя …   — PNG и spisok.json для upakovat.py"""

import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, os.path.join(R, 'scripts'))
sys.path.insert(0, D)
os.environ.setdefault('UPSCALE_THREADS', '2')


def yark(f):
    """Яркость 0–255 (не по Lab: нужна только тушь против цвета)."""
    return f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114


def zalit(f, m):
    """Под прозрачным — цвет ближайшего края: иначе увеличение тянет белую кайму."""
    _, bl = cv2.distanceTransformWithLabels((~m).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(m)
    t = np.zeros((bl.max() + 1, 3), np.float32)
    t[bl[ys, xs]] = f[ys, xs, :3]
    return np.where(m[..., None], f[..., :3], t[bl])


def vdvoe(a, pole=24, raz=2):
    """Вдвое крупнее; вокруг остаётся поле в pole точек (в крупном — вдвое больше)."""
    import upscale as U

    p = pole
    f = np.pad(a, ((p, p), (p, p), (0, 0))).astype(np.float32)
    c = zalit(f, f[..., 3] > 140).clip(0, 255).astype(np.uint8)
    if raz == 1:
        return np.dstack([c, f[..., 3]]).astype(np.float32)
    h, w = c.shape[:2]
    L = np.asarray(Image.fromarray(c).resize((w * 2, h * 2), Image.LANCZOS), np.float32)
    b = U._waifu2x(c, U.session(), L).clip(0, 255)
    al = cv2.resize(f[..., 3], (w * 2, h * 2), interpolation=cv2.INTER_CUBIC).clip(0, 255)
    return np.dstack([b, al]).astype(np.float32)


def vdol(L, s=3.0):
    """Направление линий: вдоль туши, а не поперёк."""
    gx, gy = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3)
    b = [cv2.GaussianBlur(q, (0, 0), s) for q in (gx * gx, gx * gy, gy * gy)]
    u = 0.5 * np.arctan2(2 * b[1], b[0] - b[2]) + np.pi / 2
    k = np.sqrt((b[0] - b[2]) ** 2 + 4 * b[1] ** 2) / (b[0] + b[2] + 1e-3)
    return np.cos(u).astype(np.float32), np.sin(u).astype(np.float32), k


def gladko(f, n=9, s=3.0):
    """Среднее вдоль линии: бусины и зубцы сливаются, поперёк резкость прежняя."""
    tx, ty, k = vdol(yark(f), s)
    h, w = tx.shape
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    S, V = f.copy(), np.ones((h, w), np.float32)
    for zn in (1, -1):
        x, y, px, py = X.copy(), Y.copy(), tx * zn, ty * zn
        for i in range(1, n + 1):
            x += px
            y += py
            q = np.exp(-((i / n) ** 2) * 2)
            S += q * cv2.remap(f, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            V += q
            ax, ay = (cv2.remap(t, x, y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE) for t in (tx, ty))
            z = np.where(ax * px + ay * py < 0, -1, 1)
            px, py = ax * z, ay * z
    return S / V[..., None], k


def st(x, a, b):
    t = ((x - a) / (b - a)).clip(0, 1)
    return t * t * (3 - 2 * t)


def glavnoe(m, dolya=0.02):
    """Крошки прочь: остаются куски не мельче доли главного."""
    n, kk, s, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
    if n < 3:
        return m
    return np.isin(kk, [i for i in range(1, n) if s[i, 4] >= dolya * s[1:, 4].max()])


def el(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def morf(m, kak, r):
    return cv2.morphologyEx(m.astype(np.uint8), kak, el(r)) > 0 if r else m


def prosvet(a, dyr, kroshki=0):
    """Закрытые куски бумаги (между стойкой и колбой часов, в ручке, в кудрях) — прозрачные. Точка может лежать рядом с
    бумагой. kroshki — убрать и белое снаружи туши, до этой строки (ниже — белый халат)."""
    import pochinka as Q

    L, C, _ = Q.lch(a)
    if kroshki:
        pusto = a[..., 3] < 40
        svet = pusto | ((L > 70) & (C < 16))
        svet[kroshki:] = pusto[kroshki:]
        kk = cv2.connectedComponents(svet.astype(np.uint8), connectivity=4)[1]
        snar = (kk == kk[0, 0]) & (cv2.distanceTransform((~pusto).astype(np.uint8), cv2.DIST_L2, 5) < 14)
        a = a.copy()
        a[snar | ~glavnoe((a[..., 3] > 40) & ~snar)] = 0
    b = (L > 74) & (C < 14) & (a[..., 3] > 200)
    T = []
    for x, y in dyr:
        ys, xs = np.nonzero(b[max(0, y - 7) : y + 8, max(0, x - 7) : x + 8])
        assert len(ys), ('рядом нет бумаги', x, y)
        i = np.argmin((ys - min(7, y)) ** 2 + (xs - min(7, x)) ** 2)
        T.append((int(xs[i]) + max(0, x - 7), int(ys[i]) + max(0, y - 7)))
    d, kray = a.copy(), a[..., 3] < 200
    d[kray, :3] = 30  # снаружи не бумага: заливка не выходит за край
    r = Q.dyrka(d, T)
    r[kray, :3] = a[kray, :3]
    return r.round().clip(0, 255).astype(np.uint8)


def rovno(
    a,
    liniya=9.0,
    tush=92,
    glub=14,
    snyat=(),
    dobav=(),
    dyr=(),
    otkr=9,
    zakr=6,
    sglad=3.2,
    dolya=0.02,
    bez=(),
    tolsto=11,
    cvet=None,
    raz=2,
    kras=(),
    tolko=None,
):
    """a — RGBA набора. liniya — толщина туши в крупном (0 — линию не вести), tush — темнее этого = тушь, glub — на сколько
    снимать бумагу снаружи туши, snyat/dobav — многоугольники в точках набора: убрать или достроить, dyr — точки бумаги в просветах,
    otkr/zakr — радиус, мельче которого выступ срезается, а вмятина заполняется, bez — где линию по краю не вести,
    tolsto — толще этого уже не линия, raz=1 — слой и так крупный, вдвое не надо (поля и числа — в его точках),
    kras — (многоугольник, цвет): белое внутри закрасить,
    tolko — точки контура: всё снаружи убрать."""
    a = a.copy()
    if tolko:
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.int32(krivaya(tolko, zamk=True))], 1)
        a[m == 0, 3] = 0
    for P in snyat:
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.int32(P)], 1)
        a[m > 0, 3] = 0
    for P in dobav:
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.int32(P)], 1)
        a[..., :3] = zalit(a.astype(np.float32), a[..., 3] > 200)
        a[m > 0, 3] = 255
    if dyr:
        a = prosvet(a, dyr)
    for P, q in kras:
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.int32(P)], 1)
        v = a[..., :3].astype(np.float32)
        b = st(v.min(2), 205, 235)[..., None] * m[..., None]
        a[..., :3] = (v * (1 - b) + np.float32(q) * b).round()
    f = vdvoe(a, 24 * 2 // raz, raz)
    c, _ = gladko(f[..., :3], 10)
    L, mx = yark(c), c.max(2)
    sat = (mx - c.min(2)) / (mx + 1)
    al = glavnoe(cv2.GaussianBlur(f[..., 3], (0, 0), 1.2) > 127, dolya)
    t = morf((L < tush) & al & ((sat < 0.55) | (L < 52)), cv2.MORPH_CLOSE, 4)
    krup = morf(t, cv2.MORPH_OPEN, tolsto)
    lin = t & ~(cv2.dilate(krup.astype(np.uint8), el(6)) > 0)
    # снаружи туши: от прозрачного внутрь, пока не тушь; только там, где тушь рядом
    vn = cv2.distanceTransform(al.astype(np.uint8), cv2.DIST_L2, 5)
    dt = cv2.distanceTransform((~t).astype(np.uint8), cv2.DIST_L2, 5)
    mozh = al & ~t & (vn <= glub) & (dt <= glub)
    _, kk = cv2.connectedComponents((mozh | ~al).astype(np.uint8), connectivity=4)
    m = al & ~(np.isin(kk, np.unique(kk[~al])) & mozh)
    m = morf(glavnoe(morf(m, cv2.MORPH_OPEN, otkr), dolya), cv2.MORPH_CLOSE, zakr)
    # гладкий край: расстояние со знаком, размытое
    sd = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
    sd = cv2.GaussianBlur(sd, (0, 0), sglad)
    A = st(sd, -0.9, 0.9)
    # тушь: своя линия — ровным тоном, по краю — сплошная
    y = t & m & (L < 60)
    cv = np.float32(cvet) if cvet else np.median(c[y], 0) if y.sum() > 50 else np.float32([26, 22, 20])
    bl = cv2.GaussianBlur(lin.astype(np.float32), (0, 0), 1.6)[..., None]
    k = np.maximum(st(L, tush, tush - 40), 0.0)[..., None]
    gl = c * (1 - 0.9 * k) + cv * 0.9 * k
    o = f[..., :3] * (1 - st(bl, 0.05, 0.5)) + gl * st(bl, 0.05, 0.5)
    if liniya:
        h, w = L.shape
        r = np.random.default_rng(7)
        sh = cv2.resize(r.normal(size=(h // 60 + 3, w // 60 + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        W = liniya * (1 + 0.13 * sh.clip(-2, 2))
        q = st(sd, W + 1.2, W - 1.2)
        for P in bez:
            z = np.zeros((h, w), np.uint8)
            cv2.fillPoly(z, [np.int32((np.float32(P) + 48 // raz) * raz)], 1)
            q *= 1 - cv2.GaussianBlur(z.astype(np.float32), (0, 0), 4)
        # достроенное и заполненное вмятины — цветом соседнего места под линией
        o = np.where(al[..., None], o, zalit(np.dstack([o, A]), al & (L > tush + 20)))
        o = o * (1 - q[..., None]) + cv * q[..., None]
    o = zalit(np.dstack([o, A]), A > 0.5)
    r = np.dstack([o, A * 255]).round().clip(0, 255).astype(np.uint8)
    return r[48:-48, 48:-48]


def linii(h, w, L, t, k=4):
    """Мягкая маска туши: ломаные L с округлыми концами, толщина t или [начало, середина, конец]."""
    M = np.zeros((h * k // 2, w * k // 2), np.uint8)
    for P, q in zip(L, t):
        P = krivaya(np.float32(P)) * k / 2
        q = [q, q, q] if np.isscalar(q) else q
        n = len(P)
        for i in range(n - 1):
            z = np.interp(i / max(n - 2, 1), [0, 0.5, 1], q)
            cv2.line(M, *(tuple(int(v * 16) for v in p) for p in (P[i], P[i + 1])), 255, max(1, round(z * k / 2)), cv2.LINE_AA, 4)
    return cv2.resize(M, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255


def krivaya(P, n=14, zamk=False):
    """Гладкая кривая через точки (Катмулл — Ром)."""
    P = np.float32(P)
    if len(P) < 3 and not zamk:
        return P
    Q = np.vstack([P[-1:], P, P[:2]]) if zamk else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.linspace(0, 1, n, endpoint=False, dtype=np.float32)[:, None]
    R = [
        0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
        for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])
    ]
    return np.vstack(R + ([] if zamk else [P[-1:]]))


def forma(h, w, P, ch=8):
    """Расстояние до края фигуры (внутри плюс)."""
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.int32(np.float32(P) * 16)], 255, cv2.LINE_AA, 4)
    d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(
        (m <= 127).astype(np.uint8), cv2.DIST_L2, 5
    )
    return cv2.GaussianBlur(d, (0, 0), ch / 4)


TUSH = np.float32([30, 25, 23])


def zerno(h, w, sid, sila=1.0):
    """Фактура акварельной бумаги: мелкое зерно и мягкие разводы."""
    r = np.random.default_rng(sid)
    return (
        sum(
            cv2.resize(r.normal(size=(h // k + 2, w // k + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * v
            for k, v in ((3, 2.2), (14, 2.4), (70, 2.6))
        )[..., None]
        * sila
    )


def pufik(a):
    """Пуф целиком: на картинке верх закрывал кот, край был рваный. Цвет — свой, верх светлее, бок со швами."""
    h, w = a.shape[:2]
    P = krivaya(
        [
            [8, 196],
            [56, 118],
            [200, 80],
            [460, 60],
            [742, 55],
            [1024, 60],
            [1284, 80],
            [1428, 118],
            [1476, 196],
            [1466, 264],
            [1396, 318],
            [1232, 354],
            [1000, 377],
            [742, 386],
            [484, 377],
            [252, 354],
            [88, 318],
            [18, 264],
        ],
        zamk=True,
    )
    kr = [[18, 176], [150, 222], [440, 252], [742, 260], [1044, 252], [1334, 222], [1466, 176]]
    d = forma(h, w, P)
    osn = np.median(a[190:240, 560:960, :3].reshape(-1, 3), 0).astype(np.float32)
    K = krivaya(kr)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    gr = np.interp(X, K[:, 0], K[:, 1])  # граница верха и бока
    bok = st(Y - gr, -1, 1)[..., None]
    verh = osn + (255 - osn) * (0.16 + 0.16 * st(Y, 210, 70)[..., None])
    bk = osn * (1 - 0.2 * st(Y - gr, 10, 130)[..., None]) * 0.97
    o = verh * (1 - bok) + bk * bok + zerno(h, w, 3, 1.15)
    sv = np.exp(-(((X - 742) / 520) ** 2) - ((Y - 120) / 46) ** 2)[..., None]
    o = o + (255 - o) * 0.14 * sv * (1 - bok)
    o *= 1 - 0.2 * (st(Y - gr, 34, 2) * st(Y - gr, 0, 3))[..., None]  # тень под кантом
    V = [
        [[x, np.interp(x, K[:, 0], K[:, 1]) + 9], [x + q * 10, 318 - abs(q) * 14], [x + q * 4, 384 - abs(q) ** 1.6 * 15]]
        for x, q in ((150, -3), (420, -1.4), (742, 0), (1064, 1.4), (1334, 3))
    ]
    for L, t, al, cv_ in (
        (V, [14, 20, 10], 0.13, osn * 0.5),
        (V, [2, 5.5, 3], 0.92, TUSH),
        ([kr], 17, 1, osn + (255 - osn) * 0.42),
        ([kr], 17, 0.1, TUSH),
        ([[[x, y + 9] for x, y in kr]], 4.6, 0.9, TUSH),
        ([[[x, y - 8.5] for x, y in kr]], 2.6, 0.55, TUSH),
    ):
        m = linii(h, w, L, [t] * len(L)) * al
        o = o * (1 - m) + cv_ * m
    sh = cv2.resize(np.random.default_rng(3).normal(size=(9, 30)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    q = st(d, 8 + sh, 6 + sh)[..., None]
    o = o * (1 - q) + TUSH * q
    return np.dstack([o, st(d, -0.9, 0.9) * 255]).round().clip(0, 255).astype(np.uint8)


def pryamo(x, y, w, h, r, n=10):
    """Прямоугольник с круглыми углами — точки контура."""
    R = []
    for cx, cy, u in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        R += [[cx + r * np.cos(np.radians(u + 90 * i / n)), cy + r * np.sin(np.radians(u + 90 * i / n))] for i in range(n + 1)]
    return np.float32(R)


class Ris:
    """Лист, на котором предмет собирается из частей: у каждой своя заливка с фактурой и сплошная тушь по краю."""

    def __init__(self, W, H, sid=5, sila=1.0):
        self.W, self.H, self.z = W, H, zerno(H, W, sid, sila)
        self.o, self.A = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)

    def chast(self, P, cvet, t=7.5, ch=6):
        """P — контур, cvet — цвет или готовая картинка того же размера, t — толщина туши."""
        d = forma(self.H, self.W, P, ch)
        m, q = st(d, -0.9, 0.9)[..., None], st(d, t + 1, t - 1)[..., None]
        k = np.float32(cvet)
        k = (k if k.ndim == 3 else k + self.z) * (1 - q) + TUSH * q
        self.o = self.o * (1 - m) + k * m
        self.A = np.maximum(self.A, m[..., 0])
        return d

    def mazok(self, L, t, cvet, al=1.0):
        m = linii(self.H, self.W, L, [t] * len(L)) * al
        self.o = self.o * (1 - m) + np.float32(cvet) * m

    def gotovo(self):
        o = zalit(np.dstack([self.o, self.A]), self.A > 0.5)
        return np.dstack([o, self.A * 255]).round().clip(0, 255).astype(np.uint8)


def televizor(a):
    """Экран с игрой — с картинки владельца, выпрямлен; корпус и ножки целиком (на картинке они были срезаны)."""
    W, H, r, nz = 1180, 818, 46, 74
    ew, eh = W - 2 * r - 20, H - nz - 2 * r - 30
    U = (np.float32([[31, 129], [526, 29], [527, 484], [31, 466]]) + 24) * 2
    M = cv2.getPerspectiveTransform(U, np.float32([[0, 0], [ew, 0], [ew, eh], [0, eh]]))
    ek = cv2.warpPerspective(vdvoe(a)[..., :3], M, (ew, eh), flags=cv2.INTER_AREA)
    R, y0, kh = Ris(W, H), 5, H - nz
    for s in (-1, 1):
        x = W / 2 + s * 330
        R.chast(
            [[x - 26 * s, y0 + kh - 30], [x + 30 * s, y0 + kh - 30], [x + 84 * s, H - 20], [x + 82 * s, H - 5], [x + 28 * s, H - 5]],
            (92, 88, 90),
        )
    d = R.chast(pryamo(5, y0, W - 10, kh, 34), (104, 100, 102), 8.5)
    bl = (st(d, 12, 15) * st(d, 21, 18) * 0.3)[..., None] * st(np.mgrid[0:H, 0:W][0].astype(np.float32), 190, 20)[..., None]
    R.o = R.o * (1 - bl) + 235 * bl
    P = np.zeros_like(R.o)
    P[y0 + r : y0 + r + eh, r + 10 : r + 10 + ew] = ek
    R.chast(pryamo(r + 10, y0 + r, ew, eh, 20), P, 6.5, 5)
    R.mazok([[[W / 2 - 34, y0 + kh - 24], [W / 2 + 34, y0 + kh - 25]]], 7, (226, 222, 220))
    return R.gotovo()


def tumba_tv(_):
    """Низкая тумба под телевизор: светлое дерево, как мебель в комнате кота, два ящика и полка с книгами."""
    W, H = 1500, 330
    R, r = Ris(W, H, 11, 1.1), np.random.default_rng(4)
    dr = cv2.resize(r.normal(size=(H // 4 + 2, 9)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * 4
    sv, tm = np.float32([238, 208, 163]) + dr + R.z, np.float32([222, 187, 138]) + dr + R.z
    for x in (96, 1404):
        R.chast([[x - 32, 250], [x + 32, 250], [x + 21, 325], [x - 21, 325]], tm)
    R.chast(pryamo(34, 40, W - 68, 236, 14), sv)
    R.chast(pryamo(520, 76, 460, 166, 10), np.float32([150, 112, 80]) + R.z, 6)
    for x, y, w, h, cv_ in (
        (556, 200, 190, 34, (91, 155, 240)),
        (572, 168, 168, 34, (255, 157, 77)),
        (562, 140, 176, 30, (126, 196, 122)),
        (800, 112, 34, 122, (226, 84, 78)),
        (834, 126, 30, 108, (255, 211, 92)),
        (864, 104, 36, 130, (122, 150, 214)),
    ):
        R.chast(pryamo(x, y, w, h, 5), cv_, 5, 4)
    R.chast(pryamo(520, 232, 460, 14, 3), tm, 5, 4)
    for x in (70, 1012):
        R.chast(pryamo(x, 78, 418, 164, 12), sv + 5, 6)
        R.chast(pryamo(x + 183, 140, 52, 40, 19), (255, 211, 92), 6)
        R.mazok([[[x + 200, 153], [x + 216, 151]]], 6, (255, 244, 205), 0.9)
    R.chast(pryamo(5, 5, W - 10, 46, 12), sv + 8)
    R.mazok([[[60, 62], [W / 2, 64], [W - 60, 62]]], [6, 16, 6], (120, 80, 50), 0.16)
    R.mazok([[[150, 27], [420, 30], [610, 26]], [[820, 30], [1120, 26], [1330, 31]]], [1.4, 3.4, 1.4], (170, 128, 84), 0.7)
    return R.gotovo()


def parta(a, dyr=(), ryukzak=False):
    """Ученик из толпы: правый край парты и коврик целиком, просветы в волосах прозрачные, куска соседнего рюкзака нет."""
    a = prosvet(a, dyr) if dyr else a
    h, w = a.shape[:2]
    W, x0 = (376, 8) if not ryukzak else (384, 8)
    o = np.zeros((h, W, 4), np.float32)
    o[:, x0 : x0 + w] = a
    if ryukzak:
        # рюкзак закрывал заднюю ножку: она такая же, как левая задняя
        n = cv2.resize(a[436:524, 77:101].astype(np.float32), (21, 88), interpolation=cv2.INTER_AREA)
        n[n[..., :3].min(2) > 200] = 0  # коврик под ножкой появится ниже
        o[398:, x0 + 340 :] = 0
        o[424:, x0 + 317 :] = 0
        o[424:512, x0 + 319 : x0 + 340] = n
    else:
        # парта симметрична: правый край — зеркало левого
        k = a[:, :48][:, ::-1].astype(np.float32)
        o[312:395, x0 + 310 : x0 + 358] = k[312:395]
    f = o[..., :3]
    kov = (o[..., 3] > 250) & (f.min(2) > 205) & (f.max(2) - f.min(2) < 22)
    kov[:505] = False
    cv = np.median(f[kov], 0)
    P = krivaya(
        [
            [x0 + 4, 532],
            [x0 + 50, 508],
            [x0 + 130, 498],
            [x0 + 250, 497],
            [x0 + 330, 510],
            [W - 12, 534],
            [W - 30, 553],
            [x0 + 310, 561],
            [x0 + 250, 562],
            [x0 + 120, 560],
            [x0 + 30, 552],
        ],
        zamk=True,
    )
    d = st(forma(h, W, P, 3), -0.8, 0.8)[..., None]
    A = o[..., 3:] / 255
    q = A + d * (1 - A)
    r = (f * A + (cv + zerno(h, W, 9, 0.8)) * d * (1 - A)) / np.maximum(q, 1e-4)
    return np.dstack([r, q * 255]).round().clip(0, 255).astype(np.uint8)


def gvozd(b):
    """Календарь: гвоздик и петля нарисованы заново — на картинке они слились с бумагой."""
    f = b.astype(np.float32)
    h, w = f.shape[:2]
    D_ = [[[238, 68], [268, 36], [296, 15]], [[346, 64], [322, 38], [300, 15]]]
    t, s = linii(h, w, D_, [7, 7]), linii(h, w, D_, [2.4, 2.4])
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    R = np.hypot(X - 298, Y - 14)
    k, v = st(R, 13.5, 11.9)[..., None], st(R, 9.2, 7.6)[..., None]
    bl = st(np.hypot(X - 295, Y - 11), 3.4, 2)[..., None]
    o = f[..., :3] * (1 - t) + TUSH * t
    o = o * (1 - s) + np.float32([196, 190, 186]) * s
    o = (o * (1 - k) + TUSH * k) * (1 - v) + np.float32([170, 164, 162]) * v
    o = o * (1 - bl) + 245 * bl
    A = np.maximum.reduce([f[..., 3:] / 255, t, k])
    return np.dstack([o, A * 255]).round().clip(0, 255).astype(np.uint8)


def main():
    import pochinka as Q

    P = sys.argv[1]
    os.makedirs(P, exist_ok=True)
    S = []
    for n in sys.argv[2:]:
        f, o = os.path.join(P, n + '.png'), dict(NAST.get(n, {}))
        kak, posle, mel = o.pop('kak', rovno), o.pop('posle', None), o.pop('mel', False)
        a = None if n in NOVOE else Q.sloy(n)
        kak = NOVOE.get(n, kak)
        b = kak(a, **o)
        b = posle(b) if posle else b
        if mel:  # размер прежний: слой рисуют в натуральную величину
            b = np.array(Image.fromarray(b).resize((a.shape[1], a.shape[0]), Image.LANCZOS))
        Image.fromarray(b).save(f)
        S.append({'s': n, 'f': f})
        print(n, flush=True)
    json.dump(S, open(os.path.join(P, 'spisok.json'), 'w'), ensure_ascii=False)


# белый ореол вокруг горлышка аквариума: всё выше овала туши
OBOD = (
    [[-9, -9], [929, -9], [929, 112], [702, 112], [731, 98], [739, 82]]
    + [[452 + 287 * np.cos(np.radians(u)), 80 - 65 * np.sin(np.radians(u))] for u in range(0, 181, 5)]
    + [[167, 82], [174, 98], [203, 112], [-9, 112]]
)
BOKA = [
    [
        [-9, 440],
        [20, 440],
        [23, 470],
        [28, 500],
        [37, 530],
        [50, 560],
        [66, 590],
        [85, 617],
        [105, 643],
        [126, 668],
        [150, 690],
        [176, 711],
        [200, 728],
        [212, 738],
        [232, 745],
        [232, 790],
        [-9, 790],
    ],
    [
        [929, 440],
        [885, 440],
        [884, 470],
        [879, 500],
        [870, 530],
        [858, 555],
        [845, 580],
        [830, 600],
        [812, 622],
        [792, 645],
        [770, 667],
        [748, 687],
        [725, 705],
        [704, 728],
        [704, 790],
        [929, 790],
    ],
]
NOVOE = {'tumba_tv': tumba_tv}  # нарисованы целиком, исходного слоя нет
NAST = {
    'kubok': {'sglad': 4.5},
    'kruzhka_lapka': {
        'otkr': 15,
        'sglad': 5,
        'snyat': [
            [[304, 66], [311, 66], [311, 86], [306, 84], [303, 74]],
            [[300, 160], [306, 160], [306, 183], [284, 183], [291, 176], [297, 167]],
            [[243, 204.5], [258, 202], [258, 213], [236, 223], [239, 214]],
        ],
    },
    'popkorn': {'otkr': 16, 'sglad': 4.5, 'snyat': [[[0, 106], [7, 106], [11, 118], [16, 129], [24, 141], [20, 148], [0, 148]]]},
    'banka': {'otkr': 14, 'sglad': 8, 'liniya': 8},
    'kruzhka_sinyaya': {'sglad': 6.5},
    'myach': {'sglad': 12, 'glub': 0, 'zakr': 20, 'otkr': 20, 'cvet': (26, 22, 20), 'liniya': 7},
    'stakan_kofe': {'sglad': 7, 'otkr': 12},
    'kalendar': {
        'otkr': 2,
        'zakr': 2,
        'liniya': 6,
        'sglad': 2.2,
        'glub': 6,
        'snyat': [[[100, 0], [190, 0], [190, 20.2], [100, 27.4]]],
        'posle': gvozd,
    },
    'vedro': {'dyr': [(270, 133)], 'sglad': 3.4, 'zakr': 0, 'liniya': 6},
    'podushka': {'kak': pufik},
    'sg_tv': {'kak': televizor},
    'lampa': {'glub': 0, 'zakr': 10, 'otkr': 12, 'sglad': 5, 'liniya': 8, 'cvet': (78, 54, 36), 'tush': 120},
    'sg_klubok1': {'snyat': [[[139, 258], [149, 259], [160, 268], [174, 279], [165, 279], [140, 272]]]},
    'sg_mysh1': {
        'mel': True,
        'liniya': 7,
        'snyat': [
            [
                [0, 109],
                [10, 109.5],
                [20, 114],
                [40, 118.5],
                [62, 120],
                [88, 118.5],
                [110, 123],
                [130, 128],
                [160, 131],
                [186, 127.5],
                [201, 120],
                [209, 112],
                [216, 107],
                [224, 111],
                [240, 112],
                [240, 139],
                [0, 139],
            ]
        ],
    },
    'sg_pech': {'raz': 1, 'glub': 0, 'sglad': 8, 'otkr': 20, 'zakr': 20, 'liniya': 4.5, 'cvet': (70, 56, 50)},
    'chainik': {'mel': True},
    'kn_tumba': {
        'mel': True,
        'glub': 0,
        'otkr': 5,
        'zakr': 3,
        'dobav': [[[152, 74], [205, 54], [246, 49], [246, 62], [156, 80]]],
        'kras': [([[150, 74], [168, 65], [205, 53], [242, 49], [242, 60], [210, 63], [175, 73], [156, 82]], (254, 225, 96))],
    },
    'kn_kup': {'mel': True},
    'd_urna_p': {'mel': True, 'glub': 0, 'otkr': 2},
    'v_cep': {'mel': True},
    'pes': {
        'mel': True,
        'dyr': [(150, 330), (290, 330), (112, 110), (351, 110), (110, 545), (351, 545)],
        'zakr': 0,
        'otkr': 0,
        'glub': 0,
        'liniya': 0,
        'sglad': 2.6,
    },
    'v_ped': {
        'mel': True,
        'dyr': [(75, 270), (245, 270)],
        'zakr': 0,
        'otkr': 5,
        'glub': 0,
        'liniya': 0,
        'sglad': 2.6,
        'snyat': [[[0, 498], [12, 512], [30, 522], [30, 545], [0, 545]]],
    },
    'm_mon': {'mel': True, 'glub': 0, 'liniya': 6},
    'taburet': {'mel': True},
    'skam': {'mel': True},
    'v_list': {'mel': True, 'glub': 0, 'otkr': 0, 'zakr': 0, 'liniya': 5},
    'stiralka': {'mel': True, 'glub': 0, 'liniya': 5, 'sglad': 5, 'otkr': 12, 'zakr': 12},
    'akva': {'mel': True, 'glub': 4, 'liniya': 7, 'sglad': 6, 'otkr': 6, 'zakr': 4, 'snyat': [OBOD, BOKA[0], BOKA[1]]},
    'l_kass': {'kak': prosvet, 'dyr': [(240, 235), (8, 140), (338, 295)]},
    'uf_2': {'kak': prosvet, 'dyr': [(779, 173), (734, 289), (720, 269), (702, 396), (591, 499), (364, 706)]},
    'uf_n': {
        'kak': prosvet,
        'kroshki': 610,
        'dyr': [
            *[(232, 65), (371, 99), (721, 172), (64, 263), (797, 319), (139, 335), (106, 421), (104, 520), (140, 582), (300, 645)],
            *[(226, 656), (253, 629)],
        ],
    },
    'r_pes': {'kak': prosvet, 'dyr': [(281, 660), (359, 836), (132, 838), (159, 1068), (332, 1067), (128, 1277), (363, 1278)]},
    'nbt_lapa': {
        'mel': True,
        'tolko': [
            [5, 64],
            [30, 52],
            [56, 37],
            [74, 22],
            [100, 13],
            [122, 8],
            [150, 10],
            [168, 19],
            [181, 34],
            [190, 54],
            [200, 74],
            [206, 91],
            [203, 107],
            [197, 120],
            [197, 135],
            [193, 149],
            [184, 163],
            [168, 174],
            [140, 187],
            [110, 197],
            [72, 206],
            [45, 213],
            [5, 211],
            [5, 180],
            [5, 140],
            [5, 100],
            [5, 76],
        ],
        'bez': [[[-9, -9], [18, -9], [18, 230], [-9, 230]]],
        'glub': 0,
        'sglad': 4,
        'cvet': (20, 18, 18),
    },
    'r_bol': {'raz': 1, 'otkr': 0, 'liniya': 0, 'glub': 0},
    'r_pust': {'raz': 1, 'otkr': 0, 'bez': [[[1000, -40], [1070, -40], [1070, 900], [1000, 900]]]},
    'r_tel': {'raz': 1, 'otkr': 0, 'bez': [[[1000, -40], [1070, -40], [1070, 900], [1000, 900]]]},
    **{f'um_{i}': {'kak': parta} for i in (2, 5, 7)},
    **{f'um_{i}': {'kak': parta, 'ryukzak': True, 'dyr': [(325, 74), (308, 122), (250, 210), (180, 460), (295, 167)]} for i in (1, 4)},
    'sg_popkorn2': {'kak': lambda a: np.array(Image.open(os.path.join(sys.argv[1], 'popkorn.png')))},
    'sg_myach2': {'kak': lambda a: np.array(Image.open(os.path.join(sys.argv[1], 'myach.png')))},
}
if __name__ == '__main__':
    main()
