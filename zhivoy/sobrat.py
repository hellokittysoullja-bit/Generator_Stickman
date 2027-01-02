"""Весь ролик одной командой: python3 zhivoy/sobrat.py ПАПКА [--imya ролик.mp4] [--mb 95] [--polnoe] [--bez-proverki] [--chernovik]

1. render.js считает сцены, которые изменились, и по тем же кадрам осматривает их: сплющенное, зеркальное, мелкое, непросмотренный слой —
   такую сцену не считает вовсе; рядом идёт звук (zvuk.py);
2. proverka.py --sceny решает, что из найденного ошибка: надписи, срезы, край кадра, лучи. Слова у края или на рисунке mesta.js сам
   переставляет на ближайшее чистое место (mesta.json), и эти сцены считаются ещё раз. Осталась ошибка — ролик не склеивается;
3. склейка: куски уже сжаты для сдачи, второго сжатия нет;
4. proverka.py --kadry смотрит готовый файл.

Пока сцены пишутся: python3 zhivoy/sobrat.py ПАПКА --sledi — в фоне. Написанное считается сразу, замечания появляются через секунды, а к
последней сцене почти весь ролик уже готов. Обычная сборка дождётся его и остановит.
Сцены, помеченные черновиком (ch() из novyy.js), в ролик не идут: сначала решить каждую; посмотреть и с ними — --chernovik.
--mb N — сколько весит ролик (сам 95: GitHub не берёт файл больше 100). --polnoe — без оглядки на размер, crf 18: исходник для архива."""

import argparse
import collections
import fcntl
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
Z = os.path.join(R, 'zhivoy')
CV = ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
T0 = time.time()
# замечания проверки, которые лечит другое место надписи
MESTO = re.compile(r'(?:надпись|под надписью|буква в) «(.+?)»:? (?:рисунок|что-то проходит|у самого края|вплотную|касается)'
                   r'.*?\(сцена (\S+?)\)')


def skaz(s):
    print(f'{s}, {time.time() - T0:.0f} с', flush=True)


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)


def kadrov(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f],
                       capture_output=True, text=True, check=True).stdout
    return int(o.strip().rstrip(','))


def skleit(spisok, zvuk, kuda):
    """Склейка без пересжатия: куски одного размера и с одними настройками."""
    ff('-f', 'concat', '-safe', '0', '-i', spisok, '-i', zvuk, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
       '-movflags', '+faststart', kuda)


def polegche(ku, spisok, zvuk, kuda, mb):
    """Ролик вышел тяжелее mb: все куски ещё раз, одинаково чуть сильнее. Бывает редко: качество выбрано по длине ролика (render.js)."""
    L = [s.split("'")[1] for s in open(spisok, encoding='utf-8') if "'" in s]
    est = sum(os.path.getsize(f'{ku}/{f}') for f in L) / 1e6
    zv = os.path.getsize(kuda) / 1e6 - est
    crf = 26 + max(1, math.ceil(6 * math.log2(est / (mb - zv) * 1.03)))

    def kusok(f, t, crf):
        ff('-i', f'{ku}/{f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf, '-x264-params', 'trellis=1:rc-lookahead=20', *CV,
           '-threads', 1, f'{t}/{f}')

    while os.path.getsize(kuda) / 1e6 > mb:
        with tempfile.TemporaryDirectory(dir=ku) as t:
            with ThreadPoolExecutor(os.cpu_count()) as e:
                list(e.map(kusok, L, [t] * len(L), [crf] * len(L)))
            open(f'{t}/s.txt', 'w', encoding='utf-8').write('\n'.join(f"file '{f}'" for f in L))
            skleit(f'{t}/s.txt', zvuk, kuda)
        skaz(f'сжал до {os.path.getsize(kuda) / 1e6:.0f} МБ, crf {crf}')
        crf += 1


def mesta(d, vyvod, bylo):
    """Слова у края кадра, на рисунке или вплотную к нему: каждым — ближайшее чистое место, не больше двух попыток на надпись."""
    L = collections.defaultdict(list)
    for s, im in MESTO.findall(vyvod):
        if s not in L[im] and bylo[im, s] < 2:
            bylo[im, s] += 1
            L[im].append(s)
    L = {im: q for im, q in L.items() if q}
    if not L:
        return ''
    return subprocess.run(['node', Z + '/mesta.js', d, json.dumps(L, ensure_ascii=False)], capture_output=True, text=True).stdout.strip()


def razmer(d):
    """Кот и вещи новых сцен вырастают, пока есть место (razmer.js). Без "razmer" в rolik.json ничего не делает."""
    return subprocess.run(['node', Z + '/razmer.js', d], capture_output=True, text=True).stdout.strip()


