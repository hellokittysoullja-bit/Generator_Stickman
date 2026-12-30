"""Вещи из картинок L05 → слои без фона: будильник, песочные часы, урна, телефон с цепью, телефон с магнитом, телефон на столике.
python3 veschi5.py [имя…]"""

from glaz5 import *


def poli(a, P_, sm=1.1):
    """вырезать по многоугольнику (по середине туши), край мягкий"""
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(P_, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    A = cv2.GaussianBlur(m.astype(np.float32), (0, 0), sm)
    return np.dstack([a[..., :3], A]).clip(0, 255).round().astype(np.uint8)


def obrez(o, pole=4):
    ys, xs = np.nonzero(o[..., 3] > 6)
    y0, y1, x0, x1 = max(0, ys.min() - pole), ys.max() + pole, max(0, xs.min() - pole), xs.max() + pole
    return o[y0:y1, x0:x1], (int(x0), int(y0))


def glad(P_, n=6):
    """многоугольник → плавная кривая (Катмулл — Ром), углы скругляются"""
    P_ = np.array(P_, np.float32)
    k = len(P_)
    o = []
    for i in range(k):
        a, b, c, d = P_[i - 1], P_[i], P_[(i + 1) % k], P_[(i + 2) % k]
        for t in np.linspace(0, 1, n, endpoint=False):
            o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(o)


def krupnyi(a, box, dyrki=(), shchel=9, ten=True):
    """самый большой кусок в рамке"""
    o, B, lab = vyrez(a, dyrki, shchel, belo_=False, ten=ten, box=box)
    i = max(range(len(B)), key=lambda i: B[i][2] * B[i][3])
    q, b = kusok(o, B, lab, i)
    return q, (b[0] + box[0], b[1] + box[1])


def po_tushi(o, thr=50, sh=3):
    """всё, что снаружи замкнутого контура тушью (тень на полу, чужой стол), — вон"""
    q = np.pad(o, ((12, 12), (12, 12), (0, 0)))
    L = lab_(q)
    t = ((L[..., 0] < thr) & (q[..., 3] > 90)).astype(np.uint8)
    t = cv2.dilate(t, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * sh + 1,) * 2))
    pu = (1 - t).astype(np.uint8)
    m = np.zeros((q.shape[0] + 2, q.shape[1] + 2), np.uint8)
    cv2.floodFill(pu, m, (0, 0), 2)
    vn = (pu != 2).astype(np.uint8)
    vn = cv2.erode(vn, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * sh + 1,) * 2))
    vn = cv2.morphologyEx(vn, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    k, lb, s, _ = cv2.connectedComponentsWithStats(vn, 8)
    vn = (lb == 1 + int(s[1:, 4].argmax())).astype(np.float32)
    A = np.minimum(q[..., 3], cv2.GaussianBlur(vn, (0, 0), 0.8) * 255)
    q[..., 3] = A.round().astype(np.uint8)
    # у самого края цвет — тушь
    d = cv2.distanceTransform((A > 128).astype(np.uint8), cv2.DIST_L2, 5)
    kr = np.clip(1 - (d - 0.5) / 2.2, 0, 1)[..., None]
    q[..., :3] = (q[..., :3] * (1 - kr) + np.minimum(q[..., :3], np.array([34, 27, 26])) * kr).round().astype(np.uint8)
    return obrez(q)[0]


def v_bud():
    """будильник из лапы кота: низ ободка достроен"""
    a = np.asarray(Image.open(os.path.join(S5, 'k_chasy.png'))).copy()
    a = a[:, 1240:]
    h, w = 800, a.shape[1]
    a = a[:h].copy()
    # мех и лапа — вон: ниже ободка между ножками и слева внизу
    cx_, cy_ = 1545 - 1240, 483
    P_ = [(0, 520), (28, 520), (60, 610), (112, 690), (126, 706), (112, 740), (138, 756), (136, 788), (172, 800), (0, 800)]
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.array(P_, np.int32)], 1)
    P2 = [(180, 716), (190, 706), (240, 712), (320, 716), (400, 708), (424, 700), (446, 726), (446, 800), (170, 800), (186, 740)]
    cv2.fillPoly(m, [np.array(P2, np.int32)], 1)
    a[m > 0, 3] = 0
    # ободок: кусок кольца между внутренней и внешней дугой
    s = Sloi(w, h)
    t = np.radians(np.linspace(52, 131, 60))
    vn = np.stack([1545 - 1240 + 272 * np.cos(t), 481 + 265 * np.sin(t)], 1)
    nt = np.stack([1557 - 1240 + 229 * np.cos(t[::-1]), 478 + 229 * np.sin(t[::-1])], 1)
    s.zaliv(np.concatenate([vn, nt]), '#e2916b', kray=0.05, volna=0.05)
    s.zaliv(np.concatenate([vn, vn[::-1] - [0, 13]]), '#c46a45', kray=0.0, volna=0.05, a=0.55)
    s.liniya(vn, 6.2)
    im = np.asarray(s.img().convert('RGBA').resize((w, h), Image.LANCZOS)).astype(np.float32).copy()
    f = a.astype(np.float32)
    # концы куска растворяются в рисунке; тёмный бок слева продолжен
    xx = np.arange(w)[None]
    im[..., 3] *= np.where((m > 0) | (a[..., 3] < 200), 1, np.clip((xx - 150) / 60, 0, 1) * np.clip((452 - xx) / 50, 0, 1))
    im[..., :3] *= 1 - 0.13 * np.clip((300 - xx) / 160, 0, 1)[..., None]
    al = im[..., 3:] / 255
    o_ = al + f[..., 3:] / 255 * (1 - al)
    rgb = (im[..., :3] * al + f[..., :3] * f[..., 3:] / 255 * (1 - al)) / np.maximum(o_, 1e-3)
    # внизу наш кусок поверх, выше — рисунок
    yy = np.arange(h)[:, None, None]
    nz_ = (yy > 660) & (m[..., None] >= 0)
    f = np.where(nz_, np.dstack([rgb, o_ * 255]), f)
    # белый циферблат целиком
    o = f.clip(0, 255).round().astype(np.uint8)
    k, lb, st, _ = cv2.connectedComponentsWithStats((o[..., 3] > 10).astype(np.uint8), 8)
    i = 1 + int(st[1:, 4].argmax())
    o[lb != i, 3] = 0
    cv2.circle(o, (317, 478), 214, (255, 254, 250, 255), -1, cv2.LINE_AA)
    sv(o, 'v_bud')


