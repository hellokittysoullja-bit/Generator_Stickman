"""Экран ноутбука, нарисованный тушью и акварелью: обои — пейзаж владельца, значки — вырезанные предметы с его картинок."""

import sys
from risovka import *
from PIL import Image

P = lambda n: Image.open(os.path.join(PR, n + '.png'))
VYS = 1296  # экран ноутбука в комнате почти 3:2
OX, OY, OW, OH = 236, 82, 1448, 1056
KR = dict(
    k='#f2524f',
    z='#4fb65a',
    zh='#ffc63a',
    s='#4f94ec',
    o='#ff8a3c',
    f='#8f7be8',
    b='#fffdf8',
)


def obereg():
    """обои: пейзаж владельца без кота — на его месте небо, дорожка и её край тушью, с тем же зерном бумаги"""
    import upscale_x2 as U

    a = np.array(U.x2('94b46fdf')).astype(np.float32)
    h, w = a.shape[:2]
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(
        m,
        [
            2
            * np.array(
                [
                    (740, 290),
                    (900, 290),
                    (1220, 330),
                    (1240, 560),
                    (1400, 560),
                    (1400, 760),
                    (1290, 840),
                    (1290, 935),
                    (838, 945),
                    (838, 850),
                    (790, 700),
                    (740, 560),
                ]
            )
        ],
        1,
    )
    m = cv2.dilate(m, np.ones((9, 9), np.uint8))
    y = np.arange(h) / 2
    L = np.array(
        [
            a[int(2 * v) - 6 : int(2 * v) + 6, 2 * 700 : 2 * 735].mean((0, 1))
            if v < 620 and v > 4
            else a[2 * 610 : 2 * 640, 2 * 760 : 2 * 800].mean((0, 1))
            for v in y[::8]
        ]
    )
    L = np.stack(
        [np.interp(np.arange(h), np.arange(0, h, 8), L[:, i]) for i in range(3)], 1
    )
    L = (
        cv2.GaussianBlur(L.astype(np.float32), (1, 0), 0, sigmaX=1, sigmaY=60)
        if 0
        else L
    )
    doroga = a[2 * 885 : 2 * 925, 2 * 640 : 2 * 700].mean((0, 1))
    F_ = np.repeat(L[:, None], w, 1).astype(np.float32)
    X = np.arange(w) / 2
    gor = np.interp(X, [840, 1215], [856, 842])
    niz = y[:, None] > gor[None]
    F_[niz] = doroga
    g = pole('kraska', h, w, 5)[..., None] * (1 + shum(h, w, 60, 4) * 0.012)[..., None]
    M = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5)[..., None]
    a = a * (1 - M) + F_ * g * M
    q = Sloi(w / 2, h / 2)
    q.liniya([(846, 856), (950, 851), (1080, 847), (1200, 842), (1300, 838)], 3.2)
    T = q.a[..., None]
    a = a * (1 - T) + q.c * T
    return Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8))


def fon():
    s = Sloi(1920, VYS)
    im = obereg()
    w, h = im.size
    p = (w - h * 1920 / VYS) / 2
    s.vstav(im.crop((int(p), 0, int(w - p), h)), 0, 0, 1920, VYS)
    return s


def menu(s, vr='14:05'):
    s.zaliv(pr(0, 0, 1920, 46), '#fffaf2', kray=0.03, volna=0.008, a=0.95)
    s.liniya([(0, 46), (1920, 46)], 3.2)
    g = [(34, 30), (24, 23), (31, 13), (37, 11), (43, 13), (50, 23)]
    s.zaliv(krug(37, 28, 10.5, 8.5), TUSH, kray=0)
    [
        s.zaliv(krug(x, y, 3.7, 4.8), TUSH, kray=0)
        for x, y in ((24.5, 20.5), (32, 13.5), (42, 13.5), (49.5, 20.5))
    ]
    x = 80
    for t, sh in (
        ('Текст', 'Ruka800'),
        ('Файл', 'Ruka600'),
        ('Правка', 'Ruka600'),
        ('Вид', 'Ruka600'),
        ('Помощь', 'Ruka600'),
    ):
        s.tekst(x, 24, t, 23, sh)
        x += shr(sh, 23 * s.k).getlength(t) / s.k + 30
    vremya(s, vr)
    bx = 1748
    for i, r in enumerate((15, 10, 5)):
        s.liniya(krug(bx, 31, r, r, -135, -45, 14), 3.2)
    s.zaliv(krug(bx, 31, 2.6), TUSH, kray=0)
    s.forma(pr(1688, 15, 34, 18, 5), '#fffdf8', 3)
    s.zaliv(pr(1692, 19, 20, 10, 2), KR['z'], kray=0)
    s.zaliv(pr(1723, 20, 4, 8, 1.5), TUSH, kray=0)
    return s


