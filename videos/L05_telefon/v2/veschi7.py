"""Вещи третьей части L05: одно розовое полотенце во всех видах (лежит, катится рулоном, рулон на полке), Техас, замок Гейдельберга,
кружки «1» и «2» с карточки, толпа учеников. python3 veschi7.py [имя…]"""

from veschi6 import *

ROZ, BEL = '#ff9cb0', '#fffaf6'
rn = np.random.RandomState


def pushok(P, sag=15, amp=5.5, sd=1, zam=True):
    """махровый край: по контуру торчат петельки"""
    r = rn(sd)
    P = np.array(P, np.float32)
    if zam:
        P = np.r_[P, P[:1]]
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(8, int(d[-1] / sag))
    out = []
    pl = 0.5 * np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1])
    zn = 1 if pl > 0 else -1
    for i in range(n):
        t = d[-1] * (i + 0.7 * r.rand()) / n
        x, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])
        x2, y2 = np.interp(min(d[-1], t + 2), d, P[:, 0]), np.interp(min(d[-1], t + 2), d, P[:, 1])
        L = math.hypot(x2 - x, y2 - y) or 1
        nx, ny = zn * (y2 - y) / L, -zn * (x2 - x) / L
        a = amp * (0.1 + 1.1 * r.rand() ** 2)
        q = 3 + 5 * r.rand()
        out += [(x, y), (x + nx * a + (x2 - x) / L * q, y + ny * a + (y2 - y) / L * q)]
    return out


def mahra(s, b, n, sd, kl=None):
    """петельки махры: короткие мазки светлее и темнее"""
    r = rn(sd)
    x0, y0, x1, y1 = b
    for i in range(n):
        x, y = x0 + r.rand() * (x1 - x0), y0 + r.rand() * (y1 - y0)
        if kl is not None and cv2.pointPolygonTest(np.array(kl, np.float32), (float(x), float(y)), False) < 0:
            continue
        w = 5 + 7 * r.rand()
        s.liniya([(x, y), (x + w * 0.5, y + 3 - 6 * r.rand()), (x + w, y)], 2.1, ('#ffd0d9', '#ef7f98', '#ffb9c7')[i % 3], zhiv=0.3, a=0.55)


def p_flat():
    """полотенце лежит: розовое, пять широких белых полос"""
    w, h, m = 840, 1300, 20
    s = Sloi(w + 2 * m, h + 2 * m)
    Q = pushok(pr(m, m, w, h, 26), 15, 5.5, 3)
    s.ten(Q, 7, 11, a=0.4, myag=3)
    s.zaliv(Q, ROZ, kray=0.07, volna=0.05, pigm=1.5)
    for i in range(5):
        x = m + 84 + i * 150
        s.zaliv([(x + 3 * math.sin(y / 60 + i), y) for y in range(m + 4, m + h - 3, 24)] + [(x + 62 + 3 * math.sin(y / 70 + i * 2), y) for y in range(m + h - 5, m + 3, -24)], BEL, kray=0.03, volna=0.03)
    mahra(s, (m + 8, m + 8, m + w - 16, m + h - 10), 900, 5)
    for y in (m + 30, m + h - 30):
        s.liniya([(m + 8, y), (m + w / 2, y + 3), (m + w - 8, y)], 2.6, '#c9526f', zhiv=0.8, a=0.6)
    s.liniya(Q, 5.4, zam=True)
    s.save('p_flat')


def valik(s, f, x0, x1, y0, y1):
    """объём валика: свет сверху, тень снизу"""
    k = s.k
    y = np.linspace(0, 1, int((y1 - y0) * k), dtype=np.float32)
    v = np.interp(y, [p[0] for p in f], [p[1] for p in f]).astype(np.float32)
    s.c[int(y0 * k) : int(y0 * k) + len(v), int(x0 * k) : int(x1 * k)] *= v[:, None, None]


