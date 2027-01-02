"""Осмотр слоёв и допуск в ролик: слой, который никто не посмотрел крупно, движок не рисует (zhivoy/sloy.js).

python3 library/nabor/osmotr.py [имя | папка …]                     что программа нашла сама и что ещё не принято
python3 library/nabor/osmotr.py [имя | папка …] --list ЛИСТ.jpg     листы для глаз: ЛИСТ_01.jpg…, рядом ЛИСТ.json
                                                                  (без имён — всё, что ещё не принято)
python3 library/nabor/osmotr.py --prinyat ЛИСТ.json                 принять то, что на листах, — после того как листы посмотрели
--sloi ПАПКА — свои слои ролика: смотрятся и принимаются там же, в ПАПКА/dopusk.json.

Программа ищет то, за что владелец возвращал ролик 31.12 и 01.01:
  край       кот или лапа не прошли kraya.py: край грубее, чем на картинке, дырка, серый остаток
  ус, кусок  на картинке есть, а в слое оборвано или пусто;  краска — пропала внутри контура
  обрыв      ус или прядь обрезаны краем самой вырезки, а на картинке идут дальше: "pole" или "liniya" в kraya.json
  контур     у края шерсти нет линии тушью: клок чужой тени, заплатка, срезанная прядь — "ubrat" или "liniya" в kraya.json
  просвет    полупрозрачное пятно внутри: сквозь шерсть виден фон — "latka" в kraya.json
  дырка      у кончика пряди: на картинке там бледный мех, а линии тушью между ним и пустотой нет — "latka", а если просвет
             такой и на картинке — точка в "tak"
  разные     правка попала не во все слои кота (без зрачков, с закрытыми глазами), а ролик рисует именно их
  бледное    светлые точки между контуром и мехом
  цвет       середина уха серая, а на картинке рыжая: цвет съела правка, вернёт cveta.py
  зрачок     срезан, под ним чёрный след прежнего, бликов в глазу больше одного
  огонь      пламя наклеено поверх меха или висит рядом: ножка растёт из самого кончика хвоста
  линия      обводка вещи осталась на картинке, с которой её вырезали: вернёт veshchi.py (см. obvodka.py)
  откуда     неизвестно, с какой картинки вещь, сверить не с чем: python3 library/nabor/obvodka.py --nayti ИМЯ
  срез       ровная кромка без контура тушью;  рваный — лохматый край у гладкой вещи
  бумага     белая кайма или белый просвет;  крошки — оторванные кусочки
Остальное видно на листе глазами: линия туши пунктиром — в tush.json, чужая вещь или пятно — в kraya.json или veshchi.py.
Найденное чинится; если так и задумано — причина словами в osmotr.json, без неё слой не принимается. Отпечаток считает движок: поменялся
рисунок, точки глаз или место огня — слой смотрят заново."""

import argparse
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import cveta as CV  # noqa: E402
import kraya as K  # noqa: E402
import obvodka as OB  # noqa: E402
import ogonek as O  # noqa: E402

LISTJS = os.path.join(D, '..', '..', 'zhivoy', 'list.js')
MOHNATYE = {'koty', 'lapy'}
EKRANY = {'logo', 'telefon', 'noutbuk'}  # экраны и значки стоят внутри рамки: край у них не виден
CELYE = {'mesta', 'kartiny'}  # комнаты и картинки целиком: смотрятся глазами, края у них нет


def chit(f):
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}


N, DA = O.NAB, chit(os.path.join(D, 'osmotr.json'))
SL = {'t': None, 'poz': chit(os.path.join(D, 'pozy.json')), 'glaz': chit(os.path.join(D, 'zrachki.json'))}


def nachat(T):
    """свои слои ролика: папка и её точки поз и глаз"""
    SL['t'] = T
    for k, f in (('poz', 'pozy.json'), ('glaz', 'zrachki.json')):
        SL[k] |= chit(os.path.join(T, f)) if T else {}
    OB.IV |= chit(os.path.join(T, 'istoki_v.json')) if T else {}


def est(n):
    return n in N or bool(SL['t'] and os.path.exists(os.path.join(SL['t'], n + '.png')))


def papka(n):
    """чем слой считать: своего кота видно по точкам позы, остальное своё — вещь"""
    return N[n]['p'] if n in N else 'koty' if n in SL['poz'] else 'predmety'


def ramka(m, z):
    ys, xs = np.nonzero(m)
    return [z, tuple(int(v) for v in (xs.min(), ys.min(), xs.max(), ys.max()))]


