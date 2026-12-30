"""Вещи для стола: договор с самим собой, отпечатки лап, полотенце."""

from ekran import *

LX, LY = 1120, 860


def otpech(s, x, y, k=1, r=0, c='#ff7a4d'):
    """отпечаток лапы краской"""
    ca, sa = math.cos(r), math.sin(r)
    t = lambda P: [(x + (a * ca - b * sa) * k, y + (a * sa + b * ca) * k) for a, b in P]
    podush = [
        (
            52 * math.cos(a) * (1 + 0.10 * math.cos(3 * a + math.pi / 2)),
            30 + 38 * math.sin(a) * (1 - 0.12 * math.cos(2 * a)),
        )
        for a in np.linspace(0, 2 * math.pi, 46)[:-1]
    ]
    for P in (
        podush,
        krug(-62, -22, 17, 23, n=30),
        krug(-25, -52, 18, 25, n=30),
        krug(22, -53, 18, 25, n=30),
        krug(60, -24, 17, 23, n=30),
    ):
        s.zaliv(t(P), c, kray=0.16, volna=0.12, pigm=1.5, a=0.93)


def dogovor():
    s = Sloi(LX + 60, LY + 70)
    x, y = 26, 40
    Q = [(x, y + 6), (x + LX - 4, y), (x + LX, y + LY - 6), (x + 6, y + LY)]
    s.ten(Q, 8, 12, a=0.42, myag=2.6)
    s.zaliv(Q, '#fffaf0', fak='bumaga', kray=0.03, volna=0.012)
    s.liniya(Q, 6, zam=True)
    s.zaliv(
        [
            (x + LX / 2 - 92, y - 26),
            (x + LX / 2 + 88, y - 32),
            (x + LX / 2 + 92, y + 26),
            (x + LX / 2 - 88, y + 32),
        ],
        '#7f9ccc',
        kray=0.12,
        volna=0.08,
        a=0.92,
    )
    s.tekst(x + LX / 2, y + 118, 'Договор', 104, 'Ruka800', al='m')
    s.liniya(
        [
            (x + LX / 2 - 230, y + 184),
            (x + LX / 2 - 60, y + 178),
            (x + LX / 2 + 120, y + 186),
            (x + LX / 2 + 236, y + 179),
        ],
        11,
        KR['k'],
        zhiv=1.6,
        suho=0.6,
    )
    s.tekst(x + LX / 2, y + 268, 'Я и я решили:', 58, 'Ruka600', al='m')
    s.tekst(x + LX / 2, y + 352, 'сразу в телефон не лезть', 64, 'Ruka800', al='m')
    for X, t in ((x + 86, 'Я'), (x + LX / 2 + 60, 'Тоже я')):
        s.tekst(X, y + LY - 96, t, 48, 'Ruka600')
        w = shr('Ruka600', 48 * s.k).getlength(t) / s.k
        s.liniya([(X + w + 18, y + LY - 76), (X + 430, y + LY - 80)], 4.4)
    s.save('dogovor')


def pechati():
    for n, r in (('pech_l', -0.14), ('pech_r', 0.12)):
        s = Sloi(260, 240)
        otpech(s, 130, 124, 1.42, r)
        s.save(n)


PW, PH = 1230, 800


