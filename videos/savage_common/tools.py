"""SAVAGE, серии 2–4: общая сборка голоса и звука (по коду серии 1: savage_01/build_voice.py и mix.py).

    build_voice(here, start, gaps, tail)  — реплики lines/NN/voice (reel_voice.py + nf_words.py) → voice/voice.wav,
                                            voice/words_fixed.json ([{word, start, end, line, speaker}])
    mix(here, out_name)                   — nf_mix.py: музыка на 19 LU ниже голоса под речью, громче (+8 дБ) там, где
                                            голоса нет (до первой реплики и финал); итог −16 LUFS → out_name

Реплики ставятся по start (первое слово) и gaps (тишина от конца реплики до начала следующей). Голоса — reel.json
реплики: Мявсик — шаблон рилсов (без поля voice), наставник — male2 (тот же «знакомый» из серии 1), девушка — female.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SR = 48000


def _load(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def build_voice(here, start, gaps, tail):
    lines = sorted(x for x in os.listdir(os.path.join(here, "lines")) if x.isdigit())
    assert len(gaps) == len(lines) - 1, (len(gaps), len(lines))
    t, words, pieces, total = start, [], [], None
    for k, name in enumerate(lines):
        d = os.path.join(here, "lines", name)
        spk = json.load(open(os.path.join(d, "reel.json")))["speaker"]
        ws = json.load(open(os.path.join(d, "voice", "words_fixed.json")))
        a = _load(os.path.join(d, "voice", "voice.wav"))
        off = t - ws[0]["start"]
        pieces.append((off, a))
        for w in ws:
            words.append(dict(word=w["word"], start=round(w["start"] + off, 3), end=round(w["end"] + off, 3), line=k + 1, speaker=spk))
        end = ws[-1]["end"] + off
        print(f"реплика {k + 1} ({spk}): {t:6.2f}–{end:6.2f}  {' '.join(w['word'] for w in ws)[:60]}")
        if k < len(gaps):
            t = end + gaps[k]
        total = end + tail
    n = int(total * SR)
    mix_ = np.zeros((n, 2), np.float32)
    for off, a in pieces:
        s0 = int(round(off * SR))
        a = a[max(0, -s0):]
        s0 = max(0, s0)
        mix_[s0:s0 + len(a)] += a[:n - s0]
    os.makedirs(os.path.join(here, "voice"), exist_ok=True)
    sf.write(os.path.join(here, "voice", "voice.wav"), mix_, SR, subtype="PCM_16")
    json.dump(words, open(os.path.join(here, "voice", "words_fixed.json"), "w"), ensure_ascii=False, indent=0)
    print(f"длина {total:.2f} с, слов {len(words)}")


def mix(here, out_name, music_lu=19.0, up_db=8.0):
    sys.path.insert(0, os.path.join(ROOT, "scripts", "night_format"))
    import nf_mix
    nf_mix.MUSIC_LU = music_lu
    up = 10 ** (up_db / 20)
    m = nf_mix.load(here)
    v0, v1 = m.WD[0]["start"], m.WD[-1]["end"]
    env = (f"volume='1+{up - 1:.3f}*clip(({v0 - 0.1:.2f}-t)/0.7,0,1)+{up - 1:.3f}*clip((t-{v1 + 0.3:.2f})/0.8,0,1)':eval=frame")
    run = nf_mix.subprocess.check_call

    def patched(cmd, *a, **k):
        cmd = [c.replace("afade=t=in:d=0.4,", f"afade=t=in:d=0.4,{env},", 1) if isinstance(c, str) and "[mu]" in c else c for c in cmd]
        cmd = [c.replace("alimiter=limit=0.84", "alimiter=limit=0.76") if isinstance(c, str) else c for c in cmd]   # пик после AAC ≤ −1,5
        return run(cmd, *a, **k)

    nf_mix.subprocess.check_call = patched
    sys.argv = ["nf_mix", here]
    nf_mix.main()
    os.replace(os.path.join(here, "reel.mp4"), os.path.join(here, out_name))
    print("готово:", os.path.join(here, out_name))
