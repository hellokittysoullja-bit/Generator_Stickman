#!/usr/bin/env python3
"""Формат «ночь»: паузы между фразами голоса — не длиннее MAX_GAP (ТЗ удержания 29.11: «паузы между фразами ≤ 0,35 с»).

Граница фраз — по reel.json (число слов фразы), пауза — по огибающей (nf_words.onsets): от конца звучания последнего
слова до начала звучания первого слова следующей фразы. Лишнее вырезается из середины тишины с кроссфейдом 15 мс; слова
не трогаются. Исходник сохраняется как voice/voice_raw.wav, тайминг слов (words_fixed.json) сдвигается на вырезанное.

    python scripts/night_format/nf_tighten.py videos/NN [0.35]   (после nf_words.py)
"""
import json
import os
import shutil
import sys

import numpy as np
import soundfile as sf

from nf_words import onsets

FADE = 0.015


def main():
    d = sys.argv[1]
    mx = float(sys.argv[2]) if len(sys.argv) > 2 else 0.35
    vd = os.path.join(d, "voice")
    raw = os.path.join(vd, "voice_raw.wav")
    if not os.path.exists(raw):
        shutil.copy(os.path.join(vd, "voice.wav"), raw)
        shutil.copy(os.path.join(vd, "words_fixed.json"), os.path.join(vd, "words_fixed_raw.json"))
    words = json.load(open(os.path.join(vd, "words_fixed_raw.json")))
    beats = json.load(open(os.path.join(d, "reel.json")))["beats"]
    counts = [len(b["text"].split()) for b in beats]
    assert sum(counts) == len(words), (sum(counts), len(words))
    firsts, k = [], 0
    for c in counts:
        firsts.append(k)
        k += c
    segs = onsets(raw)
    a, sr = sf.read(raw)
    cuts = []                                            # (начало вырезки, длина) в секундах исходника
    for i in firsts[1:]:
        on = words[i]["start"]
        prev_end = max([b for _, b in segs if b <= on + 0.01] or [0.0])
        gap = on - prev_end
        if gap > mx:
            rm = gap - mx
            cuts.append((prev_end + mx / 2, rm))
            print(f"фраза с «{words[i]['word']}»: пауза {gap:.2f} → {mx:.2f} с")
    out, pos = [], 0
    f = int(FADE * sr)
    for c0, rm in cuts:
        s0, s1 = int(c0 * sr), int((c0 + rm) * sr)
        piece = a[pos:s0].copy()
        if out:
            ramp = np.linspace(0, 1, f)[:, None]
            out[-1][-f:] = out[-1][-f:] * (1 - ramp) + piece[:f] * ramp
            piece = piece[f:]
        out.append(piece)
        pos = s1 - f
    piece = a[pos:].copy()
    if out:
        ramp = np.linspace(0, 1, f)[:, None]
        out[-1][-f:] = out[-1][-f:] * (1 - ramp) + piece[:f] * ramp
        piece = piece[f:]
    out.append(piece)
    sf.write(os.path.join(vd, "voice.wav"), np.concatenate(out), sr, subtype="PCM_16")

    def shift(t):
        return t - sum(rm for c0, rm in cuts if c0 < t)

    for w in words:
        w["start"], w["end"] = round(shift(w["start"]), 3), round(shift(w["end"]), 3)
    json.dump(words, open(os.path.join(vd, "words_fixed.json"), "w"), ensure_ascii=False, indent=0)
    print(f"вырезано {sum(r for _, r in cuts):.2f} с, длина {sum(len(x) for x in out) / sr:.2f} с")


if __name__ == "__main__":
    main()
