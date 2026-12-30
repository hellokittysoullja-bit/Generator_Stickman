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
    # ковёр: серое → цвет, белое остаётся белым
    el = ((xx - 1690) / 1680) ** 2 + ((yy - 1130) / 860) ** 2 < 1
    tl = np.zeros((h, w), np.uint8)
    cv2.fillPoly(tl, [np.array([(1150, 300), (1335, 270), (1530, 640), (1390, 720), (1270, 680)], np.int32)], 1)
    l = cv2.GaussianBlur(a.mean(2).astype(np.float32), (0, 0), 0.8)
    k = np.clip((250 - l) / 70, 0, 1) * np.clip((l - 58) / 60, 0, 1) * (C < 13) * el * (tl == 0) * (1 - cv2.GaussianBlur(kot.astype(np.float32), (0, 0), 1.2))
    k = k[..., None]
    cv = np.array([150, 176, 232], np.float32)
    ton = a * (cv / 200) * 1.02
    ton = np.minimum(ton, 255)
    a = a * (1 - k) + (ton * 0.86 + a * 0.14) * k
    a = np.clip(a, 0, 255).round().astype(np.uint8)
    gl = [[978, 764, 102, 86, -0.05], [1254, 662, 74, 70, 0.1]]
    vid = np.ones((h, w), np.float32)
    cv2.fillPoly(vid, [np.array([(1276, 590), (1302, 655), (1294, 668), (1282, 740), (1420, 740), (1420, 560), (1262, 560)], np.int32)], 0)
    bz, zr, gm = zrachki5(a, gl, vid, [None, [1262, 650, 44, 49, -0.35]])
    sv(bz, 's1_fon')
    x0, y0, x1, y1 = 860, 580, 1310, 860
    sv(zr[y0:y1, x0:x1], 's1_zr')
    sv(np.dstack([np.full((y1 - y0, x1 - x0, 3), 255, np.uint8), gm[y0:y1, x0:x1]]), 's1_gm')
    m = 1 - cv2.GaussianBlur(cv2.dilate(kot, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
    sv(np.dstack([np.full((h, w, 3), 255, np.uint8), (m * 255).round().astype(np.uint8)]), 's1_maska')
