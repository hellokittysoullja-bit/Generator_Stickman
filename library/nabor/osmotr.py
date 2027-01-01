"""Осмотр вырезанных слоёв: где предмет или кот похож на плохо обрезанного. Запускать после каждой новой вырезки.

python3 library/nabor/osmotr.py [имя | папка …] [--list ЛИСТ.jpg]     без имён — весь набор; лист — всё найденное крупно на цветном

Ищет то, за что владелец вернул ролик 01.01 («тело неправильное», «края неровные», «как приклеенный»):
срез — ровная кромка без контура тушью; рваный — край мохнатый там, где должен быть гладким; бумага — белая кайма или белые
просветы; крошки — оторванные кусочки. Программа только показывает место: решать глазами, крупно. Проверенное — в osmotr.json."""

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw

from katalog import D, F, N, sloy

FON = (122, 178, 214)
MOHNATYE = {'koty', 'lapy'}
EKRANY = {'logo', 'telefon', 'noutbuk'}  # экраны и значки стоят внутри рамки: край у них не виден
# где ровный край, кайма или просвет так и задуманы: имя → почему
DA = json.load(open(os.path.join(D, 'osmotr.json'), encoding='utf-8')) if os.path.exists(os.path.join(D, 'osmotr.json')) else {}


def kromki(m, tush, mah):
    """Самая длинная ровная кромка без туши, в долях ширины: [(доля, x0, y0, x1, y1)]."""
    out = []
    for os_ in (0, 1):
        q = m if os_ == 0 else m.T
        t = tush if os_ == 0 else tush.T
        h, w = q.shape
        for storona in (1, -1):
            k = np.roll(q, -storona, 0)
            k[-1 if storona == 1 else 0] = False
            kr = q & ~k
            for y in np.where(kr.sum(1) > 0.07 * w)[0]:
                xs = np.where(kr[y])[0]
                for g in np.split(xs, np.where(np.diff(xs) > 3)[0] + 1):
                    if len(g) < max(60, 0.1 * w):
                        continue
                    a, b = (y - 7, y + 1) if storona == 1 else (y, y + 8)
                    if not mah and t[max(0, a) : b, g[0] : g[-1] + 1].any(0).mean() > 0.6:
                        continue
                    r = (g[0], y, g[-1], y) if os_ == 0 else (y, g[0], y, g[-1])
                    out.append((len(g) / w, *map(int, r)))
    return sorted(out, reverse=True)[:2]


def osmotr(n):
    a = np.array(sloy(n))
    al, rgb = a[..., 3], a[..., :3].astype(np.int16)
    m = al > 128
    if m.sum() < 900:
        return n, {}
    p, mah, R = N[n]['p'], N[n]['p'] in MOHNATYE, {}
    sv, cv = rgb.max(2), rgb.max(2) - rgb.min(2)
    tush = m & (sv < 75)
    belo = m & (rgb.min(2) > 236) & (cv < 12)
    k = [] if p in EKRANY | {'bumagi'} else kromki(m, tush, mah)
    if k:
        R['срез'] = [k[0][0], k[0][1:]]
    vn = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    kol = m & ~vn
    d = (kol & belo).sum() / max(1, kol.sum())
    if d > 0.04 and p not in ('bumagi', 'noutbuk', 'telefon', 'logo'):
        ys, xs = np.where(kol & belo)
        i = len(xs) // 2
        R['бумага'] = [float(d), (int(xs[i]) - 30, int(ys[i]) - 30, int(xs[i]) + 30, int(ys[i]) + 30)]
    if mah:
        c, lb, st, _ = cv2.connectedComponentsWithStats(belo.astype(np.uint8))
        for s in st[1:c]:
            # блик глаза мал и круглый; просвет между шерстинками — узкий и длинный или большой
            if s[4] > 0.0009 * m.sum():
                R.setdefault('бумага', [float(s[4] / m.sum()), tuple(int(v) for v in (s[0], s[1], s[0] + s[2], s[1] + s[3]))])
    c, lb, st, _ = cv2.connectedComponentsWithStats((al > 60).astype(np.uint8), connectivity=8)
    L = sorted(st[1:c].tolist(), key=lambda s: -s[4])
    kr = [s for s in L[1:] if 12 < s[4] < 0.004 * L[0][4]]
    if kr:
        s = kr[0]
        R['крошки'] = [len(kr), (s[0], s[1], s[0] + s[2], s[1] + s[3])]
    if not mah and p not in EKRANY:
        C = max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(np.float32)
        if len(C) > 200:
            o = np.vstack([C[-40:], C, C[:40]])
            g = np.stack([cv2.GaussianBlur(o[:, i : i + 1], (1, 61), 0, sigmaY=9)[40:-40, 0] for i in (0, 1)], 1)
            ot = np.linalg.norm(C - g, axis=1)
            d = np.convolve(ot, np.ones(160) / 160, 'same')
            if d.max() > 2.1:
                x, y = C[int(d.argmax())]
                R['рваный'] = [float(d.max()), (int(x) - 60, int(y) - 60, int(x) + 60, int(y) + 60)]
    return n, {q: v for q, v in R.items() if q not in DA.get(n, {})}


def list_(L, kuda):
    w, W = 640, 3
    S = Image.new('RGB', (w * W, -(-len(L) // W) * 560), 'white')
    for i, (n, R) in enumerate(L):
        im = sloy(n)
        k = min((w - 12) / im.width, 490 / im.height)
        q = Image.new('RGB', im.size, FON)
        q.paste(im, (0, 0), im)
        d = ImageDraw.Draw(q)
        for v in R.values():
            x0, y0, x1, y1 = v[1]
            d.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], outline=(230, 40, 40), width=max(2, round(3 / k)))
        q = q.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x, y = i % W * w, i // W * 560
        S.paste(q, (x + 6, y + 44))
        t = ', '.join(f'{z} {v[0]:.2g}' for z, v in R.items())
        ImageDraw.Draw(S).text((x + 8, y + 6), f'{n}: {t}', font=F(24), fill='#1d1716')
    S.save(kuda, quality=85)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('chto', nargs='*')
    p.add_argument('--list')
    z = p.parse_args()
    osn = [n for n in N if not n.startswith(('zr_', 'zv_')) and not n.endswith('_bz') and N[n]['p'] not in ('mesta', 'kartiny')]
    L = [n for n in osn if not z.chto or n in z.chto or N[n]['p'] in z.chto] or z.chto
    with ProcessPoolExecutor(3) as e:
        R = [q for q in e.map(osmotr, L) if q[1]]
    for n, r in R:
        print(f'  {n} ({N[n]["p"]}): ' + ', '.join(f'{q} {v[0]:.2g} у {v[1][0]},{v[1][1]}' for q, v in r.items()))
    print(f'осмотрено {len(L)}, посмотреть глазами {len(R)}' if R else f'осмотрено {len(L)}: замечаний нет')
    if z.list and R:
        list_(R, z.list)
    sys.exit(bool(R))


if __name__ == '__main__':
    main()
