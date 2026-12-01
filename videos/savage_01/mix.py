#!/usr/bin/env python3
"""SAVAGE 1: звук — scripts/night_format/nf_mix.py, но музыка на 18 LU ниже голоса под речью и громче (+8 дБ) там, где
голоса нет: город в начале (до первой реплики) и финал с логотипом. Выход — savage_ep1.mp4.

    python videos/savage_01/mix.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "night_format"))
import nf_mix  # noqa: E402

nf_mix.MUSIC_LU = 18.0
UP = 10 ** (8 / 20)
m = nf_mix.load(HERE)
v0, v1 = m.WD[0]["start"], m.WD[-1]["end"]
env = (f"volume='1+{UP - 1:.3f}*clip(({v0 - 0.1:.2f}-t)/0.7,0,1)+{UP - 1:.3f}*clip((t-{v1 + 0.3:.2f})/0.8,0,1)':eval=frame")
_run = nf_mix.subprocess.check_call


def patched(cmd, *a, **k):
    cmd = [c.replace("afade=t=in:d=0.4,", f"afade=t=in:d=0.4,{env},", 1) if isinstance(c, str) and "[mu]" in c else c for c in cmd]
    return _run(cmd, *a, **k)


nf_mix.subprocess.check_call = patched
sys.argv = ["nf_mix", HERE]
nf_mix.main()
os.replace(os.path.join(HERE, "reel.mp4"), os.path.join(HERE, "savage_ep1.mp4"))
print("готово:", os.path.join(HERE, "savage_ep1.mp4"))
