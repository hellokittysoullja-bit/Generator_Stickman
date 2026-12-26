#!/usr/bin/env python3
"""Приёмы монтажа и удержания из списка владельца 05.12 — пачки 1–3 (пробник `scripts/fx_demo.py`).

Всё рисуется тем же способом, что long_motion: тушь, дрожь на двойках, мягкие тона палитры, бумага. Кадр — float32
H×W×3 (0–255). Ни один приём не включается сам: в сборку — только полем по смыслу после «да» владельца (CLAUDE.md,
«ПРАВКИ — ТОЛЬКО С СОГЛАСИЯ»).

Пачка 1 — переходы и полировка: ink_blot (клякса), page_turn (лист переворачивается), sheet_pass (лист пролетает
перед камерой), ball_throw (бумажный комок в камеру), Sticker (большая мягкая тень, смаз на влёте, парит, крошки туши
после удара), FlyWord (слово влетает со смазом), letterbox (киношные полосы), radar_ping (кольца тушью из точки),
pencil_underline / pencil_circle (карандаш под словом на ударении), glyph_colors (молочный + графит вместо белого
и чёрного). Звук: pan_ramp (свист едет за движением), fade_edges (микрозатухание краёв звука).
Пачка 2 — рисунки и текст: FillWord (буквы наливаются белым изнутри), CountUp (перебор цифр и счёт), clock_icon
(иконка в строке), Loupe (лупа), Document (цензура, маркер), Phone (уведомление), Search (строка поиска печатается),
Thermometer, morph (линия перетекает в другую), doodles (линии движения, «?!»), cause_line (связка с бегущей
точкой), hop (соседи подпрыгивают от удара), waveform (голос волной), flicker (быстрая прокрутка рутины).
Пачка 3 — режиссура: freeze_pop (стоп-кадр с вырезкой), grey_freeze (сцена в серый — слом четвёртой стены),
chapter_dots (точки прогресса пунктов), Glass (стакан наполняется фоном), rewind (перемотка назад), lowpass
(звук «из-за стены»)."""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import long_fx
import long_motion as M
from long_motion import INK, PAPER, TONE, H, W, back_out, ease_io, ease_out

BOIL_FPS = M.BOIL_FPS
GRAPHITE = np.float32((18, 18, 20))         # #121214 — вариант обводки вместо чёрного (список 05.12)
MILK = np.float32((244, 244, 240))          # #F4F4F0 — вариант белого


def _boil(t, salt=0):
    return int(t*BOIL_FPS)*7919 + salt


def smoothstep(e0, e1, x):
    u = np.clip((x - e0)/(e1 - e0), 0, 1)
    return u*u*(3 - 2*u)


