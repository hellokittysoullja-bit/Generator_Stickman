#!/usr/bin/env python3
"""SAVAGE 4: дорожка голоса (savage_common/tools.py). Паузы: 3→4 — карточки по одной; 6→7 — герой встаёт к логотипу.

    python videos/savage_04/build_voice.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import tools  # noqa: E402

tools.build_voice(HERE, start=0.9, gaps=[0.45, 0.45, 5.2, 0.45, 0.9, 0.9], tail=8.4)
