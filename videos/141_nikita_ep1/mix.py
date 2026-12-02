#!/usr/bin/env python3
"""141: звук — scripts/night_format/nf_mix.py (голос, звуки владельца на события из SOUNDS, музыка wisps_of_whorls),
музыка на 19 LU ниже голоса (бриф: 18–20). Выход — reel.mp4.

    python scripts/night_format/nf_render.py videos/141_nikita_ep1 && python videos/141_nikita_ep1/mix.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "night_format"))
import nf_mix  # noqa: E402

nf_mix.MUSIC_LU = 19.0
_run = nf_mix.subprocess.check_call


def patched(cmd, *a, **k):
    """Лимитер 0,84 держит пик сэмплов, а истинный пик выходил −0,9 dBFS: порог ниже, чтобы true peak ≤ −1,5."""
    cmd = [c.replace("alimiter=limit=0.84", "alimiter=limit=0.76", 1) if isinstance(c, str) else c for c in cmd]
    return _run(cmd, *a, **k)


nf_mix.subprocess.check_call = patched
sys.argv = ["nf_mix", HERE]
nf_mix.main()
