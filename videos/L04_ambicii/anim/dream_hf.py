"""Хук L04, кадр 1 «Амбиций много, а дел ноль? Это не лень.» — движение внутри рисунка (новый рисунок: кот спит на
диване, над ним облако мечты — толстый комикс и очередь за автографом).

С кадра 0 облако мечты уже раздувается и качается (мечта растёт, пока кот лежит): масштаб с 0,86 к 1,02 с торможением,
поверх — дыхание облака и лёгкий крен. На ударный слог «но́ль» облако лопается: за 0,1 с вспухает, тает за 0,26 с, вокруг
вспыхивают штрихи удара тушью — от мечты не остаётся ничего, кот лежит на голом листе («дел ноль»). Камера —
anim.hook_cam(t, hit=…) (влёт правил 28–29; в L04 мягче полем edit.json hook_soft) и короткая тряска на ударе.
Облако вырезано кодом (тушь облака замкнута, заливка дыр, кот вычтен по тёмной шерсти), под ним — бумага, достроенная
cv2.inpaint по ровному листу: облако может и уменьшаться, и исчезать без дыры. Координаты — пиксели рисунка 1531×1027,
в мир кадра переводятся через fr["off"] и масштаб UPSCALE."""
import math
import os
import re

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

import anim

PIVOT = (880, 330)                     # центр облака (рисунок) — вокруг него раздувание
BUBBLES = (430, 285, 560, 435)         # цепочка пузырьков мысли к голове кота
EARS = ([(536, 474), (574, 392), (614, 336), (640, 334), (666, 368), (716, 474)],
        [(362, 525), (392, 432), (478, 444), (505, 525)])
HIT_FRAC = 0.25                        # ударный слог «но́ль» — начало слова
SHAKE_SEC = 2 / 24
POP_SEC, FADE_SEC = 0.10, 0.26
INK = (24, 24, 26)


def _stem(w):
    return re.sub(r"[^а-яё]", "", w.lower())


