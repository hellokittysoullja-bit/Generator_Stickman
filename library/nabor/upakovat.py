"""Складывает вырезанные слои ролика в набор: WebP без потерь, а почти одинаковые слои — заплаткой к основному.

python3 library/nabor/upakovat.py СПИСОК.json      [{"s": имя, "f": путь к PNG}, …]; описания — opis.json
Точка в точку: где слой непрозрачен хоть немного, цвет и прозрачность те же, что в исходном PNG (проверяется сразу).
Новые слои дописываются, старые не трогаются (--zanovo — переписать). Новый или изменённый слой движок не возьмёт, пока его не
посмотрели: дальше osmotr.py --list, глазами, --prinyat."""

import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
Image.MAX_IMAGE_PIXELS = None
J = os.path.join(D, 'nabor.json')
STAR = json.load(open(J, encoding='utf-8')) if os.path.exists(J) else {}


def chit(p):
    a = np.array(Image.open(p).convert('RGBA'))
    a[a[..., 3] == 0] = 0
    return a


def papka(n, op):
    if re.match(r'ek_s\d|ek_ch_', n):
        return 'noutbuk'
    b = re.sub(r'_bz$', '', re.sub(r'^(zv_|zr_)', '', n))
    for p, g in op.items():
        if b in g and b != '_':
            return p
    raise SystemExit(f'нет описания: {n} (добавь в opis.json)')


def ramki(m):
    """Прямоугольники, где слои различаются: каждое место отдельно (глаз, второй глаз, кружка)."""
    import cv2

    k = cv2.dilate(m.astype(np.uint8), np.ones((41, 41), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(k)
    r = []
    for x, y, w, h, _ in st[1:n]:
        ys, xs = np.where(m[y : y + h, x : x + w])
        r.append([int(x + xs.min()), int(y + ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)])
    return r


def odna(z):
    """Семья слоёв одного размера: первый целиком, остальные — заплатками, если отличий мало."""
    grp, L = z
    polnye, out = [], []
    for s, f in L:
        a = chit(f)
        best = None
        for s0, b in polnye:
            r = ramki((a != b).any(2))
            pl = sum(w * h for _, _, w, h in r)
            if r and len(r) <= 6 and pl < 0.3 * a.shape[0] * a.shape[1] and (best is None or pl < best[0]):
                best = (pl, s0, r)
        p = os.path.join(D, grp, s + '.webp')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        e = {'p': grp, 'w': a.shape[1], 'h': a.shape[0]}
        if best:
            _, s0, r = best
            H = sum(q[3] for q in r)
            im = np.zeros((H, max(q[2] for q in r), 4), np.uint8)
            y = 0
            for x0, y0, w, h in r:
                im[y : y + h, :w] = a[y0 : y0 + h, x0 : x0 + w]
                y += h
            e.update(ot=s0, r=r)
        else:
            polnye.append((s, a))
            im = a
        # те же точки — тот же файл: отпечаток не меняется, и осмотренный слой остаётся принятым (dopusk.json)
        st = STAR.get(s, {})
        if os.path.exists(p) and all(st.get(k) == e.get(k) for k in ('p', 'w', 'h', 'ot', 'r')) and np.array_equal(chit(p), im):
            out.append((s, st))
            continue
        Image.fromarray(im).save(p, lossless=True, quality=75, method=4)
        q = np.array(Image.open(p).convert('RGBA'))
        q[q[..., 3] == 0] = 0
        assert q.shape == im.shape and (q == im).all(), ('не точка в точку', s)
        e['b'] = os.path.getsize(p)
        out.append((s, e))
    return out


def main():
    op = json.load(open(os.path.join(D, 'opis.json'), encoding='utf-8'))
    N = dict(STAR)
    S = [(q['s'], q['f']) for q in json.load(open(sys.argv[1]))]
    if '--zanovo' not in sys.argv:
        S = [(s, f) for s, f in S if s not in N]
    G = {}
    for s, f in S:
        with Image.open(f) as im:
            w = im.size
        G.setdefault((papka(s, op), w), []).append((s, f))
    # внутри размера — семьями: сначала сам рисунок, потом без зрачков и с закрытыми глазами
    def klyuch(s):
        osn = re.sub(r'^(zv_|zr_)|_bz$|\d+$', '', re.sub(r'_bz$', '', s))
        return osn, s.startswith('zr_'), s.startswith('zv_'), s.endswith('_bz'), s

    Z = []
    for (g, _), L in G.items():
        L.sort(key=lambda q: klyuch(q[0]))
        sem = {}
        for s, f in L:
            sem.setdefault(klyuch(s)[0], []).append((s, f))
        Z += [(g, q) for q in sem.values()]
    Z.sort(key=lambda z: -sum(os.path.getsize(f) for _, f in z[1]))
    n = 0
    with ProcessPoolExecutor(int(os.environ.get('POTOKI', 3))) as ex:
        for out in ex.map(odna, Z):
            for s, e in out:
                N[s] = e
                n += 1
            if n % 40 < len(out):
                print(n, 'из', len(S), flush=True)
    json.dump(dict(sorted(N.items())), open(J, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('слоёв', len(N), 'заплаток', sum('ot' in e for e in N.values()), 'МБ', round(sum(e['b'] for e in N.values()) / 1e6))


if __name__ == '__main__':
    main()
