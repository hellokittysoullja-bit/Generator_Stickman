#!/usr/bin/env python3
"""Формат «ночь»: правка пословного тайминга голоса по огибающей громкости.

После тегов интонации ([energetic] [enthusiastic] [fast]) и в начале фраз Lumean часто растягивает первое слово назад, в
тишину (рилс 137: «Это» 5,26–6,10 при звуке с 6,01). Слово, внутри которого начинается звучание после паузы, получает
начало по огибающей (RMS 10 мс, порог −40 dBFS, паузы < 0,12 с склеиваются).

    python scripts/night_format/nf_words.py videos/NN  →  voice/words_fixed.json
"""
import json
import os
import subprocess
import sys

import numpy as np


def onsets(wav, thr_db=-40.0, merge=0.12):
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]),
                      np.int16) / 32768.0
    h = 160
    n = len(a) // h
    e = np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1))
    on = 20 * np.log10(e + 1e-6) > thr_db
    segs, s = [], None
    for i, v in enumerate(on):
        if v and s is None:
            s = i
        if not v and s is not None:
            segs.append([s / 100, i / 100])
            s = None
    if s is not None:
        segs.append([s / 100, n / 100])
    out = []
    for x in segs:
        if out and x[0] - out[-1][1] < merge:
            out[-1][1] = x[1]
        else:
            out.append(x)
    return out


def fix(words, segs):
    """У каждого начала звучания после паузы: слова, целиком лежащие в тишине перед ним, переезжают на это начало
    (по 0,07 с); первое слово, которое звучит на нём, получает начало не раньше него."""
    ws = [dict(w) for w in words]
    for k, (a, _b) in enumerate(segs):
        pe = segs[k - 1][1] if k else -1.0
        silent = [w for w in ws if w["start"] >= pe - 0.02 and w["end"] <= a + 0.03 and w["end"] > pe + 0.02]
        t = a
        for w in silent:
            w.setdefault("fixed_from", w["start"])
            w["start"], w["end"] = round(t, 3), round(t + 0.07, 3)
            t += 0.07
        for w in ws:
            if w in silent:
                continue
            if w["end"] > a + 0.02:
                if w["start"] < t - 0.03 or (abs(w["start"] - a) > 0.06 and not silent and w["start"] < a + 0.25):
                    w.setdefault("fixed_from", w["start"])
                    w["start"] = round(t, 3)
                break
    return ws


def main():
    d = sys.argv[1]
    words = json.load(open(os.path.join(d, "voice", "words.json")))
    segs = onsets(os.path.join(d, "voice", "voice.wav"))
    fx = fix(words, segs)
    json.dump(fx, open(os.path.join(d, "voice", "words_fixed.json"), "w"), ensure_ascii=False, indent=0)
    for w in fx:
        if "fixed_from" in w:
            print(f"{w['word']:>12}  {w['fixed_from']:.3f} → {w['start']:.3f}")


if __name__ == "__main__":
    main()
