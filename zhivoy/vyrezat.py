"""Новый предмет в набор из картинки на белом листе.

python3 zhivoy/vyrezat.py КАРТИНКА --spisok                 что на ней есть: лист с номерами кусков, путь печатает
python3 zhivoy/vyrezat.py КАРТИНКА ИМЯ --kusok 2 --opis "жёлтый карандаш" [--papka predmety] [--shchel 9]
      [--ramka x0,y0,x1,y1]   взять только это место      [--lasso x,y x,y …]  обвести: всё снаружи станет белым
      [--dyrki x,y …]         сквозные места (ручка кружки) [--bez-x2]          не увеличивать
КАРТИНКА — путь или кусок имени из library/cat/originals. Бумага выравнивается в чистый белый, рисунок увеличивается вдвое нейросетью,
фон снимается по контуру тушью, без белой каймы. Слой ложится в library/nabor, описание — в opis.json, лист каталога обновляется.
Координаты — в точках исходной картинки. Чужие картинки и картинки второго канала сюда не класть."""

import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
NB = os.path.join(R, 'library', 'nabor')
sys.path[:0] = [os.path.join(R, 'scripts'), NB]
import kraya as K  # noqa: E402
import obvodka as OB  # noqa: E402


def belo(a):
    """Бумага картинки становится чисто белой: делим на плавную карту её же цвета."""
    import canvas as cv

    a = a.astype(np.float32)
    h, w = a.shape[:2]
    k = max(1, round(max(h, w) / 1536))
    m = cv2.resize(a, (w // k, h // k), interpolation=cv2.INTER_AREA)
    col, _ = cv.paper_color(m)
    mp = cv2.resize(cv.paper_map(m, col), (w, h), interpolation=cv2.INTER_LINEAR)
    return np.clip(a / mp * 255.0, 0, 255).round().astype(np.uint8)


def x2(a):
    os.environ.setdefault('UPSCALE_THREADS', str(os.cpu_count()))
    import upscale as U

    h, w = a.shape[:2]
    big = np.asarray(Image.fromarray(a).resize((w * 2, h * 2), Image.LANCZOS), np.float32)
    s = U.session()
    return np.clip(U._waifu2x(a, s, big), 0, 255).round().astype(np.uint8) if s else big.round().astype(np.uint8)


def alfa(a, dyrki=(), shchel=9, ten=True):
    """Фон — светлое, связанное с краем листа (и дырки по точкам). Тень на полу тоже фон. Контур тушью остаётся целым."""
    f = a.astype(np.float32)
    mn = f.min(2)
    sat = f.max(2) - mn
    svet = ((mn > 232) | ((mn > 150) & (sat < 34) & ten & (cv2.GaussianBlur(f.mean(2), (0, 0), 2) > 172))).astype(np.uint8)
    vse = svet.copy()
    if shchel:  # узкие щели в контуре закрыты: белое внутри рисунка не утекает в фон
        svet = svet & (1 - cv2.dilate((mn < 120).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * shchel + 1,) * 2)))
    pad = np.pad(svet, 2, constant_values=1)
    m = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(pad, m, (0, 0), 2)
    for x, y in dyrki:
        if pad[y + 2, x + 2] == 1:
            cv2.floodFill(pad, m, (x + 2, y + 2), 2)
    fon = (pad == 2)[2:-2, 2:-2]
    if shchel:
        q = fon.astype(np.uint8)
        for _ in range(shchel + 1):
            q = cv2.dilate(q, np.ones((3, 3), np.uint8)) & vse
        fon = q.astype(bool)
    obj = ~fon
    n, lab, st, _ = cv2.connectedComponentsWithStats(obj.astype(np.uint8), 8)
    for i in range(1, n):
        if st[i, 4] < 160:
            obj[lab == i] = False
    # у самой границы прозрачность — по темноте туши, цвет — без примеси белого: каймы не остаётся
    d = cv2.distanceTransform(obj.astype(np.uint8), cv2.DIST_L2, 5)
    do = cv2.distanceTransform((~obj).astype(np.uint8), cv2.DIST_L2, 5)
    al = obj.astype(np.float32)
    kr = (d <= 3.2) & (do <= 2.2)
    t = np.clip((250 - f.mean(2)) / 180, 0, 1)
    al[kr] = t[kr]
    al[(~obj) & ~kr] = 0
    q = kr & (al > 0.02) & (al < 0.995)
    f[q] = np.clip((f[q] - 255 * (1 - al[q])[:, None]) / al[q][:, None], 0, 255)
    return np.dstack([f, al * 255]).round().astype(np.uint8)