def krupnoe(m, s=40):
    """самый большой кусок маски, если он не мельче s точек"""
    k, l_, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    i = int(st[1:, 4].argmax()) + 1 if k > 1 else 0
    return ramka(l_ == i, float(st[i, 4])) if i and st[i, 4] >= s else None


def kromki(m, tush, mah):
    """Самая длинная ровная кромка без туши, в долях ширины: [(доля, x0, y0, x1, y1)]."""
    out = []
    for os_ in (0, 1):
        q = m if os_ == 0 else m.T
        t = tush if os_ == 0 else tush.T
        h, w = q.shape
        for storona in (1, -1):
            k = np.roll(q, -storona, 0)
            k[-1 if storona == 1 else 0] = False
            kr = q & ~k
            for y in np.where(kr.sum(1) > 0.07 * w)[0]:
                xs = np.where(kr[y])[0]
                for g in np.split(xs, np.where(np.diff(xs) > 3)[0] + 1):
                    if len(g) < max(60, 0.1 * w):
                        continue
                    a, b = (y - 7, y + 1) if storona == 1 else (y, y + 8)
                    if not mah and t[max(0, a) : b, g[0] : g[-1] + 1].any(0).mean() > 0.6:
                        continue
                    r = (g[0], y, g[-1], y) if os_ == 0 else (y, g[0], y, g[-1])
                    out.append((len(g) / w, *map(int, r)))
    return sorted(out, reverse=True)[:2]


def kray_(n, a):
    """Край кота против картинки, с которой он вырезан.

    Готовый слой второй проход почти не меняет (замер 01.01: прежние — до 12585 точек в одном месте, новые — до 66)."""
    R, al = {}, a[..., 3]
    o, _, d = (K.kray1 if K.IST[n].get('m') == 1 else K.kray)(n, a)
    r = cv2.morphologyEx((np.abs(o[..., 3] - al) > 140).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    R['край'] = krupnoe(r, 90)
    for k, z in (('dl', 'ус'), ('kus', 'кусок'), ('kras', 'краска'), ('dyra', 'дырка')):
        if d[k]:
            x, y = d[k][0]
            R[z] = [len(d[k]), (x - 40, y - 40, x + 40, y + 40)]
    return R


def obryv_(n, a, zap=12):
    """ус или кончик пряди обрезан прямым краем самого слоя, а на картинке он идёт дальше"""
    if K.IST[n].get('m') == 1:
        a = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR)
    h, w = a.shape[:2]
    u, net = K.ishod(n, h, w, zap)
    tem = (K.v_lab(u)[..., 0] < 62) & ~net
    m = np.pad(a[..., 3] > 128, zap)
    for i, (q, t) in enumerate(((m, tem), (m[:, ::-1], tem[:, ::-1]), (m.T, tem.T), (m.T[:, ::-1], tem.T[:, ::-1]))):
        ys = np.nonzero(q[:, zap])[0]
        for g in np.split(ys, np.where(np.diff(ys) > 1)[0] + 1):
            # сразу за краем на картинке та же тушь: вещь не кончилась, её отрезали
            if 3 <= len(g) <= 60 and t[g[0] : g[-1] + 1, zap - 7 : zap - 1].all(1).sum() >= 2:
                c, v = int(g.mean()) - zap, (0, w - 1, 0, h - 1)[i]
                x, y = (v, c) if i < 2 else (c, v)
                return [len(g), (x - 40, y - 40, x + 40, y + 40)]
    return None


def kontur_(a, m):
    """край шерсти без линии тушью: серый клок чужой тени, заплатка, срезанная прядь. Тонкие волоски и огонь не в счёт"""
    h, w = m.shape
    k, Lab = max(1, max(h, w) / 1500), K.v_lab(a[..., :3])
    L, cv = np.where(m, Lab[..., 0], 100).astype(np.float32), np.hypot(Lab[..., 1], Lab[..., 2])
    tem = cv2.erode(L, O.KRUG(2 * max(3, round(4.5 * k)) + 1)) < 24  # тушь рядом есть
    tol = cv2.dilate(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5), O.KRUG(2 * round(8 * k) + 1)) > 3.2 * k
    R = []
    for c in cv2.findContours(m.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]:
        x, y = c[:, 0, 0], c[:, 0, 1]
        i = np.nonzero(~tem[y, x] & tol[y, x] & (cv[y, x] < 34) & (x > 2) & (y > 2) & (x < w - 3) & (y < h - 3))[0]
        R += [(len(q), x[q], y[q]) for q in np.split(i, np.nonzero(np.diff(i) > 3)[0] + 1) if len(q) >= 15 * k]
    if not R:
        return None
    _, x, y = max(R, key=lambda q: q[0])
    return [len(R), (int(x.min()) - 8, int(y.min()) - 8, int(x.max()) + 8, int(y.max()) + 8)]


