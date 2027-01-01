"""Весь ролик одной командой: python3 zhivoy/sobrat.py ПАПКА [--imya ролик.mp4] [--mb 95] [--bez-proverki]

1. страж (strazh.js) осматривает каждую сцену и переход: сплющенное, отражённое, слишком мелкое, непросмотренный слой, лапа с обрубком;
   за ним proverka.py --sceny: надписи, срезы, край кадра, лучи. Нашли — сборка встаёт до рендера;
2. считает сцены, которые изменились (render.js), и рядом — звук (zvuk.py); страж стоит и здесь, на каждом кадре;
3. склеивает: куски уже сжаты в качестве сдачи, поэтому это секунды и без второго сжатия;
4. проверяет готовый файл (proverka.py --kadry).
--mb N — ещё и копия не больше N МБ, ИМЯ_malyy.mp4: в GitHub не проходит файл больше 100 МБ."""

import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
Z = os.path.join(R, 'zhivoy')
CV = ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']


def ff(*a):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)


def kadrov(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f],
                       capture_output=True, text=True, check=True).stdout
    return int(o.strip().rstrip(','))


def strazh(d, k=3):
    """Осмотр всех сцен до рендера, в k процессов (больше трёх — не хватит памяти на большом ролике)."""
    sr = {**os.environ, 'DO': str(json.load(open(d + '/rolik.json', encoding='utf-8'))['dlina'])}
    P = [subprocess.Popen(['node', Z + '/rend.js', d, 'proba', str(i), str(k)], env=sr) for i in range(k)]
    if any([p.wait() for p in P]):
        raise SystemExit('✗ остановился до рендера: страж не пропустил то, что выше. Чинить сцену или слой, не стража')


def skleit(spisok, zvuk, kuda):
    """Склейка без пересжатия: куски одного размера и с одними настройками."""
    ff('-f', 'concat', '-safe', '0', '-i', spisok, '-i', zvuk, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
       '-movflags', '+faststart', kuda)


def szhat(L, otkuda, kuda, crf):
    """Куски в другом качестве, по одному на ядро."""
    k = ['-c:v', 'libx264', '-preset', 'medium', '-crf', crf, *CV, '-threads', 1]
    with ThreadPoolExecutor(os.cpu_count()) as e:
        list(e.map(lambda f: ff('-i', f'{otkuda}/{f}', *k, f'{kuda}/{f}'), L))


def malaya(ku, spisok, zvuk, kuda, mb):
    """Копия не больше mb МБ: одно качество на все куски, подбирается по размеру."""
    L = [s.split("'")[1] for s in open(spisok, encoding='utf-8') if "'" in s]
    est = sum(os.path.getsize(f'{ku}/{f}') for f in L) / 1e6
    zv = os.path.getsize(kuda.replace('_malyy', '')) / 1e6 - est
    crf = 18 + max(0, math.ceil(6 * math.log2(est / (mb - zv) * 1.03)))
    while True:
        with tempfile.TemporaryDirectory(dir=ku) as t:
            szhat(L, ku, t, crf)
            open(f'{t}/s.txt', 'w', encoding='utf-8').write('\n'.join(f"file '{f}'" for f in L))
            skleit(f'{t}/s.txt', zvuk, kuda)
        r = os.path.getsize(kuda) / 1e6
        print(f'копия: {r:.0f} МБ, crf {crf} — {kuda}', flush=True)
        if r <= mb:
            return
        crf += 1


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('papka')
    p.add_argument('--imya')
    p.add_argument('--mb', type=float, default=0)
    p.add_argument('--bez-proverki', action='store_true')
    z = p.parse_args()
    d = os.path.abspath(z.papka)
    ku, t0 = d + '/kuski', time.time()
    kuda = os.path.join(d, z.imya or json.load(open(d + '/rolik.json', encoding='utf-8'))['nazvanie'] + '.mp4')
    os.makedirs(ku, exist_ok=True)
    strazh(d)
    print(f'страж: замечаний нет, {time.time() - t0:.0f} с', flush=True)
    if not z.bez_proverki:
        if subprocess.run([sys.executable, Z + '/proverka.py', d, '--sceny']).returncode:
            raise SystemExit('✗ остановился до рендера: исправить сцены выше или записать в rolik.json, почему так задумано')
        print(f'сцены проверены, {time.time() - t0:.0f} с', flush=True)
    zv = subprocess.Popen([sys.executable, Z + '/zvuk.py', d])
    r = subprocess.run(['node', Z + '/render.js', d, '--bez-skleyki']).returncode
    if zv.wait() or r:
        raise SystemExit('✗ остановился: ' + ('сцены' if r else 'звук'))
    t1 = time.time()
    vrem = kuda[:-4] + '.sborka.mp4'
    skleit(ku + '/spisok.txt', ku + '/zvuk.wav', vrem)
    nado = sum(q['b'] - q['a'] for q in json.load(open(ku + '/plan.json', encoding='utf-8')))
    n = kadrov(vrem)
    if n != nado:
        raise SystemExit(f'✗ кадров {n} из {nado}: {vrem}')
    os.replace(vrem, kuda)
    mb = os.path.getsize(kuda) / 1e6
    print(f'готово: {kuda}, {mb:.0f} МБ, кадров {n}; сцены и звук {t1 - t0:.0f} с, склейка {time.time() - t1:.0f} с', flush=True)
    kod = 0 if z.bez_proverki else subprocess.run([sys.executable, Z + '/proverka.py', d, kuda, '--kadry']).returncode
    if z.mb:
        malaya(ku, ku + '/spisok.txt', ku + '/zvuk.wav', kuda[:-4] + '_malyy.mp4', z.mb)
    sys.exit(kod)


if __name__ == '__main__':
    main()