def kuski(o, minpl):
    m = cv2.dilate((o[..., 3] > 20).astype(np.uint8), np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    return sorted((int(st[i, 0]), int(st[i, 1]), int(st[i, 2]), int(st[i, 3]), i) for i in range(1, n) if st[i, 4] > minpl), lab


def zapis(op):
    """opis.json: по строке на слой — так правку видно глазами."""
    q = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731
    s = ',\n'.join(f'{q(k)}: {{\n' + ',\n'.join(f' {q(n)}: {q(t)}' for n, t in g.items()) + '\n}' for k, g in op.items())
    open(f'{NB}/opis.json', 'w', encoding='utf-8').write('{\n' + s + '\n}\n')


def tochki(s):
    return [tuple(int(float(v)) for v in q.split(',')) for q in s or []]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('kart')
    p.add_argument('imya', nargs='?')
    p.add_argument('--spisok', action='store_true')
    p.add_argument('--kusok', type=int, default=1)
    p.add_argument('--opis', default='')
    p.add_argument('--papka', default='predmety')
    p.add_argument('--shchel', type=int, default=9)
    p.add_argument('--min', type=int, default=6000)
    p.add_argument('--ramka')
    p.add_argument('--lasso', nargs='*')
    p.add_argument('--dyrki', nargs='*')
    p.add_argument('--bez-x2', action='store_true')
    z = p.parse_args()
    f = z.kart if os.path.exists(z.kart) else next(iter(sorted(glob.glob(f'{R}/library/cat/originals/*{z.kart}*'))), None)
    if not f:
        raise SystemExit('нет картинки ' + z.kart)
    a = belo(np.asarray(Image.open(f).convert('RGB')))
    L, dy = tochki(z.lasso), tochki(z.dyrki)
    if L:
        m = np.zeros(a.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.array(L, np.int32)], 1)
        a[m == 0] = 255
    x0 = y0 = X = Y = 0
    if z.ramka:
        x0, y0, x1, y1 = (int(v) for v in z.ramka.split(','))
        a = a[y0:y1, x0:x1].copy()
        dy = [(x - x0, y - y0) for x, y in dy]
    o = alfa(a, dy, max(2, z.shchel // 2))
    B, lab = kuski(o, z.min)
    if z.spisok or not z.imya:
        im = Image.fromarray(a)
        d = ImageDraw.Draw(im)
        sh = ImageFont.truetype(os.path.join(R, 'zhivoy', 'shrift', 'Ruka800.ttf'), max(24, a.shape[1] // 30))
        for i, (x, y, w, h, _) in enumerate(B):
            d.rectangle([x, y, x + w, y + h], outline='#e2433f', width=4)
            d.text((x + 8, y + 4), str(i + 1), font=sh, fill='#e2433f')
        kuda = os.path.join(tempfile.gettempdir(), os.path.splitext(os.path.basename(f))[0] + '_kuski.jpg')
        im.save(kuda, quality=88)
        print(f'{len(B)} кусков: ' + '; '.join(f'{i + 1} — {w}×{h} на {x},{y}' for i, (x, y, w, h, _) in enumerate(B)) + f'\n{kuda}')
        return
    est, op = (json.load(open(f'{NB}/{q}.json', encoding='utf-8')) for q in ('nabor', 'opis'))
    if z.imya in est:
        raise SystemExit(f'слой {z.imya} уже есть; возьми другое имя')
    if not z.opis:
        raise SystemExit('нужно --opis: по нему предмет потом находят')
    x, y, w, h, i = B[z.kusok - 1]
    if not z.bez_x2:  # увеличивается только место самого предмета: на весь лист нейросети нужно больше минуты
        X, Y = max(0, x - 48), max(0, y - 48)
        b = x2(a[Y : y + h + 48, X : x + w + 48])
        m = cv2.resize((lab[Y : y + h + 48, X : x + w + 48] == i).astype(np.uint8), b.shape[1::-1], interpolation=cv2.INTER_NEAREST) > 0
        o = alfa(b, [((u - X) * 2, (v - Y) * 2) for u, v in dy if X <= u < x + w + 48 and Y <= v < y + h + 48], z.shchel)
        B, lab = kuski(o, z.min)
        x, y, w, h, i = max(B, key=lambda t: (m & (lab == t[4])).sum())
    q = o[y : y + h, x : x + w].copy()
    q[..., 3][lab[y : y + h, x : x + w] != i] = 0
    # откуда вырезано, запоминается сразу, и край берётся с самой картинки: у кота и лапы — весь (kraya.py), у вещи — линия тушью,
    # которая осталась на картинке (obvodka.py). Осмотр потом сверяет то же самое
    k, meh = 1 if z.bez_x2 else 2, z.papka in ('koty', 'lapy')
    ist = {'f': os.path.basename(f), 'xy': [-(x0 + X) * k - x, -(y0 + Y) * k - y], **({'m': 1} if k == 1 else {})}
    OB.zapisat(z.imya, ist if os.path.exists(os.path.join(OB.ORIG, ist['f'])) else {'tak': 'картинки нет в library/cat/originals'}, meh)
    q = q.astype(np.float32)
    if z.imya in K.IST:
        r, W, lin = K.krai(z.imya, q, meh)
        q = K.slit(q, r, W)
        for _, t, u, v in lin:
            print(f'{z.imya} {u},{v}: {K.CHTO[t]}')
    elif OB.nado(z.imya):
        q = OB.vernut(z.imya, q)
    q = np.clip(np.round(q), 0, 255).astype(np.uint8)
    with tempfile.TemporaryDirectory() as t:
        Image.fromarray(q).save(f'{t}/{z.imya}.png')
        json.dump([{'s': z.imya, 'f': f'{t}/{z.imya}.png'}], open(f'{t}/s.json', 'w'))
        op.setdefault(z.papka, {'_': z.papka})[z.imya] = z.opis
        zapis(op)
        subprocess.run([sys.executable, f'{NB}/upakovat.py', f'{t}/s.json'], check=True)
    subprocess.run([sys.executable, f'{NB}/katalog.py', z.papka], check=True)
    print(f'готово: {z.imya} {w}×{h} в library/nabor/{z.papka}; лист — library/nabor/katalog')


if __name__ == '__main__':
    main()
