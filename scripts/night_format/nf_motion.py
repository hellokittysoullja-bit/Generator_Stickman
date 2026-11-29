#!/usr/bin/env python3
"""Формат «ночь»: замер динамики готового ролика — та же мера, что axes.py главного (кадр 270×480 в сером, средняя
разница соседних кадров; неподвижный кадр — разница < 0,3), по всему кадру и по картинке над субтитрами (y < 1358 из
1920), плюс движение по секундам, планы по склейкам (разница > 25) и доля изменённых пикселей за первые 0,1 с.

    python scripts/night_format/nf_motion.py videos/NN/reel.mp4 [--cuts 1.33,2.9,...]
"""
import json
import sys

import cv2
import numpy as np


def run(p, crop=None):
    cap = cv2.VideoCapture(p)
    fps = cap.get(5)
    prev, M, C, frames = None, [], [], []
    k = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(f, (270, 480)), cv2.COLOR_BGR2GRAY).astype(int)
        if crop:
            g = g[:crop]
        if prev is not None:
            d = np.abs(g - prev).mean()
            M.append(d)
            if d > 25:
                C.append(round(k / fps, 2))
        if k in (0, 3):
            frames.append(g)
        prev = g
        k += 1
    M = np.array(M)
    still = M < 0.3
    runs = "".join("s" if x else "m" for x in still).split("m")
    per_s = [round(float(M[int(i * fps):int((i + 1) * fps)].mean()), 2) for i in range(int(np.ceil(len(M) / fps)))]
    first = float((np.abs(frames[1] - frames[0]) > 8).mean() * 100) if len(frames) == 2 else None
    return dict(dur=round(k / fps, 2), motion_mean=round(float(M.mean()), 2), still_frames_pct=round(float(still.mean()) * 100, 1),
                max_still_run_s=round(max(len(r) for r in runs) / fps, 2), min_second=min(per_s), per_second=per_s,
                hard_cuts=C, first_0_1s_changed_pct=round(first, 1) if first is not None else None)


if __name__ == "__main__":
    p = sys.argv[1]
    full = run(p)
    above = run(p, crop=int(480 * 1358 / 1920))
    print(json.dumps(dict(full=full, above_subtitles=above), ensure_ascii=False, indent=1))
