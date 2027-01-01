"""Звук ролика: голос целиком и звуки владельца, без музыки. python3 zhivoy/zvuk.py ПАПКА [--do СЕК] → ПАПКА/kuski/zvuk.wav

rolik.json: "golos" — путь к голосу от папки ролика.
zvuki.json: [[секунда пика, звук, громкость к речи в дБ, где обрезать (с) или null, зачем], …]
Имена звуков, где у них пик и что они значат — assets/sfx/reels/library.json; pencil_a, pencil_b — карандаш.
Правила владельца: один и тот же звук не стоит дважды подряд; звук — на событии, а не на склейке ради склейки."""

import glob
import json
import os
import re
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

R = 48000
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sfx', '')
LUFS, PIK = -13.9, 0.80
KAR = dict(pencil_a='pencil_a.mp3', pencil_b='pencil_b.mp3')


def zvuki():
    L = json.load(open(B + 'reels/library.json', encoding='utf-8'))
    F = {k: ('reels/' + v['file'], v['peak_sec']) for k, v in L.items() if isinstance(v, dict) and 'file' in v}
    F.update({k: (v, 0) for k, v in KAR.items()})
    return F


def chit(p, af='anull'):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()


def izm(p, af='anull'):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', af + ',ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    o = o[o.rindex('Integrated') :]
    return float(re.search(r'I:\s+(-?[\d.]+)', o)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', o)[1])


def smes(papka, do=None):
    cfg = json.load(open(os.path.join(papka, 'rolik.json'), encoding='utf-8'))
    Z = sorted(json.load(open(os.path.join(papka, 'zvuki.json'), encoding='utf-8')), key=lambda z: z[0])
    F = zvuki()
    # у каждого перехода свой звук: он записан рядом с переходом в сценах (zv), сюда приходит сам
    o = subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rend.js'), papka, 'per'],
                       capture_output=True, text=True)
    for t, vid, q in json.loads(o.stdout) if o.returncode == 0 else []:
        if q and q.get('zv'):
            z = q['zv']
            Z.append([t + (z[3] if len(z) > 3 else 0), z[0], z[1], z[2] if len(z) > 2 else None,
                      'переход ' + vid + ': ' + q.get('why', '')])
        elif not any(abs(z[0] - t) < 0.3 for z in Z):
            raise SystemExit(f'переход {vid} на {t} без звука')
    Z.sort(key=lambda z: z[0])
    g = chit(os.path.join(papka, cfg['golos']))
    dl = do or cfg.get('dlina')
    if dl:  # звук ровно такой же длины, как картинка: лишний голос срезается, нехватка — тишина
        n, k = round(dl * R), int(0.03 * R)
        if len(g) > n:
            g = g[:n].copy()
            g[-k:] *= np.linspace(1, 0, k)[:, None]
        else:
            g = np.concatenate([g, np.zeros((n - len(g), 2), np.float32)])
    a = np.abs(g).max(1)
    v = g[a > 10 ** (-38 / 20)]
    gl = 20 * np.log10(np.sqrt((v**2).mean()) + 1e-9)
    M = g.copy()
    for (t, im, *_), (t2, im2, *_) in zip(Z, Z[1:]):
        if im == im2:
            raise SystemExit(f'два одинаковых звука подряд: {im} на {t} и {t2}')
    for t, im, db, cut, _ in Z:
        if dl and t > dl:
            continue
        if im not in F:
            raise SystemExit(f'нет звука {im}; есть: {" ".join(sorted(F))}')
        f, pk = F[im]
        x = chit(sorted(glob.glob(B + f))[0])
        if cut:
            x = x[: int(cut * R)]
            k = int(0.06 * R)
            x[-k:] *= np.linspace(1, 0, k)[:, None]
        w = int(0.05 * R)
        e = np.sqrt(np.convolve((x**2).mean(1), np.ones(w) / w, 'same'))
        x *= 10 ** ((gl + 3 + db) / 20) / (e.max() + 1e-9)
        i = int((t - pk) * R)
        j, i = max(0, -i), max(0, i)
        x = x[j : j + len(M) - i]
        M[i : i + len(x)] += x
    os.makedirs(os.path.join(papka, 'kuski'), exist_ok=True)
    kuda = os.path.join(papka, 'kuski', 'zvuk.wav')
    wavfile.write(kuda + '.tmp.wav', R, M)
    up = LUFS - izm(kuda + '.tmp.wav')[0]
    for _ in range(4):
        af = f'volume={up:.2f}dB,alimiter=limit={PIK}:attack=3:release=60:level=disabled'
        i2, p2 = izm(kuda + '.tmp.wav', af)
        if abs(i2 - LUFS) < 0.15:
            break
        up += LUFS - i2
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', kuda + '.tmp.wav', '-af', af, '-ar', str(R), kuda], check=True)
    os.remove(kuda + '.tmp.wav')
    n = len([z for z in Z if not dl or z[0] <= dl])
    print(f'голос {gl:.1f} дБ, звуков {n} ({n / (len(M) / R) * 10:.1f} на 10 с), {i2} LUFS, пик {p2}')


if __name__ == '__main__':
    smes(sys.argv[1], float(sys.argv[sys.argv.index('--do') + 1]) if '--do' in sys.argv else None)