def _noise(h, w, seed, scale=6):
    """Плавный шум 0..1 малого разрешения, растянутый на h×w."""
    rng = np.random.default_rng(seed)
    g = rng.random((max(2, h//scale), max(2, w//scale))).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 1.2)
    g = (g - g.min())/max(1e-6, g.max() - g.min())
    return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)


def over(f, rgb, a):
    """f ← rgb поверх с альфой a (H×W или H×W×1)."""
    if a.ndim == 2:
        a = a[..., None]
    return f*(1 - a) + rgb*a


# =========================================================================== ПАЧКА 1: переходы

INK_SEC, TURN_SEC, SHEET_SEC, BALL_SEC = 0.70, 0.55, 0.42, 0.62


def _any_size(fn):
    """Переход рисуется в кадре 1920×1080; кадр другого размера (пробник, тест) — туда и обратно."""
    def wrap(A, B, u, **kw):
        h, w = A.shape[:2]
        if (h, w) == (H, W):
            return fn(A, B, u, **kw)
        k = W/w
        if "center" in kw:
            kw = dict(kw, center=(kw["center"][0]*k, kw["center"][1]*k))
        big = fn(cv2.resize(np.float32(A), (W, H)), cv2.resize(np.float32(B), (W, H)), u, **kw)
        return cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)
    wrap.__name__, wrap.__doc__ = fn.__name__, fn.__doc__
    return wrap


@_any_size
def ink_blot(A, B, u, center=(W/2, H/2), seed=3):
    """Новая сцена проступает через растекающиеся пятна туши: край пятна тёмный, как намокшая тушь, внутри — B."""
    s = 4                                                       # маска в 1/4 размера: 0,02 с на кадр
    h, w = H//s, W//s
    rng = np.random.default_rng(seed)
    cx, cy = center[0]/s, center[1]/s
    blobs = [(cx, cy, 1.0, 0.0)] + [(cx + rng.uniform(-0.38, 0.38)*w, cy + rng.uniform(-0.38, 0.38)*h,
                                     rng.uniform(0.45, 0.8), rng.uniform(0.05, 0.3)) for _ in range(6)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    R = math.hypot(w, h)*0.8
    val = np.full((h, w), 9.0, np.float32)
    for bx, by, k, lag in blobs:
        v = max(0.0, (u - lag)/(1 - lag))
        r = max(1e-3, R*k*(0.04 + 0.96*ease_io(v)**1.6))      # растекается видно: медленно, быстрее, дотекает
        val = np.minimum(val, np.hypot(xx - bx, yy - by)/r)
    val = val + (_noise(h, w, seed + 7, 9) - 0.5)*0.26 + (_noise(h, w, seed + 8, 2) - 0.5)*0.12   # рваный край туши
    val = cv2.resize(val, (W, H), interpolation=cv2.INTER_CUBIC)
    ink = 1 - smoothstep(0.95, 1.0, val)                        # фронт туши впереди
    th = 0.86 + 0.14*ease_io(u)                                 # следом проступает новая сцена; полоса туши тает к концу
    rev = 1 - smoothstep(th - 0.05, th, val)
    f = over(A, INK, ink*0.96)
    return over(f, B, rev)


@_any_size
def page_turn(A, B, u):
    """Лист переворачивается от правого края к корешку слева: под ним уже следующая сцена, у края — тень."""
    th = ease_io(u)*math.pi/2
    c = math.cos(th)
    out = B.copy()
    xr = W*c
    if xr > 2:
        lift = 1 + 0.10*math.sin(th)                           # ближний край листа выше — перспектива
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        dst = np.float32([[0, 0], [xr, -H*(lift - 1)/2], [xr, H*(lift + 1)/2], [0, H]])
        Mp = cv2.getPerspectiveTransform(src, dst)
        pg = cv2.warpPerspective(A, Mp, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        m = cv2.warpPerspective(np.ones((H, W), np.float32), Mp, (W, H))
        gx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        shade = 1 - 0.32*math.sin(th)*np.clip(gx*W/max(xr, 1), 0, 1)   # лист темнеет к поднятому краю
        pg = pg*shade[..., None]
        sh = np.clip(1 - (np.arange(W, dtype=np.float32) - xr)/(60 + 160*math.sin(th)), 0, 1)
        sh = (sh*(np.arange(W) > xr))[None, :, None]*0.35*math.sin(th)
        out = out*(1 - sh)                                      # тень листа на следующей сцене
        out = over(out, pg, m)
        M.ink_line(out, [(xr, -H*(lift - 1)/2), (xr, H*(lift + 1)/2)], 7, thick=6, amp=1.2)   # край листа
    return out


def _sheet_img(seed=5):
    w, h = int(W*1.15), int(H*1.5)
    img = np.zeros((h, w, 3), np.float32) + np.float32((253, 251, 246))
    for k in range(9):                                          # бледные строки — читается как лист бумаги
        y = 140 + k*118
        M.ink_line(img, [(90, y), (w - 90, y)], seed + k, thick=3, color=(214, 214, 220), amp=1.2)
    M.ink_line(img, M.rrect(14, 14, w - 14, h - 14, 26), seed, thick=7, closed=True)
    return img


_SHEET = {}


@_any_size
def sheet_pass(A, B, u, direction=-1, tilt=9.0):
    """Крупный размытый лист бумаги пролетает перед камерой и на 2–3 кадра закрывает экран; под ним склейка."""
    if "img" not in _SHEET:
        _SHEET["img"] = _sheet_img()
    sh = _SHEET["img"]
    base = A if u < 0.5 else B
    x = W*(0.5 - direction*1.25) + direction*W*2.5*u           # центр листа: от края до края
    vx = direction*W*2.5/(SHEET_SEC*30)
    Mt = cv2.getRotationMatrix2D((sh.shape[1]/2, sh.shape[0]/2), tilt*(1 - 2*u), 1.0)
    Mt[0, 2] += x - sh.shape[1]/2
    Mt[1, 2] += H/2 - sh.shape[0]/2
    img = cv2.warpAffine(sh, Mt, (W, H), borderValue=(0, 0, 0))
    m = cv2.warpAffine(np.ones(sh.shape[:2], np.float32), Mt, (W, H))
    n = int(min(161, abs(vx)*0.9)) | 1
    if n > 1:                                                   # смаз по скорости — пролёт, а не слайд
        k = np.ones((1, n), np.float32)/n
        img, m = cv2.filter2D(img, -1, k), cv2.filter2D(m, -1, k)
    shadow = cv2.GaussianBlur(np.roll(m, 40, 0), (0, 0), 40)*0.30
    base = base*(1 - shadow[..., None])
    return over(base, img, m)


def _ball_img(r=300, seed=9):
    s = 2*r + 40
    img = np.zeros((s, s, 3), np.float32) + np.float32((248, 246, 240))
    a = np.zeros((s, s), np.float32)
    pts = M.wobble(M.circle_pts(s/2, s/2, r, 40), seed, amp=r*0.06, closed=True)
    cv2.fillPoly(a, [np.int32(pts)], 1.0)
    rng = np.random.default_rng(seed)
    for k in range(14):                                         # складки смятой бумаги
        ang = rng.uniform(0, math.tau)
        L = rng.uniform(0.3, 0.9)*r
        p0 = (s/2 + rng.uniform(-0.5, 0.5)*r, s/2 + rng.uniform(-0.5, 0.5)*r)
        p1 = (p0[0] + L*math.cos(ang), p0[1] + L*math.sin(ang))
        M.ink_line(img, [p0, p1], seed + k, thick=4, color=(120, 118, 124), amp=3)
    M.ink_line(img, pts, seed, thick=8, closed=True, amp=1.2)
    shade = cv2.GaussianBlur(a, (0, 0), r*0.25)
    img = img*(0.82 + 0.18*shade[..., None])
    return img, a


_BALL = {}


@_any_size
def ball_throw(A, B, u):
    """Бумажный комок летит в камеру, закрывает объектив и улетает назад — уже на другой сцене."""
    if "b" not in _BALL:
        _BALL["b"] = _ball_img()
    img, a = _BALL["b"]
    k = 1 - abs(2*u - 1)                                        # 0 → 1 (во весь экран) → 0
    scale = 0.25 + 7.5*k**2.2
    base = A if u < 0.5 else B
    cx, cy = W*(0.52 + 0.06*(1 - k)), H*(0.55 - 0.08*(1 - k))
    Mt = cv2.getRotationMatrix2D((img.shape[1]/2, img.shape[0]/2), 260*u, scale)
    Mt[0, 2] += cx - img.shape[1]/2
    Mt[1, 2] += cy - img.shape[0]/2
    bi = cv2.warpAffine(img, Mt, (W, H), borderValue=(0, 0, 0))
    ba = cv2.warpAffine(a, Mt, (W, H))
    blur = 1 + int(24*k)                                        # близко к объективу — не в фокусе
    if blur > 2:
        bi, ba = cv2.GaussianBlur(bi, (0, 0), blur), cv2.GaussianBlur(ba, (0, 0), blur)
    shadow = cv2.GaussianBlur(np.roll(ba, 30, 0), (0, 0), 30)*0.3
    return over(base*(1 - shadow[..., None]), bi, np.clip(ba, 0, 1))


# =========================================================================== ПАЧКА 1: стикер, слово, полосы, кольца

class Sticker:
    """Вырезка-стикер: влетает со смазом и перелётом, после удара разлетаются крошки туши (вторичное движение),
    потом парит — еле заметное покачивание; под ним крупная мягкая тень (25 %, размытие 40), которая чуть
    отстаёт от стикера."""

    def __init__(self, rgba, cx, cy, height, t_in, side=1, float_amp=7.0):
        import long_stage
        st = long_stage.sticker(rgba)
        k = height/st.shape[0]
        self.img = cv2.resize(st, (int(st.shape[1]*k), int(height)), interpolation=cv2.INTER_AREA)
        self.cx, self.cy, self.t_in, self.side, self.amp = cx, cy, t_in, side, float_amp

    def pose(self, t):
        u = t - self.t_in
        if u < 0:
            return None
        v = min(1.0, u/0.24)
        x = self.cx + self.side*W*0.75*(1 - ease_out(v, 4))
        s = back_out(min(1.0, u/0.30), 2.2) if u < 0.30 else 1.0
        fl = max(0.0, u - 0.3)
        y = self.cy + self.amp*math.sin(fl*2*math.pi/2.6)
        rot = 0.9*math.sin(fl*2*math.pi/3.4 + 0.7) + self.side*6*(1 - ease_out(v, 3))
        vx = self.side*W*0.75*4*(1 - v)**3/0.24/30 if v < 1 else 0.0
        return x, y, max(0.05, s), rot, vx, u

    def composite(self, f, t):
        p = self.pose(t)
        if p is None:
            return f
        x, y, s, rot, vx, u = p
        h, w = self.img.shape[:2]
        Mt = cv2.getRotationMatrix2D((w/2, h/2), rot, s)
        Mt[0, 2] += x - w/2
        Mt[1, 2] += y - h/2
        rgb = cv2.warpAffine(self.img[..., :3], Mt, (W, H), borderValue=(0, 0, 0))
        a = cv2.warpAffine(self.img[..., 3]/255.0, Mt, (W, H))
        n = int(min(121, abs(vx)*0.8)) | 1
        if n > 1:
            kk = np.ones((1, n), np.float32)/n
            rgb, a = cv2.filter2D(rgb, -1, kk), cv2.filter2D(a, -1, kk)
        lag = 6*math.sin(max(0.0, u - 0.3)*2*math.pi/2.6 - 0.6)      # тень отстаёт — объём, а не наклейка
        sh = cv2.GaussianBlur(np.roll(np.roll(a, 26 + int(lag), 0), 18, 1), (0, 0), 40)*0.25
        f = f*(1 - sh[..., None])
        f = over(f, rgb, a)
        if 0.22 < u < 0.75:                                    # крошки туши от удара
            rng = np.random.default_rng(17)
            for _k in range(9):
                ang = rng.uniform(math.pi*0.9, math.pi*2.1)
                sp = rng.uniform(140, 320)
                tt = u - 0.22
                px = x + math.cos(ang)*(w*s*0.42 + sp*tt)
                py = y + h*s*0.38 + math.sin(ang)*sp*tt*0.5 + 300*tt*tt
                rr = max(1.0, rng.uniform(3, 7)*(1 - tt/0.53))
                cv2.circle(f, (int(px*4), int(py*4)), int(rr*4), tuple(float(c) for c in INK), -1, cv2.LINE_AA,
                           shift=2)
        return f


def recolor(rgba, fill, stroke):
    """Буквы long_fx (белое внутри, чёрная обводка, rgb домножен на альфу) — в другие два цвета."""
    a = rgba[..., 3]
    frac = np.where(a > 1e-4, rgba[..., 0]/255/np.maximum(a, 1e-4), 0)[..., None]
    rgb = (frac*np.float32(fill) + (1 - frac)*np.float32(stroke))*a[..., None]
    return np.dstack([rgb, a]).astype(np.float32)


def glyph(text, size, fill=(255, 255, 255), stroke=(0, 0, 0)):
    """Слово как жирная строка long_fx, но с выбором цветов заливки и обводки (вариант «молочный + графит»)."""
    f = long_fx._font(size)
    rgba, _ = long_fx._glyph_rgba(text, f, size)
    a = rgba[..., 3]
    frac = np.where(a > 1e-4, rgba[..., 0]/255/np.maximum(a, 1e-4), 0)[..., None]   # 1 — заливка, 0 — обводка
    rgb = (frac*np.float32(fill) + (1 - frac)*np.float32(stroke))*a[..., None]
    return np.dstack([rgb, a]).astype(np.float32)


class FlyWord:
    """Жирное слово влетает сбоку со смазом по скорости, тормозит с перелётом и встаёт с короткой тряской."""

    def __init__(self, text, cx, cy, t_in, size=150, side=-1):
        self.g = glyph(text, size)
        self.cx, self.cy, self.t_in, self.side = cx, cy, t_in, side

    def composite(self, f, t):
        u = t - self.t_in
        if u < 0:
            return f
        v = min(1.0, u/0.20)
        x = self.cx + self.side*W*0.7*(1 - ease_out(v, 5))
        speed = W*0.7*5*(1 - v)**4/0.20/30 if v < 1 else 0
        jit = 0 if u < 0.2 else 5*math.exp(-(u - 0.2)/0.08)*math.sin(2*math.pi*16*(u - 0.2))
        return long_fx._paste(f, self.g, x + jit, self.cy, scale=1 + 0.06*(1 - v), blur_x=min(120, speed*0.9))


def letterbox(f, u, ratio=2.39, color=GRAPHITE):
    """Киношные полосы сверху и снизу (u 0..1 — выезд): кульминация, личный момент."""
    bh = (H - W/ratio)/2*ease_out(u, 3)
    if bh < 0.5:
        return f
    f = f.copy()
    b = int(round(bh))
    f[:b] = color
    f[H - b:] = color
    return f


def radar_ping(f, t, center, t0, rings=3, gap=0.24, r_max=240, seed=4):
    """Кольца тушью расходятся из точки и гаснут: мягко тянут взгляд в эту точку (замена прожектора)."""
    f = f.copy()
    for k in range(rings):
        u = (t - t0 - k*gap)/0.75
        if not 0 < u < 1:
            continue
        r = 18 + (r_max - 18)*ease_out(u, 2)
        a = (1 - u)**1.4
        lay = f.copy()
        M.ink_line(lay, M.circle_pts(center[0], center[1], r, 56), _boil(t, seed + k), thick=max(3, int(11*(1 - u))),
                   closed=True, amp=1.4)
        f = f*(1 - a) + lay*a
    return f


def pencil_underline(f, t, x0, x1, y, t0, sec=0.30, seed=7, thick=12):
    """Карандаш подчёркивает слово на голосовом ударении: линия ведётся слева направо, чуть вверх к концу."""
    u = (t - t0)/sec
    if u <= 0:
        return f
    f = f.copy()
    M.ink_line(f, [(x0, y + 4), ((x0 + x1)/2, y), (x1, y - 7)], _boil(t, seed), thick=thick, amp=2.2,
               upto=min(1.0, ease_out(u, 2)))
    return f


def pencil_circle(f, t, cx, cy, rx, ry, t0, sec=0.45, seed=8, thick=7):
    """Кружок от руки вокруг слова: не замкнут ровно, конец заходит за начало."""
    u = (t - t0)/sec
    if u <= 0:
        return f
    f = f.copy()
    n = 60
    ang = np.linspace(-0.4, math.tau + 0.35, n)
    pts = np.stack([cx + rx*np.cos(ang)*(1 + 0.04*np.sin(3*ang)), cy + ry*np.sin(ang)], 1)
    M.ink_line(f, pts, _boil(t, seed), thick=thick, amp=2.5, upto=min(1.0, ease_out(u, 2)))
    return f


# =========================================================================== ПАЧКА 2: текст

class FillWord:
    """Слово сначала появляется контуром (одна чёрная обводка), потом его закрашивают белым кистью: мазки
    сверху вниз и обратно идут слева направо, край мазка рваный, как у сухой кисти (владелец 05.12: «как будто
    закрашивают… сбоку направо», а не ровный подъём снизу). Цвет тот же один — белый с чёрной обводкой."""

    def __init__(self, text, cx, cy, t0, size=190, fill_sec=0.75, seed=12, colors=None):
        self.colors = colors
        f = long_fx._font(size)
        rgba, _ = long_fx._glyph_rgba(text, f, size)
        a = rgba[..., 3]
        self.fill = np.where(a > 1e-4, rgba[..., 0]/255/np.maximum(a, 1e-4), 0)*a   # доля заливки
        self.stroke = a - self.fill
        self.cx, self.cy, self.t0, self.sec = cx, cy, t0, fill_sec
        h, w = a.shape
        ys = np.where(self.fill.max(1) > 0.5)[0]
        xs = np.where(self.fill.max(0) > 0.5)[0]
        y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, h)
        x0, x1 = (xs.min(), xs.max()) if len(xs) else (0, w)
        self.bw = max(8, int((y1 - y0)*0.42))                   # ширина кисти
        step = self.bw*0.62
        pts, x, down = [], x0 - self.bw*0.3, True
        rng = np.random.default_rng(seed)
        while x < x1 + self.bw*0.5:                             # зигзаг мазков: вниз, вверх, вниз… вправо
            ya, yb = (y0 - 14, y1 + 14) if down else (y1 + 14, y0 - 14)
            pts += [(x, ya), (x + step*0.55 + rng.uniform(-6, 6), yb)]
            x += step
            down = not down
        self.path = _resample(pts, 400)
        self.bristle = _noise(h, w, seed + 1, 3)                # сухая кисть: волокна по краю мазка
        self.h, self.w = h, w

    def _mask(self, v):
        m = np.zeros((self.h, self.w), np.float32)
        n = int(len(self.path)*v)
        if n >= 2:
            cv2.polylines(m, [np.int32(self.path[:n]*4)], False, 1.0, self.bw, cv2.LINE_AA, shift=2)
            tip = self.path[n - 1]
            cv2.circle(m, (int(tip[0]*4), int(tip[1]*4)), int(self.bw*2), 1.0, -1, cv2.LINE_AA, shift=2)
        soft = cv2.GaussianBlur(m, (0, 0), 3)
        return smoothstep(0.30, 0.62, soft + (self.bristle - 0.5)*0.55)

    def composite(self, f, t, alpha=1.0, scale=1.0):
        u = t - self.t0
        if u < 0:
            return f
        v = min(1.0, max(0.0, (u - 0.15)/self.sec))
        m = self._mask(ease_io(v)) if v < 1 else 1.0
        a_st = self.stroke*min(1.0, u/0.15)
        a_fill = self.fill*m
        a = np.clip(a_st + a_fill, 0, 1)
        rgb = np.repeat((a_fill/np.maximum(a, 1e-4))[..., None]*255, 3, axis=2)*a[..., None]
        rgba = np.dstack([rgb, a]).astype(np.float32)
        if self.colors == "milk":
            rgba = recolor(rgba, MILK, GRAPHITE)
        return long_fx._paste(np.array(f, np.float32), rgba, self.cx, self.cy,
                              scale=(1.0 + 0.04*(1 - min(1.0, u/0.2)))*scale, alpha=alpha)


def text_colors(key, share_milk=0.2):
    """Цвет жирной строки (владелец 05.12): обычно белый с чёрной обводкой, примерно каждая пятая строка —
    молочный с графитом, «чтобы не везде одно и то же». Выбор устойчивый — от текста строки, не от случая."""
    import hashlib
    h = int(hashlib.sha256(str(key).encode()).hexdigest()[:8], 16)/0xFFFFFFFF
    return (tuple(MILK), tuple(GRAPHITE)) if h < share_milk else ((255, 255, 255), (0, 0, 0))


class CountUp:
    """Число: 0,3 с перебирает случайные цифры (дешифратор), потом докручивается до значения и встаёт с толчком."""

    def __init__(self, value, cx, cy, t0, size=230, suffix="%", sec=0.85):
        self.v, self.cx, self.cy, self.t0, self.size, self.suf, self.sec = value, cx, cy, t0, size, suffix, sec
        self.cache = {}

    def _g(self, s):
        if s not in self.cache:
            self.cache[s] = glyph(s, self.size)
        return self.cache[s]

    def text_at(self, t):
        u = t - self.t0
        if u < 0.3:
            rng = np.random.default_rng(int(u*24))
            return f"{rng.integers(10, 99)}{self.suf}"
        v = min(1.0, (u - 0.3)/self.sec)
        return f"{int(round(self.v*ease_out(v, 3)))}{self.suf}"

    def composite(self, f, t):
        u = t - self.t0
        if u < 0:
            return f
        land = u - 0.3 - self.sec
        sc = 1.0 + (0.12*math.exp(-land/0.09) if land > 0 else 0.0)
        return long_fx._paste(f, self._g(self.text_at(t)), self.cx, self.cy, scale=sc)


def clock_icon(size, t):
    """Иконка «часы» в строке тем же цветом: белый круг с чёрной обводкой, стрелки живые."""
    s = int(size*1.1)
    pad = long_fx.STROKE + 10
    n = s + 2*pad
    fill = np.zeros((n, n), np.float32)
    st = np.zeros((n, n), np.float32)
    c = n/2
    r = s*0.42
    cv2.circle(fill, (int(c*4), int(c*4)), int(r*4), 1.0, -1, cv2.LINE_AA, shift=2)
    cv2.circle(st, (int(c*4), int(c*4)), int((r + long_fx.STROKE)*4), 1.0, -1, cv2.LINE_AA, shift=2)
    ink = np.zeros((n, n), np.float32)
    cv2.circle(ink, (int(c*4), int(c*4)), int(r*4), 1.0, max(4, int(s*0.07)), cv2.LINE_AA, shift=2)
    for ang, L, th in ((t*2*math.pi*0.9, r*0.72, 0.07), (t*2*math.pi*0.08 + 1.1, r*0.5, 0.09)):
        p = (c + L*math.sin(ang), c - L*math.cos(ang))
        cv2.line(ink, (int(c*4), int(c*4)), (int(p[0]*4), int(p[1]*4)), 1.0, max(4, int(s*th)), cv2.LINE_AA, shift=2)
    a = np.maximum(fill, st)
    white = np.clip(fill - ink, 0, 1)
    rgb = np.repeat(white[..., None]*255, 3, axis=2)
    return np.dstack([rgb, a]).astype(np.float32)


def hand(f, text, x, y, size, t=99.0, t0=0.0, per=0.04, anchor="lm", color=INK):
    out = f.copy()
    M.hand_text(out, text, x, y, size, t=t, t0=t0, per=per, anchor=anchor, color=color)
    return out


# =========================================================================== ПАЧКА 2: рисунки

class Loupe:
    """Нарисованная лупа подлетает к детали картинки: внутри увеличение ×2 со стеклянным выгибом, обод тушью, ручка,
    тень на картинке."""

    def __init__(self, target, t0, r=175, zoom=2.1, start=(W*1.15, H*0.85)):
        self.target, self.t0, self.r, self.zoom, self.start = target, t0, r, zoom, start
        n = 2*r
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        dx, dy = (xx - r)/r, (yy - r)/r
        rr = np.sqrt(dx*dx + dy*dy)
        k = (1/zoom)*(1 - 0.18*(1 - rr**2).clip(0, 1))        # выгиб стекла: центр крупнее
        self.mx, self.my, self.inside = dx*k*r, dy*k*r, (rr <= 1).astype(np.float32)
        self.rim = smoothstep(0.93, 1.0, rr)*(1 - smoothstep(1.0, 1.04, rr))

    def composite(self, f, t):
        u = t - self.t0
        if u < 0:
            return f
        v = ease_out(min(1.0, u/0.45), 3)
        cx = self.start[0] + (self.target[0] - self.start[0])*v + 4*math.sin(u*2.1)*(v >= 1)
        cy = self.start[1] + (self.target[1] - self.start[1])*v + 3*math.sin(u*1.7)*(v >= 1)
        r = self.r
        f = f.copy()
        hx, hy = cx + r*0.72, cy + r*0.72                       # ручка и тень
        sh = np.zeros((H, W), np.float32)
        cv2.circle(sh, (int(cx + 24), int(cy + 34)), int(r), 1.0, -1)
        cv2.line(sh, (int(hx + 24), int(hy + 34)), (int(hx + r*0.8 + 24), int(hy + r*0.8 + 34)), 1.0, 46)
        sh = cv2.GaussianBlur(sh, (0, 0), 26)*0.28
        f = f*(1 - sh[..., None])
        src = f.copy()
        mapx = (cx + self.mx).astype(np.float32)
        mapy = (cy + self.my).astype(np.float32)
        lens = cv2.remap(src, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        x0, y0 = int(cx - r), int(cy - r)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + 2*r), min(H, y0 + 2*r)
        if xb > xa and yb > ya:
            ins = self.inside[ya - y0:yb - y0, xa - x0:xb - x0, None]
            glass = lens[ya - y0:yb - y0, xa - x0:xb - x0]*0.97 + 6
            f[ya:yb, xa:xb] = f[ya:yb, xa:xb]*(1 - ins) + glass*ins
        M.ink_line(f, [(hx, hy), (hx + r*0.8, hy + r*0.8)], _boil(t, 3), thick=30, amp=1.0)
        M.ink_line(f, M.circle_pts(cx, cy, r, 64), _boil(t, 4), thick=12, closed=True, amp=1.1)
        arc = [(cx + (r - 22)*math.cos(a), cy + (r - 22)*math.sin(a)) for a in np.linspace(3.5, 4.4, 10)]
        M.ink_line(f, arc, 5, thick=6, color=(255, 255, 255), amp=0.5)
        return f


def _doc(f, box, seed, lines=7, title=True, skip=()):
    x0, y0, x1, y1 = box
    M.ink_fill(f, M.rrect(x0, y0, x1, y1, 14), (253, 251, 246), seed)
    M.ink_line(f, M.rrect(x0, y0, x1, y1, 14), seed, thick=6, closed=True)
    ys = []
    for k in range(lines):
        y = y0 + 90 + k*((y1 - y0 - 130)/max(1, lines - 1))
        L = (x1 - x0 - 120)*(0.6 if k == lines - 1 else 0.9 + 0.08*math.sin(k*1.7))
        if title and k == 0:
            M.ink_line(f, [(x0 + 60, y - 22), (x0 + 60 + (x1 - x0)*0.45, y - 22)], seed + 50, thick=9, amp=1.4)
            continue
        if k not in skip:                               # строка с открытым словом — без серого штриха под ним
            M.ink_line(f, [(x0 + 60, y), (x0 + 60 + L, y)], seed + k, thick=4, color=(140, 138, 146), amp=2.0)
        ys.append(y)
    return ys


class Document:
    """Документ тушью. mode="redact": чёрная полоса цензуры сползает и открывает слово; mode="marker": маркер
    проезжает по строке с настоящим текстом."""

    def __init__(self, mode, reveal, t0, box=(560, 150, 1360, 950)):
        self.mode, self.reveal, self.t0, self.box = mode, reveal, t0, box

    def frame(self, t, base=None):
        f = M.paper() if base is None else base.copy()
        x0, y0, x1, y1 = self.box
        ys = _doc(f, self.box, 11, skip=(3,))             # ys[2] — строка 3 (первая строка — заголовок)
        u = t - self.t0
        if self.mode == "redact":
            yr = ys[2]
            f = hand(f, self.reveal, x0 + 70, yr - 6, 92, t=99, anchor="lm", color=(200, 70, 60))
            for k, y in enumerate((ys[0], ys[4])):
                M.ink_fill(f, M.rrect(x0 + 50, y - 24, x0 + 50 + (x1 - x0)*0.7, y + 22, 6), INK, 30 + k)
            v = ease_io(min(1.0, max(0.0, u/0.5)))
            bx0 = x0 + 50 + v*(x1 - x0)*0.55
            bx1 = min(x1 - 30, bx0 + (x1 - x0)*0.75)               # полоса не выходит за лист
            if v < 0.98 and bx1 > bx0 + 10:
                a = 1 - v**2
                lay = f.copy()
                M.ink_fill(lay, M.rrect(bx0, yr - 48, bx1, yr + 40, 6), INK, 40)
                f = f*(1 - a) + lay*a
        else:
            yr = ys[2]
            text = self.reveal
            mk = f.copy()
            v = ease_out(min(1.0, max(0.0, u/0.6)), 2)
            xe = x0 + 55 + v*(x1 - x0 - 110)
            if v > 0:
                pts = M.wobble([(x0 + 55, yr - 4), (xe, yr - 6)], 13, amp=2.0)
                cv2.polylines(mk, [np.int32(pts*4)], False, tuple(float(c) for c in TONE["yellow"]), 58,
                              cv2.LINE_AA, shift=2)
                f = f*(1 - 0.55) + np.minimum(f, mk)*0.55        # маркер — умножением, буквы сквозь него видны
            f = hand(f, text, x0 + 64, yr - 6, 66, t=99, anchor="lm")
        return f


class Phone:
    """Телефон тушью: уведомление выпрыгивает сверху экрана с перелётом, палец касается — круг расходится."""

    def __init__(self, t0, text="Смотреть позже: 214", tap=None):
        self.t0, self.text, self.tap = t0, text, tap

    def frame(self, t, base=None):
        f = M.paper() if base is None else base.copy()
        x0, y0, x1, y1 = 680, 90, 1240, 1000
        sd = _boil(t, 2)
        M.ink_fill(f, M.rrect(x0, y0, x1, y1, 54), (236, 236, 240), sd)
        M.ink_line(f, M.rrect(x0, y0, x1, y1, 54), sd, thick=8, closed=True)
        M.ink_line(f, [(x0 + 150, y0 + 34), (x1 - 150, y0 + 34)], sd + 1, thick=10)
        u = t - self.t0
        if u > 0:
            v = back_out(min(1.0, u/0.32), 1.9)
            cy = y0 + 80 + (150 - 80)*v
            cx0, cx1 = x0 + 24, x1 - 24
            off = (1 - min(1.0, u/0.32))*-120
            M.ink_fill(f, M.rrect(cx0, cy - 60 + off, cx1, cy + 60 + off, 22), (253, 251, 246), sd + 3)
            M.ink_line(f, M.rrect(cx0, cy - 60 + off, cx1, cy + 60 + off, 22), sd + 3, thick=5, closed=True)
            M.ink_fill(f, M.circle_pts(cx0 + 52, cy + off, 26), TONE["orange"], 5)
            f = hand(f, self.text, cx0 + 96, cy + off, 44, t=99)
            if self.tap is not None and t > self.tap:
                w2 = (t - self.tap)/0.5
                if w2 < 1:
                    lay = f.copy()
                    M.ink_line(lay, M.circle_pts(cx0 + 180, cy + 10, 20 + 90*ease_out(w2)), sd + 9, thick=5,
                               closed=True)
                    f = f*w2 + lay*(1 - w2)
        return f


class Search:
    """Окно браузера тушью: строка поиска печатается по буквам (звук печати), курсор мигает."""

    def __init__(self, text, t0, per=0.07, result=None):
        self.text, self.t0, self.per, self.result = text, t0, per, result

    def frame(self, t, base=None):
        f = M.paper() if base is None else base.copy()
        x0, y0, x1, y1 = 300, 220, 1620, 860
        sd = _boil(t, 6)
        M.ink_fill(f, M.rrect(x0, y0, x1, y1, 26), (253, 251, 246), sd)
        M.ink_line(f, M.rrect(x0, y0, x1, y1, 26), sd, thick=7, closed=True)
        M.ink_line(f, [(x0, y0 + 80), (x1, y0 + 80)], sd + 1, thick=5)
        for k, c in enumerate(("red", "yellow", "green")):
            M.ink_fill(f, M.circle_pts(x0 + 50 + 44*k, y0 + 40, 14), TONE[c], 3 + k)
        M.ink_line(f, M.rrect(x0 + 120, y0 + 200, x1 - 120, y0 + 320, 60), sd + 2, thick=6, closed=True)
        n = int(max(0.0, t - self.t0)/self.per)
        s = self.text[:n]
        f = hand(f, s, x0 + 190, y0 + 262, 78, t=99)
        if int(t*2.4) % 2 == 0 or n < len(self.text):
            fn = ImageFont.truetype(M.HAND_FONT, 78)
            xw = fn.getlength(s)
            M.ink_line(f, [(x0 + 196 + xw, y0 + 225), (x0 + 196 + xw, y0 + 300)], 3, thick=5, amp=0.3)
        td = self.t0 + len(self.text)*self.per + 0.35            # 11.12: выдача после набора — пустая с лупой
        if self.result and t >= td:
            u = M.ease_out(min(1.0, (t - td)/0.3), 2)
            lx, ly = x0 + 300, y0 + 470
            M.ink_line(f, M.circle_pts(lx, ly, 52*u), sd + 7, thick=8, closed=True, amp=0.8)
            M.ink_line(f, [(lx + 38*u, ly + 38*u), (lx + 86*u, ly + 86*u)], sd + 8, thick=12, amp=0.6)
            if u >= 1:
                f = hand(f, self.result, x0 + 420, y0 + 480, 76, t=99, color=(150, 60, 60))
        return f


class Thermometer:
    """Термометр тушью: столбик поднимается ступенями на словах (steps — [(время, доля)])."""

    def __init__(self, steps, cx=W/2):
        self.steps, self.cx = steps, cx

    def level(self, t):
        lv = 0.08
        for ti, v in self.steps:
            if t >= ti:
                lv = lv + (v - lv)*ease_out(min(1.0, (t - ti)/0.35), 3)
        return lv

    def frame(self, t, base=None):
        f = M.paper() if base is None else base.copy()
        cx, top, bot = self.cx, 140, 840
        sd = _boil(t, 9)
        lv = self.level(t)
        yl = bot - (bot - top)*lv
        M.ink_fill(f, M.rrect(cx - 26, yl, cx + 26, bot + 10, 10), TONE["red"], 2)
        M.ink_fill(f, M.circle_pts(cx, bot + 70, 70), TONE["red"], 3)
        M.ink_line(f, M.rrect(cx - 40, top - 40, cx + 40, bot + 20, 40), sd, thick=7, closed=True)
        M.ink_line(f, M.circle_pts(cx, bot + 70, 86), sd + 1, thick=7, closed=True)
        for k in range(6):
            y = top + k*(bot - top)/6
            M.ink_line(f, [(cx + 52, y), (cx + 86, y)], sd + 2 + k, thick=4)
        return f


def _resample(pts, n=120):
    pts = np.asarray(pts, np.float32)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, pts[:, 0]), np.interp(q, s, pts[:, 1])], 1)


