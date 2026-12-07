"""Пробник 07.12 v2 (L03, 79,2–96,0 с): было — текущий L03; стало — картинка фразы → карточка исследования (влёт, маркер
на словах, наезд на строку) → шторка → график по точкам на листе с котом (быстрее), без жирного вывода на инфографике.
    python experiments/board_0712/probe_dynamics.py OUT_DIR"""
import os
import subprocess
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT + "/scripts")
import long_draw as D  # noqa: E402
import long_motion as M  # noqa: E402
import long_polish as P  # noqa: E402

OUT = sys.argv[1]
V = ROOT + "/videos/L03_vnimanie"
T0, TS, TB, T1 = 79.2, 80.6, 86.9, 96.0
W = {"засекала": 82.01, "переключиться": 85.55, "половиной": 89.49, "семьдесят": 91.63, "сорока": 94.37}
study = P.Study(dict(years="2004–2021", title="Сколько длится внимание на одном экране",
                     author="Глория Марк · Калифорнийский университет в Ирвайне",
                     lines=[dict(text="Засекали, сколько секунд человек работает", mark=True, t=W["засекала"] - TS),
                            dict(text="в одном окне, прежде чем переключиться.", mark=True, t=W["переключиться"] - TS),
                            dict(text="Сначала секундомером, потом программой"),
                            dict(text="на компьютере. Наблюдения 2004–2021 годов.")]), 0.0)
graph = dict(kind="graph", why="т т т", t_in=0.4, presenter=True, title="внимание на одном экране", tape="pink",
             xlabel="годы", curves=[{"tone": "red", "t": 0.0, "points": [
                 {"x": 0.16, "y": 0.86, "label": "2,5 мин", "t": W["половиной"] - TB},
                 {"x": 0.5, "y": 0.42, "label": "75 с", "t": W["семьдесят"] - TB},
                 {"x": 0.92, "y": 0.24, "label": "47 с", "t": W["сорока"] - TB}]}])
g = D.Draw(graph, T1 - TB)
g.obj.t_axes = 0.1
PIC = cv2.cvtColor(cv2.imread(V + "/frames/014.png"), cv2.COLOR_BGR2RGB).astype(np.float32)
PIC = cv2.resize(PIC, (1920, int(PIC.shape[0]*1920/PIC.shape[1])))[:1080]


def pic(t):
    z = 1 + 0.05*t
    R = cv2.getRotationMatrix2D((960, 540), 0, z)
    return cv2.warpAffine(PIC, R, (1920, 1080), borderMode=cv2.BORDER_REPLICATE)


def after():
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30",
                            "-i", "-", "-ss", str(T0), "-t", str(T1 - T0), "-i", V + "/audio_fixed.flac", "-c:v", "libx264",
                            "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", OUT + "/dyn_after.mp4"],
                           stdin=subprocess.PIPE)
    for i in range(int((T1 - T0)*30)):
        t = T0 + i/30
        if t < TS:
            f = pic(t - T0)
        elif t < TB:
            f = study.frame(t - TS)
        else:
            f = g.frame(t - TB)
        u = (t - TB)/M.SLASH_SEC + 0.5
        if 0 <= u < 1:
            f = M.slash(study.frame(t - TS), g.frame(max(0.0, t - TB)), u)
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()


def before():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T0), "-t", str(T1 - T0), "-i", V + "/final.mp4", "-c:v", "libx264",
                    "-crf", "18", "-c:a", "aac", OUT + "/dyn_before.mp4"], check=True)


if __name__ == "__main__":
    before()
    after()
