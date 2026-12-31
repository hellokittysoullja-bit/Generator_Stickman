"""Нарисованные кодом вещи новой L05 (тушь и акварель пробы L06): циферблаты, окно «Сдать», листки календаря, столик, колпак, кирпич, неделя.
python3 detali5.py [имя…]"""

from obsch import *
from veschi5 import obrez, glad  # noqa: F401
from glaz5 import lab_  # noqa: F401

T5 = '#1d1716'
cs = lambda a: math.cos(math.radians(a))  # noqa: E731
sn = lambda a: math.sin(math.radians(a))  # noqa: E731


def _cifry(s, c, r, z, n4=True):
    for i in range(60):
        a = i * 6 - 90
        r0 = r * (0.93 if i % 5 else 0.865)
        s.liniya([(c + r0 * cs(a), c + r0 * sn(a)), (c + r * 0.985 * cs(a), c + r * 0.985 * sn(a))], 2.6 if i % 5 else 6, zhiv=0.4)
    for i in range(1, 13):
        if n4 and i % 3:
            continue
        a = i * 30 - 90
        q = r * (0.68 if n4 else 0.70)
        s.tekst(c + q * cs(a), c + q * sn(a) - 1, str(i), z, 'Ruka800', al='m')


def d_cif():
    """циферблат будильника: центр 240, радиус 216"""
    s = Sloi(480, 480)
    _cifry(s, 240, 212, 66)
    s.save('d_cif')


def d_cif12():
    """циферблат с двенадцатью числами, для крупного плана"""
    s = Sloi(480, 480)
    _cifry(s, 240, 212, 46, False)
    s.save('d_cif12')


def d_nast():
    """настенные часы: дерево, кремовый круг"""
    s = Sloi(460, 460)
    Q = krug(230, 226, 206)
    s.ten(Q, 12, 16, a=0.5, myag=3.2)
    s.zaliv(Q, '#f0a860', grad='#e08e48', kray=0.1, volna=0.05)
    s.liniya(Q, 7.5, zam=True)
    q = krug(230, 226, 170)
    s.zaliv(q, '#fffaf0', kray=0.07)
    s.liniya(q, 5.5, zam=True)
    s.liniya(krug(230, 226, 190, a0=200, a1=262), 4.5, '#ffd9a6', zhiv=0.6)
    o = Sloi(460, 460)
    for i in range(60):
        a = i * 6 - 90
        r0 = 152 if i % 5 else 141
        s.liniya([(230 + r0 * cs(a), 226 + r0 * sn(a)), (230 + 161 * cs(a), 226 + 161 * sn(a))], 2.4 if i % 5 else 6, zhiv=0.4)
    for i in (12, 3, 6, 9):
        a = i * 30 - 90
        s.tekst(230 + 110 * cs(a), 226 + 110 * sn(a), str(i), 56, 'Ruka800', al='m')
    del o
    s.save('d_nast')


W5, H5 = 900, 420


def _okno(s, x, y, w, h, col, t):
    Q = pr(x, y, w, h, 32)
    s.ten(Q, 10, 14, a=0.55, myag=2.6)
    s.zaliv(Q, '#fffdf6', kray=0.02, volna=0.008)
    s.zaliv(pr(x, y, w, 66), col, klip=Q, kray=0.03, volna=0.015)
    s.liniya([(x + 3, y + 66), (x + w - 3, y + 66)], 3.6)
    for i, c in enumerate((KR['k'], KR['zh'], KR['z'])):
        s.forma(krug(x + 40 + i * 38, y + 34, 12.5), c, 3.4)
    s.tekst(x + w / 2, y + 34, t, 30, 'Ruka600', al='m')
    return Q


def _papka(s, x, y):
    """стопка листов проекта: график, строки"""
    for i, (dx, dy, r) in enumerate(((22, 20, 0), (11, 10, 0), (0, 0, 0))):
        q = pr(x + dx, y + dy, 190, 232, 10)
        s.ten(q, 4, 6, a=0.25)
        s.forma(q, '#fffdf8', 4)
    s.zaliv(pr(x + 18, y + 20, 110, 15, 5), '#4f78e0', kray=0)
    for j, v in enumerate((150, 132, 144)):
        s.liniya([(x + 20, y + 54 + j * 16), (x + 20 + v, y + 54 + j * 16)], 3.6, '#9a93a0', zhiv=0.5)
    for j, (v, c) in enumerate(((40, '#6db4ff'), (66, '#ffc14d'), (52, '#7ed08a'), (92, '#ff6f66'))):
        s.forma(pr(x + 24 + j * 38, y + 212 - v, 26, v, 3), c, 3)
    s.liniya([(x + 16, y + 213), (x + 174, y + 213)], 3.6)


