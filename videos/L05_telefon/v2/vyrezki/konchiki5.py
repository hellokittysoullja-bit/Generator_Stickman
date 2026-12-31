#!/usr/bin/env python3
"""Завитки хвостов: там, где из рисунка вынули огонёк, оставались прямые срезы и щели.
Контур завитка строится заново по кругу вокруг его середины, мех доливается, тушь — пучками, как на рисунке владельца."""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

TUSH = np.array([17, 15, 16], np.float32)
# поза: (сдвиг середины от огонька вниз в долях длины хвоста, угол слева, угол справа) — углы от «вправо», против часовой минус
POZY = {
    'k_zerk': (.12, -200, 26), 'k_dysh': (.12, -200, 6), 'k_podush': (.12, -196, 24), 'k_ochered': (.12, -188, 24), 'k_most': (.12, -186, 20),
    'k_bar': (.12, -196, 18), 'k_dumal': (.12, -186, 18), 'k_ruka': (.12, -200, 6), 'k_shv': (.12, -186, 22), 'z_057': (.12, -190, 24),
    'kn_a': (.12, -200, 10), 'kn_b': (.12, -204, 10), 'k_pech': (.12, -196, 6), 'k_boks': (.12, -190, 10), 'k_magaz': (.12, -190, 6),
}


def shum(x, s):
    return math.sin(x * 1.7 + s) * .5 + math.sin(x * 3.9 + s * 2.3) * .3 + math.sin(x * 8.3 + s * .7) * .2


def radius(al, C, a, rmax, shchel):
    """край меха по лучу: последняя плотная точка, щели уже shchel не считаются"""
    ca, sa = math.cos(a), math.sin(a)
    r = last = 0
    while r < rmax:
        x, y = int(round(C[0] + ca * r)), int(round(C[1] + sa * r))
        if not (0 <= x < al.shape[1] and 0 <= y < al.shape[0]):
            break
        if al[y, x] > 128:
            last = r
        elif r - last > shchel:
            break
        r += 1
    return last