def vremya(s, t, x=1892):
    s.tekst(x, 24, t, 25, 'Ruka800', al='r')
    return s


def ikona(s, x, y, c1, c2, fn, z=92):
    Q = pr(x, y, z, z, 23)
    s.ten(Q, 3, 6, a=0.3)
    s.zaliv(Q, c1, grad=c2, kray=0.06)
    fn(s, x, y, z, Q)
    s.liniya(Q, 4, zam=True)
    s.zaliv(pr(x + 16, y + 7, z - 46, 4, 2), '#ffffff', kray=0, pigm=0.4, a=0.55)


def dok(s):
    n = 10
    z = 92
    g = 16
    W = n * z + (n - 1) * g + 44
    x0 = 960 - W / 2
    y0 = VYS - z - 44
    Q = pr(x0, y0, W, z + 34, 32)
    s.ten(Q, 0, 6, a=0.3)
    s.zaliv(Q, '#fffaf0', a=0.8, kray=0.03, volna=0.01)
    s.liniya(Q, 3.6, zam=True)
    x = x0 + 22
    y = y0 + 17

    def papka(s, x, y, z, Q):
        s.forma(
            [
                (x + 17, y + 30),
                (x + 40, y + 30),
                (x + 48, y + 38),
                (x + 76, y + 38),
                (x + 76, y + 70),
                (x + 17, y + 70),
            ],
            '#ffd66b',
            3.4,
        )
        s.forma(pr(x + 15, y + 44, 63, 28, 5), '#ffe08c', 3.4)

    def pismo(s, x, y, z, Q):
        s.forma(pr(x + 16, y + 27, 60, 42, 6), '#fffdf8', 3.4)
        s.liniya([(x + 19, y + 31), (x + 46, y + 52), (x + 73, y + 31)], 3.4)

    def vst(n, kw, dx=0, dy=0, r=0):
        def f(s, x, y, z, Q):
            im = P(n)
            k = kw * z / max(im.width, im.height)
            s.vstav(
                im,
                x + z / 2 - im.width * k / 2 + dx,
                y + z / 2 - im.height * k / 2 + dy,
                im.width * k,
                r=r,
                klip=Q,
            )

        return f

    def igra(s, x, y, z, Q):
        s.vstav(kart('4948f518').crop((1232, 392, 1392, 552)), x, y, z, z, klip=Q)

    def pole_(s, x, y, z, Q):
        s.vstav(kart('3c3b4781').crop((950, 150, 1090, 290)), x, y, z, z, klip=Q)

    def nota(s, x, y, z, Q):
        s.liniya(
            [(x + 38, y + 64), (x + 38, y + 27), (x + 66, y + 21), (x + 66, y + 58)],
            5,
            col='#fffdf8',
            zhiv=0.5,
        )
        s.zaliv(pr(x + 37, y + 21, 30, 8, 2), '#fffdf8', kray=0)
        s.zaliv(krug(x + 31, y + 65, 9, 7), '#fffdf8', kray=0)
        s.zaliv(krug(x + 59, y + 59, 9, 7), '#fffdf8', kray=0)

    def kal(s, x, y, z, Q):
        s.zaliv(pr(x, y, z, 28, 0), KR['k'], klip=Q, kray=0.03)
        s.tekst(x + z / 2, y + 60, '30', 41, 'Ruka800', al='m')

    for c1, c2, f in (
        ('#6db4ff', '#3d86ea', papka),
        ('#57c2ff', '#2f8fe6', pismo),
        ('#fffdf8', '#fff4e4', kal),
        ('#ff7a72', '#e93f4b', nota),
        ('#8bc4ff', '#8bc4ff', pole_),
        ('#8bc4ff', '#8bc4ff', igra),
        ('#ffd34e', '#ffb52e', vst('klubok', 0.86, 4, 4)),
        ('#9be07b', '#56b957', vst('budilnik', 0.8)),
        ('#ffb067', '#ff8736', vst('popkorn', 0.8)),
        ('#e9e3ff', '#c9bdf6', vst('korzina', 0.82)),
    ):
        ikona(s, x, y, c1, c2, f)
        x += z + g
    X = x0 + 22 + (z + g) + z - 6
    s.forma(krug(X, y + 4, 24, 17), KR['k'], 3.6)
    s.tekst(X, y + 4, '999', 20, 'Ruka800', '#fffdf8', al='m')
    return s


