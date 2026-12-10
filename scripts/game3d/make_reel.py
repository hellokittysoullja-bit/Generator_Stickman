"""Рилс формата «3D-игра» целиком: планы (director.py в Blender, по 2 параллельно, готовые не перерендериваются) →
звуки владельца по событиям → пиксельные субтитры → reel.mp4 (1080×1920, 30 к/с, −16 LUFS).

    python scripts/game3d/make_reel.py videos/NN_тема            (нужны episode.py и voice/ из voice.py)
"""
import importlib.util
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BLENDER = "/opt/blender/blender"
SFX_DIR = os.path.join(ROOT, "assets", "sfx", "reels")
SR = 48000
sys.path.insert(0, HERE)


def episode(vdir):
    spec = importlib.util.spec_from_file_location("episode", os.path.join(vdir, "episode.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def timeline(vdir, ep):
    words = json.load(open(os.path.join(vdir, "voice", "words_fixed.json")))
    n = len(ep.LINES)
    starts = [min(w["start"] for w in words if w["line"] == i + 1) for i in range(n)]
    ends = [max(w["end"] for w in words if w["line"] == i + 1) for i in range(n)]
    total = max(ends) + ep.TAIL
    cuts = [0.0] + [s - 0.12 for s in starts[1:]]
    return starts, ends, cuts, total


def render(vdir, i, n_expected):
    out = os.path.join(vdir, "g3d", "shots", f"{i + 1:02d}")
    done = [f for f in os.listdir(out) if f.startswith("f_")] if os.path.isdir(out) else []
    if len(done) >= n_expected:
        return out
    log = out + ".log"
    with open(log, "w") as lf:
        subprocess.call([BLENDER, "-b", "-P", os.path.join(HERE, "director.py"), "--", vdir, str(i), out], stdout=lf, stderr=lf)
    got = len([f for f in os.listdir(out) if f.startswith("f_")]) if os.path.isdir(out) else 0
    if got < n_expected:
        raise RuntimeError(f"план {i + 1}: {got} из {n_expected} кадров, см. {log}")
    print(f"план {i + 1}: {got} кадров", flush=True)
    return out


def load(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def sfx_plan(ep, cuts, starts):
    """Звук по событию плана: удар-наезд — быстрый свист, отчаяние — шок, радость — «уровень», печать — клавиши,
    остальные склейки через одну — мягкий свист. Пик звука — на кадре склейки."""
    out = []
    for i, sh in enumerate(ep.SHOTS):
        t = cuts[i]
        ev = sh.get("sfx")
        if ev is None:
            if sh.get("dima") == "despair":
                ev = "shock"
            elif sh.get("dima") == "joy" and sh.get("zoom"):
                ev = "level_up"
            elif sh.get("dima") == "type":
                ev = "typing"
            elif sh.get("zoom"):
                ev = "fast_whoosh"
            elif i and i % 2 == 0:
                ev = "swoosh"
        if ev:
            out.append((ev, t if ev != "typing" else starts[i]))
    return out


def mix_audio(vdir, ep, cuts, starts, total):
    lib = json.load(open(os.path.join(SFX_DIR, "library.json")))
    voice = load(os.path.join(vdir, "voice", "voice.wav"))
    n = int(total * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    mix[:len(voice)] += voice[:n]
    for name, t in sfx_plan(ep, cuts, starts):
        e = lib[name]
        a = load(os.path.join(SFX_DIR, e["file"]))
        g = 10 ** ((e["level_db"] - 4.0) / 20)        # звуки под голосом
        s0 = int((t - e["peak_sec"]) * SR)
        if s0 < 0:
            a, s0 = a[-s0:], 0
        mix[s0:s0 + len(a)] += a[:n - s0] * g
    raw = os.path.join(vdir, "g3d", "mix_raw.wav")
    sf.write(raw, mix[:int(total * SR)], SR, subtype="PCM_16")
    out = os.path.join(vdir, "g3d", "mix.wav")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), out])
    return out


def main(vdir):
    vdir = os.path.abspath(vdir)
    ep = episode(vdir)
    assert len(ep.SHOTS) == len(ep.LINES), "SHOTS — по плану на реплику"
    starts, ends, cuts, total = timeline(vdir, ep)
    bounds = cuts[1:] + [total]
    need = [max(2, int(round((b - a) * 15))) for a, b in zip(cuts, bounds)]
    os.makedirs(os.path.join(vdir, "g3d", "shots"), exist_ok=True)
    with ThreadPoolExecutor(int(os.environ.get("G3D_JOBS", 2))) as ex:
        dirs = list(ex.map(lambda i: render(vdir, i, need[i]), range(len(ep.SHOTS))))
    audio = mix_audio(vdir, ep, cuts, starts, total)
    subs = []
    for i, (spk, text, _) in enumerate(ep.LINES):
        end = min(ends[i] + 0.25, bounds[i])
        subs.append(dict(text=text, start=starts[i] - 0.05, end=end))
    plan = dict(length=total, shots=[dict(dir=d, start=c) for d, c in zip(dirs, cuts)], subs=subs)
    pj = os.path.join(vdir, "g3d", "plan.json")
    json.dump(plan, open(pj, "w"), ensure_ascii=False, indent=1)
    import assemble
    out = os.path.join(vdir, "g3d", "reel.mp4")
    assemble.main(pj, out, audio)
    print("готово:", out, f"{total:.1f} с")


if __name__ == "__main__":
    main(sys.argv[1])
