"""Кот со спины: голова отдельно от тела, чтобы он кивал. python3 spina5.py → sloi/sp_gol.png, sloi/sp_telo.png"""

import os

import cv2
import numpy as np

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = cv2.imread(os.path.join(D, '..', '..', 'L06_proba', 'v3', 'sloi', 'kot_spina.png'), cv2.IMREAD_UNCHANGED)
h, w = A.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
# белая щель между прядями — закрыть шерстью
m = np.zeros((h, w), np.uint8)
cv2.fillPoly(m, [np.array([[466, 744], [492, 744], [500, 790], [470, 792]])], 1)
dy = cv2.dilate(((A[..., :3].min(2) > 84) & (m > 0)).astype(np.uint8), np.ones((7, 7)))
A[..., :3] = cv2.inpaint(A[..., :3].copy(), dy, 5, cv2.INPAINT_TELEA)
A[..., 3][dy > 0] = 255
# нижний край головы: сразу под штрихами шерсти
L = np.array([[0, 790], [470, 802], [508, 803], [526, 801], [560, 811], [600, 819], [640, 825], [690, 829], [740, 830], [795, 828], [850, 824], [900, 817], [940, 812], [968, 806], [990, 804], [w, 790]], float)
y = np.interp(np.arange(w), L[:, 0], L[:, 1])[None]
G = A.copy()
G[..., 3] = (A[..., 3] * np.clip((y - yy) / 5 + 0.5, 0, 1)).astype(np.uint8)
_, lb, st, _ = cv2.connectedComponentsWithStats((G[..., 3] > 60).astype(np.uint8), connectivity=8)
i = 1 + st[1:, 4].argmax()
gol = cv2.dilate((lb == i).astype(np.uint8), np.ones((5, 5))) > 0
G[..., 3][~gol] = 0
# тело: всё, кроме головы; под головой — шея из той же шерсти со своим контуром
R = A.copy().astype(np.float32)
R[..., 3][gol & (yy < y - 3)] = 0
sh = cv2.GaussianBlur(np.roll(A[850:950, 560:930, :3], 0, 0)[::-1].astype(np.float32), (0, 0), 0.6)
P = np.array([[524, 802], [536, 786], [548, 764], [562, 738], [930, 738], [944, 764], [956, 786], [972, 802], [990, 840], [500, 840]])
nk = np.zeros((h, w), np.uint8)
cv2.fillPoly(nk, [P], 255, cv2.LINE_AA)
T = np.zeros((h, w, 3), np.float32)
T[738:838, 500:990] = cv2.resize(sh, (490, 100), interpolation=cv2.INTER_CUBIC)
T *= np.interp(yy, [738, 800, 838], [0.62, 0.7, 0.8])[..., None]
k = np.clip((y - yy) / 26 + 0.5, 0, 1)[..., None] * (nk[..., None] / 255)
a = np.maximum(R[..., 3:4], nk[..., None].astype(np.float32) * (yy < 838)[..., None])
R[..., :3] = np.where(R[..., 3:4] < 200, T, R[..., :3] * (1 - k) + T * k)
R[..., 3:4] = a
R = R.clip(0, 255).astype(np.uint8)
for q in ([[528, 800], [540, 782], [551, 760], [562, 736]], [[968, 800], [953, 782], [942, 760], [930, 736]]):
    cv2.polylines(R, [np.array(q)], False, (22, 20, 24, 255), 7, cv2.LINE_AA)
cv2.imwrite(os.path.join(D, 'sloi', 'sp_gol.png'), G)
cv2.imwrite(os.path.join(D, 'sloi', 'sp_telo.png'), R)


def na(c, im):
    a = im[..., 3:4] / 255
    return c * (1 - a) + im[..., :3] * a


def pov(gr, dy):
    M = cv2.getRotationMatrix2D((745, 800), gr, 1)
    M[1, 2] += dy
    return cv2.warpAffine(G, M, (w, h))


c = np.full((h, w, 3), (235, 235, 255), np.float32)
o1 = na(c, R)
O = [o1, na(c, G), na(o1, G), na(o1, pov(3, 4)), na(o1, pov(-3, -8))]
cv2.imwrite('/dev/shm/l5n/sp.jpg', cv2.resize(np.hstack(O), None, fx=0.32, fy=0.32, interpolation=cv2.INTER_AREA))
cv2.imwrite('/dev/shm/l5n/sp2.jpg', np.hstack([o[680:960, 420:1080] for o in O[2:]]))