def okno(s):
    x, y, w, h = OX, OY, OW, OH
    Q = pr(x, y, w, h, 24)
    s.ten(Q, 8, 12, a=0.5, myag=2.4)
    s.zaliv(Q, '#d3e8ff', grad='#c2ddfb', kray=0.02, volna=0.02)
    s.zaliv(pr(x, y, w, 56), '#ffeecf', klip=Q, kray=0.02, volna=0.012)
    s.zaliv(pr(x, y + 56, w, 70), '#fffaf1', klip=Q, kray=0.02, volna=0.008)
    for i, c in enumerate((KR['k'], KR['zh'], KR['z'])):
        s.forma(krug(x + 34 + i * 34, y + 28, 11.5), c, 3.2)
    s.tekst(x + w / 2, y + 29, 'отчёт_точно_финал_3', 25, 'Ruka600', al='m')
    s.liniya([(x + 2, y + 56), (x + w - 2, y + 56)], 3)
    s.liniya([(x + 2, y + 126), (x + w - 2, y + 126)], 3)
    X = x + 26
    Y = y + 69

    def kn(w_=46, akt=None):
        nonlocal X
        q = pr(X, Y, w_, 44, 10)
        s.zaliv(q, akt or '#fffdf8', kray=0.05)
        s.liniya(q, 3, zam=True)
        c = (X + w_ / 2, Y + 22)
        X += w_ + 10
        return c

    c = kn(akt='#ffe08c')
    s.tekst(*c, 'Ж', 26, 'Ruka800', al='m')
    c = kn()
    s.tekst(*c, 'К', 25, 'Ruka400', al='m')
    c = kn()
    s.tekst(c[0], c[1] - 3, 'Ч', 24, 'Ruka600', al='m')
    s.liniya([(c[0] - 10, c[1] + 15), (c[0] + 10, c[1] + 15)], 2.8)
    X += 12
    c = kn()
    s.tekst(c[0], c[1] - 4, 'А', 23, 'Ruka800', al='m')
    s.zaliv(pr(c[0] - 13, c[1] + 10, 26, 7, 2), KR['k'], kray=0.03)
    c = kn()
    s.forma(
        [
            (c[0] - 4, c[1] + 9),
            (c[0] - 10, c[1] + 3),
            (c[0] + 5, c[1] - 14),
            (c[0] + 12, c[1] - 8),
        ],
        KR['zh'],
        2.8,
    )
    s.zaliv(pr(c[0] - 14, c[1] + 12, 20, 5, 2), '#ffe45c', kray=0)
    X += 12
    for L in ((20, 13, 20), (20, 20, 20)):
        c = kn()
        [
            s.liniya(
                [(c[0] - 11, c[1] - 9 + i * 9), (c[0] - 11 + v, c[1] - 9 + i * 9)],
                2.8,
                zhiv=0.5,
            )
            for i, v in enumerate(L)
        ]
    X += 12
    c = kn(52)
    s.vstav(kart('3c3b4781').crop((950, 150, 1090, 250)), c[0] - 16, c[1] - 12, 32, 24)
    s.liniya(pr(c[0] - 16, c[1] - 12, 32, 24, 3), 2.6, zam=True)
    c = kn(52)
    [
        s.forma(pr(c[0] - 15 + i * 11, c[1] + 11 - v, 8, v, 1), k, 2.2)
        for i, (v, k) in enumerate(((10, KR['s']), (16, KR['z']), (24, KR['k'])))
    ]
    c = kn()
    s.vstav(P('serdce'), c[0] - 13, c[1] - 13, 26)
    X += 12
    c = kn(178)
    s.tekst(c[0] - 74, c[1], 'Лапопись', 23, 'Ruka400')
    s.liniya([(c[0] + 56, c[1] - 4), (c[0] + 64, c[1] + 5), (c[0] + 72, c[1] - 4)], 3)
    c = kn(74)
    s.tekst(c[0] - 27, c[1], '28', 23, 'Ruka400')
    s.liniya([(c[0] + 13, c[1] - 4), (c[0] + 20, c[1] + 4), (c[0] + 27, c[1] - 4)], 3)
    lev = pr(x, y + 126, 166, h - 126)
    s.zaliv(lev, '#fff4e0', klip=Q, kray=0.02, volna=0.01)
    s.liniya([(x + 166, y + 127), (x + 166, y + h - 3)], 3)
    for i in range(4):
        px, py = x + 34, y + 152 + i * 214
        q = pr(px, py, 98, 132, 6)
        s.ten(q, 3, 4, a=0.3)
        if not i:
            s.zaliv(pr(px - 9, py - 9, 116, 150, 13), '#6db4ff', kray=0.05)
            s.liniya(pr(px - 9, py - 9, 116, 150, 13), 3, zam=True)
        s.forma(q, '#fffdf8', 3)
        s.tekst(px + 49, py + 157, str(i + 1), 21, 'Ruka600', al='m')
        if i == 0:
            s.liniya([(px + 14, py + 20), (px + 62, py + 20)], 5, zhiv=0.5)
            [
                s.liniya(
                    [(px + 14, py + 38 + j * 11), (px + 14 + v, py + 38 + j * 11)],
                    2.4,
                    '#8e8794',
                    zhiv=0.5,
                )
                for j, v in enumerate((68, 60, 66, 34))
            ]
            [
                s.zaliv(pr(px + 16 + j * 15, py + 118 - v, 10, v, 1), k, kray=0.02)
                for j, (v, k) in enumerate(
                    (
                        (7, KR['s']),
                        (6, KR['z']),
                        (9, KR['zh']),
                        (11, KR['o']),
                        (32, KR['k']),
                    )
                )
            ]
        if i == 1:
            s.vstav(
                kart('94b46fdf').crop((900, 20, 1500, 300)), px + 10, py + 12, 78, 37
            )
            s.liniya(pr(px + 10, py + 12, 78, 37), 2, zam=True)
            [
                s.liniya(
                    [(px + 14, py + 76 + j * 12), (px + 14 + v, py + 76 + j * 12)],
                    2.4,
                    '#8e8794',
                    zhiv=0.5,
                )
                for j, v in enumerate((68, 58, 64, 40))
            ]
        if i == 3:
            s.liniya([(px + 14, py + 22), (px + 50, py + 22)], 4, zhiv=0.5)
            [
                s.liniya(
                    [(px + 26, py + 44 + j * 20), (px + 26 + v, py + 44 + j * 20)],
                    2.4,
                    '#8e8794',
                    zhiv=0.5,
                )
                for j, v in enumerate((50, 56, 34))
            ]
            [
                s.liniya(pr(px + 12, py + 40 + j * 20, 8, 8, 1), 2, zam=True)
                for j in range(3)
            ]
        if i == 2:
            [
                s.liniya(
                    [(px + 14, py + 22 + j * 13), (px + 14 + v, py + 22 + j * 13)],
                    2.4,
                    '#8e8794',
                    zhiv=0.5,
                )
                for j, v in enumerate((60, 68, 44, 66, 58, 30))
            ]
    # лист
    lx, ly, lw = x + 212, y + 150, 870
    L = pr(lx, ly, lw, h - 150, 4)
    s.ten(L, 7, 6, a=0.34)
    s.zaliv(L, '#fffefb', fak='bumaga', pigm=0.7, kray=0.012, volna=0.006, klip=Q)
    s.liniya(
        [(lx, ly + h - 152), (lx, ly), (lx + lw, ly), (lx + lw, ly + h - 152)], 3.4
    )
    s.tekst(lx + 56, ly + 66, 'Отчёт за неделю', 58, 'Ruka800')
    s.liniya(
        [
            (lx + 58, ly + 108),
            (lx + 220, ly + 103),
            (lx + 420, ly + 109),
            (lx + 560, ly + 104),
        ],
        9,
        KR['k'],
        zhiv=1.6,
        suho=0.6,
    )
    for i, t in enumerate(
        (
            'Сделали всё, что обещали,',
            'и даже чуть больше.',
            'Сроки немного сдвинулись',
            'по уважительной причине:',
            'мы очень старались.',
        )
    ):
        s.tekst(lx + 58, ly + 160 + i * 44, t, 28, 'Ruka400')
    # столбики по дням
    gx, gy, gw, gh = lx + 506, ly + 150, 334, 250
    s.zaliv(
        pr(gx - 14, gy - 20, gw + 30, gh + 78, 16), '#eaf4ff', kray=0.03, volna=0.012
    )
    s.liniya(pr(gx - 14, gy - 20, gw + 30, gh + 78, 16), 2.8, zam=True)
    for i, (d, v, c) in enumerate(
        (
            ('пн', 0.05, KR['s']),
            ('вт', 0.04, KR['z']),
            ('ср', 0.09, KR['zh']),
            ('чт', 0.12, KR['o']),
            ('пт', 0.95, KR['k']),
        )
    ):
        bx = gx + 12 + i * 66
        H = max(9, v * (gh - 22))
        s.forma(pr(bx, gy + gh - H, 46, H, 4), c, 3.4)
        s.tekst(bx + 23, gy + gh + 24, d, 25, 'Ruka600', al='m')
    s.liniya([(gx - 2, gy + gh + 1), (gx + gw + 6, gy + gh + 1)], 3.6)
    s.tekst(gx + 8, gy + 8, 'работа по дням', 24, 'Ruka600')
    s.vstav(kart('3c3b4781').crop((390, 390, 1010, 775)), lx + 60, ly + 408, 322, 196)
    s.liniya(pr(lx + 60, ly + 408, 322, 196, 5), 3.6, zam=True)
    s.tekst(lx + 221, ly + 624, 'команда за работой', 22, 'Ruka400', '#5b5360', al='m')
    for i, t in enumerate(('Вывод: успели.', 'Почти вовремя.')):
        s.tekst(lx + 430, ly + 508 + i * 48, t, 32, 'Ruka600')
    s.tekst(lx + 56, ly + 712, 'Планы на неделю', 40, 'Ruka800')
    for i, (t, g) in enumerate(
        (
            ('начать в понедельник', 0),
            ('правда начать в понедельник', 0),
            ('не отвлекаться', 0),
        )
    ):
        yy = ly + 764 + i * 46
        s.forma(pr(lx + 60, yy - 14, 28, 28, 6), '#fffdf8', 3.4)
        s.tekst(lx + 106, yy, t, 28, 'Ruka400')
    # заметка на полях
    zx, zy = x + w - 318, y + 196
    Z = pr(zx, zy, 286, 150, 18)
    s.ten(Z, 4, 6, a=0.32)
    s.forma(Z, '#fff0b8', 3.4, kray=0.05)
    s.forma(krug(zx + 40, zy + 40, 23), KR['f'], 3.2)
    s.tekst(zx + 40, zy + 41, 'Н', 26, 'Ruka800', '#fffdf8', al='m')
    s.tekst(zx + 76, zy + 31, 'Начальник', 24, 'Ruka800')
    s.tekst(zx + 76, zy + 56, 'пн, 9:02', 19, 'Ruka400', '#6d6472')
    s.tekst(zx + 22, zy + 89, 'Ну что там', 25, 'Ruka600')
    s.tekst(zx + 22, zy + 120, 'с файлом?', 25, 'Ruka600')
    Z = pr(zx, zy + 172, 286, 150, 18)
    s.ten(Z, 4, 6, a=0.32)
    s.forma(Z, '#ffd9d4', 3.4, kray=0.05)
    s.forma(krug(zx + 40, zy + 212, 23), KR['f'], 3.2)
    s.tekst(zx + 40, zy + 213, 'Н', 26, 'Ruka800', '#fffdf8', al='m')
    s.tekst(zx + 76, zy + 203, 'Начальник', 24, 'Ruka800')
    s.tekst(zx + 76, zy + 228, 'пт, 14:04', 19, 'Ruka400', '#6d6472')
    s.tekst(zx + 22, zy + 276, '???', 34, 'Ruka800')
    N = pr(x, y + h - 40, w, 40)
    s.zaliv(N, '#fff3df', klip=Q, kray=0.02)
    s.liniya([(x + 3, y + h - 40), (x + w - 3, y + h - 40)], 3)
    s.tekst(x + 26, y + h - 19, 'страница 1 из 4', 19, 'Ruka600')
    s.tekst(x + 230, y + h - 19, 'слов: 412', 19, 'Ruka600')
    s.tekst(x + 372, y + h - 19, 'ошибок нет (почти)', 19, 'Ruka600')
    s.liniya([(x + w - 250, y + h - 19), (x + w - 90, y + h - 19)], 3.4)
    s.forma(krug(x + w - 170, y + h - 19, 9), KR['s'], 3)
    s.tekst(x + w - 24, y + h - 19, '100 %', 19, 'Ruka600', al='r')
    s.liniya(Q, 5, zam=True)
    return s