def d_sdat():
    """окно проекта: до и после нажатия; кнопка — отдельно"""
    for n in (0, 1):
        s = Sloi(W5 + 60, H5 + 70)
        x, y = 26, 22
        Q = _okno(s, x, y, W5, H5, '#c9ecc0' if n else '#cfe0ff', 'Готово' if n else 'Мой проект')
        if n:
            s.vstav(P('galochka'), x + 56, y + 128, 190)
            s.tekst(x + 292, y + 176, 'Проект сдан', 76, 'Ruka800')
            s.tekst(x + 295, y + 262, 'можно выдохнуть', 46, 'Ruka600', '#4b4350')
        else:
            _papka(s, x + 50, y + 106)
            s.tekst(x + 292, y + 152, 'Большой проект', 57, 'Ruka800')
            s.tekst(x + 295, y + 226, 'все страницы на месте', 42, 'Ruka600', '#4b4350')
        s.liniya(Q, 5.8, zam=True)
        s.save(f'd_sdat{n}')
    for n in (0, 1):
        s = Sloi(300, 120)
        X, Y, w, h = 14, 10 + 5 * n, 268, 84
        if not n:
            s.zaliv(pr(X, Y + 9, w, h, 24), '#2c7f3e', kray=0.03)
            s.liniya(pr(X, Y + 9, w, h, 24), 4.4, zam=True)
        Q = pr(X, Y, w, h, 24)
        s.zaliv(Q, '#5fd06e' if not n else '#48b85a', grad='#3fb455' if not n else '#3aa24c', kray=0.05)
        s.zaliv(pr(X + 24, Y + 11, w - 90, 6, 3), '#ffffff', kray=0, a=0.5, pigm=0.3)
        s.liniya(Q, 4.8, zam=True)
        s.tekst(X + w / 2, Y + h / 2 + 1, 'Сдать', 50, 'Ruka800', '#fffdf8', al='m')
        s.save(f'd_kn_sdat{n}')


DN = ('пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс')


def d_listki():
    """листки отрывного календаря 1–14: 300×350"""
    for n in range(1, 15):
        s = Sloi(320, 370)
        Q = pr(8, 8, 300, 346, 12)
        s.zaliv(Q, '#fffdf6', kray=0.04, volna=0.012, grad='#fbf3e4')
        v = (n - 1) % 7 > 4
        s.zaliv(pr(8, 8, 300, 92), '#ff6f66' if v else '#5aa9ff', klip=Q, kray=0.05, volna=0.03)
        s.liniya([(10, 100), (306, 100)], 4)
        s.tekst(158, 54, DN[(n - 1) % 7], 56, 'Ruka800', '#fffdf8', al='m')
        s.tekst(158, 226, str(n), 190, 'Ruka800', '#e2433f' if v else T5, al='m')
        s.liniya(Q, 5.4, zam=True)
        s.save(f'd_l{n}')
    # дощечка под листками: картон, железка сверху, гвоздик
    s = Sloi(420, 520)
    Q = pr(34, 66, 344, 420, 16)
    s.ten(Q, 12, 16, a=0.5, myag=3)
    s.forma(Q, '#e9bd8c', 6, grad='#dca873')
    for i in range(3):
        q = pr(52 + i * 3, 102 + 356 - i * 5, 308 - i * 6, 14, 5)
        s.forma(q, '#fffaf0', 3.4)
    s.liniya(krug(206, 34, 17), 5, '#6b6470', zam=True)
    s.forma(krug(206, 26, 9), '#c9c4cf', 4)
    s.save('d_kal')
    s = Sloi(420, 120)
    q = pr(36, 14, 340, 62, 14)
    s.ten(q, 5, 8, a=0.4)
    s.forma(q, '#c3c0cb', 5.6, grad='#9f9ba9')
    s.zaliv(pr(54, 26, 300, 8, 4), '#ffffff', kray=0, a=0.6, pigm=0.3)
    for i in range(6):
        s.forma(krug(74 + i * 53, 60, 7), '#6b6674', 3)
    s.save('d_skoba')