def polotence():
    """полотенце: белые полосы у краёв, строчка, бахрома; отвороты — изнанка, светлее"""
    B, I = '#ee8792', '#f7a9b1'

    def bah(s, x, y0, y1, zn):
        for i in range(int((y1 - y0) / 17)):
            yy = y0 + 9 + i * 17
            s.liniya(
                [
                    (x, yy),
                    (x + zn * 17, yy + 2 * math.sin(i * 2.1)),
                    (x + zn * 31, yy + 4 * math.sin(i * 1.3)),
                ],
                4.6,
                '#fff3ee' if i % 2 else '#f9d3d5',
                zhiv=1.4,
            )

    s = Sloi(PW + 90, PH + 50)
    x, y = 44, 18
    Q = pr(x, y, PW, PH, 10)
    bah(s, x, y, y + PH, -1)
    bah(s, x + PW, y, y + PH, 1)
    s.ten(Q, 6, 10, a=0.4, myag=2.6)
    s.zaliv(Q, B, kray=0.07, volna=0.05, pigm=1.6)
    for X in (x + 52, x + 92, x + PW - 66, x + PW - 106):
        s.zaliv(pr(X, y + 2, 15, PH - 4), '#fff6f0', kray=0.02, volna=0.03)
    s.liniya(Q, 6, zam=True)
    s.save('pol_osnova')
    for n, w, zn in (('pol_levo', 430, 1), ('pol_pravo', 430, -1)):
        s = Sloi(w + 60, PH + 50)
        X = 14 if zn > 0 else 46
        Q = pr(X, y, w, PH, 10)
        bah(s, X + w if zn > 0 else X, y, y + PH, zn)
        s.ten(Q, 6, 8, a=0.36, myag=2.4)
        s.zaliv(Q, I, kray=0.07, volna=0.05, pigm=1.6)
        for d in (52, 92):
            s.zaliv(
                pr((X + w - d - 15) if zn > 0 else (X + d), y + 2, 15, PH - 4),
                '#fffaf6',
                kray=0.02,
                volna=0.03,
            )
        s.liniya(Q, 6, zam=True)
        s.save(n)


def krivaya(P, n=14, zam=False):
    """плавная кривая через точки"""
    P = [np.array(p, float) for p in P]
    Q = (
        ([P[-1]] + P + [P[0], P[1]])
        if zam
        else ([2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]])
    )
    o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for i in range(n):
            t = i / n
            o.append(
                tuple(
                    0.5
                    * (
                        2 * b
                        + (c - a) * t
                        + (2 * a - 5 * b + 4 * c - d) * t * t
                        + (3 * b - a - 3 * c + d) * t**3
                    )
                )
            )
    return o if zam else o + [tuple(P[-1])]


def sekundomer():
    """секундомер: жёлтый ободок, кремовый циферблат; стрелка и сектор — в движке"""
    s = Sloi(480, 560)
    x, y, r = 240, 316, 196
    s.forma(pr(x - 20, 76, 40, 50, 6), '#b9bed0', 5)
    s.forma(pr(x - 40, 28, 80, 54, 16), '#f2524f', 5.4, kray=0.08)
    s.zaliv(pr(x - 28, 36, 30, 7, 3), '#ffffff', kray=0, a=0.5)
    ca = math.cos(math.radians(45))
    q = lambda a, b: (x + (r + a) * ca - b * ca, y - (r + a) * ca - b * ca)
    s.forma([q(-6, -15), q(26, -15), q(26, 15), q(-6, 15)], '#b9bed0', 4.6)
    s.forma([q(22, -25), q(52, -25), q(52, 25), q(22, 25)], '#ffc63a', 5)
    s.zaliv(krug(x, y, r), '#ffc63a', grad='#f7ab2e', kray=0.1, volna=0.05)
    s.zaliv(krug(x, y, r - 13, a0=196, a1=252), '#ffe79a', kray=0) if 0 else None
    s.liniya(krug(x, y, r, n=90), 7.5, zam=True)
    s.zaliv(krug(x, y, r - 34), '#fffdf6', kray=0.05, volna=0.012, fak='bumaga')
    s.liniya(krug(x, y, r - 34, n=90), 5.4, zam=True)
    s.liniya(krug(x, y, r - 16, a0=200, a1=250, n=20), 7, '#fff0b8', suho=0.4)
    for i in range(60):
        a = math.radians(i * 6 - 90)
        b = i % 5 == 0
        r0 = r - (64 if b else 54)
        r1 = r - 44
        s.liniya(
            [
                (x + r0 * math.cos(a), y + r0 * math.sin(a)),
                (x + r1 * math.cos(a), y + r1 * math.sin(a)),
            ],
            5 if b else 2.6,
            zhiv=0.5,
        )
    for t, a in (('60', -90), ('15', 0), ('30', 90), ('45', 180)):
        a = math.radians(a)
        s.tekst(
            x + (r - 92) * math.cos(a),
            y + (r - 90) * math.sin(a),
            t,
            36,
            'Ruka800',
            al='m',
        )
    s.save('sek3')