def fayly(s, x=1802, y0=118):
    """файлы на рабочем столе: история одного отчёта"""
    for i, (a, b) in enumerate(
        (
            ('отчёт', ''),
            ('отчёт', '_финал'),
            ('отчёт_точно', '_финал'),
            ('отчёт_точно', '_финал_2'),
        )
    ):
        y = y0 + i * 176
        q = [
            (x - 34, y),
            (x + 16, y),
            (x + 36, y + 20),
            (x + 36, y + 88),
            (x - 34, y + 88),
        ]
        s.ten(q, 4, 6, a=0.34)
        s.forma(q, '#fffdf8', 3.6)
        s.forma([(x + 16, y), (x + 36, y + 20), (x + 16, y + 20)], '#6db4ff', 2.8)
        [
            s.liniya(
                [(x - 22, y + 36 + j * 13), (x - 22 + v, y + 36 + j * 13)],
                2.8,
                '#8e8794',
                zhiv=0.5,
            )
            for j, v in enumerate((44, 38, 46, 24))
        ]
        for j, t in enumerate((a, b)):
            if t:
                w = shr('Ruka600', 20 * s.k).getlength(t) / s.k + 18
                s.zaliv(
                    pr(x - w / 2, y + 96 + j * 24, w, 25, 9), '#fffdf8', kray=0, a=0.86
                )
                s.tekst(x, y + 108 + j * 24, t, 20, 'Ruka600', al='m')
    y = y0 + 4 * 176 + 6
    s.ten(
        [(x - 42, y + 10), (x + 42, y + 10), (x + 42, y + 80), (x - 42, y + 80)],
        4,
        6,
        a=0.34,
    )
    s.forma(
        [
            (x - 42, y + 6),
            (x - 12, y + 6),
            (x - 2, y + 18),
            (x + 42, y + 18),
            (x + 42, y + 80),
            (x - 42, y + 80),
        ],
        '#ffc94f',
        3.6,
    )
    s.forma(pr(x - 45, y + 32, 90, 50, 6), '#ffdd80', 3.6)
    w = shr('Ruka600', 20 * s.k).getlength('мемы') / s.k + 18
    s.zaliv(pr(x - w / 2, y + 92, w, 25, 9), '#fffdf8', kray=0, a=0.86)
    s.tekst(x, y + 104, 'мемы', 20, 'Ruka600', al='m')
    return s