def d_stolik():
    """табурет под колпак: верх — овал с центром 400,150"""
    s = Sloi(800, 640)
    for x0, x1, w in ((196, 128, 50), (604, 672, 50)):
        q = [(x0 - w / 2, 226), (x0 + w / 2, 226), (x1 + w * 0.42, 612), (x1 - w * 0.42, 612)]
        s.forma(q, '#f0b06c', 6, grad='#dd9450')
    s.forma([(368, 236), (432, 236), (424, 556), (376, 556)], '#d8924f', 6)
    v = krug(400, 196, 356, 116)
    s.ten(v, 0, 14, a=0.35)
    # бок столешницы
    b = [(44, 148)] + [(400 + 356 * cs(a), 196 + 116 * sn(a)) for a in range(180, -1, -4)] + [(756, 148)]
    s.zaliv(b, '#e39d58', grad='#cf8743', kray=0.1)
    s.liniya(b, 6)
    t = krug(400, 150, 356, 116)
    s.zaliv(t, '#ffd09a', grad='#f7bd7d', kray=0.08, volna=0.05)
    for k in (0.8, 0.56, 0.3):
        s.liniya(krug(400 + 20 * k, 150, 356 * k, 116 * k, a0=200 - 60 * k, a1=330 + 30 * k), 2.6, '#dfa062', zhiv=1.4)
    s.liniya(t, 6, zam=True)
    s.save('d_stolik')


def d_kolp():
    """стеклянный колпак: низ — овал с центром 300,600"""
    s = Sloi(600, 700)
    # бок — плавная дуга: снизу почти прямо, сверху круглее
    pl = [(38 + 262 * (1 - (1 - (t / 90) ** 2.5) ** 0.42), 600 - 488 * t / 90) for t in range(0, 91, 3)]
    pl = [(300 - 262 * cs(t) ** 0.62, 600 - 488 * sn(t) ** 1.06) for t in range(0, 90, 3)] + [(300, 112)]
    v = pl + [(600 - x, y) for x, y in pl[-2::-1]]
    niz = [(300 + 262 * cs(a), 600 + 70 * sn(a)) for a in range(0, 181, 5)]
    Q = v + niz
    s.zaliv(Q, '#dcecf8', kray=0.0, volna=0.03, a=0.30, pigm=0.4)
    s.zaliv(krug(300, 600, 262, 70), '#cfe2f2', kray=0.0, volna=0.03, a=0.22, pigm=0.4)
    # блики
    for P_, w in (([(112, 470), (110, 396), (128, 316), (164, 244)], 26), ([(186, 212), (214, 188), (244, 172)], 20), ([(486, 520), (490, 470), (484, 400)], 14), ([(470, 346), (452, 296), (424, 252)], 12)):
        s.liniya(P_, w, '#ffffff', a=0.86, zhiv=0.5, suho=0.05)
    s.liniya([(300 + 262 * cs(a), 600 + 70 * sn(a)) for a in range(182, 359, 4)], 3, '#7d8792', a=0.75)
    s.liniya([(300 + 248 * cs(a), 594 + 62 * sn(a)) for a in range(8, 173, 4)], 7, '#ffffff', a=0.8, zhiv=0.4)
    s.liniya(v, 6.4, '#3a3336')
    s.liniya(niz, 6.4, '#3a3336')
    s.forma(pr(248, 92, 104, 28, 13), '#e4eff8', 5.4, a=0.8)
    s.zaliv(krug(300, 52, 42), '#dcecf8', kray=0.04, a=0.72)
    s.liniya(krug(300, 52, 42), 5.6, '#3a3336', zam=True)
    s.liniya(krug(300, 52, 27, a0=190, a1=262), 7, '#ffffff', a=0.9)
    s.save('d_kolp')


def d_kirp():
    """кирпич: телефон стал кирпичом"""
    s = Sloi(720, 420)
    a = [(40, 150), (520, 108), (680, 178), (196, 236)]
    s.forma([(40, 150), (196, 236), (196, 392), (40, 292)], '#b34a34', 0)
    s.forma([(196, 236), (680, 178), (680, 318), (196, 392)], '#df6f4e', 0, grad='#cf5b3c')
    s.forma(a, '#f29a78', 0)
    r = np.random.default_rng(3)
    for _ in range(46):
        t, v = r.random(2)
        x = 206 + 464 * t
        y = 244 - 58 * t + (142 - 14 * t) * v
        s.zaliv(krug(x, y, 3 + 5 * r.random(), 2 + 3 * r.random()), '#a8452f' if r.random() < 0.6 else '#f3a486', kray=0, a=0.65)
    for _ in range(20):
        t, v = r.random(2)
        s.zaliv(krug(60 + 470 * t + 150 * v, 152 - 40 * t + 78 * v, 4 + 4 * r.random(), 2.4), '#d97a59', kray=0, a=0.6)
    for P_ in ([(40, 150), (196, 236), (680, 178), (680, 318), (196, 392), (40, 292)],):
        s.liniya(P_, 8, zam=True)
    s.liniya([(40, 150), (520, 108), (680, 178)], 8)
    s.liniya([(196, 236), (196, 392)], 7)
    s.save('d_kirp')


