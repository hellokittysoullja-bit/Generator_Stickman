"""Шерсть у кота везде одного тона: у вырезок с разных картинок она была от серой до чёрной (68 … 112 из 255).
python3 shers5.py ИМЯ…  — тон каждого слоя приводится к тону кота третьей пробы; второй раз тот же слой не трогается."""

import json
import os
import shutil

from obsch import *

CEL = 71.0
SL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sloi')
Z = SL + '/shers'
KOP = '/dev/shm/l5n/do_shersti'


def ton(a):
    f = a[..., :3].astype(np.float32)
    v = f.mean(2)
    ch = f.max(2) - f.min(2)
    m = (a[..., 3] > 220) & (ch < 26) & (v < 135) & (v > 22)
    return float(np.median(v[m]))


def temnee(a, k):
    f = a[..., :3].astype(np.float32)
    v = f.mean(2)
    ch = f.max(2) - f.min(2)
    s = lambda x, p, q: np.clip((x - p) / (q - p), 0, 1)  # noqa: E731
    w = (1 - s(ch, 24, 52)) * (1 - s(v, 128, 172))
    w = cv2.GaussianBlur(w, (0, 0), 0.8)[..., None]
    o = a.copy()
    o[..., :3] = np.clip(f * (1 - w + w * k), 0, 255).round().astype(np.uint8)
    return o


if __name__ == '__main__':
    os.makedirs(KOP, exist_ok=True)
    os.makedirs(Z, exist_ok=True)
    for n in sys.argv[1:]:
        p, z = f'{SL}/{n}.png', f'{Z}/{n}.json'
        if os.path.exists(z) and abs(json.load(open(z))[1] - os.path.getmtime(p)) < 2:
            continue
        a = np.asarray(Image.open(p).convert('RGBA'))
        t = ton(a)
        k = CEL / t
        if k <= 0.97:
            for q in (n, n + '_bz', 'zv_' + n):
                pq = f'{SL}/{q}.png'
                if os.path.exists(pq):
                    shutil.copy(pq, KOP)
                    Image.fromarray(temnee(np.asarray(Image.open(pq).convert('RGBA')), k)).save(pq, compress_level=3)
            print(n, round(t), '→', round(ton(np.asarray(Image.open(p)))))
        json.dump([t, os.path.getmtime(p)], open(z, 'w'))
