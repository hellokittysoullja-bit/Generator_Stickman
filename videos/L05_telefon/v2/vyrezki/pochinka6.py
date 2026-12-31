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


def otkr(n):
    return np.asarray(Image.open(f'{S5}/{n}.png').convert('RGBA')).copy()


def mask(a, P, sg=1.0):
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(P, np.int32)], 255, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), sg).astype(np.float32) / 255


TEL = [(126, 186), (178, 184), (470, 258), (500, 290), (492, 324), (338, 852), (302, 883), (252, 878), (16, 806), (-4, 764), (0, 728), (92, 232)]
BOL = [(335, 420), (350, 395), (420, 385), (470, 330), (500, 300), (640, 395), (560, 400), (520, 400), (470, 440), (420, 475), (365, 475), (338, 455)]


def ruka():
    """рука в зелёном рукаве без телефона и отдельно большой палец — чтобы вложить в неё экран или доску"""
    a = otkr('r_tel')
    b = a.copy()
    k = mask(a, TEL, 1.2) * (1 - mask(a, BOL, 1.2))
    b[..., 3] = (b[..., 3] * (1 - k)).round().astype(np.uint8)
    for P in ([(196, 160), (284, 196), (284, 262), (196, 236)], [(300, 900), (318, 840), (448, 480), (482, 486), (380, 900)]):
        cv2.fillPoly(b, [np.array(P, np.int32)], (0, 0, 0, 0))
    sv(b, 'r_pust')
    b = a.copy()
    b[..., 3] = (b[..., 3] * mask(a, BOL, 1.2)).round().astype(np.uint8)
    sv(b, 'r_bol')