def kontur(im, hv, par, otl=None):
    """Возвращает (маска тела завитка, маска туши, сектор) в размер рисунка."""
    h, w = im.shape[:2]
    L = hv['L']
    C = (hv['o'][0], hv['o'][1] + par[0] * L)
    a0, a1 = math.radians(par[1]), math.radians(par[2])
    al = im[..., 3]
    N = 360
    A = np.linspace(a0 - .22, a1 + .22, N)
    r = np.array([radius(al, C, a, .42 * L, .045 * L) for a in A], np.float32)
    # медиана по ±16°, затем сглаживание: срезы и отдельные пучки уходят, форма завитка остаётся
    k = int(round(math.radians(17) / (A[1] - A[0])))
    m = np.array([np.median(r[max(0, i - k):i + k + 1]) for i in range(N)])
    # снаружи кривая идёт по верхней огибающей: рядом с целым контуром не должно быть ступени внутрь
    ker = cv2.getGaussianKernel(2 * k + 1, k / 2.2)[:, 0]
    rs = np.convolve(np.pad(m, k, mode='edge'), ker, 'valid')
    vn = (A >= a0) & (A <= a1)
    A2, R2 = A[vn], rs[vn]
    # концы сводим к настоящему краю
    n = len(A2)
    kr = max(6, n // 12)
    for i in range(kr):
        q = (i / kr) ** 1
        R2[i] = r[vn][:3].mean() * (1 - q) + R2[i] * q
        R2[n - 1 - i] = r[vn][-3:].mean() * (1 - q) + R2[n - 1 - i] * q
    po = 1 if hv['p'][0] > hv['o'][0] else -1           # куда смотрят пучки: к кончику хвоста
    # пучки меха: дуга растёт наружу и обрывается внутрь
    dl = np.cumsum(np.hypot(np.diff(C[0] + R2 * np.cos(A2), prepend=C[0] + R2[0] * math.cos(A2[0])), np.diff(C[1] + R2 * np.sin(A2), prepend=C[1] + R2[0] * math.sin(A2[0]))))
    s = dl if po > 0 else dl[-1] - dl
    shag = .092 * L
    vys = .0135 * L
    gran = [0.0]
    q = 0
    while gran[-1] < dl[-1] - shag * .5:
        q += 1
        gran.append(gran[-1] + shag * (1 + .28 * shum(q, L)))
    t = np.zeros(n)
    nom = np.zeros(n, int)
    for i in range(n):
        j = np.searchsorted(gran, s[i], 'right') - 1
        e = gran[j + 1] if j + 1 < len(gran) else gran[j] + shag
        t[i] = np.clip((s[i] - gran[j]) / (e - gran[j]), 0, 1)
        nom[i] = j
    kraj = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * .06), 0, 1)
    RB = R2 + vys * (t ** 2.4) * kraj - vys * .25 * kraj
    P = np.stack([C[0] + RB * np.cos(A2), C[1] + RB * np.sin(A2)], 1)
    K = 3
    telo = Image.new('L', (w * K, h * K), 0)
    ImageDraw.Draw(telo).polygon([(C[0] * K, C[1] * K)] + [(x * K, y * K) for x, y in P], fill=255)
    tush = Image.new('L', (w * K, h * K), 0)
    d = ImageDraw.Draw(tush)
    tol = .0047 * L

    def lin(tt, rad):
        for i in range(len(tt) - 1):
            (xa, ya), (xb, yb) = tt[i], tt[i + 1]
            kk = max(1, int(math.hypot(xb - xa, yb - ya) * 1.5))
            for z in range(kk):
                f = z / kk
                x, y, rr = xa + (xb - xa) * f, ya + (yb - ya) * f, rad[i] + (rad[i + 1] - rad[i]) * f
                d.ellipse([(x - rr) * K, (y - rr) * K, (x + rr) * K, (y + rr) * K], fill=255)
    for j in range(nom.max() + 1):
        ii = np.where(nom == j)[0]
        if len(ii) < 3:
            continue
        if po < 0:
            ii = ii[::-1]
        tt = [P[i] for i in ii]
        lin(tt, [tol * (1.05 - .45 * (z / len(ii)) ** 2 + .12 * math.sin(z * .4 + j)) for z in range(len(ii))])
        # обратный штрих от острия внутрь меха
        i = ii[-1]
        rad_ = np.array([math.cos(A2[i]), math.sin(A2[i])])
        kas = np.array([-rad_[1], rad_[0]]) * po
        a = P[i] + kas * vys * .5
        b = P[i] - rad_ * vys * (1.9 + .5 * shum(j, 3)) - kas * vys * 1.5
        lin([P[i], a, (a + b) / 2 + rad_ * vys * .25, b], [tol * .55, tol * .4, tol * .62, tol * .2])
    f = lambda z: np.asarray(z.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255   # noqa: E731
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ug = np.arctan2(yy - C[1], xx - C[0])
    ug = np.where(ug > a1 + .5, ug - 2 * math.pi, ug)
    ra = np.hypot(xx - C[0], yy - C[1])
    sekt = ((ug >= a0) & (ug <= a1)).astype(np.float32)
    rk = np.interp(ug, A2, RB)
    return f(telo), f(tush), sekt, ra, rk


def chini(n, hv, par, otkuda):
    for pref, suf in (('', ''), ('', '_bz'), ('zv_', '')):
        p = Path(f'{otkuda}/{pref}{n}{suf}.png')
        if not p.exists():
            continue
        im = np.array(Image.open(p).convert('RGBA')).astype(np.float32)
        L = hv['L']
        list_ = im[..., 3].min() > 250                   # сцена целиком, на белом листе: белое считаем пустотой
        if list_:
            bylo = im.copy()
            im[..., 3] = np.where(im[..., :3].min(2) > 222, 0, 255)
        telo, tush, sekt, ra, rk = kontur(im, hv, par)
        x0, x1 = int(max(0, hv['o'][0] - .5 * L)), int(min(im.shape[1], hv['o'][0] + .5 * L))
        y0, y1 = int(max(0, hv['o'][1] - .2 * L)), int(min(im.shape[0], hv['o'][1] + .42 * L))
        S = (slice(y0, y1), slice(x0, x1))
        f, al = im[S][..., :3], im[S][..., 3] / 255
        te, tu, se, r_, k_ = telo[S], tush[S], sekt[S], ra[S], rk[S]
        # старая тушь у края и пустоты внутри нового контура — под заливку мехом
        temno = f.max(2) < 58
        kaj = (r_ > k_ - .034 * L) & (se > 0)
        d = ((te > .4) & ((al < .85) | (f.min(2) > 150) | (temno & kaj))).astype(np.uint8)
        d = cv2.dilate(d, np.ones((7, 7), np.uint8))
        vne = ((al < .85) | (temno & (r_ > k_ - .02 * L) & (se > 0)) | (f.min(2) > 150)).astype(np.uint8)
        k = 3
        sm = cv2.resize(f.clip(0, 255).astype(np.uint8), None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
        ms = cv2.resize(cv2.dilate(d | vne, np.ones((7, 7), np.uint8)), (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST)
        z = cv2.inpaint(sm, ms, 9, cv2.INPAINT_TELEA)
        z = cv2.resize(cv2.GaussianBlur(z, (0, 0), 1.6), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        ze = f - cv2.GaussianBlur(f, (0, 0), 5)
        ze = np.where((d | vne)[..., None] > 0, 0, ze)
        ze = np.roll(ze, (-int(.07 * L), int(.02 * L)), (0, 1))
        z = z + np.clip(ze, -13, 13)
        a = (cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.4) * te)[..., None]
        f2 = f * (1 - a) + z * a
        # гладкие старые заплатки: добавляем ворс, взятый ниже по завитку
        g = f2.mean(2)
        sko = np.sqrt(np.maximum(cv2.GaussianBlur(g * g, (0, 0), 4) - cv2.GaussianBlur(g, (0, 0), 4) ** 2, 0))
        gl = cv2.GaussianBlur((np.clip((4.4 - sko) / 1.4, 0, 1) * (te > .5)).astype(np.float32), (0, 0), 3)[..., None]
        vo = f2 - cv2.GaussianBlur(f2, (0, 0), 6)
        vo = np.where(((f2.max(2) < 58) | (te < .5) | (gl[..., 0] > .3))[..., None], 0, vo)
        vo = np.roll(vo, (-int(.12 * L), int(.03 * L)), (0, 1)) + np.roll(vo, (-int(.17 * L), -int(.05 * L)), (0, 1)) * .7
        f2 = f2 + np.clip(vo * 1.25, -17, 17) * gl
        # всё, что торчит за новым контуром рядом с ним, — вон
        za = se * np.clip(r_ - k_ - .5, 0, 1) * (r_ < k_ + .05 * L)
        a2 = np.maximum(al * (1 - za), te * np.maximum(al, (d > 0) * 1.0))
        a2 = np.maximum(a2 * np.where(se > 0, np.where(r_ < k_ + .05 * L, np.maximum(te, 1 - za), 1), 1), tu)
        f2 = f2 * (1 - tu[..., None]) + TUSH * tu[..., None]
        im[S] = np.concatenate([f2, a2[..., None] * 255], 2)
        if list_:                                        # на листе меняем только сам завиток, бумагу и вещи вокруг не трогаем
            bum = np.median(bylo[S][..., :3][bylo[S][..., :3].min(2) > 222], 0)
            q = a2[..., None]
            nov = f2 * q + bum * (1 - q)
            zona = ((te > 0) | (tu > 0) | ((se > 0) & (r_ > k_ - 2) & (r_ < k_ + .05 * L))).astype(np.float32)
            zona = cv2.GaussianBlur(cv2.dilate(zona, np.ones((3, 3), np.uint8)), (0, 0), 1)[..., None]
            im = bylo
            im[S][..., :3] = bylo[S][..., :3] * (1 - zona) + nov * zona
        Image.fromarray(np.clip(im, 0, 255).round().astype(np.uint8)).save(f'sloi/{pref}{n}{suf}.png')
    print(n, 'готово')


if __name__ == '__main__':
    P = json.load(open('pozy5.json'))
    otk = sys.argv[1] if len(sys.argv) > 1 else 'sloi'
    for n in (sys.argv[2:] or POZY):
        chini(n, P[n]['hv'], POZY[n], otk)


def zerkalo(otk):
    """Рама зеркала: левая сторона была склеена из кусков со ступеньками и дырами в стекле — выравниваем по прямой, контур заново.
    Кулак у зеркала: за ним остался обрывок лапы из отражения — срезаем по контуру пальцев."""
    im = np.array(Image.open(f'{otk}/zerk_rama.png').convert('RGBA')).astype(np.float32)
    h, w = im.shape[:2]
    out = im.copy()
    xo = lambda y: 146 - .0939 * (y - 220)                # noqa: E731  внешний край
    xi = lambda y: 202 - .0845 * (y - 220)                # noqa: E731  внутренний край
    tu = np.median(im[1480:1560, 86:94, :3].reshape(-1, 3)[im[1480:1560, 86:94, :3].reshape(-1, 3).max(1) < 90], 0)
    for y in range(214, 1338):
        r = np.where(im[y, :, 3] > 128)[0]
        a = r[0] + 9
        t = [x for x in range(int(r[0]) + 30, int(r[0]) + 90) if im[y, x, :3].max() < 100 and im[y, x, 3] > 128]
        b = (t[0] - 4) if t else int(a + 38)
        A, B = xo(y), xi(y)
        X = np.arange(int(A) - 16, int(B) + 1)
        sx = np.clip(a + (X - A) / (B - A) * (b - a), a, b)
        for q in range(3):
            out[y, X, q] = np.interp(sx, np.arange(w), im[y, :, q])
        out[y, X, 3] = np.clip(X - A + .5, 0, 1) * 255
        out[y, :int(A) - 1, 3] = 0
        st = im[y, 216:236, :3].mean(0)
        out[y, int(B) - 2:222, :3] = st
        out[y, int(B) - 2:222, 3] = 255
    out[214:1338, 150:240, :3] = np.where((np.arange(150, 240)[None, :] > np.array([xi(y) + 4 for y in range(214, 1338)])[:, None])[..., None], cv2.GaussianBlur(out[214:1338, 150:240, :3], (0, 0), 2), out[214:1338, 150:240, :3])
    K = 3
    m = Image.new('L', (w * K, h * K), 0)
    d = ImageDraw.Draw(m)
    for fx, dx, tol, y0, y1, s in ((xo, 3.5, 4.3, 206, 1352, 1), (xi, -1, 3.2, 206, 1352, 5)):
        for z in range(int((y1 - y0) * 2)):
            y = y0 + z / 2
            r = tol * (1 + .16 * shum(y * .02, s) + .1 * shum(y * .09, s + 2)) * min(1, .4 + min(z, (y1 - y0) * 2 - z) / 30)
            x = fx(y) + dx + 1.1 * shum(y * .012, s + 4)
            d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=255)
    m = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    out[..., :3] = out[..., :3] * (1 - m) + tu * m
    out[..., 3] = np.maximum(out[..., 3], m[..., 0] * 255)
    Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save('sloi/zerk_rama.png')
    pol = [(1400, 743), (1411, 746), (1421, 752), (1431, 759), (1441, 768), (1444, 776), (1438, 790), (1431, 801), (1437, 815), (1440, 833), (1439, 850), (1435, 864),
           (1433, 875), (1429, 888), (1422, 899), (1411, 907), (1400, 916), (1400, 990), (1493, 990), (1493, 640), (1400, 640)]
    for n in ('k_zerk', 'k_zerk_bz', 'zv_k_zerk'):
        im = np.array(Image.open(f'sloi/{n}.png').convert('RGBA')).astype(np.float32)
        h, w = im.shape[:2]
        q = Image.new('L', (w * K, h * K), 0)
        ImageDraw.Draw(q).polygon([(x * K, y * K) for x, y in pol], fill=255)
        q = np.asarray(q.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
        im[..., 3] *= 1 - q
        s = Image.new('L', (w * K, h * K), 0)
        ds = ImageDraw.Draw(s)
        P = [(1408, 748), (1420, 755), (1431, 763), (1438, 771), (1440, 778), (1436, 788), (1430, 798), (1427, 806)]
        for i in range(len(P) - 1):
            for z in range(30):
                x = P[i][0] + (P[i + 1][0] - P[i][0]) * z / 30
                y = P[i][1] + (P[i + 1][1] - P[i][1]) * z / 30
                r = 3.4
                ds.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=255)
        s = np.asarray(s.resize((w, h), Image.LANCZOS)).astype(np.float32)[..., None] / 255
        im[..., :3] = im[..., :3] * (1 - s) + TUSH * s
        im[..., 3] = np.maximum(im[..., 3], s[..., 0] * 255)
        Image.fromarray(np.clip(im, 0, 255).round().astype(np.uint8)).save(f'sloi/{n}.png')
    print('зеркало и кулак готовы')
