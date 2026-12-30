"""Телефон новой версии: корпус с прозрачным экраном, ролики ленты, значки, экраны «лимит», «аккаунт», «экранное время». python3 telefon5.py [имя…]"""

from obsch import *

TW, TH = 440, 900
EW, EH = 406, 866  # экран
BEL = '#fffdf8'


def korpus():
    """корпус с дыркой вместо экрана; остров камеры остаётся"""
    s = Sloi(TW + 24, TH + 20)
    X, Y = 12, 10
    Q = pr(X, Y, TW, TH, 74)
    s.zaliv(pr(X + TW - 2, Y + 262, 8, 96, 4), '#2d2b31', kray=0)
    s.liniya(pr(X + TW - 2, Y + 262, 8, 96, 4), 3, zam=True)
    s.zaliv(Q, '#33313a', kray=0.05)
    E = pr(X + 17, Y + 17, EW, EH, 56)
    s.liniya(Q, 6.4, zam=True)
    b = s._box(E, 0)
    m = s.maska(E, b)
    s.a[b[1] : b[3], b[0] : b[2]] *= 1 - m
    s.liniya(E, 4.4, zam=True)
    s.zaliv(pr(X + TW / 2 - 62, Y + 34, 124, 35, 17), '#17151a', kray=0)
    s.zaliv(krug(X + TW / 2 + 40, Y + 51.5, 6), '#3a4a78', kray=0)
    s.save('tel5')


