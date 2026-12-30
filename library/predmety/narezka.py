"""Набор вырезанных предметов первого канала: всё взято из рисунков владельца (library/cat/originals), ничего не перерисовано.
python3 library/predmety/narezka.py [имя …] — вырезать (все или названные); --list — только каталог и общий лист.
Край: SAM находит предмет, дальше контур по туши (scripts/long_stage.refine), белая кайма бумаги снимается."""

import glob
import os
import sys
import numpy as np
import cv2
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(R, 'library', 'predmety')
sys.path.insert(0, os.path.join(R, 'scripts'))
# имя: (картинка, рамка, точка на предмете, сплошной, что это)
P = {
    'noutbuk_levyi': ('ed4e01e1', (165, 640, 1000, 1020), (420, 800), 0, 'ноутбук, крышка влево'),
    'noutbuk_pravyi': ('3c3b4781', (715, 505, 1365, 865), (1150, 680), 0, 'ноутбук, крышка вправо'),
    'noutbuk_belyi_stol': ('5531c43c', (95, 535, 890, 905), (330, 700), 0, 'ноутбук на столе, лапка на крышке'),
    'telefon_lezhit': ('fe45b33b', (290, 880, 615, 985), (450, 930), 1, 'телефон лежит на столе'),
    'telefon_pered': ('a5207fa8', (600, 165, 990, 920), (800, 500), 1, 'телефон спереди, экран чёрный'),
    'kruzhka_lapka': ('fe45b33b', (75, 640, 385, 915), (200, 800), 0, 'белая кружка с лапкой'),
    'stakan_kofe': ('87b328fb', (250, 630, 435, 870), (340, 780), 1, 'стакан с крышкой'),
    'bumaga_smyataya': ('ed4e01e1', (1020, 855, 1235, 1005), (1130, 930), 1, 'смятая бумага'),
    'pismo': ('5531c43c', (1090, 800, 1480, 935), (1200, 880), 1, 'конверт с лапкой'),
    'kubok': ('83897867', (1070, 95, 1470, 500), (1270, 200), 1, 'золотой кубок'),
    'budilnik': ('f7c15e41', (58, 618, 352, 788), (100, 700), 1, 'будильник 6:00'),
    'kalendar': ('dd4f2f7e', (1095, 115, 1375, 445), (1220, 300), 1, 'отрывной календарь'),
    'klubok': ('54122419', (20, 655, 410, 1005), (250, 790), 0, 'клубок'),
    'mysh': ('c2e93a5b', (1155, 775, 1500, 925), (1280, 860), 0, 'мышка'),
    'myach': ('c2e93a5b', (1438, 600, 1628, 782), (1530, 690), 1, 'розовый мячик'),
    'popkorn': ('bac0a666', (935, 800, 1195, 1000), (1060, 920), 1, 'миска попкорна'),
    'banka': ('bac0a666', (1190, 775, 1330, 980), (1260, 880), 1, 'банка'),
    'chainik': ('27aed65d', (960, 105, 1380, 525), (1200, 400), 0, 'чайник'),
    'prihvatka': ('27aed65d', (65, 275, 260, 575), (140, 450), 0, 'прихватка'),
    'vedro': ('eab12b05', (52, 632, 348, 912), (200, 800), 0, 'ведро с водой'),
    'korzina': ('d575d0d4', (40, 655, 335, 920), (150, 850), 0, 'корзина с носком'),
    'stiralka': ('d575d0d4', (890, 235, 1480, 915), (1000, 850), 1, 'стиральная машина'),
    'lampa_kot': ('066d90c6', (1308, 430, 1592, 722), (1450, 590), 1, 'лампа-кот'),
    'cvetok_v_gorshke': ('19ef331d', (85, 478, 318, 752), (200, 700), 0, 'цветок в горшке'),
    'okno_den': ('19ef331d', (1010, 70, 1502, 722), (1250, 250), 1, 'окно днём, розовая занавеска'),
    'okno_noch': ('3929cffd', (925, 40, 1497, 708), (1200, 600), 1, 'окно ночью'),
    'okno_prazdnik': ('a556a019', (995, 30, 1492, 632), (1240, 150), 1, 'окно, внутри праздник'),
    'kartinka_luna': ('066d90c6', (575, 42, 825, 328), (700, 200), 1, 'картинка: луна'),
    'kartinka_kot': ('066d90c6', (840, 160, 1008, 352), (925, 290), 1, 'картинка: кот'),
    'kartinka_pole': ('3c3b4781', (915, 112, 1138, 378), (1030, 300), 1, 'картинка: поле'),
    'kartinka_lapka': ('3c3b4781', (1122, 190, 1302, 410), (1215, 300), 1, 'картинка: лапка'),
    'kartinka_zvezda': ('c2e93a5b', (720, 85, 902, 302), (810, 200), 1, 'картинка: звезда'),
    'televizor': ('4948f518', (1108, 198, 1668, 742), (1400, 500), 1, 'телевизор с игрой'),
    'miska': ('4948f518', (948, 805, 1152, 908), (1050, 860), 1, 'миска'),
    'serdce': ('13982999', (288, 275, 420, 412), (350, 330), 1, 'сердце'),
    'mozg': ('87b328fb', (508, 68, 682, 208), (590, 130), 1, 'мозг'),
    'iskra': ('87b328fb', (1118, 184, 1212, 302), (1165, 240), 1, 'жёлтая искра'),
    'galochka': ('efd6df9e', (630, 105, 740, 215), (660, 160), 1, 'зелёная галочка'),
    'shlagbaum': ('1bf43bd6', (738, 532, 1390, 938), (1290, 750), 1, 'шлагбаум'),
    'krasnaya_knopka': ('d2ad3e14', (770, 560, 1035, 735), (900, 690), 1, 'красная кнопка'),
}


