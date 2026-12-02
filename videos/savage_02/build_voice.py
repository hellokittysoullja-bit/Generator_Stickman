#!/usr/bin/env python3
"""SAVAGE 2: дорожка голоса (savage_common/tools.py). Паузы: 2→3 — логотип и схема; 5→6 — сообщения в чате команды.

    python videos/savage_02/build_voice.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import tools  # noqa: E402

tools.build_voice(HERE, start=0.55, gaps=[0.45, 1.5, 0.45, 0.45, 2.6, 0.45, 0.4, 0.6, 0.45], tail=5.0)