def morph(f, t, a_pts, b_pts, t0, sec=0.65, color=INK, thick=9, seed=21):
    """Линия одного рисунка перетекает в линию другого (график → лестница) без склейки."""
    u = ease_io(min(1.0, max(0.0, (t - t0)/sec)))
    A, B = _resample(a_pts), _resample(b_pts)
    P = A + (B - A)*u
    f = f.copy()
    M.ink_line(f, P, _boil(t, seed), thick=thick, color=color, amp=1.6)
    return f


def doodles(f, t, head, t0, seed=31):
    """Тушевые акценты у героя на ударном слове: линии движения и «?!» — рисуются на ходу, дрожат. Каплю пота
    владелец 05.12 снял: «слишком как смайлик… смайлики — дешёвый монтаж»."""
    u = t - t0
    if u <= 0:
        return f
    f = f.copy()
    hx, hy, r = head
    sd = _boil(t, seed)
    for k, ang in enumerate((-1.25, -0.85, -0.45)):             # три штриха над головой — на светлом фоне
        v = min(1.0, max(0.0, (u - 0.05*k)/0.18))
        if v <= 0:
            continue
        p0 = (hx + (r + 45)*math.cos(ang), hy + (r + 45)*math.sin(ang))
        p1 = (hx + (r + 150)*math.cos(ang), hy + (r + 150)*math.sin(ang))
        M.ink_line(f, [p0, p1], sd + k, thick=12, upto=ease_out(v), amp=1.5)
    if u > 0.35:
        sc = back_out(min(1.0, (u - 0.35)/0.2), 2.4)
        M.hand_text(f, "?!", hx + r*1.75, hy - r*1.1, int(170*max(0.1, sc)), t=99, anchor="mm")
    return f


