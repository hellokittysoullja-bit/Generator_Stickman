"""Починка котов набора: у кота четыре лапы, низ закрыт мехом, а не срезан ровно, вокруг нет обрывков соседних предметов.

python3 library/nabor/pochinka.py ПАПКА [имя…]     исправленные слои в PNG и spisok.json;
дальше library/nabor/upakovat.py ПАПКА/spisok.json --zanovo.
Что и у кого исправлено — словарь KOTY внизу. Глаза (слои _bz, zr_, zv_) не трогаются: они лежат заплатками к основному слою.
Исходные слои берутся из git (DO), а не с диска: повторный запуск не чинит починенное второй раз."""

import functools
import io
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(D))
P6 = os.path.join(R, 'videos/L06_proba')
sys.path[:0] = [D, os.path.join(P6, 'v2'), os.path.join(P6, 'v3')]
from kukla import gladko, meh, poligon, shtrih  # noqa: E402

TUSH = np.array([5, 4, 5], np.float32)


DO = '106a448a'  # последний коммит до починки: исходные слои берутся оттуда, и повторный запуск не чинит уже починенное


@functools.lru_cache(None)
def _git(p):
    return subprocess.run(['git', '-C', R, 'show', f'{DO}:library/nabor/{p}'], capture_output=True, check=True).stdout


def sloy(n):
    """исходный слой набора целиком (заплатка — вместе с основой); чего до починки не было — с диска"""
    e = json.loads(_git('nabor.json')).get(n)
    if e:
        f = io.BytesIO(_git(f'{e["p"]}/{n}.webp'))
    else:
        e = json.load(open(os.path.join(D, 'nabor.json'), encoding='utf-8'))[n]
        f = os.path.join(D, e['p'], n + '.webp')
    a = np.array(Image.open(f).convert('RGBA'))
    if 'ot' in e:
        o, y = sloy(e['ot']), 0
        for x0, y0, w, h in e['r']:
            o[y0 : y0 + h, x0 : x0 + w] = a[y : y + h, :w]
            y += h
        a = o
    return a


