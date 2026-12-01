#!/usr/bin/env python3
"""SAVAGE 1: дорожка голоса из отдельно озвученных реплик (lines/NN/voice, reel_voice.py + nf_words.py).

Начальник — голос Daniel (третьего мужского в reel_voice.py нет), опущенный на 3 полутона без смены темпа (rubberband) и
суженный по полосе, как голос из динамика ноутбука, — чтобы не путался с Мявсиком. Реплики ставятся по START (первое
слово) и GAPS (тишина от конца последнего слова до начала следующего). Выход: voice/voice.wav (48 кГц, стерео),
voice/words_fixed.json ([{word, start, end, line, speaker}]).

    python videos/savage_01/build_voice.py
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000
START = 5.6                       # первая реплика — после города
GAPS = [1.5, 0.45, 2.3, 0.45, 0.5, 0.5, 0.45]   # 1→2: надпись «Долги…»; 3→4: ноутбук закрыт, надпись, телефон вибрирует
TAIL = 5.6                        # финал после последнего слова


def load(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if af:
        cmd += ["-af", af]
    raw = subprocess.check_output(cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def main():
    lines = sorted(x for x in os.listdir(os.path.join(HERE, "lines")) if x.isdigit())
    t, out, words = START, [], []
    total = None
    pieces = []
    for k, name in enumerate(lines):
        d = os.path.join(HERE, "lines", name)
        spk = json.load(open(os.path.join(d, "reel.json")))["speaker"]
        ws = json.load(open(os.path.join(d, "voice", "words_fixed.json")))
        af = None
        if spk == "b":
            af = ("rubberband=pitch=0.84:formant=preserved,highpass=f=280,lowpass=f=5200,"
                  "loudnorm=I=-16:TP=-1.5:LRA=11")
        a = load(os.path.join(d, "voice", "voice.wav"), af)
        off = t - ws[0]["start"]
        pieces.append((off, a))
        for w in ws:
            words.append(dict(word=w["word"], start=round(w["start"] + off, 3), end=round(w["end"] + off, 3), line=k + 1, speaker=spk))
        end = ws[-1]["end"] + off
        print(f"реплика {k + 1} ({spk}): {t:6.2f}–{end:6.2f}  {' '.join(w['word'] for w in ws)[:60]}")
        if k < len(GAPS):
            t = end + GAPS[k]
        total = end + TAIL
    n = int(total * SR)
    mix = np.zeros((n, 2), np.float32)
    for off, a in pieces:
        s0 = int(round(off * SR))
        a = a[max(0, -s0):]
        s0 = max(0, s0)
        mix[s0:s0 + len(a)] += a[:n - s0]
    sf.write(os.path.join(HERE, "voice", "voice.wav"), mix, SR, subtype="PCM_16")
    json.dump(words, open(os.path.join(HERE, "voice", "words_fixed.json"), "w"), ensure_ascii=False, indent=0)
    print(f"длина {total:.2f} с, слов {len(words)}")


if __name__ == "__main__":
    main()