def knopka(s, x, y, nazh=False, w=238, h=50):
    Q = pr(x, y, w, h, 15)
    if not nazh:
        s.zaliv(pr(x, y + 5, w, h, 15), '#a82a33', kray=0.03)
        s.liniya(pr(x, y + 5, w, h, 15), 3.6, zam=True)
    else:
        y += 4
        Q = pr(x, y, w, h, 15)
    s.zaliv(
        Q,
        '#ff6f66' if not nazh else '#e8474a',
        grad='#ee4348' if not nazh else '#d9373f',
        kray=0.05,
    )
    s.liniya(Q, 3.8, zam=True)
    s.zaliv(pr(x + 18, y + 7, w - 60, 4, 2), '#ffffff', kray=0, a=0.5, pigm=0.3)
    X, Y = x + 20, y + 12
    s.forma(
        [(X, Y), (X + 21, Y), (X + 27, Y + 6), (X + 27, Y + 27), (X, Y + 27)],
        '#fffdf8',
        2.8,
    )
    s.zaliv(pr(X + 6, Y + 2, 13, 8, 1), KR['s'], kray=0)
    s.zaliv(pr(X + 6, Y + 15, 15, 10, 1), '#cfd8ea', kray=0)
    s.tekst(x + 60, y + h / 2, 'Сохранить', 27, 'Ruka800', '#fffdf8')
    return s


