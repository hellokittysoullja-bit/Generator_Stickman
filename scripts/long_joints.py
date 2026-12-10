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

POLISH_KINDS = ("ink", "page", "sheet", "ball")   # 05.12, пачка 1 владельца: клякса туши, лист переворачивается,
#                                                   лист пролетает перед камерой, бумажный комок в камеру (long_polish)
KINDS = ("push", "slash", "iris", "split", "defocus", "paper", "zoom") + POLISH_KINDS
FAST_MIN, FAST_MAX = 0.16, 0.9   # 10.12, владелец по образцу: «sec» перехода — быстрые 0,2–0,33 с, как у образца


def _sec(kind):
    if kind in POLISH_KINDS:
        import long_polish as LP
        return {"ink": LP.INK_SEC, "page": LP.TURN_SEC, "sheet": LP.SHEET_SEC, "ball": LP.BALL_SEC}[kind]
    return M.TRANSITION_SEC[kind]


def window(kind, tc, fps, sec=None):
    """(первый кадр, кадр склейки, последний кадр + 1) окна перехода; sec — своя длина (поле "sec" перехода)."""
    ic = int(round(tc*fps))
    h = max(2, int(round((sec or _sec(kind))*fps/2)))
    return ic - h, ic, ic + h


def params(tr):
    kw = {}
    k = tr["kind"]
    if k == "push":
        kw["direction"] = tr.get("dir", "left")
        if tr.get("tilt"):
            kw["tilt"] = float(tr["tilt"])
        if tr.get("sec"):
            kw["sec"] = float(tr["sec"])
    elif k == "zoom":
        kw["center"] = tuple(float(v) for v in (tr.get("screen") or (M.W/2, M.H/2)))
    elif k == "slash":
        kw["angle"] = float(tr.get("angle", 62))
    elif k == "iris":
        kw["center"] = tuple(float(v) for v in (tr.get("screen") or (M.W/2, M.H/2)))
    elif k == "split":
        kw["x"] = float((tr.get("screen") or [M.W/2])[0])
    elif k == "ink":
        kw["center"] = tuple(float(v) for v in (tr.get("screen") or (M.W/2, M.H*0.45)))
    elif k == "sheet":
        kw["direction"] = 1 if tr.get("dir") == "right" else -1
    return kw


def blend(kind, A, B, u, kw, seed=0, fps=24):
    if kind in POLISH_KINDS:
        import long_polish as LP
        fn = {"ink": LP.ink_blot, "page": LP.page_turn, "sheet": LP.sheet_pass, "ball": LP.ball_throw}[kind]
        return fn(A, B, u, **kw)
    if kind == "push":                                   # смаз толчка — по скорости за кадр ЭТОГО ролика (аудит 05.12:
        return M.transition(kind, A, B, u, seed=seed, fps=fps, **kw)   # по умолчанию 30 к/с, смаз на 20 % короче)
    if kind in ("slash", "iris", "split", "zoom"):
        return M.transition(kind, A, B, u, seed=seed, **kw)
    return M.transition(kind, A, B, u, **kw)


def fit_windows(wins, n_frames=None):
    """Окна соседних переходов не налезают друг на друга: граница — посередине между склейками (аудит 05.12: второй
    переход терял первую половину и начинался с u > 0,5 — скачок). Окно у начала и конца видео обрезается краем."""
    out = [list(w) for w in wins]
    for p, q in zip(out, out[1:]):
        if p[2] > q[0]:
            mid = (p[1] + q[1]) // 2
            p[2] = max(p[1] + 1, mid)
            q[0] = min(q[1] - 1, mid)
    for w in out:
        w[0] = max(w[0], 1)                              # кадру до склейки нужен кадр ic−1 — у кадра 0 его нет
        if n_frames is not None:
            w[2] = min(w[2], n_frames)
    return [tuple(w) for w in out]


def apply(src, dst, joints, fps, w=1920, h=1080, crf="16"):
    """joints — [(секунда склейки, transition-словарь)]; видео src -> dst со всеми переходами."""
    wins = []
    for tc, tr in sorted(joints, key=lambda j: j[0]):
        a, ic, b = window(tr["kind"], tc, fps, tr.get("sec"))
        wins.append((a, ic, b, tr, params(tr)))
    wins = fit_windows(wins)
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
                              seed=int(i/max(1, fps/M.BOIL_FPS)), fps=fps)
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
    if dec.returncode:                                   # чтение оборвалось — видео вышло бы короче без ошибки (аудит 05.12)
        raise RuntimeError("long_joints: исходное видео не прочиталось до конца")
    return i


def same_in_a_row(kinds):
    """Индексы, где переход повторяет прошлый вид (два одинаковых подряд — нельзя, владелец 04.12: «разнообразные»)."""
    return [k for k in range(1, len(kinds)) if kinds[k] == kinds[k - 1]]


def seconds(kind):
    return _sec(kind)

