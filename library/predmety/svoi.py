"""Свои предметы первого канала, вторая половина набора: нарисованы кодом тушью и акварелью (videos/L06_proba/v3) или
сняты с комнаты кота. python3 library/predmety/svoi.py — собрать PNG и общий лист list.jpg. Слои пробы должны быть готовы: v3/sobrat.py"""

import json
import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(D))
V = os.path.join(R, 'videos', 'L06_proba')
sys.path.insert(0, D)
import narezka as N  # noqa: E402

B3, B2 = os.path.join(V, 'v3', 'sloi', ''), os.path.join(V, 'v2', 'sloi', '')
KR = [
    (2136, 935),
    (2137.5, 925),
    (2143, 918),
    (2158, 914),
    (2180, 912),
    (2206, 910.5),
    (2235, 910.5),
    (2262, 912.5),
    (2282, 916),
    (2295, 920),
    (2301, 926),
    (2303, 936),
    (2303.5, 946),
    (2311, 946),
    (2322, 947.5),
    (2335, 953),
    (2347, 963.5),
    (2355, 978),
    (2358.5, 996),
    (2357.5, 1014),
    (2352, 1030),
    (2342, 1046),
    (2327, 1059),
    (2312, 1065),
    (2300, 1066),
    (2298, 1078),
    (2290, 1088.5),
    (2276, 1095.5),
    (2258, 1099.5),
    (2230, 1101),
    (2205, 1101),
    (2180, 1099.5),
    (2160, 1096),
    (2148, 1090),
    (2140, 1080),
    (2137, 1064),
    (2136, 1030),
    (2136, 980),
]
DY = [
    (2302, 976),
    (2310, 974.5),
    (2320, 978),
    (2328, 987),
    (2331, 998),
    (2330, 1010),
    (2325, 1022),
    (2316, 1032),
    (2304, 1037),
    (2302, 1010),
]
KN = [
    (418, 878),
    (560, 878),
    (700, 880),
    (742, 881.5),
    (748, 887),
    (747, 897),
    (740, 903),
    (741, 948),
    (752, 951),
    (753, 957),
    (768, 959.5),
    (775, 965),
    (775.5, 972),
    (768, 978),
    (768, 1036),
    (778, 1040),
    (779, 1048),
    (760, 1056),
    (690, 1083),
    (645, 1099),
    (600, 1100),
    (450, 1099),
    (290, 1096),
    (275, 1086),
    (268.5, 1068),
    (266.5, 1045),
    (269.5, 1022),
    (277, 1008),
    (291, 1000),
    (307, 996),
    (300.5, 985),
    (298, 965),
    (298, 938),
    (302, 922),
    (313, 909),
    (345, 899),
    (385, 885),
]


def otk(p):
    return np.array(Image.open(p).convert('RGBA')).astype(np.float32)


def mnog(P, h, w, k=6):
    P = np.array(P, np.float32)
    n = len(P)
    t = np.linspace(0, 1, 7)[:-1, None]
    C = []
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        C.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    q = np.zeros((h * k, w * k), np.uint8)
    cv2.fillPoly(q, [np.round(np.concatenate(C) * k).astype(np.int32)], 255)
    return cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def iz_komnaty(b, P, dyr=None):
    a = otk(B2 + 'komn.png')[b[1] : b[3], b[0] : b[2]]
    h, w = a.shape[:2]
    m = mnog(np.array(P) - (b[0], b[1]), h, w)
    if dyr:
        m = m * (1 - mnog(np.array(dyr) - (b[0], b[1]), h, w))
    a[..., 3] = m * 255
    return a


def s_belogo(a, svet=236):
    """рисунок на белом: всё светлое и бесцветное, что соединено с краем, — фон, вместе с мягкой тенью"""
    h, w = a.shape[:2]
    lab = cv2.cvtColor(a[..., :3] / 255, cv2.COLOR_RGB2LAB)
    L = lab[..., 0] * 2.55
    C = np.hypot(lab[..., 1], lab[..., 2])
    z = ((L > svet - 26) & (C < 7) | (L > svet)).astype(np.uint8)
    z = np.pad(z, 2, constant_values=1)
    n, q = cv2.connectedComponents(z, connectivity=4)
    f = (q == q[0, 0])[2:-2, 2:-2].astype(np.uint8)
    f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = 1 - f
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 500]).astype(np.float32)
    A = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
    o = a.copy()
    o[..., :3] = np.clip((a[..., :3] - (1 - A[..., None]) * 252) / np.maximum(A[..., None], 0.3), 0, 255)
    o[..., 3] = A * 255
    return o


