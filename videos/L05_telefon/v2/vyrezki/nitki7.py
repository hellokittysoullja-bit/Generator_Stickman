"""Ниточки и крошки, что остались вокруг вырезанных предметов (на белом фоне их видно): полка магазина, красная кнопка
с тумбой, доска, сосед в очереди, кот с поднятой лапой. python3 -W ignore nitki7.py ОТКУДА [КУДА]; рисунок не трогается."""

import os
import sys

import cv2
import numpy as np
from PIL import Image

S5 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sloi')


def svetlota(a):
    """самый тёмный канал поверх белого"""
    al = a[..., 3:].astype(np.float32) / 255
    return (a[..., :3] * al + 255 * (1 - al)).min(2)


def nit(a, tol=150, dol=0.6, okno=9):
    """тонкая бледная линия, по обе стороны которой чистая бумага"""
    y = svetlota(a)
    s = ((y < 252) & (y >= tol)).astype(np.uint8)
    t = s & (1 - cv2.dilate(cv2.morphologyEx(s, cv2.MORPH_OPEN, np.ones((4, 4), np.uint8)), np.ones((5, 5), np.uint8)))
    return (t > 0) & (cv2.blur((y >= 252).astype(np.float32), (okno, okno)) > dol)


def snaruzhi(a, tuts=150, zapas=5):
    """всё за внешним контуром туши"""
    d = cv2.morphologyEx((svetlota(a) < tuts).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((zapas, zapas), np.uint8))
    d = cv2.copyMakeBorder(d, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    m = np.zeros((d.shape[0] + 2, d.shape[1] + 2), np.uint8)
    cv2.floodFill(d, m, (0, 0), 2, flags=4)
    return d[1:-1, 1:-1] == 2


def ramka(a, x0, y0, x1, y1):
    m = np.zeros(a.shape[:2], bool)
    m[y0:y1, x0:x1] = True
    return m


def m_polka(a):
    return nit(a) & ~ramka(a, 800, 150, 1100, 330) | nit(a) & ramka(a, 756, 150, 830, 236)


def kn_kup(a):
    return ramka(a, 0, 70, 25, 100) | ramka(a, 281, 70, 316, 120)


def kn_tumba(a):
    y = svetlota(a)
    return ramka(a, 0, 0, 800, 44) | ((y > 140) & ramka(a, 0, 44, 250, 58)) | ramka(a, 138, 58, 149, 184) & (y > 140)


def doska(a):
    return snaruzhi(a)


def l_muzh(a):
    return ramka(a, 10, 424, 54, 462) & (svetlota(a) > 90)


def k_chasyb(a):
    return nit(a, 120) & ramka(a, 1250, 510, 1370, 710)


V = {f.__name__: f for f in (m_polka, kn_kup, kn_tumba, doska, l_muzh, k_chasyb)}
if __name__ == '__main__':
    iz, kuda = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else S5
    for n, f in V.items():
        a = np.array(Image.open(os.path.join(iz, n + '.png')).convert('RGBA'))
        m = f(a)
        a[m] = 0
        Image.fromarray(a).save(os.path.join(kuda, n + '.png'))
        print(n, int(m.sum()))