def prosvet_(al):
    """полупрозрачное пятно внутри слоя: сквозь лапу виден фон"""
    R = K.prosvety(al)
    if not R:
        return None
    s, (x, y, xx, yy) = ramka(R[0], int(R[0].sum()))
    return [s, (x - 8, y - 8, xx + 8, yy + 8)]


def raznye_(n, a):
    """слои одного кота отличаются только глазами: иначе правка до ролика не дошла — движок рисует кота с чистыми глазами"""
    gl = np.zeros(a.shape[:2], np.uint8)
    for e in SL['glaz'][n]:
        cv2.circle(gl, (round(e[0]), round(e[1])), round(1.7 * max(e[2], e[3])), 1, -1)
    for x in (n + '_bz', 'zv_' + n):
        if est(x):
            b = O.chitat(x, SL['t'])
            # под прозрачным цвет бывает любым: сравнивается то, что видно
            r = np.abs(b[..., :3] * b[..., 3:] / 255 - a[..., :3] * a[..., 3:] / 255).max(2) + np.abs(b[..., 3] - a[..., 3])
            r = (r > 24) & (gl == 0)
            r = cv2.morphologyEx(r.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            if k := krupnoe(r, 60):
                return k
    return None


def ushi_(n, a):
    """сколько рыжей середины уха стало серой (замер 01.01: с потерей — от 0,33 её площади, у целых — до 0,007)"""
    R, (h, w) = {}, a.shape[:2]
    Lu, La = (K.v_lab(cv2.GaussianBlur(t, (0, 0), 2.5)) for t in (K.ishod(n, h, w)[0], a[..., :3]))
    Cu, Ca = (np.hypot(t[..., 1], t[..., 2]) for t in (Lu, La))
    for q in SL['poz'][n].get('ushi', []):
        try:
            m = CV.seredina(Lu, a[..., 3], q)[0]
        except SystemExit:  # кот со спины: середины уха не видно
            continue
        s = m & (Ca < 0.55 * Cu)
        if s.sum() > 0.05 * m.sum():
            R['цвет'] = ramka(s, float(s.sum() / m.sum()))
    return R


def srezan(q):
    """зрачок срезан: целый совпадает со своим поворотом на 180° (замер 01.01: целые до 0,025, срезанные от 0,08)"""
    q = cv2.convexHull(q).astype(np.float32)
    M = cv2.moments(q)
    p = (2 * np.array([M['m10'], M['m01']]) / M['m00'] - q[:, 0]).astype(np.float32)[:, None]
    i, s = cv2.intersectConvexConvex(q, p)[0], cv2.contourArea(q)
    return float(1 - i / (2 * s - i))


def oval(e):
    """овал глаза ломаной: у нового кота края радужки ещё нет"""
    t = np.linspace(0, 2 * np.pi, 60)
    x, y, c, s = e[2] * np.cos(t), e[3] * np.sin(t), np.cos(e[4]), np.sin(e[4])
    return np.stack([e[0] + x * c - y * s, e[1] + x * s + y * c], 1)


def glaza_(n, a):
    """зрачок целый, под ним чисто, блик один"""
    R, h, w = {}, *a.shape[:2]
    zr, bz = (O.chitat(x, SL['t']) for x in ('zr_' + n, n + '_bz'))
    P = [O.poligon(h, w, e[5] if len(e) > 5 else oval(e)) > 0.5 for e in SL['glaz'][n]]
    k, l_, st, ce = cv2.connectedComponentsWithStats((zr[..., 3] > 128).astype(np.uint8), connectivity=8)
    L1 = K.v_lab(bz[..., :3])[..., 0]
    for i, p in enumerate(P):
        e = SL['glaz'][n][i]
        r = max(e[2], e[3])
        C = [j for j in range(1, k) if st[j, 4] > 0.01 * r * r and np.hypot(ce[j][0] - e[0], ce[j][1] - e[1]) < 1.6 * r]
        if not C:
            R['зрачок'] = [0, tuple(int(v) for v in (e[0] - r, e[1] - r, e[0] + r, e[1] + r))]
            continue
        j = min(C, key=lambda j: np.hypot(ce[j][0] - e[0], ce[j][1] - e[1]))
        t = ((l_ == j) & (zr[..., :3].max(2) < 110)).astype(np.uint8)  # блик на краю зрачка — не срез
        ot = srezan(max(cv2.findContours(t, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)) if t.any() else 1
        if ot > 0.04:
            R['зрачок'] = ramka(l_ == j, ot)
        vn = cv2.erode(p.astype(np.uint8), O.KRUG(2 * max(3, round(0.07 * r)) + 1)) > 0
        R['след'] = R.get('след') or krupnoe(vn & (L1 < 42), 12)
        # блик белый; светлая жёлто-зелёная бумага радужки — не блик
        b = cv2.connectedComponentsWithStats((vn & (a[..., :3].min(2) > 200)).astype(np.uint8))[2][1:]
        b = b[b[:, 4] > 0.004 * r * r]
        if len(b) > 1:
            x, y, ww, hh, _ = b[b[:, 4].argmin()]
            R['блики'] = [len(b), (int(x), int(y), int(x + ww), int(y + hh))]
    return R


def osmotr(z):
    n, T = z
    if T != SL['t']:
        nachat(T)
    p, mah = papka(n), papka(n) in MOHNATYE
    a = O.chitat(n if est(n) else n + '_bz', T)
    al, R = a[..., 3], {}
    m = al > 128
    if m.sum() < 900:
        return n, {}
    if n in SL['glaz'] and est('zr_' + n):
        R |= glaza_(n, a)
        R['разные'] = raznye_(n, a)
    o = (SL['poz'].get(n) or {}).get('hv', {}).get('o')
    if o and p == 'koty':
        x, y = (int(min(max(0, v), s - 1)) for v, s in zip(o, (a.shape[1], a.shape[0])))
        d = float(cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)[y, x])
        # место огня — у самого кончика: глубже 6 точек пламя ложится поверх меха наклейкой, вне меха — висит рядом
        if not 0.9 < d < 6 and not SL['poz'][n].get('plamya'):
            R['огонь'] = [d, (x - 50, y - 50, x + 50, y + 50)]
    if n in SL['poz'] and n in K.IST:
        R |= ushi_(n, a)
    if p not in CELYE:
        R |= vid(n, a, m, p, mah)
    return n, {q: v for q, v in R.items() if v and q not in DA.get(n, {})}


def vid(n, a, m, p, mah):
    """край и просветы, без точек глаз и огня"""
    R, al, rgb = {}, a[..., 3], np.clip(np.round(a[..., :3]), 0, 255).astype(np.int16)
    sv, cv = rgb.max(2), rgb.max(2) - rgb.min(2)
    tush = m & (sv < 75)
    belo = m & (rgb.min(2) > 236) & (cv < 12)
    k = [] if p in EKRANY | {'bumagi'} else kromki(m, tush, mah)
    if k:
        R['срез'] = [k[0][0], k[0][1:]]
    vn = cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    kol = m & ~vn
    d = (kol & belo).sum() / max(1, kol.sum())
    if d > 0.04 and p not in ('bumagi', 'noutbuk', 'telefon', 'logo'):
        ys, xs = np.where(kol & belo)
        i = len(xs) // 2
        R['бумага'] = [float(d), (int(xs[i]) - 30, int(ys[i]) - 30, int(xs[i]) + 30, int(ys[i]) + 30)]
    if mah:
        c, _, st, _ = cv2.connectedComponentsWithStats(belo.astype(np.uint8))
        for s in st[1:c]:
            # блик глаза мал и круглый; просвет между шерстинками — узкий и длинный или большой
            if s[4] > 0.0009 * m.sum():
                R.setdefault('бумага', [float(s[4] / m.sum()), tuple(int(v) for v in (s[0], s[1], s[0] + s[2], s[1] + s[3]))])
        R['контур'] = kontur_(a, m)
        R['просвет'] = prosvet_(al)
        s = K.svetloe(n, a)
        R['бледное'] = krupnoe(s[1][..., 0] > 0.5, 60) if s else None
        if n in K.IST:
            R |= kray_(n, a)
            R['обрыв'] = obryv_(n, a)
    elif OB.nado(n):
        C, sr, _ = OB.srez(n, a)
        R['линия'] = [int(sr.sum()), tuple(int(v) for v in (*C[sr].min(0) - 9, *C[sr].max(0) + 9))] if sr.any() else None
    if not (n in OB.IV or n in K.IST or N.get(n, {}).get('ot')) and (mah or p not in OB.NE_VESHCH):
        R['откуда'] = [0, (0, 0, a.shape[1], a.shape[0])]
    c, _, st, _ = cv2.connectedComponentsWithStats((al > 60).astype(np.uint8), connectivity=8)
    L = sorted(st[1:c].tolist(), key=lambda s: -s[4])
    kr = [s for s in L[1:] if 12 < s[4] < 0.004 * L[0][4]]
    if kr:
        s = kr[0]
        R['крошки'] = [len(kr), (s[0], s[1], s[0] + s[2], s[1] + s[3])]
    if not mah and p not in EKRANY:
        C = max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(np.float32)
        if len(C) > 200:
            o = np.vstack([C[-40:], C, C[:40]])
            g = np.stack([cv2.GaussianBlur(o[:, i : i + 1], (1, 61), 0, sigmaY=9)[40:-40, 0] for i in (0, 1)], 1)
            d = np.convolve(np.linalg.norm(C - g, axis=1), np.ones(160) / 160, 'same')
            if d.max() > 2.1:
                x, y = C[int(d.argmax())]
                R['рваный'] = [float(d.max()), (int(x) - 60, int(y) - 60, int(x) + 60, int(y) + 60)]
    return R


def osn(n):
    """семья слоя: рисунок и его глаза принимаются вместе"""
    b = re.sub(r'_bz$', '', re.sub(r'^z[rv]_', '', n))
    return b if est(b) or est(b + '_bz') else n


def dvizhok(**q):
    """листы и отпечатки считает движок: на листе кот такой же, как в ролике"""
    r = subprocess.run(['node', LISTJS], input=json.dumps({'sloi': SL['t'], **q}), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])
    return json.loads(r.stdout)


