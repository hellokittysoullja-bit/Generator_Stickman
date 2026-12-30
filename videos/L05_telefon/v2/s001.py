"""Первый кадр: картинка владельца — кот на ковре в ленте. Ковёр в цвете, глаза отдельно, старый огонёк убран, маска «где можно рисовать ролики»."""

from glaz5 import *

if __name__ == '__main__':
    a = belo(x2('001'))
    h, w = a.shape[:2]
    L = lab_(a)
    C = np.hypot(L[..., 1], L[..., 2])
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    # огонёк: место под ним — белое, линии ленты дорисованы
    og = np.zeros((h, w), np.uint8)
    cv2.fillPoly(og, [np.array([(2238, 1010), (2262, 985), (2280, 930), (2330, 895), (2372, 878), (2392, 930), (2412, 965), (2440, 985), (2468, 1040), (2466, 1096), (2440, 1108), (2418, 1108), (2400, 1132), (2330, 1140), (2285, 1118), (2246, 1090)], np.int32)], 1)
    fl = (og > 0) & (yy < 1112)
    f = cv2.GaussianBlur(cv2.dilate(fl.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5)[..., None]
    a = a * (1 - f) + 253 * f
    s = Sloi(w / 2, h / 2)
    s.liniya([(1118, 507), (1160, 508), (1200, 508), (1236, 507)], 4.4, zhiv=0.5)
    s.liniya([(1116, 515), (1160, 517), (1200, 518), (1232, 519)], 1.7, zhiv=0.5)
    s.liniya([(1090, 484), (1112, 499), (1132, 509)], 4.2, zhiv=0.5)
    A = (s.a * f[..., 0])[..., None]
    a = a * (1 - A) + s.c * A
    # кот: тёмное без тонких линий
    t = ((L[..., 0] < 47) | ((C > 26) & (L[..., 0] > 30))).astype(np.uint8)
    t[fl] = 0
    o = cv2.morphologyEx(t, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    k, lb, st, _ = cv2.connectedComponentsWithStats(o, 8)
    o = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    o = cv2.dilate(o, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) & t
    o = cv2.morphologyEx(o, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    c, _ = cv2.findContours(o, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    kot = np.zeros((h, w), np.uint8)
    cv2.drawContours(kot, [q for q in c if cv2.contourArea(q) > 20000], -1, 1, -1)
    # между хвостом и телом виден ковёр
    kot[(L[..., 0] > 62) & (C < 12) & (xx > 1900) & (xx < 2560) & (yy > 1130) & (yy < 1480)] = 0
    # верх хвоста под огоньком светлый — в маску кота его добавляет контур
    cv2.fillPoly(kot, [np.array([(2226, 1290), (2240, 1232), (2262, 1190), (2290, 1152), (2284, 1112), (2310, 1108), (2420, 1108), (2480, 1111), (2540, 1138), (2600, 1198), (2628, 1262), (2640, 1330), (2560, 1330), (2440, 1296), (2404, 1262), (2342, 1262), (2330, 1300), (2300, 1330)], np.int32)], 1)
    # ковёр: серое → цвет, белое остаётся белым
    el = ((xx - 1690) / 1680) ** 2 + ((yy - 1130) / 860) ** 2 < 1
    tl = np.zeros((h, w), np.uint8)
    cv2.fillPoly(tl, [np.array([(1140, 335), (1168, 304), (1330, 270), (1358, 276), (1378, 298), (1496, 520), (1534, 652), (1400, 710), (1290, 680)], np.int32)], 1)
    cv2.fillPoly(tl, [np.array([(1466, 524), (1530, 508), (1568, 550), (1614, 628), (1656, 716), (1676, 778), (1690, 852), (1560, 860), (1480, 640)], np.int32)], 1)
    cv2.fillPoly(tl, [np.array([(560, 250), (1160, 250), (1160, 620), (560, 620)], np.int32)], 1)
    l = cv2.GaussianBlur(a.mean(2).astype(np.float32), (0, 0), 0.8)
    k = np.clip((250 - l) / 70, 0, 1) * np.clip((l - 58) / 60, 0, 1) * (C < 13) * el * (tl == 0) * (1 - cv2.GaussianBlur(kot.astype(np.float32), (0, 0), 1.2))
    k = k[..., None]
    cv = np.array([150, 176, 232], np.float32)
    ton = a * (cv / 200) * 1.02
    ton = np.minimum(ton, 255)
    a = a * (1 - k) + (ton * 0.86 + a * 0.14) * k
    # стена и белая лента — чисто белые, без зерна бумаги
    q = np.clip((a.min(2) - 238) / 10, 0, 1)[..., None]
    a = np.clip(a * (1 - q) + 255 * q, 0, 255).round().astype(np.uint8)
    gl = [[978, 764, 102, 86, -0.05], [1254, 662, 74, 70, 0.1]]
    vid = np.ones((h, w), np.float32)
    cv2.fillPoly(vid, [np.array([(1276, 590), (1302, 655), (1294, 668), (1282, 740), (1420, 740), (1420, 560), (1262, 560)], np.int32)], 0)
    bz, zr, gm = zrachki5(a, gl, vid, [None, [1262, 650, 44, 49, -0.35]])
    # зрачки — ровными овалами, блик круглый
    for x, y, rx, ry in ((gl[0][0], gl[0][1], 140, 120), (gl[1][0], gl[1][1], 110, 100)):
        w_ = np.s_[max(0, y - ry) : y + ry, max(0, x - rx) : x + rx]
        q = zr[w_].copy()
        p_ = (q[..., 3] > 128).astype(np.uint8)
        b_ = ((q[..., :3].min(2) > 170) & (p_ > 0)).astype(np.uint8)
        b_ = cv2.morphologyEx(b_, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        c_, _ = cv2.findContours(p_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        e = cv2.fitEllipse(cv2.convexHull(max(c_, key=cv2.contourArea)))
        ys, xs = np.nonzero(b_)
        print('зрачок', [round(v, 1) for v in (*e[0], *e[1], e[2])], 'блик', len(xs) and (round(float(xs.mean()), 1), round(float(ys.mean()), 1), round(math.sqrt(len(xs) / math.pi), 1)))
        P_ = cv2.GaussianBlur(oval(q.shape, e[0][0], e[0][1], e[1][0] / 2, e[1][1] / 2, math.radians(e[2])), (0, 0), 0.7)
        q = np.zeros_like(q, np.float32)
        q[..., :3] = (17, 15, 18)
        if len(xs) > 60:
            r_ = math.sqrt(len(xs) / math.pi) * 1.06
            B_ = cv2.GaussianBlur(oval(q.shape, xs.mean(), ys.mean(), r_, r_ * 0.94), (0, 0), 0.7)
            q[..., :3] = q[..., :3] * (1 - B_[..., None]) + 254 * B_[..., None]
            P_ = np.maximum(P_, B_)
        q[..., 3] = P_ * 255
        zr[w_] = np.where(P_[..., None] > 0.003, q.round(), 0).astype(np.uint8)
    sv(bz, 's1_fon')
    x0, y0, x1, y1 = 860, 580, 1310, 860
    sv(zr[y0:y1, x0:x1], 's1_zr')
    sv(np.dstack([np.full((y1 - y0, x1 - x0, 3), 255, np.uint8), gm[y0:y1, x0:x1]]), 's1_gm')
    m = 1 - cv2.GaussianBlur(cv2.dilate(kot, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
    sv(np.dstack([np.full((h, w, 3), 255, np.uint8), (m * 255).round().astype(np.uint8)]), 's1_maska')
