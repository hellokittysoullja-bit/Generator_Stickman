#!/usr/bin/env python3
"""SAVAGE 2: звук (savage_common/tools.py → nf_mix.py) → savage_ep2.mp4.

    python videos/savage_02/mix.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import tools  # noqa: E402

tools.mix(HERE, "savage_ep2.mp4")