def kursor():
    s = Sloi(84, 104)
    P_ = [(10, 8), (10, 76), (27, 61), (39, 90), (54, 84), (41, 55), (65, 54)]
    s.ten(P_, 4, 6, a=0.55)
    s.forma(P_, '#ffffff', 6.5, kray=0.02, volna=0.01)
    s.save('ek_kursor')


WX, WY, WW, WH = 520, 430, 880, 330


def okoshko(gotovo=False):
    """окно сохранения; полоса — отдельно: от WX+190, WY+170"""
    s = Sloi(WW + 60, WH + 70)
    x, y = 24, 20
    Q = pr(x, y, WW, WH, 30)
    s.ten(Q, 9, 13, a=0.55, myag=2.4)
    s.zaliv(Q, '#fffdf6', kray=0.02, volna=0.008)
    s.zaliv(
        pr(x, y, WW, 58),
        '#c9ecc0' if gotovo else '#ffe0a8',
        klip=Q,
        kray=0.03,
        volna=0.015,
    )
    s.liniya([(x + 3, y + 58), (x + WW - 3, y + 58)], 3.4)
    for i, c in enumerate((KR['k'], KR['zh'], KR['z'])):
        s.forma(krug(x + 36 + i * 34, y + 30, 11.5), c, 3.2)
    s.tekst(
        x + WW / 2, y + 30, 'Готово' if gotovo else 'Сохранение', 25, 'Ruka600', al='m'
    )
    if gotovo:
        s.vstav(P('galochka'), x + 44, y + 98, 150)
        s.tekst(x + 232, y + 128, 'Файл сохранён', 58, 'Ruka800')
        s.tekst(x + 234, y + 204, 'сегодня в 14:31', 44, 'Ruka600', '#4b4350')
        b = pr(x + WW - 214, y + WH - 84, 170, 54, 16)
        s.ten(b, 3, 5, a=0.3)
        s.forma(b, KR['z'], 3.8, kray=0.05)
        s.tekst(x + WW - 129, y + WH - 57, 'Ура', 29, 'Ruka800', '#fffdf8', al='m')
    else:
        q = [
            (x + 50, y + 96),
            (x + 122, y + 96),
            (x + 152, y + 126),
            (x + 152, y + 214),
            (x + 50, y + 214),
        ]
        s.ten(q, 4, 6, a=0.3)
        s.forma(q, '#fffdf8', 4)
        s.forma(
            [(x + 122, y + 96), (x + 152, y + 126), (x + 122, y + 126)], '#6db4ff', 3
        )
        [
            s.liniya(
                [(x + 66, y + 134 + j * 18), (x + 66 + v, y + 134 + j * 18)],
                3.4,
                '#8e8794',
                zhiv=0.5,
            )
            for j, v in enumerate((66, 56, 68, 34))
        ]
        s.tekst(x + 186, y + 104, 'Сохраняю файл…', 48, 'Ruka800')
        s.zaliv(pr(x + 186, y + 166, 648, 46, 23), '#fff1d8', kray=0.05)
        s.liniya(pr(x + 186, y + 166, 648, 46, 23), 4.6, zam=True)
        s.tekst(x + 186, y + 254, 'осталось', 38, 'Ruka600', '#4b4350')
        b = pr(x + WW - 222, y + WH - 86, 178, 54, 16)
        s.ten(b, 3, 5, a=0.3)
        s.forma(b, '#ffe9e4', 3.8, kray=0.05)
        s.tekst(x + WW - 133, y + WH - 59, 'Отмена', 28, 'Ruka600', al='m')
    s.liniya(Q, 5.4, zam=True)
    s.save('ek_gotovo' if gotovo else 'ek_okoshko')