def serdce(x, y, k):
    return [
        (x + k * 22 * math.sin(t) ** 3, y - k * 1.35 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
        for t in np.linspace(0, 2 * math.pi, 40)[:-1]
    ]


def ui():
    """интерфейс ленты поверх любого ролика — как в тиктоке: вкладки, столбик справа, чёрная панель с плюсом. Чисто, без фактуры и обводки"""
    from PIL import ImageDraw, ImageFont

    k = 8  # 406×866 → вчетверо крупнее слоя
    W_, H_ = EW * k, EH * k
    F_ = os.path.join(R5, 'assets', 'fonts', 'ShantellSans-ExtraBold.ttf')
    m = Image.new('L', (W_, H_), 0)
    d = ImageDraw.Draw(m)
    q = lambda P_: [(x * k, y * k) for x, y in P_]  # noqa: E731
    o = lambda x, y, rx, ry=None: tuple(v * k for v in (x - rx, y - (ry or rx), x + rx, y + (ry or rx)))  # noqa: E731
    x = 362
    # сердце, ответы, закладка, стрелка
    P_ = [(x + 1.14 * 16 * math.sin(t) ** 3, 439 - 1.14 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * math.pi, 160)]
    d.polygon(q(P_), fill=255)
    d.ellipse(o(x, 517, 19.5, 17), fill=255)
    d.polygon(q([(x - 3, 531), (x + 12, 529), (x - 5, 543), (x - 6, 532)]), fill=255)
    for dx in (-8.4, 0, 8.4):
        d.ellipse(o(x + dx, 517, 2.7), fill=0)
    d.rounded_rectangle(tuple(v * k for v in (x - 13.5, 580, x + 13.5, 614)), radius=5 * k, fill=255)
    d.polygon(q([(x - 14, 616), (x, 604), (x + 14, 616)]), fill=0)
    b = lambda p0, p1, p2, n=20: [tuple((1 - t) ** 2 * p0[i] + 2 * t * (1 - t) * p1[i] + t * t * p2[i] for i in (0, 1)) for t in np.linspace(0, 1, n)]  # noqa: E731
    y = 672
    d.polygon(q([(x + 2, y - 17), (x + 20, y - 1), (x + 2, y + 15), (x + 2, y + 6.5)] + b((x + 2, y + 6.5), (x - 12, y + 6), (x - 19, y + 15)) + b((x - 19, y + 15), (x - 19, y - 8), (x + 2, y - 8.5))), fill=255)
    # вкладки и поиск
    f1 = ImageFont.truetype(F_, 20 * k)
    d.text((112 * k, 101 * k), 'Подписки', font=f1, fill=176, anchor='mm')
    d.text((254 * k, 101 * k), 'Рекомендации', font=f1, fill=255, anchor='mm')
    d.rounded_rectangle(tuple(v * k for v in (238, 117, 270, 120.5)), radius=1.7 * k, fill=255)
    d.ellipse(o(372, 98, 9), outline=255, width=round(3.2 * k))
    d.line(q([(378.5, 104.5), (385, 111)]), fill=255, width=round(3.6 * k))
    M = np.asarray(m.resize((EW * 2, EH * 2), Image.LANCZOS)).astype(np.float32) / 255
    h, w = M.shape
    yy = np.arange(h, dtype=np.float32)[:, None] / 2
    # тени: сверху, снизу и под знаками
    t = np.clip(1 - yy / 150, 0, 1) ** 1.3 * 0.42 + np.clip((yy - 600) / 200, 0, 1) ** 1.2 * 0.55
    t = np.maximum(np.broadcast_to(t, M.shape), cv2.GaussianBlur(np.roll(M, 2, 0), (0, 0), 3.2) * 0.5)
    A = M + t * (1 - M)
    C = (M[..., None] * 255 + (t * (1 - M))[..., None] * np.array([14, 10, 16], np.float32)) / np.maximum(A, 1e-4)[..., None]
    im = Image.fromarray(np.dstack([C, A * 255]).clip(0, 255).round().astype(np.uint8))
    # автор, плюс и нижняя панель — цветные
    c = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.ellipse(o(x, 358, 25), fill='#ffffff')
    d.ellipse(o(x, 358, 22.6), fill='#ffb25a')
    for dx, dy, r in ((0, 6, 8.6), (-9.4, -4, 4), (-3.2, -9.6, 4), (4.4, -9.4, 4), (10, -3, 4)):
        d.ellipse(o(x + dx, 358 + dy, r, r * 0.92), fill='#2b2126')
    d.ellipse(o(x, 383, 9.6), fill='#fe2c55')
    d.line(q([(x - 4.6, 383), (x + 4.6, 383)]), fill='#ffffff', width=round(2.4 * k))
    d.line(q([(x, 378.4), (x, 387.6)]), fill='#ffffff', width=round(2.4 * k))
    d.rectangle((0, 798 * k, W_, H_), fill='#000000')
    y = 824
    for dx, cv_ in ((-4, '#25f4ee'), (4, '#fe2c55'), (0, '#ffffff')):
        d.rounded_rectangle(tuple(v * k for v in (203 - 20 + dx, y - 13.5, 203 + 20 + dx, y + 13.5)), radius=7.5 * k, fill=cv_)
    d.line(q([(196, y), (210, y)]), fill='#000000', width=round(3 * k))
    d.line(q([(203, y - 7), (203, y + 7)]), fill='#000000', width=round(3 * k))
    # дом, друзья, входящие, профиль
    d.polygon(q([(42, 811), (56, 823), (52.5, 823), (52.5, 835), (31.5, 835), (31.5, 823), (28, 823)]), fill='#ffffff')
    s_ = '#a3a3a8'
    d.ellipse(o(117, 817, 6), fill=s_)
    d.pieslice(o(117, 837, 13, 12), 180, 360, fill=s_)
    d.ellipse(o(133, 819, 4.6), fill=s_)
    d.rounded_rectangle(tuple(v * k for v in (273, 812, 299, 833)), radius=5 * k, outline=s_, width=round(2.6 * k))
    d.line(q([(280, 823), (292, 823)]), fill=s_, width=round(2.4 * k))
    d.ellipse(o(300, 812, 8.4), fill='#fe2c55')
    d.text((300 * k, 812 * k), '9', font=ImageFont.truetype(F_, 12 * k), fill='#ffffff', anchor='mm')
    d.ellipse(o(364, 817, 6.4), fill=s_)
    d.pieslice(o(364, 838, 13.4, 12.5), 180, 360, fill=s_)
    c = np.asarray(c).astype(np.float32)
    a_ = c[..., 3:] / 255
    c = cv2.resize(np.dstack([c[..., :3] * a_, c[..., 3]]), (EW * 2, EH * 2), interpolation=cv2.INTER_AREA)
    a_ = np.maximum(c[..., 3:] / 255, 1e-4)
    im.alpha_composite(Image.fromarray(np.dstack([c[..., :3] / a_, c[..., 3]]).clip(0, 255).round().astype(np.uint8)))
    sv(im, 'sh_ui')


def oblako(s, x, y, k, c='#ffffff', a=0.85):
    for dx, dy, r in ((-46, 8, 26), (-14, -8, 34), (24, -2, 30), (52, 10, 20)):
        s.zaliv(krug(x + dx * k, y + dy * k, r * k, r * k * 0.82), c, kray=0.03, a=a)


def fony():
    """фоны роликов — краской, у каждого свой цвет"""
    F = pr(-6, -6, EW + 12, EH + 12)

    def f(n, c1, c2):
        s = Sloi(EW, EH)
        s.zaliv(F, c1, grad=c2, kray=0, volna=0.05, pigm=1.5)
        return s, n

    s, n = f('ryba', '#ff9db0', '#ff6f86')
    r = np.random.default_rng(2)
    for i in range(9):
        s.zaliv(serdce(r.uniform(20, 390), r.uniform(60, 640), r.uniform(0.6, 1.5)), '#ffc4cf', kray=0.02, a=0.8)
    s.zaliv(krug(203, 760, 250, 60), '#c94c66', kray=0.05, a=0.5)
    s.save('sh_f_' + n)
    s, n = f('mysh', '#ffd84f', '#ffb52e')
    for a in range(0, 360, 24):
        t = math.radians(a)
        q = math.radians(a + 11)
        s.zaliv([(203, 430), (203 + 900 * math.cos(t), 430 + 900 * math.sin(t)), (203 + 900 * math.cos(q), 430 + 900 * math.sin(q))], '#ffe98f', kray=0, a=0.75)
    s.zaliv(krug(203, 640, 250, 46), '#c97f1c', kray=0.05, a=0.45)
    s.save('sh_f_' + n)
    s, n = f('klubok', '#7fdcc0', '#3fb893')
    for i in range(7):
        s.liniya([(x, 70 + i * 92 + 16 * math.sin(x / 50 + i)) for x in range(-10, 430, 14)], 13, '#a8ecd6', zhiv=0.5, suho=0.1, a=0.75)
    s.zaliv(krug(203, 640, 250, 46), '#1f7f63', kray=0.05, a=0.4)
    s.save('sh_f_' + n)
    s, n = f('igra', '#8b7cf0', '#5b4bd0')
    for i in range(11):
        for j in range(5):
            s.zaliv(krug(40 + j * 82 + (i % 2) * 41, 40 + i * 80, 9), '#b9aefc', kray=0.02, a=0.8)
    s.zaliv(krug(203, 660, 240, 44), '#3a2d96', kray=0.05, a=0.5)
    s.save('sh_f_' + n)
    s, n = f('popkorn', '#ff7a4a', '#ee4238')
    for i in range(6):
        x = -30 + i * 92
        s.zaliv([(x, -6), (x + 46, -6), (x + 46, 880), (x, 880)], '#ffb08a', kray=0.01, a=0.62)
    s.zaliv(krug(203, 690, 240, 46), '#a3201c', kray=0.05, a=0.45)
    s.save('sh_f_' + n)
    s, n = f('pech', '#8fd0ff', '#4c9ff0')
    for i in range(8):
        for j in range(4):
            s.zaliv(pr(8 + j * 108 + (i % 2) * 54 - 54, 20 + i * 112, 62, 62, 8), '#b7e1ff', kray=0.02, a=0.6)
    s.save('sh_f_' + n)
    # море и закат
    s = Sloi(EW, EH)
    s.zaliv(pr(-6, -6, EW + 12, 560), '#7a6fe0', grad='#ffb36b', kray=0, volna=0.05, pigm=1.4)
    for i, (y, c) in enumerate(((150, '#a98aec'), (230, '#f09bb8'), (320, '#ffc18e'))):
        oblako(s, 90 + i * 110, y, 0.9, c, 0.8)
    s.zaliv(pr(-6, 540, EW + 12, 340), '#3f8fd6', grad='#1f5fa8', kray=0, volna=0.06, pigm=1.6)
    s.save('sh_f_more')
    s = Sloi(260, 260)
    s.zaliv(krug(130, 130, 118), '#fff0a8', kray=0, a=0.35)
    s.forma(krug(130, 130, 92), '#ffd24a', 5, grad='#ff9a3c')
    s.save('sh_solnce')
    s = Sloi(560, 60)
    for i in range(5):
        x = 20 + i * 108
        s.liniya([(x + t, 30 + 10 * math.sin(t / 14)) for t in range(0, 92, 6)], 7, '#cfeaff', zhiv=0.5, suho=0.1)
    s.save('sh_volna')
    # стадион
    s = Sloi(EW, EH)
    s.zaliv(pr(-6, -6, EW + 12, 420), '#8fd3ff', grad='#d8f1ff', kray=0, pigm=1.3)
    oblako(s, 100, 150, 0.9)
    oblako(s, 320, 220, 0.7)
    for i in range(6):
        s.zaliv(pr(-6, 400 + i * 80, EW + 12, 82), '#63c164' if i % 2 else '#4fae55', kray=0, pigm=1.5)
    s.liniya([(60, 470), (60, 270), (346, 270), (346, 470)], 13, '#fffdf8', zhiv=0.4, suho=0.05)
    s.liniya([(52, 470), (52, 262), (354, 262), (354, 470)], 3.4)
    s.liniya([(68, 470), (68, 278), (338, 278), (338, 470)], 3.4)
    for x in range(92, 338, 24):
        s.liniya([(x, 280), (x, 468)], 1.8, '#e9f3ff', a=0.9)
    for y in range(300, 468, 24):
        s.liniya([(70, y), (336, y)], 1.8, '#e9f3ff', a=0.9)
    s.save('sh_f_gol')
    # носки — реклама
    s, n = f('noski', '#ffe27a', '#ffc63a')
    s.zaliv(krug(203, 400, 172), '#fff3c2', kray=0.03)
    for i in range(14):
        a = i * 2 * math.pi / 14
        s.liniya([(203 + 186 * math.cos(a), 400 + 186 * math.sin(a)), (203 + 216 * math.cos(a), 400 + 216 * math.sin(a))], 9, '#ff8a3c', suho=0.1)
    s.save('sh_f_' + n)
    s = Sloi(200, 230)
    Q = [(46, 22), (128, 22), (128, 118), (182, 156), (178, 196), (132, 212), (72, 184), (44, 140)]
    Q = krivaya5(Q)
    s.forma(Q, '#5aa9ff', 6)
    s.zaliv(pr(44, 20, 86, 34, 6), '#fff4e6', kray=0.03)
    s.liniya(pr(44, 20, 86, 34, 6), 5, zam=True)
    for y in (76, 104):
        s.liniya([(49, y), (127, y + 1)], 9, '#ff7ea0', suho=0.1)
    s.save('sh_nosok')


def krivaya5(P, n=12):
    P = [np.array(p, float) for p in P]
    N = len(P)
    o = []
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for j in range(n):
            t = j / n
            o.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)))
    return o


