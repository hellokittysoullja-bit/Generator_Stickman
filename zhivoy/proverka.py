"""Проверка ролика одной командой: python3 zhivoy/proverka.py ПАПКА [ВИДЕО] → отчёт словами и листы кадров ПАПКА/kuski/list_N.jpg

Надписи — по самим сценам (край кадра, рисунок под буквами, мелкий кегль, сколько стоят на экране). Видео — по кадрам: пустые, чёрные,
застывшие, вспышка в один кадр, число кадров. Звук — громкость и пик. И главное правило владельца: в ролике вместе старые приёмы
(надписи, статьи, графики, обращение кота, карточки, переходы) и живые сцены; пропал целый вид приёмов — ошибка.
✗ — исправить, ! — посмотреть глазами. Код выхода 1, если есть ✗."""

import collections
import concurrent.futures as cf
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np

REND = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rend.js')
FPS, SH, VY = 30, 192, 108
VIDY = {
    'надписи': {'zag', 'pometka', 'plashka'},
    'исследования (статья, цитата)': {'titul', 'statya', 'stranica', 'marker', 'stroki', 'poloska'},
    'графики и схемы': {'pirog', 'stolb', 'grafik', 'termo', 'shkala', 'lyudki', 'chelovek'},
    'карточки и листы': {'kartochka', 'klet'},
    'кот говорит со зрителем': {'vedushchiy'},
}
err, vni = [], []


def mmss(t):
    return f'{int(t // 60)}:{t % 60:04.1f}'


def node(*a, **env):
    r = subprocess.run(['node', REND, *map(str, a)], capture_output=True, text=True, env={**os.environ, **env})
    if r.returncode:
        raise SystemExit('СБОЙ ' + ' '.join(map(str, a)) + '\n' + r.stderr[-900:])
    return r.stdout


def nadpisi(papka, dlina, n=4):
    with cf.ThreadPoolExecutor(n) as e:
        L = [json.loads(o) for o in e.map(lambda i: node(papka, 'nadpisi', i, n, UCHET='1', DO=str(dlina)), range(n))]
    N, K, S = (sorted((q for x in L for q in x[v]), key=lambda q: q['t']) for v in ('nadpisi', 'koty', 'srezy'))
    return N, sorted(q for x in L for q in x['priemy']), K, S


def kot_v_kadre(K, mozhno):
    """Край кадра не режет кота: хвост, пламя и уши видны целиком. Снизу можно — это крупный план. Кот, который входит, уходит
    или мелькает, пока летит камера, не считается: режет — это полсекунды и дольше. mozhno — {сцена: почему так надо},
    поле kray в rolik.json."""
    D = collections.defaultdict(list)
    for q in K:
        x = {'слева': q['lev'], 'справа': q['prav'], 'сверху': q['verh'], 'пламя': q.get('og', -1)}
        gde = max(x, key=x.get)
        if x[gde] > 10 and q['rost'] > 170 and 0 < q['dolya'] < 0.5 and q['im'] not in mozhno:
            D[q['im'], q['n']].append((q['t'], x[gde], gde))
    for (im, n), L in sorted(D.items(), key=lambda q: q[1][0]):
        R = [[L[0]]]
        for q in L[1:]:
            R[-1].append(q) if q[0] - R[-1][-1][0] < 0.6 else R.append([q])
        for r in (r for r in R if len(r) > 1):
            _, px, gde = max(r, key=lambda q: q[1])
            vni.append(f'{mmss(r[0][0])}–{mmss(r[-1][0])} край кадра режет кота {n} {gde}: {px} px (сцена {im})')