def d_shl():
    """шлагбаум: стрела (ось — точка 930,60) и тумба"""
    s = Sloi(1010, 120)
    Q = pr(14, 26, 960, 68, 30)
    s.ten(Q, 6, 9, a=0.4)
    s.zaliv(Q, '#fffaf2', kray=0.05, grad='#f1e6da')
    for i in range(6):
        x = 74 + i * 150
        s.zaliv([(x, 20), (x + 74, 20), (x + 40, 100), (x - 34, 100)], '#f2504c', klip=Q, kray=0.05, grad='#dc3c3c')
    s.zaliv(pr(40, 36, 880, 7, 3), '#ffffff', kray=0, a=0.55, pigm=0.3)
    s.liniya(Q, 6.4, zam=True)
    s.save('d_shl_b')
    s = Sloi(260, 560)
    Q = pr(34, 40, 170, 480, 34)
    s.ten(Q, 10, 12, a=0.45)
    s.forma(Q, '#ffc14d', 7, grad='#f0a030')
    s.zaliv([(38, 300), (200, 230), (200, 296), (38, 366)], '#3a3440', klip=Q, kray=0.03)
    s.zaliv([(38, 420), (200, 350), (200, 416), (38, 486)], '#3a3440', klip=Q, kray=0.03)
    s.liniya(Q, 7, zam=True)
    s.forma(pr(16, 500, 206, 44, 12), '#b9b4c2', 6)
    s.save('d_shl_s')
    s = Sloi(140, 140)
    s.forma(krug(70, 70, 50), '#c9c4cf', 7, grad='#a29daa')
    s.forma(krug(70, 70, 17), '#6b6674', 5)
    s.save('d_shl_o')


def d_golova():
    """полотенце на голове: точки слоя kot_plechi, сдвиг 60,120 (мера 1:1 с рисунком кота)"""
    s = Sloi(1180, 860, 1)
    k = lambda P_: [(x + 60, y + 120) for x, y in P_]  # noqa: E731
    v = glad(k([(34, 640), (14, 470), (30, 300), (92, 150), (206, 46), (350, -26), (520, -52), (700, -22), (850, 52), (968, 170), (1040, 320), (1062, 480), (1050, 650), (960, 676), (884, 660), (870, 540), (836, 428), (770, 350), (660, 306), (520, 292), (380, 304), (280, 346), (216, 430), (190, 540), (184, 652), (110, 672)]), 7)
    s.zaliv(v, '#ff9db1', grad='#f98aa1', kray=0.09, volna=0.05)
    # белые полосы у свисающих концов
    for d, w in ((0, 40), (62, 15)):
        for P_ in ([(-10, 560 - d), (90, 578 - d), (240, 566 - d)], [(840, 566 - d), (960, 586 - d), (1090, 566 - d)]):
            q = glad(k(P_ + [(x, y + w) for x, y in P_[::-1]]), 5)
            s.zaliv(q, '#fff8f4', klip=v, kray=0.04)
    # складки
    for P_ in ([(120, 190), (96, 300), (92, 420)], [(214, 96), (176, 210), (164, 330)], [(930, 190), (966, 300), (972, 430)], [(836, 100), (884, 200), (906, 320)], [(330, 30), (300, 120), (286, 214)], [(690, 26), (724, 118), (744, 214)], [(430, 4), (414, 90), (410, 168)], [(590, 0), (606, 84), (612, 160)]):
        s.liniya(glad(k(P_), 6)[:12], 5.4, '#c95f78', a=0.8)
    for x0, x1 in ((40, 180), (890, 1050)):
        for i in range(10):
            x = x0 + (x1 - x0) * i / 9
            s.liniya(k([(x, 652), (x + 2, 690 + 6 * (i % 2))]), 5.6, '#f7a9b8')
    s.liniya(v, 9.5, zam=True)
    s.save('d_golova')


