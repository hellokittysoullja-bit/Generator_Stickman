#!/usr/bin/env python3
"""141 «Никита. Часть 1»: дорожка голоса из отдельно озвученных реплик (lines/NN: reel_voice.py + nf_words.py).

Три голоса (brief.md): рассказчица n — female (Alisa), Никита k — male2 (Evgeniy), начальник b — голос канала (Daniel),
суженный по полосе, как из динамика телефона. Внутри реплики тишина длиннее 0,35 с режется до 0,3 с (nf_words.onsets,
кроссфейд 15 мс). Между репликами — GAPS: в диалоге 0,3–0,4 с, на смене сцены ≤ 0,6 с.
Выход: voice/voice.wav (48 кГц, стерео), voice/words_fixed.json ([{word, start, end, line, speaker}]).

    python videos/141_nikita_ep1/build_voice.py
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "night_format"))
import nf_words  # noqa: E402

SR = 48000
START = 0.0                       # голос с первого кадра (первое слово звучит с 0,09 с файла)
#        1→2   2→3   3→4   4→5   5→6   6→7   7→8   8→9   9→10
GAPS = [0.32, 0.45, 0.5, 0.55, 0.4, 0.35, 0.35, 0.4, 0.45]   # 2→3, 3→4, 4→5, 9→10 — смена сцены
TAIL = 2.6                        # «ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» → «ЧАСТЬ 2»
IN_MAX, IN_TO, FADE = 0.35, 0.30, 0.015


def load(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if af:
        cmd += ["-af", af]
    raw = subprocess.check_output(cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def tighten(a, ws, wav):
    """Внутренние паузы реплики > IN_MAX → IN_TO: вырезать середину тишины, слова после — раньше."""
    segs = nf_words.onsets(wav)
    cuts = []
    for (s0, e0), (s1, _) in zip(segs, segs[1:]):
        g = s1 - e0
        if g > IN_MAX:
            mid = (e0 + s1) / 2
            cuts.append((mid - (g - IN_TO) / 2, mid + (g - IN_TO) / 2))
    for c0, c1 in reversed(cuts):
        i0, i1, f = int(c0 * SR), int(c1 * SR), int(FADE * SR)
        head, tail = a[:i0 + f].copy(), a[i1:]
        r = np.linspace(1, 0, f)[:, None]
        head[-f:] = head[-f:] * r + tail[:f] * (1 - r)
        a = np.concatenate([head, tail[f:]])
        for w in ws:
            if w["start"] >= c1 - 0.02:
                w["start"] -= c1 - c0
                w["end"] -= c1 - c0
    return a, ws


def main():
    lines = sorted(x for x in os.listdir(os.path.join(HERE, "lines")) if x.isdigit())
    t, words, pieces, total = START, [], [], None
    for k, name in enumerate(lines):
        d = os.path.join(HERE, "lines", name)
        spk = json.load(open(os.path.join(d, "reel.json")))["speaker"]
        ws = json.load(open(os.path.join(d, "voice", "words_fixed.json")))
        wav = os.path.join(d, "voice", "voice.wav")
        af = "highpass=f=320,lowpass=f=4200,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-16:TP=-1.5:LRA=11" if spk == "b" else None
        a, ws = tighten(load(wav, af), ws, wav)
        off = t - ws[0]["start"] if k else START
        pieces.append((off, a))
        for w in ws:
            words.append(dict(word=w["word"], start=round(w["start"] + off, 3), end=round(w["end"] + off, 3), line=k + 1, speaker=spk))
        end = ws[-1]["end"] + off
        print(f"реплика {k + 1} ({spk}): {words[-len(ws)]['start']:6.2f}–{end:6.2f}  {' '.join(w['word'] for w in ws)[:60]}")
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
