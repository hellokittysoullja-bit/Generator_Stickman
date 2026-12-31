"""Люди в очереди (l_muzh, l_zhen): рукав, низ куртки, брюки и сумка дорисованы начисто той же акварелью и тушью.
Прежние слои были склеены из соседних кусков рисунка: ступеньки на брюках, рваный рукав, чужие усы и обрывок каната.
python3 lyudi7.py ЗАПАС [КУДА] — старые слои берутся из ЗАПАСА, размер и место слоя не меняются."""

import os
import sys

import cv2
import numpy as np
from obsch import S5
from PIL import Image

from risovka import K, Sloi  # папка L06 v3, путь к ней добавляет obsch


def maska(sh, p, sg=0.8):
    m = np.zeros(sh[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(p) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), sg)


def gladko(p, n=160):
    """ломаная → плавная кривая через те же точки"""
    p = np.array(p, np.float32)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, d[-1], n)
    q = np.stack([np.interp(t, d, p[:, i]) for i in (0, 1)], 1)
    z = np.pad(q, ((14, 14), (0, 0)), mode='reflect', reflect_type='odd')
    return np.stack([cv2.GaussianBlur(z[None, :, i], (0, 0), 4)[0, 14:-14] for i in (0, 1)], 1)


NIZ = 440  # брюки ниже края слоя: отдельный слой l_*_n для сцен, где людей видно ниже колен


def pol(p):
    return (np.array(p, np.float32) / K).tolist()


def vniz(q, s):
    """рисованный слой — под рисунок владельца"""
    h, w = q.shape[:2]
    c, a = s.c[:h, :w], s.a[:h, :w, None]
    f, b = q[..., :3].astype(np.float32), q[..., 3:].astype(np.float32) / 255
    o = b + a * (1 - b)
    r = (f * b + c * a * (1 - b)) / np.maximum(o, 1e-4)
    return np.dstack([r, o * 255]).clip(0, 255).round().astype(np.uint8)


def nizhe(s, h, w):
    """продолжение брюк под слоем: строка h-2 рисунка — верх нового слоя"""
    return np.dstack([s.c, s.a[..., None] * 255])[h - 2 : h + NIZ, :w].clip(0, 255).round().astype(np.uint8)


def sverhu(q, s):
    h, w = q.shape[:2]
    c, a = s.c[:h, :w], s.a[:h, :w, None]
    f, b = q[..., :3].astype(np.float32), q[..., 3:].astype(np.float32) / 255
    o = a + b * (1 - a)
    r = (c * a + f * b * (1 - a)) / np.maximum(o, 1e-4)
    return np.dstack([r, o * 255]).clip(0, 255).round().astype(np.uint8)


