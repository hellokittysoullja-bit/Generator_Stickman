"""Пробник 07.12: столбики «было» (на пустой бумаге) и «стало» (лист в клетку на скотче + кот показывает лапой)."""
import os
import sys
import math
import subprocess
import numpy as np
import cv2
ROOT = "/home/user/generator_stickman"
sys.path.insert(0, ROOT + "/scripts")
import long_motion as M
import long_fx as FX
W, H, FPS = M.W, M.H, 30
OUT = os.path.dirname(os.path.abspath(__file__))   # вырезка кота-указчика (cut_*.png) и пробы — рядом
T0, T1 = 108.6, 116.6            # фраза 18 L03: «В другой работе Глория Марк… через двадцать пять»
T_A, T_B = 112.21, 115.64        # «прерванному», «двадцать»
BARS = [dict(value=0.12, tone="grey", label="отвлёкся", t=T_A - T0), dict(value=0.92, tone="red", label="вернулся", t=T_B - T0)]
GRID = np.float32((214, 224, 236)); SHEET = np.float32((253, 252, 248)); TAPE = np.float32((232, 214, 160))


def sheet_base(t, box, title, tilt=-1.2):
    """Кремовая бумага кадра, на ней лист в клетку со своей тенью, скотч сверху, заголовок от руки."""
    f = M.paper()
    x0, y0, x1, y1 = box
    sh = np.zeros((H, W), np.float32)
    cv2.rectangle(sh, (x0 + 14, y0 + 18), (x1 + 14, y1 + 18), 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 16)*0.22
    f *= (1 - sh[..., None])
    m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x0, y0), (x1, y1), 255, -1)
    lay = np.zeros((H, W, 3), np.float32) + SHEET
    for gx in range(x0, x1, 46): cv2.line(lay, (gx, y0), (gx, y1), GRID.tolist(), 2)
    for gy in range(y0, y1, 46): cv2.line(lay, (x0, gy), (x1, gy), GRID.tolist(), 2)
    R = cv2.getRotationMatrix2D(((x0 + x1)/2, (y0 + y1)/2), tilt, 1.0)
    m = cv2.warpAffine(m, R, (W, H)); lay = cv2.warpAffine(lay, R, (W, H))
    a = (m.astype(np.float32)/255)[..., None]
    f = f*(1 - a) + lay*a
    s = M.boil_seed(t, 7)
    c = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]); c = (np.c_[c, np.ones(4)] @ R.T)
    M.ink_line(f, [tuple(p) for p in c], s, thick=5, closed=True, amp=1.0)
    cx = (x0 + x1)/2
    tp = np.zeros((H, W), np.uint8); cv2.rectangle(tp, (int(cx - 80), y0 - 26), (int(cx + 80), y0 + 22), 255, -1)
    tp = cv2.warpAffine(tp, cv2.getRotationMatrix2D((cx, y0), tilt + 3, 1.0), (W, H))
    ta = (tp.astype(np.float32)/255*0.78)[..., None]
    f = f*(1 - ta) + TAPE*ta
    M.hand_text(f, title, cx, y0 + 92, 96, t, 0.0, anchor="mm")
    return f


def narrator(dur):
    n = FX.Narrator(dur, cx=0.17, height=0.66, seed=5)
    acts = [dict(t=0.1, do="look", x=1.0, y=0.15, dur=dur), dict(t=T_A - T0 - 0.2, do="point", paw="right", deg=-16, dur=1.6),
            dict(t=T_B - T0 - 0.2, do="point", paw="right", deg=-20, dur=dur - (T_B - T0))]
    n.state0 = n.M._mod().plan(dur, acts, seed=5)
    return n


_CUT = None


def pointer(f, t):
    """Кот-указчик (вырезка рисунка из библиотеки): выпрыгивает в начале, дышит, на каждое слово с новым столбиком
    подаётся к графику."""
    global _CUT
    if _CUT is None:
        from PIL import Image
        import glob
        _CUT = np.asarray(Image.open(glob.glob(os.path.join(OUT, "cut_*.png"))[0]).convert("RGBA"), np.float32)
    hgt = 0.66*H
    pop = M.back_out(min(1.0, t/0.32), 2.2) if t < 0.32 else 1.0
    br = 1 + 0.008*math.sin(2*math.pi*t/2.4)
    k = hgt/_CUT.shape[0]*max(0.05, pop)*br
    nudge = sum(26*math.sin(math.pi*min(1.0, max(0.0, (t - b["t"] + 0.05)/0.45))) for b in BARS)
    sm = cv2.resize(_CUT, (int(_CUT.shape[1]*k), int(_CUT.shape[0]*k)), interpolation=cv2.INTER_AREA)
    x, y = int(60 + nudge), int(H - 40 - sm.shape[0])
    a = sm[..., 3:4]/255
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + sm.shape[1]), min(H, y + sm.shape[0])
    p, pa = sm[ya - y:yb - y, xa - x:xb - x, :3], a[ya - y:yb - y, xa - x:xb - x]
    sh = cv2.GaussianBlur(pa[..., 0], (0, 0), 18)[..., None]*0.25
    reg = f[ya:yb, xa:xb]*(1 - sh)
    f[ya:yb, xa:xb] = reg*(1 - pa) + p*pa
    return f


def render(kind):
    dur = T1 - T0
    tmp = os.path.join(OUT, f"{kind}.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", str(T0), "-t", str(dur), "-i", ROOT + "/videos/L03_vnimanie/audio_fixed.flac",
                            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", tmp], stdin=subprocess.PIPE)
    bars = M.Bars(BARS) if kind == "before" else M.Bars(BARS, box=(880, 330, 1690, 850))
    nar = narrator(dur) if kind == "after" else None
    for i in range(int(dur*FPS)):
        t = i/FPS
        if kind == "before":
            f = bars.frame(t)
        elif kind == "after":
            f = bars.frame(t, base=sheet_base(t, (700, 150, 1780, 1010), "цена прыжка"))
            f = nar.composite(f, t)
        else:
            f = bars.frame(t, base=sheet_base(t, (760, 130, 1810, 1000), "цена прыжка"))
            f = pointer(f, t)
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    return tmp


if __name__ == "__main__":
    for k in sys.argv[1:] or ("before", "after"):
        print(render(k))