def taimer():
    """экран ноутбука: таймер на 15 секунд; сектор и цифра — в движке"""
    s = Sloi(1920, VYS, 1)
    f = fon()
    s.vstav(f.img(), 0, 0, 1920, VYS)
    menu(s, '11:20')
    x, y, w, h = 430, 86, 1060, 1150
    Q = pr(x, y, w, h, 26)
    s.ten(Q, 8, 14, a=0.4, myag=4)
    s.zaliv(Q, '#fffdf6', kray=0.03, volna=0.01, fak='bumaga')
    s.zaliv(pr(x, y, w, 70, 26), '#ffe2b4', klip=Q, kray=0.03)
    s.liniya([(x, y + 70), (x + w, y + 70)], 5)
    s.liniya(Q, 7, zam=True)
    for i, c in enumerate((KR['k'], KR['zh'], KR['z'])):
        s.forma(krug(x + 44 + i * 46, y + 36, 15), c, 4)
    s.tekst(x + w / 2, y + 37, 'Таймер', 42, 'Ruka800', al='m')
    X, Y, R_ = 960, 712, 450
    s.zaliv(krug(X, Y, R_, n=90), '#fff8e8', kray=0.05, volna=0.02)
    s.liniya(krug(X, Y, R_, n=90), 16, zam=True)
    for i in range(15):
        a = math.radians(i * 24 - 90)
        s.liniya(
            [
                (X + (R_ - 66) * math.cos(a), Y + (R_ - 66) * math.sin(a)),
                (X + (R_ - 22) * math.cos(a), Y + (R_ - 22) * math.sin(a)),
            ],
            13,
            zhiv=0.5,
        )
    s.save('ek_taim')


DELA = ('файл', 'письма', 'к зубному', 'за свет')


def bloknot():
    """листок с делами на неделю"""
    w, h = 1120, 980
    s = Sloi(w + 80, h + 110)
    x, y = 40, 60
    Q = pr(x, y, w, h, 20)
    for d in (16, 8):
        s.forma([(a + d, b + d) for a, b in Q], '#f4ead6', 4)
    s.zaliv(Q, '#fffdf4', fak='bumaga', kray=0.03, volna=0.012)
    s.zaliv(pr(x, y, w, 64, 20), '#8fb2ea', klip=Q, kray=0.05)
    for i in range(5):
        Y = y + 262 + i * 150
        s.liniya([(x + 36, Y), (x + w - 36, Y + 2)], 2.6, '#a9c1e6', zhiv=0.6, a=0.8)
    s.liniya(Q, 6.4, zam=True)
    s.liniya([(x, y + 64), (x + w, y + 64)], 4.4)
    for i in range(12):
        X = x + 58 + i * (w - 116) / 11
        s.zaliv(krug(X, y + 36, 10), '#4a4350', kray=0)
        s.liniya(
            [
                (X, y + 36),
                (X - 3, y + 4),
                (X + 3, y - 26),
                (X + 15, y - 26),
                (X + 15, y + 2),
            ],
            8,
        )
        s.liniya(
            [(X + 1, y + 30), (X - 2, y + 4), (X + 4, y - 22), (X + 13, y - 23)],
            3.6,
            '#dfe3ee',
            zhiv=0.6,
        )
    s.tekst(x + 74, y + 186, 'На неделю', 98, 'Ruka800')
    s.liniya(
        [(x + 76, y + 246), (x + 230, y + 240), (x + 400, y + 248), (x + 560, y + 241)],
        10,
        KR['k'],
        zhiv=1.6,
        suho=0.6,
    )
    for i, t in enumerate(DELA):
        Y = y + 356 + i * 150
        s.forma(pr(x + 80, Y - 34, 66, 66, 10), '#fffdf8', 6)
        s.tekst(x + 186, Y, t, 92, 'Ruka600')
    s.save('bloknot')