def rovnye_srezy(S, mozhno):
    """Рисунок обрезан своей картинкой, и этот прямой край виден в кадре: лапа без продолжения, стол без низа, полоса под фоном.
    Экраны, значки и мультики внутри рамки не смотрим. Ровная сторона самого предмета (дверь, рама) — osmotr.json, «кадр»;
    одна сцена — поле srez в rolik.json: {сцена: почему так надо}."""
    nab = os.path.join(os.path.dirname(REND), '..', 'library', 'nabor')
    N, tak = (json.load(open(f'{nab}/{f}.json', encoding='utf-8')) for f in ('nabor', 'osmotr'))
    D = collections.defaultdict(list)
    for q in S:
        vnutri = N.get(q['n'], {}).get('p') in ('telefon', 'noutbuk', 'logo') or q['n'].startswith('sg_mu_')
        if q['px'] >= 60 and not vnutri and 'кадр' not in tak.get(q['n'], {}) and q['im'] not in mozhno:
            D[q['im'], q['n'], q['s']].append(q)
    for (im, n, s), L in D.items():
        m = max(L, key=lambda q: q['px'])
        if len(L) > 1 or m['px'] > 200:
            gde = {'v': 'сверху', 'n': 'снизу', 'l': 'слева', 'p': 'справа'}[s]
            vni.append(f'{mmss(m["t"])} у слоя {n} виден ровный срез {gde}: {m["px"]} px, от {m["r"][0]} до {m["r"][1]} (сцена {im})')


