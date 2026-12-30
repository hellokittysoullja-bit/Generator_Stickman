"""Чистка слоёв после просмотра в полный размер. python3 chistka9.py ЗАПАС [kn zap boks park]
kn — передние лапы у кота с красной кнопкой (были прозрачные пальцы), zap — ухо и зрачки кота с листками,
boks — плечо бьющей лапы (торчал обрывок), park — сплошной контур парка и гуляющего кота."""

import json
import os
import shutil
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from obsch import S5, V5, x2

TU = np.array([33, 28, 27], np.float32)


def ot(n, z):
    """слой из запаса (первый прогон кладёт его туда)"""
    p, k = os.path.join(S5, n + '.png'), os.path.join(z, n + '.png')
    os.makedirs(z, exist_ok=True)
    if not os.path.exists(k):
        shutil.copy2(p, k)
    return np.asarray(Image.open(k).convert('RGBA')).copy()


def do(n, q):
    p = os.path.join(S5, n + '.png')
    Image.fromarray(q).save(p + '.tmp', 'PNG', compress_level=3)
    os.replace(p + '.tmp', p)
    print(n, q.shape)


def mesto(q, a):
    """где слой q лежит на исходном листе a: сдвиг (x, y) по самому контрастному куску"""
    h, w = q.shape[:2]
    y0, x0, r = int(h * .55), int(w * .42), 260
    t = q[y0 : y0 + r, x0 : x0 + r, :3].astype(np.float32).mean(2)
    s = cv2.matchTemplate(a.astype(np.float32).mean(2), t, cv2.TM_CCOEFF_NORMED)
    _, v, _, p = cv2.minMaxLoc(s)
    print('место', p[0] - x0, p[1] - y0, round(v, 3))
    return p[0] - x0, p[1] - y0


def zalit(m):
    """дырки внутри маски — внутрь"""
    f = np.pad(m, 1).astype(np.uint8)
    n = np.zeros((f.shape[0] + 2, f.shape[1] + 2), np.uint8)
    g = f.copy()
    cv2.floodFill(g, n, (0, 0), 1)
    return ((f > 0) | (g == 0))[1:-1, 1:-1].astype(np.uint8)


def kroshki(q, G, porog=170, pl=2600, krome=()):
    """светлые обрывки бумаги у края фигуры — прочь; глаза и krome (коробки) не трогаем"""
    f = q[..., :3].astype(np.float32)
    b = ((f.mean(2) > porog) & (f.max(2) - f.min(2) < 40) & (q[..., 3] > 30)).astype(np.uint8)
    for x, y, rx, ry, _ in G:
        cv2.ellipse(b, (int(x), int(y)), (int(rx + 16), int(ry + 16)), 0, 0, 360, 0, -1)
    for x0, y0, x1, y1 in krome:
        b[y0:y1, x0:x1] = 0
    kk, L, s, _ = cv2.connectedComponentsWithStats(b)
    kray = cv2.dilate((q[..., 3] < 20).astype(np.uint8), np.ones((61, 61), np.uint8))
    for i in range(1, kk):
        m = L == i
        if s[i, 4] < pl and (kray[m] > 0).any():
            q[..., 3][cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
    return q


# передние лапы на исходном листе, обведены вручную (увеличенный вдвое кусок от 960, 1240)
LAPY = {
    'kn_a': ('b_kn1', [[(250, 318), (340, 326), (400, 330), (440, 354), (456, 385), (459, 415), (452, 440), (436, 458), (410, 468), (370, 474), (330, 474), (290, 477), (240, 469), (214, 453), (196, 430), (184, 400), (210, 350)],
                       [(560, 318), (600, 312), (660, 320), (690, 328), (712, 352), (722, 385), (720, 415), (706, 434), (680, 442), (640, 442), (600, 442), (560, 435), (534, 416), (522, 390), (520, 350)]]),
    'kn_b': ('b_kn2', [[(420, 372), (500, 364), (560, 368), (600, 394), (613, 430), (608, 465), (590, 487), (560, 498), (500, 498), (450, 495), (400, 485), (372, 467), (358, 440), (380, 405)],
                       [(660, 390), (700, 370), (750, 350), (782, 354), (810, 375), (823, 405), (825, 435), (813, 457), (780, 467), (740, 469), (690, 467), (640, 463), (640, 430)]]),
}


def kn(z):
    G = json.load(open(os.path.join(V5, 'pozy5.json')))
    for n, (f, PP) in LAPY.items():
        a = x2(f)
        dx, dy = mesto(ot(n, z), a)
        g = a.astype(np.float32).mean(2, keepdims=True)
        g = np.repeat(np.minimum(g, 92 + (g - 92) * .25) * .88, 3, 2)  # блики на пальцах не белые, шерсть серая
        for k in (n, n + '_bz', 'zv_' + n):
            q = ot(k, z)
            h, w = q.shape[:2]
            q = kroshki(q, G[n]['glaza'], 150, 900)
            m = np.zeros((h * 4, w * 4), np.uint8)
            P_ = [np.array([((960 + x / 2 - dx + .5) * 4, (1240 + y / 2 - dy + .5) * 4) for x, y in p]).round().astype(np.int32) for p in PP]
            for p in P_:
                cv2.fillPoly(m, [p], 255)
            m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 3), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            # прежний рваный низ у лап убираем, потом заливаем дырки в ноге и кладём лапы
            y0 = int(min(p[:, 1].min() for p in P_) / 4)
            al = (q[..., 3] > 128).astype(np.uint8)
            d = ((zalit(np.maximum(al, (m > .5).astype(np.uint8))) > 0) & (al == 0)).astype(np.uint8)
            d[: y0 - 60] = 0
            dm = cv2.dilate(d, np.ones((7, 7), np.uint8))
            q[..., :3] = cv2.inpaint(q[..., :3], dm, 4, cv2.INPAINT_TELEA)
            q[..., 3] = np.where((dm > 0) & (np.arange(h)[:, None] < y0 + 30), 255, q[..., 3])
            c = np.zeros((h, w, 3), np.float32)
            ch = min(h, a.shape[0] - dy)
            c[:ch] = g[dy : dy + ch, dx : dx + w]
            ys = np.arange(h)[:, None].astype(np.float32)
            w_ = m * np.clip((ys - y0) / 20, 0, 1)
            q[..., :3] = np.clip(q[..., :3] * (1 - w_[..., None]) + c * w_[..., None], 0, 255).round().astype(np.uint8)
            q[..., 3] = np.maximum(q[..., 3], (m * 255).round().astype(np.uint8))
            do(k, q)


def zap(z):
    G = json.load(open(os.path.join(V5, 'pozy5.json')))
    print({k: v for k, v in G['k_zap'].items() if k in ('glaza', 'gl', 'zr')})
    for k in ('k_zap', 'k_zap_bz', 'zv_k_zap'):
        q = ot(k, z)
        h, w = q.shape[:2]
        v = q[..., :3].astype(np.float32).mean(2)
        st = q[..., :3].max(2).astype(np.float32) - q[..., :3].min(2)
        # белая полоска и линия справа от уха
        for y in range(70, 345):
            r = np.nonzero((v[y, 1150:1215] > 168) & (st[y, 1150:1215] < 40) & (q[y, 1150:1215, 3] > 60))[0]
            if len(r):
                q[y, 1150 + r[0] - 1 :, 3] = np.where(np.arange(1150 + r[0] - 1, w) < 1216, 0, q[y, 1150 + r[0] - 1 :, 3])
        # обрывок слева от сложенного уха: тонкое убирает размыкание
        for x0, y0, x1, y1 in ((330, 255, 470, 470), (1140, 60, 1230, 360)):
            a = (q[y0:y1, x0:x1, 3] > 40).astype(np.uint8)
            o = cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
            kk, L, s, _ = cv2.connectedComponentsWithStats(o)
            o = (L == 1 + np.argmax(s[1:, 4])).astype(np.uint8)
            o = cv2.dilate(o, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
            sg = cv2.GaussianBlur(o.astype(np.float32), (0, 0), 1.0)
            pl = np.ones_like(sg)
            q[y0:y1, x0:x1, 3] = (q[y0:y1, x0:x1, 3] * np.where(pl > 0, sg, 1)).round().astype(np.uint8)
        q = kroshki(q, G['k_zap']['glaza'], 185, 2600, [(590, 60, 1010, 320), (790, 480, 960, 680)])
        if k == 'k_zap_bz':
            bz = q.copy()
        do(k, q)
    # зрачки: один чёрный овал и один блик, как у остальных поз
    S = 4
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, y, a, b in ((715, 424, 33, 45), (992, 396, 32, 44)):
        d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=(24, 20, 20, 255))
        d.ellipse([(x + 3) * S, (y - b + 9) * S, (x + 27) * S, (y - b + 35) * S], fill=(255, 255, 255, 255))
    zr = np.asarray(im.resize((w, h), Image.LANCZOS)).copy()
    ot('zr_k_zap', z)
    do('zr_k_zap', zr)
    A = Image.fromarray(bz)
    A.alpha_composite(Image.fromarray(zr))
    do('k_zap', np.asarray(A))


def boks(z):
    """бьющая лапа: вместо обрывка — плечо, продолжение самой лапы; слой шире на DX слева и на DY снизу"""
    q = kroshki(ot('boks_ruka', z), [], 150, 900)
    h, w = q.shape[:2]
    DX, DY, X0, R = 260, 190, 96, 104
    n = np.zeros((h + DY, w + DX, 4), np.float32)
    n[:h, DX:] = q
    n[..., :3] *= n[..., 3:] / 255
    al = q[..., 3] > 128
    top = np.array([np.nonzero(al[:, x])[0].min() for x in range(X0, X0 + R + 1)], np.float32)
    bot = np.array([np.nonzero(al[:, x])[0].max() for x in range(X0, X0 + R + 1)], np.float32)
    c, t = cv2.GaussianBlur((top + bot)[None] / 2, (0, 0), 9)[0], cv2.GaussianBlur((bot - top)[None], (0, 0), 9)[0]
    sk = (c[60] - c[0]) / 60  # наклон лапы: влево — вниз
    mx, my = np.meshgrid(np.arange(n.shape[1], dtype=np.float32), np.arange(n.shape[0], dtype=np.float32))
    for X_ in range(DX + X0, DX + 300):  # от манжеты к локтю лапа чуть толще
        j = X_ - DX - X0
        x_ = np.nonzero(al[:, X_ - DX])[0]
        c0 = (x_.min() + x_.max()) / 2 if j > R else c[j]
        my[:, X_] = c0 + (my[:, X_] - c0) / (1 + .24 * (1 - j / (300 - X0)))
    for X_ in range(DX + X0):
        d = DX + X0 - X_
        j = d % (2 * R)
        j = j if j <= R else 2 * R - j
        k = t[j] / t[0] / (1.24 + .26 * min(d, 200) / 200)
        cy = c[0] - sk * d * (1 - .0006 * d)
        mx[:, X_] = DX + X0 + j
        my[:, X_] = c[j] + (my[:, X_] - cy) * k
    o = cv2.remap(n, mx, my, cv2.INTER_LINEAR, borderValue=0)
    f = np.clip((np.arange(n.shape[1])[None, :, None] - 20) / 90, 0, 1)
    o = o * f
    a = o[..., 3:] / 255
    rgb = np.where(a > 1e-3, o[..., :3] / np.maximum(a, 1e-3), 0)
    do('boks_ruka2', np.dstack([rgb, o[..., 3]]).clip(0, 255).round().astype(np.uint8))


