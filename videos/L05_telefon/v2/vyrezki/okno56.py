"""Окно с днём рождения (картинка владельца 056) — на живые части: головы друзей, ёжик, шарики и фон без них."""
import cv2
import numpy as np

S = '/home/user/Generator_Stickman/videos/L05_telefon/v2/sloi/'
Z, X0, Y0 = 2.7, 2140, 560
SLOI = {  # точки — по увеличенной сетке окна
    'lisa': [(75, 336), (130, 341), (187, 371), (206, 394), (268, 371), (281, 306), (322, 272), (354, 306), (374, 366), (376, 398), (414, 428), (436, 508), (474, 517), (483, 550), (467, 578), (444, 624), (402, 660), (330, 677), (240, 685), (148, 670), (90, 644), (101, 612), (73, 606), (94, 573), (96, 510), (76, 430), (68, 368)],
    'zayats': [(501, 121), (540, 105), (584, 127), (614, 188), (629, 292), (690, 283), (704, 290), (711, 188), (741, 131), (790, 103), (829, 127), (837, 180), (819, 262), (786, 320), (829, 368), (849, 453), (867, 490), (845, 543), (803, 590), (700, 611), (600, 600), (537, 574), (521, 547), (515, 518), (483, 490), (500, 465), (505, 398), (545, 335), (500, 250), (485, 180)],
    'enot': [(981, 221), (1010, 210), (1053, 226), (1087, 263), (1160, 255), (1233, 273), (1288, 240), (1337, 228), (1357, 248), (1357, 332), (1335, 380), (1350, 438), (1389, 468), (1375, 490), (1384, 510), (1355, 540), (1355, 556), (1282, 590), (1190, 610), (1080, 610), (997, 579), (976, 540), (926, 482), (917, 438), (946, 421), (985, 328), (975, 268)],
    'ezh': [(1335, 602), (1398, 595), (1450, 522), (1461, 456), (1491, 478), (1528, 430), (1590, 425), (1660, 440), (1656, 463), (1735, 476), (1766, 522), (1796, 558), (1821, 628), (1836, 717), (1812, 757), (1428, 757), (1376, 694), (1340, 652)],
}


def k_kart(p):
    return np.array([(X0 + x / Z, Y0 + y / Z) for x, y in p], np.float32)


im = cv2.imread(S + 'z_056.png', cv2.IMREAD_UNCHANGED)
if im.shape[2] == 3:
    im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
h, w = im.shape[:2]


def maska(p, rasch=0):
    m = np.zeros((h * 1, w * 1), np.uint8)
    cv2.fillPoly(m, [np.round(p * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    if rasch:
        m = cv2.dilate(m, np.ones((rasch * 2 + 1,) * 2, np.uint8))
    return m


sve = np.zeros((h, w), np.uint8)
for x, y in [(835, 548), (897, 540), (958, 540)]:
    cv2.ellipse(sve, (int(X0 + x / Z), int(Y0 + y / Z)), (9, 16), 0, 0, 360, 255, -1)
vse = np.maximum.reduce([sve] + [maska(k_kart(p), 2) for p in SLOI.values()])
vse[int(Y0 + 757 / Z):] = 0
bx0, by0, bx1, by1 = 2100, 370, 2890, 880
fon = im[by0:by1, bx0:bx1, :3].copy()
fon = cv2.inpaint(fon, (vse[by0:by1, bx0:bx1] > 8).astype(np.uint8) * 255, 7, cv2.INPAINT_TELEA)
# бумажная зернистость на залитом
rng = np.random.default_rng(5)
g = cv2.GaussianBlur(rng.normal(0, 1, fon.shape[:2]).astype(np.float32), (0, 0), 1.6)
g = g / g.std() * 2.6
k = cv2.GaussianBlur((vse[by0:by1, bx0:bx1] > 8).astype(np.float32), (0, 0), 2)
fon = np.clip(fon.astype(np.float32) + (g * k)[..., None], 0, 255).astype(np.uint8)
cv2.imwrite(S + 'o56_fon.png', fon)
print('o56_fon', fon.shape, 'на', bx0, by0)


def sloi(imya, m):
    m = cv2.GaussianBlur(m, (0, 0), .8)
    ys, xs = np.where(m > 3)
    a, b, c, d = xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3
    o = im[b:d, a:c].copy()
    o[..., 3] = m[b:d, a:c]
    cv2.imwrite(S + f'o56_{imya}.png', o)
    print(f'o56_{imya}', o.shape[1], o.shape[0], 'на', a, b)


for n, p in SLOI.items():
    m = maska(k_kart(p))
    m[int(Y0 + 757 / Z):] = 0
    sloi(n, m)

# рука человека с карандашом (057): отдельная часть, под ней — страница и свитер без неё
from koty6 import KARAND_, KISTI_  # noqa: E402

a = cv2.imread(S + 'z_057.png', cv2.IMREAD_UNCHANGED)
h, w = a.shape[:2]
m = np.maximum(maska(np.array(KISTI_['l'], np.float32)), maska(np.array(KARAND_, np.float32)))
m = cv2.dilate(m, np.ones((7, 7), np.uint8))  # тушь контура — вместе с рукой
bx0, by0, bx1, by1 = 2100, 1000, 2560, 1560
fon = a[by0:by1, bx0:bx1, :3].copy()
d = (cv2.dilate(m, np.ones((5, 5), np.uint8))[by0:by1, bx0:bx1] > 8).astype(np.uint8) * 255
fon = cv2.inpaint(fon, d, 5, cv2.INPAINT_TELEA)
cv2.imwrite(S + 'p57_fon.png', fon)
print('p57_fon', fon.shape, 'на', bx0, by0)
im = a
m = cv2.GaussianBlur(m, (0, 0), .8)
ys, xs = np.where(m > 3)
q = (xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3)
o = np.dstack([a[q[1]:q[3], q[0]:q[2], :3], m[q[1]:q[3], q[0]:q[2]]])
cv2.imwrite(S + 'p57_ruka.png', o)
print('p57_ruka', o.shape[1], o.shape[0], 'на', q[0], q[1])