def geroi():
    """кто в роликах: коты владельца и предметы — вырезаны, ничего не перерисовано"""
    for q, n, dy in (('fish_hug', 'ryba', ()), ('mouse_pounce', 'mysh', ()), ('IMG_4944', 'klubok', ())):
        a = lib(q)
        o, B, lab = vyrez(a, dy, 7, 3000)
        print(n, [b[:4] for b in B])
        B.sort(key=lambda b: -b[2] * b[3])
        k, b = kusok(o, B, lab, 0)
        sv(k, 'sg_' + n)
        for j in range(1, min(4, len(B))):
            k, b = kusok(o, B, lab, j)
            sv(k, f'sg_{n}{j}')
    for n, o in (('televizor', 'sg_tv'),):
        im = Image.open(os.path.join(R5, 'library', 'predmety', n + '.png'))
        im.save(os.path.join(S5, o + '.png'))


def oboi(s):
    """обои: вечерний переход цвета и мягкие волны; спокойные, чтобы значки читались сразу"""
    s.zaliv(pr(-4, -4, EW + 8, EH + 8, 0), '#3b62e6', grad='#f7a8c4', kray=0, volna=0.01)
    v = lambda y, a, f, d: [(x, y + a * math.sin(x / f + d)) for x in range(-10, EW + 20, 8)] + [(EW + 20, EH + 20), (-20, EH + 20)]  # noqa: E731
    for y, a, f, d, c, al in ((250, 46, 92, 0.6, '#7f7cf0', 0.45), (400, 54, 104, 2.4, '#b486ee', 0.5), (548, 44, 88, 4.4, '#f08fc0', 0.55), (668, 34, 96, 1.2, '#ffb48f', 0.7)):
        s.zaliv(v(y, a, f, d), c, kray=0, volna=0.01, a=al)