def noutbuk():
    s = Image.open(B3 + 'ek_den.png').convert('RGBA').resize((1920, 1296), Image.LANCZOS)
    n = Image.open(B3 + 'nb_pered.png').convert('RGBA').resize((2360, 1760), Image.LANCZOS)
    o = Image.new('RGBA', n.size, (0, 0, 0, 0))
    o.alpha_composite(s, (220, 130))
    o.alpha_composite(n)
    return np.array(o).astype(np.float32)


def sl(n):
    return lambda: otk(B3 + n + '.png')


P = {
    'noutbuk_ekran': (noutbuk, 900, 'ноутбук, на экране отчёт'),
    'okno_soobscheniya': (sl('ek_gotovo'), 700, 'окно «Файл сохранён»'),
    'okno_zagruzki': (sl('ek_okoshko'), 700, 'окно «Сохраняю файл»'),
    'telefon_ekran': (sl('tel_1431'), 820, 'телефон включён'),
    'sekundomer': (sl('sek3'), 560, 'секундомер'),
    'bloknot': (sl('bloknot'), 900, 'список дел'),
    'dogovor': (sl('dogovor'), 900, 'договор с самим собой'),
    'list_zheltyi': (sl('stik'), 500, 'жёлтый листок'),
    'karandash': (sl('karand'), 720, 'карандаш'),
    'polotence': (sl('pol_osnova'), 900, 'полотенце'),
    'svertok': (sl('svertok'), 900, 'свёрток с бантом'),
    'kruzhka_sinyaya': (lambda: iz_komnaty((2120, 895, 2375, 1115), KR, DY), 240, 'синяя кружка'),
    'knigi': (lambda: iz_komnaty((250, 865, 795, 1115), KN), 540, 'две книги'),
    'polka_kotik': (lambda: s_belogo(otk(B2 + 'komn.png')[30:830, 40:800]), 760, 'полка с цветком и котиком'),
    'snimki': (lambda: s_belogo(otk(B2 + 'foto.png')), 560, 'снимки на скотче'),
    'taburet': (lambda: otk(B2 + 'skam.png'), 780, 'табуретка'),
}


def list_():
    d = json.load(open(os.path.join(D, 'predmety.json')))
    f = ImageFont.truetype(os.path.join(R, 'assets/fonts/Neucha-Regular.ttf'), 25)
    F = ImageFont.truetype(os.path.join(R, 'assets/fonts/Neucha-Regular.ttf'), 52)
    cols, w, h = 8, 300, 322
    A = [k for k in d if k in N.P]
    B = [k for k in d if k in P]

    def r(q):
        return (len(q) + cols - 1) // cols

    im = Image.new('RGB', (cols * w, (r(A) + r(B)) * h + 2 * 96), 'white')
    dr = ImageDraw.Draw(im)
    y = 0
    for t, Q in (('Нарисованы для канала', B), ('Вырезаны из твоих картинок', A)):
        dr.text((36, y + 26), t, font=F, fill='#222')
        y += 96
        for i, n in enumerate(Q):
            a = Image.open(os.path.join(D, d[n]['file'])).convert('RGBA')
            k = min((w - 46) / a.width, (h - 74) / a.height)
            a = a.resize((max(1, int(a.width * k)), max(1, int(a.height * k))), Image.LANCZOS)
            X, Y = i % cols * w, y + i // cols * h
            im.paste(a, (X + (w - a.width) // 2, Y + 4 + (h - 66 - a.height) // 2), a)
            dr.text((X + w / 2, Y + h - 40), d[n]['what'], font=f, fill='#444', anchor='mm')
        y += r(Q) * h
    im.save(os.path.join(D, 'list.jpg'), quality=91)
    return im.size, len(B), len(A)


def katalog():
    """predmety.json и list.jpg заново на обе половины набора: вырезанные из картинок (narezka.P) и свои (P)"""
    d = {k: dict(file=k + '.png', from_=os.path.basename(N.src(v[0])), box=v[1], what=v[4]) for k, v in N.P.items()}
    for n, (_, _, what) in P.items():
        d[n] = dict(
            file=n + '.png',
            from_='нарисовано: videos/L06_proba/v3'
            if n not in ('kruzhka_sinyaya', 'knigi', 'polka_kotik', 'snimki', 'taburet')
            else 'комната кота: videos/L06_proba/v2/komnata.py',
            what=what,
        )
    json.dump(d, open(os.path.join(D, 'predmety.json'), 'w'), ensure_ascii=False, indent=1)
    return list_()


if __name__ == '__main__':
    if '--list' not in sys.argv:
        for n, (f, mx, _) in P.items():
            im = Image.fromarray(np.clip(f() + 0.5, 0, 255).astype(np.uint8), 'RGBA')
            im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
            k = min(1, mx / max(im.size))
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            im.save(os.path.join(D, n + '.png'), optimize=True)
            print(n, im.size, os.path.getsize(os.path.join(D, n + '.png')) // 1024, 'КБ')
    print(*katalog())
