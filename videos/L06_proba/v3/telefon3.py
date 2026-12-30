"""Телефон и уведомления тем же пером: заставка — пейзаж владельца, значки — его предметы и простые рисунки."""

from ekran import *

TW, TH = 440, 900


def nosok(s, x, y, k=1, c='#f28f96'):
    Q = [
        (x - 11 * k, y - 24 * k),
        (x + 9 * k, y - 24 * k),
        (x + 9 * k, y + 2 * k),
        (x + 25 * k, y + 12 * k),
        (x + 24 * k, y + 22 * k),
        (x + 12 * k, y + 26 * k),
        (x - 4 * k, y + 18 * k),
        (x - 12 * k, y + 8 * k),
    ]
    s.forma(Q, c, 3.4 * k)
    s.zaliv(
        [
            (x - 11 * k, y - 24 * k),
            (x + 9 * k, y - 24 * k),
            (x + 9 * k, y - 15 * k),
            (x - 11 * k, y - 15 * k),
        ],
        '#fff4e6',
        kray=0,
    )
    s.liniya([(x - 11 * k, y - 15 * k), (x + 9 * k, y - 15 * k)], 2.6 * k)


def pusk(s, x, y, k=1, c='#fffdf8'):
    s.forma(
        [(x - 12 * k, y - 17 * k), (x + 18 * k, y), (x - 12 * k, y + 17 * k)],
        c,
        3.4 * k,
    )


def serd(s, x, y, k=1, c='#fffdf8'):
    s.forma(
        [
            (
                x + k * 22 * math.sin(t) ** 3,
                y
                - k
                * 1.35
                * (
                    13 * math.cos(t)
                    - 5 * math.cos(2 * t)
                    - 2 * math.cos(3 * t)
                    - math.cos(4 * t)
                ),
            )
            for t in np.linspace(0, 2 * math.pi, 40)[:-1]
        ],
        c,
        3.2 * k,
    )


def telefon(vr='11:20', den='пятница', n='tel', w0=(392, 150)):
    """телефон целиком: корпус, заставка, время"""
    s = Sloi(TW + 24, TH + 20)
    X, Y = 12, 10
    Q = pr(X, Y, TW, TH, 74)
    s.zaliv(pr(X + TW - 2, Y + 262, 8, 96, 4), '#2d2b31', kray=0)
    s.liniya(pr(X + TW - 2, Y + 262, 8, 96, 4), 3, zam=True)
    s.zaliv(Q, '#33313a', kray=0.05)
    E = pr(X + 17, Y + 17, TW - 34, TH - 34, 56)
    import upscale_x2 as U

    im = (
        Image.open(os.path.join(D, 'x2', 'oboi_tel.png'))
        if os.path.exists(os.path.join(D, 'x2', 'oboi_tel.png'))
        else None
    )
    if im is None:
        im = obereg()
        im.save(os.path.join(D, 'x2', 'oboi_tel.png'))
    h = 2000
    w = int(h * (TW - 34) / (TH - 34))
    x = int(w0[0] * 2)
    y = 20
    s.vstav(im.crop((x, y, x + w, y + h)), X + 17, Y + 17, TW - 34, TH - 34, klip=E)
    s.zaliv(
        pr(X + 17, Y + 17, TW - 34, 560, 0),
        '#4f94ec',
        klip=E,
        kray=0,
        volna=0.02,
        a=0.55,
        a2=0,
    )
    s.liniya(E, 4, zam=True)
    s.zaliv(pr(X + TW / 2 - 62, Y + 34, 124, 35, 17), '#17151a', kray=0)
    s.zaliv(krug(X + TW / 2 + 40, Y + 51.5, 6), '#3a4a78', kray=0)
    for dx, dy, c in ((3, 4, '#2c5f9e'), (0, 0, '#fffdf8')):
        s.tekst(X + TW / 2 + dx, Y + 166 + dy, vr, 118, 'Ruka800', c, al='m', zhiv=0.5)
        s.tekst(
            X + TW / 2 + dx * 0.6,
            Y + 96 + dy * 0.6,
            den,
            31,
            'Ruka600',
            c,
            al='m',
            zhiv=0.6,
        )
    s.zaliv(pr(X + TW / 2 - 66, Y + TH - 38, 132, 8, 4), '#fffdf8', kray=0)
    s.liniya(Q, 6.4, zam=True)
    s.save(n)


