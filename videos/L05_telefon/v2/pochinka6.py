"""Мелкая ретушь готовых вырезок второй части (после koty6.py и shers5.py): белые крошки между лапой, телефоном и мехом.
python3 pochinka6.py"""

from obsch import *


def temno(n, boks, porog=206, col=(66, 62, 63), levee=None):
    """белые крошки внутри рамок → цвет меха"""
    for q in (n, n + '_bz'):
        p = f'{S5}/{q}.png'
        a = np.asarray(Image.open(p).convert('RGBA')).copy()
        m = np.zeros(a.shape[:2], np.uint8)
        for x0, y0, x1, y1 in boks:
            m[y0:y1, x0:x1] = 1
        if levee:
            t = np.zeros_like(m)
            cv2.fillPoly(t, [np.array(levee, np.int32)], 1)
            m |= t
        b = a[..., :3].min(2) > porog
        b = cv2.dilate((b & (m > 0)).astype(np.uint8), np.ones((5, 5), np.uint8)) & m
        k = cv2.GaussianBlur(b.astype(np.float32), (0, 0), 1.0)[..., None]
        a[..., :3] = (a[..., :3] * (1 - k) + np.array(col, np.float32) * k).round().astype(np.uint8)
        a[..., 3] = np.maximum(a[..., 3], (b * 255).astype(np.uint8))
        Image.fromarray(a).save(p, compress_level=3)


def polka():
    """полка магазина: белые куски между листьями и корзиной и их тонкая обводка — вон, срез справа — тушью"""
    p = f'{S5}/m_polka.png'
    a = np.asarray(Image.open(p).convert('RGBA')).copy()
    a[386:, 711:, 3] = 0
    al = (a[..., 3] > 60).astype(np.uint8)
    kray = al & (1 - cv2.erode(al, np.ones((7, 7), np.uint8), borderValue=0))
    bel_ = ((a[..., :3].min(2) > 232) & (al > 0) & (kray == 0)).astype(np.uint8)
    n, L = cv2.connectedComponents(bel_, connectivity=8)
    u_ = np.unique(L[(cv2.dilate(kray, np.ones((5, 5), np.uint8)) > 0) & (L > 0)])
    R_ = np.isin(L, u_).astype(np.uint8)
    vyn = cv2.dilate(R_, np.ones((13, 13), np.uint8)) & kray | cv2.dilate(R_, np.ones((3, 3), np.uint8))
    a[..., 3] = np.where(vyn > 0, 0, a[..., 3])
    b = a.astype(np.float32)
    c = Image.fromarray(a)
    from PIL import ImageDraw
    d = ImageDraw.Draw(c)
    d.line([(711, 384), (712, 520), (711, 662)], fill=(70, 52, 44, 255), width=6)
    c.save(p, compress_level=3)
    del b


if __name__ == '__main__':
    temno('k_podush', [(1095, 690, 1175, 790), (1222, 1072, 1345, 1102)], levee=[(1180, 830), (1300, 780), (1318, 800), (1190, 1075), (1160, 1080)])
    polka()