def cause_line(f, t, a_box, b_box, t0, labels=("потом", "никогда"), seed=41):
    """Причина → следствие: рамки с подписями, пунктирная стрелка рисуется (trim path), по ней бежит огонёк."""
    f = f.copy()
    sd = _boil(t, seed)
    fn = ImageFont.truetype(M.HAND_FONT, 76)
    boxes = []
    for k, (bx, lab) in enumerate(((a_box, labels[0]), (b_box, labels[1]))):
        cx_, cy_ = (bx[0] + bx[2])/2, (bx[1] + bx[3])/2          # 11.12: рамка по ширине подписи, цвет по смыслу
        hw = max((bx[2] - bx[0])/2, fn.getlength(lab)/2 + 44)
        bx = (cx_ - hw, bx[1], cx_ + hw, bx[3])
        boxes.append(bx)
        M.card(f, bx, ("red", "green")[k], sd + k, r=22)
        M.hand_text(f, lab, cx_, cy_, 76, t=99, anchor="mm")
    a_box, b_box = boxes
    p0 = (a_box[2] + 20, (a_box[1] + a_box[3])/2)
    p1 = (b_box[0] - 30, (b_box[1] + b_box[3])/2)
    path = [p0, ((p0[0] + p1[0])/2, p0[1] - 120), p1]
    P = M._smooth(path, 60) if hasattr(M, "_smooth") else _resample(path, 60)
    u = min(1.0, max(0.0, (t - t0)/0.5))
    n = int(len(P)*ease_out(u))
    for i in range(0, n - 2, 6):                                # пунктир
        M.ink_line(f, P[i:i + 4], sd + i, thick=7, amp=0.8)
    if u >= 1:
        ang = math.atan2(P[-1][1] - P[-4][1], P[-1][0] - P[-4][0])
        M._arrow_head(f, P[-1], ang, sd)
        k = ((t - t0 - 0.5)*0.9) % 1.0                         # огонёк по стрелке, снова и снова
        q = P[int(k*(len(P) - 1))]
        M.ink_fill(f, M.circle_pts(q[0], q[1], 16), TONE["orange"], 3)
    return f