def karandash():
    """карандаш остриём вниз; остриё — (60,706)"""
    s = Sloi(120, 720)
    x = 60
    s.forma(pr(x - 30, 16, 60, 64, 18), '#f7909a', 5)
    s.forma(pr(x - 31, 74, 62, 44, 4), '#c6cada', 5)
    for d in (88, 102):
        s.liniya([(x - 29, d), (x + 29, d + 1)], 3)
    y0, y1 = 118, 590
    for a, b, c in ((-31, -12, '#ffd45c'), (-12, 12, '#ffc02e'), (12, 31, '#f0a41c')):
        s.zaliv([(x + a, y0), (x + b, y0), (x + b, y1), (x + a, y1)], c, kray=0.02)
    s.zaliv(
        [
            (x - 31, y1),
            (x - 22, y1 + 10),
            (x - 12, y1),
            (x, y1 + 12),
            (x + 12, y1),
            (x + 22, y1 + 10),
            (x + 31, y1),
            (x + 7, 700),
            (x - 7, 700),
        ],
        '#fbdcae',
        kray=0.05,
    )
    s.liniya([(x - 12, y0 + 4), (x - 12, y1 - 4)], 2.6, a=0.75)
    s.liniya([(x + 12, y0 + 4), (x + 12, y1 - 4)], 2.6, a=0.75)
    s.liniya(
        [
            (x - 31, y1),
            (x - 22, y1 + 10),
            (x - 12, y1),
            (x, y1 + 12),
            (x + 12, y1),
            (x + 22, y1 + 10),
            (x + 31, y1),
        ],
        3.6,
    )
    s.liniya(
        [
            (x - 31, y0),
            (x - 31, y1),
            (x - 6, 706),
            (x + 6, 706),
            (x + 31, y1),
            (x + 31, y0),
        ],
        5,
    )
    s.zaliv([(x - 14, 668), (x + 14, 668), (x + 5, 710), (x - 5, 710)], TUSH, kray=0)
    s.save('karand')


def stiker():
    """жёлтый листок для пометки"""
    s = Sloi(500, 320)
    Q = krivaya(
        [
            (26, 34),
            (240, 28),
            (462, 32),
            (470, 150),
            (466, 262),
            (420, 286),
            (230, 282),
            (24, 280),
            (20, 150),
        ],
        zam=True,
    )
    s.ten(Q, 7, 11, a=0.4, myag=2.8)
    s.zaliv(Q, '#ffe27a', grad='#ffd658', kray=0.05, volna=0.03)
    s.zaliv(
        krivaya([(466, 262), (448, 268), (428, 262), (420, 286), (446, 276)], zam=True),
        '#fff0b4',
        kray=0.03,
    )
    s.liniya(Q, 5, zam=True)
    s.zaliv(
        [(178, 6), (318, 2), (321, 54), (181, 58)],
        '#8fb2ea',
        kray=0.12,
        volna=0.08,
        a=0.92,
    )
    s.save('stik')


SHN = '#f8e0ae'


def shnur(s, P, w=22):
    P = krivaya(P) if len(P) > 2 else P
    s.liniya(P, w + 9, suho=0.1)
    s.liniya(P, w, SHN, zhiv=0.7, suho=0.1)


def bantik(s, x, y, k=1):
    t = lambda P, z=1: [(x + z * a * k, y + b * k) for a, b in P]
    for z in (-1, 1):
        shnur(s, t([(6, 6), (70, 54), (128, 118), (150, 176)], z), 20 * k)
    for z in (-1, 1):
        shnur(
            s,
            t(
                [
                    (4, 2),
                    (62, -62),
                    (150, -106),
                    (224, -84),
                    (232, -26),
                    (160, 14),
                    (70, 16),
                    (4, 4),
                ],
                z,
            ),
            20 * k,
        )
    s.forma(krug(x, y, 27 * k, 31 * k), SHN, 5)


