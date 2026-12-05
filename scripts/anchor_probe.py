#!/usr/bin/env python3
"""Проба владельцу 05.12 (его «туман: смотришь, а главное не закрепляется»): А — вывод пункта надписью сверху в
разных стилях, Б — на выводе один спокойный план без склеек и пауза 1 с после него. Только проба: ролик и сборка
не меняются.

    python scripts/anchor_probe.py videos/L01_potom OUT.mp4

Кусок L01: конец третьего пункта (ph41 «Сказать потом…» → ph42 «Поэтому потом и не наступает…» → начало ph43).
Сначала «было» (как в ролике), потом четыре «стало» — один и тот же кусок, разный стиль надписи."""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_clip  # noqa: E402
import long_edit  # noqa: E402

W, H, FPS = 1920, 1080, 24
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONEST = os.path.join(ROOT, "assets/fonts/reels/Onest[wght].ttf")
CAVEAT = os.path.join(ROOT, "assets/fonts/Caveat-Variable.ttf")
CREAM = (250, 247, 240)
GRAPHITE = (18, 18, 20)
TEXT = "Откладываем не дело, а чувство"

A0, CTX0, K0, K1, END = 277.1, 294.0, 298.6, 305.6, 311.5   # секунды готового ролика
PAUSE = 1.0                                                  # тишина после вывода (Б)


def font(path, size, wght):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def frames(src, t0, t1):
    n = int(round((t1 - t0)*FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{t1 - t0:.3f}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-r", str(FPS), "-"], stdout=subprocess.PIPE)
    for _ in range(n):
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.stdout.close()
    p.wait()


def ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u)**3


def back(u, s=1.7):
    u = min(1.0, max(0.0, u)) - 1
    return 1 + (s + 1)*u**3 + s*u**2


# ---------- Б: спокойный план — весь рисунок, медленный наезд к коту, без склеек ----------
class Calm:
    def __init__(self, vd, work, grade):
        fr = frame_clip.prepare(os.path.join(vd, "frames/043.png"), [], [], work)
        self.world = fr["world"].astype(np.float32)
        self.grade = grade
        self.dur = K1 - K0 + PAUSE

    def frame(self, t):
        h, w = self.world.shape[:2]
        z = 1.0 + 0.045*(t/self.dur)                       # постоянная скорость, без «насоса»
        cw, ch = w/z, h/z
        cx, cy = w*0.47, h*0.52
        x0 = float(np.clip(cx - cw/2, 0, w - cw))
        y0 = float(np.clip(cy - ch/2, 0, h - ch))
        M = np.float32([[W/cw, 0, -x0*W/cw], [0, H/ch, -y0*H/ch]])
        import cv2
        f = cv2.warpAffine(self.world, M, (W, H), flags=cv2.INTER_AREA)
        f = long_edit.vignette(f, {"vignette": 0.07, "t0": -10.0}, t, W, H)
        return long_edit.grade(f, self.grade).astype(np.uint8)


# ---------- А: надпись-вывод сверху, четыре стиля ----------
def text_layer(txt, fnt, fill, stroke=0, stroke_fill=(0, 0, 0)):
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=fnt, stroke_width=stroke)
    im = Image.new("RGBA", (x1 - x0 + 40, y1 - y0 + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - x0, 20 - y0), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def shadow(im, r=10, a=0.35, dy=6):
    al = im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v*a))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(al)
    out = Image.new("RGBA", (im.width, im.height + dy), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, dy))
    out.alpha_composite(im, (0, 0))
    return out


def paste(f, im, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01:
        return f
    if abs(scale - 1) > 1e-3 or abs(rot) > 1e-3:
        im = im.resize((max(1, int(im.width*scale)), max(1, int(im.height*scale))), Image.LANCZOS)
        if abs(rot) > 1e-3:
            im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda v: int(v*alpha))
        im = im.copy()
        im.putalpha(a)
    base = Image.fromarray(f).convert("RGBA")
    base.alpha_composite(im, (int(cx - im.width/2), int(cy - im.height/2)))
    return np.asarray(base.convert("RGB"))