def src(n):
    return glob.glob(os.path.join(R, 'library', 'cat', 'originals', f'*{n}*'))[0]


class Sam:
    def __init__(s):
        import onnxruntime as ort

        o = ort.SessionOptions()
        o.intra_op_num_threads = 4
        U = os.path.expanduser('~/.u2net/')
        s.e = ort.InferenceSession(U + 'sam_vit_b_01ec64.encoder.onnx', o)
        s.d = ort.InferenceSession(U + 'sam_vit_b_01ec64.decoder.onnx', o)
        s.c = {}

    def emb(s, p):
        if p in s.c:
            return s.c[p]
        a = np.array(Image.open(p).convert('RGB')).astype(np.float32)
        h, w = a.shape[:2]
        k = min(1024 / w, 684 / h)
        M = np.array([[k, 0, 0], [0, k, 0]], np.float32)
        b = cv2.warpAffine(a, M, (1024, 684), flags=cv2.INTER_LINEAR)
        s.c = {p: (s.e.run(None, {s.e.get_inputs()[0].name: b})[0], k, (h, w))}
        return s.c[p]

    def masks(s, p, box, pt):
        E, k, (h, w) = s.emb(p)
        pts = np.array([[*pt], [box[0], box[1]], [box[2], box[3]]], np.float32) * k
        pts = (pts[None]).astype(np.float32)
        lab = np.array([[1, 2, 3]], np.float32)
        m = s.d.run(
            None,
            {
                'image_embeddings': E,
                'point_coords': pts,
                'point_labels': lab,
                'mask_input': np.zeros((1, 1, 256, 256), np.float32),
                'has_mask_input': np.zeros(1, np.float32),
                'orig_im_size': np.array([684, 1024], np.float32),
            },
        )[0][0]
        return [
            (cv2.warpAffine(x, np.array([[1 / k, 0, 0], [0, 1 / k, 0]], np.float32), (w, h), flags=cv2.INTER_LINEAR) > 0).astype(np.uint8)
            for x in m
        ]


def x2(a):
    """увеличение вдвое той же нейросетью, что у длинных роликов"""
    import upscale

    return upscale.x2(a) if hasattr(upscale, 'x2') else cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)


