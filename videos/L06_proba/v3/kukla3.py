"""Кот из жёстких деталей: зрачки отдельно, лапа с кружкой отдельно. Рисунок нигде не гнётся — детали едут целиком."""

import os, sys, json, subprocess
import numpy as np, cv2
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(D, 'sloi')
R = lambda n: np.array(Image.open(os.path.join(S, n + '.png')).convert('RGBA'))


def W(n, a):
    Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(
        os.path.join(S, n + '.png'), compress_level=3
    )
    print(n, a.shape[1], a.shape[0], flush=True)


POZ = json.loads(
    subprocess.run(
        ['node', '-e', "console.log(JSON.stringify(require('./v2/pozy.js')))"],
        cwd=os.path.join(D, '..'),
        capture_output=True,
        text=True,
    ).stdout
)
lab = lambda a: cv2.cvtColor(a[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def el(sh, x, y, rx, ry, r=0):
    m = np.zeros(sh, np.uint8)
    cv2.ellipse(
        m,
        (int(x * 16), int(y * 16)),
        (int(rx * 16), int(ry * 16)),
        np.degrees(r),
        0,
        360,
        255,
        -1,
        cv2.LINE_AA,
        4,
    )
    return m


GL = {}
TU_ = (24, 19, 18)


def fit(P):
    """эллипс по точкам: центр, полуоси вдоль x и y, поворот"""
    (x, y), (d1, d2), g = cv2.fitEllipseDirect(P.astype(np.float32))
    rx, ry, t = d1 / 2, d2 / 2, np.radians(g)
    while t > np.pi / 4:
        t -= np.pi / 2
        rx, ry = ry, rx
    while t < -np.pi / 4:
        t += np.pi / 2
        rx, ry = ry, rx
    return [float(v) for v in (x, y, rx, ry, t)]


def zrachki(n):
    """<поза>_bz — глаза без зрачков (обводка глаза цела), zr_<поза> — целые зрачки с бликом; овалы глаз — в zrachki.json"""
    a = R(n)
    h, w = a.shape[:2]
    L = lab(a)
    C = np.hypot(L[..., 1], L[..., 2])
    b = a.copy()
    z = np.zeros_like(a)
    GL[n] = []
    kr = np.ones((3, 3), np.uint8)
    yy, xx = np.mgrid[:h, :w]
    for x, y, rx, ry, r, *o in POZ[n]['glaza']:
        big = el((h, w), x, y, rx * 1.12, ry * 1.12, r) > 128
        ir = ((C > 38) & (L[..., 0] > 52) & big).astype(np.uint8)
        ir = cv2.morphologyEx(ir, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        k, lb, s, _ = cv2.connectedComponentsWithStats(ir, 8)
        ir = (lb == 1 + np.argmax(s[1:, 4])).astype(np.uint8)
        # зрачок: тёмное внутри глаза; его края, где они видны на зелёном, дают целый овал
        vn = el((h, w), x, y, rx * 0.86, ry * 0.86, r) > 128
        t = ((L[..., 0] < 46) & (C < 26) & vn).astype(np.uint8)
        t = cv2.morphologyEx(t, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
        k, lb, s, _ = cv2.connectedComponentsWithStats(t, 8)
        zr = (lb == 1 + np.argmax(s[1:, 4])).astype(np.uint8)
        # белок-радужка: край зелёного, где рядом нет зрачка
        c = max(
            cv2.findContours(ir, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len
        )[:, 0]
        bl = cv2.distanceTransform(1 - zr, cv2.DIST_L2, 5)
        d = np.hypot((c[:, 0] - x) / rx, (c[:, 1] - y) / ry)
        P = c[(bl[c[:, 1], c[:, 0]] > 16) & (d > 0.8)]
        E = fit(P)
        GL[n].append([round(v, 2) for v in E])
        ex, ey, ea, eb, et = E
        c = max(
            cv2.findContours(zr, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len
        )[:, 0]
        q = cv2.distanceTransform(1 - ir, cv2.DIST_L2, 5)
        nr = el((h, w), ex, ey, ea - 9, eb - 9, et) > 128
        P = c[(q[c[:, 1], c[:, 0]] < 7) & nr[c[:, 1], c[:, 0]]]
        Z = fit(P)
        print(
            ' ',
            n,
            'глаз',
            GL[n][-1],
            'зрачок',
            [round(v, 1) for v in Z],
            'точек',
            len(P),
        )
        px, py, pa, pb, pt = Z
        m = el((h, w), px, py, pa + 1.5, pb + 1.5, pt)
        bk = (
            (L[..., 0] > 74)
            & (C < 20)
            & (el((h, w), px, py, pa + 34, pb + 34, pt) > 128)
            & (el((h, w), x, y, rx * 1.02, ry * 1.02, r) > 128)
        ).astype(np.uint8)
        k, lb, s, _ = cv2.connectedComponentsWithStats(bk, 8)
        bk = (lb == 1 + np.argmax(s[1:, 4])).astype(np.uint8)
        bk = cv2.dilate(bk, np.ones((5, 5), np.uint8))
        m = cv2.GaussianBlur(np.maximum(m, bk * 255), (0, 0), 1.1)
        vnutri = el((h, w), ex, ey, ea - 1, eb - 1, et).astype(np.float32) / 255
        # радужка под зрачком: цвет соседей с тем же зерном
        x0, y0, x1, y1 = (
            int(ex - ea * 1.2),
            int(ey - eb * 1.2),
            int(ex + ea * 1.2),
            int(ey + eb * 1.2),
        )
        sl = np.s_[y0:y1, x0:x1]
        shir = cv2.dilate(
            ((m > 12) | (zr > 0)).astype(np.uint8), np.ones((11, 11), np.uint8)
        )[sl]
        rad = (
            (ir[sl] > 0)
            & (shir == 0)
            & (el((h, w), ex, ey, ea * 0.95, eb * 0.95, et)[sl] > 128)
        )
        Y, X = yy[sl], xx[sl]
        A = np.stack([np.ones(rad.sum()), X[rad] - ex, Y[rad] - ey], 1)
        cr = b[sl][..., :3].astype(np.float32)
        f = np.zeros(cr.shape, np.float32)
        for j in range(3):
            v = np.linalg.lstsq(A, cr[..., j][rad].astype(np.float64), rcond=None)[0]
            f[..., j] = v[0] + v[1] * (X - ex) + v[2] * (Y - ey)
        g = (cr.mean(2) / np.maximum(f.mean(2), 1))[rad]
        nz = cv2.GaussianBlur(
            np.random.default_rng(3).standard_normal(rad.shape).astype(np.float32),
            (0, 0),
            2.2,
        )
        zer = 1 + nz / nz.std() * min(0.02, float(g.std()) * 0.45)
        otn = np.where(rad, cr.mean(2) / np.maximum(f.mean(2), 1), 0).astype(np.float32)
        nado = np.ones(rad.shape, bool)
        for sx, sy, ob in ((-1, -1, 0), (1, -1, 0), (-1, 1, 0), (1, -1, 1), (-1, 1, 1)):
            U_, V = (
                (sx * (X - ex), sy * (Y - ey))
                if not ob
                else (sx * (Y - ey), sy * (X - ex))
            )
            mx, my = (U_ + ex - x0).astype(np.float32), (V + ey - y0).astype(np.float32)
            v = cv2.remap(otn, mx, my, cv2.INTER_LINEAR)
            ok = (
                cv2.remap(rad.astype(np.float32), mx, my, cv2.INTER_LINEAR) > 0.99
            ) & nado
            zer = np.where(ok, v, zer)
            nado &= ~ok
        f *= zer[..., None]
        k_ = (cv2.GaussianBlur(shir.astype(np.float32), (0, 0), 1.6) * vnutri[sl])[
            ..., None
        ]
        b[sl][..., :3] = np.clip(cr * (1 - k_) + f * k_, 0, 255).round()
        za = (bk > 0) & (vnutri < 0.5)
        b[za, :3] = TU_
        # сам зрачок: где он прятался за краем глаза — та же чернота
        s_ = zr[..., None] > 0
        tm = a[..., :3][zr > 0].astype(np.float32)
        bla = (L[..., 0] > 80) & (C < 14) & (m > 128)
        cz = np.where(
            s_ | bla[..., None], a[..., :3].astype(np.float32), np.median(tm, 0)
        )
        ob = cv2.dilate(bla.astype(np.uint8), np.ones((7, 7), np.uint8))[..., None] > 0
        cz = np.where(ob, a[..., :3], cz)
        q = m > 0
        z[q, :3] = np.clip(cz[q], 0, 255).round()
        z[q, 3] = np.maximum(z[q, 3], m[q])
    W(n + '_bz', b)
    W('zr_' + n, z)
    return b, z


def shers(a, m, ot, seed=1):
    """закрыть место шерстью: берём ровный кусок ot=(x0,y0,x1,y1) этого же кота"""
    x0, y0, x1, y1 = ot
    k = a[y0:y1, x0:x1, :3].astype(np.float32)
    k = np.concatenate([k, k[::-1]], 0)
    k = np.concatenate([k, k[:, ::-1]], 1)
    h, w = a.shape[:2]
    t = np.tile(k, (h // k.shape[0] + 1, w // k.shape[1] + 1, 1))[:h, :w]
    q = np.clip(m, 0, 1)[..., None]
    a[..., :3] = (a[..., :3] * (1 - q) + t * q).round()
    a[..., 3] = np.maximum(a[..., 3], np.clip(m, 0, 1) * 255)
    return a


def pol(sh, P, z=1.5):
    m = np.zeros(sh, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(P) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), z)


def led():
    a = R('kot_led')
    h, w = a.shape[:2]
    A = a[..., 3].astype(np.float32) / 255
    # лапа с кружкой: от плеча до верха; у плеча край растушёван — чёрное на чёрном
    RUKA = [
        (1116, 338),
        (1160, 150),
        (1230, 96),
        (1360, 96),
        (1500, 170),
        (1500, 236),
        (1600, 250),
        (1658, 380),
        (1658, 520),
        (1560, 900),
        (1440, 1080),
        (1330, 1200),
        (1262, 1196),
        (1150, 1100),
        (1120, 980),
        (1160, 872),
        (1212, 842),
        (1262, 794),
        (1318, 728),
        (1352, 668),
        (1340, 658),
        (1300, 659),
        (1265, 655),
        (1240, 650.5),
        (1222, 646.5),
        (1205, 640.5),
        (1183, 632.5),
        (1167, 624.5),
        (1154, 616.5),
        (1143, 607.5),
        (1135, 600),
        (1127, 590),
        (1124, 580),
        (1126, 560),
        (1129, 540),
        (1130, 526),
        (1124, 526),
        (1119.5, 550),
        (1116, 570),
        (1112, 581),
        (1108.5, 562),
        (1109, 545),
        (1110, 520),
        (1110, 490),
        (1106, 481),
        (1097, 470),
        (1095, 460),
        (1096, 440),
        (1098, 420),
        (1102, 400),
        (1108, 380),
        (1111, 360),
    ]
    m = pol((h, w), RUKA, 0.7)
    yy, xx = np.mgrid[:h, :w]
    pl = np.hypot(xx - 1190, yy - 1010)
    r = a.copy()
    PER = [
        (1040, 1040),
        (1064, 985),
        (1100, 945),
        (1160, 930),
        (1300, 934),
        (1352, 962),
        (1352, 1040),
        (1318, 1086),
        (1262, 1114),
        (1202, 1122),
        (1120, 1130),
        (1040, 1110),
    ]
    r = shers(
        r,
        pol(
            (h, w),
            [
                (1090, 960),
                (1170, 925),
                (1310, 925),
                (1362, 962),
                (1360, 1040),
                (1318, 1096),
                (1200, 1130),
                (1100, 1110),
            ],
            6,
        )
        * (A > 0.9)
        * m,
        (1330, 760, 1450, 900),
    )
    rm = m * A * np.clip((pl - 40) / 70, 0, 1)
    r[..., 3] = (rm * 255).round()
    Lr = lab(r)
    dy = (
        (Lr[..., 0] > 84)
        & (np.hypot(Lr[..., 1], Lr[..., 2]) < 9)
        & (xx > 1478)
        & (xx < 1552)
        & (yy > 290)
        & (yy < 400)
    ).astype(np.uint8)
    dy = cv2.GaussianBlur(
        cv2.dilate(dy, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8
    )
    r[..., 3] = (r[..., 3] * (1 - dy)).round()
    # тело: лапы с кружкой нет, у плеча остаётся короткий обрубок под ней; глаз, щека и полоска целы
    b = a.copy()
    ob = cv2.erode((A > 0.5).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(
        np.float32
    )
    ob = cv2.GaussianBlur(ob, (0, 0), 2) * np.clip((215 - pl) / 40, 0, 1)
    ub = m * (1 - ob)
    b[..., 3] = (A * (1 - ub) * 255).round()
    lico = pol(
        (h, w),
        [
            (1085, 392),
            (1128, 386),
            (1168, 436),
            (1206, 520),
            (1232, 600),
            (1252, 664),
            (1150, 700),
            (1085, 640),
        ],
        4,
    )
    t = shers(b.copy(), lico, (720, 380, 960, 480))
    sv = float(b[410:500, 1052:1088, :3].mean() / t[410:600, 1110:1180, :3].mean())
    q = (lico * np.clip((xx - 1062) / 24, 0, 1))[..., None]
    b[..., :3] = (b[..., :3] * (1 - q) + t[..., :3] * sv * q).round()
    b[..., 3] = np.maximum(b[..., 3], (lico * 255).round())
    # правый бок головы, который был за кружкой: чёткий край тушью с клочками шерсти
    E = np.array(
        [
            (1090, 384),
            (1114, 390),
            (1141, 404),
            (1164, 428),
            (1184, 462),
            (1201, 502),
            (1215, 542),
            (1227, 582),
            (1239, 622),
            (1252, 664),
        ],
        np.float32,
    )
    t_ = np.linspace(0, 1, 320)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(E, axis=0).T))])
    d /= d[-1]
    Q = np.stack(
        [
            cv2.GaussianBlur(
                np.pad(np.interp(t_, d, E[:, j]), 40, 'reflect', reflect_type='odd')[
                    :, None
                ].astype(np.float32),
                (1, 41),
                9,
            )[40:-40, 0]
            for j in (0, 1)
        ],
        1,
    )
    g = np.gradient(Q, axis=0)
    g /= np.hypot(*g.T)[:, None]
    N = np.stack([g[:, 1], -g[:, 0]], 1)
    r_ = np.random.default_rng(11)
    gu = np.interp(np.arange(320), np.arange(0, 320, 16), r_.uniform(4.5, 7.5, 20))
    sh = lambda q: np.round(np.array(q) * 16).astype(np.int32)
    k = np.zeros((h, w), np.uint8)
    t2 = np.zeros((h, w), np.uint8)
    cv2.fillPoly(
        k,
        [sh(list(Q + N * gu[:, None] * 0.5) + list(Q - N * gu[:, None] * 0.5)[::-1])],
        255,
        cv2.LINE_AA,
        4,
    )
    i = 14
    while i < 300:
        L_ = r_.uniform(24, 46)
        na = g[i] * L_ * 0.86 + N[i] * L_ * r_.uniform(0.34, 0.6)
        p0 = Q[i] - g[i] * 13
        p1 = Q[i] + g[i] * 9
        e = Q[i] + na
        cv2.fillPoly(
            k,
            [sh([p0 - N[i] * 3, p0 + N[i] * 3, e, p1 - N[i] * 2])],
            255,
            cv2.LINE_AA,
            4,
        )
        cv2.fillPoly(
            t2,
            [
                sh(
                    [
                        p0 - N[i] * 6 + g[i] * 7,
                        Q[i] + na * 0.66,
                        p1 - N[i] * 7 - g[i] * 1,
                    ]
                )
            ],
            255,
            cv2.LINE_AA,
            4,
        )
        i += int(r_.uniform(20, 44))
    vne = pol(
        (h, w), [*Q[::4], (1262, 700), (1330, 700), (1330, 360), (1090, 340)], 0.6
    )
    zona = pol(
        (h, w),
        [
            (1108, 386),
            (1124, 366),
            (1340, 340),
            (1340, 690),
            (1256, 690),
            (1230, 664),
            (1080, 560),
            (1092, 400),
        ],
        0.6,
    )
    K_ = np.maximum(k.astype(np.float32), 0) / 255
    t2 = t2.astype(np.float32) / 255
    K_ = K_ * (1 - t2)
    o = b[..., 3].astype(np.float32) / 255
    vn = pol((h, w), [*Q[::4], (1190, 690), (1080, 640), (1070, 480)], 0.6)
    b = shers(b, np.zeros((h, w), np.float32), (720, 380, 960, 480))
    vo = (vn * np.clip((xx - 1100) / 20, 0, 1))[..., None]
    f = shers(b.copy(), np.ones((h, w), np.float32), (720, 380, 960, 480))[..., :3] * sv
    b[..., :3] = (b[..., :3] * (1 - vo) + f * vo).round()
    o = np.maximum(o, vn)
    o = np.where(zona > 0.5, np.minimum(o, 1 - vne), o)
    o = np.maximum(o, np.maximum(K_, t2) * zona)
    b[..., :3] = (b[..., :3] * (1 - t2[..., None]) + f * t2[..., None]).round()
    b[..., :3] = (
        b[..., :3] * (1 - K_[..., None]) + np.array(TU_, np.float32) * K_[..., None]
    ).round()
    b[..., 3] = (o * 255).round()
    # правый глаз: недостающая часть — от левого, чуть меньше и повёрнута
    k, al = 0.868, np.radians(3.2)
    M = np.array(
        [[k * np.cos(al), -k * np.sin(al), 0], [k * np.sin(al), k * np.cos(al), 0]],
        np.float32,
    )
    M[:, 2] = np.array([1048.0, 604.0]) - M[:, :2] @ np.array([722.0, 703.0])
    g = cv2.warpAffine(a[..., :3], M, (w, h), flags=cv2.INTER_CUBIC)
    gm = (
        cv2.warpAffine(
            (
                pol(
                    (h, w),
                    [
                        (576, 690),
                        (700, 640),
                        (838, 590),
                        (852, 650),
                        (846, 720),
                        (800, 790),
                        (720, 816),
                        (640, 790),
                        (588, 735),
                    ],
                    3,
                )
                * 255
            ),
            M,
            (w, h),
        )
        / 255
    )
    q = np.clip(gm, 0, 1)[..., None]
    b[..., :3] = (b[..., :3] * (1 - q) + g * q).round()
    # полоска под кружкой: копия нижней
    dx, dy = 22, -50
    pm = pol((h, w), [(1130, 688), (1226, 696), (1222, 734), (1130, 722)], 1.2)
    sm = np.roll(pm, (dy, dx), (0, 1))
    sc = np.roll(a[..., :3], (dy, dx), (0, 1))
    q = (sm * (yy < 672))[..., None]
    b[..., :3] = (b[..., :3] * (1 - q) + sc * q).round()
    # спереди: щека и вторая лапа — они ближе поднятой лапы
    p = a.copy()
    pm = np.maximum(
        pol((h, w), PER, 2),
        pol(
            (h, w),
            [
                (1120, 700),
                (1268, 664),
                (1262, 740),
                (1222, 836),
                (1170, 862),
                (1120, 840),
            ],
            3,
        ),
    )
    p[..., 3] = (A * pm * 255).round()
    W('led_telo', b)
    W('led_ruka', r)
    W('led_pered', p)
    return b, r, p


def lapa():
    """большая лапа для «глазами телефона»: чёткий край с шерстью тушью вместо мягкой растушёвки"""
    a = R('lapa_bol')
    h, w = a.shape[:2]
    P = np.array(
        [
            (92, 1100),
            (74, 1020),
            (56, 950),
            (44, 880),
            (46, 800),
            (62, 740),
            (86, 682),
            (112, 622),
            (142, 572),
            (156, 520),
            (168, 450),
            (184, 380),
            (200, 310),
            (212, 246),
            (232, 186),
            (262, 134),
            (302, 92),
            (352, 62),
            (412, 44),
            (470, 41),
            (540, 51),
            (592, 72),
            (634, 102),
            (672, 154),
            (704, 206),
            (740, 264),
            (792, 316),
            (834, 376),
            (884, 444),
            (938, 494),
            (984, 544),
            (1014, 594),
            (1040, 652),
            (1066, 694),
            (1092, 744),
            (1110, 802),
            (1116, 862),
            (1111, 922),
            (1094, 984),
            (1072, 1030),
            (1046, 1100),
        ],
        np.float32,
    )
    t = np.linspace(0, 1, 900)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    d /= d[-1]
    Q = np.stack([np.interp(t, d, P[:, j]) for j in (0, 1)], 1).astype(np.float32)
    Q = np.stack(
        [
            cv2.GaussianBlur(
                np.pad(Q[:, j], 40, 'reflect', reflect_type='odd')[:, None].astype(
                    np.float32
                ),
                (1, 61),
                13,
            )[40:-40, 0]
            for j in (0, 1)
        ],
        1,
    )
    m = np.zeros((h, w), np.uint8)
    k = np.zeros((h, w), np.uint8)
    sh = lambda q: np.round(np.array(q) * 16).astype(np.int32)
    cv2.fillPoly(m, [sh(Q)], 255, cv2.LINE_AA, 4)
    r = np.random.default_rng(5)
    g = np.gradient(Q, axis=0)
    g /= np.hypot(*g.T)[:, None]
    N = np.stack([g[:, 1], -g[:, 0]], 1)
    # контур: штрих с нажимом, через каждые 30–60 точек — клочок шерсти, лежит вниз по лапе
    gu = np.interp(np.arange(900), np.arange(0, 900, 18), r.uniform(5, 9.5, 50))
    L = []
    Rr = []
    for i in range(900):
        L.append(Q[i] + N[i] * gu[i] * 0.5)
        Rr.append(Q[i] - N[i] * gu[i] * 0.5)
    cv2.fillPoly(k, [sh(L + Rr[::-1])], 255, cv2.LINE_AA, 4)
    i = 20
    while i < 880:
        x, y = Q[i]
        vn = y < 770
        s_ = -1 if i < 450 else 1
        L_ = r.uniform(26, 46) if vn else r.uniform(16, 28)
        b = Q[i]
        na = g[i] * s_ * L_ * 0.95 + N[i] * L_ * r.uniform(0.22, 0.42)
        e = b + na
        b2 = b + g[i] * s_ * -r.uniform(9, 14)
        for z, c in ((k, 255), (m, 255)):
            cv2.fillPoly(
                z,
                [
                    sh(
                        [
                            b2 - N[i] * 4,
                            b - N[i] * 5 + na * 0.3,
                            e,
                            b + na * 0.45 + N[i] * r.uniform(2, 4),
                            b2 + N[i] * 3,
                        ]
                    )
                ],
                c,
                cv2.LINE_AA,
                4,
            )
        i += int(r.uniform(20, 40))
    A = np.maximum(m, k).astype(np.float32) / 255
    K_ = k.astype(np.float32)[..., None] / 255
    o = a[..., :3].astype(np.float32)
    bg = np.median(o[300:500, 350:700].reshape(-1, 3), 0)
    F = (a[..., 3] > 250)[..., None]
    o = np.where(F, o, bg * 0.8)
    o = o * (1 - K_) + np.array(TU_, np.float32) * K_
    W('lapa3', np.dstack([o, A * 255]))


if __name__ == '__main__':
    for n in ('kot_dumaet', 'zv_kot_dumaet'):
        a = R(n)
        a[606:694, 943:1063, 3] = np.where(
            lab(a)[606:694, 943:1063, 0] > 60, 0, a[606:694, 943:1063, 3]
        )
        W(n, a)
    for n in ('kot_kosit', 'dvoe_kot', 'kot_shkaf', 'kot_dumaet', 'kot_plechi'):
        zrachki(n)
    json.dump(GL, open(os.path.join(S, 'zrachki.json'), 'w'))
    led()
    lapa()