KART = {
    'video': ('Новое видео', 'всего 15 секунд', '#ff5a55', pusk),
    'video2': ('Новое видео', 'смотри скорее', '#ff5a55', pusk),
    'kto': ('Кто-то', 'что-то выложил', '#5aa9ff', serd),
    'skid': ('Скидка 3 %', 'на носки', '#ffc24a', nosok),
    'skuch': ('Мы скучаем', 'тебя нет уже час', '#ff7ea0', serd),
    'kuda': ('Ты куда?', 'мы же общались', '#ff7ea0', serd),
    'esche': ('Ещё носки', 'вдруг понравятся', '#7ed08a', nosok),
}


def kartochki():
    for n, (a, b, c, f) in KART.items():
        s = Sloi(388, 122)
        q = pr(8, 6, 366, 100, 28)
        s.ten(q, 3, 6, a=0.42)
        s.zaliv(q, '#fffaf0', kray=0.03, volna=0.008)
        s.liniya(q, 4, zam=True)
        i = pr(22, 20, 72, 72, 20)
        s.forma(i, c, 3.6, kray=0.07)
        f(s, 58, 56, 1)
        s.tekst(110, 42, a, 30, 'Ruka800')
        s.tekst(110, 75, b, 24, 'Ruka600', '#5b5360')
        s.save('uv_' + n)


def lezhit():
    """телефон лежит на столе: тот же рисунок, положенный в перспективу, с толщиной корпуса; экран тёмный и загоревшийся"""
    t = Image.open(os.path.join(S, 'tel_1431.png')).convert('RGBA')
    w, h = t.size
    u = Image.open(os.path.join(S, 'uv_video.png')).convert('RGBA')
    v = t.copy()
    v.alpha_composite(u, ((w - u.width) // 2 - 6, 600))
    te = np.array(t).astype(np.float32)
    x0, y0 = 12 * 2, 10 * 2
    E = np.zeros((h, w), np.float32)
    cv2.fillPoly(
        q := np.zeros((h, w), np.uint8),
        [
            np.round(np.array(pr(12 + 17, 10 + 17, TW - 34, TH - 34, 56)) * 2).astype(
                np.int32
            )
        ],
        255,
    )
    E = q.astype(np.float32)[..., None] / 255
    g = np.linspace(1, 0.55, h)[:, None, None]
    te[..., :3] = te[..., :3] * (1 - E) + np.array([54, 52, 62], np.float32) * g * E
    bl = np.zeros((h, w), np.uint8)
    cv2.fillPoly(bl, [np.array([(150, 60), (420, 60), (180, 1100), (40, 1100)]) * 2], 1)
    te[..., :3] += (bl[..., None] * E) * 9
    W_, H_ = 1240, 640
    dst = np.float32([[318, 20], [842, 20], [1190, 560], [40, 560]])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst)
    for n, a in (('lezh_temno', te), ('lezh_svet', np.array(v).astype(np.float32))):
        p = a.copy()
        p[..., :3] *= p[..., 3:] / 255
        p = cv2.warpPerspective(
            np.clip(p, 0, 255),
            M,
            (W_, H_),
            flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,
        )
        A = p[..., 3] / 255
        o = np.zeros_like(p)
        tol = np.zeros_like(A)
        for i in range(1, 30):
            tol = np.maximum(tol, np.roll(A, i, 0))
        kr = np.zeros_like(A)
        for i in range(1, 36):
            kr = np.maximum(kr, np.roll(A, i, 0))
        c = np.zeros((H_, W_, 3), np.float32) + np.array(TUSH, np.float32)
        c = np.where((tol > 0.5)[..., None], np.array([70, 68, 78], np.float32), c)
        o3 = p[..., :3] + c * kr[..., None] * (1 - A[..., None])
        oa = A + kr * (1 - A)
        Image.fromarray(
            np.dstack([np.clip(o3 / np.maximum(oa, 1e-3)[..., None], 0, 255), oa * 255])
            .round()
            .astype(np.uint8)
        ).save(os.path.join(S, n + '.png'))
        print(n, W_, H_)


if __name__ == '__main__':
    V = dict(
        tel=telefon,
        tel31=lambda: telefon('14:31', 'пятница', 'tel_1431'),
        kart=kartochki,
        lezhit=lezhit,
    )
    for n in sys.argv[1:] or V:
        V[n]()