# предмет стоял на цветном столе или полке: край — по внешней стороне чёрного контура; число — сколько px срезать с тёмного фона
STOL = {
    'noutbuk_levyi': 0,
    'noutbuk_pravyi': 0,
    'noutbuk_belyi_stol': 0,
    'telefon_lezhit': 1,
    'bumaga_smyataya': 0,
    'pismo': 0,
    'kubok': 0,
    'myach': 1,
    'popkorn': 1,
    'banka': 1,
    'lampa_kot': 0,
    'chainik': 0,
    'kruzhka_lapka': 0,
    'krasnaya_knopka': 0,
    'budilnik': 0,
    'miska': 0,
    'korzina': 0,
}
TOCHKI = {
    'kruzhka_lapka': [(200, 800), (372, 760)],
    'korzina': [(150, 850), (228, 800)],
    'kubok': [(1270, 200), (1260, 475), (1090, 170), (1450, 170)],
    'chainik': [(1200, 400), (1180, 120), (1000, 310)],
    'lampa_kot': [(1450, 590), (1450, 680)],
    'noutbuk_levyi': [(420, 800), (900, 930)],
    'noutbuk_pravyi': [(1150, 680), (800, 825)],
    'noutbuk_belyi_stol': [(330, 700), (780, 850)],
    'krasnaya_knopka': [(900, 690), (900, 600)],
}


def el(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def po_konturu(img, m, srez, z=8):
    L = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32)
    t = (L[..., 0] < 96).astype(np.uint8)
    m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2) > 0.5).astype(np.uint8)
    zona = cv2.dilate(m, el(z))
    yadro = cv2.erode(m, el(5))
    tz = cv2.morphologyEx(t, cv2.MORPH_CLOSE, el(3))
    put = ((1 - tz) & (1 - yadro)).astype(np.uint8)
    put[zona == 0] = 1
    n, lab = cv2.connectedComponents(put, connectivity=4)
    v = np.unique(lab[zona == 0])
    von = np.isin(lab, v[v > 0])
    o = ((~von) & (zona > 0)).astype(np.uint8)
    o = cv2.morphologyEx(o, cv2.MORPH_OPEN, el(3)) | yadro
    if srez:
        o = cv2.erode(o, el(srez))
    n, lab, st, _ = cv2.connectedComponentsWithStats(o, 8)
    if n > 1:
        o = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    return cv2.GaussianBlur(o.astype(np.float32), (0, 0), 0.8)


# чистка края после вырезания, координаты — в самой вырезке: 'sim' — обе половины одинаковые, 'otkr' — срезать хвостики тоньше 2r,
# 'ell' — круг,
# 'pr' — листок на скотче, 'proch' — убрать всё внутри фигур, 'niz' — отрезать низ по линии и обвести тушью
CHIST = {
    'stakan_kofe': dict(sim=1, otkr=3, proch=[[(-5, 190), (27.6, 190), (30.6, 210), (33, 226), (20, 236), (-5, 236)]]),
    'banka': dict(sim=1, otkr=5),
    'miska': dict(sim=1, otkr=3),
    'myach': dict(ell=1),
    'popkorn': dict(otkr=4, proch=[[(257.5, 60), (270, 60), (270, 112), (252, 112), (255, 100)]]),
    'kruzhka_lapka': dict(otkr=8),
    'kartinka_lapka': dict(pr=1),
    'kartinka_kot': dict(pr=1),
    'kartinka_pole': dict(pr=1),
    'krasnaya_knopka': dict(
        proch=[
            [(251.5, 56), (270, 56), (270, 126), (251.5, 126)],
            [
                (-5, 121.5),
                (20, 123.5),
                (60, 128),
                (100, 132),
                (124, 134.5),
                (134, 134.5),
                (170, 130.5),
                (210, 126),
                (240, 122.5),
                (251, 120.5),
                (265, 120),
                (265, 150),
                (-5, 150),
            ],
            [(-5, 50), (3.4, 60), (3.4, 118), (-5, 118)],
        ]
    ),
    'korzina': dict(
        proch=[
            [
                (228, 20),
                (236, 35),
                (262, 37.5),
                (278, 41.5),
                (288, 47.5),
                (293.5, 57),
                (291.5, 68),
                (285.5, 76),
                (285.5, 92),
                (283, 101),
                (283.5, 111),
                (281, 122),
                (281, 134),
                (279, 146),
                (278.5, 153),
                (276, 165),
                (315, 165),
                (315, 20),
            ]
        ],
        otkr=2,
    ),
    'kalendar': dict(
        proch=[
            [
                (253.5, 90),
                (254.5, 200),
                (255, 260),
                (256, 309),
                (256, 311.5),
                (200, 315),
                (120, 318.5),
                (60, 319),
                (33, 319),
                (20, 325),
                (20, 345),
                (275, 345),
                (275, 90),
            ]
        ]
    ),
    'chainik': dict(
        niz=[
            (76, 397),
            (83, 404),
            (92, 406.5),
            (101, 402),
            (120, 397.5),
            (160, 393.5),
            (200, 391.5),
            (260, 389.5),
            (300, 389.5),
            (340, 391.5),
            (380, 395.5),
            (397, 399),
            (409, 392),
            (417, 378),
        ]
    ),
}


