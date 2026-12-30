"""Значки приложений 360×360. Пять логотипов — точные файлы владельца из library/logo, без единой правки цвета; форма плитки — как у iPhone.
Остальные значки — в том же чистом виде: ровные цвета, без фактуры и обводки. python3 logo5.py"""

from obsch import *

from PIL import ImageDraw, ImageFont

LG = os.path.join(R5, 'library', 'logo')
N = 360
B = 4 * N  # рисуем вчетверо крупнее, потом уменьшаем — края гладкие


def otkr(n):
    return Image.open(os.path.join(LG, n)).convert('RGBA')


def umen(im, n=N):
    """уменьшение с умножением на прозрачность: на краях нет каймы"""
    a = np.asarray(im).astype(np.float32)
    k = a[..., 3:] / 255
    p = np.dstack([a[..., :3] * k, a[..., 3]])
    p = cv2.resize(p, (n, round(n * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)
    k = np.maximum(p[..., 3:] / 255, 1e-4)
    return Image.fromarray(np.dstack([np.clip(p[..., :3] / k, 0, 255), p[..., 3]]).round().astype(np.uint8))


FORMA = otkr('apple_music.webp').getchannel('A').resize((B, B), Image.LANCZOS)


def plitka(im, n):
    im = im.convert('RGBA')
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel('A')), np.asarray(FORMA))))
    sv(umen(im), 'ik_' + n)


def grad(c1, c2, w=B, h=B):
    a, b = (np.array([int(c[i : i + 2], 16) for i in (1, 3, 5)], np.float32) for c in (c1, c2))
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return Image.fromarray(np.broadcast_to(a * (1 - t) + b * t, (h, w, 3)).round().astype(np.uint8)).convert('RGBA')