def _cloud_mask(img):
    """Облако мечты и пузырьки мысли (bool, размер рисунка): тушь в верхней полосе, закрытие и заливка дыр; кот —
    самый большой тёмный кусок, расширенный, — вычитается (ухо касается облака)."""
    L = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)[..., 0]
    ink = (L < 215).astype(np.uint8)
    box = np.zeros_like(ink)
    box[6:455, 400:1360] = 1
    k = cv2.morphologyEx(ink * box, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    m0 = ndimage.binary_fill_holes(k)
    # кот: ниже y 440 — самый большой тёмный кусок; выше — только уши, заданные многоугольниками по сетке рисунка
    # (контур облака прилип к правому уху, и «самый тёмный кусок» забирал его вместе с котом)
    dark = (L < 110).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
    cat = (lab == (np.argmax(st[1:, 4]) + 1))
    cat[:440] = False
    ears = np.zeros_like(dark)
    for poly in EARS:
        cv2.fillPoly(ears, [np.int32(poly)], 1)
    cat = cv2.dilate((cat | (ears > 0)).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    catd = cat
    m = cv2.morphologyEx((m0 & ~catd).astype(np.uint8), cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    cloud = lab == (np.argmax(st[1:, 4]) + 1)
    # край облака у самого уха отрезан вычитанием кота — тушь рядом с облаком (не кот) добирается отдельно
    near = cv2.dilate(cloud.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)
    cloud = cloud | ((L < 200) & near & ~catd & (box > 0))
    x0, y0, x1, y1 = BUBBLES                         # пузырьки — тушь в своей рамке, без кота
    bub = np.zeros_like(cloud)
    sub = ndimage.binary_fill_holes(cv2.dilate(ink[y0:y1, x0:x1], np.ones((5, 5), np.uint8)))
    bub[y0:y1, x0:x1] = sub
    return (cloud | (bub & ~catd)), cat


class Scene:
    def __init__(self, fr, words, scale):
        w = next((w for w in words if _stem(w["word"]).startswith("ноль")), None)
        self.hit = (w["start"] + HIT_FRAC * (w["end"] - w["start"])) if w else 1.9
        self.S = scale
        ox, oy = fr["off"]
        self.ox, self.oy = ox, oy
        cv = fr["canvas"]
        src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frames", "001.png")
        m, cat = _cloud_mask(np.asarray(Image.open(src).convert("RGB")))
        H, W = fr["world"].shape[:2]

        def to_world(b):
            c = np.zeros(cv.shape[:2], np.uint8)
            c[oy:oy + b.shape[0], ox:ox + b.shape[1]] = b.astype(np.uint8) * 255
            return cv2.resize(c, (W, H), interpolation=cv2.INTER_LINEAR)
        mw = cv2.dilate(to_world(m), np.ones((7, 7), np.uint8))
        catw = to_world(cat) > 0
        self.alpha = cv2.GaussianBlur(mw, (0, 0), 1.6).astype(np.float32) / 255.0
        world = fr["world"]
        ys, xs = np.where(mw > 0)
        pad = 40
        y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad)
        x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad)
        bg = world.copy()
        crop = np.ascontiguousarray(world[y0:y1, x0:x1]).astype(np.float32)
        hole = cv2.dilate(mw[y0:y1, x0:x1], np.ones((15, 15), np.uint8))
        hole[catw[y0:y1, x0:x1]] = 0                     # шерсть кота не трогаем: ухо касается облака
        # под облаком — ровный лист: тон бумаги (медиана светлого вокруг) и её же зерно, без размазанной туши
        Lc = cv2.cvtColor(crop.astype(np.uint8), cv2.COLOR_RGB2LAB)[..., 0]
        paper = (hole == 0) & (Lc > 225)
        tone = np.median(crop[paper], axis=0)
        hp = crop - cv2.GaussianBlur(crop, (0, 0), 3)
        sd = float(np.std(hp[paper])) if paper.any() else 1.5
        rng = np.random.default_rng(11)
        noise = cv2.GaussianBlur(rng.normal(0, 1, crop.shape[:2]).astype(np.float32), (0, 0), 0.8)
        noise *= sd / max(1e-6, float(noise.std()))
        fill = tone[None, None, :] + noise[..., None]
        hm = (cv2.GaussianBlur(hole, (0, 0), 2).astype(np.float32) / 255.0)[..., None]
        bg[y0:y1, x0:x1] = np.clip(crop * (1 - hm) + fill * hm, 0, 255).astype(world.dtype)
        self.bg = bg
        self.layer = world.astype(np.float32)
        self.box = (x0, y0, x1, y1)
        self.pivot = ((PIVOT[0] + ox) * scale, (PIVOT[1] + oy) * scale)

    def _cloud(self, t):
        """(масштаб, поворот°, сдвиг y, непрозрачность) облака в момент t."""
        if t < self.hit:
            u = t / max(0.3, self.hit)
            s = 0.86 + 0.16 * anim.EASE_OUT(u) + 0.016 * math.sin(2 * math.pi * 2.4 * t)
            rot = 1.6 * math.sin(2 * math.pi * 1.1 * t + 0.6)
            dy = 0.0
            return s, rot, dy, 1.0
        th = t - self.hit
        s0 = 0.86 + 0.16 + 0.016 * math.sin(2 * math.pi * 2.4 * self.hit)
        s = s0 + 0.08 * anim.EASE_OUT(min(1.0, th / POP_SEC))
        a = 1.0 - anim.EASE_IN(min(1.0, max(0.0, th - 0.04) / FADE_SEC))
        return s, 0.0, 0.0, a

    def frame(self, t, world):
        base = self.bg.astype(np.float32).copy()
        s, rot, dy, a = self._cloud(t)
        if a > 0.01:
            x0, y0, x1, y1 = self.box
            px, py = self.pivot
            M = cv2.getRotationMatrix2D((px, py), rot, s)
            M[1, 2] += dy
            H, W = base.shape[:2]
            lay = cv2.warpAffine(self.layer, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            al = cv2.warpAffine(self.alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            al = (al * a)[..., None]
            base = base * (1 - al) + lay * al
        if t >= self.hit:                                # лопнула: штрихи удара тушью из центра облака
            base = anim.impact_strokes(base, self.pivot, anim.on_twos(t - self.hit), 330 * self.S, 480 * self.S,
                                       n=9, spread=(150, 390), width=11 * self.S, color=INK, life=0.42)
        return np.clip(base, 0, 255).astype(world.dtype)

    def cam(self, t):
        c = anim.hook_cam(t, hit=self.hit)
        th = t - self.hit
        if th >= SHAKE_SEC:                              # кадр отвечает на «но́ль»: тряска гаснет за ~0,15 с
            k = math.exp(-(th - SHAKE_SEC) / 0.12)
            c["dx"] += 9 * k * math.sin(th * 95)
            c["dy"] += 11 * k * math.cos(th * 77)
            c["rot"] += 0.3 * k * math.sin(th * 61)
        return c
