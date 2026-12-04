#!/usr/bin/env python3
"""Переходы между планами, которым нужны оба кадра сразу (владелец 04.12, по двум образцам): толчок, косая шторка,
круг из точки, две линии, расфокус, уход в бумагу — рисуются long_motion. План edit.json:

    "transition": {"kind": "push" | "slash" | "iris" | "split" | "defocus" | "paper", "why": …,
                   "dir": "up|down|left|right" (push), "tilt": градусы (push), "angle": градусы (slash),
                   "screen": [x, y] (iris: точка на экране 1920×1080, откуда растёт круг; split: x)}

Клипы рисуются по отдельности, поэтому переход кладётся вторым проходом по склеенному видео: на окне d вокруг склейки
(d — long_motion.TRANSITION_SEC) до склейки уходящий кадр живой, а входящий — его первый кадр; после склейки наоборот.
Склейка остаётся на своём кадре (на начале слова). Без таких переходов проход не запускается — видео байт в байт
прежнее."""
import subprocess

import numpy as np

import long_motion as M

KINDS = ("push", "slash", "iris", "split", "defocus", "paper")


def window(kind, tc, fps):
    """(первый кадр, кадр склейки, последний кадр + 1) окна перехода."""
    ic = int(round(tc*fps))
    h = max(2, int(round(M.TRANSITION_SEC[kind]*fps/2)))
    return ic - h, ic, ic + h


def params(tr):
    kw = {}
    k = tr["kind"]
    if k == "push":
        kw["direction"] = tr.get("dir", "left")
        if tr.get("tilt"):
            kw["tilt"] = float(tr["tilt"])
    elif k == "slash":
        kw["angle"] = float(tr.get("angle", 62))
    elif k == "iris":
        kw["center"] = tuple(float(v) for v in (tr.get("screen") or (M.W/2, M.H/2)))
    elif k == "split":
        kw["x"] = float((tr.get("screen") or [M.W/2])[0])
    return kw


def blend(kind, A, B, u, kw, seed=0):
    if kind in ("push", "slash", "iris", "split"):
        return M.transition(kind, A, B, u, seed=seed, **kw)
    return M.transition(kind, A, B, u, **kw)


def apply(src, dst, joints, fps, w=1920, h=1080, crf="16"):
    """joints — [(секунда склейки, transition-словарь)]; видео src -> dst со всеми переходами."""
    wins = []
    for tc, tr in sorted(joints, key=lambda j: j[0]):
        a, ic, b = window(tr["kind"], tc, fps)
        wins.append((a, ic, b, tr, params(tr)))
    reach = max((b - a for a, _, b, _, _ in wins), default=0) + 2
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", crf,
                            "-pix_fmt", "yuv420p", "-r", str(fps), dst], stdin=subprocess.PIPE)
    size = w*h*3
    buf, read, eof, i = {}, 0, False, 0

    def fill(upto):
        nonlocal read, eof
        while not eof and read <= upto:
            raw = dec.stdout.read(size)
            if len(raw) < size:
                eof = True
                break
            buf[read] = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
            read += 1

    while True:
        fill(i + reach)
        if i not in buf:
            break
        f = buf[i]
        for a, ic, b, tr, kw in wins:
            if a <= i < b:
                ia, ib = (i, ic) if i < ic else (ic - 1, i)
                if ia in buf and ib in buf:
                    u = (i - a + 0.5)/(b - a)
                    f = blend(tr["kind"], buf[ia].astype(np.float32), buf[ib].astype(np.float32), u, kw,
                              seed=int(i/max(1, fps/M.BOIL_FPS)))
                    f = np.clip(f, 0, 255).round().astype(np.uint8)
                break
        enc.stdin.write(np.ascontiguousarray(f).tobytes())
        for k in [k for k in buf if k < i - reach]:
            del buf[k]
        i += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    if enc.returncode:
        raise RuntimeError("long_joints: кодирование не удалось")
    return i


def same_in_a_row(kinds):
    """Индексы, где переход повторяет прошлый вид (два одинаковых подряд — нельзя, владелец 04.12: «разнообразные»)."""
    return [k for k in range(1, len(kinds)) if kinds[k] == kinds[k - 1]]


def seconds(kind):
    return M.TRANSITION_SEC[kind]

