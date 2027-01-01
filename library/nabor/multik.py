"""Картинка с телевизора (кот прыгает по островам, рисунок владельца) по слоям: фон без героев, белый кот, сосед, монета, сердечко.

python3 library/nabor/multik.py ПАПКА     слои в PNG и spisok.json; дальше library/nabor/upakovat.py ПАПКА/spisok.json --zanovo
Двигает их zhivoy/detali.js: multik() — мультик или игра, televizor() — телевизор с живым экраном."""

import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kontur as K
import pochinka as Q

X0, Y0, EW, EH = 56, 51, 1068, 624  # экран в слое sg_tv
OBLAKO = [
    (446, 456),
    (462, 452),
    (478, 449),
    (492, 444),
    (508, 441),
    (524, 441),
    (548, 436),
    (560, 458),
    (548, 481),
    (524, 480),
    (500, 477),
    (474, 474),
    (450, 470),
]


def myagko(f, m, s):
    """Размытое среднее только по точкам m."""
    w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
    return cv2.GaussianBlur(f * m[..., None], (0, 0), s) / np.maximum(w, 1e-5)[..., None], w


def vyrez(E, r, niz=None, dyr=()):
    """Предмет в толстом чёрном контуре: снаружи небо, край — по силе туши. r — рамка, niz — ниже этой черты ничего не брать."""
    x0, y0, x1, y1 = r
    f = E[y0:y1, x0:x1]
    L = f.mean(2)
    nebo = (L > 150) & (f[..., 2] - f[..., 0] > 22)
    z = np.pad((L > 118).astype(np.uint8), 1, constant_values=1)
    _, kk = cv2.connectedComponents(z, connectivity=4)
    kk = kk[1:-1, 1:-1]
    sn = kk == np.bincount(kk[nebo]).argmax()
    for x, y in dyr:
        sn |= kk == kk[y - y0, x - x0]
    if niz:
        sn[niz - y0 :] = True
    m = K.glavnoe(~sn, 0.2)
    sf, _ = myagko(f, cv2.erode(sn.astype(np.uint8), np.ones((9, 9))) > 0, 9)
    tu = np.float32([14, 12, 12])
    a = ((sf.mean(2) - L) / (sf.mean(2) - tu.mean())).clip(0, 1)
    ok = cv2.dilate(m.astype(np.uint8), np.ones((5, 5))) > 0
    vnutri = cv2.erode(m.astype(np.uint8), np.ones((3, 3))) > 0
    A = np.where(vnutri, 1.0, np.where(ok, a, 0))
    if niz:
        A[niz - y0 :] = 0
    o = np.where(vnutri[..., None], f, tu)
    ys, xs = np.nonzero(A > 0.02)
    p = (max(0, ys.min() - 3), ys.max() + 4, max(0, xs.min() - 3), xs.max() + 4)
    o = K.zalit(np.dstack([o, A]), A > 0.5)[p[0] : p[1], p[2] : p[3]]
    return np.dstack([o, A[p[0] : p[1], p[2] : p[3]] * 255]).round().clip(0, 255).astype(np.uint8), m


def nebom(E, M, kus):
    """Закрыть M небом: цвет — плавно от соседей, фактура — с чистого куска kus."""
    L = E.mean(2)
    chist = (
        cv2.erode(((L > 150) & (E[..., 2] - E[..., 0] > 30) & ~M).astype(np.uint8), np.ones((5, 5))) > 0
    )  # только голубое: без облаков и травы
    f, est = E.copy(), chist
    for s in (10, 24, 60, 160):
        n, w = myagko(f, est, s)
        q = M & ~est & (w > (0.12 if s < 160 else 0))
        f[q] = n[q]
        est = est | q
    f = np.where(M[..., None], myagko(f, est, 9)[0], f)
    x0, y0, x1, y1 = kus
    k = E[y0:y1, x0:x1] - cv2.GaussianBlur(E[y0:y1, x0:x1], (0, 0), 9)
    k = np.concatenate([np.concatenate([k, k[:, ::-1]], 1), np.concatenate([k[::-1], k[::-1, ::-1]], 1)])
    h, w = E.shape[:2]
    k = np.tile(k, (h // k.shape[0] + 1, w // k.shape[1] + 1, 1))[:h, :w]
    m = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 1.6)[..., None]
    return E * (1 - m) + (f + k) * m


def main():
    P = sys.argv[1]
    os.makedirs(P, exist_ok=True)
    tv = K.televizor(Q.sloy('sg_tv'))[..., :3].astype(np.float32)
    E = tv[Y0 : Y0 + EH, X0 : X0 + EW]

    def r(x0, y0, x1, y1):  # рамка в точках слоя sg_tv → в точках экрана
        return x0 - X0, y0 - Y0, x1 - X0, y1 - Y0

    S = {}
    S['sg_mu_kot'], kot = vyrez(E, r(364, 206, 690, 446))
    S['sg_mu_sosed'], sosed = vyrez(E, r(926, 294, 1110, 406), niz=397 - Y0)
    S['sg_mu_moneta'], mon = vyrez(E, r(712, 290, 794, 370))
    S['sg_mu_serdce'], ser = vyrez(E, r(112, 66, 212, 134))
    M = np.zeros(E.shape[:2], np.uint8)
    for (x0, y0, x1, y1), m in (
        (r(364, 206, 690, 446), kot),
        (r(926, 294, 1110, 406), sosed),
        (r(712, 290, 794, 370), mon),
        (r(112, 66, 212, 134), ser),
    ):
        M[y0:y1, x0:x1] |= m.astype(np.uint8)
    for q in ((796, 234, 874, 310), (890, 182, 968, 260), (512, 466, 598, 544), (224, 66, 318, 134), (330, 66, 424, 134)):
        x0, y0, x1, y1 = r(*q)
        M[y0:y1, x0:x1] |= vyrez(E, (x0, y0, x1, y1))[1].astype(np.uint8)
    M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    # край острова под соседом — соседний кусок того же края
    F = E.copy()
    x0, y0, x1, y1 = r(946, 392, 1100, 412)
    xs = np.r_[x0 - 190 : x0 - 20, x1 + 2 : x1 + 14]
    lin = np.polyfit(xs, [y0 + E[y0:y1, x].sum(1).argmin() for x in xs], 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    F[y0:y1, x0:x1] = cv2.remap(E, xx - 156, yy - np.float32(lin[0] * 156), cv2.INTER_LINEAR)
    M[y0 + 4 :, x0 - 10 : x1 + 10] = 0
    F = nebom(F, M > 0, r(424, 66, 590, 206))
    # облако, которое закрывала нижняя монета
    d = K.forma(EH, EW, K.krivaya(OBLAKO, zamk=True), 3)
    ob = cv2.GaussianBlur(F[440:472, 600:660], (0, 0), 0.1).reshape(-1, 3)
    m = K.st(d, -1.2, 1.2)[..., None]
    F = F * (1 - m) + (np.median(ob, 0) + K.zerno(EH, EW, 3, 0.5)) * m
    S['sg_mu_fon'] = np.dstack([F, np.full(F.shape[:2], 255.0)]).round().clip(0, 255).astype(np.uint8)
    for n, a in S.items():
        Image.fromarray(a).save(os.path.join(P, n + '.png'))
        print(n, a.shape[1], a.shape[0])
    json.dump([{'s': n, 'f': os.path.join(P, n + '.png')} for n in S], open(os.path.join(P, 'spisok.json'), 'w'), ensure_ascii=False)


if __name__ == '__main__':
    main()