def figures_hop(f, t, xs, y, t_hit, origin_x, s=1.0, seed=51):
    """Ряд человечков; на ударе (t_hit) подпрыгивают волной от места удара и пружинят — реакция окружения."""
    f = f.copy()
    for k, x in enumerate(xs):
        d = abs(x - origin_x)/W
        u = t - t_hit - d*0.35
        dy = 0.0
        if u > 0:
            dy = -46*math.exp(-u/0.22)*abs(math.sin(u*math.pi/0.24))
        M._figure(f, x, y + dy, s, TONE["grey"], _boil(t, seed + k))
    return f


def waveform(f, t, env, env_fps, t0, box=(560, 760, 1560, 980), bars=40, seed=61):
    """Голос волной тушью: столбики по громкости настоящего голоса (env — огибающая 0..1 с частотой env_fps)."""
    f = f.copy()
    x0, y0, x1, y1 = box
    cy = (y0 + y1)/2
    for k in range(bars):
        tt = t - t0 - (bars - 1 - k)*0.025
        i = int(tt*env_fps)
        v = float(env[i]) if 0 <= i < len(env) else 0.0
        hh = 8 + (y1 - y0)*0.48*v
        x = x0 + (x1 - x0)*k/(bars - 1)
        M.ink_line(f, [(x, cy - hh), (x, cy + hh)], _boil(t, seed + k), thick=9, amp=0.6)
    return f


# =========================================================================== ПАЧКА 3: режиссура

def grey_freeze(f, u, dark=0.18):
    """Сцена замирает и уходит в серый (u 0..1): «стоп» — слом четвёртой стены или стоп-кадр."""
    g = f.mean(2, keepdims=True)
    g = g*(1 - dark) + PAPER.mean()*0.0
    return f*(1 - u) + np.repeat(g, 3, 2)*u


def dark_mask(img, thr=95, min_area=0.02):
    """Маска чёрного кота на светлом рисунке: тёмное, без тонких линий, дыры (глаза) залиты; крупнейшая часть."""
    g = img.mean(2).astype(np.float32)
    m = (g < thr).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return np.zeros(m.shape, np.float32)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    m = (lab == k).astype(np.uint8)
    ff = m.copy()
    cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    m = m | (1 - ff)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)


_BIREF = {}


def subject_mask(img):
    """Маска главного предмета кадра нейросетью BiRefNet (как вырезки long_stage): работает и в тёмной сцене, где
    порог по яркости ловит фон вместе с котом (L01 фраза 38, ночь: рваный край с дырами). Нет rembg — dark_mask."""
    try:
        from rembg import new_session, remove
    except ImportError:
        return dark_mask(img)
    if "s" not in _BIREF:
        _BIREF["s"] = new_session("birefnet-general-lite")
    h, w = img.shape[:2]
    small = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (1024, int(1024*h/w)), interpolation=cv2.INTER_AREA)
    m = np.asarray(remove(Image.fromarray(small), session=_BIREF["s"], only_mask=True), np.float32)/255
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8), connectivity=8)
    if n <= 1:
        return dark_mask(img)
    keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    m = m*cv2.dilate((lab == keep).astype(np.uint8), np.ones((5, 5), np.uint8))
    ff = (m > 0.5).astype(np.uint8)                              # дыры внутри (глаза, тёмные пятна) — залить
    fl = ff.copy()
    cv2.floodFill(fl, np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8), (0, 0), 1)
    m = np.maximum(m, (1 - fl).astype(np.float32))
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(m, (0, 0), 1.2)