def d_kirp2():
    """кирпич стоймя, как телефон: мелом нарисован экран и кнопки"""
    s = Sloi(460, 720)
    pe = [(40, 92), (128, 128), (128, 700), (40, 640)]
    li = [(128, 128), (430, 108), (430, 676), (128, 700)]
    ve = [(40, 92), (330, 76), (430, 108), (128, 128)]
    s.forma(pe, '#b34a34', 0)
    s.forma(li, '#df6f4e', 0, grad='#cf5b3c')
    s.forma(ve, '#f29a78', 0)
    r = np.random.default_rng(6)
    for _ in range(70):
        x, y = 136 + 286 * r.random(), 138 + 540 * r.random()
        s.zaliv(krug(x, y, 3 + 5 * r.random(), 2 + 3 * r.random()), '#a8452f' if r.random() < 0.6 else '#f3a486', kray=0, a=0.6)
    for _ in range(26):
        s.zaliv(krug(48 + 74 * r.random(), 150 + 480 * r.random(), 2.4, 3 + 4 * r.random()), '#8f3a28', kray=0, a=0.6)
    s.liniya([(40, 92), (330, 76), (430, 108), (430, 676), (128, 700), (40, 640)], 8, zam=True)
    s.liniya([(40, 92), (128, 128), (430, 108)], 7.4)
    s.liniya([(128, 128), (128, 700)], 7)
    s.save('d_kirp2')


def d_stolb():
    """столбик с листком календаря: доска-перекладина и колышек (листок кладёт сцена)"""
    s = Sloi(420, 980)
    Q = [(190, 60), (232, 58), (238, 960), (186, 962)]
    s.forma(Q, '#d9a066', 8, grad='#c58a50')
    for y in (150, 320, 470, 640, 800):
        s.liniya([(200, y), (204, y + 40), (201, y + 82)], 3.4, '#9a6a3c', a=0.8)
    P_ = pr(24, 26, 372, 62, 14)
    s.ten(P_, 6, 10, a=0.4)
    s.forma(P_, '#e8b47a', 8, grad='#d99e60')
    s.liniya([(48, 50), (150, 47), (238, 52)], 3.2, '#9a6a3c', a=0.8)
    s.liniya([(200, 68), (300, 66), (372, 70)], 3.2, '#9a6a3c', a=0.8)
    s.save('d_stolb')


def d_ned():
    """неделя: семь клеток, галочки пишет код"""
    s = Sloi(1220, 240)
    for i, d in enumerate(('пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс')):
        q = pr(20 + i * 168, 18, 150, 196, 24)
        s.ten(q, 5, 8, a=0.35)
        s.zaliv(q, '#fffdf6', kray=0.03, volna=0.01)
        s.zaliv(pr(20 + i * 168, 18, 150, 60), '#ff8a7e' if i > 4 else '#7fbcff', klip=q, kray=0.04)
        s.liniya([(22 + i * 168, 78), (168 + i * 168, 78)], 3.6)
        s.liniya(q, 5.4, zam=True)
        s.tekst(95 + i * 168, 49, d, 40, 'Ruka800', '#fffdf8', al='m')
    s.save('d_ned')


def d_urna():
    """урна без вещей: зад и перед отдельно, точки — как у v_urna (623×873)"""
    a = np.asarray(Image.open(os.path.join(S5, 'v_urna.png')))
    h, w = a.shape[:2]
    P_ = [(-9, 288), (37, 288), (50, 313), (80, 334), (140, 351), (220, 363), (310, 369), (400, 365), (480, 351), (540, 331), (572, 311), (587, 288), (w + 9, 288), (w + 9, h + 9), (-9, h + 9)]
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.array(P_, np.int32)], 255, cv2.LINE_AA)
    q = a.copy()
    q[..., 3] = np.minimum(q[..., 3], cv2.GaussianBlur(m, (0, 0), 1.0))
    sv(q, 'd_urna_p')
    s = Sloi(w, h, 1)
    v = krug(312, 290, 305, 90)
    s.zaliv(v, '#c3d5ea', kray=0.06)
    s.liniya(v, 7, zam=True)
    n_ = krug(312, 294, 276, 77)
    s.zaliv(n_, '#5b7393', grad='#8aa3c2', kray=0.1)
    s.liniya(n_, 6, zam=True)
    s.save('d_urna_z')


G = {n: f for n, f in globals().items() if n.startswith('d_')}
if __name__ == '__main__':
    for n in sys.argv[1:] or G:
        G[n]()
        print(n, flush=True)
