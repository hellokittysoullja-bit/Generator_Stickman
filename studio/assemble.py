#!/usr/bin/env python3
"""Сборка рилса-истории из клипов: scripts/story_reel.py с ленивой загрузкой клипов, как scripts/story_reel_lowmem.py
(в памяти не больше 3 клипов), плюс черновой режим: python3 studio/assemble.py <story> [--preview] — тот же вывод
в reel.mp4 (preview: x264 veryfast; клипы берутся из папки, где лежит <story>/clips)."""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.argv = [sys.argv[0], "--noop"] + sys.argv[1:]          # story_reel_lowmem вызывает build при импорте — не даём
import story_reel as SR  # noqa: E402

_real = SR.build
SR.build = lambda d, preview=False: None
import story_reel_lowmem  # noqa: E402,F401  (ставит SR.Clip = LazyClip)
SR.build = _real

if __name__ == "__main__":
    args = sys.argv[2:]
    SR.build(args[0], "--preview" in args)