def chist(n, im):
    C = CHIST.get(n)
    if not C:
        return im
    a = np.array(im).astype(np.float32)
    A = a[..., 3] / 255
    h, w = A.shape
    k = 8

    def fig(F):
        q = np.zeros((h * k, w * k), np.uint8)
        cv2.fillPoly(q, [np.round(np.array(F, np.float32) * k).astype(np.int32)], 255)
        return cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

    def glavn(m):
        n_, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
        return (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)

    for F in C.get('proch', []):
        A = A * (1 - fig(F))
    if 'niz' in C:
        L = C['niz']
        A = A * (1 - fig([*L, (w + 20, L[-1][1]), (w + 20, h + 20), (-20, h + 20), (-20, L[0][1])]))
        q = np.zeros((h * k, w * k), np.uint8)
        P = np.array(L[1:-1])
        t = np.linspace(0, 1, 120)
        s_ = np.linspace(0, 1, len(P))
        X = np.interp(t, s_, P[:, 0])
        Y = cv2.GaussianBlur(np.interp(t, s_, P[:, 1])[None].astype(np.float32), (0, 0), 2, borderType=cv2.BORDER_REPLICATE)[0]
        cv2.polylines(q, [np.round(np.c_[X, Y - 1.2] * k).astype(np.int32)], False, 255, int(3.6 * k), cv2.LINE_AA)
        t_ = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        a[..., :3] = a[..., :3] * (1 - t_[..., None]) + np.array([34, 30, 30], np.float32) * t_[..., None]
        A = np.maximum(A, t_)
    if C.get('sim'):
        m = glavn(cv2.morphologyEx((A > 0.5).astype(np.uint8), cv2.MORPH_OPEN, el(6)))
        xs = [(r.min() + r.max()) / 2 for r in (np.where(q)[0] for q in m[int(h * 0.12) : int(h * 0.88)]) if len(r)]
        c = float(np.median(xs))
        A = np.minimum(
            A, cv2.warpAffine(A, np.array([[-1, 0, 2 * c], [0, 1, 0]], np.float32), (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
        )
    if C.get('otkr'):
        B = np.pad((A > 0.5).astype(np.uint8), 12)
        m = glavn(cv2.morphologyEx(B, cv2.MORPH_OPEN, el(C['otkr'])))[12:-12, 12:-12]
        A = np.minimum(A, np.clip(cv2.GaussianBlur(cv2.dilate(m, el(1)).astype(np.float32), (0, 0), 0.7) * 1.15, 0, 1))
    if C.get('ell'):
        m = glavn(cv2.morphologyEx((A > 0.5).astype(np.uint8), cv2.MORPH_OPEN, el(20)))
        f = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)
        (x, y), (d1, d2), u = cv2.fitEllipse(f)
        q = np.zeros((h * k, w * k), np.uint8)
        cv2.ellipse(q, ((x * k + k / 2, y * k + k / 2), ((d1 - 1) * k, (d2 - 1) * k), u), 255, -1)
        A = np.minimum(cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, np.maximum(A, cv2.dilate(A, el(2))))
    if C.get('pr'):
        B = np.pad((A > 0.5).astype(np.uint8), 30)
        m = glavn(cv2.morphologyEx(B, cv2.MORPH_OPEN, el(24)))[30:-30, 30:-30]
        f = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)
        R4 = cv2.boxPoints(cv2.minAreaRect(f))
        G = np.concatenate(
            [g[:, 0] for g in cv2.findContours((A > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]]
        ).astype(np.float32)
        cn = R4.mean(0)
        L = []
        for i in range(4):  # каждая сторона — прямая по большинству точек края, прилипшее сбоку не в счёт
            p, q = R4[i], R4[(i + 1) % 4]
            e = (q - p) / np.hypot(*(q - p))
            nn = np.array([-e[1], e[0]])
            nn *= np.sign((p - cn) @ nn)
            t = (G - p) @ e / np.hypot(*(q - p))
            o = (G - p) @ nn
            S_ = G[(t > 0.12) & (t < 0.88) & (np.abs(o) < 11)]
            vx, vy, x0, y0 = cv2.fitLine(S_, cv2.DIST_WELSCH, 0, 0.01, 0.01).ravel()
            v = np.array([vx, vy])
            n2 = np.array([-vy, vx])
            n2 *= np.sign((np.array([x0, y0]) - cn) @ n2)
            L.append((n2, (np.array([x0, y0]) @ n2) + 0.9))
        R4 = np.array([np.linalg.solve(np.array([L[i - 1][0], L[i][0]]), np.array([L[i - 1][1], L[i][1]])) for i in range(4)], np.float32)
        q = fig(R4 + 0.5)
        R5 = R4[np.argsort(R4[:, 1])]
        v = (R5[0] + R5[1]) / 2
        yy, xx = np.mgrid[:h, :w]
        sk = (np.hypot(xx - v[0], yy - v[1]) < w * 0.2).astype(np.float32)
        A = np.minimum(A, np.maximum(q, sk))
    a[..., 3] = np.clip(A, 0, 1) * 255
    im = Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8), 'RGBA')
    b = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    return im.crop(b)