def polosa():
    """краска полосы: оранжевая, кладётся по мере загрузки"""
    s = Sloi(640, 38)
    Q = pr(0, 0, 640, 38, 19)
    s.zaliv(Q, '#ffb03a', grad='#ff7f32', kray=0.10)
    s.zaliv(pr(14, 6, 612, 5, 2.5), '#fff3cf', kray=0, a=0.75, pigm=0.4)
    s.save('ek_polosa')


def cifry():
    for n in range(20, 26):
        s = Sloi(190, 70)
        s.tekst(4, 35, f'{n} сек', 50, 'Ruka800', '#e2433f')
        s.save(f'ek_s{n}')


def chasy():
    for t in ('14:05', '14:31', '21:08', '18:40', '11:20'):
        s = Sloi(130, 46)
        s.zaliv(pr(0, 2, 130, 40), '#fffaf2', kray=0, volna=0.004)
        s.tekst(120, 24, t, 25, 'Ruka800', al='r')
        s.save('ek_ch_' + t.replace(':', ''))


def baza():
    s = fon()
    menu(s)
    fayly(s)
    okno(s)
    dok(s)
    s.save('ek_den')


def knopki():
    for n, z in (('ek_kn', False), ('ek_kn_nazh', True)):
        s = Sloi(270, 80)
        knopka(s, 14, 12, z)
        s.save(n)


