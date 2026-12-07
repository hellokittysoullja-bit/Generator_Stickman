"""Пробник 07.12 «было/стало» динамики инфографики на фразах 14–16 L03 (79,2–100,6 с): было — текущий L03; стало —
документ исследования с маркером → шторка → график на листе с котом: линия добегает до точки на её слове, цифры
выскакивают, заливка, стрелка, вывод красным на «прыгаем».
    python experiments/board_0712/probe_dynamics.py OUT_DIR"""
import os
import subprocess
import sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT + "/scripts")
import long_draw as D
import long_motion as M
import long_polish as P
OUT = sys.argv[1]
V = ROOT + "/videos/L03_vnimanie"
T0, TB, T1 = 79.2, 86.9, 100.6
W = {"держат": 83.33, "половиной": 89.49, "семьдесят": 91.63, "сорока": 94.37, "прыгаем": 99.97}
doc = P.Document("marker", "сколько держат внимание на одном экране", W["держат"] - T0, box=(300, 200, 1620, 1000))
graph = dict(kind="graph", why="т т т", t_in=0.7, presenter=True, title="внимание на одном экране", tape="pink", xlabel="годы",
             curves=[{"tone": "red", "t": 0.0, "points": [
                 {"x": 0.16, "y": 0.86, "label": "2,5 мин", "t": W["половиной"] - TB},
                 {"x": 0.5, "y": 0.42, "label": "75 с", "t": W["семьдесят"] - TB},
                 {"x": 0.92, "y": 0.24, "label": "47 с", "t": W["сорока"] - TB}]}],
             verdict={"text": "ЧАЩЕ ПРЫГАЕМ", "tone": "bad", "t": W["прыгаем"] - TB})
g = D.Draw(graph, T1 - TB)
g.obj.t_axes = 0.1


def doc_frame(t):
    f = doc.frame(t)
    M.hand_text(f, "Глория Марк", 960, 120, 104, t, 0.2, anchor="mm")
    return f


def after():
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30",
                            "-i", "-", "-ss", str(T0), "-t", str(T1 - T0), "-i", V + "/audio_fixed.flac", "-c:v", "libx264",
                            "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", OUT + "/dyn_after.mp4"],
                           stdin=subprocess.PIPE)
    for i in range(int((T1 - T0)*30)):
        t = T0 + i/30
        if t < TB:
            f = doc_frame(t - T0)
        else:
            f = g.frame(t - TB)
        u = (t - TB)/M.SLASH_SEC + 0.5
        if 0 <= u < 1:
            f = M.slash(doc_frame(t - T0), g.frame(max(0.0, t - TB)), u)
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()


def before():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(T0), "-t", str(T1 - T0), "-i", V + "/final.mp4", "-c:v", "libx264",
                    "-crf", "18", "-c:a", "aac", OUT + "/dyn_before.mp4"], check=True)


if __name__ == "__main__":
    before(); after()