def verh(s, vr='21:08', c=BEL):
    s.tekst(66, 36, vr, 25, 'Ruka800', c, al='m', zhiv=0.4)
    s.forma(pr(EW - 66, 26, 36, 19, 6), '#7ed08a', 3)


def dom():
    """главный экран: обои, время, нижняя полка; значки — отдельно"""
    s = Sloi(EW, EH)
    oboi(s)
    verh(s)
    s.zaliv(pr(18, 742, EW - 36, 108, 34), '#ffffff', kray=0.03, volna=0.01, a=0.36)
    s.zaliv(pr(EW / 2 - 62, EH - 12, 124, 6, 3), BEL, kray=0)
    s.save('te_dom')


def limit():
    s = Sloi(EW, EH)
    s.zaliv(pr(-4, -4, EW + 8, EH + 8), '#fff7e6', grad='#ffe9c6', kray=0, volna=0.02, fak='bumaga')
    verh(s, '21:08', (24, 19, 18))
    x, y = EW / 2, 268
    for zn in (-1, 1):
        s.forma([(x - 62, y + zn * 104 - 11), (x + 62, y + zn * 104 - 11), (x + 62, y + zn * 104 + 11), (x - 62, y + zn * 104 + 11)], '#e0a35a', 5)
    G = krivaya5([(x - 50, y - 92), (x + 50, y - 92), (x + 46, y - 44), (x + 9, y), (x + 46, y + 44), (x + 50, y + 92), (x - 50, y + 92), (x - 46, y + 44), (x - 9, y), (x - 46, y - 44)], 8)
    s.zaliv(G, '#e6f3ff', kray=0.05, a=0.95)
    s.zaliv([(x - 47, y + 90), (x - 42, y + 58), (x, y + 38), (x + 42, y + 58), (x + 47, y + 90)], '#ffc63a', kray=0.06)
    s.liniya(G, 5, zam=True)
    s.tekst(x, 440, 'Лимит', 62, 'Ruka800', al='m')
    s.tekst(x, 500, 'на сегодня всё', 34, 'Ruka600', '#5b5360', al='m')
    s.save('te_limit')
    for n, c, dy in (('te_kn', '#ff8a3c', 0), ('te_kn_n', '#e86f24', 5)):
        s = Sloi(340, 110)
        Q = pr(10, 8 + dy, 320, 84, 30)
        if not dy:
            s.zaliv(pr(10, 16, 320, 84, 30), '#b3541c', kray=0.03)
            s.liniya(pr(10, 16, 320, 84, 30), 4.4, zam=True)
        s.zaliv(Q, c, kray=0.05)
        s.liniya(Q, 5, zam=True)
        s.tekst(170, 50 + dy, 'Ещё 15 минут', 35, 'Ruka800', BEL, al='m')
        s.save(n)