def freeze_pop(frozen, mask, u, scale=1.07):
    """Стоп-кадр с вырезкой: фон серый и темнее, герой в цвете чуть крупнее, с белой обводкой и мягкой тенью."""
    v = ease_out(min(1.0, u/0.25), 3)
    bg = grey_freeze(frozen, v, dark=0.25)
    bg = bg*(1 - 0.12*v)
    ys, xs = np.where(mask > 0.5)
    if not len(xs):
        return bg
    cx, cy = xs.mean(), ys.mean()
    s = 1 + (scale - 1)*back_out(min(1.0, u/0.3), 2.0)
    Mt = cv2.getRotationMatrix2D((float(cx), float(cy)), 0, s)
    hero = cv2.warpAffine(frozen, Mt, (W, H), borderMode=cv2.BORDER_REFLECT)
    m = cv2.warpAffine(mask, Mt, (W, H))
    border = cv2.GaussianBlur(cv2.dilate((m > 0.5).astype(np.uint8), np.ones((19, 19), np.uint8)).astype(np.float32),
                              (0, 0), 1.5)*v
    sh = cv2.GaussianBlur(np.roll(border, 24, 0), (0, 0), 30)*0.35*v
    out = bg*(1 - sh[..., None])
    out = over(out, np.float32((255, 254, 250)), border)
    return over(out, hero, m*v + (1 - v)*mask)


def chapter_dots(f, t, n, cur, t_change, x=W - 90, y=78, gap=58, seed=71):
    """Точки прогресса пунктов от руки в углу: пройденные залиты, текущая встаёт с толчком на t_change."""
    f = f.copy()
    sd = _boil(t, seed)
    for k in range(n):
        cx = x - (n - 1 - k)*gap
        r = 17
        if k < cur or (k == cur and t >= t_change):
            sc = back_out(min(1.0, max(0.0, (t - t_change)/0.25)), 2.6) if k == cur else 1.0
            M.ink_fill(f, M.circle_pts(cx, y, r*max(0.1, sc)), TONE["orange"], 3 + k)
        M.ink_line(f, M.circle_pts(cx, y, r + 3), sd + k, thick=5, closed=True)
    return f


class Glass:
    """Незакрытый процесс фоном: маленький стакан в углу наполняется за sec секунд; полный — искра."""

    def __init__(self, t0, sec, cx=W - 150, cy=H - 170, s=1.0):
        self.t0, self.sec, self.cx, self.cy, self.s = t0, sec, cx, cy, s

    def composite(self, f, t):
        f = f.copy()
        cx, cy, s = self.cx, self.cy, self.s
        u = min(1.0, max(0.0, (t - self.t0)/self.sec))
        top, bot, wt, wb = cy - 90*s, cy + 90*s, 64*s, 48*s
        lv = bot - (bot - top - 14)*u
        wl = wb + (wt - wb)*(bot - lv)/(bot - top)
        if u > 0:
            M.ink_fill(f, [(cx - wb, bot), (cx + wb, bot), (cx + wl, lv), (cx - wl, lv)], TONE["blue"], 5)
        M.ink_line(f, [(cx - wt, top), (cx - wb, bot), (cx + wb, bot), (cx + wt, top)], _boil(t, 81), thick=6)
        if u >= 1 and t - self.t0 - self.sec < 0.4:
            k = (t - self.t0 - self.sec)/0.4
            for a in np.linspace(0, math.tau, 6, endpoint=False):
                p0 = (cx + (wt + 14)*math.cos(a), top + 10 + (wt + 14)*math.sin(a))
                p1 = (cx + (wt + 14 + 40*k)*math.cos(a), top + 10 + (wt + 14 + 40*k)*math.sin(a))
                M.ink_line(f, [p0, p1], 82, thick=5, color=TONE["orange"])
        return f


def rewind_marks(f, t, cx=W/2, cy=H/2, seed=91):
    """Знак перемотки ⏪ от руки поверх кадра и горизонтальные штрихи — «вернёмся назад»."""
    f = f.copy()
    sd = _boil(t, seed)
    for k in range(2):
        x = cx - 40 + k*90
        tri = [(x + 40, cy - 60), (x - 40, cy), (x + 40, cy + 60)]
        M.ink_fill(f, tri, (253, 251, 246), sd + k)
        M.ink_line(f, tri, sd + k, thick=9, closed=True)
    return f


# =========================================================================== звук

SR = 48000


def load_sound(path):
    """Файл → стерео float32 48 кГц."""
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def fade_edges(x, ms=4.0):
    """Микрозатухание краёв звука (3–5 мс): без цифрового щелчка на склейке."""
    n = min(len(x)//2, int(SR*ms/1000))
    if n > 1:
        r = np.linspace(0, 1, n, dtype=np.float32)[:, None]
        x = x.copy()
        x[:n] *= r
        x[-n:] *= r[::-1]
    return x


def pan_ramp(x, p0, p1):
    """Свист едет за предметом: панорама от p0 к p1 (−1 лево … 1 право), равная мощность."""
    n = len(x)
    p = np.linspace(p0, p1, n, dtype=np.float32)
    ang = (p + 1)*math.pi/4
    mono = x.mean(1)
    return np.stack([mono*np.cos(ang)*math.sqrt(2), mono*np.sin(ang)*math.sqrt(2)], 1).astype(np.float32)


def lowpass(x, hz=700):
    """Звук «из-за стены»: срез верхов (Баттерворт 4-го порядка)."""
    from scipy.signal import butter, sosfilt
    sos = butter(4, hz, btype="low", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0).astype(np.float32)


def asset(*p):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *p)


def pil_rgba(path):
    return np.asarray(Image.open(path).convert("RGBA"), np.float32)


__all__ = [n for n in dir() if not n.startswith("_")] + ["ImageDraw"]


# =========================================================================== встройка в длинный ролик

FX_KINDS = ("ping", "loupe", "doodle", "count", "letterbox", "dots", "glass", "freeze", "stop")
# слова, без которых приём не по смыслу (как long_draw.MEANING): текст картинки, где стоит приём
FX_MEANING = {
    "ping": (r".", "любое: точка, куда смотреть"),
    "loupe": (r"\bмозг|\bобласт|\bдетал|\bприсмотр|\bвнутри\b|\bмелк|\bвидно\b|ярко|\bзамет", "деталь, которую надо разглядеть"),
    "doodle": (r"\bпоймал|\bвдруг\b|\bиспуг|\bнапуга|\bне верил|\bстранн|\bсмешн|\bудивл|\bвнезапн", "испуг, удивление, «поймал себя»"),
    "count": (r"\d|\bтысяч|\bсот(ня|ни|ен)\b|\bдесят|\bпятьдесят|\bсорок|\bдвадцат", "число, которое звучит"),
    "letterbox": (r"\bначало\b|\bжизн|\bвсё ещё\b|\bвот оно\b|\bглавное\b|\bкульминац", "кульминация, личный момент"),
    "dots": (r"\bпервое\b|\bвторое\b|\bтретье\b|\bпонедельник|\bпотом\b|\bначать\b|\bпункт", "начало пункта из обещанных"),
    "glass": (r"\bминут|\bпостепенно|\bнаполня|\bпока\b|\bдо конца\b", "процесс, который идёт фоном"),
    "freeze": (r"\bпоймал|\bзамер|\bостановил|\bстоп\b|\bв этот момент|\bпризна", "«поймал себя», остановка момента"),
    "stop": (r"\bловушк|\bподвох|\bстоп\b|\bно есть\b|\bвнимание\b", "«стоп, подвох» — слом четвёртой стены"),
}


def fx_check(e):
    """Ошибки формы приёма fx плана (список строк)."""
    k = e.get("kind")
    if k not in FX_KINDS:
        return [f"приём «{k}» — один из: {', '.join(FX_KINDS)}"]
    err = []
    if len((e.get("why") or "").split()) < 3:
        err.append(f"у приёма {k} нет why по смыслу")
    need = {"ping": ["screen"], "loupe": ["target"], "doodle": ["head"], "count": ["value", "screen"],
            "stop": ["cut"]}
    for key in need.get(k, []):
        if e.get(key) is None:
            err.append(f"у приёма {k} нет поля {key}")
    if k in ("freeze", "stop", "glass") and float(e.get("sec", 1.0)) <= 0:
        err.append(f"у приёма {k} sec больше нуля")
    if k == "stop" and e.get("cut") and not os.path.exists(asset(e["cut"])):
        err.append(f"у приёма stop нет файла вырезки {e['cut']}")
    return err


