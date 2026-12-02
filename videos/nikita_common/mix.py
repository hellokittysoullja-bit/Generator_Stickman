#!/usr/bin/env python3
"""«Никита», части 2–4: звук как у части 1 — scripts/night_format/nf_mix.py, музыка на 19 LU ниже голоса,
лимитер 0,76 (истинный пик ≤ −1,5 dBFS). Выход — reel.mp4.

    python scripts/night_format/nf_render.py videos/NN && python videos/nikita_common/mix.py videos/NN
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts", "night_format"))
import nf_mix  # noqa: E402

nf_mix.MUSIC_LU = 19.0
_run = nf_mix.subprocess.check_call


def patched(cmd, *a, **k):
    cmd = [c.replace("alimiter=limit=0.84", "alimiter=limit=0.76", 1) if isinstance(c, str) else c for c in cmd]
    return _run(cmd, *a, **k)


nf_mix.subprocess.check_call = patched
sys.argv = ["nf_mix", os.path.abspath(sys.argv[1])]
nf_mix.main()
