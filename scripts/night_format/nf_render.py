#!/usr/bin/env python3
"""Формат «ночь»: рендер видеоряда рилса из `videos/NN/night.py` (DURATION, frame(t) → SVG 1080×1920) в Chromium.

    python scripts/night_format/nf_render.py videos/NN                 → videos/NN/video.mp4 (без звука, 30 к/с)
    python scripts/night_format/nf_render.py videos/NN --png 0.5,3,7   → PNG этих моментов в $NF_TMP/png/ (проверка глазами)
    python scripts/night_format/nf_render.py videos/NN --range 4,8     → videos/NN/video_part.mp4 (пробник отрезка)
"""
import importlib.util
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("NF_TMP", "/tmp/nf_tmp")
FPS = 30
NP = int(os.environ.get("NF_PROCS", "4"))
_mod = None


def load(vdir):
    sys.path.insert(0, HERE)
    spec = importlib.util.spec_from_file_location("night", os.path.join(vdir, "night.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _init(vdir):
    global _mod
    _mod = load(vdir)


def _job(a):
    t, path = a
    with open(path, "w") as f:
        f.write(_mod.frame(t))
    return path


def main():
    vdir = os.path.abspath(sys.argv[1])
    args = sys.argv[2:]
    os.makedirs(TMP, exist_ok=True)
    m = load(vdir)
    tmp = tempfile.mkdtemp(dir=TMP)
    if "--png" in args:
        times = [float(x) for x in args[args.index("--png") + 1].split(",")]
        outd = os.path.join(TMP, "png")
        os.makedirs(outd, exist_ok=True)
        jobs = [(t, os.path.join(tmp, f"f{i:04d}.svg")) for i, t in enumerate(times)]
        with mp.Pool(NP, _init, (vdir,)) as p:
            svgs = p.map(_job, jobs)
        pngs = [os.path.join(outd, f"t{t:06.2f}.png") for t in times]
        open(os.path.join(tmp, "list.txt"), "w").write("\n".join(f"{s}\t{q}" for s, q in zip(svgs, pngs)))
        subprocess.check_call(["node", os.path.join(HERE, "render.js"), os.path.join(tmp, "list.txt"), "png", str(min(NP, len(times))), "x"])
        print("\n".join(pngs))
    else:
        n = int(round(m.DURATION * FPS))
        ks = range(n)
        if "--range" in args:                       # пробник: только отрезок a,b (с) → video_part.mp4
            a_, b_ = map(float, args[args.index("--range") + 1].split(","))
            ks = range(int(a_ * FPS), min(n, int(b_ * FPS)))
        jobs = [(k / FPS, os.path.join(tmp, f"f{k:05d}.svg")) for k in ks]
        with mp.Pool(NP, _init, (vdir,)) as p:
            svgs = p.map(_job, jobs, chunksize=20)
        open(os.path.join(tmp, "list.txt"), "w").write("\n".join(svgs))
        pre = os.path.join(tmp, "seg")
        subprocess.check_call(["node", os.path.join(HERE, "render.js"), os.path.join(tmp, "list.txt"), "mp4", str(NP), pre])
        segs = sorted(x for x in os.listdir(tmp) if x.startswith("seg_") and x.endswith(".mp4"))
        segs.sort(key=lambda s: int(s[4:-4]))
        open(os.path.join(tmp, "concat.txt"), "w").write("".join(f"file '{os.path.join(tmp, s)}'\n" for s in segs))
        out = os.path.join(vdir, "video_part.mp4" if "--range" in args else "video.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "concat.txt"),
                               "-c", "copy", out])
        print(out, len(jobs), "кадров")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