def p_roll():
    """полотенце катится валиком, вид сверху: ось вдоль, полосы поперёк"""
    w, h, m = 840, 340, 22
    s = Sloi(w + 2 * m, h + 2 * m)
    Q = pushok([(m + 34, m), (m + w - 34, m), (m + w - 6, m + 40), (m + w, m + h / 2), (m + w - 6, m + h - 40), (m + w - 34, m + h), (m + 34, m + h), (m + 6, m + h - 40), (m, m + h / 2), (m + 6, m + 40)], 14, 5.5, 7)
    s.zaliv(Q, ROZ, kray=0.05, volna=0.05, pigm=1.5)
    for i in range(5):
        x = m + 84 + i * 150
        s.zaliv([(x, m + 1), (x + 62, m + 1), (x + 63, m + h - 1), (x, m + h - 1)], BEL, kray=0.03, volna=0.03)
    mahra(s, (m + 12, m + 8, m + w - 18, m + h - 10), 330, 9)
    valik(s, [(0, 0.86), (0.2, 1.03), (0.42, 1.05), (0.7, 0.92), (1, 0.66)], 0, w + 2 * m, m, m + h)
    s.liniya([(m + 10, m + h * 0.72), (m + w * 0.3, m + h * 0.74), (m + w * 0.62, m + h * 0.71), (m + w - 10, m + h * 0.73)], 3.4, '#7a2c40', zhiv=1.5, a=0.75)
    s.liniya(Q, 5.6, zam=True)
    s.save('p_roll')


