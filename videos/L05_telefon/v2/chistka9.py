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


if __name__ == '__main__':
    Z = sys.argv[1]
    for i in sys.argv[2:] or ['kn', 'zap', 'boks', 'park', 'grud', 'ruka']:
        globals()[i](Z)
