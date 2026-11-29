#!/usr/bin/env python3
"""Формат «ночь»: проверка вкладок кодом на каждом кадре (рилс 137, правка 29.11).

Рендерит маски кадров сцены `videos/NN/night.py` с NF_MASK=chips (только вкладки) и NF_MASK=dima (только Дима), белым
на чёрном, через ту же камеру, и считает: вкладка не ближе MARGIN px к краю кадра и не ближе GAP px к Диме.

    python scripts/night_format/nf_check_tabs.py videos/NN 0-2.95,22.26-25.4 [--margin 40 --gap 40]
"""
import glob
import os
import shutil
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def render(vdir, times, mask, out):
    env = dict(os.environ, NF_MASK=mask, NF_TMP=out)
    shutil.rmtree(os.path.join(out, "png"), ignore_errors=True)
    subprocess.check_call([sys.executable, os.path.join(HERE, "nf_render.py"), vdir, "--png", ",".join(f"{t:.4f}" for t in times)],
                          env=env, stdout=subprocess.DEVNULL)
    return {round(float(os.path.basename(f)[1:-4]), 2): cv2.imread(f, cv2.IMREAD_GRAYSCALE) for f in glob.glob(os.path.join(out, "png", "*.png"))}


def main():
    vdir, spans = sys.argv[1], sys.argv[2]
    margin = int(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 40
    gap = int(sys.argv[sys.argv.index("--gap") + 1]) if "--gap" in sys.argv else 40
    times = []
    for sp in spans.split(","):
        a, b = map(float, sp.split("-"))
        times += [round(a + k / 30, 4) for k in range(int(round((b - a) * 30)))]
    base = os.environ.get("NF_TMP", "/tmp/nf_tmp")
    ch = render(vdir, times, "chips", os.path.join(base, "mask_chips"))
    dm = render(vdir, times, "dima", os.path.join(base, "mask_dima"))
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * gap + 1, 2 * gap + 1))
    worst_edge, worst = 9999, []
    bad_edge, bad_gap = [], []
    min_gap = 9999
    for t in sorted(ch):
        c = ch[t] > 20
        if not c.any():
            continue
        ys, xs = np.where(c)
        e = min(xs.min(), 1079 - xs.max(), ys.min())
        worst_edge = min(worst_edge, e)
        if e < margin:
            bad_edge.append((t, int(e)))
        d = dm[t] > 20
        d[1358:] = False                          # ниже 1358 — стол, герой там не виден
        if d.any():
            near = cv2.dilate(d.astype(np.uint8), kern) > 0
            if (near & c).any():
                bad_gap.append(t)
            dist = cv2.distanceTransform((~d).astype(np.uint8), cv2.DIST_L2, 5)
            min_gap = min(min_gap, float(dist[c].min()))
    print(f"кадров {len(ch)}; минимум до края {worst_edge} px (нужно ≥ {margin}); минимум до Димы {min_gap:.0f} px (нужно ≥ {gap})")
    print("край нарушен:", bad_edge[:20], "…" if len(bad_edge) > 20 else "")
    print("Дима ближе нормы:", bad_gap[:20], "…" if len(bad_gap) > 20 else "")
    sys.exit(1 if bad_edge or bad_gap else 0)


if __name__ == "__main__":
    main()