def ubrat(q, linii, r):
    """чужая линия по ткани — закрасить соседней тканью с тем же зерном"""
    m = np.zeros(q.shape[:2], np.uint8)
    for p in linii:
        cv2.polylines(m, [np.array(p, np.int32)], False, 255, r, cv2.LINE_AA)
    f = q[..., :3].copy()
    d = cv2.inpaint(f, (m > 0).astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(np.float32)
    z = q[..., :3].astype(np.float32)
    z = np.roll(z - cv2.GaussianBlur(z, (0, 0), 5), 46, axis=0)  # зерно бумаги — с куска ткани выше
    w = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    q[..., :3] = (f * (1 - w) + (d + z.clip(-22, 22)) * w).clip(0, 255).round().astype(np.uint8)
    return q


def tkan_vniz(q, y0, dy, h, x0, x1, rast=26):
    """повторить полосу ткани ниже самой себя: строки y0…y0+h берутся на dy выше"""
    w = np.zeros(q.shape[:2], np.float32)
    w[y0 : y0 + h, x0:x1] = 1
    w = cv2.GaussianBlur(w, (0, 0), rast / 3)
    w[: y0 - rast] = 0
    s = np.roll(q, dy, axis=0)[..., :3].astype(np.float32)
    q[..., :3] = (q[..., :3] * (1 - w[..., None]) + s * w[..., None]).clip(0, 255).round().astype(np.uint8)
    return q


def kraj_rukava(q, duga, y0, y1, x1, sdvig):
    """рваный край рукава — по ровной дуге: пустые места закрыты той же тканью с куска на sdvig правее"""
    a0 = q[..., 3].copy()
    zona = maska(q.shape, duga.tolist() + [(x1, y1), (x1, y0)], 0.7)
    svoi = cv2.erode((a0 > 250).astype(np.uint8), np.ones((11, 11), np.uint8)).astype(np.float32)
    svoi = cv2.GaussianBlur(svoi, (0, 0), 1.2)[..., None]
    b = np.roll(q, -sdvig, axis=1)[..., :3].astype(np.float32)
    o = np.zeros(a0.shape, bool)
    o[y0:y1, :x1] = True
    f = q[..., :3].astype(np.float32)
    b = b + np.median(f[o & (svoi[..., 0] > 0.98)], 0) - np.median(b[o], 0)
    f[y0:y1, :x1] = (f * svoi + b * (1 - svoi))[y0:y1, :x1]
    q[..., :3] = f.clip(0, 255).round().astype(np.uint8)
    q[y0:y1, :x1, 3] = (zona[y0:y1, :x1] * 255).round().astype(np.uint8)
    return q


def muzh(q):
    h, w = q.shape[:2]
    # усы кота на куртке, штрих и зарубка у низа
    q = ubrat(q, [[(62, 854), (84, 856), (112, 865)], [(62, 933), (76, 939), (92, 950)], [(212, 1058), (240, 1059)], [(134, 254),
        (132, 250)]], 13)
    ruk = gladko([(6, 660), (4.5, 674), (4.5, 690), (7, 712), (13, 738), (24, 764), (38, 785), (59, 802)])
    q = kraj_rukava(q, ruk, 672, 803, 59, 150)
    # справа из-под рукава: чужая рука, кусок розовой кофты, петелька
    for p in (
        [(555.5, 796), (550.5, 806), (544, 815.5), (538, 823.5), (530.5, 833), (540, 852), (567, 852), (567, 796)],
        [(530.5, 832.5), (524, 841), (516, 848), (506.5, 853.5), (508.5, 880), (510, 900), (511.5, 925), (513, 942), (567, 942),
            (567, 832)],
        [(520.5, 640), (534, 638), (534, 662), (527, 658.5), (523, 653)],
    ):
        q[..., 3] = (q[..., 3] * (1 - maska(q.shape, p, 0.6))).round().astype(np.uint8)
    # низ куртки — ткань с полосы выше, край одной плавной линией
    podol = gladko([(58, 1062), (59, 1078), (65, 1091), (90, 1101), (140, 1110), (200, 1117), (262, 1121), (330, 1121), (400, 1115),
        (460, 1105), (498, 1095), (511, 1083), (513, 1062)], 240)
    q = tkan_vniz(q, 1034, 92, 92, 66, 503)
    kurtka = maska(q.shape, podol.tolist() + [(513, 1000), (58, 1000)], 0.7)
    q[1064:, :, 3] = (kurtka[1064:] * 255).round().astype(np.uint8)
    # брюки: две штанины, тень под курткой, складки
    n = Sloi(w / K + 1, (h + NIZ) / K + 1)
    lev = gladko([(84, 1086), (85, 1140), (86, 1190), (84, 1250), (81, 1320), (70, 1800)])
    prav = gladko([(470, 1086), (467, 1140), (462, 1190), (456, 1250), (450, 1320), (430, 1800)])
    shov = gladko([(277, 1112), (276, 1160), (273, 1230), (270, 1320), (258, 1800)])
    n.zaliv(pol(lev.tolist() + prav[::-1].tolist()), '#e9d2b1', kray=0.05, volna=0.06, pigm=1.2)
    n.zaliv(pol([(80, 1080), (474, 1080), (470, 1126), (400, 1136), (330, 1142), (262, 1143), (190, 1139), (120, 1130),
        (82, 1120)]), '#cda97f', kray=0.0, a=0.6, a2=0.3)
    n.zaliv(pol([(277, 1130), (298, 1150), (294, 1220), (288, 1320), (276, 1800), (258, 1800), (270, 1320),
        (273, 1220)]), '#cfae86', kray=0, a=0.38)
    n.zaliv(pol([(444, 1130), (468, 1120), (450, 1320), (430, 1800), (410, 1800), (432, 1320)]), '#d3b48c', kray=0, a=0.34)
    for p in (lev, prav):
        n.liniya(pol(p[::8]), 1.35, '#3a2c26')
    n.liniya(pol(shov[::8]), 1.3, '#3a2c26')
    for p in ([(118, 1150), (150, 1164), (188, 1168)], [(330, 1166), (372, 1160), (412, 1146)], [(120, 1212), (146, 1220), (170, 1221)]):
        n.liniya(pol(gladko(p)[::8]), 1.0, '#a27f58', a=0.7)
    q, nogi = vniz(q, n), nizhe(n, h, w)
    v = Sloi(w / K + 1, h / K + 1)
    v.liniya(pol(podol[::8]), 1.45, '#26232a')
    v.liniya(pol(ruk[::8]), 1.15, '#2b2624')
    for p in ([(58.5, 842), (59, 862)], [(58, 922), (58.5, 948)]):
        v.liniya(pol(p), 1.2, '#4a3c36')
    return sverhu(q, v), nogi


def hexs(c):
    return '#%02x%02x%02x' % tuple(int(i) for i in c)


def zhen(q):
    h, w = q.shape[:2]
    # левый рукав
    ruk = gladko([(10, 494), (10.5, 506), (15, 526), (22, 547), (29.5, 565), (35.5, 582), (39, 600), (38, 616), (34, 632),
        (30, 650), (27.5, 668)])
    q = kraj_rukava(q, ruk, 508, 656, 46, 70)
    # зазор в складке правого рукава — та же розовая ткань
    z = maska(q.shape, [(402, 533), (408, 536), (414, 542), (417, 550), (411, 552), (406, 546)], 0.8)[..., None]
    q[..., :3] = (q[..., :3] * (1 - z) + np.median(q[560:600, 380:420, :3].reshape(-1, 3), 0) * z).round().astype(np.uint8)
    q[..., 3] = np.maximum(q[..., 3], (z[..., 0] * 255).round()).astype(np.uint8)
    # всё ниже кофты и ниже середины сумки — заново
    kofta = maska(q.shape, [(0, 0), (w, 0), (w, 858), (329, 858), (331, 792), (290, 799.5), (250, 803.5), (200, 805.5),
        (150, 803.5), (110, 799.5), (80, 794.5), (52, 788.5), (40, 781), (0, 781)], 0.6)
    svet_s = np.median(q[800:850, 385:440, :3].reshape(-1, 3), 0)
    ten_s = np.median(q[800:850, 336:350, :3].reshape(-1, 3), 0)
    kofta[820:860, 326:] *= np.clip((856 - np.arange(820, 860)) / 30, 0, 1)[:, None]  # сумка переходит в новую плавно
    q[..., 3] = (q[..., 3] * kofta).round().astype(np.uint8)
    n = Sloi(w / K + 1, (h + NIZ) / K + 1)
    lev = gladko([(48, 776), (49, 830), (52, 900), (55, 980), (57, 1060), (58, 1160), (60, 1640)])
    prav = gladko([(331, 776), (330, 850), (327, 930), (323, 1010), (318, 1080), (313, 1160), (296, 1640)])
    shov = gladko([(188, 796), (187, 860), (185, 960), (184, 1060), (183, 1160), (178, 1640)])
    n.zaliv(pol(lev.tolist() + prav[::-1].tolist()), '#fbf0da', kray=0.05, volna=0.05, pigm=0.9)
    n.zaliv(pol([(48, 776), (331, 776), (330, 822), (270, 832), (200, 836), (130, 830), (50, 814)]), '#d9c0a0', kray=0, a=0.62, a2=0.3)
    n.zaliv(pol([(188, 822), (206, 836), (203, 960), (199, 1160), (194, 1640), (178, 1640), (183, 1160),
        (185, 960)]), '#e2cba8', kray=0, a=0.4)
    n.zaliv(pol([(306, 824), (330, 818), (313, 1160), (296, 1640), (276, 1640), (291, 1160)]), '#e6d0ae', kray=0, a=0.36)
    for p in (lev, prav):
        n.liniya(pol(p[::8]), 1.3, '#3a2c26')
    n.liniya(pol(shov[::8]), 1.2, '#4a392f')
    for p in ([(74, 846), (98, 858), (126, 862)], [(226, 862), (258, 858), (288, 846)], [(80, 926), (100, 934), (120, 935)]):
        n.liniya(pol(gladko(p)[::8]), 1.0, '#b89a72', a=0.7)
    # сумка: низ
    s_ = gladko([(330.5, 818), (329.5, 850), (328.5, 890), (327.5, 926), (332, 943), (346, 951), (382, 953.5), (424, 950.5),
        (458, 944.5), (472, 936), (475.5, 922), (474.5, 896), (471, 870), (466.5, 846), (460.8, 818)], 240)
    n.zaliv(pol(s_), hexs(svet_s), kray=0.05, volna=0.05, pigm=1.0)
    n.zaliv(pol([(330, 818), (354, 818), (352, 951), (336, 947), (327.5, 926)]), hexs(ten_s), kray=0, a=0.75)
    q, nogi = vniz(q, n), nizhe(n, h, w)
    v = Sloi(w / K + 1, h / K + 1)
    v.liniya(pol(s_[::8]), 1.35, '#2b211d')
    v.liniya(pol(ruk[::8]), 1.1, '#4a2c2a')
    return sverhu(q, v), nogi


if __name__ == '__main__':
    kuda = sys.argv[2] if len(sys.argv) > 2 else S5
    for n, f in (('l_muzh', muzh), ('l_zhen', zhen)):
        q, nogi = f(np.asarray(Image.open(os.path.join(sys.argv[1], n + '.png'))).copy())
        for imya, r in ((n, q), (n + '_n', nogi)):
            Image.fromarray(r).save(os.path.join(kuda, imya + '.png'))
            print(imya, r.shape)