class FrameFx:
    """Приёмы плана поверх готового кадра (edit.json "fx": [{kind, at, why, …}]); t — секунды от начала плана."""

    def __init__(self, fx):
        self.fx = fx
        self.obj = {}
        self.frozen = {}

    def _o(self, i, make):
        if i not in self.obj:
            self.obj[i] = make()
        return self.obj[i]

    def apply(self, f, t):
        if all(t < float(e["t"]) - 1e-6 for e in self.fx):
            return f
        f = np.array(f, np.float32)                     # копия: приёмы рисуют на месте, входной кадр не трогаем
        for i, e in enumerate(self.fx):
            k, t0 = e["kind"], float(e["t"])
            if t < t0 - 1e-6:
                continue
            u = t - t0
            if k == "ping":
                f = radar_ping(f, t, tuple(e["screen"]), t0, rings=int(e.get("rings", 3)))
            elif k == "loupe":
                f = self._o(i, lambda e=e, t0=t0: Loupe(tuple(e["target"]), t0, r=int(e.get("r", 175)),
                                             zoom=float(e.get("zoom", 2.1)))).composite(f, t)
            elif k == "doodle":
                f = doodles(f, t, tuple(e["head"]), t0)
            elif k == "count":
                f = self._o(i, lambda e=e, t0=t0: CountUp(int(e["value"]), e["screen"][0], e["screen"][1], t0,
                                               size=int(e.get("size", 200)), suffix=e.get("suffix", ""))).composite(f, t)
            elif k == "letterbox":
                f = letterbox(f, u/float(e.get("sec", 0.6)))
            elif k == "dots":
                hold = float(e.get("hold", 3.2))
                if u < hold:
                    a = 1.0 if u < hold - 0.3 else (hold - u)/0.3
                    g = chapter_dots(f, t, int(e.get("n", 3)), int(e["cur"]), t0 + 0.15)
                    f = f*(1 - a) + g*a
            elif k == "glass":
                f = self._o(i, lambda e=e, t0=t0: Glass(t0, float(e.get("sec", 4.0)))).composite(f, t)
            elif k in ("freeze", "stop"):
                sec = float(e.get("sec", 1.2))
                if u < sec:
                    if i not in self.frozen:
                        fr = f.copy()
                        self.frozen[i] = (fr, subject_mask(fr) if k == "freeze" else None)
                    fr, mask = self.frozen[i]
                    if k == "freeze":
                        f = freeze_pop(fr, mask, u)
                    else:
                        st = self._o(i, lambda e=e, t0=t0: Sticker(pil_rgba(asset(e["cut"])), W*float(e.get("x", 0.74)),
                                                        H*0.6, float(e.get("height", 700)), t0 + 0.12, side=1))
                        f = st.composite(grey_freeze(fr, min(1.0, u/0.2)), t)
        return f


# =========================================================================== рисунки-сцены пачки 2–3 (long_draw)

DRAW_KINDS = ("search", "document", "phone", "thermometer", "cause", "hop", "wave", "flicker", "rewind", "morph", "push",
              "study", "quote")
DRAW_MEANING = {
    "search": (r"\bискат|\bвидео\b|\bпоиск|\bзапрос|\bнабра|\bискал|\bролик", "поиск, видео, запрос"),
    "document": (r"\bисследова|\bучён|\bзапис|\bданны|\bответ\b|\bстать|\bкниг|\bпосчитал", "документ, данные, ответ"),
    "phone": (r"\bтелефон|\bприложен|\bпочт|\bуведомл|\bсообщен|\bзакладк|\bпосмотреть позже", "телефон, почта, уведомление"),
    "thermometer": (r"\bнастроени|\bмотивац|\bжелани|\bтемператур|\bчувств", "растущее состояние: настроение, мотивация"),
    "cause": (r"\bсейчас\b|\bпотом\b|\bчерез\b|\bпоэтому\b|\bзначит\b", "причина → следствие"),
    "hop": (r"\bвсе\b|\bкажд|\bлюд|\bстудент", "многие люди, «все»"),
    "wave": (r"«|\bговор|\bсказал|\bповторя|\bкомментари", "чья-то фраза, цитата"),
    "flicker": (r"\bкаждый раз|\bлет\b|\bгод|\bснова\b|\bповажнее|\bнаходил", "рутина, годы, «каждый раз»"),
    "rewind": (r"\bпомнишь|\bвернём|\bв самом начале|\bнапомню", "возврат к прошлому"),
    "morph": (r"\bшаг|\bвместо\b|\bпревраща|\bстанов", "одно превращается в другое"),
    "push": (r"\bбез\b|\bне нужн|\bмиф|\bне про\b", "неверная мысль, которую отбрасываем"),
    "study": (r"\bисследова|\bучён|\bпсихолог|\bпосчитал|\bзасекал|\bпровери|\bопыт|\bработ", "исследование: кто и что нашёл"),
    "quote": (r"\bисследова|\bучён|\bпсихолог|\bпосчитал|\bзасекал|\bпровери|\bопыт|\bработ|\bнажимал|\bоставлял",
              "цитата из статьи: оригинал, маркер, тезис"),
}


def draw_check(spec):
    k = spec.get("kind")
    need = {"search": ["text"], "document": ["mode", "reveal"], "phone": ["text"], "thermometer": ["levels"],
            "cause": ["labels"], "hop": ["word"], "wave": ["quote"], "flicker": ["pics"], "rewind": ["pics"],
            "morph": ["from", "to"], "push": ["text", "cut"], "study": ["title", "author", "lines"]}
    err = [f"у рисунка {k} нет поля {key}" for key in need.get(k, []) if not spec.get(key)]
    if k == "document" and spec.get("mode") not in ("redact", "marker"):
        err.append("document: mode — redact (цензура сползает) или marker (маркер по строке)")
    if k in ("flicker", "rewind"):
        for p in spec.get("pics") or []:
            if not os.path.exists(lib_path(p)):
                err.append(f"{k}: нет картинки {p}")
    if k == "push" and spec.get("cut") and not os.path.exists(asset(spec["cut"])):
        err.append(f"push: нет вырезки {spec['cut']}")
    if k == "study":                                   # 10.12, владелец о пересказе исследования своими словами:
        err.append("study: карточка-пересказ снята владельцем 10.12 («такого никогда быть не должно») — исследование "
                   "только оригиналом статьи: kind \"quote\" (long_quote, docs/sources/quotes.json)")
    if k == "quote":
        import long_quote
        err += long_quote.check(spec)
    if k == "study" and not any(ln.get("mark") for ln in spec.get("lines") or []):
        err.append("study: хотя бы одна строка с mark — её маркер выделяет на слове at, камера наезжает")
    if k == "cause" and len(spec.get("labels") or []) != 2:
        err.append("cause: две подписи — причина и следствие")
    return err


def lib_path(p):
    return asset("library", "cat", "originals", p[4:]) if p.startswith("lib:") else asset(p)


def _fit(path):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32)
    h, w = im.shape[:2]
    k = max(W/w, H/h)
    im = cv2.resize(im, (int(round(w*k)), int(round(h*k))), interpolation=cv2.INTER_AREA)
    y, x = (im.shape[0] - H)//2, (im.shape[1] - W)//2
    return im[y:y + H, x:x + W]


def _syllable_env(text, t0, sec, fps=60):
    """Огибающая «голоса» по слогам фразы: гласная — удар, между словами — провал (волна без аудио в сцене)."""
    n = int(sec*fps) + 1
    env = np.zeros(n, np.float32)
    vow = [i for i, c in enumerate(text.lower()) if c in "аеёиоуыэюя"]
    if not vow:
        return env
    for j in range(len(vow)):
        c = j/max(1, len(vow) - 1)*sec*0.92
        k = int(c*fps)
        amp = 0.55 + 0.45*((j*7919) % 13)/12
        for d in range(-6, 7):
            if 0 <= k + d < n:
                env[k + d] = max(env[k + d], amp*math.exp(-(d/3.5)**2))
    return env


# 07.12, владелец: «из исследований только 20 % инфографики… динамичнее… больше деталей исследования и красивее…
# слишком тухло медленно». Карточка исследования печатным шрифтом: метка, заголовок, автор и годы, строки настоящего
# текста (пересказ находки, без выдуманных цитат); лист влетает снизу с поворотом, на слове строки маркер пробегает
# по ней за 0,3 с, камера наезжает на эту строку.
STUDY_FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts", "reels",
                          "Onest[wght].ttf")
STUDY_CARD = (1240, 690)
STUDY_IN = 0.24
STUDY_ZOOM = 1.34
MARKER = (250, 222, 120)


