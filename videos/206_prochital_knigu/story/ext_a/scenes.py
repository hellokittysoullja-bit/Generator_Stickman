"""Рилс 206: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из shots.json и
voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана). Справка — studio/STUDIO.md."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, layout, motion, pose  # noqa: E402,F401

HIT = stress(0, .3)           # ударный слог хука


def frame_s01(t):
    """ХУК: …"""
    o = [plain_room(t)]
    f = stand(380, t, "proud82", "d82_rest", k=.8)
    o.append(f["svg"])
    o.append(cat(800, RFL, 1.0, t))
    return hook_view("".join(o), t, HIT, 560, 1040, 1.0)


def frame_s02(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    o = [plain_room(t)]
    o.append(stand(380, t, "proud82", "d82_rest", k=.8)["svg"])
    o.append(cat(800, RFL, 1.0, t))
    return loop_view("".join(o), t, T0("s02"), T1("s02"), HIT, 560, 1040, 1.0)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
