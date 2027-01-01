"""Каталог набора: листы картинок с именами (katalog/*.jpg) и KATALOG.md. python3 library/nabor/katalog.py [папка …]"""

import json
import os
import sys
import textwrap
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))


def F(z, w=800):
    return ImageFont.truetype(os.path.join(D, '..', '..', 'zhivoy', 'shrift', f'Ruka{w}.ttf'), z)


N = json.load(open(os.path.join(D, 'nabor.json'), encoding='utf-8'))
OPIS = json.load(open(os.path.join(D, 'opis.json'), encoding='utf-8'))
CH = dict(koty=4, kartiny=3, mesta=3, lyudi=4, lapy=4, telefon=5, noutbuk=4, logo=6, predmety=6, bumagi=5, obshee=5)


def sloy(n):
    """Слой целиком: заплатка накладывается на основной."""
    e = N[n]
    im = Image.open(os.path.join(D, e['p'], n + '.webp')).convert('RGBA')
    if 'ot' not in e:
        return im
    o = sloy(e['ot']).copy()
    y = 0
    for x0, y0, w, h in e['r']:
        o.paste(im.crop((0, y, w, y + h)), (x0, y0))
        y += h
    return o


def odin(z):
    n, w, h = z
    im = sloy(n)
    b = im.getbbox() or (0, 0, 1, 1)
    im = im.crop(b)
    k = min(w / im.width, h / im.height, 1.0)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def list_(g):
    im = [n for n in OPIS[g] if n != '_']
    k = CH.get(g, 5)
    W, w = 2000, 2000 // k
    hi = round(w * 0.74)
    hs = hi + 118
    with ProcessPoolExecutor(3) as ex:
        L = list(ex.map(odin, [(n if n in N else n + '_bz', w - 26, hi - 16) for n in im]))
    r = -(-len(im) // k)
    S = Image.new('RGB', (W, 76 + r * hs), '#ffffff')
    d = ImageDraw.Draw(S)
    d.text((16, 12), g, font=F(44), fill='#1d1716')
    d.text((30 + d.textlength(g, font=F(44)), 26), OPIS[g]['_'], font=F(24, 400), fill='#6b625c')
    for i, (n, q) in enumerate(zip(im, L)):
        x, y = i % k * w, 76 + i // k * hs
        d.rectangle([x + 5, y + 4, x + w - 6, y + hi], fill='#eef1f4', outline='#d8dde2')
        S.paste(q, (x + (w - q.width) // 2, y + 4 + (hi - q.height) // 2), q)
        d.text((x + 10, y + hi + 4), n, font=F(27), fill='#c0392b')
        for j, s in enumerate(textwrap.wrap(OPIS[g][n], round((w - 16) / 12.8))[:3]):
            d.text((x + 10, y + hi + 36 + j * 25), s, font=F(21, 400), fill='#33302e')
    p = os.path.join(D, 'katalog', g + '.jpg')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    S.save(p, quality=80, optimize=True)
    return g, len(im), os.path.getsize(p) // 1024


if __name__ == '__main__':
    G = sys.argv[1:] or list(OPIS)
    for g in G:
        print(*list_(g), 'КБ', flush=True)
    M = ['# Набор вырезанных деталей', '',
         'Собирается сам: `python3 library/nabor/katalog.py` (описания — `opis.json`). Картинки с именами — `katalog/*.jpg`.', '']
    for g, L in OPIS.items():
        M += [f'## {g}', '', L['_'], '', f'![{g}](katalog/{g}.jpg)', '', '| имя | что это | слои |', '|---|---|---|']
        for n, s in L.items():
            if n == '_':
                continue
            sl = [q for q, s_ in (('без зрачков', n + '_bz'), ('зрачки', 'zr_' + n), ('веки', 'zv_' + n)) if s_ in N]
            M.append(f'| `{n}` | {s} | {", ".join(sl)} |')
        M.append('')
    open(os.path.join(D, 'KATALOG.md'), 'w', encoding='utf-8').write('\n'.join(M))
