#!/usr/bin/env python3
"""Пробник 04.12 для владельца: все новые переходы и рисованные анимации `long_motion` на рисунках L01, ~31 с.
Внизу слева мелкая служебная подпись — какой приём сейчас (только в пробнике).

    python scripts/motion_demo.py [out.mp4]
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import long_motion as M  # noqa: E402

ROOT = os.path.dirname(HERE)
FPS = 30
W, H = M.W, M.H
FR = os.path.join(ROOT, "videos", "L01_potom", "frames")
_PIC = {}


def pic(n):
    if n not in _PIC:
        im = cv2.cvtColor(cv2.imread(os.path.join(FR, f"{n:03d}.png")), cv2.COLOR_BGR2RGB).astype(np.float32)
        h, w = im.shape[:2]
        k = W/w
        im = cv2.resize(im, (W, int(h*k)), interpolation=cv2.INTER_CUBIC)
        y = (im.shape[0] - H)//2
        _PIC[n] = im[y:y + H]
    return _PIC[n]


def drift(f, u, z=0.045, dx=0.0):
    s = 1 + z*u
    Mt = cv2.getRotationMatrix2D((W/2 + dx, H/2), 0, s)
    return cv2.warpAffine(f, Mt, (W, H), borderMode=cv2.BORDER_REFLECT)


# --------------------------------------------------------------------------- сцены (t — секунды от начала сцены)

T1 = M.BoldWords("Сколько лет ты ждёшь?", W/2, 110, [0.15, 0.4, 0.62, 0.85], size=104, style="focus")


def s_calendar(t):
    return T1.composite(drift(pic(1), t/3.2), t)


BAT = M.Battery(cy=H*0.55, t_draw=-0.25,
                fills=[(0.55 + 0.13*i, "orange") for i in range(4)] + [(2.3 + 0.12*i, "green") for i in range(6)])
T2a = M.BoldWords("40%", W/2, 210, [0.7], size=150, style="pop")
T2b = M.BoldWords("ещё 60% внутри", W/2, 900, [2.3, 2.55, 2.85], size=104, style="focus")


def s_battery(t):
    f = BAT.frame(t)
    f = T2a.composite(f, t)
    return T2b.composite(f, t)


T3 = M.BoldWords("и это не лень", W/2, 110, [0.35, 0.55, 0.75, 0.95], size=110, style="pop")


def s_sad(t):
    return T3.composite(drift(pic(18), t/3.2, dx=-60), t)


PEO = M.People(rows=7, cols=13, cy=H*0.56, cell=92, t_in=0.15, t_fill=1.4, fill_sec=1.9, special=7*13 - 4)
T4 = M.BoldWords("1 из 100", W/2, 92, [0.5, 0.72, 0.9], size=112, style="drop")


def s_people(t):
    return T4.composite(PEO.frame(t), t)


GR = M.Graph(box=(330, 210, 1640, 900), t_axes=-0.6, curves=[
    {"pts": [(0, 0.88), (0.28, 0.86), (0.36, 0.2), (1, 0.12)], "tone": "red", "t0": 0.7, "t1": 2.0,
     "label": "желание", "at": (0.42, 0.33)},
    {"pts": [(0, 0.66), (0.45, 0.62), (0.78, 0.46), (1, 0.14)], "tone": "blue", "t0": 2.3, "t1": 3.7,
     "label": "силы", "at": (0.56, 0.72)}])
T5 = M.BoldWords("Желание сдаётся первым", W/2, 100, [0.2, 0.5, 0.8], size=96, style="focus")


def s_graph(t):
    return T5.composite(GR.frame(t), t)


MET = M.Meter(box=(1240, 135, 1860, 192), hits=[1.3, 2.0, 2.7], steps=[0.66, 0.33, 0.04], t_in=0.3)
T6 = M.BoldWords("страх", 1550, 60, [0.35], size=100, style="pop")


def s_meter(t):
    f = drift(pic(45), t/4.0)
    f = MET.frame(t, f)
    return T6.composite(f, t)


T7 = M.BoldWords("всего 2 минуты", W/2, 110, [0.3, 0.55, 0.8], size=110, style="drop")


def s_hourglass(t):
    return T7.composite(drift(pic(47), t/3.0, dx=80), t)


T8 = M.BoldWords("Начни сегодня", W/2, 110, [0.5, 0.8], size=116, style="focus", t_out=2.6)


def s_golden(t):
    return T8.composite(drift(pic(54), t/3.0), t)


# (начало, конец, сцена, переход в следующую, параметры, служебная подпись)
SCENES = [
    (0.0, 2.8, s_calendar, "push", {"direction": "up"}, "жирный по словам: из расфокуса"),
    (2.8, 7.6, s_battery, "slash", {"angle": 62}, "батарейка: деления по одному + счётчик"),
    (7.6, 10.6, s_sad, "push", {"direction": "left", "tilt": 3.5}, "жирный по словам: выпрыгивает"),
    (10.6, 15.4, s_people, "iris", {"center": None}, "люди закрашиваются волной, котик — один из ста"),
    (15.4, 21.0, s_graph, "split", {"x": W*0.5}, "график ведёт перо, подписи от руки"),
    (21.0, 25.0, s_meter, "defocus", {}, "шкала убывает ударами: вспышка, лучи, встряска"),
    (25.0, 28.0, s_hourglass, "paper", {}, "жирный по словам: падает сверху"),
    (28.0, 31.0, s_golden, None, {}, "конец"),
]
TR_NAME = {"push": "переход: толчок", "slash": "переход: косая шторка", "iris": "переход: круг из точки (котик)",
           "split": "переход: две линии расходятся", "defocus": "переход: расфокус", "paper": "переход: в бумагу пятнами"}


def label(f, text):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    x0, y0 = 24, H - 56
    tw = d.textlength(text, font=font)
    d.rectangle([x0 - 10, y0 - 8, x0 + tw + 10, y0 + 36], fill=(255, 255, 255))
    d.text((x0, y0), text, font=font, fill=(90, 90, 90))
    return np.asarray(im)


def frame_at(t):
    for i, (t0, t1, *_) in enumerate(SCENES):
        if t0 <= t < t1 or i == len(SCENES) - 1:
            break
    t0, t1, fn, tr, kw, name = SCENES[i]
    prev = SCENES[i - 1] if i > 0 else None
    if prev and prev[3] and t < t0 + M.TRANSITION_SEC[prev[3]]:
        p0, p1, pfn, ptr, pkw, _ = prev
        u = (t - t0)/M.TRANSITION_SEC[ptr]
        A = pfn(t - p0)
        B = fn(t - t0)
        kw2 = dict(pkw)
        if ptr == "iris" and kw2.get("center") is None:
            kw2["center"] = PEO.pos(PEO.special)
        f = M.transition(ptr, A, B, u, seed=int(t*12), **kw2) if ptr in ("push", "slash", "iris", "split") \
            else M.transition(ptr, A, B, u, **kw2)
        return label(f, TR_NAME[ptr])
    return label(fn(t - t0), name)


SFX = os.path.join(ROOT, "assets", "sfx", "reels")
LIB = json.load(open(os.path.join(SFX, "library.json"), encoding="utf-8"))
# (момент пика, звук, дБ) — ни разу два одинаковых подряд
SOUNDS = [
    (2.8, "riser", -9), (3.35, "keyboard_soft", -12), (5.55, "level_up", -12), (7.75, "fast_whoosh", -10),
    (10.8, "swoosh", -10), (12.1, "typing", -14), (15.6, "swoosh_deep", -10), (16.4, os.path.join("..", "pencil_a.mp3"), -10),
    (18.0, os.path.join("..", "pencil_b.mp3"), -10), (21.2, "fast_whoosh", -10), (22.3, "fast_glitch", -12),
    (23.7, "oof", -8), (25.2, "swoosh", -12), (28.4, "keyboard_soft", -16),
]


def mix_audio(path, dur):
    inputs, chains = [], []
    for k, (t, name, db) in enumerate(SOUNDS):
        if name in LIB:
            fpath, peak = os.path.join(SFX, LIB[name]["file"]), LIB[name]["peak_sec"]
        else:
            fpath, peak = os.path.normpath(os.path.join(SFX, name)), 0.1
        start = max(0.0, t - peak)
        inputs += ["-i", fpath]
        chains.append(f"[{k}:a]volume={db}dB,adelay={int(start*1000)}|{int(start*1000)},apad[a{k}]")
    mix = "".join(f"[a{k}]" for k in range(len(SOUNDS)))
    fc = ";".join(chains) + f";{mix}amix=inputs={len(SOUNDS)}:normalize=0,atrim=0:{dur},alimiter=limit=0.9[out]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]",
                    "-ar", "48000", "-ac", "2", path], check=True)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "motion_demo.mp4"
    dur = SCENES[-1][1]
    tmp_v = out + ".v.mp4"
    tmp_a = out + ".a.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp_v], stdin=subprocess.PIPE)
    n = int(dur*FPS)
    for i in range(n):
        f = frame_at(i/FPS)
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        if i % 90 == 0:
            print(f"{i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    mix_audio(tmp_a, dur)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_v, "-i", tmp_a, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", out], check=True)
    os.remove(tmp_v)
    os.remove(tmp_a)
    print("готово:", out)


if __name__ == "__main__":
    main()
