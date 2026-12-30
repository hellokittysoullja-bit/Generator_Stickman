"""Звук нового L05: прежний голос целиком и звуки владельца из assets/sfx, без музыки. python3 zvuk5.py КУДА [от до]"""

import glob
import os
import re
import subprocess
import sys

import numpy as np
from scipy.io import wavfile

R = 48000
D = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(D, '..', '..', '..', 'assets', 'sfx', '')
# файл, где в нём пик, с
F = dict(
    riser=('reels/riser_metallic.mp3', 1.65), swoosh=('reels/swoosh.mp3', 0.35), swoosh_deep=('reels/swoosh_deep_low.wav', 0.7), oof=('reels/oof.mp3', 0.1),
    typing=('reels/typing_mech.mp3', 0.1), keyboard_soft=('reels/keyboard_soft.mp3', 0.09), fast_glitch=('reels/fast_glitch.mp3', 0.48), fast_whoosh=('reels/fast_whoosh.mp3', 0.13),
    shock=('reels/shock.mp3', 0.2), level_up=('reels/level_up.mp3', 0.18), ding=('reels/ding_iphone.mp3', 0.09), notify_2=('reels/notify_2.mp3', 0.09), radar=('reels/radar_alarm.mp3', 0.28),
    typing_iphone=('reels/typing_iphone.mp3', 0.1), pay_success=('reels/pay_success.mp3', 0.3), pencil_a=('pencil_a.mp3', 0), pencil_b=('pencil_b.mp3', 0),
)
# когда пик, звук, громкость к речи в дБ, где обрезать файл (с), зачем
Z = [
    (0.17, 'fast_whoosh', -9, None, 'камера отлетает от глаз'),
    (3.2, 'radar', -8, 0.78, 'будильник звонит на «минут»'),
    (8.32, 'level_up', -9, None, 'проект сдан, кот подпрыгнул'),
    (10.12, 'oof', -7, None, 'дни посыпались'),
    (17.0, 'swoosh_deep', -9, None, 'день пролетел за окном'),
    (26.92, 'riser', -11, None, 'часы затягивает в телефон'),
    (31.3, 'ding', -9, None, 'первое уведомление'),
    (31.6, 'notify_2', -9, None, 'второе уведомление'),
    (34.72, 'fast_whoosh', -8, None, 'шлагбаум упал'),
    (39.14, 'swoosh', -8, None, 'полотенце шлёпнулось на голову'),
    (41.12, 'oof', -6, None, 'кот рухнул'),
    (42.88, 'fast_glitch', -10, None, 'цвет ушёл с экрана'),
    (46.96, 'shock', -10, None, 'вместо телефона кирпич'),
    (51.66, 'fast_whoosh', -8, None, 'телефон вернулся в лапу'),
    (57.34, 'swoosh_deep', -8, None, 'упал самый большой телефон'),
    (58.46, 'pencil_a', -13, 0.9, 'галочки'),
]


def chit(p, af='anull'):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()


def rms(x):
    return 20 * np.log10(np.sqrt((x**2).mean()) + 1e-9)


def izm(p, af='anull'):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', af + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    o = o[o.rindex('Integrated') :]
    return float(re.search(r'I:\s+(-?[\d.]+)', o)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', o)[1])


def smes(kuda, do=None):
    g = chit(os.path.join(D, '..', 'audio_fixed.flac'))
    if do:
        g = g[: int(do * R)]
    a = np.abs(g).max(1)
    gl = rms(g[a > 10 ** (-38 / 20)])
    M = g.copy()
    proshl = None
    for t, im, db, cut, _ in sorted(Z):
        assert im != proshl, ('два одинаковых звука подряд', t, im)
        proshl = im
        if do and t > do:
            continue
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
        j = max(0, -i)
        i = max(0, i)
        x = x[j : j + len(M) - i]
        M[i : i + len(x)] += x
    wavfile.write(kuda + '.tmp.wav', R, M)
    up = -13.9 - izm(kuda + '.tmp.wav')[0]
    for _ in range(4):
        af = f'volume={up:.2f}dB,alimiter=limit=0.80:attack=3:release=60:level=disabled'
        i2, p2 = izm(kuda + '.tmp.wav', af)
        if abs(i2 + 13.9) < 0.15:
            break
        up += -13.9 - i2
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', kuda + '.tmp.wav', '-af', af, '-ar', str(R), kuda], check=True)
    os.remove(kuda + '.tmp.wav')
    n = len([z for z in Z if not do or z[0] <= do])
    print(f'голос {gl:.1f} дБ, звуков {n} ({n / (len(M) / R) * 10:.1f} на 10 с), {i2} LUFS, пик {p2}')


if __name__ == '__main__':
    smes(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