def p_rulon():
    """рулон на полке, вид в три четверти, как на картинке владельца со шкафом: с торца торчит телефон"""
    W_, H_ = 1320, 600
    s = Sloi(W_, H_)
    cy, ry, rx, xe, xl = 290, 232, 118, 1090, 150
    du = lambda x, z=1.0, a0=90, a1=270, n=40: [(x + rx * z * math.cos(math.radians(a)), cy + ry * z * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
    telo = du(xl) + du(xe, 1, 270, 450)
    s.ten(telo, 6, 26, a=0.5, myag=8)
    T_ = pushok(telo, 15, 6, 11)
    s.zaliv(T_, ROZ, kray=0.05, volna=0.05, pigm=1.5)
    for i in range(4):
        x = xl + 150 + i * 196
        s.zaliv(du(x, 0.985) + du(x + 78, 0.985)[::-1], BEL, kray=0.03, volna=0.03)
    mahra(s, (xl - 90, cy - ry + 10, xe - 90, cy + ry - 12), 420, 13)
    valik(s, [(0, 0.9), (0.16, 1.04), (0.4, 1.05), (0.68, 0.93), (1, 0.64)], 0, W_, cy - ry, cy + ry)
    # торец: витки
    s.zaliv(du(xe, 0.97, 0, 360, 80), '#ff93a9', kray=0.12, volna=0.05)
    mahra(s, (xe - 80, cy - 190, xe + 80, cy + 180), 90, 15, du(xe, 0.9, 0, 360, 60))
    sp = lambda z0, z1, a0, a1: [(xe + rx * (z0 + (z1 - z0) * t) * math.cos(math.radians(a0 + (a1 - a0) * t)), cy + ry * (z0 + (z1 - z0) * t) * math.sin(math.radians(a0 + (a1 - a0) * t))) for t in np.linspace(0, 1, 60)]
    s.liniya(sp(0.97, 0.5, 60, 660), 4.4, '#8a3049', zhiv=1.6)
    s.liniya(pushok(du(xe, 0.99, 0, 360, 80), 15, 5, 17), 4.8, zam=True)
    # телефон торчит из середины: торец с разъёмом
    a = math.radians(-8)
    pv = lambda x, y: (xe + 26 + x * math.cos(a) - y * math.sin(a), cy + 4 + x * math.sin(a) + y * math.cos(a))
    kor = [pv(*q) for q in pr(-74, -46, 176, 92, 26)]
    s.ten(kor, 4, 9, a=0.4, myag=3)
    s.zaliv(kor, '#8f8c98', grad='#6d6a77', kray=0.1)
    s.zaliv([pv(*q) for q in pr(-66, -40, 160, 26, 12)], '#b9b6c1', kray=0.04)
    s.zaliv([pv(*q) for q in pr(-8, -2, 44, 20, 9)], '#2a272c', kray=0)
    for x in (-52, -38, -24, 52, 66, 80):
        s.zaliv([pv(*q) for q in krug(x, 8, 4.6)], '#2a272c', kray=0)
    s.liniya(kor, 5.2, zam=True)
    s.liniya(T_, 5.6, zam=True)
    s.save('p_rulon')


TX = [(-103.04, 36.5), (-100, 36.5), (-100, 34.56), (-99.2, 34.34), (-98.6, 34.15), (-98.1, 34.13), (-97.4, 33.85), (-96.9, 33.95), (-96.6, 33.85), (-95.8, 33.86), (-95.2, 33.9), (-94.5, 33.65), (-94.04, 33.55), (-94.04, 31.99), (-93.8, 31.55), (-93.55, 31.2), (-93.7, 30.6), (-93.75, 30.1), (-93.84, 29.7), (-94.7, 29.35), (-95.1, 29.1), (-95.9, 28.6), (-96.6, 28.3), (-97, 27.9), (-97.3, 27.4), (-97.4, 26.8), (-97.15, 25.96), (-97.6, 25.9), (-98.3, 26.1), (-99.1, 26.4), (-99.45, 27), (-99.5, 27.5), (-100.3, 28.3), (-100.7, 29.1), (-101.4, 29.77), (-102.3, 29.88), (-102.7, 29.7), (-103.1, 28.98), (-104, 29.3), (-104.5, 29.65), (-104.9, 30.6), (-106, 31.4), (-106.5, 31.78), (-106.62, 32), (-103.06, 32)]


def zv5(x, y, r, a0=-90):
    return [(x + (r if i % 2 == 0 else r * 0.42) * math.cos(math.radians(a0 + i * 36)), y + (r if i % 2 == 0 else r * 0.42) * math.sin(math.radians(a0 + i * 36))) for i in range(10)]


def v_tehas():
    """Техас: контур штата, цвета его флага, белая звезда"""
    k = 62
    P = [((a + 106.7) * 0.857 * k + 30, (36.6 - b) * k + 26) for a, b in TX]
    s = Sloi(770, 740)
    s.ten(P, 10, 14, a=0.4, myag=4)
    s.zaliv(P, '#f2625a', grad='#e8504c', kray=0.09, volna=0.05)
    s.zaliv([(20, 20), (330, 20), (330, 720), (20, 720)], '#4f86d9', kray=0, volna=0.05, klip=P)
    s.zaliv([(330, 20), (760, 20), (760, 322), (330, 322)], '#fff8f2', kray=0, volna=0.04, klip=P)
    s.zaliv(zv5(266, 376, 60), '#fffdf6', kray=0.03)
    s.liniya(zv5(266, 376, 60), 4, zam=True)
    s.liniya(P, 7, zam=True, zhiv=0.7)
    s.save('v_tehas')


def v_zamok():
    """замок над рекой: красный песчаник, башни, флаг — Гейдельберг"""
    s = Sloi(860, 760)
    K_, T_, O_ = '#e0876f', '#c96f5b', '#6a4038'
    holm = [(20, 730), (60, 640), (190, 590), (430, 574), (680, 588), (800, 640), (842, 730)]
    s.zaliv(holm, '#a9cf86', grad='#8fbb70', kray=0.07, volna=0.06)
    s.liniya(holm, 5, zam=True)

    def bash(x, y, w, h, kr, zn=1):
        q = pr(x, y, w, h, 5)
        s.ten(q, 8, 4, a=0.3)
        s.zaliv(q, K_, grad=T_, kray=0.08, volna=0.06)
        for i in range(int(h / 44)):
            for j in range(int(w / 52)):
                if (i * 7 + j * 3) % 4 == 0:
                    s.liniya([(x + 14 + j * 50 + (i % 2) * 16, y + 28 + i * 44), (x + 40 + j * 50 + (i % 2) * 16, y + 28 + i * 44)], 2.4, '#a65645', zhiv=0.5)
        s.liniya(q, 5.4, zam=True)
        if kr == 'k':
            P = [(x - 16, y + 4), (x + w * 0.2, y - 60), (x + w / 2, y - 128), (x + w * 0.8, y - 60), (x + w + 16, y + 4)]
            s.zaliv(P, '#6f8fb5', grad='#56779f', kray=0.09)
            s.liniya(P, 5.4, zam=True)
        else:
            for i in range(int(w / 40)):
                z = pr(x + 4 + i * 40, y - 22, 24, 26, 2)
                s.zaliv(z, K_, kray=0.08)
                s.liniya(z, 4.4, zam=True)

    def okna(x, y, n, dx, h=62):
        for i in range(n):
            q = [(x + i * dx - 14, y + h)] + [(x + i * dx + 14 * math.cos(math.radians(a)), y + 14 * math.sin(math.radians(a))) for a in np.linspace(180, 360, 10)] + [(x + i * dx + 14, y + h)]
            s.zaliv(q, '#ffd97a', grad='#ffc14d', kray=0.05)
            s.liniya(q, 3.6, O_, zam=True)

    bash(230, 300, 390, 300, 'z')
    bash(110, 230, 140, 372, 'k')
    bash(600, 262, 156, 336, 'z')
    bash(378, 210, 104, 110, 'k')
    okna(280, 360, 4, 96)
    okna(290, 470, 1, 96)
    okna(562, 470, 1, 96)
    okna(180, 306, 1, 60)
    okna(180, 424, 1, 60)
    okna(650, 330, 2, 58)
    okna(650, 450, 2, 58)
    okna(430, 246, 1, 60, 44)
    v = [(376, 600)] + [(424 + 48 * math.cos(math.radians(a)), 512 + 48 * math.sin(math.radians(a))) for a in np.linspace(180, 360, 14)] + [(472, 600)]
    s.zaliv(v, '#5b3a34', kray=0)
    s.liniya(v, 5, zam=True)
    s.liniya([(430, 86), (431, 60), (429, 34), (430, 6)], 6)
    for i, c in enumerate(('#2b2728', '#e2433f', '#ffc83d')):
        s.zaliv([(433, 10 + i * 17), (520, 14 + i * 17), (518, 32 + i * 17), (433, 28 + i * 17)], c, kray=0.03)
    s.liniya([(433, 10), (520, 14), (516, 65), (433, 61)], 4.4, zam=True)
    s.save('v_zamok')


def v_krug12():
    """кружки «1» и «2» — те же, что на карточке «Схема»"""
    for n, c, g in ((1, '#7fbcff', '#5aa0f2'), (2, '#ffa94a', '#ff8b2b')):
        s = Sloi(320, 330)
        q = krug(156, 156, 138)
        s.ten(q, 7, 11, a=0.45, myag=3)
        s.zaliv(q, c, grad=g, kray=0.1, volna=0.05)
        s.liniya(krug(146, 142, 112, a0=200, a1=285), 7, '#ffffff', zhiv=0.6, a=0.7)
        s.liniya(q, 8, zam=True)
        s.tekst(156, 158, str(n), 190, R8, al='m')
        s.save(f'v_kr{n}')


def u_fon():
    """ученики и учёная без белого листа: фон снаружи и просветы под партой прозрачные, за дверью — другая комната"""
    from PIL import Image as I

    for n, o in (('u_1', 'uf_1'), ('u_2', 'uf_2'), ('u_3', 'uf_3'), ('uchen', 'uf_n')):
        a = np.array(I.open(os.path.join(S5, n + '.png')).convert('RGBA'))
        h, w = a.shape[:2]
        rgb = a[..., :3].astype(np.float32) * (a[..., 3:] / 255.0) + 255 * (1 - a[..., 3:] / 255.0)
        if n == 'u_1':  # телефон экраном вниз: вместо трёх пятен по углам — один блок с тремя камерами
            m = np.zeros((h, w), np.uint8)
            for x, y, rx, ry in ((735, 704, 26, 14), (664, 748, 19, 9), (724, 764, 19, 9)):
                cv2.ellipse(m, (x, y), (rx, ry), -8, 0, 360, 255, -1)
            u8 = cv2.inpaint(rgb.round().astype(np.uint8), m, 5, cv2.INPAINT_TELEA)
            z = 6
            x0, y0, x1, y1 = 600, 660, 850, 810
            b_ = cv2.resize(u8[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
            t = lambda P: np.round((np.array(P, np.float32) - (x0, y0)) * z).astype(np.int32)
            B0, eu, ev = np.array([729, 694.0]), np.array([0.955, 0.25]), np.array([-0.84, 0.545])
            q = lambda a, b: B0 + eu * a + ev * b
            bl = [q(8, 6), q(46, 6), q(50, 10), q(50, 40), q(46, 44), q(8, 44), q(4, 40), q(4, 10)]
            cv2.fillPoly(b_, [t(bl)], (133, 143, 170), cv2.LINE_AA)
            cv2.polylines(b_, [t(bl)], True, (40, 36, 44), 11, cv2.LINE_AA)
            for a_, c_ in ((16, 16), (16, 34), (37, 25)):
                P = [q(a_ + 7.6 * math.cos(v), c_ + 7.6 * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 40)]
                cv2.fillPoly(b_, [t(P)], (52, 50, 62), cv2.LINE_AA)
                cv2.polylines(b_, [t(P)], True, (22, 19, 22), 9, cv2.LINE_AA)
                cv2.circle(b_, tuple(int(v) for v in t([q(a_ - 1.5, c_ - 1.5)])[0]), 9, (190, 200, 225), -1, cv2.LINE_AA)
            u8[y0:y1, x0:x1] = cv2.resize(b_, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
            rgb = u8.astype(np.float32)
        be = ((rgb.min(2) > 240) & (rgb.max(2) - rgb.min(2) < 12)).astype(np.uint8)
        k, L, st, _ = cv2.connectedComponentsWithStats(be, connectivity=4)
        f = np.zeros((h, w), np.uint8)
        for i in range(1, k):
            x, y, ww, hh, S_ = st[i]
            kr = x == 0 or y == 0 or x + ww >= w or y + hh >= h
            pod = n != 'uchen' and S_ > 1500 and y > 0.62 * h and y + hh < 0.93 * h
            if kr or pod:
                f[L == i] = 255
        if n == 'u_3':
            f[:, 806:] = np.where(be[:, 806:] > 0, 255, f[:, 806:])
        q = cv2.erode(255 - f, np.ones((3, 3), np.uint8))
        q = cv2.GaussianBlur(q, (0, 0), 0.9)
        b = np.dstack([rgb.round().astype(np.uint8), q])
        if n == 'u_3':
            d = np.zeros((h, w), np.uint8)
            cv2.fillPoly(d, [np.array([(842, 60), (1184, 26), (1184, 890), (1090, 846), (842, 838)], np.int32)], 255)
            d = cv2.GaussianBlur(d, (0, 0), 1.2).astype(np.float32)[..., None] / 255
            g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            kom = np.array([206, 228, 255], np.float32) * (1 - g) + np.array([238, 246, 255], np.float32) * g
            kom = np.where(np.arange(h)[:, None, None] > 700, np.array([244, 214, 176], np.float32), kom)
            be_ = np.clip((rgb.min(2, keepdims=True) - 205) / 40, 0, 1)
            m = d * be_
            e = np.zeros((h, w), np.uint8)
            cv2.fillPoly(e, [np.array([(809, 58), (1184, 22), (1269, 2), (1269, 934), (1184, 890), (842, 842), (809, 842)], np.int32)], 255)
            b = np.dstack([(rgb * (1 - m) + kom * m).round().astype(np.uint8), np.maximum(q, e)])
        I.fromarray(b).save(os.path.join(S5, o + '.png'))
        print(o, b.shape)


def v_ukaz():
    """дорожный указатель: столб и две стрелки — «работа» рядом, «телефон» далеко"""
    s = Sloi(120, 760)
    q = pr(38, 10, 44, 736, 14)
    s.ten(q, 8, 4, a=0.4)
    s.zaliv(q, '#d9a066', grad='#bf8449', kray=0.1, volna=0.06)
    for x in (52, 66):
        s.liniya([(x, 30), (x + 2, 260), (x - 2, 500), (x, 730)], 2.4, '#9a6534', zhiv=0.7)
    s.liniya(q, 5.6, zam=True)
    s.save('v_uk_stolb')
    for n, t, zn, c, g, w in (('l', 'работа', -1, '#9ddf8a', '#7fcf6c', 520), ('r', 'телефон', 1, '#ffb3bf', '#ff93a6', 580)):
        s = Sloi(w, 190)
        P = [(w - 24, 26), (110, 26), (20, 92), (110, 158), (w - 24, 158)] if zn < 0 else [(24, 26), (w - 110, 26), (w - 20, 92), (w - 110, 158), (24, 158)]
        s.ten(P, 7, 10, a=0.45, myag=3)
        s.zaliv(P, c, grad=g, kray=0.09, volna=0.05)
        s.liniya(P, 6.5, zam=True)
        x0 = w - 48 if zn < 0 else 48
        s.zaliv(krug(x0, 92, 8), '#8a5b33', kray=0)
        s.tekst(w / 2 + (14 if zn < 0 else -10), 94, t, 88 if zn < 0 else 90, R8, al='m')
        s.save(f'v_uk_{n}')


def dver_ramka(a, dx=806):
    """косяк и створка — белые, как в рисунке: голубое и песочное из коридора не заходит за проём"""
    h, w = a.shape[:2]
    m = np.zeros((h, w), np.uint8)
    pr = np.array([(66, 119), (377, 84), (377, 900), (289, 861), (66, 852)], np.int32) + (dx, 0)
    ob = np.array([(2, 0), (463, 0), (463, 944), (377, 900), (60, 856), (2, 850)], np.int32) + (dx, 0)
    cv2.fillPoly(m, [ob], 1)
    cv2.fillPoly(m, [pr], 0)
    c = a[..., :3].astype(np.float32)
    y = c.mean(2)
    r = c[..., 0] - c[..., 2]
    k = m * np.clip(np.maximum(-r - 7, r - 22) / 8, 0, 1) * np.clip((y - 120) / 70, 0, 1)
    k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 0.8)[..., None] * m[..., None]
    z = y - cv2.GaussianBlur(y, (0, 0), 9)
    b = np.array([254, 248, 244], np.float32) + z[..., None]
    a[..., :3] = (c * (1 - k) + b * k).clip(0, 255).round().astype(np.uint8)
    return a


def dv_kom():
    """дверь в коридор: та же, что у третьего ученика, только без табуретки"""
    from PIL import Image as I

    u = dver_ramka(np.array(I.open(os.path.join(S5, 'uf_3.png')).convert('RGBA')))
    u[751:777, 1058:1087] = u[751:777, 1018:1047]  # серый обрубок под ножкой табуретки — это её тень
    I.fromarray(u).save(os.path.join(S5, 'uf_3.png'))
    a = u[:, 806:].copy()
    h, w = a.shape[:2]
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.array([(100, 540), (352, 540), (352, 800), (330, 820), (90, 806)], np.int32)], 255)
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    kom = np.array([206, 228, 255], np.float32) * (1 - g) + np.array([238, 246, 255], np.float32) * g
    kom = np.where(np.arange(h)[:, None, None] > 700, np.array([244, 214, 176], np.float32), kom)
    v = cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32)[..., None] / 255
    a[..., :3] = (a[..., :3] * (1 - v) + kom * v).round().astype(np.uint8)
    b = a[:, :, :3].copy()
    cv2.line(b, (w - 3, 3), (w - 3, 934), TUSH, 5, cv2.LINE_AA)
    a[..., :3] = b
    a[3:936, w - 7 :, 3] = 255
    a = a[: 945]
    m = np.zeros(a.shape[:2], np.uint8)  # угол чужого стола внизу и белый уголок над створкой
    cv2.fillPoly(m, [np.array([(0, 826), (5, 838), (10, 851), (38, 853), (44, 944), (0, 944)], np.int32)], 1)
    cv2.fillPoly(m, [np.array([(300, 0), (300, 29), (360, 21), (421, 15), (436, 18), (447, 25), (455, 22), (463, 17), (463, 0)], np.int32)], 1)
    a[m > 0] = 0
    I.fromarray(dver_ramka(a, 0)).save(os.path.join(S5, 'dv_kom.png'))
    print('dv_kom', a.shape)


def u_tolpa():
    """толпа: те же ученики мелко, свитера разных цветов"""
    from PIL import Image as I

    KR = [(1, None), (2, None), (3, None), (1, 28), (2, 135), (3, 14), (1, 145), (3, 95)]
    for i, (n, h) in enumerate(KR):
        a = np.array(I.open(os.path.join(S5, f'uf_{n}.png')).convert('RGBA'))
        if n == 3:
            a = a[:, :806]
        if n == 2:
            a = a[:, :836]
        if h is not None:
            q = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2HSV).astype(np.float32)
            H0 = {1: (98, 124), 2: (166, 184), 3: (36, 80)}[n]
            hh = q[..., 0].copy()
            if n == 2:
                hh[hh < 12] += 180
            y0, y1 = {1: (420, 720), 2: (500, 800), 3: (500, 800)}[n]
            m = ((hh >= H0[0]) & (hh <= H0[1]) & (q[..., 1] > 26)).astype(np.uint8)
            m[:y0] = 0
            m[y1:] = 0
            m = cv2.morphologyEx(m * 255, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
            mm = cv2.GaussianBlur(m, (0, 0), 1.6).astype(np.float32)[..., None] / 255
            q[..., 0] = h
            q[..., 1] = np.clip(q[..., 1] * 1.35 + 26, 0, 255)
            b = cv2.cvtColor(q.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
            a[..., :3] = (a[..., :3] * (1 - mm) + b * mm).round().astype(np.uint8)
        im = I.fromarray(a)
        im = im.resize((round(im.width * 0.42), round(im.height * 0.42)), I.LANCZOS)
        im.save(os.path.join(S5, f'um_{i}.png'))
    print('um', len(KR))


V7 = {n: f for n, f in list(globals().items()) if n in ('p_flat', 'p_roll', 'p_rulon', 'v_tehas', 'v_zamok', 'v_krug12', 'u_fon', 'u_tolpa', 'v_ukaz', 'dv_kom')}
if __name__ == '__main__':
    for n in sys.argv[1:] or V7:
        V7[n]()