def bant():
    s = Sloi(560, 360)
    bantik(s, 280, 142, 1.02)
    s.save('bant3')


def svertok():
    """свёрток из полотенца спереди: валик со сгибом, шнур, бант"""
    B, I = '#ee8792', '#f7a9b1'
    s = Sloi(1300, 560)
    x0, x1, y0, y1 = 30, 1270, 150, 540
    Q = krivaya(
        [
            (x0 + 70, y1 - 6),
            (x0 + 8, y1 - 90),
            (x0 + 2, y0 + 170),
            (x0 + 60, y0 + 50),
            (x0 + 190, y0 + 6),
            (650, y0 - 6),
            (x1 - 190, y0 + 6),
            (x1 - 60, y0 + 50),
            (x1 - 2, y0 + 170),
            (x1 - 8, y1 - 90),
            (x1 - 70, y1 - 6),
            (650, y1 + 2),
        ],
        zam=True,
    )
    s.zaliv(Q, B, kray=0.09, volna=0.06, pigm=1.6)
    # подвёрнутый край снизу — изнанка
    N = krivaya(
        [
            (x0 + 92, y1 - 60),
            (x0 + 58, y1 - 118),
            (x0 + 110, y1 - 176),
            (650, y1 - 188),
            (x1 - 110, y1 - 176),
            (x1 - 58, y1 - 118),
            (x1 - 92, y1 - 60),
            (650, y1 - 48),
        ],
        zam=True,
    )
    s.zaliv(N, I, klip=Q, kray=0.07, volna=0.05, pigm=1.5)
    for X in (x0 + 178, x0 + 222, x1 - 222, x1 - 178):
        z = 1 if X < 650 else -1
        L = krivaya([(X + z * 22, y0 + 4), (X + z * 4, y0 + 90), (X, y0 + 206)])
        s.zaliv(
            [(a - 8, b) for a, b in L] + [(a + 8, b) for a, b in L[::-1]],
            '#fff6f0',
            klip=Q,
            kray=0.02,
        )
        L = krivaya([(X, y1 - 178), (X + z * 3, y1 - 120), (X + z * 2, y1 - 54)])
        s.zaliv(
            [(a - 8, b) for a, b in L] + [(a + 8, b) for a, b in L[::-1]],
            '#fffaf6',
            klip=N,
            kray=0.02,
        )
        L = [(X + z * 2, y1 - 46), (X + z * 6, y1)]
        s.zaliv(
            [(a - 8, b) for a, b in L] + [(a + 8, b) for a, b in L[::-1]],
            '#fff6f0',
            klip=Q,
            kray=0.02,
        )
    s.liniya(N, 5, zam=True)
    s.liniya(
        krivaya([(x0 + 16, y1 - 120), (x0 + 70, y1 - 206), (180, y1 - 216)]), 4.4, a=0.8
    )
    s.liniya(
        krivaya([(x1 - 16, y1 - 120), (x1 - 70, y1 - 206), (1120, y1 - 216)]),
        4.4,
        a=0.8,
    )
    s.liniya(Q, 6.6, zam=True)
    shnur(
        s,
        [
            (x0 + 4, y0 + 150),
            (300, y0 + 118),
            (650, y0 + 106),
            (1000, y0 + 118),
            (x1 - 4, y0 + 150),
        ],
    )
    shnur(s, [(650, y0 - 4), (652, y0 + 200), (650, y1 - 1)])
    bantik(s, 650, y0 + 104, 0.98)
    s.save('svertok')


if __name__ == '__main__':
    V = dict(
        dogovor=dogovor,
        pechati=pechati,
        polotence=polotence,
        sekundomer=sekundomer,
        taimer=taimer,
        bloknot=bloknot,
        karandash=karandash,
        bant=bant,
        stiker=stiker,
        svertok=svertok,
    )
    for n in sys.argv[1:] or V:
        V[n]()