def lch(a):
    L = cv2.cvtColor(a[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)
    return L[..., 0], np.hypot(L[..., 1], L[..., 2]), np.degrees(np.arctan2(L[..., 2], L[..., 1]))


def chisto(a, rgb):
    """у полупрозрачных точек края цвет берётся у ближайшей полной: чужой цвет (ткань, бумага) не остаётся каймой"""
    pol = (a > 0.985).astype(np.uint8)
    _, lb = cv2.distanceTransformWithLabels(1 - pol, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(pol)
    k = np.zeros(lb.max() + 1, np.int64)
    k[lb[ys, xs]] = np.arange(len(ys))
    i = k[lb]
    o = rgb[ys[i], xs[i]].astype(np.float32)
    q = (a > 0) & (a <= 0.985)
    rgb = rgb.astype(np.float32).copy()
    rgb[q] = o[q]
    return rgb


# кот на красной табуретке: pad — рамки подушечек (красятся как у владельца, сиденье — нет), y0 — откуда начинается ткань,
# kray — где контур сиденья отходит от кота: первые две точки — по наружному краю туши кота
TAB = {
    'kot_otdyh': {
        'pad': [(80, 960, 262, 1160), (500, 970, 660, 1160)],
        'y0': 1070,
        'kray': [
            [(104.5, 1086), (111, 1100.5), (100, 1108), (80, 1160), (30, 1160), (40, 1090)],
            [(731, 1081), (748, 1079), (765, 1080.5), (800, 1081), (860, 1140), (860, 1210), (800, 1210), (741, 1089)],
        ],
    },
    'kot_tel1': {
        'pad': [(500, 850, 612, 990), (845, 830, 945, 970)],
        'y0': 940,
        'kray': [
            [(343, 954), (350.5, 955.5), (343, 968), (337, 1040), (290, 1040), (315, 968)],
            [(931.5, 962.5), (924, 968.5), (930, 978), (931, 1040), (970, 1040), (952, 985), (938, 964)],
        ],
        'tel': [(590, 580, 820, 930)],
    },
    'kot_tel2': {
        'pad': [(480, 910, 600, 1080), (800, 900, 940, 1060)],
        'y0': 990,
        'kray': [
            [(337, 1007.5), (343.5, 1014), (336, 1022), (330, 1080), (290, 1080), (312, 1025)],
            [(904.5, 1010), (898, 1018.5), (906, 1028), (912, 1060), (905, 1120), (950, 1120), (940, 1040), (915, 1014)],
        ],
        'tel': [(430, 640, 680, 960)],
    },
    'dvoe_kot': {
        'pad': [(455, 1080, 595, 1240), (825, 1060, 925, 1215)],
        'y0': 1150,
        'kray': [
            [(307.5, 1170.5), (315.5, 1180.5), (300, 1192), (270, 1300), (200, 1300), (230, 1195), (280, 1170)],
            [(922, 1186.5), (916.5, 1192), (935, 1203), (945, 1225), (950, 1270), (1000, 1270), (980, 1200), (940, 1180)],
        ],
    },
}


def na_taburetke(n):
    """кот вместе с табуреткой, как нарисован, в цветах канала"""
    import cvet3 as C3
    import figury as F
    import kraski as K

    i = K.chit(n)
    o, _ = K.mekh(i, F.tel_maska(i, TAB[n]['tel']) if 'tel' in TAB[n] else None)
    a, _ = C3.kot_cvet(cv2.cvtColor(o, cv2.COLOR_BGRA2RGBA), TAB[n]['pad'])
    return a


def s_taburetki(n, T, obvod=4.6):
    """кот без табуретки: край — там, где красная ткань переходит в мех, со всеми прядями; где своей линии не было, край обведён тушью"""
    y0, kray = TAB[n]['y0'], TAB[n]['kray']
    a = T.astype(np.float32)
    L, C, H = lch(T)
    al = a[..., 3] / 255
    yy, xx = np.mgrid[0 : T.shape[0], 0 : T.shape[1]]
    pad = np.zeros(al.shape, bool)
    for px0, py0, px1, py1 in TAB[n]['pad']:
        pad[py0:py1, px0:px1] = True
    tk = ((C > 17) & (H > -5) & (H < 50) & (L > 22) & (al > 0.5) & (yy > y0)).astype(np.uint8)
    tk = cv2.morphologyEx(tk, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    nn, lb, st, cn = cv2.connectedComponentsWithStats(tk)
    S = np.zeros(al.shape, bool)
    for k in range(1, nn):
        # ткань — всё красное, кроме подушечек лап
        if st[k, 4] > 120 and not pad[int(cn[k][1]), int(cn[k][0])]:
            S |= lb == k
    # доля меха в точке: у ткани цвет есть, у туши и меха — нет
    m = 1 - np.clip((C - 9) / 13, 0, 1)
    ryad = cv2.dilate(S.astype(np.uint8), np.ones((17, 17), np.uint8)) > 0
    k = np.where(ryad & (yy > y0), np.minimum(al, m), al)
    for q in kray:
        k *= 1 - cv2.GaussianBlur(poligon(*al.shape, q), (0, 0), 0.7)
    # остаётся только то, что держится на коте
    _, lb, st, _ = cv2.connectedComponentsWithStats((k > 0.3).astype(np.uint8))
    k *= cv2.dilate((lb == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8))
    k = np.where(yy > y0 - 2, np.clip((cv2.GaussianBlur(k, (0, 0), 0.7) - 0.22) / 0.6, 0, 1), al)
    rgb = chisto(k, a[..., :3])
    d = cv2.distanceTransform((k > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    u = (cv2.dilate(S.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0) & (yy > y0) & ~pad
    # красный отсвет ткани на тёмных прядях уходит
    sv = rgb.mean(2, keepdims=True)
    rgb = np.where((u & (sv[..., 0] < 120))[..., None], rgb * 0.15 + sv * 0.85, rgb)
    o = u * np.clip((obvod + 1.5 - d) / 2, 0, 1) * (k > 0)
    o = cv2.GaussianBlur(o.astype(np.float32), (0, 0), 0.8)[..., None] * 0.96
    return np.dstack([rgb * (1 - o) + TUSH * o, k * 255])


def belye(a, zap=()):
    """следы белой бумаги между прядями у края закрываются соседним мехом и тушью; светлые волоски меха не трогаются;
    zap — рамки, где белое своё (глаза, телефон, капля)"""
    b = a.round().clip(0, 255).astype(np.uint8)
    L, C, _ = lch(b)
    m = ((L > 76) & (C < 12) & (a[..., 3] > 30)).astype(np.uint8)
    for x0, y0, x1, y1 in zap:
        m[y0:y1, x0:x1] = 0
    n, lb, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    nar = cv2.distanceTransform((a[..., 3] > 128).astype(np.uint8), cv2.DIST_L2, 5)
    o = np.zeros(m.shape, np.uint8)
    for k in range(1, n):
        x, y, w, h, s = st[k]
        q = lb[y : y + h, x : x + w] == k
        if s < 4000 and nar[y : y + h, x : x + w][q].min() < 20:
            o[y : y + h, x : x + w] |= q.astype(np.uint8)
    if not o.any():
        return a, 0
    # светлое вокруг следа (полутень бумаги) уходит вместе с ним
    o = cv2.dilate(o, np.ones((5, 5), np.uint8)) & (L > 44).astype(np.uint8) & (C < 16).astype(np.uint8)
    o = cv2.dilate(o, np.ones((3, 3), np.uint8))
    rgb = np.where((a[..., 3] > 30)[..., None], b[..., :3], TUSH.astype(np.uint8))
    z = cv2.inpaint(rgb, o * 255, 4, cv2.INPAINT_TELEA).astype(np.float32)
    w = cv2.GaussianBlur(o.astype(np.float32), (0, 0), 0.6)[..., None]
    w = np.maximum(w, o[..., None])
    return np.dstack([a[..., :3] * (1 - w) + z * w, a[..., 3]]), int(o.sum())


def zerno(x0, y0, w, h):
    """чистый мех одним куском — с затылка и спины кота, нарисованного со спины: тот же рисовальщик, то же зерно"""
    b = w if w <= 620 else 480
    a = sloy('kot_spina')[y0 : y0 + h, x0 : x0 + b, :3].astype(np.float32)
    a = a - cv2.GaussianBlur(a, (0, 0), 24, borderType=cv2.BORDER_REFLECT)
    return a if b == w else np.concatenate([a, a[:, ::-1], a], 1)[:, :w]


def shcheli(a, zap=(), dolya=0.06, otkr=4.2):
    """бумага, оставшаяся внутри вырезки: светлое пятно, которое выходит к краю, а не закрыто контуром тушью, — это фон между прядями
    или деталями. Становится прозрачным, край — по туши; вместе с ним уходит тонкая чёрная ниточка, что осталась снаружи"""
    b = a.round().clip(0, 255).astype(np.uint8)
    L, C, _ = lch(b)
    al = a[..., 3] / 255
    m = ((L > 80) & (C < 9) & (al > 0.15)).astype(np.uint8)
    for x0, y0, x1, y1 in zap:
        m[max(0, y0) : y1, max(0, x0) : x1] = 0
    n, lb, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    polno = (al > 0.5).astype(np.uint8)
    nar = cv2.distanceTransform(np.pad(polno, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    o, sp = np.zeros(m.shape, np.uint8), []
    for k in range(1, n):
        x, y, w, h, s = st[k]
        q = lb[y : y + h, x : x + w] == k
        if s < 12 or nar[y : y + h, x : x + w][q].min() > otkr:
            continue
        if s > dolya * polno.sum():
            sp.append((int(x), int(y), int(w), int(h), int(s)))
            continue
        o[y : y + h, x : x + w] |= q.astype(np.uint8)
    if not o.any():
        return a, 0, sp
    okr = cv2.dilate(o, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    k = al * (1 - okr * np.clip((L - 34) / 46, 0, 1) * np.clip((16 - C) / 6, 0, 1))
    # ниточки у открытого края
    p = (k > 0.35).astype(np.uint8)
    t = p & (1 - cv2.morphologyEx(p, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))))
    ryad = cv2.dilate(o, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(t & ryad, connectivity=8)
    for i in range(1, n):
        if st[i, 4] < 160:
            k[lb == i] = 0
    # точечный след прежней обрезки вдоль снятой бумаги сглаживается
    g = cv2.medianBlur((np.clip(k, 0, 1) * 255).round().astype(np.uint8), 5).astype(np.float32) / 255
    w = cv2.GaussianBlur(ryad.astype(np.float32), (0, 0), 1)
    k = kroshki(k * (1 - w) + np.minimum(k, g) * w, 260, ryad)
    return np.dstack([chisto(k, a[..., :3]), k * 255]), int(o.sum()), sp


def kroshki(k, pl=260, gde=None):
    """отдельные крошки: мелкие куски, которые ни за что не держатся (усы и длинные волоски — не крошки)"""
    p = (k > 0.45).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(p, connectivity=8)
    for i in range(1, n):
        x, y, w, h, s = st[i]
        if s >= pl or max(w, h) > 44:
            continue
        q = lb[y : y + h, x : x + w] == i
        if gde is None or gde[y : y + h, x : x + w][q].any():
            z = cv2.dilate(np.pad(q.astype(np.uint8), 3), np.ones((5, 5), np.uint8))
            y0, x0 = max(0, y - 3), max(0, x - 3)
            zz = z[y0 - y + 3 :, x0 - x + 3 :][: k.shape[0] - y0, : k.shape[1] - x0]
            u = k[y0 : y0 + zz.shape[0], x0 : x0 + zz.shape[1]]
            drugie = (lb[y0 : y0 + zz.shape[0], x0 : x0 + zz.shape[1]] > 0) & (lb[y0 : y0 + zz.shape[0], x0 : x0 + zz.shape[1]] != i)
            u[(zz > 0) & ~drugie] = 0
    # дымка, за которую ничего не держится
    d = cv2.dilate((k > 0.6).astype(np.uint8), np.ones((7, 7), np.uint8))
    return k * d


def dyrka(a, tochki):
    """закрытый со всех сторон кусок бумаги (между щекой и лапой, под корзинкой) — прозрачный; точка — внутри него"""
    b = a.round().clip(0, 255).astype(np.uint8)
    L, C, _ = lch(b)
    m = ((L > 74) & (C < 14)).astype(np.uint8)
    _, lb = cv2.connectedComponents(m, connectivity=4)
    o = np.zeros(m.shape, np.uint8)
    for x, y in tochki:
        assert lb[y, x], ('здесь не бумага', x, y, float(L[y, x]))
        o |= (lb == lb[y, x]).astype(np.uint8)
    okr = cv2.dilate(o, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    k = a[..., 3] / 255 * (1 - okr * np.clip((L - 34) / 46, 0, 1))
    return np.dstack([chisto(k, a[..., :3]), k * 255])


def konchik(a, x0, x1, y, v, ugol=None, seed=3):
    """кончик хвоста был срезан ровно там, где на картинке начиналось пламя: закругляется мехом и обводится тушью.
    Срез — строка y от x0 до x1, v — насколько выше него верх; ugol (x, y, r) — уголёк пламени, нарисованный прямо на меху"""
    if ugol:
        ux, uy, r = ugol
        M = np.zeros(a.shape[:2], np.float32)
        cv2.circle(M, (ux, uy), r, 1, -1, cv2.LINE_AA)
        M = cv2.GaussianBlur(M, (0, 0), 5) * (a[..., 3] > 100)
        a = meh(a, M, (ux - 60, uy + r + 8, ux + 60, uy + r + 90), sg=26, seed=seed, zerno=zerno(480, 320, 200, 200))
    a[: y + 1, x0 - 2 : x1 + 3, 3] *= np.clip((np.abs(np.arange(x0 - 2, x1 + 3) - (x0 + x1) / 2) - (x1 - x0) / 2 + 3) / 5, 0, 1)
    c = (x0 + x1) / 2
    D_ = gladko([(x0 - 6, y + 6), (x0 + (c - x0) * 0.4, y - v * 0.72), (c, y - v), (x1 - (x1 - c) * 0.4, y - v * 0.72), (x1 + 6, y + 6)])
    M = poligon(*a.shape[:2], [*map(tuple, D_), (x1 + 6, y + 8), (x0 - 6, y + 8)])
    yy = np.mgrid[0 : a.shape[0], 0 : a.shape[1]][0]
    w = M * np.clip((y + 8 - yy) / 4, 0, 1)
    zer = np.clip(2 * (y + 9) - yy, 0, a.shape[0] - 1)
    sv = a[zer, np.mgrid[0 : a.shape[0], 0 : a.shape[1]][1], :3]
    a[..., :3] = a[..., :3] * (1 - w[..., None]) + sv * w[..., None]
    a[..., 3] = np.maximum(a[..., 3], w * 255)
    t = np.array(D_)
    n = len(t)
    a = shtrih(a, t[: int(n * 0.66)][:: max(1, n // 12)], [[0, 3], [0.5, 6.5], [1, 2]], seed, TUSH)
    return shtrih(a, (t[int(n * 0.5) :] + [0, 1.5])[:: max(1, n // 12)], [[0, 1.5], [0.4, 6.5], [1, 3]], seed + 1, TUSH)


def bahroma(P, seredina, shag=48, seed=3, vniz=6, vverh=17):
    """низ живота прядями, от середины к краям: штрих начинается в меху, кончик пряди — чуть ниже линии.
    Отдаёт ломаную нижнего края и штрихи туши"""
    G = gladko(P)
    r = np.random.default_rng(seed)

    def y(x):
        return np.interp(x, G[:, 0], G[:, 1])

    x0, x1 = G[0, 0], G[-1, 0]
    kraj, L = [], []

    def polovina(zn, kon):
        K, x = [], seredina + zn * shag * 0.42
        while zn * (kon - x) > shag * 0.55:
            d = shag * r.uniform(0.7, 1.3)
            K.append((x, x + zn * d if zn * (kon - x - zn * d) > 0 else kon))
            x += zn * d
        if not K or zn * (kon - K[-1][1]) > 1:
            K.append((x, kon))
        o = []
        for b, a in K:
            # a — кончик, b — начало соседней пряди; сам штрих уходит под неё дальше
            n, v, zah = vniz * r.uniform(0.7, 1.3), vverh * r.uniform(0.8, 1.2), 0.5 * shag
            if abs(a - kon) < 2:
                n = 0

            def f(X, a=a, b=b, n=n, v=v, zah=zah):
                return y(X) + n - (n + v) * np.clip(zn * (a - X) / (abs(b - a) + zah), 0, 1) ** 1.25

            k = a + zn * 9 * (n > 0)  # кончик нависает над соседней прядью — остриём, а не обрубком
            o.append(
                (
                    [(float(k), float(f(k)) + 1), *((float(X), float(f(X))) for X in np.linspace(a, b, 6)[1:])],
                    [(float(X), float(f(X))) for X in np.linspace(b - zn * zah, k, 7)],
                )
            )
        return o

    lv, p = polovina(-1, x0), polovina(1, x1)
    for k, s in lv[::-1]:
        kraj += k
        L.append((s, [[0, 1.2], [0.4, 5], [0.8, 6], [1, 2.5]]))
    kraj.append((float(seredina), float(y(seredina) + 1)))
    for k, s in p:
        kraj += k[::-1]
        L.append((s, [[0, 1.2], [0.4, 5], [0.8, 6], [1, 2.5]]))
    a, b = lv[0][0][-1], p[0][0][-1]
    L.append(([(a[0] - 4, a[1]), (float(seredina), float(y(seredina) + 1)), (b[0] + 4, b[1])], [[0, 3], [0.5, 6], [1, 3]]))
    return kraj, L


def zhivot(a, levo, pravo, niz, ot, verh, seed=3, shag=48, ten=0.42, zn=(470, 300)):
    """передние лапы между задними лишние: живот закрыт мехом, снизу — пряди. levo и pravo — наружный край туши задних лап сверху вниз,
    niz — линия низа слева направо, ot — чистый мех (x0, y0, x1, y1), verh — с какой высоты закрывать"""
    h, w = a.shape[:2]
    kraj, L = bahroma(niz, (niz[0][0] + niz[-1][0]) / 2, shag, seed)
    M = poligon(h, w, [(levo[0][0], verh - 40), *levo, *kraj, *pravo[::-1], (pravo[0][0], verh - 40)])
    yy = np.mgrid[0:h, 0:w][0]
    M *= np.clip((yy - verh) / 26, 0, 1)
    # ниже прядей — ничего
    V = poligon(h, w, [levo[-1], *kraj, pravo[-1], (pravo[-1][0], h), (levo[-1][0], h)])
    stopy = poligon(h, w, [levo[0], *levo, (levo[0][0] - 300, levo[-1][1]), (levo[0][0] - 300, levo[0][1])]) + poligon(
        h, w, [pravo[0], *pravo, (pravo[0][0] + 300, pravo[-1][1]), (pravo[0][0] + 300, pravo[0][1])]
    )
    a[..., 3] *= 1 - V * (1 - np.clip(stopy, 0, 1)) * (yy > levo[-1][1] - 12)
    a = meh(a, M, ot, sg=34, seed=seed, zerno=zerno(*zn, 620, 420))
    # у лап и у земли мех темнее — они лежат вплотную
    d = cv2.distanceTransform((stopy < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    dn = np.interp(np.mgrid[0:h, 0:w][1], [p[0] for p in kraj], [p[1] for p in kraj]) - yy
    t = ten * np.maximum(np.exp(-d / 16), 0.8 * np.exp(-np.maximum(dn, 0) / 26)) * M
    a[..., :3] *= 1 - t[..., None]
    for i, (s, tl) in enumerate(L):
        a = shtrih(a, s, tl, seed=seed + i, cv=TUSH)
    return a


def shk_kot():
    """кот лез из коробки: лапы были срезаны её краем, под грудью — куски чужого рисунка. Лапы дорисованы целиком, грудь закрыта мехом"""
    a, _ = belye(sloy('shk_kot').astype(np.float32), glaza_ramki('shk_kot'))
    a, _, _ = shcheli(a, glaza_ramki('shk_kot'), otkr=26)
    h, w = a.shape[:2]
    yy = np.mgrid[0:h, 0:w][0]
    V = np.maximum(
        poligon(h, w, [(140, h), (196, 1464), (214, 1448), (256, 1404), (310, 1373), (360, 1354), (378, 1336), (430, 1328), (430, h)]),
        poligon(
            h, w, [(1430, h), (1374, 1464), (1354, 1450), (1318, 1411), (1272, 1377), (1222, 1354), (1204, 1336), (1150, 1328), (1150, h)]
        ),
    )
    V[1264:, 424:1157] = 1
    V[1226:1265, 580:1000] = 1
    a[..., 3] *= 1 - V
    # грудь: прежний тёмный мех продолжается до пола
    kraj, L = bahroma(
        [(420, 1452), (500, 1466), (620, 1475), (786, 1478), (950, 1475), (1070, 1466), (1150, 1452)], 786, 60, 4, vniz=6, vverh=20
    )
    a, M = mehom(a, [(440, 1190), *kraj, (1132, 1190)], (620, 1100, 940, 1212), 3, (470, 300), 1192, 32, 30, kus=(790, 330))
    a[..., :3] *= 1 - (0.3 * M * np.clip((yy - 1380) / 80, 0, 1))[..., None]
    for i, (s, t) in enumerate(L):
        a = shtrih(a, s, t, i, TUSH)
    lapa = [
        (159, 1247),
        (138, 1290),
        (134, 1330),
        (141, 1372),
        (160, 1412),
        (190, 1446),
        (232, 1470),
        (290, 1481),
        (346, 1474),
        (396, 1450),
        (430, 1410),
    ]
    lapa += [(448, 1362), (451, 1312), (440, 1262), (420, 1216), (366, 1178), (297, 1164), (225, 1180), (194, 1197)]
    pod = [
        (225, 1346),
        (236, 1316),
        (264, 1297),
        (297, 1292),
        (330, 1301),
        (353, 1320),
        (361, 1344),
        (350, 1374),
        (324, 1395),
        (290, 1408),
        (254, 1406),
        (230, 1384),
    ]

    def zerk(P, c):  # правая лапа нарисована почти зеркально левой
        return [(c - x, y) for x, y in P]

    st = cv2.erode((1 - V) * (yy > 1130).astype(np.float32), np.ones((5, 5)))
    for i, (P, D_, ot, nov) in enumerate(
        (
            (lapa, pod, (250, 1186, 326, 1222), lapa[4:15]),
            (zerk(lapa, 1573), zerk(pod, 1571), (1240, 1186, 1315, 1222), zerk(lapa, 1573)[4:15]),
        )
    ):
        G = [tuple(g) for g in gladko([*P, P[0]], 8)]
        M = poligon(h, w, G)
        # нарисованное остаётся, срезанное — мехом
        a, _ = mehom(a, G, ot, 9 + i, (470 + 90 * i, 330), 1216, 12, 20, krome=st)
        a[..., :3] *= 1 - (M * np.clip((yy - 1400) / 80, 0, 1) * 0.2)[..., None]
        a = shtrih(a, nov, [[0, 5], [0.12, 9], [0.5, 11], [0.85, 9], [1, 6]], 5 + i, TUSH)
        W = np.array(gladko([*D_, D_[0]], 6))
        m = poligon(h, w, [tuple(g) for g in W])
        x0, x1 = (270, 340) if i == 0 else (1240, 1310)
        b = a[1308:1342, x0:x1, :3]
        q = (m * np.clip(1 - cv2.GaussianBlur(cv2.erode(st, np.ones((7, 7))), (0, 0), 1.5), 0, 1))[..., None]
        zr = np.tile(b - cv2.GaussianBlur(b, (0, 0), 6), (h // b.shape[0] + 1, w // b.shape[1] + 1, 1))[:h, :w]
        cv = b.reshape(-1, 3).mean(0) * (1.01 - 0.09 * np.clip((yy - 1330) / 75, 0, 1) ** 2)[..., None] + zr
        a[..., :3] = a[..., :3] * (1 - q) + cv * q
        k = [tuple(g) for g in gladko((D_[6:] + D_[:1]), 6)]
        a = shtrih(a, k, [[0, 5], [0.3, 7], [0.8, 7], [1, 5]], 8 + i, TUSH)
    return a


def glaza_ramki(n, z=1.25):
    """рамки глаз: из данных позы, а если их нет — по зелёному цвету"""
    p = json.load(open(os.path.join(D, 'pozy.json'), encoding='utf-8')).get(n, {}).get('glaza')
    if p is None:
        _, C, H = lch(sloy(n))
        _, _, st, cn = cv2.connectedComponentsWithStats(((C > 45) & (H > 95) & (H < 130)).astype(np.uint8))
        p = [(*cn[i], st[i, 2] / 2, st[i, 3] / 2) for i in range(1, len(st)) if st[i, 4] > 1500]
    return [(int(g[0] - g[2] * z), int(g[1] - g[3] * z), int(g[0] + g[2] * z), int(g[1] + g[3] * z)) for g in p]


def kot_plechi():
    a, _ = belye(sloy('kot_plechi').astype(np.float32), glaza_ramki('kot_plechi'))
    return zhivot(
        a,
        [(372, 1104), (392, 1130), (407, 1163), (413.5, 1195), (412, 1222), (402, 1250), (394, 1260)],
        [(726, 1113), (709, 1136), (698.5, 1160), (692, 1180), (690, 1200), (692, 1224), (700, 1246), (712, 1262)],
        [(394, 1257), (440, 1266), (500, 1271), (553, 1273), (606, 1272), (665, 1267), (712, 1259)],
        (440, 960, 660, 1075),
        1046,
    )


def kot_dumaet():
    a, _ = belye(sloy('kot_dumaet').astype(np.float32), glaza_ramki('kot_dumaet'))
    return zhivot(
        a,
        [(404, 1250), (425, 1278), (441, 1312), (447.5, 1345), (446, 1372), (436, 1398), (428, 1410)],
        [(778, 1244), (757, 1274), (744, 1306), (738, 1340), (739, 1366), (748, 1392), (760, 1410)],
        [(428, 1406), (475, 1415), (535, 1420), (592, 1422), (650, 1421), (712, 1416), (760, 1408)],
        (460, 1195, 720, 1290),
        1196,
        seed=5,
    )


def mehom(a, P, ot, seed=3, zn=(470, 300), ot_y=None, pereh=16, sg=30, krome=None, kus=(560, 420)):
    """многоугольник P закрыть мехом поверх чего угодно (и прозрачного); от высоты ot_y мех проступает плавно; krome — что не трогать"""
    M = poligon(*a.shape[:2], P)
    if krome is not None:
        M *= 1 - krome
    if ot_y is not None:
        M *= np.clip((np.mgrid[0 : a.shape[0], 0 : a.shape[1]][0] - ot_y) / pereh, 0, 1)
    return meh(a, M, ot, sg=sg, seed=seed, zerno=zerno(*zn, *kus)), M


def iz_za_stola(n, y):
    """кот выглядывал из-за края стола и был срезан чертой; теперь у него есть низ: стопы, живот, хвост на полу. y — где была черта"""
    a, _ = belye(sloy(n).astype(np.float32), glaza_ramki(n))
    h = y + 52
    if a.shape[0] < h:
        a = np.concatenate([a, np.zeros((h - a.shape[0], a.shape[1], 4), np.float32)])
    yy = np.mgrid[0 : a.shape[0], 0 : a.shape[1]][0]
    # черта и всё ниже — прочь; под новым низом сначала ровный тёмный мех, чтобы шва не было
    a[y - 7 :, :, 3] = 0

    def q(*P):
        return [(x, y + v) for x, v in P]

    k1, L1 = bahroma(
        q((259, -12), (276, 8), (300, 16), (330, 18), (560, 15), (675, 18), (790, 15), (1030, 17), (1085, 13)), 675, 44, 4, vniz=5
    )
    k2, L2 = bahroma(q((1040, 14), (1110, 15), (1180, 15), (1250, 11), (1335, -6)), 1046, 46, 6, vniz=6, vverh=14)
    # стопы: уже нарисованный контур продолжается вниз и замыкается
    STOPY = (
        (
            (
                (275, -62),
                (277, -42),
                (284, -26),
                (295, -8),
                (326, 20),
                (370, 39),
                (420, 45),
                (472, 41),
                (520, 25),
                (551, 0),
                (566, -30),
                (566, -62),
            ),
            (474, y - 96, 546, y - 22),
        ),
        (
            (
                (777, -62),
                (776, -36),
                (782, -12),
                (800, 9),
                (838, 31),
                (884, 42),
                (932, 45),
                (982, 40),
                (1027, 23),
                (1060, -2),
                (1076, -24),
                (1083, -62),
            ),
            (792, y - 96, 866, y - 22),
        ),
    )
    F = np.clip(sum(poligon(*a.shape[:2], [tuple(g) for g in gladko(q(*P), 8)]) for P, _ in STOPY), 0, 1)
    a, M = mehom(a, [*q((258, -40)), *k1, *q((1085, -40))], (590, y - 200, 760, y - 70), ot_y=y - 34, pereh=24, krome=F * (yy < y - 9))
    a, M2 = mehom(
        a,
        [*q((1085, -40)), (1085, k2[2][1]), *[p for p in k2 if p[0] > 1085], *q((1338, -12), (1300, -16))],
        (1130, y - 90, 1250, y - 16),
        5,
        (430, 420),
        y - 22,
        12,
    )
    t = np.clip(np.maximum(M, M2) * np.clip((yy - y + 30) / 40, 0, 1) * 0.3, 0, 1)
    a[..., :3] *= 1 - t[..., None]
    for s, w in (*L1, *L2):
        a = shtrih(a, s, w, seed=int(s[0][0]), cv=TUSH)
    # бедро слева: контур продолжается до пола
    a = shtrih(a, q((252, -50), (256, -26), (266, -4), (288, 14)), [[0, 5], [0.5, 7], [1, 5]], 2, TUSH)
    # стопы — поверх, вместе с куском уже нарисованной: пол-стопы рисунок, низ — продолжение
    for i, (P, ot) in enumerate(STOPY):
        G = gladko(q(*P), 8)
        a, M = mehom(a, [tuple(g) for g in G], ot, 7 + i, (420 + 130 * i, 330), y - 15, 7, 16)
        d = np.clip((yy - y + 2) / 44, 0, 1) * M * 0.24
        a[..., :3] *= 1 - d[..., None]
        a = shtrih(a, q(*P[1:-1]), [[0, 4], [0.1, 7], [0.5, 10], [0.9, 7], [1, 4]], 5 + i, TUSH)
    return a


def tonkoe(a, R_, r=3):
    """в рамках R_ убрать тонкие чужие чёрточки (трава, край подушки): всё, что тоньше 2r"""
    k = a[..., 3] / 255
    e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    p = cv2.dilate(cv2.morphologyEx((k > 0.5).astype(np.uint8), cv2.MORPH_OPEN, e), np.ones((3, 3), np.uint8))
    w = cv2.GaussianBlur(p.astype(np.float32), (0, 0), 0.7)
    for x0, y0, x1, y1 in R_:
        k[y0:y1, x0:x1] = np.minimum(k[y0:y1, x0:x1], w[y0:y1, x0:x1])
    a[..., 3] = k * 255
    return a


def bez_teni(a, R_, glub=16, Lt=21):
    """в рамках R_ убрать серую тень пола, прилипшую снаружи контура: от края внутрь до туши"""
    L, C, _ = lch(a.round().clip(0, 255).astype(np.uint8))
    k = a[..., 3] / 255
    sv = ((L > Lt) & (C < 14)) | (k < 0.5)
    v = (k < 0.06).astype(np.uint8)
    for _ in range(glub):
        v = np.maximum(v, cv2.dilate(v, np.ones((3, 3), np.uint8)) & sv.astype(np.uint8))
    w = cv2.GaussianBlur(v.astype(np.float32), (0, 0), 0.7)
    for x0, y0, x1, y1 in R_:
        k[y0:y1, x0:x1] *= 1 - np.clip(w[y0:y1, x0:x1] * 1.15, 0, 1)
    return np.dstack([chisto(k, a[..., :3]), k * 255])


def pyatna(a, R_, cv=(240, 158, 150)):
    """подушечки лап в пятнах — ровный розовый цвет канала, объём остаётся"""
    L, C, H = lch(a.round().clip(0, 255).astype(np.uint8))
    for x0, y0, x1, y1 in R_:
        q = (L[y0:y1, x0:x1] > 52) & (C[y0:y1, x0:x1] > 7) & (H[y0:y1, x0:x1] > -20) & (H[y0:y1, x0:x1] < 70)
        q = cv2.morphologyEx(q.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        _, lb, st, _ = cv2.connectedComponentsWithStats(q)
        m = np.zeros(q.shape, np.uint8)
        for i in range(1, len(st)):
            if st[i, 4] > 300:
                m |= (lb == i).astype(np.uint8)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
        w = np.clip(d / 3, 0, 1)
        niz = np.zeros(m.shape, np.float32)
        for i in range(1, len(st)):
            if st[i, 4] > 300:
                t = np.clip((np.arange(m.shape[0]) - st[i, 1]) / st[i, 3], 0, 1)
                niz += (lb == i) * (1.05 - 0.13 * t[:, None] ** 2)
        b = a[y0:y1, x0:x1, :3]
        zer = b - cv2.GaussianBlur(b, (0, 0), 3)
        a[y0:y1, x0:x1, :3] = b * (1 - w[..., None]) + np.clip(np.array(cv, np.float32) * niz[..., None] + zer * 0.5, 0, 255) * w[..., None]
    return a


# коты, вырезанные из картинок владельца: бумага между прядями, срезанный кончик хвоста, следы пола
# svoe — рамки, где белое своё; dyr — точки закрытых кусков бумаги; kon — срез хвоста (x0, x1, y, выше на, уголёк);
# pol — всё в этих рамках прочь
K5 = {
    'k_zaval': {
        'svoe': [(560, 560, 920, 1060), (840, 130, 960, 360)],
        'kon': (1432, 1566, 574, 17, None),
        'ten': [(40, 1130, 1739, 1289)],
        'pyat': [(360, 1030, 620, 1270), (890, 1030, 1110, 1270)],
    },
    'k_chasyb': {'svoe': [], 'kon': (158, 300, 984, 13, None), 'dyr': [(1390, 846)]},
    'k_cheshet': {'svoe': [], 'kon': (1258, 1382, 669, 15, None), 'pol': [(0, 1508, 1562, 1531)], 'ten': [(0, 1400, 1562, 1531)]},
    'k_kolpak': {'svoe': [], 'kon': (240, 346, 703, 21, (292, 712, 46)), 'pol': [(225, 600, 360, 690)]},
    'k_magnit': {'svoe': [], 'kon': (312, 394, 425, 27, (352, 432, 46)), 'ton': [(0, 1440, 2102, 1547)], 'ten': [(0, 1440, 2102, 1547)]},
    'k_ruki': {'svoe': [], 'kon': (222, 348, 685, 24, None), 'ten': [(0, 1400, 1902, 1683)]},
    'k_bar': {'svoe': []},
    'k_boks': {'svoe': []},
    'k_dumal': {'svoe': [(1020, 740, 1420, 1320)]},
    'k_dysh': {'svoe': []},
    'k_magaz': {'svoe': [(340, 900, 1010, 1600)]},
    'k_most': {'svoe': []},
    'k_ochered': {
        'svoe': [(340, 860, 900, 1420), (900, 560, 1250, 960)],
        'nizhe': [
            (26, [(388, 1375), (405, 1382.5), (420, 1390), (440, 1398.5), (460, 1405), (480, 1411), (489, 1414)]),
            (12, [(710, 1440), (726, 1438)]),
            (19, [(727, 1438), (745, 1434), (751, 1431)]),
        ],
    },
    'k_park': {'svoe': []},
    'k_pech': {'svoe': []},
    'k_podush': {'svoe': [(1120, 700, 1497, 1160)], 'ton': [(500, 1240, 1497, 1343), (1330, 1120, 1497, 1343)]},
    'k_ruka': {'svoe': []},
    'k_shag': {'svoe': []},
    'k_upal': {'svoe': []},
    'k_zap': {'svoe': [(240, 80, 640, 340)]},
    'k_zerk': {'svoe': []},
    'k_shv': {'svoe': [(960, 1360, 1804, 1758), (600, 480, 1260, 1500)]},
    'k_stul': {'svoe': [(0, 880, 2080, 1600), (700, 500, 960, 1000)]},
    'golova_kota': {'svoe': []},
    'kn_a': {'svoe': [], 'ton': [(0, 880, 1332, 996)]},
    'kn_b': {'svoe': [], 'ton': [(0, 880, 1206, 1002)]},
    'sg_klubok': {'svoe': []},
    'sg_mysh': {'svoe': [(760, 0, 960, 190)], 'shtr': [(0, 690, 1139, 895)], 'ton': [(0, 700, 1139, 895)]},
    'sg_ryba': {
        'svoe': [(110, 400, 820, 972)],
        'shtr': [(0, 850, 540, 972), (720, 850, 1074, 972)],
        'ton': [(0, 860, 540, 972), (720, 860, 1074, 972)],
    },
}


def iz_kartinki(n):
    q = K5[n]
    a = sloy(n).astype(np.float32)
    for x0, y0, x1, y1 in q.get('pol', []):
        a[y0:y1, x0:x1, 3] = 0
    for gl, P in q.get('nizhe', []):
        # под этой линией (низ корзины) — только фон
        x = np.arange(P[0][0], P[-1][0] + 1)
        y = np.interp(x, *zip(*P, strict=True))
        t = np.clip(np.mgrid[0:gl, 0 : len(x)][0] + np.floor(y) - y - 1.5, 0, 1)
        for i, (xx, y0) in enumerate(zip(x, np.floor(y).astype(int), strict=True)):
            a[y0 : y0 + gl, xx, 3] *= 1 - t[: a.shape[0] - y0, i]
    if q.get('dyr'):
        a = dyrka(a, q['dyr'])
    a, _, _ = shcheli(a, [*q['svoe'], *glaza_ramki(n)], otkr=26)
    a[..., 3] = kroshki(a[..., 3] / 255) * 255
    if 'ten' in q:
        a = bez_teni(a, q['ten'])
    if 'shtr' in q:
        # штриховка пола под котом: светлее меха
        a = bez_teni(a, q['shtr'], 40, 40)
    if 'ton' in q:
        a = tonkoe(a, q['ton'])
        a[..., 3] = kroshki(a[..., 3] / 255) * 255
    if 'pyat' in q:
        a = pyatna(a, q['pyat'])
    if 'kon' in q:
        x0, x1, y, v, u = q['kon']
        a = konchik(a, x0, x1, y, v, u)
    return a


def boks_ruka2():
    """бьющая лапа боксёра: перчатка своя, с целым контуром, а сама лапа нарисована заново — ровный мех с прядями вместо рваной полоски"""
    a = sloy('boks_ruka2').astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    verh = [(0, 446), (60, 424), (150, 390), (250, 352), (340, 318), (430, 284), (500, 250), (556, 212), (604, 168)]
    niz = [(0, 664), (70, 632), (160, 590), (250, 548), (340, 508), (430, 468), (510, 426), (566, 392), (612, 362)]
    kn, Ln = bahroma(niz, 30, 44, 5, 5, 11)
    kv, Lv = bahroma([(x, -y) for x, y in verh], 30, 50, 8, 4, 9)
    M = poligon(h, w, [*kn, (650, 330), (650, 200), *[(x, -y) for x, y in kv][::-1]])
    # тон и зерно — с чистого бедра того же кота (480, 1260)
    z = zerno(470, 300, 620, 420)
    z = np.concatenate([z, z[:, ::-1]], 1)[:, :w]
    z = np.concatenate([z, z[::-1]], 0)[:h] * 4.6 / z.std()
    ton = np.float32([69, 69, 74])
    d = cv2.distanceTransform((M > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    os_ = np.interp(xx, [p[0] for p in verh], [p[1] for p in verh]), np.interp(xx, [p[0] for p in niz], [p[1] for p in niz])
    t = np.clip((yy - os_[0]) / np.maximum(os_[1] - os_[0], 1), 0, 1)
    sv = 1.1 - 0.3 * t - 0.12 * np.exp(-d / 16)
    sv *= 1 - 0.3 * np.exp(-np.maximum(612 - xx, 0) / 22)
    o = np.dstack([(ton * sv[..., None] + z).clip(0, 255), M * 255])
    for i, (q, tl) in enumerate(Ln + [([(x, -y) for x, y in q], tl) for q, tl in Lv]):
        o = shtrih(o, q, [[u, v * 0.8] for u, v in tl], seed=20 + i, cv=TUSH)
    o[..., 3] *= np.clip((xx - 25) / 80, 0, 1)
    # перчатка: своя, контур целиком одной тушью
    G = poligon(
        h,
        w,
        gladko([(590, 138), (606, 170), (620, 214), (625, 262), (620, 316), (608, 356), (594, 372)]).tolist()
        + [(640, 392), (700, 380), (800, 382), (850, 402), (w, 420), (w, 0), (690, 0), (640, 100)],
    )
    g = a.copy()
    g[..., 3] *= G
    g = shtrih(g, [(594, 140), (624, 126), (664, 119), (690, 124), (702, 134)], [[0, 6], [0.5, 9], [1, 6]], 31)
    g = shtrih(
        g,
        [
            (693, 122),
            (722, 70),
            (776, 24),
            (850, 7),
            (925, 20),
            (988, 66),
            (1028, 132),
            (1041, 210),
            (1028, 288),
            (984, 348),
            (922, 386),
            (856, 394),
            (818, 384),
            (794, 366),
            (786, 346),
            (796, 328),
        ],
        [[0, 7], [0.1, 9.5], [0.85, 9.5], [0.95, 8], [1, 4]],
        32,
    )
    g = shtrih(g, [(594, 370), (622, 378), (654, 380), (690, 370), (712, 356)], [[0, 6], [0.5, 9], [1, 6]], 33)
    g = shtrih(g, [(712, 358), (744, 371), (776, 374), (798, 369)], [[0, 6], [0.5, 9], [1, 6]], 34)
    g = shtrih(g, [(592, 140), (606, 170), (620, 214), (625, 262), (620, 316), (608, 356), (594, 372)], [[0, 7], [0.5, 10], [1, 7]], 35)
    A = g[..., 3:] / 255
    b = o[..., 3:] / 255
    q = A + b * (1 - A)
    return np.dstack([(g[..., :3] * A + o[..., :3] * b * (1 - A)) / np.maximum(q, 1e-4), q * 255])


KOTY = {
    'kot_plechi': kot_plechi,
    'kot_dumaet': kot_dumaet,
    'kot_kosit': lambda: iz_za_stola('kot_kosit', 1102),
    'kot_skuka': lambda: iz_za_stola('kot_skuka', 902),
    'shk_kot': shk_kot,
    'boks_ruka2': boks_ruka2,
    'k_chasy0': lambda: iz_kartinki('k_chasyb'),
    **{n: (lambda n=n: belye(s_taburetki(n, na_taburetke(n)), TAB[n].get('tel', []) + glaza_ramki(n))[0]) for n in TAB},
    **{n: (lambda n=n: iz_kartinki(n)) for n in K5},
}


def main():
    o = sys.argv[1]
    os.makedirs(o, exist_ok=True)
    N = json.load(open(os.path.join(D, 'nabor.json'), encoding='utf-8'))
    S = []
    for n in sys.argv[2:] or KOTY:
        a = KOTY[n]().round().clip(0, 255).astype(np.uint8)
        L = {n: a}
        if a.shape[0] != N[n]['h']:
            # холст вырос вниз: глаза лежат там же, но холст у них тот же, что у кота
            d = a.shape[0] - N[n]['h']
            stary = sloy(n)
            for m in (n + '_bz', 'zv_' + n, 'zr_' + n):
                if m in N:
                    b = np.pad(sloy(m), ((0, max(0, d)), (0, 0), (0, 0)))[: a.shape[0]]
                    if not m.startswith('zr_'):
                        r = (b != np.pad(stary, ((0, max(0, d)), (0, 0), (0, 0)))[: a.shape[0]]).any(2)
                        b = np.where(r[..., None], b, a)
                    L[m] = b
        for m, b in L.items():
            Image.fromarray(b).save(os.path.join(o, m + '.png'), compress_level=2)
            S.append({'s': m, 'f': os.path.abspath(os.path.join(o, m + '.png'))})
        print(n, a.shape[1], a.shape[0], flush=True)
    json.dump(S, open(os.path.join(o, 'spisok.json'), 'w'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