def odin(S, n):
    import long_stage as LS

    pic, box, pt, solid, _ = P[n]
    p = src(pic)
    img = np.array(Image.open(p).convert('RGB'))
    if n in STOL:
        M = [LS.pick_mask(S.masks(p, box, q), box) for q in TOCHKI.get(n, [pt])]
        m = np.max(M, 0)
        b = np.zeros_like(m)
        b[max(0, box[1] - 2) : box[3] + 2, max(0, box[0] - 2) : box[2] + 2] = 1
        A = po_konturu(img, m & b, STOL[n])
    else:
        A = LS.refine(img.astype(np.float32), LS.pick_mask(S.masks(p, box, pt), box), solid=bool(solid))
    x0, y0, x1, y1 = [int(v) for v in box]
    x0 = max(0, x0 - 14)
    y0 = max(0, y0 - 14)
    x1 = min(img.shape[1], x1 + 14)
    y1 = min(img.shape[0], y1 + 14)
    a = np.clip(A[y0:y1, x0:x1], 0, 1)
    c = img[y0:y1, x0:x1].astype(np.float32)
    c = np.clip((c - (1 - a[..., None]) * 250) / np.maximum(a[..., None], 0.25), 0, 255)
    im = Image.fromarray(np.dstack([c, a * 255]).astype(np.uint8), 'RGBA')
    b = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    im = chist(n, im.crop(b))
    im.save(os.path.join(D, n + '.png'))
    return im.size


if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--list' not in sys.argv:
        S = Sam()
        for n in sorted(A or P, key=lambda k: P[k][0]):
            print(n, *odin(S, n), flush=True)
    import svoi  # каталог и лист общие на обе половины набора, собирает их svoi.py

    print(*svoi.katalog())