def nout():
    """ноутбук спереди; экран — 0…1920 × 0…1296, рисунок сдвинут на 220, 130"""
    s = Sloi(2360, 1760, 1.2)
    q = lambda P: [(x + 220, y + 130) for x, y in P]
    lid = q(pr(-92, -98, 2104, 1484, 84))
    s.zaliv(q(pr(-196, 1560, 2314, 34, 17)), '#c9a27e', kray=0, a=0.55)
    s.zaliv(lid, '#a9a8b0', grad='#96959e', kray=0.05, volna=0.05)
    s.liniya(q(pr(-92, -98, 2104, 1484, 84)), 15, zam=True)
    s.zaliv(q(pr(-34, -36, 1988, 1368, 26)), '#2d2b31', kray=0.03, volna=0.05)
    s.zaliv(q(krug(960, -67, 9)), '#2d2b31', kray=0)
    s.zaliv(q(krug(957, -70, 3)), '#9fc4f2', kray=0)
    B = [
        (-92, 1384),
        (2012, 1384),
        (2116, 1484),
        (2116, 1524),
        (2092, 1556),
        (-172, 1556),
        (-196, 1524),
        (-196, 1484),
    ]
    s.zaliv(q(B), '#c6c5cc', grad='#8f8e97', kray=0.05, volna=0.05)
    s.zaliv(q(pr(-4, 1406, 1930, 46, 20)), '#4b4951', kray=0.03)
    s.liniya(q([(-180, 1498), (2100, 1498)]), 5, a=0.7)
    s.zaliv(q(pr(706, 1466, 506, 54, 24)), '#a3a2ab', kray=0.05)
    s.liniya(q(pr(706, 1466, 506, 54, 24)), 7, zam=True)
    s.liniya(q(B), 15, zam=True)
    m = s.maska(
        q([(0, 0), (1920, 0), (1920, 1296), (0, 1296)]),
        (0, 0, s.a.shape[1], s.a.shape[0]),
    )
    s.a *= 1 - m
    s.save('nb_pered')


KNX, KNY = OX + OW - 262 - 14, OY + 64 - 12
if __name__ == '__main__':
    V = dict(
        baza=baza,
        knopki=knopki,
        kursor=kursor,
        okno1=lambda: okoshko(),
        okno2=lambda: okoshko(True),
        polosa=polosa,
        cifry=cifry,
        chasy=chasy,
        nout=nout,
    )
    for n in sys.argv[1:] or V:
        V[n]()
