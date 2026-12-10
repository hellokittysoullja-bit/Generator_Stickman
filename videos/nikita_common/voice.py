"""«Никита», части 2–4: дорожка голоса из отдельно озвученных реплик (как build_voice.py части 1).

Реплика — lines/NN/reel.json (reel_voice.py + nf_words.py); говорящие: n — рассказчица (female), k — Никита (male2),
d — врач, b — начальник (оба голос канала male, обычный, без «динамика»). Внутри реплики тишина > 0,35 с режется до
0,3 с; между репликами — GAPS. Выход: voice/voice.wav, voice/words_fixed.json ([{word, start, end, line, speaker}]).

    python videos/nikita_common/voice.py videos/142_nikita_ep2       (episode.py рядом даёт LINES, GAPS, TAIL)
"""
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "night_format"))
import nf_words  # noqa: E402

SR = 48000
IN_MAX, IN_TO, FADE = 0.35, 0.30, 0.015
VOICE = {"n": "female", "k": "male2"}          # d, b — шаблон канала по умолчанию (male)
NAMES = {"n": "рассказчица", "k": "Никита", "d": "врач", "b": "начальник"}


def episode(vdir):
    spec = importlib.util.spec_from_file_location("episode", os.path.join(vdir, "episode.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def write_lines(vdir, ep):
    for k, (spk, text, voice) in enumerate(ep.LINES):
        d = os.path.join(vdir, "lines", f"{k + 1:02d}")
        os.makedirs(d, exist_ok=True)
        j = {"_": f"{ep.TITLE}, реплика {k + 1}, говорит {getattr(ep, 'NAMES', NAMES)[spk]}", "speaker": spk, "beats": [{"text": text, "voice": voice}]}
        vm = getattr(ep, "VOICE", VOICE)
        if spk in vm:
            j["voice"] = vm[spk]
        p = os.path.join(d, "reel.json")
        if not os.path.exists(p) or json.load(open(p)) != j:
            json.dump(j, open(p, "w"), ensure_ascii=False, indent=1)
        subprocess.check_call([sys.executable, os.path.join(ROOT, "scripts", "reel_voice.py"), d])
        subprocess.check_call([sys.executable, os.path.join(ROOT, "scripts", "night_format", "nf_words.py"), d],
                              stdout=subprocess.DEVNULL)


def load(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def tighten(a, ws, wav):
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


def build(vdir, ep):
    t, words, pieces, total = 0.0, [], [], None
    for k in range(len(ep.LINES)):
        d = os.path.join(vdir, "lines", f"{k + 1:02d}")
        spk = json.load(open(os.path.join(d, "reel.json")))["speaker"]
        ws = json.load(open(os.path.join(d, "voice", "words_fixed.json")))
        wav = os.path.join(d, "voice", "voice.wav")
        a, ws = tighten(load(wav), ws, wav)
        off = t - ws[0]["start"] if k else 0.0
        pieces.append((off, a))
        for w in ws:
            words.append(dict(word=w["word"], start=round(w["start"] + off, 3), end=round(w["end"] + off, 3), line=k + 1, speaker=spk))
        end = ws[-1]["end"] + off
        print(f"реплика {k + 1} ({spk}): {words[-len(ws)]['start']:6.2f}–{end:6.2f}  {' '.join(w['word'] for w in ws)[:70]}")
        if k < len(ep.GAPS):
            t = end + ep.GAPS[k]
        total = end + ep.TAIL
    n = int(total * SR)
    mix = np.zeros((n, 2), np.float32)
    for off, a in pieces:
        s0 = int(round(off * SR))
        a = a[max(0, -s0):]
        s0 = max(0, s0)
        mix[s0:s0 + len(a)] += a[:n - s0]
    os.makedirs(os.path.join(vdir, "voice"), exist_ok=True)
    sf.write(os.path.join(vdir, "voice", "voice.wav"), mix, SR, subtype="PCM_16")
    json.dump(words, open(os.path.join(vdir, "voice", "words_fixed.json"), "w"), ensure_ascii=False, indent=0)
    print(f"длина {total:.2f} с, слов {len(words)}")


if __name__ == "__main__":
    vd = os.path.abspath(sys.argv[1])
    e = episode(vd)
    write_lines(vd, e)
    build(vd, e)