def sledi(d, zamok):
    """Сцены ещё пишутся: изменился файл — считаются только новые и изменённые сцены. Останавливает обычная сборка (или час тишины)."""
    ku, bylo, tiho, dvigal = d + '/kuski', None, time.time(), collections.Counter()
    while not os.path.exists(ku + '/.stop') and time.time() - tiho < 3600:
        F = sorted(f for f in os.listdir(d) if f.endswith(('.js', '.json')) and f != 'razmery.json')
        est = [(f, os.stat(f'{d}/{f}').st_mtime) for f in F]
        if est == bylo or not any(f.startswith(('sceny_', 'rolik.js')) for f in F):
            time.sleep(0.5)
            continue
        bylo, tiho = est, time.time()
        fcntl.flock(zamok, fcntl.LOCK_EX)
        rz = razmer(d)
        if rz:
            skaz(rz)
        r = subprocess.run(['node', Z + '/render.js', d, '--bez-skleyki', '--sledi'], capture_output=True, text=True)
        if r.returncode == 3:  # пока считал, файл поменялся: сразу ещё раз, посчитанное не пропадёт
            bylo = None
        elif 'SyntaxError' in r.stderr or 'Error:' in r.stderr:
            skaz('сцены не читаются: ' + ' '.join(r.stderr.strip().split('\n')[:5])[:400])
        else:
            L = [s for s in r.stdout.split('\n') if s.startswith(('✗', 'СБОЙ', 'сцен '))]
            p = subprocess.run([sys.executable, Z + '/proverka.py', d, '--sceny', '--gotovye'], capture_output=True, text=True).stdout
            skaz('\n'.join(L + [s for s in p.split('\n') if '✗' in s and s[3:] not in r.stdout]))
            m = mesta(d, p, dvigal)
            if m:
                skaz(m)
        fcntl.flock(zamok, fcntl.LOCK_UN)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('papka')
    p.add_argument('--imya')
    p.add_argument('--mb', type=float, default=95)
    p.add_argument('--polnoe', action='store_true')
    p.add_argument('--sledi', action='store_true')
    p.add_argument('--bez-proverki', action='store_true')
    p.add_argument('--chernovik', action='store_true')
    z = p.parse_args()
    d = os.path.abspath(z.papka)
    ku = d + '/kuski'
    os.makedirs(ku, exist_ok=True)
    zamok, stop = open(ku + '/.zamok', 'w'), ku + '/.stop'
    if z.sledi:
        if os.path.exists(stop):
            os.remove(stop)
        return sledi(d, zamok)
    open(stop, 'w').close()
    fcntl.flock(zamok, fcntl.LOCK_EX)
    kuda = os.path.join(d, z.imya or json.load(open(d + '/rolik.json', encoding='utf-8'))['nazvanie'] + '.mp4')
    zv = subprocess.Popen([sys.executable, Z + '/zvuk.py', d])
    kak = (['--crf', '18'] if z.polnoe else ['--mb', str(z.mb)]) + ([] if z.chernovik else ['--bez-chernovikov'])
    dvigal = collections.Counter()
    rz = razmer(d)
    if rz:
        skaz(rz)
    while True:
        r = subprocess.run(['node', Z + '/render.js', d, '--bez-skleyki', *kak]).returncode
        if z.bez_proverki:
            break
        strazh = r  # страж остановил сцены: их правит человек, но остальные замечания и перестановка надписей — сразу, в тот же проход
        p = subprocess.run([sys.executable, Z + '/proverka.py', d, '--sceny'], stdout=subprocess.PIPE, text=True)
        print(p.stdout, end='', flush=True)
        r = strazh or p.returncode
        m = mesta(d, p.stdout, dvigal) if p.returncode else ''
        if m:
            print(m, flush=True)
        if strazh or 'подвинул' not in m:
            break
    if zv.wait() or r:
        raise SystemExit('✗ остановился: ' + ('исправить сцены выше или записать в rolik.json, почему так задумано' if r else 'звук'))
    skaz('сцены и звук готовы')
    vrem = kuda[:-4] + '.sborka.mp4'
    skleit(ku + '/spisok.txt', ku + '/zvuk.wav', vrem)
    if not z.polnoe and os.path.getsize(vrem) / 1e6 > z.mb:
        polegche(ku, ku + '/spisok.txt', ku + '/zvuk.wav', vrem, z.mb)
    nado = sum(q['b'] - q['a'] for q in json.load(open(ku + '/plan.json', encoding='utf-8')))
    n = kadrov(vrem)
    if n != nado:
        raise SystemExit(f'✗ кадров {n} из {nado}: {vrem}')
    os.replace(vrem, kuda)
    skaz(f'готово: {kuda}, {os.path.getsize(kuda) / 1e6:.0f} МБ, кадров {n}')
    sys.exit(0 if z.bez_proverki else subprocess.run([sys.executable, Z + '/proverka.py', d, kuda, '--kadry']).returncode)


if __name__ == '__main__':
    main()
