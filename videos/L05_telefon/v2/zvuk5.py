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
    (37.36, 'shock', -11, None, '«глупым»: под бумажкой мелькнуло полотенце'),
    (39.14, 'swoosh', -8, None, 'полотенце шлёпнулось на голову'),
    (41.12, 'oof', -6, None, 'кот рухнул'),
    (42.88, 'fast_glitch', -10, None, 'цвет ушёл с экрана'),
    (46.96, 'shock', -10, None, 'вместо телефона кирпич'),
    (51.66, 'fast_whoosh', -8, None, 'телефон вернулся в лапу'),
    (57.34, 'swoosh_deep', -8, None, 'упал самый большой телефон'),
    (58.46, 'pencil_a', -13, 0.9, 'галочки'),
    # 1:00–2:00
    (69.05, 'ding', -10, None, 'телефон загорелся сам'),
    (71.0, 'swoosh', -10, None, 'карточка со схемой легла'),
    (78.95, 'oof', -8, None, 'ступеньки посыпались'),
    (82.95, 'swoosh_deep', -10, None, 'ныряем в глаз'),
    (84.66, 'fast_whoosh', -9, None, 'лапа сама схватила телефон'),
    (86.66, 'keyboard_soft', -10, 0.35, 'нажал «сохранить»'),
    (95.9, 'riser', -13, None, 'секунды превратились в минуты'),
    (105.76, 'notify_2', -11, None, 'экран снова зажёгся'),
    (111.0, 'swoosh_deep', -10, None, 'туча «скука» надвинулась'),
    (116.35, 'fast_whoosh', -10, None, 'попал по мячу'),
    (122.28, 'oof', -7, None, 'кот упал'),
    (124.3, 'swoosh', -9, None, 'удар по туче'),
    (128.6, 'swoosh_deep', -10, None, 'ныряем в картинку'),
    (131.96, 'fast_whoosh', -9, None, 'рука забрала телефон'),
    (136.9, 'swoosh', -10, None, 'телефон повернулся'),
    (143.5, 'fast_glitch', -11, None, '«нет»: мысль оборвалась'),
    (144.95, 'oof', -8, None, '«забиваю»: телефоном по тучке'),
    # 2:25–3:40
    (151.52, 'swoosh', -9, None, 'рука забрала телефон'),
    (157.2, 'level_up', -10, None, 'файл сохранён'),
    (159.2, 'swoosh_deep', -10, None, 'карточка «пауза» упала'),
    (168.2, 'fast_whoosh', -9, None, 'доска легла мостом'),
    (174.36, 'swoosh', -10, None, 'мост убран'),
    (177.56, 'fast_whoosh', -11, None, 'камера отъехала: в зеркале он сам'),
    (184.84, 'swoosh_deep', -9, None, 'песочные часы встали перед телефоном'),
    (193.72, 'shock', -11, None, 'колпак накрыл кнопку'),
    (200.9, 'typing', -13, 1.1, 'взялся за отчёт'),
    (213.2, 'swoosh', -10, None, 'ныряем в экран'),
    (216.4, 'riser', -13, None, 'часы раскрутились'),
    (219.0, 'ding', -10, None, 'первое уведомление'),
    (219.9, 'notify_2', -10, None, 'второе уведомление'),
    (221.74, 'fast_glitch', -11, None, 'телефон исчез со стола'),
    # 3:47–5:03
    (235.52, 'fast_whoosh', -11, None, 'телефон убран в сумку'),
    (239.0, 'pencil_b', -14, 1.6, 'ответы отмечаются'),
    (245.86, 'oof', -8, None, 'телефон рядом — ответы перечёркнуты'),
    (247.6, 'swoosh', -10, None, 'полотенце легло на стол'),
    (253.7, 'fast_whoosh', -11, None, 'бегом через коридор'),
    (255.9, 'swoosh_deep', -10, None, 'дверцы шкафа закрылись'),
    (257.46, 'fast_whoosh', -9, None, 'шлагбаум упал'),
    (265.6, 'swoosh', -11, None, 'волна паузы закрыла экран'),
    (277.5, 'swoosh_deep', -11, None, 'вырос замок Гейдельберга'),
    (281.95, 'fast_glitch', -11, None, 'каждый третий закрыл'),
    (283.4, 'pencil_a', -14, 1.6, 'шесть недель'),
    (286.0, 'level_up', -11, None, 'на треть реже'),
    (300.35, 'swoosh_deep', -10, None, 'виден весь путь'),
    (302.76, 'level_up', -11, None, 'один шаг — и за работой'),
    # 5:03–6:21
    (305.12, 'oof', -9, None, 'третий день — хуже всего'),
    (307.34, 'swoosh_deep', -9, None, 'знак воткнулся в пол'),
    (313.44, 'shock', -11, None, 'колпак накрыл кнопку'),
    (315.52, 'fast_whoosh', -9, None, 'удар перчаткой'),
    (317.62, 'oof', -8, None, 'примагнитился к телефону'),
    (319.86, 'level_up', -11, None, 'схема работает'),
    (325.74, 'swoosh', -9, None, 'отлип'),
    (331.98, 'swoosh_deep', -10, None, 'шторка «после»'),
    (334.2, 'level_up', -11, None, 'карточка «4 часа»'),
    (337.4, 'notify_2', -11, None, 'телефон снова в лапе'),
    (340.32, 'level_up', -11, None, 'плюс три часа'),
    (344.16, 'pencil_a', -13, 0.4, 'первое дело сделано'),
    (347.85, 'swoosh', -11, None, 'взгляд в окно'),
    (351.86, 'shock', -12, None, 'праздник кончился'),
    (356.0, 'pencil_b', -14, 0.7, 'имя «Напарник»'),
    (358.3, 'fast_whoosh', -10, None, 'кот выпрыгнул из экрана'),
    (360.52, 'pay_success', -13, None, 'ценник «0 руб»'),
    (362.74, 'swoosh', -10, None, 'карточка выскочила'),
    (366.62, 'oof', -9, None, 'большое дело не сдвинуть'),
    (368.38, 'fast_whoosh', -11, None, 'толкнул самое маленькое'),
    (369.62, 'swoosh_deep', -7, None, 'упало самое большое'),
    (371.27, 'radar', -9, 0.78, 'шесть минут прошли'),
    (377.75, 'fast_whoosh', -11, None, 'мысли побежали'),
    (380.36, 'swoosh', -10, None, 'он уже здесь'),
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