class Anchor:
    """Надпись встаёт в начале вывода (t_in), держится до конца паузы, уходит; «закреп» уезжает в угол и остаётся."""
    TOP = 92

    def __init__(self, style):
        self.style = style
        self.t_in, self.t_out = 0.35, K1 - K0 + PAUSE - 0.05
        if style == "bold":
            fnt = font(ONEST, 92, 900)
            self.words = [shadow(text_layer(w, fnt, (255, 255, 255), 6)) for w in TEXT.split()]
            self.space = -40 + 24                        # у слоя слова поля по 20 px — промежуток 24 px
        elif style == "strip":
            fnt = font(CAVEAT, 104, 700)
            t = text_layer(TEXT, fnt, GRAPHITE)
            self.img = shadow(self._strip(t), 12, 0.3, 8)
        elif style == "marker":
            fnt = font(ONEST, 92, 800)
            self.txt = text_layer(TEXT, fnt, GRAPHITE)
        elif style == "pin":
            fnt = font(ONEST, 92, 900)
            self.big = shadow(text_layer(TEXT, fnt, (255, 255, 255), 6))
            note = text_layer(TEXT, font(CAVEAT, 64, 700), GRAPHITE)
            self.note = shadow(self._strip(note, pad=26, tape=False, pin=True), 8, 0.3, 5)
            self.pin_x = 36 + self.note.width/2              # закреп целиком в кадре, у левого края

    def _strip(self, t, pad=40, tape=True, pin=False):
        w, h = t.width + pad*2, t.height + pad
        rng = np.random.default_rng(3)
        im = Image.new("RGBA", (w, h + 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        top = [(x, 15 + rng.uniform(-3, 3)) for x in np.linspace(0, w, 40)]
        bot = [(x, h + 15 + rng.uniform(-4, 4)) for x in np.linspace(w, 0, 40)]
        d.polygon(top + bot, fill=(253, 251, 246, 255))
        im.alpha_composite(t, (pad, 15 + pad//2 - 20 + 20))
        if tape:
            for x in (40, w - 150):
                tp = Image.new("RGBA", (110, 38), (236, 224, 190, 170))
                im.alpha_composite(tp.rotate(rng.uniform(-8, 8), expand=True), (x, 0))
        if pin:
            d.ellipse((w/2 - 13, 4, w/2 + 13, 30), fill=(214, 88, 64, 255), outline=(120, 40, 30, 255), width=2)
        return im

    def apply(self, f, t, tail=False):
        """t — от начала вывода; tail=True — кадры после спокойного плана (виден только закреп)."""
        s = self.style
        if tail:
            return paste(f, self.note, self.pin_x, 70, 1.0) if s == "pin" else f
        if t < self.t_in:
            return f
        u = t - self.t_in
        out_a = 1.0 - ease((t - self.t_out)/0.25) if t > self.t_out else 1.0
        if s == "bold":                                  # слова встают по одному, «поп»
            ws = self.words
            tot = sum(w.width for w in ws) + self.space*(len(ws) - 1)
            x = W/2 - tot/2
            for i, w in enumerate(ws):
                k = (u - i*0.13)/0.22
                if k > 0:
                    sc = 1.25 - 0.25*back(k)
                    f = paste(f, w, x + w.width/2, self.TOP, sc, min(1, k*2)*out_a)
                x += w.width + self.space
            return f
        if s == "strip":                                 # полоска бумаги шлёпается сверху
            k = u/0.24
            return paste(f, self.img, W/2, self.TOP + 10 - 40*(1 - back(k)), 1.12 - 0.12*back(k),
                         min(1, k*3)*out_a, rot=-1.2)
        if s == "marker":                                # текст, затем маркер проводит слева направо
            tx = self.txt
            hl = Image.new("RGBA", tx.size, (0, 0, 0, 0))
            k = ease((u - 0.25)/0.5)
            if k > 0:
                d = ImageDraw.Draw(hl)
                x1 = 10 + (tx.width - 20)*k
                d.rounded_rectangle((10, tx.height*0.30, x1, tx.height*0.86), 14, fill=(255, 214, 77, 215))
            comp = Image.new("RGBA", tx.size, (0, 0, 0, 0))
            comp.alpha_composite(hl)
            comp.alpha_composite(tx)
            return paste(f, comp, W/2, self.TOP, 1.0, min(1, u/0.18)*out_a)
        if s == "pin":                                   # крупно, потом уезжает закрепом в угол и остаётся
            t_go = K1 - K0 - 0.2
            if t < t_go:
                k = u/0.22
                return paste(f, self.big, W/2, self.TOP, 1.2 - 0.2*back(k), min(1, k*2))
            g = ease((t - t_go)/0.45)
            if g < 1:
                f = paste(f, self.big, W/2 + (self.pin_x - W/2)*g, self.TOP - 22*g, 1 - 0.55*g, 1 - g)
            return paste(f, self.note, W/2 + (self.pin_x - W/2)*g, self.TOP - 22*g, 0.55 + 0.45*g, g)
        return f


def title(txt, sub, dur=1.4):
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    f1, f2 = font(ONEST, 120, 900), font(ONEST, 52, 600)
    d.text((W/2, H/2 - 40), txt, font=f1, fill=GRAPHITE, anchor="mm")
    d.text((W/2, H/2 + 70), sub, font=f2, fill=(90, 90, 96), anchor="mm")
    a = np.asarray(im)
    return [a]*int(dur*FPS)


def main():
    vd, out = os.path.abspath(sys.argv[1]), sys.argv[2]
    src = os.path.join(vd, "final.mp4")
    work = os.path.join(os.path.dirname(os.path.abspath(out)), "anchor_work")
    os.makedirs(work, exist_ok=True)
    g = (long_edit.look(vd) or {}).get("grade") or {}
    calm = Calm(vd, work, g)
    parts = [("БЫЛО", "как в ролике сейчас", None)] + [
        ("СТАЛО 1 — жирный", "Б: один спокойный план + пауза 1 с; А: слова встают по одному", "bold"),
        ("СТАЛО 2 — от руки на полоске", "Б: один спокойный план + пауза 1 с; А: полоска бумаги с текстом", "strip"),
        ("СТАЛО 3 — маркер", "Б: один спокойный план + пауза 1 с; А: тёмный текст, маркер проводит", "marker"),
        ("СТАЛО 4 — закреп", "Б: один спокойный план + пауза 1 с; А: вывод уезжает в угол и остаётся", "pin")]

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                            os.path.join(work, "v.mp4")], stdin=subprocess.PIPE)
    segs = []                                              # аудио: (файл, от, до) или («sil», dur)

    def put(f):
        enc.stdin.write(np.ascontiguousarray(f, np.uint8).tobytes())

    for name, sub, style in parts:
        for f in title(name, sub):
            put(f)
        segs.append(("sil", 1.4))
        if style is None:
            for f in frames(src, A0, END):
                put(f)
            segs.append((src, A0, END))
            continue
        an = Anchor(style)
        for f in frames(src, CTX0, K0):
            put(f)
        n = int(round((K1 - K0 + PAUSE)*FPS))
        for i in range(n):
            t = i/FPS
            put(an.apply(calm.frame(t), t))
        for f in frames(src, K1, END):
            put(an.apply(f.copy(), 0, tail=True))
        segs += [(src, CTX0, K1), ("sil", PAUSE), (src, K1, END)]
    enc.stdin.close()
    enc.wait()
    # звук: куски голоса готового ролика и тишина
    files = []
    for i, s in enumerate(segs):
        p = os.path.join(work, f"a{i:02d}.wav")
        if s[0] == "sil":
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                            "-t", f"{s[1]:.3f}", p], check=True)
        else:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s[1]:.3f}", "-i", s[0], "-t", f"{s[2] - s[1]:.3f}",
                            "-vn", "-ac", "2", "-ar", "48000", p], check=True)
        files.append(p)
    lst = os.path.join(work, "a.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in files))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "pcm_s16le",
                    os.path.join(work, "a.wav")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(work, "v.mp4"), "-i", os.path.join(work, "a.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("Готово:", out)


if __name__ == "__main__":
    main()
