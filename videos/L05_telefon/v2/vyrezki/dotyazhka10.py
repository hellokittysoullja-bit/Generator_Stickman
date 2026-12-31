"""Последняя дотяжка слоёв после покадрового просмотра. python3 dotyazhka10.py ЗАПАС [polka lico]
polka — тень под полкой у кота за столом (3:15): белая выемка от старой чистки закрыта соседней тенью,
lico — крупная морда в телефоне (6:12): настоящие веки и зрачки вместо двух кружков меха."""

import os
import sys

import cv2
import numpy as np
from chistka9 import do, ot
from PIL import Image

L6 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'L06_proba', 'v3', 'sloi')


def polka(z):
    x0, x1, y0, y1, d = 548, 722, 548, 604, 176  # выемка и откуда берём: на d левее, те же строки
    for n in ('z_okno', 'z_okno_bz'):
        a = ot(n, z)
        k = a[y0:y1, x0:x1, :3].astype(np.float32)
        p = a[y0:y1, x0 - d : x1 - d, :3].astype(np.float32)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        w = (np.minimum(xx - x0, x1 - 1 - xx) / 9).clip(0, 1) * ((yy - y0) / 8).clip(0, 1)
        w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.2)[..., None]
        a[y0:y1, x0:x1, :3] = (k * (1 - w) + p * w).clip(0, 255).round()
        do(n, a)


def lico(z):
    from koty5 import gotovo

    a = np.asarray(Image.open(os.path.join(L6, 'kot_lico.png')).convert('RGBA')).copy()
    gotovo(a, 'lico5', [[584, 586, 184, 162, 0.0], [1181, 658, 180, 180, 0.0]], cvet=False)


if __name__ == '__main__':
    for i in sys.argv[2:] or ['polka', 'lico']:
        globals()[i](sys.argv[1])