def akkaunt():
    s = Sloi(EW, EH)
    s.zaliv(pr(-4, -4, EW + 8, EH + 8), '#eaf4ff', grad='#cfe5ff', kray=0, volna=0.02, fak='bumaga')
    verh(s, '21:08', (24, 19, 18))
    s.tekst(EW / 2, 134, 'Кто смотрит?', 46, 'Ruka800', al='m')
    s.save('te_akk')
    kot_ = P('kartinka_kot')
    for i, (t, t2, c) in enumerate((('Я', 'обычный', '#ffd9a0'), ('Я', 'рабочий', '#a8d8ff'))):
        s = Sloi(360, 190)
        Q = pr(10, 10, 340, 160, 34)
        s.ten(Q, 4, 8, a=0.36)
        s.zaliv(Q, '#fffdf6', kray=0.03, fak='bumaga')
        s.liniya(Q, 5, zam=True)
        x, y = 92, 90
        s.forma(krug(x, y, 54), c, 5)
        # мордочка кота: уши, глаза, полоски
        s.forma(krivaya5([(x - 34, y + 6), (x - 40, y - 26), (x - 26, y - 28), (x - 12, y - 24), (x + 12, y - 24), (x + 22, y - 44), (x + 36, y - 22), (x + 36, y + 8), (x + 22, y + 32), (x - 20, y + 32)], 6), '#3d3b42', 4)
        for d in (-15, 15):
            s.forma(krug(x + d, y + 2, 9.6, 10.4), '#a9d83c', 3)
            s.zaliv(krug(x + d, y + 3, 3.6, 7), '#17151a', kray=0)
        s.zaliv([(x - 4, y + 15), (x + 4, y + 15), (x, y + 20)], '#ff9a70', kray=0)
        for zn in (-1, 1):
            for j in (0, 8):
                s.liniya([(x + zn * 22, y + 14 + j), (x + zn * 33, y + 12 + j)], 4, '#ff8a3c', suho=0.05)
        if i:  # галстук
            s.forma([(x - 7, y + 32), (x + 7, y + 32), (x + 5, y + 40), (x + 11, y + 62), (x, y + 72), (x - 11, y + 62), (x - 5, y + 40)], KR['k'], 3.6)
        s.tekst(168, 70, t, 50, 'Ruka800')
        s.tekst(168, 118, t2, 31, 'Ruka600', '#5b5360')
        s.save(f'te_akk{i}')


