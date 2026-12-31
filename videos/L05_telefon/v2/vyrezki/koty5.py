"""Коты и вещи из картинок L05 → слои без фона: огонёк срезан (в кадре живой), зрачки отдельно, закрытые глаза из меха.
python3 koty5.py [имя…]; данные о глазах — zrachki5.json, позы — pozy5.json (хвост, уши — руками)."""

import fcntl

from glaz5 import *

import cvet3

J = os.path.join(V5, 'zrachki5.json')


def telo_temnoe(a, porog=128, minpl=60000, zat=2, dyr=()):
    """кот на сером или цветном фоне: тёмный кусок с заливкой внутренних пятен; край — тушь"""
    f = a.astype(np.float32)
    l = f.mean(2)
    L = lab_(a)
    C = np.hypot(L[..., 1], L[..., 2])
    t = ((l < porog) | (C > 34)).astype(np.uint8)
    o = cv2.morphologyEx(t, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    k, lb, s, _ = cv2.connectedComponentsWithStats(o, 8)
    o = np.isin(lb, [i for i in range(1, k) if s[i, 4] > minpl]).astype(np.uint8)
    o = cv2.dilate(o, np.ones((7, 7), np.uint8)) & t
    k, lb, s, _ = cv2.connectedComponentsWithStats(o, 8)
    o = np.isin(lb, [i for i in range(1, k) if s[i, 4] > minpl]).astype(np.uint8)
    c, h = cv2.findContours(o, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    for i, q in enumerate(c):
        if h[0][i][3] >= 0:  # дырка
            x, y, w, hh = cv2.boundingRect(q)
            if not any(x <= dx <= x + w and y <= dy <= y + hh and cv2.pointPolygonTest(q, (dx, dy), False) >= 0 for dx, dy in dyr):
                cv2.drawContours(o, [q], -1, 1, -1)
    A = cv2.GaussianBlur(cv2.erode(o, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
    # у края цвет — тушь, без светлой каймы
    d = cv2.distanceTransform(o, cv2.DIST_L2, 5)
    kr = np.clip(1 - (d - 1) / zat, 0, 1)[..., None]
    rgb = f * (1 - kr) + np.minimum(f, np.array([30, 26, 28], np.float32)) * kr
    return np.dstack([rgb, A * 255]).clip(0, 255).round().astype(np.uint8)


def ogon_proch(o, box, niz):
    """срезать нарисованный огонёк: яркое оранжевое в рамке выше линии niz вместе с его обводкой"""
    x0, y0, x1, y1 = box
    q = o[y0:y1, x0:x1]
    L = lab_(q)
    C = np.hypot(L[..., 1], L[..., 2])
    f = ((C > 40) & (L[..., 0] > 45) & (q[..., 3] > 100)).astype(np.uint8)
    f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    f = cv2.dilate(f, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    yy = np.arange(y0, y1)[:, None]
    f = f * (yy < niz)
    m = cv2.GaussianBlur(f.astype(np.float32), (0, 0), 1.2)
    q[..., 3] = (q[..., 3] * (1 - m)).round().astype(np.uint8)
    return o


def ostrova(o, minpl=700):
    """мелкие обрывки после среза — вон"""
    k, lb, s, _ = cv2.connectedComponentsWithStats((o[..., 3] > 12).astype(np.uint8), 8)
    bad = np.isin(lb, [i for i in range(1, k) if s[i, 4] < minpl])
    o[bad, 3] = 0
    return o


def glaza_avto(o, n=2):
    """радужки: зелёные пятна → овалы по выпуклой оболочке"""
    L = lab_(o)
    C = np.hypot(L[..., 1], L[..., 2])
    H = np.degrees(np.arctan2(L[..., 2], L[..., 1]))
    g = ((C > 36) & (H > 92) & (H < 135) & (L[..., 0] > 50) & (o[..., 3] > 200)).astype(np.uint8)
    g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    k, lb, s, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), 8)
    R_ = []
    for i in sorted(range(1, k), key=lambda i: -s[i, 4])[:n]:
        p = cv2.convexHull(np.argwhere((lb == i) & (g > 0))[:, ::-1].astype(np.float32))
        # точки оболочки гуще, чтобы овал лёг ровно
        P_ = p[:, 0]
        Q = np.concatenate([P_[j] + (P_[(j + 1) % len(P_)] - P_[j]) * np.linspace(0, 1, max(2, int(np.hypot(*(P_[(j + 1) % len(P_)] - P_[j])) / 3)), endpoint=False)[:, None] for j in range(len(P_))])
        (x, y), (d1, d2), r = cv2.fitEllipse(Q.astype(np.float32))
        R_.append([round(float(x), 1), round(float(y), 1), round(float(d1) / 2, 1), round(float(d2) / 2, 1), round(math.radians(r), 3)])
    return sorted(R_)


def zapis_glaz(n, glaza):
    """глаза одной вырезки в общий файл: под замком, иначе параллельные нарезки стирают записи друг друга"""
    with open(J + '.zamok', 'w') as z:
        fcntl.flock(z, fcntl.LOCK_EX)
        d = json.load(open(J)) if os.path.exists(J) else {}
        d[n] = glaza
        json.dump(d, open(J, 'w'), ensure_ascii=False)


def gotovo(o, n, glaza=None, lapy=(), veki=True, zr=True, cvet=True, thr=47, lim=1.42):
    """слой, глаза без зрачков, зрачки, закрытые глаза"""
    if cvet:
        o = cvet3.kot_cvet(o, lapy)
        o = o[0] if isinstance(o, tuple) else o
        o = np.clip(o, 0, 255).round().astype(np.uint8)
    if glaza is None and zr:
        glaza = glaza_avto(o)
        print('  глаза', n, glaza)
    sv(o, n)
    if glaza and zr:
        bz, z, _ = zrachki5(o, glaza)
        bz[..., 3] = o[..., 3]
        sv(bz, n + '_bz')
        sv(z, 'zr_' + n)
        zapis_glaz(n, glaza)
    if veki and glaza:
        sv(zakryt(o, [[e[0], e[1], max(e[2], e[3]) * 1.08, max(e[2], e[3]) * 1.08, 0, -1] for e in glaza], thr, lim), 'zv_' + n)
    return o


def bez_teni(o, y0):
    """ниже y0 остаётся только сам кот: тень и царапины на полу — вон"""
    q = o[y0:]
    L = lab_(q)
    C = np.hypot(L[..., 1], L[..., 2])
    t = (((L[..., 0] < 50) | ((C > 27) & (L[..., 0] > 40))) & (q[..., 3] > 60)).astype(np.uint8)
    t = cv2.morphologyEx(t, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    t = cv2.morphologyEx(t, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    t[0] = q[0, :, 3] > 60
    # тонкие царапины — не кот: остаётся толстое и мех рядом с ним
    ya = cv2.morphologyEx(np.pad(t, ((20, 0), (0, 0)), mode='edge'), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))[20:]
    t = t & cv2.dilate(ya, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    k, lb, s, _ = cv2.connectedComponentsWithStats(t, 8)
    t = np.isin(lb, [i for i in range(1, k) if s[i, 4] > 2500]).astype(np.uint8)
    c, h = cv2.findContours(t, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    for i, z in enumerate(c):
        if h[0][i][3] >= 0 and cv2.contourArea(z) < 9000:
            cv2.drawContours(t, [z], -1, 1, -1)
    m = cv2.GaussianBlur(t.astype(np.float32), (0, 0), 0.9)
    pl = np.clip(np.arange(len(q)) / 12, 0, 1)[:, None]
    q[..., 3] = (q[..., 3] * (1 - pl + pl * m)).round().astype(np.uint8)
    return o


def bez_kajmy(o, r=9):
    """белые уголки между прядями и светлые точки у края вырезки — вон (на тёмном фоне они светятся)"""
    L = lab_(o)
    C = np.hypot(L[..., 1], L[..., 2])
    H, W_ = o.shape[:2]
    # белое, выходящее наружу: стенка — тёмное, вода — от края листа
    sv_ = ((L[..., 0] > 56) & (C < 20) | (o[..., 3] < 40)).astype(np.uint8)
    pd = cv2.copyMakeBorder(sv_, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    k, lb, st, _ = cv2.connectedComponentsWithStats(pd, 4)
    vn = (lb == lb[0, 0])[1:-1, 1:-1]
    # уголки за волоском: маленькие светлые пятна рядом с наружным
    rjd = cv2.dilate(vn.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    k, lb, st, _ = cv2.connectedComponentsWithStats((sv_ > 0).astype(np.uint8) * (vn == 0), 8)
    for i in range(1, k):
        x, y, w, h, n = st[i]
        if n < 1400 and rjd[y : y + h, x : x + w][lb[y : y + h, x : x + w] == i].any():
            vn[y : y + h, x : x + w][lb[y : y + h, x : x + w] == i] = True
    m = cv2.GaussianBlur(cv2.dilate(vn.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
    q = o.astype(np.float32)
    kr = cv2.GaussianBlur(cv2.dilate(vn.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 1.6) * np.clip((L[..., 0] - 30) / 20, 0, 1) * np.clip((24 - C) / 8, 0, 1)
    q[..., :3] = q[..., :3] * (1 - kr[..., None]) + np.array([26, 23, 26], np.float32) * kr[..., None]
    q[..., 3] *= 1 - m
    return q.clip(0, 255).round().astype(np.uint8)


def nochnoy(n, m):
    """тот же кот для тёмных сцен: без светлой каймы; имя m"""
    for p in ('', '_bz'):
        sv(bez_kajmy(np.asarray(Image.open(os.path.join(S5, n + p + '.png'))).copy()), m + p)
    for p in ('zr_', 'zv_'):
        f = os.path.join(S5, p + n + '.png')
        if os.path.exists(f):
            Image.open(f).save(os.path.join(S5, p + m + '.png'), compress_level=6)


def kroshki(o, dn=170):
    """светлые крошки пола под лапами — вон: пустота затекает во всё светлое бесцветное у нижнего края"""
    h = o.shape[0]
    q = np.pad(o[h - dn :], ((0, 6), (6, 6), (0, 0)))
    L = lab_(q)
    C = np.hypot(L[..., 1], L[..., 2])
    pu = ((q[..., 3] < 60) | ((L[..., 0] > 54) & (C < 24))).astype(np.uint8)
    m = np.zeros((q.shape[0] + 2, q.shape[1] + 2), np.uint8)
    cv2.floodFill(pu, m, (0, pu.shape[0] - 1), 2)
    vn = cv2.GaussianBlur(cv2.dilate((pu == 2).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
    A = q[..., 3] * (1 - vn)
    k, lb, s, _ = cv2.connectedComponentsWithStats((A > 20).astype(np.uint8), 8)
    vis = np.isin(lb, [i for i in range(1, k) if s[i, 4] < 900 and s[i, 1] > 4])
    A[vis] = 0
    o[h - dn :, :, 3] = A[:-6, 6:-6].round().astype(np.uint8)
    return o


def beloe_proch(o, minpl=260):
    """белый лист, запертый между усами, хвостом и бывшим огоньком: касается пустоты — значит фон"""
    b = ((o[..., :3].min(2) > 214) & (o[..., 3] > 0)).astype(np.uint8)
    k, lb, s, _ = cv2.connectedComponentsWithStats(b, 8)
    pu = cv2.dilate((o[..., 3] < 40).astype(np.uint8), np.ones((9, 9), np.uint8))
    kas = np.bincount(lb[(pu > 0) & (b > 0)], minlength=k)
    bad = np.isin(lb, [i for i in range(1, k) if s[i, 4] > minpl and kas[i] > 12])
    m = cv2.GaussianBlur(cv2.dilate(bad.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
    o[..., 3] = (o[..., 3] * (1 - m)).round().astype(np.uint8)
    return o


def liniya_proch(a, y0, y1, tol=16):
    """тонкая линия пола между y0 и y1: убрать там, где тёмного по вертикали меньше tol точек"""
    q = a[y0:y1]
    d = (q.min(2) < 215).astype(np.uint8)
    big = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((tol, 3), np.uint8))
    big = cv2.dilate(big, np.ones((5, 5), np.uint8))
    q[big == 0] = 255
    return a


def kot5(n, kart_, box, ogon=None, dyrki=(), ten_=None, lapy=(), stir=(), lin=None, glaza=None, zr=True, veki=True, **kw):
    """вырезать кота с белого листа: box — рамка на увеличенной картинке; остальное — в точках самого кота"""
    a = belo(x2(kart_)).round().astype(np.uint8)
    if lin:
        a = liniya_proch(a, *lin)
    a = a[box[1] : box[3], box[0] : box[2]].copy()
    o, B, lab = vyrez(a, belo_=False)
    i = max(range(len(B)), key=lambda i: B[i][2] * B[i][3])
    _, b = kusok(o, B, lab, i)
    for P_ in stir:
        cv2.fillPoly(a, [np.array([(x + b[0], y + b[1]) for x, y in P_], np.int32)], (255, 255, 255))
    o, B, lab = vyrez(a, [(x + b[0], y + b[1]) for x, y in dyrki], belo_=False)
    lab_i = lab[b[1] : b[1] + b[3], b[0] : b[0] + b[2]]
    q = o[b[1] : b[1] + b[3], b[0] : b[0] + b[2]].copy()
    v = np.bincount(lab_i.ravel())
    v[0] = 0
    q[..., 3][lab_i != int(v.argmax())] = 0
    if ogon:
        q = ogon_proch(q, *ogon)
    if ten_:
        q = bez_teni(q, ten_)
    q = kroshki(ostrova(beloe_proch(q), 2600))
    return gotovo(q, n, glaza, lapy, veki, zr, **kw)


def k_chasy():
    kot5('k_chasy', '002', (0, 400, 2048, 2700), ogon=((60, 590, 400, 1000), 984), dyrki=((300, 1350), (1560, 60), (1400, 900)), lapy=[(820, 1700, 1120, 1960)], zr=False, veki=False)


def meh(a, M, ot, sg=46):
    """закрыть место мехом без шва: рисунок меха — с чистого куска ot, общий тон — плавно от соседей"""
    x0, y0, x1, y1 = ot
    k = a[y0:y1, x0:x1, :3].astype(np.float32)
    k = k - cv2.GaussianBlur(k, (0, 0), 24, borderType=cv2.BORDER_REFLECT)
    r = np.random.default_rng(4)
    H_, W_ = a.shape[:2]
    ys, xs = np.nonzero(M > 0.01)
    by, bx, ey, ex = max(0, ys.min() - 3 * sg), max(0, xs.min() - 3 * sg), min(H_, ys.max() + 3 * sg), min(W_, xs.max() + 3 * sg)
    f = a[by:ey, bx:ex, :3].astype(np.float32)
    m = M[by:ey, bx:ex]
    h, w = m.shape
    # мех: случайные куски внахлёст с мягкими краями
    p = min(k.shape[0], k.shape[1], 96)
    ok = np.hanning(p + 2)[1:-1, None] * np.hanning(p + 2)[None, 1:-1] + 1e-3
    T = np.zeros((h + p, w + p, 3), np.float32)
    N_ = np.zeros((h + p, w + p, 1), np.float32)
    for i in range(0, h, p // 2):
        for j in range(0, w, p // 2):
            yy, xx = r.integers(0, k.shape[0] - p + 1), r.integers(0, k.shape[1] - p + 1)
            q = k[yy : yy + p, xx : xx + p]
            if r.random() < 0.5:
                q = q[:, ::-1]
            T[i : i + p, j : j + p] += q * ok[..., None]
            N_[i : i + p, j : j + p] += ok[..., None] ** 2
    T = (T / np.sqrt(N_))[:h, :w]
    l = f.mean(2)
    wt = ((m < 0.02) & (a[by:ey, bx:ex, 3] > 250) & (l > 44) & (l < 112) & ((f.max(2) - f.min(2)) < 30)).astype(np.float32)
    niz = None
    for g in (sg * 7, sg * 3, sg):  # в глубине места тон берётся издалека, у края — вплотную
        u_ = max(1, int(g // 12))
        fs, ws = (cv2.resize(v, (w // u_, h // u_), interpolation=cv2.INTER_AREA) for v in (f * wt[..., None], wt))
        nz = cv2.GaussianBlur(ws, (0, 0), g / u_) + 1e-6
        z = cv2.resize(cv2.GaussianBlur(fs, (0, 0), g / u_) / nz[..., None], (w, h), interpolation=cv2.INTER_CUBIC)
        q_ = np.clip(cv2.resize(nz, (w, h), interpolation=cv2.INTER_LINEAR) * 9 - 0.35, 0, 1)[..., None]
        niz = z if niz is None else niz * (1 - q_) + z * q_
    z = np.clip(niz + T, 0, 255)
    a[by:ey, bx:ex, :3] = (f * (1 - m[..., None]) + z * m[..., None]).round().astype(np.uint8)
    a[by:ey, bx:ex, 3] = np.maximum(a[by:ey, bx:ex, 3], m * 255)
    return a


def k_zaval():
    kot5('k_zaval', '004', (960, 540, 2800, 1870), ogon=((1380, 320, 1600, 600), 578), dyrki=((1200, 880), (1463, 735), (1283, 626)), ten_=1180, lapy=[(360, 1040, 640, 1289), (860, 1040, 1130, 1289)])


def k_cheshet():
    kot5('k_cheshet', '006', (200, 1380, 2048, 3000), lin=(2740, 2840), ogon=((1170, 360, 1400, 690), 668), dyrki=((600, 1470),), ten_=1380, lapy=[(320, 1330, 560, 1531), (640, 1330, 880, 1531), (950, 830, 1160, 980)], lim=1.13)


def k_polot():
    kot5('k_polot', '009', (100, 760, 2048, 2820), ogon=((1420, 540, 1700, 950), 926), dyrki=((1380, 1330), (1525, 1150), (1399, 935)), ten_=1780, lapy=[(340, 1640, 620, 1900), (960, 1640, 1240, 1900)])


def k_polot_bez():
    """кот без полотенца (грудь — мех), полотенце отдельно: розовое в белую полоску, и лапы поверх полотенца"""
    for n in ('k_polot', 'k_polot_bz', 'zv_k_polot'):
        a = np.asarray(Image.open(os.path.join(S5, n + '.png'))).copy()
        if n == 'k_polot':
            x0, y0, x1, y1 = 330, 1030, 1230, 1600
            q = a[y0:y1, x0:x1]
            L = lab_(q)
            C = np.hypot(L[..., 1], L[..., 2])
            b = ((L[..., 0] > 60) & (C < 20) & (q[..., 3] > 200)).astype(np.uint8)
            b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
            b = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
            k, lb, s, _ = cv2.connectedComponentsWithStats(b, 8)
            b = (lb == 1 + int(np.argmax(s[1:, 4]))).astype(np.uint8)
            c, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(b, c, -1, 1, -1)
            # обводка полотенца сверху и снизу — его, по бокам — лап
            v = cv2.dilate(b, np.ones((15, 1), np.uint8)) & (L[..., 0] < 60)
            sr = np.zeros_like(b)
            sr[:, 60:-60] = 1
            m = np.maximum(b, v.astype(np.uint8) * sr)
            M = np.zeros(a.shape[:2], np.float32)
            M[y0:y1, x0:x1] = m
            pl = a.copy()
            pl[..., 3] = (cv2.GaussianBlur(M, (0, 0), 0.9) * pl[..., 3]).round().astype(np.uint8)
            Q = np.argwhere(M > 0)
            by, bx = Q.min(0) - 6
            ey, ex = Q.max(0) + 7
            t = pl[by:ey, bx:ex].copy()
            print('полотенце', bx, by, ex, ey)
            # розовое, белые полосы вдоль края и у сгиба
            f = t[..., :3].astype(np.float32)
            l = f.mean(2)
            h, w = l.shape
            yy, xx = np.mgrid[:h, :w].astype(np.float32)
            dug = 0.045 * h * np.cos((xx / w - 0.5) * 2.6)
            u_ = (yy + dug) / h
            pol = np.zeros_like(l)
            for y_, d_ in ((0.23, 0.045), (0.345, 0.018)):
                pol = np.maximum(pol, np.clip((d_ - np.abs(u_ - y_)) * h / 2.5, 0, 1))
            roz = np.array([255, 150, 170], np.float32)
            cv_ = roz * (1 - pol[..., None]) + np.array([255, 250, 246], np.float32) * pol[..., None]
            k_ = np.clip((l - 70) / 70, 0, 1)[..., None]
            t[..., :3] = np.clip(f * (1 - k_) + f / 255 * cv_ * 1.02 * k_, 0, 255).round().astype(np.uint8)
            sv(t, 'v_polot')
            json.dump([int(bx), int(by), int(ex - bx), int(ey - by)], open(os.path.join(V5, 'polot.json'), 'w'))
            # лапы, что лежат поверх полотенца
            lp = a.copy()
            mm = np.zeros(a.shape[:2], np.float32)
            for e in ((305, 1365, 118, 128), (1208, 1362, 124, 124)):
                mm = np.maximum(mm, oval(a.shape, *e))
            lp[..., 3] = (lp[..., 3] * mm * (1 - cv2.GaussianBlur(M, (0, 0), 0.9))).round().astype(np.uint8)
            sv(lp, 'k_polot_l')
            MM = cv2.GaussianBlur(cv2.dilate(M, np.ones((13, 7), np.uint8)), (0, 0), 2.4) * (1 - cv2.GaussianBlur(cv2.erode(mm, np.ones((3, 3))), (0, 0), 1.0) * (1 - M))
        a = meh(a, MM, (690, 560, 880, 790))
        # тень под подбородком и пучки меха на груди
        H_, W_ = a.shape[:2]
        yy, xx = np.mgrid[:H_, :W_].astype(np.float32)
        te = np.clip(1 - (yy - 1040) / 150, 0, 1) * np.clip(1 - np.abs(xx - 790) / 420, 0, 1) ** 0.5 * MM
        a[..., :3] = (a[..., :3] * (1 - 0.3 * te[..., None])).round().astype(np.uint8)
        s_ = Sloi(W_ / 2, H_ / 2)
        for x, y, d in ((330, 640, 1), (352, 672, 1), (375, 702, 1), (398, 722, 0), (420, 700, -1), (442, 668, -1), (464, 638, -1)):
            s_.liniya([(x - 9 + d * 2, y - 20), (x - 2, y - 4), (x + d * 3, y + 8), (x + 5, y - 6), (x + 10 + d * 2, y - 22)], 2.2, zhiv=0.6)
        for x, y in ((262, 600), (540, 600), (300, 768), (505, 770), (356, 770), (448, 772)):
            s_.liniya([(x, y - 14), (x + 3, y), (x + 1, y + 12)], 1.8, zhiv=0.6)
        A_ = (s_.a * MM)[..., None]
        a[..., :3] = (a[..., :3] * (1 - A_) + s_.c[..., :3] * A_).clip(0, 255).round().astype(np.uint8)
        sv(a, n.replace('k_polot', 'k_bezp'))
    z = np.asarray(Image.open(os.path.join(S5, 'zr_k_polot.png')))
    sv(z, 'zr_k_bezp')
    d = json.load(open(J))
    d['k_bezp'] = d['k_polot']
    json.dump(d, open(J, 'w'), ensure_ascii=False)


def k_ruki():
    kot5('k_ruki', '011', (0, 0, 1960, 1760), ogon=((60, 130, 500, 710), 684), dyrki=((690, 850),), ten_=1470, stir=[[(1552, 1440), (1530, 1530), (1440, 1612), (1330, 1650), (1180, 1700), (1960, 1760), (1960, 1230), (1620, 1290)]], lapy=[(500, 830, 700, 1000), (1600, 800, 1860, 960), (750, 1320, 1000, 1630), (1270, 1290, 1540, 1600)], zr=False)


def k_magnit():
    kot5('k_magnit', '017', (0, 300, 2200, 1900), ogon=((290, 330, 420, 450), 424), ten_=1476, lapy=[(120, 1330, 400, 1500), (640, 1330, 920, 1500), (1600, 960, 1800, 1180), (1840, 860, 2010, 1060)], zr=False)


def podushki(o, boxes, col=(236, 128, 132), otk=13, malo=260):
    """серые подушечки на сером рисунке → розовые, как у остальных котов"""
    f = o[..., :3].astype(np.float32)
    L = lab_(o)
    m = np.zeros(o.shape[:2], np.float32)
    for x0, y0, x1, y1 in boxes:
        t = (L[y0:y1, x0:x1, 0] > 45).astype(np.uint8)
        t = cv2.morphologyEx(t, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (otk, otk)))
        k, lb, s, _ = cv2.connectedComponentsWithStats(t, 8)
        t = np.isin(lb, [i for i in range(1, k) if malo < s[i, 4] < 16000 and s[i, 4] > 0.6 * s[i, 2] * s[i, 3] and max(s[i, 2], s[i, 3]) < 1.9 * min(s[i, 2], s[i, 3])])
        m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], cv2.dilate(t.astype(np.uint8), np.ones((5, 5), np.uint8)))
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
    l = f.mean(2, keepdims=True)
    med = float(np.median(l[m > 0.9])) if (m > 0.9).any() else 110
    f = f * (1 - m) + np.clip(l / med, 0.75, 1.15) * np.array(col, np.float32) * m
    o[..., :3] = np.clip(f, 0, 255).round().astype(np.uint8)
    return o


def k_upal():
    """кот на спине с серого листа: вырезан по туши, цвет чуть теплее и ярче"""
    a = x2('010')[1380:2780, 420:1900]
    o = telo_temnoe(a, 118, dyr=((1180, 860),))
    # дымок хвоста и огонёк
    o = ogon_proch(o, (1220, 700, 1400, 800), 790)
    q = ostrova(o, 4000)
    ys, xs = np.nonzero(q[..., 3] > 30)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    print('рамка', x0 + 420, y0 + 1380, x1 - x0, y1 - y0)
    q = q[y0:y1, x0:x1].copy()
    f = q[..., :3].astype(np.float32)
    f = np.clip((f - 30) * np.array([1.04, 1.02, 1.02]) + 28, 0, 255)
    q[..., :3] = f.round().astype(np.uint8)
    q = kroshki(q)
    q = podushki(q, [(0, 690, 130, 840), (960, 560, 1140, 740), (150, 1080, 440, 1300), (900, 1040, 1160, 1300)], otk=9, malo=110)
    gotovo(q, 'k_upal', zr=False, veki=False)


def k_kolpak():
    """кот у колпака (без стекла): морда и лапа до края купола"""
    a = belo(x2('035')).round().astype(np.uint8)[60:1960, 160:2000].copy()
    # стекло и стол справа — белым: линия идёт по краю щеки и лапы
    P_ = [(1652, 420), (1645, 560), (1636, 640), (1612, 720), (1590, 790), (1578, 850), (1600, 820), (1650, 800), (1700, 812), (1728, 850), (1722, 930), (1690, 1000), (1640, 1052), (1560, 1130), (1470, 1190), (1440, 1900), (1840, 1900), (1840, 0), (1652, 0)]
    cv2.fillPoly(a, [np.array(P_, np.int32)], (255, 255, 255))
    o, B, lab = vyrez(a, belo_=False)
    i = max(range(len(B)), key=lambda i: B[i][2] * B[i][3])
    q, b = kusok(o, B, lab, i)
    print('рамка', b)
    q = ogon_proch(q, (200 - b[0], 380 - b[1], 420 - b[0], 760 - b[1]), 728 - b[1])
    # лапа была за стеклом: снимаем белёсый налёт, кусок стола — вон
    f = q[..., :3].astype(np.float32)
    H_, W_ = q.shape[:2]
    lp = np.zeros((H_, W_), np.uint8)
    cv2.fillPoly(lp, [np.array([(x - b[0], y - b[1]) for x, y in [(1534, 850), (1508, 1000), (1500, 1150), (1600, 1165), (1760, 1010), (1780, 780), (1640, 760), (1566, 800)]], np.int32)], 1)
    L = lab_(q)
    C = np.hypot(L[..., 1], L[..., 2])
    st = (lp == 0) & (np.arange(W_)[None] > 1370 - b[0]) & (np.arange(H_)[:, None] > 1110 - b[1]) & (np.arange(H_)[:, None] < 1500 - b[1]) & (C > 20)
    q[cv2.dilate(st.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0, 3] = 0
    m_ = (lp > 0) & (q[..., 3] > 200) & (C < 12)
    a0, a1 = np.percentile(f.mean(2)[m_], (8, 60))
    k_ = 50 / max(a1 - a0, 20)
    nv = np.clip((f - a0) * k_ + 20, 0, 255)
    m_ = cv2.GaussianBlur(lp.astype(np.float32), (0, 0), 2)[..., None]
    q[..., :3] = (f * (1 - m_) + nv * m_).round().astype(np.uint8)
    q = bez_teni(q, 1808 - b[1])
    q = kroshki(ostrova(beloe_proch(q), 2600))
    # край стекла шёл поперёк лапы: полоса закрыта мехом, низ лапы обведён заново
    M = np.zeros(q.shape[:2], np.uint8)
    cv2.fillPoly(M, [np.array([(1492, 862), (1512, 838), (1552, 812), (1562, 850), (1560, 1072), (1520, 1100), (1484, 1120)], np.int32)], 1)
    q = meh(q, cv2.GaussianBlur(M.astype(np.float32), (0, 0), 5), (560, 1010, 760, 1210))
    niz = np.array([(1440, 1134), (1470, 1122), (1500, 1106), (1532, 1090), (1562, 1070), (1584, 1052)], np.float32)
    cv2.fillPoly(M, [np.array([(1452, 1136), (1500, 1112), (1532, 1096), (1566, 1074), (1566, 1200), (1452, 1200)], np.int32)], 2)
    q[..., 3] = (q[..., 3] * (1 - cv2.GaussianBlur((M == 2).astype(np.float32), (0, 0), 0.8))).round().astype(np.uint8)
    s_ = Sloi(q.shape[1] / 2, q.shape[0] / 2)
    s_.liniya(niz / 2, 3.6)
    s_.liniya([(772, 416), (778, 409), (786, 405)], 3.2)
    A_ = s_.a[: q.shape[0], : q.shape[1], None]
    q[..., :3] = (q[..., :3] * (1 - A_) + s_.c[: q.shape[0], : q.shape[1], :3] * A_).clip(0, 255).round().astype(np.uint8)
    q[..., 3] = np.maximum(q[..., 3], (A_[..., 0] * 255).round().astype(np.uint8))
    gotovo(q, 'k_kolpak', zr=False, lapy=[(180 - b[0], 1640 - b[1], 420 - b[0], 1800 - b[1]), (480 - b[0], 1640 - b[1], 740 - b[0], 1800 - b[1]), (1560 - b[0], 800 - b[1], 1740 - b[0], 1060 - b[1])], veki=False)


def verh_hvosta(q, duga, niz, kr=(30, 6)):
    """огонёк был срезан вместе с верхом завитка: дыра под дугой затянута соседним мехом, контур тушью по дуге"""
    h, w = q.shape[:2]
    D = np.array(duga, np.float32)
    M = np.zeros((h, w), np.uint8)
    cv2.fillPoly(M, [np.concatenate([D, np.array([(D[-1, 0] + kr[1], niz), (D[0, 0] - kr[0], niz)], np.float32)]).round().astype(np.int32)], 1)
    x0, x1, y0, y1 = int(D[:, 0].min()) - 90, int(D[:, 0].max()) + 60, int(D[:, 1].min()) - 60, niz + 90
    f = q[y0:y1, x0:x1, :3].astype(np.float32)
    al = q[y0:y1, x0:x1, 3].astype(np.float32) / 255
    m = M[y0:y1, x0:x1]
    # дыра: светлое или прозрачное под дугой, с запасом, чтобы не осталось каймы
    d = ((f.min(2) > 168) | (al < 0.8)) & (m > 0)
    d = cv2.dilate(d.astype(np.uint8), np.ones((9, 9), np.uint8)) & cv2.dilate(m, np.ones((3, 3), np.uint8))
    vne = ((m == 0) & ((f.min(2) > 168) | (al < 0.8))).astype(np.uint8)
    # снаружи дуги — белый лист: красить от него нельзя
    k = 3
    sm = cv2.resize(f.clip(0, 255).astype(np.uint8), None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
    ms = cv2.resize(cv2.dilate(d | vne, np.ones((7, 7), np.uint8)), (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST)
    z = cv2.inpaint(sm, ms, 9, cv2.INPAINT_TELEA)
    z = cv2.resize(cv2.GaussianBlur(z, (0, 0), 1.6), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    zerno = f - cv2.GaussianBlur(f, (0, 0), 5)
    zerno = np.roll(np.where((d | vne)[..., None] > 0, 0, zerno), (-46, 30), (0, 1))
    z = z + np.clip(zerno, -14, 14)
    a_ = cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.6)[..., None] * np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8), (d > 0) * 1.0)[..., None]
    q[y0:y1, x0:x1, :3] = (f * (1 - a_) + z * a_).clip(0, 255).round().astype(np.uint8)
    q[y0:y1, x0:x1, 3] = (np.maximum(al, a_[..., 0]) * 255).round().astype(np.uint8)
    s_ = Sloi(w / 2, h / 2)
    s_.liniya(D / 2, 3.2)
    for t in (0.2, 0.47, 0.76):
        t *= len(D) - 1
        j = int(t)
        e = D[min(j + 1, len(D) - 1)] - D[j]
        e /= np.hypot(*e) + 1e-6
        p_ = D[j] + (D[min(j + 1, len(D) - 1)] - D[j]) * (t - j)
        nr = np.array([e[1], -e[0]])
        A_ = p_ + e * 44 + nr * 8
        s_.liniya([(p_ - e * 8) / 2, (p_ + e * 18 + nr * 5) / 2, A_ / 2], 2.4)
        s_.liniya([A_ / 2, (p_ + e * 22 - nr * 1) / 2, (p_ - e * 2 - nr * 9) / 2], 1.9)
    A_ = s_.a[:h, :w, None]
    q[..., :3] = (q[..., :3] * (1 - A_) + s_.c[:h, :w, :3] * A_).clip(0, 255).round().astype(np.uint8)
    q[..., 3] = np.maximum(q[..., 3], (A_[..., 0] * 255).round().astype(np.uint8))
    return q


def k_bezt():
    nochnoy('k_bezp', 'k_bezt')


def k_bumer():
    """холм: трава зелёная, бумеранг и пунктир убраны, хвост и зрачки живые"""
    a = belo(x2('012')).round().astype(np.uint8)
    h, w = a.shape[:2]
    for P_ in ([(1740, 60), (3062, 60), (3062, 1000), (2700, 1130), (1900, 1090), (1880, 1040), (1650, 640), (1700, 300)],):
        cv2.fillPoly(a, [np.array(P_, np.int32)], (255, 255, 255))
    f = a.astype(np.float32)
    L = lab_(a)
    C = np.hypot(L[..., 1], L[..., 2])
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    tr = np.clip((yy - 1420) / 40, 0, 1)
    # кот — толстое тёмное; всё остальное внизу — трава
    t = (L[..., 0] < 46).astype(np.uint8)
    t = cv2.morphologyEx(t, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    kt = cv2.GaussianBlur(cv2.dilate(t, np.ones((21, 21), np.uint8)).astype(np.float32), (0, 0), 4)
    l = f.mean(2)
    k = (tr * (1 - kt) * np.clip((252 - l) / 30, 0, 1) * np.clip((l - 40) / 60, 0, 1) * (C < 14))[..., None]
    zel = np.array([158, 205, 92], np.float32)
    zv = np.clip((l[..., None] / 205) ** 1.15 * zel, 0, 255)
    f = f * (1 - k) + zv * k
    f = np.clip(f, 0, 255).round().astype(np.uint8)
    q = np.dstack([f, np.full((h, w), 255, np.uint8)])
    q = ogon_proch(q, (430, 480, 780, 830), 812)
    al = q[..., 3:].astype(np.float32) / 255
    q[..., :3] = (q[..., :3] * al + 255 * (1 - al)).round().astype(np.uint8)
    q[..., 3] = 255
    q = verh_hvosta(q, [(432, 752), (470, 748), (505, 753), (540, 764), (572, 780), (602, 800), (628, 822)], 814)
    gl = glaza_avto(np.dstack([a, np.full((h, w), 255, np.uint8)])[:1100])
    print(gl)
    gotovo(q, 'k_bumer', gl, lapy=[(1740, 1050, 1920, 1260)])


def _inp(a, P_, r=21):
    """закрасить место стеной: уменьшенная картинка → плавная заливка с зерном"""
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(P_, np.int32)], 255)
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    x, y, w, h = cv2.boundingRect(m)
    x0, y0, x1, y1 = max(0, x - 160), max(0, y - 160), min(a.shape[1], x + w + 160), min(a.shape[0], y + h + 160)
    q = a[y0:y1, x0:x1]
    k = 4
    s_ = cv2.inpaint(cv2.resize(q, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA), (cv2.resize(m[y0:y1, x0:x1], None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) > 4).astype(np.uint8), r, cv2.INPAINT_TELEA)
    s_ = cv2.resize(cv2.GaussianBlur(s_, (0, 0), 2.2), (q.shape[1], q.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    z = q.astype(np.float32) - cv2.GaussianBlur(q.astype(np.float32), (0, 0), 6)
    ok = m[y0:y1, x0:x1] == 0
    zs = np.roll(np.where(ok[..., None], z, 0), (0, w + 24), (0, 1))
    mm = cv2.GaussianBlur((m[y0:y1, x0:x1] > 0).astype(np.float32), (0, 0), 2.5)[..., None]
    a[y0:y1, x0:x1] = np.clip(q * (1 - mm) + (s_ + zs * 0.8) * mm, 0, 255).round().astype(np.uint8)
    return a


def k_noch():
    """ночь за ноутбуком (картинка владельца): огонёк живой, глаза моргают и следят"""
    a = x2('005').copy()
    a = _inp(a, [(2440, 880), (2470, 760), (2540, 660), (2620, 630), (2700, 700), (2750, 800), (2745, 900), (2690, 936), (2500, 940)])
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    gotovo(a, 'k_noch', cvet=False, thr=40)


def k_krovat():
    """ночь в кровати: тлеющий огонёк живой, зрачки бегут по экрану, глаза моргают"""
    a = x2('013').copy()
    a = _inp(a, [(430, 1290), (520, 1240), (560, 1330), (545, 1420), (470, 1440), (440, 1380)])
    # второй глаз: отсвет экрана на радужке чуть зеленее, чтобы не путать его с бликом
    P_ = [(1320, 840), (1330, 815), (1340, 800), (1360, 789), (1380, 787), (1400, 788), (1420, 792), (1440, 800), (1460, 812), (1480, 828), (1500, 850), (1512, 875), (1520, 900), (1515, 920), (1500, 934), (1480, 943), (1460, 947), (1440, 948), (1420, 944), (1400, 938), (1380, 928), (1360, 913), (1340, 895), (1328, 872), (1322, 855)]
    (x, y), (d1, d2), r = cv2.fitEllipse(np.array(P_, np.float32))
    e2 = [round(float(v), 3) for v in (x, y, d1 / 2 + 1, d2 / 2 + 1, math.radians(r))]
    zr_ = [1415, 857, 41, 70, math.radians(-35)]
    ra = oval(a.shape, *e2) * (1 - np.maximum(oval(a.shape, *zr_), oval(a.shape, 1411, 816, 21, 18, 0.4)))
    a = (a * (1 - 0.4 * ra[..., None]) + np.array([150, 236, 120]) * 0.4 * ra[..., None]).round().astype(np.uint8)
    a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    G = [[1110.1, 1017.8, 101.8, 118.6, 1.544], e2]
    print(e2)
    gotovo(a, 'k_krovat', glaza=G, cvet=False, veki=False)
    # зрачок второго глаза чистым овалом с бликом, в тон первому
    z = np.asarray(Image.open(os.path.join(S5, 'zr_k_krovat.png'))).copy()
    z[760:960, 1300:1540] = 0
    m, bl, kr = (cv2.GaussianBlur(v, (0, 0), 0.7) for v in (oval(z.shape, *zr_), oval(z.shape, 1413, 818, 19, 16, 0.5), oval(z.shape, zr_[0], zr_[1], zr_[2] - 5, zr_[3] - 5, zr_[4])))
    yy = np.mgrid[: z.shape[0], : z.shape[1]][0].astype(np.float32)
    t_ = (np.array([17, 20, 32], np.float32) + np.array([8, 12, 22], np.float32) * np.clip((yy - 800) / 130, 0, 1)[..., None]) * kr[..., None] + np.array([8, 8, 12], np.float32) * (1 - kr[..., None])
    t_ = t_ * (1 - bl[..., None]) + 250 * bl[..., None]
    A_ = np.maximum(m, bl)
    ok = A_ > 0.004
    z[ok] = np.dstack([t_, A_ * 255])[ok].round().astype(np.uint8)
    sv(z, 'zr_k_krovat')
    z = zakryt(a, [[*e[:2], e[2] * 1.12, e[3] * 1.1, e[4], -1] for e in G], 40, 1.25)
    sv(z, 'zv_k_krovat')


def k_stul():
    """кот на стуле на горе листков: стена и пол убраны, стул тёплый, листки белые, хвост и стул — по точным контурам"""
    a = x2('014')[420:2020, 40:2120].copy()
    h, w = a.shape[:2]
    st_ = (206, 205, 204)
    # календарь на стене, линии пола и угла, огонёк с дымом — цветом стены
    for P_ in ([(1500, -5), (2085, -5), (2085, 1210), (1990, 1235), (1840, 1190), (1700, 1010), (1500, 700), (1460, 380)], [(-5, -5), (560, -5), (560, 560), (500, 600), (500, 900), (380, 980), (330, 1130), (-5, 1290)], [(380, 960), (530, 900), (700, 960), (690, 1010), (560, 1040), (400, 1030)], [(540, -5), (700, -5), (700, 440), (668, 560), (640, 600), (624, 622), (600, 622), (574, 606), (556, 560)]):
        cv2.fillPoly(a, [np.array(P_, np.int32)], st_)
    f = a.astype(np.float32)
    l = f.mean(2)
    # у хвоста на месте огонька — контур тушью
    tu_ = cv2.morphologyEx((l < 150).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    sv_ = ((l > 150) & (l < 226)).astype(np.uint8) & (1 - tu_)
    pad = np.pad(sv_, 2, constant_values=1)
    m = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(pad, m, (0, 0), 2)
    o = 1 - (pad == 2)[2:-2, 2:-2].astype(np.uint8)
    o = cv2.morphologyEx(o, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    o = cv2.morphologyEx(o, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    c, _ = cv2.findContours(o, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(c, key=cv2.contourArea)
    o = np.zeros_like(o)
    cv2.drawContours(o, [c], -1, 1, -1)
    # дерево — только сам стул
    st = np.zeros((h, w), np.uint8)
    for P_ in (
        [(721, 494), (738, 480), (769, 480), (776, 496), (809, 826), (757, 842)],
        [(774, 503), (890, 500), (950, 560), (1000, 600), (950, 662), (924, 685), (796, 685)],
        [(757, 925), (792, 912), (875, 902), (1015, 938), (1022, 1016), (1320, 1016), (1328, 932), (1336, 918), (1426, 939), (1425, 984), (1403, 987), (1411, 1277), (1378, 1277), (1351, 1226), (1344, 1066), (1249, 1068), (1245, 1131), (1222, 1139), (1197, 1128), (1197, 1071), (981, 1074), (977, 1286), (966, 1302), (922, 1302), (918, 1066), (815, 1037), (804, 1092), (772, 1113), (751, 1111)],
    ):
        cv2.fillPoly(st, [np.array(P_, np.int32)], 1)
    L = lab_(a)
    C = np.hypot(L[..., 1], L[..., 2])
    kot_ = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx((l < 92).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), np.ones((17, 17), np.uint8)).astype(np.float32), (0, 0), 2.5)
    k_ = cv2.GaussianBlur(st.astype(np.float32), (0, 0), 1.2) * np.clip((l - 70) / 40, 0, 1) * (C < 16) * (1 - np.clip(kot_, 0, 1))
    der = np.array([238, 176, 108], np.float32) * np.clip(l / 180, 0.3, 1.12)[..., None]
    be = np.clip((f - 128) * 1.16 + 128 + np.array([10, 10, 13]), 0, 255)
    kb = (1 - k_[..., None]) * (1 - np.clip(kot_, 0, 1)[..., None])
    f = f * (1 - k_[..., None] - kb) + der * k_[..., None] + be * kb
    A = cv2.GaussianBlur(cv2.erode(o, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
    # стена в просветах: завиток хвоста, паутина под спинкой и сбоку — остаются только линии
    pr_ = np.zeros((h, w), np.uint8)
    for P_ in ([(612, 700), (660, 690), (728, 650), (748, 690), (762, 838), (700, 842), (640, 800), (606, 760)], [(798, 690), (932, 690), (900, 760), (850, 800), (806, 822)], [(630, 626), (690, 580), (728, 520), (742, 640), (748, 700), (724, 700), (712, 650), (676, 634)]):
        cv2.fillPoly(pr_, [np.array(P_, np.int32)], 1)
    pr_ = (pr_ > 0) & (st == 0)
    A = np.where(pr_, np.minimum(A, np.clip((188 - l) / 70, 0, 1)), A)
    q = np.dstack([f, A * 255]).clip(0, 255).round().astype(np.uint8)
    s_ = Sloi(w / 2, h / 2)
    s_.liniya([(292, 319), (299, 314), (306, 312.5), (314, 312.5), (322, 312)], 3.4)
    A_ = s_.a[:h, :w, None]
    q[..., :3] = (q[..., :3] * (1 - A_) + s_.c[:h, :w, :3] * A_).clip(0, 255).round().astype(np.uint8)
    q[..., 3] = np.maximum(q[..., 3], (A_[..., 0] * 255).round().astype(np.uint8))
    q = ostrova(q, 9000)
    gotovo(q, 'k_stul', cvet=False, thr=47, lim=1.2)


K = {n: f for n, f in globals().items() if n.startswith('k_')}
if __name__ == '__main__':
    for n in sys.argv[1:] or K:
        K[n]()
