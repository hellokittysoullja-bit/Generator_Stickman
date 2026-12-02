#!/usr/bin/env python3
"""SAVAGE 3: дорожка голоса (savage_common/tools.py). Паузы: 3→4 — переход в чат с кандидаткой; 10→11 — переход по ссылке
и «Регистрация подтверждена».

    python videos/savage_03/build_voice.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "savage_common"))
import tools  # noqa: E402

tools.build_voice(HERE, start=0.9, gaps=[0.45, 0.45, 1.0, 0.7, 0.45, 0.6, 0.6, 0.9, 0.45, 2.6, 0.45], tail=5.0)