def _onest(size, weight):
    from PIL import ImageFont
    f = ImageFont.truetype(STUDY_FONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


class Study:
    def __init__(self, spec, t_in):
        from PIL import Image, ImageDraw
        self.t_in = t_in
        self.enter = spec.get("enter", True)            # "enter": false — та же карточка в следующем плане, без влёта
        cw, ch = STUDY_CARD
        txt = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(txt)
        tag = _onest(30, 700)
        tw = d.textlength("ИССЛЕДОВАНИЕ", font=tag)
        d.rounded_rectangle((60, 52, 60 + tw + 40, 100), 14, fill=(226, 234, 246, 255))
        d.text((80, 58), "ИССЛЕДОВАНИЕ", font=tag, fill=(70, 96, 140, 255))
        if spec.get("years"):
            yf = _onest(32, 600)
            d.text((cw - 60 - d.textlength(spec["years"], font=yf), 60), spec["years"], font=yf, fill=(120, 120, 130, 255))
        d.text((60, 130), spec["title"], font=_onest(46, 800), fill=(30, 30, 36, 255))
        d.text((60, 210), spec["author"], font=_onest(34, 500), fill=(110, 110, 122, 255))
        d.line((60, 272, cw - 60, 272), fill=(214, 214, 222, 255), width=3)
        body = _onest(42, 500)
        self.rows = []
        y = 310
        for ln in spec["lines"]:
            w = d.textlength(ln["text"], font=body)
            d.text((60, y), ln["text"], font=body, fill=(40, 40, 48, 255) if ln.get("mark") else (96, 96, 108, 255))
            self.rows.append(dict(y=y, w=w, mark=ln.get("mark"), t=ln.get("t", 0.0)))
            y += 74
        a = np.asarray(txt, np.float32)
        self.text = a[..., :3]*(a[..., 3:4]/255)
        self.alpha = a[..., 3:4]/255
        self.marks = [r for r in self.rows if r["mark"]]

    def _card(self, t):
        cw, ch = STUDY_CARD
        c = np.zeros((ch, cw, 3), np.float32) + (253, 252, 249)
        for r in self.marks:
            u = (t - r["t"])/0.3
            if u > 0:
                x1 = 50 + (r["w"] + 20)*ease_out(min(1.0, u), 2)
                cv2.rectangle(c, (50, int(r["y"] + 4)), (int(x1), int(r["y"] + 58)), MARKER, -1)
        c = c*(1 - self.alpha) + self.text
        cv2.rectangle(c, (0, 0), (cw - 1, ch - 1), (60, 60, 66), 3)
        return c

    def frame(self, t):
        f = M.paper()
        cw, ch = STUDY_CARD
        u = min(1.0, max(0.0, (t - self.t_in)/STUDY_IN)) if self.enter else 1.0
        e = ease_out(u, 3)
        ang = -4.0 + 2.6*e
        cx, cy = W/2, H/2 + (1 - e)*H*0.9
        R = cv2.getRotationMatrix2D((cw/2, ch/2), ang, 1.0)
        R[0, 2] += cx - cw/2
        R[1, 2] += cy - ch/2
        card = cv2.warpAffine(self._card(t), R, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
        m = cv2.warpAffine(np.ones((ch, cw), np.float32), R, (W, H))[..., None]
        sh = cv2.GaussianBlur(np.roll(np.roll(m[..., 0], 18, 0), 14, 1), (0, 0), 18)[..., None]*0.22
        f = f*(1 - sh)
        f = f*(1 - m) + card*m
        if u < 1:
            f = M._motion_blur(f, 0, H*0.9*3*(1 - u)**2/STUDY_IN/30)
        z, fy = 1.0 + 0.03*e, cy                          # камера: лёгкий наезд, на слове строки — к ней
        for r in self.marks:
            v = (t - r["t"])/0.32
            if v > 0:
                ez = ease_out(min(1.0, v), 3)
                ry = (R @ np.float32([cw*0.45, r["y"] + 30, 1]))[1]
                z = z + (STUDY_ZOOM - z)*ez
                fy = fy + (ry - fy)*ez
        if z > 1.001:
            Rz = cv2.getRotationMatrix2D((W*0.47, fy), 0, z)
            Rz[1, 2] += (H/2 - fy)*(z - 1)/z
            f = cv2.warpAffine(f, Rz, (W, H), borderMode=cv2.BORDER_REPLICATE)
        return f


class DrawScene:
    """Рисунок-сцена тушью нового вида (long_draw KINDS): кадр в момент t плана. spec с полями времени от times()."""

    def __init__(self, spec, dur):
        self.s, self.dur = spec, dur
        k, t_in = spec["kind"], spec.get("t_in", 0.0)
        if k == "search":
            self.o = Search(spec["text"], t_in, per=float(spec.get("per", 0.055)), result=spec.get("result"))
        elif k == "document":
            self.o = Document(spec["mode"], spec["reveal"], t_in)
        elif k == "study":
            self.o = Study(spec, t_in)
        elif k == "quote":                                # 10.12: цитата из статьи (long_quote)
            import long_quote
            self.o = long_quote.Scene(spec, dur)
        elif k == "phone":
            self.o = Phone(t_in, text=spec["text"], tap=spec.get("tap_t"))
        elif k == "thermometer":
            self.o = Thermometer([(lv["t"], float(lv["level"])) for lv in spec["levels"]])
        elif k == "hop":
            self.word = M.BoldWords(spec["word"], W/2, 260, [t_in], size=170, style="drop")
        elif k == "wave":
            self.env = _syllable_env(spec["quote"], t_in, max(0.5, dur - t_in))
            self.cut = Sticker(pil_rgba(asset(spec["cut"])), 330, 640, 430, -1, side=1, float_amp=4) \
                if spec.get("cut") else None
        elif k in ("flicker", "rewind"):
            self.pics = [_fit(lib_path(p)) for p in spec["pics"]]
        elif k == "push":
            import long_stage
            self.th = glyph(spec["text"], 100)
            cs = long_stage.sticker(pil_rgba(asset(spec["cut"])))
            kk = 520/cs.shape[0]
            self.cs = cv2.resize(cs, (int(cs.shape[1]*kk), 520), interpolation=cv2.INTER_AREA)
            cols = np.where(self.cs[..., 3].max(0) > 8)[0]
            paw = cols.max() - self.cs.shape[1]/2
            tcols = np.where(self.th[..., 3].max(0) > 0.05)[0]
            self.stop = W/2 - self.th.shape[1]/2 + tcols.min() - 6 - paw     # лапа в 6 px от буквы — не налезает
            prow = np.where(self.cs[:, cols.max() - 40:, 3].max(1) > 8)[0]
            self.y0 = int(H*0.42 - 150)
            self.ty = self.y0 + prow.mean()

    def frame(self, t):
        s, k, t_in = self.s, self.s["kind"], self.s.get("t_in", 0.0)
        if k in ("search", "document", "phone", "thermometer", "study", "quote"):
            f = self.o.frame(t)
            if k == "thermometer" and s.get("label"):
                f = hand(f, s["label"], W/2 + 140, 300, 80)
            return f
        if k == "cause":
            return cause_line(M.paper(), t, (180, 420, 640, 620), (1280, 420, 1740, 620), t_in, labels=s["labels"])
        if k == "hop":
            xs = [W/2 + (i - 4)*170 for i in range(9)]
            return self.word.composite(figures_hop(M.paper(), t, xs, 760, t_in + 0.16, W/2, s=120), t)
        if k == "wave":
            f = M.paper()
            if self.cut is not None:
                f = self.cut.composite(f, t + 1)
            f = hand(f, f"«{s['quote']}»", 600 if self.cut is not None else 260, 560, 66, t=t, t0=t_in, per=0.02)
            return waveform(f, t, self.env, 60, t_in)
        if k == "flicker":
            per = float(s.get("per", 0.085))
            i = int(max(0.0, t - t_in)/per)
            if t < t_in:
                return self.pics[0]
            if i < len(self.pics) - 1:
                rng = np.random.default_rng(i)
                Mt = cv2.getRotationMatrix2D((W/2, H/2), rng.uniform(-3, 3), 1.04 + rng.uniform(0, 0.06))
                return cv2.warpAffine(self.pics[i], Mt, (W, H), borderMode=cv2.BORDER_REFLECT)
            u = (t - t_in - (len(self.pics) - 1)*per)/max(0.5, self.dur)
            Mt = cv2.getRotationMatrix2D((W/2, H/2), 0, 1 + 0.03*u)
            return cv2.warpAffine(self.pics[-1], Mt, (W, H), borderMode=cv2.BORDER_REFLECT)
        if k == "rewind":
            per = float(s.get("per", 0.11))
            i = int(max(0.0, t - t_in)/per)
            f = self.pics[min(i, len(self.pics) - 1)]
            if t >= t_in and i < len(self.pics) - 1:                   # назад: смаз по ходу перемотки и знак ⏪
                f = cv2.filter2D(f, -1, np.ones((1, 41), np.float32)/41)
                f = rewind_marks(f, t)
            return f
        if k == "morph":
            def pts(key):
                return [(260 + 1400*x, 860 - 640*y) for x, y in s[key]]
            f = morph(M.paper(), t, pts("from"), pts("to"), t_in, sec=float(s.get("sec", 0.65)))
            labs = s.get("labels") or []
            if labs:
                f = hand(f, labs[0] if t < t_in + 0.35 or len(labs) < 2 else labs[1], 300, 200, 90)
            M.ink_line(f, [(230, 900), (1690, 900)], _boil(t, 2), thick=6)
            return f
        if k == "push":
            f = M.paper()
            cw = self.cs.shape[1]
            a0 = t_in + 0.5
            if t < t_in + 0.1:
                cx = None
            elif t < a0:
                cx = -cw/2 + (self.stop + cw/2)*ease_out((t - t_in - 0.1)/0.4, 3)
            elif t < a0 + 0.55:
                cx = self.stop + 170*ease_out(min(1.0, (t - a0)/0.3), 3)
            elif t < a0 + 1.15:
                cx = self.stop + 170 - (self.stop + 170 + cw)*ease_io((t - a0 - 0.55)/0.6)
            else:
                cx = None
            shift = 0.0
            if t > a0:
                v = min(1.0, (t - a0)/0.3)
                shift = max(W*0.9*v**2, 170*ease_out(v, 3) if t < a0 + 0.55 else 0.0)
            blur = 90 if a0 + 0.05 < t < a0 + 0.3 else 0
            if shift < W:
                f = long_fx._paste(f, self.th, W/2 + shift, self.ty, alpha=min(1.0, max(0.0, t + 0.2)/0.2), blur_x=blur)
            if cx is not None:
                x0 = int(round(cx - cw/2))
                xa, xb = max(0, x0), min(W, x0 + cw)
                if xb > xa:
                    reg = self.cs[:min(self.cs.shape[0], H - self.y0), xa - x0:xb - x0]
                    a = reg[..., 3:4]/255
                    f[self.y0:self.y0 + reg.shape[0], xa:xb] = f[self.y0:self.y0 + reg.shape[0], xa:xb]*(1 - a) + reg[..., :3]*a
            return f
        raise ValueError(k)
