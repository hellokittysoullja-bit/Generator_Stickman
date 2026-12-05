#!/usr/bin/env python3
"""Стикерпак кота «Напарник» для Telegram (маркетинг и PR, владелец 05.12): вырезки из библиотеки library/cat
(SAM по рамке и точке + край по туши, как стикеры роликов long_stage), белая обводка-стикер, короткая подпись тем же
жирным, что в роликах. Выход — out/NN_<имя>.png: прозрачный фон, 512 px по большей стороне (требование @Stickers).

    python marketing/stickers/build_stickers.py [номер …]
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import long_fx  # noqa: E402
import long_polish  # noqa: E402
import long_stage  # noqa: E402

LIB = os.path.join(ROOT, "library", "cat", "originals")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
S = 512

# (имя, файл библиотеки, подпись). Подпись — голос кота, коротко; эмоция видна и без неё.
PACK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pack.json"), encoding="utf-8"))


def lib_file(stem):
    if os.path.exists(os.path.join(ROOT, stem)):                     # путь в репозитории (кадр ролика)
        return os.path.join(ROOT, stem)
    hits = [f for f in os.listdir(LIB) if f.startswith(stem)]
    if len(hits) != 1:
        raise SystemExit(f"{stem}: найдено {len(hits)} файлов")
    return os.path.join(LIB, hits[0])


def white_bg_mask(img):
    """Кот на чисто белом фоне (позы куклы): фон — белое, связанное с краем; крупные замкнутые белые «окна»
    (между хвостом и телом) — тоже фон; мелкие белые блики глаз остаются."""
    white = (img.min(2) > 243).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, connectivity=4)
    h, w = white.shape
    bg = np.zeros((h, w), bool)
    for k in range(1, n):
        x, y, ww, hh, area = st[k]
        edge = x == 0 or y == 0 or x + ww >= w or y + hh >= h
        if edge or area > 0.004*h*w:
            bg |= lab == k
    m = (~bg).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 0.8)


def cut(path, solid=False, box=None):
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P") and (np.asarray(im.convert("RGBA"))[..., 3] < 10).mean() > 0.05:
        rgba = np.asarray(im.convert("RGBA"))                     # прозрачный фон — уже вырезано, берём как есть
        ys, xs = np.nonzero(rgba[..., 3] > 10)
        return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    img = np.asarray(im.convert("RGB"), np.float32)
    if box:                                                          # рамка задана: кот вместе с предметом
        return long_stage.cutout(path, box=box, cache_dir=CACHE, solid=solid)
    corners = [img[2, 2], img[2, -3], img[-3, 2], img[-3, -3]]
    if min(c.min() for c in corners) > 248:                     # чисто белый фон — заливка от краёв, без SAM
        m = white_bg_mask(img)
        ys, xs = np.nonzero(m > 0.5)
        a, b, c, d = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        return np.dstack([img[a:b, c:d], m[a:b, c:d, None]*255]).astype(np.uint8)
    dm = long_polish.dark_mask(img)
    ys, xs = np.nonzero(dm > 0.5)
    h, w = img.shape[:2]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    px, py = (x1 - x0)*0.16, (y1 - y0)*0.16                     # запас на уши и огонёк
    box = [int(max(0, x0 - px)), int(max(0, y0 - py)), int(min(w, x1 + px)), int(min(h, y1 + py))]
    dist = cv2.distanceTransform((dm > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    py_, px_ = np.unravel_index(int(np.argmax(dist)), dist.shape)
    return long_stage.cutout(path, box=box, point=[int(px_), int(py_)], cache_dir=CACHE, solid=solid)


def caption(text, size, icon=None):
    g = long_polish.glyph(text, size)
    if icon != "clock":
        return g
    ic = long_polish.clock_icon(int(size*0.95), 0.35)              # часики тем же цветом, стрелки на «2 минуты»
    h = max(g.shape[0], ic.shape[0])
    out = np.zeros((h, g.shape[1] + ic.shape[1] - 10, 4), np.float32)
    out[(h - g.shape[0])//2:(h - g.shape[0])//2 + g.shape[0], :g.shape[1]] = g
    x = g.shape[1] - 10
    reg = out[(h - ic.shape[0])//2:(h - ic.shape[0])//2 + ic.shape[0], x:x + ic.shape[1]]
    a = ic[..., 3:]
    reg[...] = np.dstack([reg[..., :3]*(1 - a) + ic[..., :3], reg[..., 3:]*(1 - a) + a])
    return out


def build(item):
    rgba = np.asarray(long_stage.sticker(cut(lib_file(item["file"]), solid=item.get("solid", False), box=item.get("box"))), np.float32)   # белая обводка по контуру
    cap = item.get("caption")
    room = 0.80 if cap else 1.0                                    # место под подпись снизу
    k = min(S*room/rgba.shape[0], S/rgba.shape[1])
    st = cv2.resize(rgba, (int(rgba.shape[1]*k), int(rgba.shape[0]*k)), interpolation=cv2.INTER_AREA)
    canvas = np.zeros((S, S, 4), np.float32)
    x0 = (S - st.shape[1])//2
    y0 = 0 if cap else (S - st.shape[0])//2
    canvas[y0:y0 + st.shape[0], x0:x0 + st.shape[1]] = st
    if cap:
        size = 92
        while True:
            g = caption(cap, size, item.get("icon"))
            if g.shape[1] <= S - 8 or size <= 50:
                break
            size -= 6
        gh, gw = g.shape[:2]
        cy = S - gh//2 - 2
        rgb = np.zeros((S, S, 3), np.float32)
        a = np.zeros((S, S), np.float32)
        gx0, gy0 = (S - gw)//2, int(cy - gh/2)
        ys, xs = slice(max(0, gy0), min(S, gy0 + gh)), slice(max(0, gx0), min(S, gx0 + gw))
        gg = g[ys.start - gy0:ys.stop - gy0, xs.start - gx0:xs.stop - gx0]
        a[ys, xs] = gg[..., 3]
        rgb[ys, xs] = gg[..., :3]/np.maximum(gg[..., 3:], 1e-4)
        ca = canvas[..., 3:]/255.0
        out_a = a[..., None] + ca*(1 - a[..., None])
        out_rgb = (rgb*a[..., None] + canvas[..., :3]*ca*(1 - a[..., None]))/np.maximum(out_a, 1e-4)
        canvas = np.dstack([out_rgb, out_a[..., 0]*255])
    return Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), "RGBA")


def main():
    os.makedirs(OUT, exist_ok=True)
    pick = {int(a) for a in sys.argv[1:]}
    for i, item in enumerate(PACK, 1):
        if pick and i not in pick:
            continue
        im = build(item)
        p = os.path.join(OUT, f"{i:02d}_{item['name']}.png")
        im.save(p, optimize=True)
        print(p, os.path.getsize(p)//1024, "КБ")


if __name__ == "__main__":
    main()