def liniya(v, porog, r):
    """две тонкие линии контура и всё между ними → одна сплошная"""
    t = (v < porog).astype(np.uint8)
    k = cv2.morphologyEx(t, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    k = cv2.morphologyEx(k, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    return k


def park(z):
    q = ot('z_park', z)
    v = q[..., :3].astype(np.float32).mean(2)
    k = liniya(v, 96, 17)
    # поблёкшие куски той же линии: темнее соседей и рядом с уже найденным контуром
    b = cv2.dilate(cv2.GaussianBlur(v, (0, 0), 1.5), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    ryad = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (35, 35)))
    t = ((cv2.GaussianBlur(v, (0, 0), 1.2) < .85 * b) & (ryad > 0)).astype(np.uint8)
    t = cv2.morphologyEx(np.maximum(k, t), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
    shir = cv2.dilate(cv2.erode(t, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
    k = np.maximum(k, np.where(shir > 0, 0, t)).astype(np.uint8)  # широкие пятна — это тень куста, а не линия
    kk, L, s, _ = cv2.connectedComponentsWithStats((cv2.morphologyEx(k, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) == 0).astype(np.uint8))
    k = np.maximum(k, np.isin(L, [i for i in range(1, kk) if s[i, 4] < 700]).astype(np.uint8))  # светлые точки внутри линии
    m = cv2.GaussianBlur(cv2.erode(k, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)[..., None]
    q[..., :3] = (q[..., :3] * (1 - m) + TU * m).round().astype(np.uint8)
    do('z_park', q)
    G = json.load(open(os.path.join(V5, 'pozy5.json')))['k_park']
    print({a: b for a, b in G.items() if a not in ('hv', 'ushi')})
    for n in ('k_park', 'k_park_bz', 'zv_k_park'):
        q = ot(n, z)
        a = (q[..., 3] > 128).astype(np.uint8)
        vn = cv2.distanceTransform(np.pad(a, 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
        f = q[..., :3].astype(np.float32)
        ty = f.max(2) < 92  # только шерсть и тушь, не усы и не розовое
        o = np.clip((9.5 - vn) / 2.5, 0, 1) * (vn > 0) * cv2.GaussianBlur(ty.astype(np.float32), (0, 0), 1.0)
        # ободки глаз: кольцо вокруг зелёного
        z_ = ((f[..., 1] - f[..., 2] > 60) & (f[..., 1] > 120)).astype(np.uint8)
        z_ = zalit(cv2.morphologyEx(z_, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)))
        z_ = cv2.morphologyEx(z_, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
        d = cv2.distanceTransform(1 - z_, cv2.DIST_L2, 5)
        if z_.sum() > 4000:
            o = np.maximum(o, np.clip((13 - d) / 2, 0, 1) * np.clip((d + .5) / 1.5, 0, 1) * (z_ == 0))
        # рот и нос: зазоры в тонких линиях
        l = liniya(np.where(f.max(2) - f.min(2) > 40, 200, f.mean(2)), 42, 7)
        o = np.maximum(o, cv2.GaussianBlur(l.astype(np.float32), (0, 0), .8) * .0)
        o = o[..., None]
        q[..., :3] = (f * (1 - o) + TU * o).round().astype(np.uint8)
        do(n, q)


def tkan(src, h, w, r=46, n=9, zerno=4):
    """шерсть случайными лоскутами из src (вычтена общая яркость): без зеркального узора"""
    rng = np.random.default_rng(zerno)
    f = src.astype(np.float32)
    f = f - cv2.GaussianBlur(f, (0, 0), 12)
    a = np.hanning(2 * r + 2)[1:-1]
    W = np.outer(a, a).astype(np.float32)
    o, d = np.zeros((h + 4 * r, w + 4 * r), np.float32), np.zeros((h + 4 * r, w + 4 * r), np.float32)
    for _ in range(int((h + 2 * r) * (w + 2 * r) / (r * r) * n / 2)):
        y, x = rng.integers(0, h + 2 * r), rng.integers(0, w + 2 * r)
        sy, sx = rng.integers(0, f.shape[0] - 2 * r), rng.integers(0, f.shape[1] - 2 * r)
        o[y : y + 2 * r, x : x + 2 * r] += f[sy : sy + 2 * r, sx : sx + 2 * r] * W
        d[y : y + 2 * r, x : x + 2 * r] += W * W
    o = (o / np.sqrt(np.maximum(d, 1e-3)))[2 * r : 2 * r + h, 2 * r : 2 * r + w]
    return o


def pryadi(sh_, L_, S=4):
    """маска туши: сужающиеся прядки, каждая — [(x, y), …], толщина у корня"""
    m = np.zeros((sh_[0] * S, sh_[1] * S), np.uint8)
    for P, z in L_:
        P = np.array(P, np.float32)
        t = np.linspace(0, 1, 40)
        if len(P) == 3:
            Q = np.outer((1 - t) ** 2, P[0]) + np.outer(2 * t * (1 - t), P[1]) + np.outer(t * t, P[2])
        else:
            Q = np.outer(1 - t, P[0]) + np.outer(t, P[1])
        for (x, y), k in zip(Q, t):
            cv2.circle(m, (int(x * S), int(y * S)), max(1, int(z * S * (1 - .85 * k ** 1.5) / 2)), 255, -1)
    return cv2.resize(m, (sh_[1], sh_[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def grud(z):
    """кот за ноутбуком: на груди остался призрак убранного телефона — новая шерсть, подбородок и прядки; кулак без серой каймы"""
    X0, Y0, w, h = 740, 940, 720, 470  # рабочий кусок листа
    E = lambda P: np.array([(x / 2, y / 2 + 20) for x, y in P], np.float32)  # из вида ×2 от (740, 960)
    kul = E([(332, 470), (345, 520), (370, 502), (420, 485), (470, 473), (520, 475), (562, 493), (591, 528), (603, 563), (625, 598), (639, 640), (635, 682), (621, 712), (623, 752), (607, 788), (562, 813), (502, 835), (442, 853), (374, 869), (300, 896), (0, 960), (0, 600), (120, 520), (240, 560)])
    F = E([(388, 270), (372, 350), (352, 410), (330, 462), (345, 520), (420, 485), (520, 475), (591, 528), (639, 640), (635, 682), (623, 752), (562, 813), (442, 853), (330, 884), (330, 900), (840, 900), (850, 740), (905, 600), (945, 500), (990, 380), (1004, 260), (992, 160), (930, 108), (800, 70), (640, 46), (540, 44), (450, 40), (396, 100), (392, 200)])
    def pol(P, sg=.8):
        m = np.zeros((h * 4, w * 4), np.uint8)
        cv2.fillPoly(m, [(P * 4).round().astype(np.int32)], 255)
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), sg) if sg else m
    q0 = ot('z_nbt', z)
    print('лист', q0.shape)
    k = q0[Y0 : Y0 + h, X0 : X0 + w, :3].astype(np.float32)
    v = k.mean(2)
    mf, mk = pol(F, 0), pol(kul, .7)
    stol = np.arange(h)[:, None] > (880 / 2 + 20 - 3)
    # общая яркость вокруг дырки
    zh = (k[..., 0] - k[..., 2]) > 34
    vn = (mf < .02) & (mk < .02) & ~stol & (v > 40) & (v < 150) & ~cv2.dilate(zh.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    lo, ves = np.where(vn, v, 0).astype(np.float32), vn.astype(np.float32)
    baza, est = np.zeros_like(v), np.zeros_like(v)
    for sg in (6, 14, 30, 60, 110):
        a, b = cv2.GaussianBlur(lo, (0, 0), sg), cv2.GaussianBlur(ves, (0, 0), sg)
        kf = np.clip(b * 6, 0, 1) * (1 - est)
        baza += a / np.maximum(b, 1e-4) * kf
        est += kf
    baza /= np.maximum(est, 1e-3)
    # подбородок: линия от левых прядок к правым; под ней тень
    lin = E([(372, 292), (470, 330), (600, 356), (740, 364), (880, 352), (1010, 330), (1120, 306)])
    yl = np.interp(np.arange(w), lin[:, 0], lin[:, 1])[None, :]
    pod = np.arange(h)[:, None] - yl
    baza = cv2.GaussianBlur(np.where(pod < 0, np.minimum(baza, 128), np.minimum(baza, 88)).astype(np.float32), (0, 0), 14)
    ten = np.where(pod > 0, .74 + .2 * np.clip(pod / 95, 0, 1), 1)
    ten = 1 - (1 - ten) * np.clip((np.arange(w)[None, :] - 170) / 40, 0, 1) * np.clip((575 - np.arange(w)[None, :]) / 70, 0, 1)
    ten = cv2.GaussianBlur(ten.astype(np.float32), (0, 0), 2.2)
    t = tkan(q0[1220:1395, 752:1012, :3].astype(np.float32).mean(2), h, w)
    n = np.clip(baza * ten + t * .95, 24, 150)[..., None] * np.array([1.0, .985, .985], np.float32)
    m = np.clip(cv2.GaussianBlur(cv2.erode(mf, np.ones((9, 9), np.uint8)), (0, 0), 7) * 1.25, 0, 1)
    m = np.maximum(m, pol(F, 0) * cv2.GaussianBlur(cv2.dilate(mk, np.ones((41, 41), np.uint8)), (0, 0), 6))  # у кулака — вплотную
    m = (m * (1 - mk) * (~stol))[..., None]
    k = k * (1 - m) + n * m
    # рыжий отсвет экрана на груди и подбородке — почти серый
    gl = np.clip((k[..., 0] - k[..., 2] - 12) / 26, 0, 1) * pol(E([(900, 90), (1400, 60), (1400, 230), (1300, 300), (1330, 420), (1290, 560), (1000, 800), (860, 760), (900, 400)]), 8)
    s = k.mean(2, keepdims=True)
    k = k * (1 - gl[..., None] * .86) + (s * np.where(pod < 6, .90, .62)[..., None] * np.array([1.01, .995, .985], np.float32)) * gl[..., None] * .86
    # прядки подбородка и груди
    rng = np.random.default_rng(8)
    L_ = []
    for x, q, d in ((194, .9, 24), (214, .8, 19), (247, .55, 27), (262, .5, 18), (301, .3, 25), (338, .1, 22), (352, .05, 28), (392, -.1, 20), (425, -.25, 27), (438, -.3, 17), (474, -.5, 24), (505, -.7, 28), (522, -.8, 19)):
        y = float(np.interp(x, lin[:, 0], lin[:, 1])) - 6  # пучок: штрих вниз по шерсти, слева — вправо, справа — влево
        L_.append(([(x - q * 9, y - 5), (x + q * 3, y + d * .35), (x + q * 13, y + d * .82)], rng.uniform(4.2, 5.6)))
        if d > 21:
            L_.append(([(x + q * 13, y + d * .82), (x + q * 9 + 4, y + d * .3), (x + q * 6 + 9, y + 1)], 3.0))
    for x, y, a in ((262, 262, 16), (300, 284, 20), (352, 292, 19), (404, 276, 17), (330, 332, 18), (380, 346, 16), (424, 322, 15), (352, 398, 15), (398, 392, 14)):
        L_.append(([(x, y), (x + 1, y + a * .6), (x - 5, y + a)], 4.2))
    i_ = pryadi((h, w), L_)
    i_ = i_ * (1 - mk) * (~stol)
    k = k * (1 - i_[..., None]) + TU * i_[..., None]
    # край стола под котом: одна ровная линия вместо двух
    y1 = int(878 / 2 + 20)
    pl = k[y1 + 8 : y1 + 26, 800 // 2 + 10 : 940 // 2].mean((0, 1))
    zon = pol(E([(330, 886), (800, 884), (800, 910), (420, 912), (330, 902)]), 1.5)[..., None]
    k = k * (1 - zon) + (pl + (rng.normal(0, 2.2, (h, w, 1)).astype(np.float32))) * zon
    l2 = np.zeros((h * 4, w * 4), np.uint8)
    cv2.polylines(l2, [(E([(316, 893), (430, 885), (620, 881), (800, 880), (1020, 878)]) * 4).round().astype(np.int32)], False, 255, 20, cv2.LINE_AA)
    l2 = cv2.resize(l2, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
    k = k * (1 - l2) + TU * l2
    k = k.clip(0, 255).round().astype(np.uint8)
    for n_ in ('z_nbt', 'z_nbt_bz', 'zv_z_nbt'):
        q = ot(n_, z)
        d = np.abs(q[Y0 : Y0 + h, X0 : X0 + w, :3].astype(int) - q0[Y0 : Y0 + h, X0 : X0 + w, :3]).max(2) > 6  # там, где слой отличается (глаза, веки), не трогаем
        d = cv2.dilate(d.astype(np.uint8), np.ones((7, 7), np.uint8))[..., None] > 0
        q[Y0 : Y0 + h, X0 : X0 + w, :3] = np.where(d, q[Y0 : Y0 + h, X0 : X0 + w, :3], k)
        do(n_, q)
    # кулак поверх телефона: без серой каймы
    l_ = ot('nbt_lapa', z)
    m2 = np.zeros(l_.shape[:2], np.float32)
    ox, oy = 854 - X0, 1189 - Y0
    m2[:] = pol(kul, .7)[oy : oy + l_.shape[0], ox : ox + l_.shape[1]]
    l_[..., 3] = (l_[..., 3] * m2).round().astype(np.uint8)
    do('nbt_lapa', l_)


BP = [(489, 286), (486, 295), (479, 304), (468, 318.5), (456.5, 328), (443, 337), (427, 347), (409, 356.5), (391, 366.5), (377, 376.5), (363, 388), (350, 401), (340.5, 413), (335, 426), (333, 441), (334.5, 452), (340, 464), (349, 472.5), (361, 478), (377, 482), (396, 479), (414, 473), (432, 464), (448, 454), (464, 443.5), (478, 433.5), (491, 426.5), (507, 416.5), (523, 409.5), (538, 404.5), (557, 404.5), (598, 405), (637, 402)]


def ruka(z):
    """рука с телефоном: большой палец вырезан по своему контуру, за телефоном — ладонь с пальцами, спинка телефона — отдельно, без пальца"""
    a = ot('r_tel', z).astype(np.float32)
    H_, W_ = a.shape[:2]
    S = 4

    def pol(P, sg=.7):
        m = np.zeros((H_ * S, W_ * S), np.uint8)
        cv2.fillPoly(m, [(np.array(P, np.float32) * S).round().astype(np.int32)], 255)
        m = cv2.resize(m, (W_, H_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), sg) if sg else m

    def lin(P, w, f=0):
        """тушевая линия по точкам: чуть дрожит, к концам (f) сужается"""
        P = np.array(P, np.float32)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        t = np.linspace(0, d[-1], int(d[-1] * 3))
        x, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])
        g = np.ones(61) / 61
        x[30:-30], y[30:-30] = np.convolve(x, g, 'valid'), np.convolve(y, g, 'valid')
        m = np.zeros((H_ * S, W_ * S), np.uint8)
        rng = np.random.default_rng(int(P.sum()))
        dr = cv2.GaussianBlur(rng.normal(0, 1, (len(t), 1)).astype(np.float32), (1, 0), sigmaX=1, sigmaY=9).ravel() * 3.2
        for q in range(len(t)):
            e = 1 - f * abs(q / len(t) * 2 - 1) ** 3 if f else 1
            cv2.circle(m, (int(x[q] * S), int(y[q] * S)), max(1, int((w + dr[q]) * e * S / 2)), 255, -1)
        return cv2.resize(m, (W_, H_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

    TUR = np.array([38, 27, 22], np.float32)
    bol = pol(BP + [(660, 372), (640, 300), (560, 240), (520, 238), (503, 262)], .6)
    # 1. большой палец
    b = a.copy()
    b[..., 3] *= bol
    do('r_bol', b.round().astype(np.uint8))
    # 2. спинка телефона без руки: спрятанный кусок — тот же правый край ниже по корпусу; угол — дугой (замерен по рисунку)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    C_, R_ = (413, 340.4), 100  # центр и радиус верхнего правого угла
    ug = lambda r: [(C_[0] + r * np.cos(w), C_[1] + r * np.sin(w)) for w in np.linspace(np.radians(-76), np.radians(20), 40)]
    vd = (-.342, .94)  # вдоль правого края вниз
    bok = lambda r, t: (C_[0] + r * np.cos(np.radians(20)) + vd[0] * t, C_[1] + r * np.sin(np.radians(20)) + vd[1] * t)
    telo = pol([(200, 184)] + ug(R_) + [bok(R_ + 4, 16), bok(R_ + 4, 600), (100, 800)], .5)
    dx, dy = -80, 221
    sd = np.zeros_like(a)
    sd[: H_ - dy, -dx:] = a[dy:, : W_ + dx]
    NIZ_ = [(520, 324), (360, 856), (302, 887), (252, 882), (14, 808), (-6, 764), (-2, 728), (90, 232), (126, 176)]
    tl = pol([(200, 172), (262, 190), (278, 203.5), (318, 215.8), (430, 244.2), (470, 257.8), (485, 268.5), (493, 283)] + NIZ_, .5)  # телефон вместе со своей линией сверху
    pal = pol(BP + [(700, 392), (700, 200), (520, 200), (499, 262)], 0)
    pal = np.maximum(pal, pol([(470, 420), (560, 380), (560, 520), (440, 520), (452, 490)], 0))  # и палец, что выглядывает снизу
    pal = np.clip(cv2.GaussianBlur(cv2.dilate(pal, np.ones((9, 9), np.uint8)), (0, 0), 1.6) * 1.25, 0, 1)
    ten_ = pol([(330, 470), (350, 480), (377, 484), (430, 466), (470, 440), (474, 486), (462, 520), (420, 512), (372, 502)], 5)  # тень от пальца на корпусе
    k = np.maximum(pal, ten_)[..., None]
    n = sd.copy()
    gr = a[292:328, 368:418, :3].reshape(-1, 3).mean(0)
    vu = ((xx - C_[0]) * vd[0] + (yy - C_[1]) * vd[1])  # выше начала дуги рисуем сами
    e = np.clip((14 - vu) / 12, 0, 1)[..., None]
    n[..., :3] = n[..., :3] * (1 - e) + (gr + tkan(a[560:760, 130:330, :3].mean(2), H_, W_)[..., None]) * e
    n[..., 3:] = n[..., 3:] * (1 - e) + 255 * e
    for m, w in ((lin(ug(R_ - 20) + [bok(R_ - 20, t) for t in (6, 12, 18)], 2.6), .8), (lin(ug(R_ - 4.4) + [bok(R_ - 4.4, t) for t in (6, 12, 18)], 8.8), 1)):
        m = m[..., None] * w * e
        n[..., :3] = n[..., :3] * (1 - m) + TUR * m
    z_ = np.zeros_like(a)
    z_[..., :3] = a[..., :3] * (1 - k) + n[..., :3] * k
    z_[..., 3] = a[..., 3] * tl * (1 - k[..., 0]) + n[..., 3] * telo * k[..., 0]
    do('r_zad', z_.clip(0, 255).round().astype(np.uint8))
    # 3. пустая рука: пальцы за телефоном
    c = a.copy()
    c[..., 3] *= 1 - pol([(200, 184), (262, 206), (278, 210.5), (318, 221.5), (430, 253), (470, 266.5), (482, 276), (487, 287)] + NIZ_, .5) * (1 - bol)
    for P in ([(196, 160), (276, 194), (276, 262), (196, 236)], [(300, 900), (318, 840), (440, 500), (440, 440), (466, 420), (474.5, 431), (464.5, 477), (464, 489.5), (478, 492), (486, 540), (380, 900)]):
        c[..., 3] *= 1 - pol(P, .5) * (1 - bol)
    M3 = [([(280, 200), (270, 222), (274, 246), (292, 262), (330, 268), (420, 286), (500, 300), (500, 240)], [(278, 204), (270, 222), (274, 246), (292, 262), (330, 268), (392, 280)]),
          ([(300, 262), (292, 284), (300, 308), (324, 322), (372, 328), (470, 340), (500, 280), (420, 280)], [(300, 264), (292, 284), (300, 308), (324, 322), (372, 328), (430, 335)]),
          ([(336, 324), (332, 350), (346, 382), (380, 420), (430, 460), (474, 486), (500, 440), (500, 330), (430, 330)], [(336, 325), (332, 350), (346, 382), (380, 420), (430, 460), (472, 485)])]
    kt = tkan(a[215:345, 545:675, :3].mean(2), H_, W_, 30)[..., None]
    p = np.zeros_like(a)
    for (P, K), col in list(zip(M3, ((232, 180, 150), (226, 172, 142), (220, 164, 134))))[::-1]:
        m = pol(P, .6)
        sv = np.clip((yy - min(y for _, y in P)) / 46, 0, 1)[..., None]
        cv = np.array(col, np.float32) * (1.05 - .10 * sv) + kt * .9
        n = lin(K, 8.0, .0)[..., None]
        e = np.maximum(m, n[..., 0])[..., None]
        cv = cv * (1 - n) + TUR * n
        p[..., :3] = p[..., :3] * (1 - e) + cv * e
        p[..., 3:] = np.maximum(p[..., 3:], e * 255)
    ka = c[..., 3:] / 255
    c[..., :3] = c[..., :3] * ka + p[..., :3] * (1 - ka)
    c[..., 3:] = 255 * (ka + p[..., 3:] / 255 * (1 - ka))
    do('r_pust', c.clip(0, 255).round().astype(np.uint8))


def glaza(z):
    """контур глаза ездил вместе со зрачком (зрачок в рисунке касается контура): контур — в неподвижный слой, в слое зрачка только зрачок"""
    G = json.load(open(os.path.join(V5, 'zrachki5.json')))
    for n in ('z_056', 'z_nau', 'z_okno'):
        a, b, r = (ot(q, z) for q in (n, n + '_bz', 'zr_' + n))
        yy, xx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]].astype(np.float32)
        for cx, cy, ax, ay, ug in G[n]:
            co, si = np.cos(ug), np.sin(ug)
            u, v = (xx - cx) * co + (yy - cy) * si, -(xx - cx) * si + (yy - cy) * co
            ell = 1 - np.sqrt((u / ax) ** 2 + (v / ay) ** 2)
            vn = ell > -.06
            m = ((r[..., 3] > 110) & vn).astype(np.uint8)
            if not m.any():
                continue
            d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
            k = max(3, int(d.max() * .55)) | 1
            o = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
            nl, lab, st, _ = cv2.connectedComponentsWithStats(o)
            if nl < 2:
                continue
            o = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
            duga = (m > 0) & (cv2.dilate(o, np.ones((9, 9), np.uint8)) == 0)
            if duga.sum() < .03 * m.sum():
                continue
            t = 1.6 * np.percentile(d[duga], 88)  # толщина контура
            Lm = cv2.GaussianBlur(a[..., :3].astype(np.float32).max(2), (0, 0), .7)
            # середина контура по лучам из центра глаза; где зрачок его касается — по соседним лучам
            F = np.radians(np.arange(360))
            re = 1 / np.sqrt((np.cos(F) / ax) ** 2 + (np.sin(F) / ay) ** 2)
            mid = np.full(360, np.nan)
            for i, f in enumerate(F):
                q = np.arange(re[i] * .74, re[i] + 2.4 * t, .5)
                tm = Lm[np.clip((cy + q * np.sin(f)).round().astype(int), 0, a.shape[0] - 1), np.clip((cx + q * np.cos(f)).round().astype(int), 0, a.shape[1] - 1)] < 78
                ed = np.flatnonzero(np.diff(np.r_[0, tm.astype(int), 0]))
                L_ = [(q[min(e0, len(q) - 1)], q[min(e1 - 1, len(q) - 1)]) for e0, e1 in zip(ed[::2], ed[1::2]) if e0 > 0 and .35 * t < (e1 - e0) * .5 < 1.7 * t]
                L_ = [(w0 + w1) / 2 for w0, w1 in L_ if abs((w0 + w1) / 2 - re[i]) < 1.2 * t]
                if L_:
                    mid[i] = min(L_, key=lambda w: abs(w - re[i])) / re[i]
            ok = np.isfinite(mid)
            sm = np.array([np.nanmedian(np.r_[np.take(mid, range(i - 7, i + 8), mode='wrap'), 1.0 if not ok[i] else np.nan]) for i in range(360)])
            ok &= np.abs(mid - sm) < .03
            I = np.flatnonzero(ok)
            mi = np.interp(np.arange(-360, 720), np.r_[I - 360, I, I + 360], np.tile(mid[I], 3))
            mi = np.convolve(mi, np.ones(9) / 9, 'same')[360:720]
            fi = np.degrees(np.arctan2(yy - cy, xx - cx)) % 360
            f0 = fi.astype(int) % 360
            fr = fi - np.floor(fi)
            R_e = 1 / np.sqrt((np.cos(np.radians(fi)) / ax) ** 2 + (np.sin(np.radians(fi)) / ay) ** 2)
            rm = (mi[f0] * (1 - fr) + mi[(f0 + 1) % 360] * fr) * R_e
            rr = np.hypot(xx - cx, yy - cy)
            # неподвижный слой: под зрачком — прежняя заливка, снаружи контура — рисунок, контур замкнут
            zd = cv2.GaussianBlur(cv2.dilate(o, np.ones((13, 13), np.uint8)).astype(np.float32), (0, 0), 1.4) * np.clip(rm + t * .3 - rr, 0, 1)
            q = np.where(vn[..., None], a[..., :3] * (1 - zd[..., None]) + b[..., :3] * zd[..., None], b[..., :3].astype(np.float32))
            net = cv2.GaussianBlur(cv2.dilate(o, np.ones((25, 25), np.uint8)).astype(np.float32), (0, 0), 3)
            pol = np.clip(t * .5 - np.abs(rr - rm) + .5, 0, 1) * np.clip(net * 1.5, 0, 1) * vn
            q = q * (1 - pol[..., None]) + np.array([12, 10, 9], np.float32) * pol[..., None]
            b[..., :3] = q.clip(0, 255).round().astype(np.uint8)
            # слой зрачка: ровный овал по свободному краю, прежний рисунок внутри, блик как был
            bl = ((r[..., :3].min(2) > 150) & (o > 0)).astype(np.uint8)
            bl = cv2.morphologyEx(bl, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            ch = max(cv2.findContours(o & (1 - cv2.dilate(bl, np.ones((3, 3), np.uint8))), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
            dal = cv2.distanceTransform((1 - bl).astype(np.uint8), cv2.DIST_L2, 5)
            sv = np.array([p_ for p_ in ch if rr[p_[1], p_[0]] < rm[p_[1], p_[0]] - t * .5 - 9 and dal[p_[1], p_[0]] > 7], np.float32)
            (ex, ey), (ew, eh), eg = cv2.fitEllipseDirect(sv)
            S = 4
            E_ = np.zeros((b.shape[0], b.shape[1]), np.float32)
            x0, y0, w_ = int(ex - max(ew, eh)), int(ey - max(ew, eh)), int(2 * max(ew, eh))
            e = np.zeros((w_ * S, w_ * S), np.uint8)
            cv2.ellipse(e, (((ex - x0) * S, (ey - y0) * S), (ew * S, eh * S), eg), 255, -1, cv2.LINE_AA)
            E_[y0 : y0 + w_, x0 : x0 + w_] = cv2.GaussianBlur(cv2.resize(e, (w_, w_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), .6)
            vnu = cv2.GaussianBlur(cv2.erode(o, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2)[..., None]
            c = np.minimum(r[..., :3], 30) * vnu + np.array([9, 8, 8], np.float32) * (1 - vnu)  # крапинки внутри зрачка — вон
            bm = np.clip(cv2.GaussianBlur(cv2.dilate(bl, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8) * 1.2, 0, 1)
            c = c * (1 - bm[..., None]) + np.array([255, 255, 255], np.float32) * bm[..., None]
            nov = np.maximum(E_, bm) * 255
            r[..., :3] = np.where(vn[..., None] | (nov[..., None] > 0), c, r[..., :3]).clip(0, 255).round().astype(np.uint8)
            r[..., 3] = np.where(vn, nov, np.maximum(r[..., 3], nov)).round().astype(np.uint8)
            print(n, (cx, cy), 'дуга', int(duga.sum()), 'толщина', round(float(t), 1), 'лучей', len(I), 'овал', [round(float(v_), 1) for v_ in (ex, ey, ew, eh, eg)], 'точек', len(sv))
        do(n + '_bz', b)
        do('zr_' + n, r)


def bliki(z):
    """кот с кнопкой «сдать»: на правом глазу было два блика, один огромный; теперь у обоих глаз по одному одинаковому"""
    r = ot('zr_k_zaval', z)
    yy, xx = np.mgrid[0 : r.shape[0], 0 : r.shape[1]].astype(np.float32)
    bel = (r[..., :3].min(2) > 150) & (r[..., 3] > 40)
    r[..., 3][(yy < 380) & (xx > 900)] = 0  # обрывок блика с верхнего контура
    for x0, x1 in ((520, 700), (820, 1000)):
        zona = (xx > x0) & (xx < x1) & (yy > 400) & (yy < 640)
        ch = (zona & ~bel & (r[..., 3] > 110) & (r[..., :3].max(2) < 90)).astype(np.uint8)
        ch = cv2.morphologyEx(ch, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        c = max(cv2.findContours(ch, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
        dal = cv2.distanceTransform((~cv2.dilate(bel.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).astype(np.uint8), cv2.DIST_L2, 5)
        sv = np.array([p for p in c if dal[p[1], p[0]] > 6], np.float32)
        (ex, ey), (ew, eh), eg = cv2.fitEllipseDirect(sv)
        a = np.radians(eg)
        u, v = (xx - ex) * np.cos(a) + (yy - ey) * np.sin(a), -(xx - ex) * np.sin(a) + (yy - ey) * np.cos(a)
        el = np.clip((1 - np.sqrt((u / (ew / 2)) ** 2 + (v / (eh / 2)) ** 2)) * min(ew, eh) / 2 + .5, 0, 1)
        bx, by = ex + ew * .30, ey - eh * .27
        b = np.clip(ew * .165 - np.hypot(xx - bx, (yy - by) * .94) + .5, 0, 1)
        r[..., :3] = np.where(zona[..., None], (np.minimum(r[..., :3], 30) * (1 - b[..., None]) + 255 * b[..., None]), r[..., :3]).round().astype(np.uint8)
        r[..., 3] = np.where(zona, 255 * np.maximum(el, b), r[..., 3]).round().astype(np.uint8)
        print('зрачок', [round(float(q), 1) for q in (ex, ey, ew, eh, eg)])
    do('zr_k_zaval', r)


def akva(z):
    """аквариум был обрезан справа: нет контура стекла и края горлышка; недостающее — та же левая половина, развёрнутая; рыжий мазок снизу убран"""
    a = ot('akva', z).astype(np.float32)
    H_, W0 = a.shape[:2]
    W_, C = 920, 452.5  # ось симметрии сосуда
    b = np.zeros((H_, W_, 4), np.float32)
    b[..., :3] = 255
    al = a[..., 3:] / 255
    b[:, :W0, :3] = a[..., :3] * al + 255 * (1 - al)
    b[:, :W0, 3:] = a[..., 3:]
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    zer = cv2.remap(b, 2 * C - xx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255, 0))
    S = 4

    def pol(P, sg):
        m = np.zeros((H_ * S, W_ * S), np.uint8)
        cv2.fillPoly(m, [(np.array(P, np.float32) * S).round().astype(np.int32)], 255)
        m = cv2.resize(m, (W_, H_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), sg) if sg else m

    # где брать развёрнутое: горлышко правее 660 и стекло у правого края
    k = np.maximum(pol([(C, -40), (960, -40), (960, 118), (C, 118)], 1.0), pol([(700, 100), (960, 100), (960, 700), (742, 712), (770, 640), (806, 560), (822, 460), (812, 350), (780, 250), (736, 170), (690, 120)], 5))[..., None]
    b = b * (1 - k) + zer * k
    # снаружи контура — ничего
    L_ = [(214, 118), (172, 98), (163, 74), (176, 50), (214, 30), (300, 16), (C, 11)]
    n = [(203, 112), (150, 152), (97, 214), (52, 290), (26, 368), (18, 436), (25, 520), (52, 594), (98, 648), (151, 698), (205, 740), (290, 762), (C, 772)]
    R = lambda P: [(2 * C - x, y) for x, y in P]

    def gl(P):
        P = np.array(P, np.float32)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        t = np.linspace(0, d[-1], 160)
        x, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])
        g = np.hanning(17) / np.hanning(17).sum()
        x[8:-8], y[8:-8] = np.convolve(x, g, 'valid'), np.convolve(y, g, 'valid')
        return list(zip(x, y))

    vn = np.maximum(pol(gl(n) + R(gl(n))[::-1], .8), pol(gl(L_) + R(gl(L_))[::-1], .8))
    b[..., 3] = 255 * vn
    # соринка у левого блика
    m = pol([(126, 455), (164, 455), (164, 494), (126, 494)], 4)[..., None]
    b[..., :3] = b[..., :3] * (1 - m) + np.roll(b[..., :3], (-46, -8), (0, 1)) * m
    do('akva', b.clip(0, 255).round().astype(np.uint8))


def lapka(z):
    """ноутбук везде один — с лапкой: у кота в наушниках на крышке было яблоко"""
    k = ot('z_kof', z)[..., :3].astype(np.float32)
    x0, y0, w, h = 560, 1320, 270, 270
    q = k[y0 : y0 + h, x0 : x0 + w]
    v = q.mean(2)
    fon = np.median(v)
    m = (v < fon - 34).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 260]).astype(np.uint8)
    yy, xx = np.nonzero(m)
    bx = (xx.min() - 6, yy.min() - 6, xx.max() + 7, yy.max() + 7)
    M = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.1)[bx[1] : bx[3], bx[0] : bx[2]]
    P = q[bx[1] : bx[3], bx[0] : bx[2]]
    sc = 156 / (bx[2] - bx[0])
    M, P = (cv2.resize(t, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) for t in (M, P))
    print('лапка', M.shape, 'масштаб', round(sc, 2))
    for nm in ('z_nau', 'z_nau_bz', 'zv_z_nau'):
        if not os.path.exists(os.path.join(S5, nm + '.png')):
            continue
        tek = np.asarray(Image.open(os.path.join(S5, nm + '.png')).convert('RGBA')).copy()
        ot(nm, z)
        a = tek[..., :3].astype(np.float32)
        X0, Y0, X1, Y1 = 1240, 1400, 1520, 1690
        c = a[Y0:Y1, X0:X1].copy()
        d = np.zeros(c.shape[:2], np.uint8)
        cv2.ellipse(d, (138, 143), (84, 98), 0, 0, 360, 255, -1)
        niz = cv2.inpaint(cv2.GaussianBlur(c, (0, 0), 6).clip(0, 255).astype(np.uint8), cv2.dilate(d, np.ones((25, 25), np.uint8)), 9, cv2.INPAINT_TELEA).astype(np.float32)
        niz = cv2.GaussianBlur(niz, (0, 0), 9)
        src = a[Y0:Y1, X0 + 215 : X1 + 215]
        zer = src - cv2.GaussianBlur(src, (0, 0), 6)
        e = cv2.GaussianBlur(d.astype(np.float32) / 255, (0, 0), 4)[..., None]
        c = c * (1 - e) + (niz + zer) * e
        y, x = 143 - M.shape[0] // 2 + 6, 138 - M.shape[1] // 2
        t = c[y : y + M.shape[0], x : x + M.shape[1]]
        c[y : y + M.shape[0], x : x + M.shape[1]] = t * (1 - M[..., None]) + P * M[..., None]
        tek[Y0:Y1, X0:X1, :3] = c.clip(0, 255).round().astype(np.uint8)
        do(nm, tek)


def planshet(z):
    """учёная: угол планшета был срезан краем листа — контур дорисован"""
    a = ot('uf_n', z)
    h, w = a.shape[:2]
    b = np.zeros((h, w + 16, 4), np.uint8)
    b[:, :w] = a
    S = 8
    m = np.zeros((90 * S, 60 * S), np.uint8)
    P = np.array([(864, 736), (872, 736), (878.5, 738), (883, 742.5), (884, 749), (882.5, 757), (879.5, 767), (875.5, 780), (871, 792)], np.float32)
    t = np.linspace(0, len(P) - 1, 400)
    for x, y in zip(np.interp(t, range(len(P)), P[:, 0]), np.interp(t, range(len(P)), P[:, 1])):
        cv2.circle(m, (int((x - 836) * S), int((y - 710) * S)), int(3.9 * S), 255, -1)
    m = cv2.GaussianBlur(cv2.resize(m, (60, 90), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), .5)[..., None]
    q = b[710:800, 836:896].astype(np.float32)
    k = q[..., 3:] / 255
    al = m + k * (1 - m)
    q[..., :3] = (np.array([31, 23, 20], np.float32) * m + q[..., :3] * k * (1 - m)) / np.maximum(al, 1e-3)
    q[..., 3:] = al * 255
    b[710:800, 836:896] = q.clip(0, 255).round().astype(np.uint8)
    do('uf_n', b)


def uchenaya(z):
    """учёная: зрачки вынуты в отдельные слои (zru_l, zru_r), под ними — чистый белок; раньше новый зрачок рисовался рядом со старым"""
    a = np.asarray(Image.open(os.path.join(S5, 'uf_n.png')).convert('RGBA')).copy()
    ot('uf_n', z)
    f = a[..., :3].astype(np.float32)
    H_, W_ = a.shape[:2]
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    rng = np.random.default_rng(3)
    for nm, (cx, cy, rx, ry, ug), (bx, by, bw, bh), (w0, w1), (k0, k1) in (
        ('zru_l', (522.2, 430.2, 26.4, 39.0, -6.5), (493.7, 429.9, 54.2, 52.6), (458, 488), (552, 560)),
        ('zru_r', (686.5, 384.4, 22.2, 37.4, -1.0), (670.2, 384.0, 39.2, 47.4), (640, 660), (712, 717)),
    ):
        t = np.radians(ug)
        el = lambda k: 1 - np.sqrt((((xx - cx) * np.cos(t) + (yy - cy) * np.sin(t)) / (rx * k)) ** 2 + ((-(xx - cx) * np.sin(t) + (yy - cy) * np.cos(t)) / (ry * k)) ** 2)
        m = np.clip(el(1.0) * rx + .5, 0, 1)
        x0, y0, x1, y1 = int(cx - rx - 8), int(cy - ry - 8), int(cx + rx + 9), int(cy + ry + 9)
        q = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
        q[..., :3] = f[y0:y1, x0:x1]
        kr = np.clip(el(.93) * rx + .5, 0, 1)[y0:y1, x0:x1, None]
        q[..., :3] = q[..., :3] * kr + np.array([30, 26, 26], np.float32) * (1 - kr)
        q[..., 3] = 255 * m[y0:y1, x0:x1]
        do(nm, q.clip(0, 255).round().astype(np.uint8))
        # под зрачком: белок по строкам рядом, снаружи белка — кожа
        d = cv2.GaussianBlur(np.clip(el(1.09) * rx + .8, 0, 1), (0, 0), .8)
        be = np.array([np.median(f[y, w0:w1], 0) for y in range(y0, y1)])
        be = np.maximum(cv2.GaussianBlur(be[:, None].astype(np.float32), (1, 0), sigmaX=1, sigmaY=5)[:, 0], 226)
        ko = np.array([np.median(f[y, k0:k1], 0) for y in range(y0, y1)])
        ko = cv2.GaussianBlur(ko[:, None].astype(np.float32), (1, 0), sigmaX=1, sigmaY=9)[:, 0]
        sk = np.clip((1 - np.sqrt(((xx - bx) / bw) ** 2 + ((yy - by) / bh) ** 2)) * bw + .5, 0, 1)[y0:y1, x0:x1, None]
        gr = np.clip(1 - np.abs((1 - np.sqrt(((xx - bx) / bw) ** 2 + ((yy - by) / bh) ** 2)) * bw) / 1.6, 0, 1)[y0:y1, x0:x1, None]
        n = be[:, None] * sk + ko[:, None] * (1 - sk) + rng.normal(0, 1.2, (y1 - y0, x1 - x0, 1))
        n = n * (1 - gr * .55) + np.array([214, 160, 134], np.float32) * gr * .55
        # верхнее веко проходит у края зрачка — его не трогаем
        tm = (f[y0:y1, x0:x1].max(2) < 96) & (el(1.0)[y0:y1, x0:x1] < -.012)
        tm = cv2.morphologyEx(tm.astype(np.uint8), cv2.MORPH_OPEN, np.ones((4, 4), np.uint8))
        e = (d[y0:y1, x0:x1] * (1 - cv2.GaussianBlur(tm.astype(np.float32), (0, 0), .8)))[..., None]
        f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - e) + n * e
    a[..., :3] = f.clip(0, 255).round().astype(np.uint8)
    do('uf_n', a)


def lapa_dlin(z):
    """длинная лапа: предплечье продолжено своим же куском от чистого края до чистого края — без шва на 4:43"""
    a = np.asarray(Image.open(os.path.join(V5, '..', '..', 'L06_proba', 'v3', 'sloi', 'lapa_kota.png')).convert('RGBA')).astype(np.float32)
    w = a.shape[1]
    ys = np.arange(380, 1150)
    al = a[..., 3] > 128
    kr = lambda y: np.where(al[y])[0][[0, -1]] if al[y].any() else (0, 0)
    E = np.array([kr(y) for y in range(1160)], np.float32)
    K = []
    for j, sg in ((0, 1), (1, -1)):
        v = np.ones(len(ys))
        for _ in range(40):
            c = np.polyfit(ys, E[ys, j], 2, w=v)
            v = np.where((E[ys, j] - np.polyval(c, ys)) * sg > 0, 1, 0.12)
        K.append(c)
    L, R = (lambda y: np.polyval(K[0], y)), (lambda y: np.polyval(K[1], y))
    A, B, N = 545, 1095, 3
    H = B + (B - A) * N
    q = np.zeros((H, w, 4), np.float32)
    q[:B] = a[:B]
    lt, rt = L(B), R(B)
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:] / 255
    for n in range(N):
        y = np.arange(B + n * (B - A), B + (n + 1) * (B - A))
        sy = (y - y[0] + A).astype(np.float32)
        mx = L(sy)[:, None] + (np.arange(w)[None] - lt) / (rt - lt) * (R(sy) - L(sy))[:, None]
        t = cv2.remap(pm, mx.astype(np.float32), np.repeat(sy[:, None], w, 1).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
        k = np.maximum(t[..., 3:], 1) / 255
        q[y] = np.concatenate([(t[..., :3] / k).clip(0, 255), t[..., 3:]], 2)
    # стык: мех переходит плавно на 44 строках, край фигуры не двоится
    for n in range(N):
        y0 = B + n * (B - A)
        d = np.arange(44)
        old = a[B + d]
        e = (1 - d / 44)[:, None, None] * (old[..., 3:] > 250)
        q[y0 + d, :, :3] = q[y0 + d, :, :3] * (1 - e) + old[..., :3] * e
    q[..., 3][q[..., 3] < 24] = 0
    do('lapa_dl', q.clip(0, 255).round().astype(np.uint8))


def nau_fon(z):
    """кот в наушниках: жёлтые остатки старого свечения вокруг спины — в белый, край ноутбука под глазом — как на рисунке.
    Работает по готовым слоям (после glaza и lapka), повторный прогон ничего не меняет"""
    c = np.asarray(Image.open(os.path.join(S5, 'z_nau.png')).convert('RGBA')).copy()
    for n in ('z_nau', 'z_nau_bz', 'zv_z_nau'):
        a = np.asarray(Image.open(os.path.join(S5, n + '.png')).convert('RGBA')).copy()
        f = a[..., :3].astype(np.float32)
        lt = ((f[..., 0] > 196) & (f[..., 1] > 190) & (f[..., 2] > 150)).astype(np.uint8)
        k, lb, st, _ = cv2.connectedComponentsWithStats(lt, connectivity=4)
        fon = np.isin(lb, [i for i in range(1, k) if st[i, 0] <= 2 or st[i, 1] <= 2 or (st[i, 0] > 1300 and st[i, 0] + st[i, 2] < 1800 and st[i, 1] + st[i, 3] < 700)])
        fon &= lt > 0
        yl = np.clip((np.minimum(f[..., 0], f[..., 1]) - f[..., 2] - 1.5) / 4, 0, 1) * fon
        yl = np.maximum(yl, cv2.GaussianBlur(yl.astype(np.float32), (0, 0), 1.6) * fon)[..., None]
        f = f * (1 - yl) + np.maximum(f.max(2, keepdims=True), 253) * yl
        a[..., :3] = f.clip(0, 255).round().astype(np.uint8)
        if n == 'z_nau_bz':
            a[1265:1290, 1372:1484] = c[1265:1290, 1372:1484]
        do(n, a)


def stol57(z):
    """кот и человек за столом: белая кайма вокруг листа и тетради — в цвет стола (мех, бумага и тушь не тронуты)"""
    D = np.array([250, 214, 160], np.float32) / 253
    P = [(858, 1533), (2309, 1533), (2821, 1534)]

    def maska(f):
        mx, mn = f.max(2), f.min(2)
        bar = cv2.dilate((f.mean(2) < 150).astype(np.uint8), np.ones((3, 3), np.uint8))
        n = ((mn > 150) & (mx - mn < 30) & (bar == 0)).astype(np.uint8)
        n[:1351] = 0
        k, lb, st, _ = cv2.connectedComponentsWithStats(n, connectivity=4)
        bum = {int(lb[y, x]) for x, y in P}
        b = np.isin(lb, [i for i in range(1, k) if i not in bum and st[i, 4] > 60 and st[i, 1] < 1420]).astype(np.uint8)
        list_ = cv2.dilate(np.isin(lb, list(bum)).astype(np.uint8), np.ones((3, 3), np.uint8))
        b = cv2.dilate(b, np.ones((7, 7), np.uint8)) & (mx - mn < 44) & (list_ == 0)
        b[:1350] = 0
        return cv2.GaussianBlur(b.astype(np.float32), (0, 0), .7)[..., None]

    x0, y0 = 2100, 1000
    fon = ot('p57_fon', z)[..., :3].astype(np.float32)
    for n in ('z_057', 'z_057_bz', 'zv_z_057'):
        a = ot(n, z)
        f = a[..., :3].astype(np.float32)
        if n == 'z_057':
            c = f.copy()
            c[y0 : y0 + fon.shape[0], x0 : x0 + fon.shape[1]] = fon
            m = maska(c)[y0 : y0 + fon.shape[0], x0 : x0 + fon.shape[1]]
            do('p57_fon', np.dstack([(fon * (1 - m) + fon * D * m).clip(0, 255), np.full(fon.shape[:2], 255.)]).round().astype(np.uint8))
        m = maska(f)
        a[..., :3] = (f * (1 - m) + f * D * m).clip(0, 255).round().astype(np.uint8)
        do(n, a)


def krivaya(P, n=14):
    """гладкая линия через точки"""
    P = np.array(P, np.float32)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1 : i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    r.append(P[-1])
    return np.array(r, np.float32)


def puchok(a, k1, t, k2, b, n=10):
    """пучок шерсти: от основания a к кончику t и назад к b, бока — дуги"""
    q = np.linspace(0, 1, n)[:, None]
    A, K1, T_, K2, B = (np.array(v, np.float32) for v in (a, k1, t, k2, b))
    return np.vstack([(1 - q) ** 2 * A + 2 * q * (1 - q) * K1 + q * q * T_, ((1 - q) ** 2 * T_ + 2 * q * (1 - q) * K2 + q * q * B)[1:]])


def kolpak(z):
    """кот у колпака: чистая мордочка, целый контур щеки и вихров, лапа без шва, низ руки — мехом"""
    from koty5 import meh

    q = ot('k_kolpak', z)
    h, w = q.shape[:2]
    S = 4

    def pol(P, sg=.6):
        m = np.zeros((h * S, w * S), np.uint8)
        cv2.fillPoly(m, [(np.array(P, np.float32) * S).round().astype(np.int32)], 255)
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), sg) if sg else m

    def lin(P, sh):
        m = np.zeros((h * S, w * S), np.uint8)
        cv2.polylines(m, [(np.array(P, np.float32) * S).round().astype(np.int32)], False, 255, round(sh * S), cv2.LINE_AA)
        return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

    def el(x, y, rx, ry, a=0, sg=.8):
        t = np.linspace(0, 2 * np.pi, 60)
        a = np.radians(a)
        return pol(np.stack([x + rx * np.cos(t) * np.cos(a) - ry * np.sin(t) * np.sin(a), y + rx * np.cos(t) * np.sin(a) + ry * np.sin(t) * np.cos(a)], 1), sg)

    # вихры и щека справа
    vih = np.vstack([
        [(1512, 412)], puchok((1524, 414), (1556, 412), (1574, 384), (1570, 424), (1536, 438)),
        puchok((1556, 450), (1586, 450), (1602, 424), (1600, 462), (1566, 474)),
        puchok((1578, 484), (1606, 490), (1630, 474), (1622, 512), (1586, 520)),
        puchok((1594, 534), (1616, 542), (1636, 532), (1628, 562), (1602, 566)),
        krivaya([(1602, 566), (1616, 600), (1613, 650), (1601, 700), (1586, 748), (1569, 792), (1552, 828)])])
    # лапа и рука снизу
    lap = krivaya([(1552, 828), (1566, 806), (1590, 791), (1617, 782), (1643, 782), (1666, 791), (1685, 808), (1698, 833), (1704, 864), (1702, 902), (1691, 941), (1672, 976), (1645, 1010), (1610, 1042), (1576, 1068), (1540, 1090), (1504, 1108), (1468, 1124), (1436, 1138)])
    ruka_ = np.vstack([
        puchok((1436, 1138), (1412, 1150), (1390, 1172), (1398, 1156), (1410, 1149)),
        puchok((1376, 1163), (1356, 1172), (1330, 1195), (1340, 1178), (1352, 1172)),
        puchok((1318, 1187), (1294, 1198), (1264, 1220), (1276, 1204), (1288, 1199)),
        puchok((1262, 1209), (1246, 1217), (1226, 1234), (1230, 1222), (1238, 1218)), [(1216, 1226)]])
    kon = np.vstack([vih, lap[1:], ruka_])
    telo = pol(np.vstack([kon, [(1190, 1180), (1190, 700), (1440, 440), (1500, 408)]]), .5)
    zona = np.zeros((h, w), np.float32)  # здесь край рисуется заново
    zona[pol([(1516, 413), (1524, 396), (1531, 372), (1540, 336), (w, 336), (w, 1300), (1206, 1300), (1206, 1229), (1440, 1100), (1500, 1000), (1540, 600)], 0) > .5] = 1
    a_ = q[..., 3].astype(np.float32) / 255
    q[..., 3] = (np.where(zona > 0, telo, a_) * 255).round().astype(np.uint8)
    # подушечки: вырезаем как есть, цвет — как у остальных лап
    P_ = [el(1585, 869, 18, 25, 14), el(1642, 853, 18.5, 24.5, 12), el(1675, 892, 15.5, 23, 12), el(1610, 943, 41, 45, 20)]
    pd = np.clip(np.maximum.reduce(P_), 0, 1)
    f0 = q[..., :3].astype(np.float32).copy()
    zad = f0[1660:1790, 200:420]
    zc = zad[(zad[..., 0] - zad[..., 2] > 50) & (zad.mean(2) > 120)]
    tek = f0[(pd > .9) & (f0[..., 0] - f0[..., 2] > 30)]
    cel, cur = np.median(zc, 0), np.median(tek, 0)
    print('подушечки', cur.round(), '→', cel.round())
    # мех: мордочка, вся лапа и полоса шва, вихры
    nos = f0[740:812, 1380:1466]
    nm = ((nos[..., 0] - nos[..., 2]) > 112).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(nm)
    nm = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    nm = cv2.dilate(nm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    no = np.zeros((h, w), np.float32)
    no[740:812, 1380:1466] = nm
    no = cv2.GaussianBlur(no, (0, 0), 1)
    glaz = el(1492, 645, 81, 101, -6, 1)
    mor = pol([(1336, 832), (1344, 786), (1376, 750), (1420, 738), (1470, 730), (1530, 716), (1566, 700), (1590, 740), (1552, 828), (1526, 858), (1502, 884), (1478, 907), (1440, 922), (1396, 918), (1352, 892)], 5)
    mor = mor * (1 - no) * (1 - glaz)
    kist_ = pol([(1552, 828), (1590, 770), (w - 1, 770), (w - 1, 1060), (1560, 1110), (1440, 1150), (1446, 1060), (1440, 962), (1470, 920), (1500, 886), (1528, 858)], 3) * (1 - pd)
    schek = pol([(1596, 540), (1660, 520), (1660, 700), (1552, 828), (1530, 780), (1540, 730), (1560, 660), (1580, 596)], 2) * (1 - glaz)
    vh = pol([(1536, 430), (1580, 360), (1680, 360), (1680, 600), (1604, 600), (1590, 556), (1572, 520), (1548, 478)], 4)
    niz = pol(np.vstack([ruka_, [(1216, 1210), (1300, 1170), (1380, 1130), (1440, 1106)]]), 3)
    M = np.clip(np.maximum.reduce([mor, kist_, schek, vh, niz]), 0, 1)
    q = meh(q, M * (telo > .02), (50, 960, 200, 1110))
    q[..., 3] = (np.where(zona > 0, telo, a_) * 255).round().astype(np.uint8)
    f = q[..., :3].astype(np.float32)
    # лёгкая тень на лапе у нижнего края и под щекой
    t = 1 - .17 * cv2.GaussianBlur(pol(np.vstack([lap[90:], [(1430, 1100), (1560, 1020), (1640, 940)]]), 0), (0, 0), 14)
    t *= 1 - .20 * cv2.GaussianBlur(pol([(1440, 936), (1480, 916), (1510, 890), (1552, 836), (1566, 850), (1530, 906), (1490, 950), (1440, 966)], 0), (0, 0), 9)
    f = f * (1 - kist_[..., None]) + f * t[..., None] * kist_[..., None]
    zr = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.5)
    roz = cel * (1 + .02 * zr / zr.std())[..., None] * (1 - .09 * cv2.GaussianBlur(np.roll(1 - pd, (-9, -7), (0, 1)), (0, 0), 7))[..., None]
    f = f * (1 - pd[..., None]) + roz * pd[..., None]
    # тушь
    i_ = np.maximum.reduce([lin(vih, 6.4), lin(lap, 7), lin(ruka_, 5.6)])
    ell = [(1585, 869, 18, 25, 14), (1642, 853, 18.5, 24.5, 12), (1675, 892, 15.5, 23, 12), (1610, 943, 41, 45, 20)]
    for x, y, rx, ry, a in ell:
        tt = np.linspace(0, 2 * np.pi, 60)
        a = np.radians(a)
        i_ = np.maximum(i_, lin(np.stack([x + rx * np.cos(tt) * np.cos(a) - ry * np.sin(tt) * np.sin(a), y + rx * np.cos(tt) * np.sin(a) + ry * np.sin(tt) * np.cos(a)], 1), 4.2))
    L_ = [([(1604, 797), (1618, 812), (1615, 834)], 5.6), ([(1660, 794), (1675, 812), (1677, 832)], 5.6),
          ([(1500, 1030), (1512, 1046), (1518, 1062)], 4.4), ([(1476, 1060), (1490, 1074), (1496, 1090)], 4.4), ([(1540, 990), (1550, 1008), (1554, 1024)], 4.4),
          ([(1439, 803), (1444, 818), (1446, 832)], 6.4), ([(1446, 830), (1428, 834), (1414, 868)], 7), ([(1446, 830), (1466, 829), (1481, 847)], 7),
          ([(1594, 590), (1606, 604), (1610, 622)], 4.4)]
    i_ = np.maximum(i_, pryadi((h, w), L_))
    i_ = np.maximum(i_, np.maximum(lin(krivaya([(1439, 803), (1445, 818), (1446, 830)]), 5), lin(krivaya([(1414, 868), (1426, 844), (1446, 831), (1466, 832), (1481, 846)]), 5)))
    i_ = np.maximum(i_, lin(krivaya([(1552, 828), (1532, 850), (1508, 872), (1486, 895), (1462, 916)]), 5))[..., None]
    f = f * (1 - i_) + TU * i_
    q[..., :3] = f.clip(0, 255).round().astype(np.uint8)
    q[..., 3] = np.maximum(q[..., 3], (np.maximum.reduce([lin(vih, 6.4), lin(lap, 7), lin(ruka_, 5.6)]) * 255).round().astype(np.uint8))
    # белые крошки у грудки
    b = q[1190:1290, 1170:1250]
    g_ = b[..., :3].astype(np.float32).mean(2) > 130
    b[cv2.dilate(g_.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, 3] = 0
    b[33:42, 30:48, 3] = 0
    n, lb, st, _ = cv2.connectedComponentsWithStats((q[..., 3] > 40).astype(np.uint8), connectivity=4)
    q[np.isin(lb, [k for k in range(1, n) if st[k, 4] < 900]), 3] = 0
    do('k_kolpak', q)


def karand_zel(z):
    """карандаш, которым ставят зелёные галочки, — зелёный: корпус и грифель, дерево и резинка прежние"""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'L06_proba', 'v3', 'sloi', 'karand.png')
    q = np.asarray(Image.open(p).convert('RGBA')).copy()
    f = q[..., :3].astype(np.float32)
    h_ = cv2.cvtColor(q[..., :3], cv2.COLOR_RGB2HSV)
    yy = np.arange(q.shape[0])[:, None]
    m = ((h_[..., 1] > 130) & (h_[..., 0] > 10) & (h_[..., 0] < 32) & (h_[..., 2] > 110) & (yy > 225) & (yy < 1205)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), .8)[..., None]
    v = f.max(2, keepdims=True) / 255
    sv = np.clip((f[..., 1:2] - 150) / 70, 0, 1)
    zel = (np.array([42, 140, 72], np.float32) * (1 - sv) + np.array([112, 206, 112], np.float32) * sv) * (.35 + .65 * v)
    f = f * (1 - m) + zel * m
    g = ((yy > 1332) & (f.mean(2) < 90)).astype(np.float32)
    g = cv2.erode(g, np.ones((11, 11), np.uint8))
    g = cv2.GaussianBlur(g, (0, 0), 1.2)[..., None]
    f = f * (1 - g) + np.array([44, 150, 72], np.float32) * g
    q[..., :3] = f.clip(0, 255).round().astype(np.uint8)
    do('karand_z', q)


def boks_kray(z):
    """бьющая лапа: просветы у нижнего края — тушью, низ перчатки — целым контуром"""
    q = np.asarray(Image.open(os.path.join(S5, 'boks_ruka2.png')).convert('RGBA')).copy()
    h, w = q.shape[:2]
    a = (q[..., 3] > 110).astype(np.uint8)
    c = zalit(cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))))
    n = ((c > 0) & (q[..., 3] < 200) & (np.arange(w)[None] > 120) & (np.arange(w)[None] < 640)).astype(np.float32)
    n = cv2.GaussianBlur(cv2.dilate(n, np.ones((3, 3), np.uint8)), (0, 0), .8)
    n *= c * (np.arange(w)[None] < 640)
    f = q[..., :3].astype(np.float32)
    f = f * (1 - n[..., None]) + TU * n[..., None]
    # светлые крошки у края
    l = f.mean(2)
    kr = ((l > 150) & (f.max(2) - f.min(2) < 45) & (np.arange(w)[None] < 640)).astype(np.uint8)
    kr = cv2.GaussianBlur(cv2.dilate(kr, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .8)[..., None]
    f = f * (1 - kr) + TU * kr
    al = np.maximum(q[..., 3].astype(np.float32), n * 255)
    # перчатка снизу справа
    S = 4
    P = krivaya([(1046, 200), (1040, 250), (1025, 296), (1000, 336), (966, 366), (926, 387), (884, 395), (846, 394), (812, 388)])
    m = np.zeros((h * S, w * S), np.uint8)
    cv2.fillPoly(m, [(np.vstack([P, [(812, 180), (1046, 180)]]) * S).round().astype(np.int32)], 255)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    v = np.zeros((h * S, w * S), np.uint8)
    cv2.polylines(v, [(P * S).round().astype(np.int32)], False, 255, 9 * S, cv2.LINE_AA)
    v = cv2.resize(v, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    zon = (yy > 252) & (xx > 846)
    dal = cv2.distanceTransform((v < .5).astype(np.uint8), cv2.DIST_L2, 5)
    nizh = zon & (m > .5) & ((al < 200) | ((f.mean(2) < 90) & (dal < 34)))
    tk = np.array([238, 96, 98], np.float32)
    zr = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.6)
    k = cv2.GaussianBlur(nizh.astype(np.float32), (0, 0), 1.2)[..., None] * zon[..., None]
    f = f * (1 - k) + (tk * (1 + .03 * zr / zr.std())[..., None]) * k
    al = np.where(zon, np.maximum(m, v) * 255, al)
    vv = (v * zon)[..., None]
    f = f * (1 - vv) + TU * vv
    q = np.dstack([f, al]).clip(0, 255).round().astype(np.uint8)
    do('boks_ruka2', q)


def flazhok(z):
    """ступени с флажком: волосные линии вокруг флажка и у древка — прочь, верх нижней ступени — целый контур и дерево"""
    a = ot('stupeni', z)
    h, w = a.shape[:2]
    f = a[..., :3].astype(np.float32)
    bel = (f.min(2) > 212) & (f.max(2) - f.min(2) < 34)
    sol = ((a[..., 3] > 120) & ~bel).astype(np.uint8)
    o = cv2.morphologyEx(sol, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    k_ = cv2.GaussianBlur(cv2.dilate(o, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), .7)
    yy, xx = np.mgrid[0:h, 0:w]
    z1 = ((yy < 385) & (xx > 1260)) | (xx > 1684)
    al = np.where(z1, np.minimum(a[..., 3] / 255., k_), a[..., 3] / 255.)
    al[(yy >= 380) & (yy < 393) & (((xx > 1290) & (xx < 1328)) | ((xx > 1379) & (xx < 1420)))] = 0
    # верх нижней ступени
    S = 4
    P = krivaya([(112, 863), (150, 848), (184, 834), (222, 820), (264, 812), (340, 811), (440, 809), (540, 807), (604, 805)])
    m = np.zeros((h * S, w * S), np.uint8)
    cv2.polylines(m, [(P * S).round().astype(np.int32)], False, 255, 8 * S, cv2.LINE_AA)
    v = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    m[:] = 0
    cv2.fillPoly(m, [(np.vstack([P, [(604, 892), (60, 892)]]) * S).round().astype(np.int32)], 255)
    p = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    zon = (xx > 116) & (xx < 604) & (yy < 850)
    al = np.where(zon, np.maximum(np.minimum(p + v, 1), 0), al)
    src = f[848:890, 612:768]
    vys = src - cv2.GaussianBlur(src, (0, 0), 12, borderType=cv2.BORDER_REFLECT)
    r = np.random.default_rng(7)
    T_, N_ = np.zeros((130, 560, 3), np.float32), np.zeros((130, 560, 1), np.float32)
    ok = np.hanning(42)[1:-1, None] * np.hanning(82)[None, 1:-1]
    for i in range(0, 90, 18):
        for j in range(0, 480, 34):
            y_, x_ = r.integers(0, 42 - 40 + 1), r.integers(0, 156 - 80 + 1)
            T_[i : i + 40, j : j + 80] += vys[y_ : y_ + 40, x_ : x_ + 80] * ok[..., None]
            N_[i : i + 40, j : j + 80] += ok[..., None] ** 2
    T_ = T_ / np.sqrt(N_ + 1e-4)
    ton = np.median(f[850:888, 616:760].reshape(-1, 3), 0)
    u_ = cv2.GaussianBlur((p * (yy < 890) * (xx > 128)).astype(np.float32), (0, 0), 3)[..., None]
    tk = np.zeros_like(f)
    tk[800:890, 116:596] = ton + T_[:90, :480]
    u_ = u_ * ((xx < 594) & (yy >= 800) & (yy < 890))[..., None]
    f = f * (1 - u_) + tk * u_
    v = (v * ((xx < 600) & (yy < 870)))[..., None]
    f = f * (1 - v) + TU * v
    al = np.maximum(al, v[..., 0])
    do('stupeni', np.dstack([f, al * 255]).clip(0, 255).round().astype(np.uint8))


def oval_po(P, th=1.6):
    """овал по точкам, выбросы отсеиваются"""
    P = np.asarray(P, np.float32)
    for _ in range(8):
        (x, y), (d1, d2), r = cv2.fitEllipse(P)
        f = np.radians(r)
        u, v = (P[:, 0] - x) * np.cos(f) + (P[:, 1] - y) * np.sin(f), -(P[:, 0] - x) * np.sin(f) + (P[:, 1] - y) * np.cos(f)
        q = np.sqrt((u / (d1 / 2)) ** 2 + (v / (d2 / 2)) ** 2)
        e = np.abs((q - 1) * np.hypot(u, v) / q)
        k = e < max(th, 2.2 * np.median(e))
        if k.all() or k.sum() < 24:
            break
        P = P[k]
    return [float(x), float(y), float(d1 / 2), float(d2 / 2), float(f)]


def v_ovale(e, xx, yy):
    """расстояние до края овала: внутри плюс"""
    co, si = np.cos(e[4]), np.sin(e[4])
    u, v = (xx - e[0]) * co + (yy - e[1]) * si, -(xx - e[0]) * si + (yy - e[1]) * co
    q = np.sqrt((u / e[2]) ** 2 + (v / e[3]) ** 2) + 1e-6
    return (1 - q) * np.hypot(u, v) / q


GL = {  # слой: приблизительные середины глаз, насколько шире зрачка перекрывать (мягкая тень вокруг зрачка)
    'k_zerk': ([(797, 560, 100), (1100, 500, 84)], 6),
    'k_stul': ([(1092, 410, 80), (1292, 362, 62)], 17),
    'k_pech': ([(895, 695, 124), (1228, 625, 98)], 6),
    'z_stik': ([(1068, 833, 52), (1213, 916, 70)], 16),
}


def glaza_celye(z):
    """зрачок у края глаза был слоем наполовину, вторая половина оставалась в глазу: теперь глаз целиком зелёный, зрачок целый"""
    import fcntl

    Jz = os.path.join(V5, 'zrachki5.json')
    for n, (oc, rast) in GL.items():
        a = ot(n, z)
        b, r = ot(n + '_bz', z), ot('zr_' + n, z)
        h, w = a.shape[:2]
        f = a[..., :3].astype(np.float32)
        L = cv2.cvtColor(f / 255, cv2.COLOR_RGB2LAB)
        C, H = np.hypot(L[..., 1], L[..., 2]), np.degrees(np.arctan2(L[..., 2], L[..., 1]))
        gr = cv2.morphologyEx(((C > 26) & (H > 85) & (H < 142) & (L[..., 0] > 42)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        dk = ((L[..., 0] < 19) & (C < 20)).astype(np.uint8)
        bel = cv2.morphologyEx(((L[..., 0] > 76) & (C < 24)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        B, Z_ = f.copy(), np.zeros((h, w, 4), np.float32)
        nov = []
        for cx, cy, R in oc:
            q = np.arange(3, R * 1.7, 0.5)
            vn, nar, tol, zp = [], [], [], []
            for t in np.radians(np.arange(0, 360, 1.5)):
                X = np.clip((cx + q * np.cos(t)).round().astype(int), 0, w - 1)
                Y = np.clip((cy + q * np.sin(t)).round().astype(int), 0, h - 1)
                g = np.flatnonzero(gr[Y, X] & (q < R * 1.32))
                if not len(g):
                    continue
                j = g[-1]
                d = dk[Y, X][j + 1 : j + 90]
                nz = np.flatnonzero(d)
                if len(nz) and nz[0] < 8:
                    k0 = k = nz[0]
                    while k < len(d) and d[k : k + 4].any():
                        k += 1
                    if 2 < (k - k0) * 0.5 < 15:
                        vn.append((cx + (q[j] + 0.6) * np.cos(t), cy + (q[j] + 0.6) * np.sin(t)))
                        tol.append((k - k0) * 0.5)
                        nar.append((cx + (q[j] + 0.6 + (k - k0) * 0.5) * np.cos(t), cy + (q[j] + 0.6 + (k - k0) * 0.5) * np.sin(t)))
            e = oval_po(vn)
            T_ = float(np.median(tol))
            # там, где зрачок слился с контуром, край глаза — по наружному краю контура минус его толщина
            dop = []
            for t in np.radians(np.arange(0, 360, 1.5)):
                co, si = np.cos(t), np.sin(t)
                q2 = np.arange(R * 0.5, R * 1.7, 0.5)
                X, Y = e[0] + q2 * co, e[1] + q2 * si
                kr = np.flatnonzero(v_ovale(e, X, Y) < 0)[0]
                Xi, Yi = np.clip(X.round().astype(int), 0, w - 1), np.clip(Y.round().astype(int), 0, h - 1)
                m_ = dk[Yi, Xi] | bel[Yi, Xi]
                if not m_[max(0, kr - 14) : kr].all():
                    continue
                k = kr
                while k < len(q2) and m_[k : k + 3].any():
                    k += 1
                if 1 < (k - kr) * 0.5 < 2.6 * T_:
                    r_ = q2[min(k, len(q2) - 1)] - T_
                    dop.append((e[0] + r_ * co, e[1] + r_ * si))
            e = oval_po(vn + dop, 2.2)
            D = v_ovale(e, xx, yy)
            I = np.clip(D + 0.5, 0, 1)
            # зрачок: свободный край
            zm = ((dk > 0) & (D > 1.5)).astype(np.uint8)
            zm = cv2.morphologyEx(zm, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
            nl, lb, st, ce = cv2.connectedComponentsWithStats(zm)
            zm = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
            nl2, lb2, st2, _ = cv2.connectedComponentsWithStats(((bel > 0) & (D > -14)).astype(np.uint8))
            ryad = np.bincount(lb2[cv2.dilate(zm, np.ones((9, 9), np.uint8)) > 0], minlength=nl2) > 0
            kand = [k for k in range(1, nl2) if ryad[k]]
            bl = lb2 == max(kand, key=lambda k: st2[k, 4]) if kand else np.zeros((h, w), bool)
            bl = zalit(bl.astype(np.uint8)) > 0
            ob = cv2.convexHull(np.argwhere((zm > 0) | (bl & (D > 1.5)))[:, ::-1].astype(np.int32))
            ob_ = np.zeros((h, w), np.uint8)
            cv2.fillConvexPoly(ob_, ob, 1)
            ko = max(cv2.findContours(ob_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
            sv_ = [(px, py) for px, py in ko if D[py, px] > 5 and not cv2.dilate(bl.astype(np.uint8), np.ones((9, 9), np.uint8))[py, px]]
            # спрятанная сторона уходит за контур: середина слитой дуги — чуть дальше края глаза
            sl = np.array([p for p in ko if D[p[1], p[0]] < 3], np.float32)
            pe = oval_po(sv_, 1.4)
            if len(sl) > 12:
                uz = np.arctan2(sl[:, 1] - pe[1], sl[:, 0] - pe[0])
                uc = np.arctan2(np.sin(uz).mean(), np.cos(uz).mean())
                du = np.abs((uz - uc + np.pi) % (2 * np.pi) - np.pi)
                se = sl[du < du.max() * 0.45]
                no = np.array([np.cos(uc), np.sin(uc)], np.float32)
                pe = oval_po(np.vstack([np.array(sv_, np.float32), np.repeat(se + no * 4, max(1, len(sv_) // (2 * max(1, len(se)))), 0)]), 9)
            Dz = v_ovale(pe, xx, yy)
            # радужка под зрачком: плавный цвет соседней зелени и её же фактура
            blm = cv2.dilate(bl.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            hole = ((Dz > -rast) | blm | (zm > 0)) & (D > -2)
            zn = (gr > 0) & ~cv2.dilate(hole.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (D > 5)
            A = np.stack([np.ones(int(zn.sum())), xx[zn] - e[0], yy[zn] - e[1]], 1)
            pl = np.stack([(lambda v: v[0] + v[1] * (xx - e[0]) + v[2] * (yy - e[1]))(np.linalg.lstsq(A, f[..., j][zn], rcond=None)[0]) for j in range(3)], -1)
            ves = zn.astype(np.float32)
            ost = (f - pl) * ves[..., None]
            sg = e[2] * 0.16
            nk = cv2.GaussianBlur(ost, (0, 0), sg) / (cv2.GaussianBlur(ves, (0, 0), sg)[..., None] + 0.02)
            niz = pl + nk
            gl = cv2.GaussianBlur(f * ves[..., None], (0, 0), 4) / (cv2.GaussianBlur(ves, (0, 0), 4)[..., None] + 1e-3)
            vh = np.where(((cv2.erode(zn.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & (D > e[2] * 0.2))[..., None], f - gl, np.nan)
            fak = np.full_like(f, np.nan)
            shag = e[2]
            for dx, dy in [(kx * shag, ky * shag) for kx in (0.8, -0.8, 1.0, -1.0, 1.2, -1.2, 0.6, -0.6) for ky in (0, 0.2, -0.2, 0.45, -0.45)]:
                sd = cv2.warpAffine(vh, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), flags=cv2.INTER_NEAREST, borderValue=(np.nan,) * 3)
                pu = np.isnan(fak[..., 0]) & hole
                fak[pu] = sd[pu]
            zal = niz + np.nan_to_num(fak)
            m = cv2.GaussianBlur(cv2.dilate(hole.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.4) * I
            B = B * (1 - m[..., None]) + zal * m[..., None]
            okr = (dk > 0) & (D < -1.5) & (D > -T_ * 0.8) & (Dz < -T_ * 2)
            KT = np.median(f[okr], 0) if okr.sum() > 60 else TU
            # остаток блика за краем глаза — контур
            kon = cv2.GaussianBlur((blm & (D < 0.5)).astype(np.float32), (0, 0), 0.8) * (1 - I)
            B = B * (1 - kon[..., None]) + KT * kon[..., None]
            # контур, если зрачок его «съел»: ровной толщиной
            ring = np.clip(T_ * 0.5 - np.abs(D + T_ * 0.5) + 0.5, 0, 1) * np.clip(cv2.GaussianBlur((Dz > -T_ * 1.5).astype(np.float32), (0, 0), 3), 0, 1)
            B = B * (1 - ring[..., None]) + KT * ring[..., None]
            # слой зрачка
            az = np.clip(Dz + 0.5, 0, 1)
            abl = cv2.GaussianBlur(bl.astype(np.float32), (0, 0), 0.9)
            if n == 'k_stul' or not bl.any():
                pass
            else:  # блик обрезан краем глаза: целый овал
                bc = max(cv2.findContours(bl.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
                if len(bc) > 12:
                    be = oval_po([(px, py) for px, py in bc if D[py, px] > 2.5] if sum(D[py, px] > 2.5 for px, py in bc) > 0.6 * len(bc) else bc, 1.2)
                    abl = np.clip(v_ovale(be, xx, yy) + 0.9, 0, 1)
            vnz = cv2.erode(((zm > 0) & ~blm).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            sm = cv2.GaussianBlur(vnz.astype(np.float32), (0, 0), 1.2)[..., None] * vnz[..., None]
            ton = np.median(f[vnz], 0)
            cz = f * sm + ton * (1 - sm)
            cz = cz * (1 - abl[..., None]) + np.maximum(np.where(bl[..., None], f, 0), 246) * abl[..., None]
            al = np.maximum(az, abl)
            u = al > Z_[..., 3]
            Z_[u] = np.dstack([cz, al])[u]
            nov.append([round(float(v), 2) for v in e])
            print(' ', n, 'глаз', [round(v, 1) for v in e], 'контур', round(T_, 1), 'зрачок', [round(v, 1) for v in pe])
        do(n + '_bz', np.dstack([B, a[..., 3]]).clip(0, 255).round().astype(np.uint8))
        do('zr_' + n, np.dstack([Z_[..., :3], Z_[..., 3] * 255]).clip(0, 255).round().astype(np.uint8))
        with open(Jz + '.zamok', 'w') as zk:
            fcntl.flock(zk, fcntl.LOCK_EX)
            d = json.load(open(Jz))
            d[n] = nov
            json.dump(d, open(Jz, 'w'), ensure_ascii=False)


def bliki2(z):
    """ноутбук: по одному блику на зрачок; ночь и учёный: обрывки, которые ездили вместе со зрачками, — прочь"""
    r = ot('zr_z_nbt', z)
    yy, xx = np.mgrid[0 : r.shape[0], 0 : r.shape[1]].astype(np.float32)
    q = r.astype(np.float32)
    for x0, y0, a, b, bx, by in ((1131, 793, 41.5, 69, 1153, 761), (1486, 744.5, 36.5, 65, 1505, 712)):
        zona = np.abs(xx - x0) < 78
        el = np.clip(v_ovale([x0, y0, a, b, 0], xx, yy) + 0.5, 0, 1)
        bl = np.clip(14.5 - np.hypot(xx - bx, (yy - by) * 0.93) + 0.5, 0, 1)
        al = np.maximum(el, bl)
        c = np.array([9, 8, 9], np.float32) * (1 - bl[..., None]) + 252 * bl[..., None]
        q[..., :3] = np.where(zona[..., None], c, q[..., :3])
        q[..., 3] = np.where(zona, al * 255, q[..., 3])
    do('zr_z_nbt', q.clip(0, 255).round().astype(np.uint8))
    for n in ('k_noch', 'z_nau'):
        r = ot('zr_' + n, z)
        nl, lb, st, _ = cv2.connectedComponentsWithStats((r[..., 3] > 60).astype(np.uint8))
        big = sorted(range(1, nl), key=lambda i: -st[i, 4])[:2]
        ost = np.isin(lb, big)
        r[..., 3] = np.where(cv2.dilate(ost.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, r[..., 3], 0)
        nl2, l2, s2, _ = cv2.connectedComponentsWithStats(((r[..., :3].min(2) > 90) & (r[..., 3] > 60)).astype(np.uint8))
        bl = np.isin(l2, sorted(range(1, nl2), key=lambda i: -s2[i, 4])[:2])
        bl = cv2.dilate(bl.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        r[..., :3] = np.where(bl[..., None], r[..., :3], np.minimum(r[..., :3], 20))
        do('zr_' + n, r)
        if n == 'k_noch':  # та же крошка на самой радужке
            x0, y0, x1, y1 = 1252, 1204, 1292, 1248
            for m in (n, n + '_bz'):
                a = ot(m, z)
                k = a[y0:y1, x0:x1, :3].astype(np.float32)
                L = k.mean(2)
                bg = cv2.medianBlur(a[y0 - 40 : y1 + 40, x0 - 40 : x1 + 40, :3], 31)[40:-40, 40:-40].astype(np.float32)
                w_ = ((L - bg.mean(2)) > 9).astype(np.uint8)
                w_ = cv2.GaussianBlur(cv2.dilate(w_, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 1.5)[..., None]
                yk, xk = np.mgrid[y0:y1, x0:x1]
                g = (np.minimum(np.minimum(yk - y0, y1 - 1 - yk), np.minimum(xk - x0, x1 - 1 - xk)) / 5).clip(0, 1)[..., None]
                a[y0:y1, x0:x1, :3] = (k * (1 - w_ * g) + bg * w_ * g).clip(0, 255).round()
                do(m, a)


if __name__ == '__main__':
    Z = sys.argv[1]
    for i in sys.argv[2:] or ['kn', 'zap', 'boks', 'park', 'grud', 'ruka', 'glaza', 'bliki', 'akva', 'lapka', 'nau_fon', 'planshet', 'uchenaya', 'lapa_dlin', 'stol57', 'kolpak', 'karand_zel', 'boks_kray', 'flazhok', 'glaza_celye', 'bliki2']:
        globals()[i](Z)