def dop():
    return os.path.join(SL['t'] or D, 'dopusk.json')


def prinyat(f, krome):
    q = json.load(open(f, encoding='utf-8'))
    nachat(q['sloi'])
    otp, P, net = dvizhok(otp=list(q['otp'])), chit(dop()), []
    for n, o in q['otp'].items():
        if n in krome:
            net.append(f'{n}: не принят по твоему слову')
        elif otp[n] != o:
            net.append(f'{n}: изменился после листа, смотреть заново')
        elif b := [k for k in q['naydeno'].get(n, {}) if k not in DA.get(n, {})]:
            net.append(f'{n}: {", ".join(b)} — починить или записать причину в osmotr.json')
        else:
            P[n] = o
    with open(dop(), 'w', encoding='utf-8') as g:
        g.write('{\n' + ',\n'.join(f'{json.dumps(k)}: "{v}"' for k, v in sorted(P.items())) + '\n}\n')
    print(f'принято {len(q["otp"]) - len(net)} из {len(q["otp"])}', *net, sep='\n  ')
    return bool(net)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('chto', nargs='*')
    p.add_argument('--list')
    p.add_argument('--sloi')
    p.add_argument('--prinyat')
    p.add_argument('--krome', nargs='*', default=[], help='не принимать эти: на листе видно, что плохо')
    z = p.parse_args()
    if z.prinyat:
        sys.exit(prinyat(z.prinyat, z.krome))
    nachat(os.path.abspath(z.sloi) if z.sloi else None)
    vse = sorted({osn(n) for n in ([f[:-4] for f in os.listdir(SL['t']) if f.endswith('.png')] if SL['t'] else N)})
    L = [n for n in vse if not z.chto or n in z.chto or papka(n) in z.chto]
    if not L:
        raise SystemExit('нет такого слоя: ' + ', '.join(z.chto))
    otp, P = dvizhok(otp=L), chit(dop())
    ne = [n for n in L if P.get(n) != otp[n]]
    if z.list and not z.chto:
        L = ne
    with ProcessPoolExecutor(3, initializer=cv2.setNumThreads, initargs=(1,)) as e:
        R = {n: r for n, r in e.map(osmotr, [(n, SL['t']) for n in L]) if r}
    for n, r in R.items():
        print(f'  {n} ({papka(n)}): ' + ', '.join(f'{q} {v[0]:.2g} у {v[1][0]},{v[1][1]}' for q, v in r.items()))
    print(f'осмотрено {len(L)}, найдено программой у {len(R)}, не принято {len(ne)}')
    if z.list and L:
        q = dvizhok(kuda=os.path.abspath(z.list), L=[[n, [[*v[1], k] for k, v in R.get(n, {}).items()]] for n in L])
        f = re.sub(r'\.\w+$', '', z.list) + '.json'
        with open(f, 'w', encoding='utf-8') as g:
            json.dump({'sloi': SL['t'], **q, 'naydeno': R}, g, ensure_ascii=False, indent=0)
        print('листы:', *q['listy'], f'посмотреть все, потом: python3 library/nabor/osmotr.py --prinyat {f}', sep='\n  ')
    sys.exit(bool(R or ne))


if __name__ == '__main__':
    main()