def tochnye():
    sv(umen(otkr('apple_music.webp')), 'ik_muz')
    # инстаграм лежит на белом листе: белое снаружи скруглённых углов — прозрачное
    im = otkr('instagram.png')
    a = np.asarray(im).copy()
    m = np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8)
    f = a[..., :3].copy()
    for x, y in ((0, 0), (a.shape[1] - 1, 0), (0, a.shape[0] - 1), (a.shape[1] - 1, a.shape[0] - 1)):
        cv2.floodFill(f, m, (x, y), 0, (14,) * 3, (14,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE)
    v = cv2.dilate(m[1:-1, 1:-1], np.ones((7, 7), np.uint8))
    a[..., 3] = 255 - v
    sv(umen(Image.fromarray(a)), 'ik_insta')
    plitka(otkr('tiktok.jpg').resize((B, B), Image.LANCZOS), 'tt')
    # телеграм — круг; углы плитки доливаем цветом той же строки круга
    t = np.asarray(otkr('telegram.webp')).astype(np.float32)
    h, w = t.shape[:2]
    kr_ = np.array([t[y, w // 2 if y < 330 or y > 960 else (w // 2 - int((h * h / 4 - (y - h / 2) ** 2) ** 0.5) + 24), :3] for y in range(h)])
    kr_ = cv2.GaussianBlur(kr_[:, None], (1, 41), 9)
    k = t[..., 3:] / 255
    sv(umen(Image.fromarray(np.dstack([t[..., :3] * k + kr_ * (1 - k), np.full((h, w), 255.0)]).round().astype(np.uint8)).resize((B, B), Image.LANCZOS)), 'tmp_tg')
    plitka(Image.fromarray(np.dstack([t[..., :3] * k + kr_ * (1 - k), np.full((h, w), 255.0)]).round().astype(np.uint8)).resize((B, B), Image.LANCZOS), 'tg')
    sv(umen(otkr('telegram.webp')), 'ik_tgk')
    os.remove(os.path.join(S5, 'tmp_tg.png'))
    # ютуб — красная кнопка на белой плитке, как на iPhone
    y = otkr('youtube.png')
    b = grad('#ffffff', '#ffffff')
    s = round(B * 0.74)
    y = y.resize((s, round(s * y.height / y.width)), Image.LANCZOS)
    b.alpha_composite(y, ((B - y.width) // 2, (B - y.height) // 2))
    plitka(b, 'yt')


def ostalnye():
    """соседи по экрану: такие же чистые и яркие"""
    D = ImageDraw.Draw
    k = B / 100
    q = lambda *v: tuple(x * k for x in v)  # noqa: E731
    shr_ = lambda n, z: ImageFont.truetype(os.path.join(R5, 'assets', 'fonts', n), round(z * k))  # noqa: E731
    # фото: восемь лепестков
    im = np.full((B, B, 3), 255.0, np.float32)
    for i, c in enumerate(('#f7941d', '#fdc60b', '#c5d92d', '#5bb947', '#39a9dc', '#5a6bc0', '#a05fb4', '#ee4a5b')):
        l = Image.new('L', (B, B), 0)
        D(l).rounded_rectangle(q(39.5, 13, 60.5, 47), radius=10.5 * k, fill=255)
        l = np.asarray(l.rotate(-45 * i, Image.BICUBIC, center=(B / 2, B / 2))).astype(np.float32)[..., None] / 255
        im *= 1 - l * (1 - np.array([int(c[j : j + 2], 16) for j in (1, 3, 5)], np.float32) / 255)
    plitka(Image.fromarray(im.round().astype(np.uint8)), 'foto')
    # камера
    im = grad('#f2f2f4', '#c6c6cc')
    d = D(im)
    d.rounded_rectangle(q(18, 32, 82, 74), radius=8 * k, fill='#1c1c1e')
    d.polygon([q(35, 34), q(40, 25), q(60, 25), q(65, 34)], fill='#1c1c1e')
    d.ellipse(q(35.5, 38.5, 64.5, 67.5), fill='#e6e6ea')
    d.ellipse(q(39, 42, 61, 64), fill='#1c1c1e')
    d.ellipse(q(71, 37, 76, 42), fill='#ffcc00')
    plitka(im, 'kam')
    # погода
    im = grad('#1d6fe0', '#6cc4fb')
    d = D(im)
    d.ellipse(q(20, 20, 58, 58), fill='#ffd426')
    for x, y, r in ((40, 62, 13), (56, 54, 17), (71, 63, 12)):
        d.ellipse(q(x - r, y - r, x + r, y + r), fill='#ffffff')
    d.rounded_rectangle(q(28, 60, 83, 75.5), radius=7.7 * k, fill='#ffffff')
    plitka(im, 'pogoda')
    # почта
    im = grad('#1ea5fc', '#1a63f0')
    d = D(im)
    d.rounded_rectangle(q(17, 28, 83, 72), radius=6 * k, fill='#ffffff')
    d.line([q(20, 32), q(46, 53), q(50, 54.5), q(54, 53), q(80, 32)], fill='#1c86f6', width=round(3 * k), joint='curve')
    plitka(im, 'pochta')
    # заметки
    im = grad('#ffffff', '#fbfbf7')
    d = D(im)
    im.paste(grad('#ffd84a', '#f9b80e', B, round(27 * k)), (0, 0))
    for i in range(22):
        d.ellipse(q(2 + i * 4.6, 29.4, 3.7 + i * 4.6, 31.1), fill='#bdb9ae')
    for i in range(3):
        d.line([q(0, 47 + i * 18), q(100, 47 + i * 18)], fill='#d5d3cc', width=round(1.3 * k))
    plitka(im, 'zam')
    # часы: чёрная плитка, белый циферблат
    im = grad('#1c1c1e', '#1c1c1e')
    d = D(im)
    d.ellipse(q(9, 9, 91, 91), fill='#ffffff')
    f = shr_('Nunito-ExtraBold.ttf', 11) if os.path.exists(os.path.join(R5, 'assets', 'fonts', 'Nunito-ExtraBold.ttf')) else None
    for i in range(12):
        a = math.radians(30 * i)
        x, y = 50 + 33 * math.sin(a), 50 - 33 * math.cos(a)
        if f:
            d.text(q(x, y), str(i or 12), font=f, fill='#1c1c1e', anchor='mm')
        else:
            d.line([q(50 + 31 * math.sin(a), 50 - 31 * math.cos(a)), q(50 + 37 * math.sin(a), 50 - 37 * math.cos(a))], fill='#1c1c1e', width=round((3.4 if i % 3 == 0 else 2) * k))
    for a, l, w, c in ((-60, 20, 3.6, '#1c1c1e'), (48, 29, 3.2, '#1c1c1e'), (190, 31, 1.5, '#ff9500')):
        r = math.radians(a)
        d.line([q(50, 50), q(50 + l * math.sin(r), 50 - l * math.cos(r))], fill=c, width=round(w * k))
    d.ellipse(q(46.6, 46.6, 53.4, 53.4), fill='#1c1c1e')
    d.ellipse(q(48.4, 48.4, 51.6, 51.6), fill='#ff9500')
    plitka(im, 'chasy')
    # настройки: шестерня
    im = grad('#e2e2e7', '#8e8e93')
    d = D(im)
    P_ = []
    for i in range(24 * 4):
        a = i / 96 * 2 * math.pi
        r = 36.5 if (i // 2) % 2 == 0 else 31.5
        P_.append(q(50 + r * math.sin(a), 50 - r * math.cos(a)))
    d.polygon(P_, fill='#4a4a4f')
    d.ellipse(q(23, 23, 77, 77), fill='#d4d4d9')
    d.ellipse(q(40, 40, 60, 60), fill='#4a4a4f')
    for i in range(3):
        a = math.radians(30 + 120 * i)
        d.line([q(50, 50), q(50 + 29 * math.sin(a), 50 - 29 * math.cos(a))], fill='#4a4a4f', width=round(6 * k))
    d.ellipse(q(44.5, 44.5, 55.5, 55.5), fill='#d4d4d9')
    plitka(im, 'nastr')
    # календарь, компас, здоровье, калькулятор
    im = grad('#ffffff', '#ffffff')
    d = D(im)
    d.text(q(50, 22), 'ПЯТНИЦА', font=shr_('ShantellSans-ExtraBold.ttf', 13), fill='#ff3b30', anchor='mm')
    d.text(q(50, 60), '14', font=shr_('ShantellSans-ExtraBold.ttf', 50), fill='#1c1c1e', anchor='mm')
    plitka(im, 'kal')
    im = grad('#ffffff', '#f4f4f6')
    m = Image.new('L', (B, B), 0)
    D(m).ellipse(q(8, 8, 92, 92), fill=255)
    im.paste(grad('#1fc3fb', '#1c6cf2'), (0, 0), m)
    d = D(im)
    for i in range(36):
        a = math.radians(10 * i)
        d.line([q(50 + (34 if i % 3 == 0 else 36.5) * math.sin(a), 50 - (34 if i % 3 == 0 else 36.5) * math.cos(a)), q(50 + 39.5 * math.sin(a), 50 - 39.5 * math.cos(a))], fill='#ffffff', width=round(1.3 * k))
    d.polygon([q(76, 24), q(55, 55), q(45, 45)], fill='#ff3b30')
    d.polygon([q(24, 76), q(55, 55), q(45, 45)], fill='#ffffff')
    plitka(im, 'saf')
    im = grad('#ffffff', '#ffffff')
    P_ = []
    for i in range(120):
        t = i / 120 * 2 * math.pi
        P_.append(q(64 + 1.32 * 16 * math.sin(t) ** 3, 37 - 1.32 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    m = Image.new('L', (B, B), 0)
    D(m).polygon(P_, fill=255)
    im.paste(grad('#ff6482', '#ff2d55'), (0, 0), m)
    plitka(im, 'zdor')
    im = grad('#1c1c1e', '#1c1c1e')
    d = D(im)
    for i in range(3):
        for j in range(3):
            d.ellipse(q(13 + j * 26, 13 + i * 26, 35 + j * 26, 35 + i * 26), fill='#ff9f0a' if j == 2 else '#a5a5a9' if i == 0 else '#3a3a3d')
    plitka(im, 'kalk')


if __name__ == '__main__':
    tochnye()
    ostalnye()