def most0():
    """мост без упавшей доски и сама доска отдельно"""
    a = otkr('most')
    P = [(386, 1722), (580, 1616), (1222, 1776), (1224, 1866), (1062, 2008), (380, 1816)]
    q = np.array(P, np.int32)
    x0, y0, x1, y1 = 360, 1590, 1250, 2030
    d = a[y0:y1, x0:x1].copy()
    d[..., 3] = (mask(a, P, 1.0)[y0:y1, x0:x1] * 255).round().astype(np.uint8)
    vid = d[..., 3] > 0
    bel_ = (d[..., :3].min(2) > 226) & vid
    n, L = cv2.connectedComponents(bel_.astype(np.uint8), connectivity=8)
    kr = np.unique(L[(cv2.dilate((~vid).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & (L > 0)])
    d[..., 3][cv2.dilate(np.isin(L, kr).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
    sv(d, 'doska')
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [q], 255)
    m = cv2.dilate(m, np.ones((61, 61), np.uint8))
    cv2.fillPoly(m, [np.array([(320, 900), (506, 900), (506, 1636), (470, 1676), (320, 1676)], np.int32)], 0)
    m[:1604] = 0
    t = cv2.GaussianBlur(m, (0, 0), 7)[..., None].astype(np.float32) / 255
    a[..., :3] = (a[..., :3] * (1 - t) + 255 * t).round().astype(np.uint8)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    t = (np.clip((y - 1660) / 50, 0, 1) * np.clip((1400 - x) / 120, 0, 1))[..., None]
    a[..., :3] = (a[..., :3] * (1 - t) + 255 * t).round().astype(np.uint8)
    sv(a, 'most0')


def doska_m():
    """доска на своём месте в мосту (в том же ракурсе, что соседние) и мост под лапами — чтобы кот мог подпрыгнуть"""
    a = otkr('most0')
    H_, W_ = a.shape[:2]
    o = np.zeros((H_, W_, 4), np.uint8)
    for ist, kud in (([(1868, 1292), (2022, 1293), (2282, 1506), (2054, 1504)], [(1408, 1286), (1626, 1286), (1746, 1512), (1320, 1506)]), ([(2054, 1525), (2290, 1523), (2290, 1562), (2054, 1564)], [(1320, 1506), (1746, 1512), (1746, 1566), (1320, 1556)])):
        M_ = cv2.getPerspectiveTransform(np.float32(ist), np.float32(kud))
        t = cv2.warpPerspective(a[..., :3], M_, (W_, H_), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((H_, W_), np.uint8)
        cv2.fillPoly(m, [np.array(kud, np.int32)], 255, cv2.LINE_AA)
        k = (m / 255.0)[..., None]
        o[..., :3] = (o[..., :3] * (1 - k) + t * k).round().astype(np.uint8)
        o[..., 3] = np.maximum(o[..., 3], m)
    s_ = Sloi(W_ / 2, H_ / 2)
    T_ = (34, 28, 30)
    for P_, w in (([(1408, 1286), (1626, 1286), (1746, 1512), (1746, 1566), (1320, 1556), (1320, 1506), (1408, 1286)], 3.4), ([(1320, 1506), (1746, 1512)], 2.6)):
        s_.liniya([(x / 2, y / 2) for x, y in P_], w, T_)
    for x, y in ((1518, 1312), (1532, 1478)):
        s_.zaliv(krug(x / 2, y / 2, 5.2), (150, 142, 138))
        s_.liniya(krug(x / 2, y / 2, 5.2), 1.6, T_, zam=True)
    A_ = s_.a[:H_, :W_, None]
    o[..., :3] = (o[..., :3] * (1 - A_) + s_.c[:H_, :W_, :3] * A_).clip(0, 255).round().astype(np.uint8)
    o[..., 3] = np.maximum(o[..., 3], (A_[..., 0] * 255).round().astype(np.uint8))
    sv(o[1240:1600, 1290:1780], 'doska_m')
    # под лапами — те же доски: полоса у самой подошвы
    lap = a[..., :3].max(2) < 118
    lap[:1190] = False
    lap[1420:] = False
    lap |= (np.abs(a[..., 0].astype(int) - 214) < 40) & (a[..., 1] < 140) & (np.arange(H_)[:, None] > 1190) & (np.arange(H_)[:, None] < 1400) & (np.arange(W_)[None] < 1830)
    m = cv2.dilate(cv2.morphologyEx(lap.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), np.ones((7, 7), np.uint8))
    m[:, :700] = 0
    m[:, 1850:] = 0
    m[1284:, 1352:1574] = 0
    k = 4
    q = cv2.resize(a[..., :3], (W_ // k, H_ // k), interpolation=cv2.INTER_AREA)
    q = cv2.inpaint(q, cv2.resize(m, (W_ // k, H_ // k), interpolation=cv2.INTER_NEAREST), 7, cv2.INPAINT_TELEA)
    q = cv2.resize(q, (W_, H_), interpolation=cv2.INTER_CUBIC)
    t = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None]
    a[..., :3] = (a[..., :3] * (1 - t) + q * t).round().astype(np.uint8)
    sv(a, 'most1')


def zerk_rama():
    """зеркало без отражения: отражение — тот же живой кот, только наоборот"""
    a = otkr('zerkalo')
    P = [(206, 196), (1104, 76), (1134, 98), (1030, 1712), (1004, 1738), (104, 1712), (84, 1690)]
    k = mask(a, P, 1.2)[..., None]
    h = np.linspace(0, 1, a.shape[0])[:, None, None]
    g = np.array([233, 244, 255], np.float32) * (1 - h) + np.array([250, 252, 255], np.float32) * h
    a[..., :3] = (a[..., :3] * (1 - k) + g * k).round().astype(np.uint8)
    a[..., 3] = np.maximum(a[..., 3], (k[..., 0] * 255).astype(np.uint8))
    # кулак отражения лежал на левой стойке рамы — закрываем её же деревом
    d = a[330:570, :230].copy()
    for yy in range(740, 1330):
        w = 330 + (yy - 740) % 240
        sd = -0.0868 * (yy - w)
        M_ = np.float32([[1, 0, sd], [0, 1, 0]])
        r = cv2.warpAffine(d[w - 330:w - 329], M_, (230, 1), flags=cv2.INTER_LINEAR)
        a[yy, :200] = r[0, :200]
    sv(a, 'zerk_rama')


if __name__ == '__main__':
    temno('k_podush', [(1095, 690, 1175, 790), (1222, 1072, 1345, 1102)], levee=[(1180, 830), (1300, 780), (1318, 800), (1190, 1075), (1160, 1080)])
    polka()
    ruka()
    most0()
    zerk_rama()
    doska_m()
