"""Пробы 1, 2, 3, 4, 7 из docs/retention_strategy_0512.md на настоящем L01: «А — как сейчас», «Б — как предлагаю».

    python scripts/retention_probes.py 1|2|3|4|7   (PROBA_SMALL=1 — 720p для проб 1–2); файлы — рядом со скриптом."""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ROOT = "/home/user/generator_stickman"
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import long_fx  # noqa: E402
import long_motion as M  # noqa: E402
import long_polish as P  # noqa: E402

VD = os.path.join(ROOT, "videos", "L01_potom")
FIN = os.path.join(VD, "final.mp4")
VOICE = os.path.join(VD, "temp_render", "voice_processed.wav")
OUT = os.environ.get("PROBA_OUT") or os.path.dirname(os.path.abspath(__file__))
FPS, SR = 24, 48000
W, H = (1280, 720) if os.environ.get("PROBA_SMALL") else (1920, 1080)   # пробы 1–2 без эффектов — 720p, память
SFX = os.path.join(ROOT, "assets", "sfx", "reels")
LIB = json.load(open(os.path.join(SFX, "library.json"), encoding="utf-8"))


def run(cmd):
    subprocess.run(cmd, check=True)


def frames(t0, t1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", FIN, "-t", str(t1 - t0), "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def audio(path, t0, t1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-i", path, "-t", str(t1 - t0), "-vn", "-f", "f32le",
                          "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def write(path, fr, au):
    tv, ta = path + ".v.mp4", path + ".a.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
                          str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
                          tv], stdin=subprocess.PIPE)
    for f in fr:
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()
    import wave
    with wave.open(ta, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(au, -1, 1)*32767).astype(np.int16).tobytes())
    run(["ffmpeg", "-v", "error", "-y", "-i", tv, "-i", ta, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", path])
    os.remove(tv)
    os.remove(ta)


def title(text, sub, sec=1.6):
    f = M.paper()
    g = P.glyph(text, 110)
    f = long_fx._paste(f, g, W/2, H*0.42)
    f = P.hand(f, sub, W/2, H*0.62, 72, anchor="mm")
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    n = int(sec*FPS)
    return [f]*n, np.zeros((int(sec*SR), 2), np.float32)


def sound(name, db=-10):
    x = P.load_sound(os.path.join(SFX, LIB[name]["file"]))
    return P.fade_edges(x)*10**(db/20), LIB[name]["peak_sec"]


def add(au, x, t_peak, peak):
    i0 = max(0, int((t_peak - peak)*SR))
    j = min(len(au), i0 + len(x))
    au[i0:j] += x[:j - i0]


def silences(t0, t1, min_sec=0.35, thr_db=-45):
    v = audio(VOICE, t0, t1).mean(1)
    hop = SR//100
    e = np.array([np.sqrt((v[i:i + hop]**2).mean()) for i in range(0, len(v) - hop, hop)])
    db = 20*np.log10(e + 1e-9)
    sil = db < thr_db + 20*np.log10(np.abs(v).max() + 1e-9)       # порог от пика голоса куска
    out, c = [], 0
    for i, x in enumerate(list(sil) + [False]):
        if x:
            c += 1
        else:
            if c/100 >= min_sec:
                out.append(((i - c)/100, i/100))
            c = 0
    return out


def tighten(fr, au, t0, t1, keep=0.28):
    """Паузы голоса ≥ 0,35 с сжимаются до keep: середина паузы вырезается из картинки и звука (стык 10 мс)."""
    sil = silences(t0, t1)
    cuts = [(a + keep/2, b - keep/2) for a, b in sil if b - a > keep + 0.05]
    kv = np.ones(len(fr), bool)
    ka = np.ones(len(au), bool)
    for a, b in cuts:
        kv[int(round(a*FPS)):int(round(b*FPS))] = False
        ka[int(a*SR):int(b*SR)] = False
    au2 = au[ka]
    edges = np.where(np.diff(ka.astype(int)) != 0)[0]
    removed = sum(b - a for a, b in cuts)
    out_au = au2.copy()
    pos = 0
    for a, b in cuts:                                              # микрозатухание на каждом стыке
        k = int(a*SR) - pos
        pos += int(b*SR) - int(a*SR)
        r = int(0.01*SR)
        if r < k < len(out_au) - r:
            out_au[k - r:k] *= np.linspace(1, 0, r)[:, None]
            out_au[k:k + r] *= np.linspace(0, 1, r)[:, None]
    del edges
    return [f for f, k in zip(fr, kv) if k], out_au, removed, len(cuts)


def gain_voice(t0, t1):
    a = audio(FIN, t0, t1).mean(1)
    v = audio(VOICE, t0, t1).mean(1)
    n = min(len(a), len(v))
    return float((a[:n]*v[:n]).sum()/((v[:n]**2).sum() + 1e-9))


def concat(parts, out):
    fr, au = [], []
    for f, a in parts:
        fr += list(f)
        au.append(a[:int(len(f)/FPS*SR)] if len(a) >= int(len(f)/FPS*SR) else
                  np.vstack([a, np.zeros((int(len(f)/FPS*SR) - len(a), 2), np.float32)]))
    write(out, fr, np.vstack(au))
    print("готово:", out)


# ---------------------------------------------------------------- 1. паузы

def proba1():
    t0, t1 = 0.0, 31.0
    fr, au = frames(t0, t1), audio(FIN, t0, t1)
    fb, ab, rem, n = tighten(fr, au, t0, t1)
    print(f"1: вырезано {rem:.1f} с тишины в {n} паузах")
    concat([title("1. Паузы", "А — как сейчас"), (fr, au),
            title("1. Паузы", f"Б — паузы короче (−{rem:.1f} с)"), (fb, ab)], os.path.join(OUT, "proba_1_pauzy.mp4"))


# ---------------------------------------------------------------- 2. темп голоса

def speed(path_in_t0, t1, k, tight=False):
    t0 = path_in_t0
    fr, au = frames(t0, t1), audio(FIN, t0, t1)
    if tight:
        fr, au, _, _ = tighten(fr, au, t0, t1)
    tmp = os.path.join(OUT, f"_sp_{k}_{int(tight)}.mp4")
    write(tmp, fr, au)
    o2 = tmp + ".x.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-filter_complex",
         f"[0:v]setpts=PTS/{k},fps={FPS}[v];[0:a]atempo={k}[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
         "-preset", "fast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", o2])
    f2 = frames_of(o2)
    a2 = audio(o2, 0, 999)
    os.remove(tmp)
    os.remove(o2)
    return f2, a2