def v_bezchas():
    """тот же кот без будильника: будильник рисуется отдельно и может звенеть"""
    a = np.asarray(Image.open(os.path.join(S5, 'k_chasy.png'))).copy()
    m = np.zeros((800, a.shape[1] - 1240), np.uint8)
    cv2.fillPoly(m, [np.array([(0, 300), (4, 520), (28, 520), (60, 610), (112, 690), (126, 706), (108, 742), (136, 758), (134, 790), (172, 812), (0, 812)], np.int32)], 255)
    cv2.fillPoly(m, [np.array([(182, 716), (196, 704), (240, 710), (320, 714), (400, 706), (426, 704), (450, 728), (450, 812), (168, 812), (184, 742)], np.int32)], 255)
    k = cv2.GaussianBlur(m, (0, 0), 1.0).astype(np.float32) / 255
    a[:800, 1240:, 3] = (a[:800, 1240:, 3] * k).round().astype(np.uint8)
    sv(a, 'k_chasy0')


def v_ped():
    a = belo(x2('011')).round().astype(np.uint8)
    q, b = krupnyi(a, (1960, 870, 2330, 1450))
    print(b)
    sv(po_tushi(q), 'v_ped')


def v_urna():
    a = belo(x2('011')).round().astype(np.uint8)
    q, b = krupnyi(a, (2320, 800, 2990, 1720))
    print(b)
    sv(po_tushi(q), 'v_urna')


def v_cep():
    a = belo(x2('011')).round().astype(np.uint8)
    cv2.fillPoly(a, [np.array([(1300, 1380), (1610, 1380), (1610, 1470), (1600, 1540), (1560, 1590), (1480, 1650), (1300, 1690)], np.int32)], (255, 255, 255))
    q, b = krupnyi(a, (1330, 1400, 2270, 2010))
    print(b)
    sv(po_tushi(q), 'v_cep')


def v_magnit():
    """телефон спиной и магнит сверху; синее сияние рисует код"""
    a = belo(x2('017')).round().astype(np.uint8)
    cv2.fillPoly(a, [np.array([(2000, 573), (2222, 573), (2300, 580), (2303, 612), (2207, 1772), (2213, 1826), (2246, 1856), (2300, 1866), (2300, 2000), (2000, 2000)], np.int32)], (255, 255, 255))
    q, b = krupnyi(a, (2140, 90, 2860, 1890), [(2480, 420)])
    print(b)
    sv(po_tushi(q), 'v_magnit')


def v_tlezh():
    """телефон камерами вверх со столика"""
    a = x2('035').astype(np.float32)
    P_ = [(1928, 1284), (1937, 1258), (1960, 1236), (2030, 1166), (2100, 1097), (2162, 1040), (2190, 1020), (2230, 1014), (2360, 1021), (2490, 1031), (2530, 1040), (2551, 1060), (2555, 1085), (2548, 1115), (2480, 1200), (2402, 1290), (2362, 1335), (2328, 1356), (2280, 1366), (2180, 1361), (2060, 1351), (1962, 1341), (1934, 1322)]
    # стекло колпака чуть высветлило — вернуть глубину
    a = np.clip((a - 40) * 1.12 + 26, 0, 255)
    o = poli(a.round().astype(np.uint8), glad(P_), 0.9)
    q, b = obrez(o)
    print(b)
    sv(po_tushi(q), 'v_tlezh')