def proverka_nadpisey(N):
    D = collections.OrderedDict()
    for q in N:
        D.setdefault((q['im'], q['s']), []).append(q)
    for (im, s), L in D.items():
        t, kr = L[0]['t'], sorted(q['kray'] for q in L)
        # камера может увести надпись из кадра в конце; если она не помещается и в лучший момент — это ошибка
        if kr[-1] < 20:
            err.append(f'{mmss(t)} надпись «{s}» у самого края: запас {kr[-1]} px (сцена {im})')
        elif kr[len(kr) // 2] < 30:
            vni.append(f'{mmss(t)} надпись «{s}» близко к краю: {kr[len(kr) // 2]} px (сцена {im})')
        T = [q['tush'] for q in L]
        # от 3 % — надпись уже задевает предмет краем: так «one sec» стояла на рамке телефона (01.01)
        if max(T) > 0.03 and min(T) < 0.6:
            vni.append(f'{mmss(L[int(np.argmax(T))]["t"])} под надписью «{s}» рисунок: {max(T):.0%} (сцена {im})')
        if max(q['z'] for q in L) < 40:
            vni.append(f'{mmss(t)} мелкая надпись «{s}»: {max(q["z"] for q in L)} px (сцена {im})')
    return D


def chitaetsya(papka, D, n=4):
    """Надпись дописана — и сразу ушла: такую не прочтут. Кто дописан меньше секунды, тех смотрим каждые 0,1 с."""
    P = [(im, s, L[0]['t'], L[-1]['t']) for (im, s), L in D.items() if sum(q['g'] for q in L) < 2]
    V = sorted({round(a - 0.5 + i * 0.1, 1) for _, _, a, b in P for i in range(int((b - a) * 10) + 11)})
    if not V:
        return
    with cf.ThreadPoolExecutor(n) as e:
        kus = [V[len(V) * i // n : len(V) * (i + 1) // n] for i in range(n)]
        L = [json.loads(o) for o in e.map(lambda v: node(papka, 'nadpisi', VREM=','.join(map(str, v))), filter(None, kus))]
    vid = collections.defaultdict(list)
    for q in (q for x in L for q in x['nadpisi']):
        if q['g'] and q['kray'] > -0.2 * q['z']:
            vid[q['s']].append(q['t'])
    for im, s, a, b in P:
        nach = pred = None  # надпись может остаться и в следующей сцене; переход (до 0,6 с) её не прерывает
        for t in sorted(vid[s]):
            if a - 0.5 <= t <= b + 1 and (pred is None or t - pred <= 0.6):
                nach, pred = nach or t, t
        d = pred - nach + 0.1 if nach else 0
        if d < 0.35:
            vni.append(f'{mmss(a)} надпись «{s}» дописана и стоит только {d:.1f} с (сцена {im})')


def kadry(video, i, k, kuda, kol=9):
    """Кусок i видео длиной k секунд за один проход: мелкие серые кадры для счёта и лист «кадр в секунду» для глаз."""
    podp = f"drawtext=text='%{{pts\\:hms\\:{i * k}}}':x=4:y=h-20:fontsize=15:fontcolor=red:box=1:boxcolor=white@0.7"
    f = (
        f'[0:v]split[a][b];[a]scale={SH}:{VY}:flags=area,format=gray[m];'
        f'[b]fps=1,scale=264:-2,{podp},tile={kol}x{-(-int(k) // kol)}:padding=2[l]'
    )
    r = subprocess.run(
        [
            'ffmpeg',
            '-y',
            '-v',
            'error',
            '-ss',
            str(i * k),
            '-t',
            str(k),
            '-i',
            video,
            '-filter_complex',
            f,
            '-map',
            '[m]',
            '-f',
            'rawvideo',
            '-pix_fmt',
            'gray',
            'pipe:1',
            '-map',
            '[l]',
            '-frames:v',
            '1',
            '-q:v',
            '3',
            f'{kuda}/list_{i}.jpg',
        ],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, VY, SH).astype(np.int16)


def proverka_kadrov(video, dlina, rezy, kuda, n=4):
    for f in glob.glob(kuda + '/list_*.jpg'):
        os.remove(f)
    kusok = int(np.ceil(dlina / n))
    with cf.ThreadPoolExecutor(n) as e:
        K = np.concatenate(list(e.map(lambda i: kadry(video, i, kusok, kuda), range(n))))
    d1 = np.abs(np.diff(K, axis=0)).mean((1, 2))
    # вспышка — кадр не похож на соседей целиком; дрожь от удара сдвигает картинку на пиксели и на крупных клетках не видна
    B = K[:, : VY // 12 * 12].reshape(len(K), VY // 12, 12, SH // 12, 12).mean((2, 4))
    b1, b2 = np.abs(np.diff(B, axis=0)).mean((1, 2)), np.abs(B[2:] - B[:-2]).mean((1, 2))
    ris = (K < 244).mean((1, 2))
    sr = K.mean((1, 2))

    def podryad(m, k, chto, kuda):
        i = 0
        while i < len(m):
            if m[i]:
                j = i
                while j < len(m) and m[j]:
                    j += 1
                if j - i >= k:
                    kuda.append(f'{mmss(i / FPS)} {chto}: {(j - i) / FPS:.1f} с')
                i = j
            i += 1

    podryad((ris < 0.012)[: int((dlina - 1.2) * FPS)], 8, 'пустой кадр', err)
    podryad(sr < 10, 5, 'чёрный кадр', err)
    podryad((d1 < 0.02)[: int((dlina - 1.0) * FPS)], 18, 'картинка застыла', err)
    for i in np.where((b1[:-1] > 5) & (b1[1:] > 5) & (b2 < 0.3 * np.minimum(b1[:-1], b1[1:])))[0]:
        sila = min(b1[i], b1[i + 1])
        # слабое — экран телефона мигнул или свет дрогнул: смотреть глазами; сильное — кадр выпал или пустой
        (err if sila > 12 else vni).append(f'{mmss((i + 1) / FPS)} {"вспышка" if sila > 12 else "мигание"} в один кадр, сила {sila:.0f}')
    # картинка сменилась за один кадр там, где нет ни склейки, ни перехода: поза подменилась без прыжка
    S = [(b1[i], i) for i in range(1, len(b1) - 1) if b1[i] > 9 and max(b1[i - 1], b1[i + 1]) < 0.3 * b1[i]]
    for _, i in sorted(S, reverse=True)[:8]:
        if min(abs((i + 1) / FPS - r) for r in rezy) > 0.6:
            vni.append(f'{mmss((i + 1) / FPS)} картинка сменилась за один кадр внутри сцены')
    return len(K)


def zvuk(video):
    o = subprocess.run(
        ['ffmpeg', '-hide_banner', '-nostats', '-i', video, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
        capture_output=True,
        text=True,
    ).stderr
    o = o[o.rindex('Integrated') :]
    return float(re.search(r'I:\s+(-?[\d.]+)', o)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', o)[1])


def main():
    papka = sys.argv[1].rstrip('/')
    cfg = json.load(open(papka + '/rolik.json', encoding='utf-8')) if os.path.exists(papka + '/rolik.json') else {}
    video = sys.argv[2] if len(sys.argv) > 2 else f'{papka}/{cfg.get("nazvanie", "rolik")}.mp4'
    PL = [(float(a), b) for a, b in (x.split(' ') for x in node(papka, 'list').strip().split('\n'))]
    PER = json.loads(node(papka, 'per'))
    dlina = cfg.get('dlina') or PL[-1][0] + 5
    N, PR, KT, SR = nadpisi(papka, dlina)
    kot_v_kadre(KT, cfg.get('kray', {}))
    rovnye_srezy(SR, cfg.get('srez', {}))
    D = proverka_nadpisey(N)
    chitaetsya(papka, D)
    est = collections.OrderedDict((v, [t for t, p in PR if S & set(p)]) for v, S in VIDY.items())
    print(f'Сцен {len(PL)}, в среднем {dlina / len(PL):.1f} с. Надписей {len(D)}, переходов {len(PER)} на {len(PL) - 1} стыков.')
    for v, T in est.items():
        kus = 1 + sum(b - a > 1.1 for a, b in zip(T, T[1:])) if T else 0
        print(f'  {v}: {kus} раз' + (f', первый на {mmss(T[0])}, последний на {mmss(T[-1])}' if T else ''))
        if not T and dlina > 120:
            err.append(f'в ролике совсем нет: {v}. Старые приёмы и живые сцены должны быть вместе')
    if dlina > 120:
        if len(PER) < 0.35 * (len(PL) - 1):
            err.append(f'переходов мало: {len(PER)} на {len(PL) - 1} стыков, нужно хотя бы треть')
        for m in range(int(dlina // 60)):
            k = {v for v, T in est.items() if any(m * 60 <= t < m * 60 + 60 for t in T)}
            if len(k) < 2:
                vni.append(f'минута {m}:00–{m + 1}:00 почти без старых приёмов: только {", ".join(k) or "ничего"}')
        V = est['кот говорит со зрителем']
        G = [a for a, b in zip(V, [-9] + V) if a - b > 5]
        if G and G[0] < 10:
            vni.append('кот выходит к зрителю раньше десятой секунды')
        for a, b in zip([0] + G, G + [dlina]):
            if b - a > 185:
                vni.append(f'с {mmss(a)} до {mmss(b)} кот не обращается к зрителю: {b - a:.0f} с (обычно 90–180)')
    if os.path.exists(video):
        n = proverka_kadrov(video, dlina, [t for t, _ in PL] + [p[0] for p in PER], papka + '/kuski')
        nado = round(dlina * FPS)
        (print if abs(n - nado) <= 2 else err.append)(f'кадров {n} из {nado}')
        if subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index', '-of', 'csv=p=0', video],
            capture_output=True,
            text=True,
        ).stdout.strip():
            i, p = zvuk(video)
            print(f'громкость {i} LUFS, пик {p} дБ')
            if not (-15 <= i <= -13 and p <= -1):
                err.append(f'громкость {i} LUFS и пик {p} дБ: нужно около −14 и не выше −1')
        print(f'листы кадров для глаз: {papka}/kuski/list_0…3.jpg')
    else:
        print('видео ещё нет — проверены только сцены')
    for q in vni:
        print(' !', q)
    for q in err:
        print(' ✗', q)
    print('Ошибок нет.' if not err else f'Ошибок: {len(err)}.')
    return 1 if err else 0


if __name__ == '__main__':
    sys.exit(main())