def vremya_ekr():
    """«Экранное время»: число крупно, столбики по часам, на что ушло"""
    s = Sloi(EW, EH)
    s.zaliv(pr(-4, -4, EW + 8, EH + 8), '#fff3e2', grad='#ffe3c8', kray=0, volna=0.02, fak='bumaga')
    verh(s, '01:00', (24, 19, 18))
    s.tekst(EW / 2, 104, 'Экранное время', 38, 'Ruka800', al='m')
    s.tekst(EW / 2, 146, 'сегодня', 28, 'Ruka600', '#6b6070', al='m')
    Q = pr(20, 262, EW - 40, 236, 28)
    s.zaliv(Q, '#fffdf6', kray=0.03, fak='bumaga')
    s.liniya(Q, 4.6, zam=True)
    for y in (314, 366, 418):
        s.liniya([(38, y), (EW - 38, y + 1)], 2, '#d8cfc4', a=0.8)
    s.liniya([(38, 462), (EW - 38, 462)], 3.4)
    for x, t in ((50, '9'), (124, '13'), (204, '17'), (284, '21'), (352, '1')):
        s.tekst(x, 481, t, 22, 'Ruka600', '#6b6070', al='m', zhiv=0.5)
    s.save('te_vremya')


V = dict(korpus=korpus, ui=ui, fony=fony, geroi=geroi, dom=dom, limit=limit, akkaunt=akkaunt, vremya=vremya_ekr)
if __name__ == '__main__':
    for n in sys.argv[1:] or V:
        V[n]()