def frames_of(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def proba2():
    t0, t1 = 0.0, 19.3
    parts = [title("2. Темп голоса", "А — как сейчас (146 слов/мин)"), (frames(t0, t1), audio(FIN, t0, t1))]
    for k, sub in ((1.06, "Б1 — быстрее на 6 %"), (1.10, "Б2 — быстрее на 10 %")):
        parts += [title("2. Темп голоса", sub), speed(t0, t1, k)]
    parts += [title("2. Темп голоса", "Б3 — короткие паузы + быстрее на 6 %"), speed(t0, t1, 1.06, tight=True)]
    concat(parts, os.path.join(OUT, "proba_2_temp.mp4"))


# ---------------------------------------------------------------- 3. пик в середине (ломка ритма)

def proba3():
    t0, t1 = 199.0, 219.0
    fr, au = frames(t0, t1), audio(FIN, t0, t1)
    tk, te = 210.25, 213.44                       # «кому-то» … «тобой.» (разметка голоса на шкале final)
    g = gain_voice(t0, t1)
    v = audio(VOICE, t0, t1)*g
    a0, a1 = tk - 0.45, te + 0.25                 # музыка и звуки уходят за 0,45 с до слова — остаётся только голос
    au_b = au.copy()
    i0, i1 = int((a0 - t0)*SR), int((a1 - t0)*SR)
    r = int(0.06*SR)
    env = np.ones(i1 - i0, np.float32)
    env[:r] = np.linspace(1, 0, r)
    env[-r:] = np.linspace(0, 1, r)
    au_b[i0:i1] = au[i0:i1]*env[:, None] + v[i0:i1]*(1 - env[:, None])
    x, pk = sound("swoosh_deep", -11)
    add(au_b, x, a1 - t0, pk)
    word = M.BoldWords("кому-то", W/2, H/2, [tk - t0], size=230, style="focus")
    fb = []
    for i, f in enumerate(fr):
        t = t0 + i/FPS
        if tk - 0.05 <= t < a1:
            u = (t - tk)/(a1 - tk)
            g2 = word.composite(M.paper(), t - t0)
            s = 1 + 0.07*u                                       # медленный наезд на одно слово
            Mt = cv2.getRotationMatrix2D((W/2, H/2), 0, s)
            fb.append(cv2.warpAffine(g2, Mt, (W, H), borderMode=cv2.BORDER_REFLECT))
        else:
            fb.append(f)
    concat([title("3. Пик в середине", "А — как сейчас"), (fr, au),
            title("3. Пик в середине", "Б — тишина, одно слово, медленный наезд"), (fb, au_b)],
           os.path.join(OUT, "proba_3_pik.mp4"))


# ---------------------------------------------------------------- 4. карточка вместо голого листа

def paper_share(f):
    return (np.abs(f.astype(int) - np.array([250, 247, 240])).max(2) < 14).mean()


def proba4():
    t0, t1 = 183.6, 193.6
    fr, au = frames(t0, t1), audio(FIN, t0, t1)
    blank = [paper_share(cv2.resize(f, (320, 180))) > 0.8 for f in fr]
    runs, st = [], None
    for i, b in enumerate(blank + [False]):           # самый длинный сплошной отрезок голого листа
        if b and st is None:
            st = i
        elif not b and st is not None:
            runs.append((i - st, st, i))
            st = None
    _, s0, s1 = max(runs)
    bg0 = fr[s0 - 1].astype(np.float32)
    bgb = cv2.GaussianBlur(bg0, (0, 0), 7)*0.86 + 0.14*240
    cw, ch = int(W*0.60), int(H*0.60)
    cx, cy = W*0.63, H*0.5
    fb = []
    n = s1 - s0
    for i, f in enumerate(fr):
        if not s0 <= i < s1:
            fb.append(f)
            continue
        k = i - s0
        u = k/max(1, n - 1)
        Mt = cv2.getRotationMatrix2D((W/2, H/2), 0, 1 + 0.03*u)
        bg = cv2.warpAffine(bgb, Mt, (W, H), borderMode=cv2.BORDER_REFLECT)
        card = cv2.resize(f.astype(np.float32), (cw, ch), interpolation=cv2.INTER_AREA)
        vin = P.back_out(min(1.0, k/(0.28*FPS)), 1.6)
        vout = P.ease_io(max(0.0, (k - (n - 0.22*FPS))/(0.22*FPS)))
        y = cy + (1 - vin)*H*0.7 + vout*H*0.8
        rot = -1.6*(1 - vin) - 1.2
        img = np.zeros((ch + 40, cw + 40, 3), np.float32)
        img[20:-20, 20:-20] = card
        a = np.zeros(img.shape[:2], np.float32)
        a[20:-20, 20:-20] = 1
        M.ink_line(img, M.rrect(20, 20, cw + 20, ch + 20, 6), 3 + k//2, thick=6, closed=True, amp=1.0)
        R = cv2.getRotationMatrix2D((img.shape[1]/2, img.shape[0]/2), rot, 1.0)
        R[0, 2] += cx - img.shape[1]/2
        R[1, 2] += y - img.shape[0]/2
        ci = cv2.warpAffine(img, R, (W, H))
        ca = cv2.warpAffine(a, R, (W, H))
        sh = cv2.GaussianBlur(np.roll(np.roll(ca, 30, 0), 18, 1), (0, 0), 38)*0.28
        out = bg*(1 - sh[..., None])
        fb.append(P.over(out, ci, ca))
    x, pk = sound("swoosh", -13)
    au_b = au.copy()
    add(au_b, x, (s0 + 0.2*FPS)/FPS, pk)
    print(f"4: голый лист {s0/FPS + t0:.2f}–{s1/FPS + t0:.2f} с")
    concat([title("4. Голый лист", "А — как сейчас"), (fr, au),
            title("4. Карточка поверх сцены", "Б — кот остаётся в кадре"), (fb, au_b)],
           os.path.join(OUT, "proba_4_kartochka.mp4"))


# ---------------------------------------------------------------- 7. скачок яркости

def proba7(tc_guess=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", FIN, "-vf", "fps=24,scale=96:54,format=gray", "-f", "rawvideo",
                          "-"], capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96).astype(np.float32)
    m = g.mean((1, 2))
    d = np.abs(np.diff(g, axis=0)).mean((1, 2))
    cand = [i for i in np.where(d > 20)[0] if abs(m[i + 1] - m[i]) > 55 and 240 < i/24 < 400]
    i = cand[0]
    tc = (i + 1)/FPS
    t0, t1 = tc - 4.0, tc + 4.0
    fr, au = frames(t0, t1), audio(FIN, t0, t1)
    ic = int(round((tc - t0)*FPS))
    half = int(P.INK_SEC*FPS/2)
    A_last, B_first = fr[ic - 1].astype(np.float32), fr[ic].astype(np.float32)
    fb = []
    for k, f in enumerate(fr):
        if ic - half <= k < ic + half:
            u = (k - (ic - half) + 0.5)/(2*half)
            A = f.astype(np.float32) if k < ic else A_last
            B = B_first if k < ic else f.astype(np.float32)
            fb.append(P.ink_blot(A, B, u, center=(W*0.5, H*0.45)))
        else:
            fb.append(f)
    x, pk = sound("swoosh_deep", -11)
    au_b = au.copy()
    add(au_b, x, tc - t0, pk)
    print(f"7: склейка {tc:.2f} с, скачок яркости {abs(m[i + 1] - m[i]):.0f}")
    concat([title("7. Скачок яркости", "А — как сейчас: резкая склейка"), (fr, au),
            title("7. Скачок яркости", "Б — переход кляксой со звуком"), (fb, au_b)],
           os.path.join(OUT, "proba_7_skachok.mp4"))


if __name__ == "__main__":
    {"1": proba1, "2": proba2, "3": proba3, "4": proba4, "7": proba7}[sys.argv[1]]()
