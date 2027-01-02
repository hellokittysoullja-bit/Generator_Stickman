"""Звук ролика: голос целиком и звуки владельца, без музыки. python3 zhivoy/zvuk.py ПАПКА [--do СЕК] [--spisok] → ПАПКА/kuski/zvuk.wav

rolik.json: "golos" — путь к голосу от папки ролика. Звуки собираются сами:
  у сцены   поле zv — звуки её событий: [[секунда пика, звук, зачем], …]; у сцен из L05 (gotovye.js) они приходят вместе с движением;
  у перехода  zv: [звук, дБ], а если его нет — подбирается по виду перехода и не такой, как соседние;
  zvuki.json  то, что не привязано к сцене: [[секунда пика, звук, громкость к речи в дБ, где обрезать (с) или null, зачем], …].
Громкость и обрезка, если не названы, — как в L05. Имена, пики и смысл звуков — assets/sfx/reels/library.json; карандаш — pencil_a и _b.
Правила владельца: один и тот же звук не стоит дважды подряд (лишний звук из L05 убирается сам, второй свист меняется на другой свист,
остальное — ошибка: у удара и звонка свой смысл, его выбирает автор); звуков событий в среднем
не больше двух на 10 с; на каждом переходе звук есть. --spisok — только показать, что и где звучит."""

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
# как эти звуки стоят в L05: громкость к речи и где обрезаны
DB = dict(oof=-7, radar=-8, swoosh_deep=-9, riser=-12, pencil_a=-13, pencil_b=-14, typing=-13, typing_iphone=-12, pay_success=-13)
OBR = dict(radar=0.78, pencil_a=1.2, pencil_b=1.2, typing=1.1, typing_iphone=1.1, keyboard_soft=0.5)
SVIST = ('swoosh', 'fast_whoosh', 'swoosh_deep')
# какой свист просит переход: первый — самый частый у него в L05
VID = dict(naezd=(1, 2, 0), stranica=(1, 0, 2), razrez=(2, 1, 0), list=(0, 2, 1), obryv=(1, 2, 0))
VID.update(klubok=(2, 0, 1), klyaksa=(2, 0, 1), lapa=(2, 0, 1))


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


def spisok(papka, do=None):
    """Все звуки ролика по порядку: [секунда пика, звук, дБ, обрезать, зачем]."""
    f = os.path.join(papka, 'zvuki.json')
    Z = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
    o = subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rend.js'), papka, 'zvuki'],
                       capture_output=True, text=True)
    if o.returncode:
        raise SystemExit('звук: сцены не читаются\n' + o.stderr[-600:])
    V = json.loads(o.stdout)
    Z += [[t, im, db, cut, f'{why} (сцена {s})'] for t, im, db, cut, why, s in V['sceny']]
    SAMI = []
    for t, vid, q in V['per']:
        z, why = (q or {}).get('zv'), f'переход {vid}: {(q or {}).get("why", "")}'
        if z:
            Z.append([t + (z[3] if len(z) > 3 else 0), z[0], z[1] if len(z) > 1 else -12, z[2] if len(z) > 2 else None, why])
        elif not any(abs(z[0] - t) < 0.3 for z in Z):
            SAMI.append((t, vid, why))
    for t, vid, why in SAMI:
        Z.sort(key=lambda z: z[0])
        i = sum(z[0] <= t for z in Z)
        sosedi = {z[1] for z in Z[max(0, i - 1) : i + 1]}
        im = next(SVIST[k] for k in VID.get(vid, (0, 1, 2)) if SVIST[k] not in sosedi)
        Z.append([t, im, -12, None, why])
    Z = [[t, im, DB.get(im, -10), cut or OBR.get(im), why] if db is None else [t, im, db, cut, why] for t, im, db, cut, why in Z]
    Z = sorted((z for z in Z if not do or z[0] <= do), key=lambda z: z[0])
    i = 1
    while i < len(Z):
        a, b = Z[i - 1], Z[i]
        if a[1] == b[1]:
            lishniy = next((z for z in (b, a) if z[4].startswith('L05: ')), None)
            if not lishniy and b[1] in SVIST:
                # свист значит одно — движение: любой из трёх подходит, лишь бы не такой, как соседние
                dalshe = Z[i + 1][1] if i + 1 < len(Z) else None
                drugoy = next(s for s in SVIST if s not in (a[1], dalshe))
                b[2], b[1] = DB.get(drugoy, -10) if b[2] == DB.get(b[1], -10) else b[2], drugoy
                i += 1
                continue
            if not lishniy:
                raise SystemExit(f'два одинаковых звука подряд: {a[1]} на {a[0]} ({a[4]}) и {b[0]} ({b[4]})')
            print(f'убрал второй {lishniy[1]} подряд на {lishniy[0]}: {lishniy[4]}')
            Z.remove(lishniy)
            i = 1
        else:
            i += 1
    return Z


def smes(papka, do=None):
    cfg = json.load(open(os.path.join(papka, 'rolik.json'), encoding='utf-8'))
    F, Z = zvuki(), spisok(papka, do or cfg.get('dlina'))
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
    for t, im, db, cut, _ in Z:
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
    n, per = len(Z), sum(z[4].startswith('переход ') for z in Z)
    ch = (n - per) / (len(M) / R) * 10
    print(f'голос {gl:.1f} дБ, звуков {n}: на событиях {n - per} ({ch:.1f} на 10 с), на переходах {per}; {i2} LUFS, пик {p2}')
    if round(ch, 1) > 2:
        print(f'! звуков событий {ch:.1f} на 10 с, а владелец просил не больше двух: оставить те, что на главном')


if __name__ == '__main__':
    if '--spisok' in sys.argv:
        for z in spisok(sys.argv[1]):
            print(f'{z[0]:7.2f}  {z[1]:13} {z[2]:>4} дБ  {z[4]}')
        sys.exit()
    smes(sys.argv[1], float(sys.argv[sys.argv.index('--do') + 1]) if '--do' in sys.argv else None)