def v_lapy():
    """телефон держат лапы: две лапы отдельно, пальцы ложатся поверх нашего телефона. Точки — от центра корпуса, в мерах tel()"""
    import cvet3

    a = np.asarray(Image.open(os.path.join(L6, 'x2', 'lapy_telefon.png')).convert('RGB'))
    a = belo(a).round().astype(np.uint8)
    L = lab_(a)
    t = (L[..., 0] < 66).astype(np.uint8)
    # тонкая тушь корпуса — вон, остаётся толстое: мех, пальцы и их контур
    ya = cv2.morphologyEx(t, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45)))
    k, lb, st, _ = cv2.connectedComponentsWithStats(ya, 8)
    ya = np.isin(lb, [i for i in range(1, k) if st[i, 4] > 40000]).astype(np.uint8)
    t = t & cv2.dilate(ya, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    # за корпусом рука не видна: внутри корпуса остаются только пальцы
    c, h = cv2.findContours(t, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    for i, q in enumerate(c):
        if h[0][i][3] >= 0 and cv2.contourArea(q) < 6000:
            cv2.drawContours(t, [q], -1, 1, -1)
    # обрывки контура корпуса у пальцев — вон
    v = cv2.morphologyEx(t, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    t[:, 925:2120] = v[:, 925:2120]
    A = cv2.GaussianBlur(t.astype(np.float32), (0, 0), 1.1)
    o = np.dstack([a.astype(np.float32), A * 255]).clip(0, 255).round().astype(np.uint8)
    d = cv2.distanceTransform(t, cv2.DIST_L2, 5)
    kr = np.clip(1 - (d - 1) / 2.4, 0, 1)[..., None]
    o[..., :3] = (o[..., :3] * (1 - kr) + np.minimum(o[..., :3], np.array([30, 26, 28])) * kr).round().astype(np.uint8)
    J_ = {}
    for n, x0, x1 in (('lp_l', 0, 1536), ('lp_r', 1536, 3072)):
        q = o[:, x0:x1].copy()
        q = cvet3.kot_cvet(q, ())
        q = q[0] if isinstance(q, tuple) else q
        q, b = obrez(np.clip(q, 0, 255).round().astype(np.uint8))
        z = 1135 / 438
        J_[n] = [round((b[0] + x0 - 1522.5) / z, 2), round((b[1] - 762) / z, 2), round(q.shape[1] / z, 2), round(q.shape[0] / z, 2)]
        sv(q, n)
    json.dump(J_, open(os.path.join(V5, 'lapy.json'), 'w'))
    print(J_)


def v_bezchas2():
    """кот без будильника и без полоски от него: пустая поднятая лапа"""
    a = np.asarray(Image.open(os.path.join(S5, 'k_chasy0.png'))).copy()
    m = np.zeros(a.shape[:2], np.uint8)
    P_ = [(1380, 640), (1838, 640), (1838, 800), (1660, 800), (1634, 775), (1628, 757), (1620, 746), (1610, 737), (1598, 732), (1586, 733), (1577, 736), (1566, 725), (1552, 716), (1540, 713), (1524, 717), (1512, 729), (1509, 734), (1497, 726), (1481, 721), (1465, 724), (1451, 733), (1439, 748), (1431, 765), (1427, 795), (1380, 795)]
    cv2.fillPoly(m, [np.array(P_, np.int32)], 255)
    a[..., 3] = (a[..., 3] * (1 - cv2.GaussianBlur(m, (0, 0), 0.8) / 255.0)).round().astype(np.uint8)
    k, lb, st, _ = cv2.connectedComponentsWithStats((a[..., 3] > 40).astype(np.uint8), 8)
    a[np.isin(lb, [i for i in range(1, k) if st[i, 4] < 6000]), 3] = 0
    sv(a, 'k_chasyb')


def v_list():
    """один листок с пружинными дырками — с горы под стулом"""
    P_ = [(1173, 1349), (1204, 1349), (1201, 1373), (1223, 1373), (1220, 1349), (1237, 1348), (1237, 1372), (1259, 1371), (1255, 1346), (1277, 1345), (1277, 1370), (1301, 1368), (1295, 1343), (1314, 1341), (1313, 1365), (1329, 1363), (1324, 1341), (1343, 1339), (1339, 1362), (1361, 1361), (1355, 1337), (1376, 1335), (1373, 1355), (1394, 1356), (1386, 1334), (1411, 1330), (1422, 1360), (1437, 1400), (1459, 1438), (1492, 1471), (1531, 1503), (1480, 1512), (1440, 1514), (1400, 1524), (1350, 1525), (1300, 1532), (1283, 1536), (1257, 1500), (1227, 1464), (1207, 1424), (1189, 1380)]
    a = np.asarray(Image.open(os.path.join(S5, 'k_stul.png')).convert('RGBA'))
    x0, y0 = 1160, 1320
    q = a[y0:1548, x0:1545].copy()
    m = np.zeros(q.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array([(x - x0, y - y0) for x, y in P_], np.int32)], 255, cv2.LINE_AA)
    q[..., 3] = cv2.GaussianBlur(m, (0, 0), 0.7)
    sv(q, 'v_list')


V = {n: f for n, f in globals().items() if n.startswith('v_')}
if __name__ == '__main__':
    for n in sys.argv[1:] or V:
        V[n]()
