#!/usr/bin/env python3
"""Переходы и рисованные анимации длинного ролика (04.12, по двум образцам владельца: «бери всё… по-нашему, может,
красивее»). Всё — тушью по кремовой бумаге, линии дрожат на двойках (boil 12 к/с), как стикеры `long_stage`.

ПЕРЕХОДЫ: f(A, B, u, **параметры) -> кадр, A и B — кадры float32 H×W×3 (0–255), u — доля перехода 0..1.
  push      — кадр уезжает, новый въезжает следом (вверх, вниз, влево, вправо), шов — линия тушью, смаз по ходу,
              по желанию лёгкий поворот (tilt); образец 0,4 / 7,4 / 8,9 / 22,3 с.
  slash     — косая полоса бумаги с краями тушью проходит по кадру и открывает новый (образец 3,6 с).
  iris      — круг с дрожащим кольцом тушью растёт из точки на рисунке (глаз, точка на графике, предмет), внутри —
              новый кадр, он чуть «доезжает» из крупного (образец 11,2 / 26,6 с).
  split     — две линии тушью расходятся от точки, между ними — новый кадр (образец 15,9 с).
  defocus   — кадр уходит в расфокус и собирается уже новым (образец 18,1 с).
  paper     — кадр растворяется в бумагу пятнами, новый проступает так же (образец 14,2 с; не серая пелена).

АНИМАЦИИ (сцены на бумаге, рисуются кодом, по слову):
  Battery   — батарейка тушью, деления заполняются по одному с отскоком, число растёт счётчиком.
  People    — сетка человечков: закрашиваются волной, один — котик тёплым цветом («1 из 100»).
  Graph     — оси и кривые ведутся пером по голосу, у кончика — точка пера, подписи пишутся по буквам.
  Meter     — шкала над рисунком убывает рывками, на каждом ударе — вспышка, лучи тушью и встряска.

ЖИРНЫЙ ТЕКСТ ПО СЛОВАМ (BoldWords): focus — слово проступает из расфокуса и чуть крупнее (как в образце);
pop — слово выпрыгивает с отскоком; drop — слово падает сверху и встаёт с тряской. Цвет один: белый с чёрной
обводкой (как `long_fx`, владелец 04.12: «только одного цвета»).

Встройка в сборку — отдельным шагом с согласия владельца; пробник — scripts/motion_demo.py."""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import long_fx

W, H = 1920, 1080
PAPER = np.float32((250, 247, 240))
INK = np.float32((36, 34, 38))
BOIL_FPS = 12                       # линии перерисовываются на двойках: живая рука, а не вектор
# мягкие тона палитры (look/palette.txt): не неон, у каждого предмета свой
TONE = {"orange": (236, 150, 72), "green": (126, 178, 108), "grey": (178, 178, 184), "red": (214, 104, 96),
        "blue": (108, 150, 204), "yellow": (240, 204, 110), "white": (253, 251, 246)}
HAND_FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts",
                         "Caveat-Variable.ttf")


def ease_io(u):
    u = min(max(u, 0.0), 1.0)
    return u*u*(3 - 2*u)


def ease_out(u, p=3):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u)**p


def back_out(u, s=1.7):
    u = min(max(u, 0.0), 1.0) - 1
    return 1 + u*u*((s + 1)*u + s)


def paper(h=H, w=W):
    return np.zeros((h, w, 3), np.float32) + PAPER


# --------------------------------------------------------------------------- линия от руки

def boil_seed(t, salt=0):
    return int(t*BOIL_FPS) * 7919 + salt


def wobble(pts, seed, amp=1.6, step=14.0, closed=False):
    """Путь, ведённый рукой: точки через step px, сдвиг поперёк — плавный шум амплитудой amp."""
    pts = np.asarray(pts, np.float32)
    if closed:
        pts = np.vstack([pts, pts[:1]])
    seg = np.hypot(*np.diff(pts, axis=0).T)
    L = float(seg.sum())
    if L < 1:
        return pts
    n = max(2, int(L/step))
    s = np.concatenate([[0], np.cumsum(seg)])
    q = np.linspace(0, L, n)
    x, y = np.interp(q, s, pts[:, 0]), np.interp(q, s, pts[:, 1])
    rng = np.random.default_rng(seed)
    k = max(3, n//6)
    nodes = rng.normal(0, amp, (k, 2))
    off = np.stack([np.interp(np.linspace(0, k - 1, n), np.arange(k), nodes[:, i]) for i in range(2)], 1)
    if closed:
        off[-1] = off[0]
    return np.stack([x, y], 1) + off


def ink_line(img, pts, seed, thick=5, color=INK, closed=False, amp=1.6, upto=1.0):
    """Линия тушью: дрожь, края сглажены; upto — доля пути (перо ведёт линию)."""
    p = wobble(pts, seed, amp=amp, closed=closed)
    if upto < 1.0:
        n = max(2, int(len(p)*max(0.0, upto)))
        p = p[:n]
    if len(p) < 2:
        return p
    cv2.polylines(img, [np.int32(p*4)], False, tuple(float(c) for c in color), thick, cv2.LINE_AA, shift=2)
    return p


def ink_fill(img, pts, color, seed=0):
    """Заливка мягким тоном акварели: цвет чуть гуляет, к краю гуще."""
    p = np.asarray(pts, np.float32)
    hh, ww = img.shape[:2]
    x0, y0 = max(0, int(p[:, 0].min()) - 16), max(0, int(p[:, 1].min()) - 16)
    x1, y1 = min(ww, int(p[:, 0].max()) + 17), min(hh, int(p[:, 1].max()) + 17)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)                 # только окно вокруг фигуры: 100 значков на кадр
    cv2.fillPoly(m, [np.int32((p - (x0, y0))*4)], 255, cv2.LINE_AA, shift=2)
    a = m.astype(np.float32)/255
    if a.max() == 0:
        return
    edge = a - cv2.GaussianBlur(a, (0, 0), 6)
    c = np.float32(color)
    reg = img[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = reg*(1 - a[..., None]) + (c*(1 - 0.10*np.clip(edge, 0, 1)[..., None]))*a[..., None]


def rrect(x0, y0, x1, y1, r):
    """Скруглённый прямоугольник — точки контура."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for a in np.linspace(a0, a0 + 90, 7):
            pts.append((cx + r*math.cos(math.radians(a)), cy + r*math.sin(math.radians(a))))
    return pts


def circle_pts(cx, cy, r, n=48):
    return [(cx + r*math.cos(a), cy + r*math.sin(a)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)]


def hand_text(img, text, x, y, size, t=0.0, t0=0.0, per=0.05, anchor="lm", color=INK):
    """Подпись от руки (Caveat), пишется по буквам с t0: буква проявляется за 0,12 с."""
    f = ImageFont.truetype(HAND_FONT, int(size))
    try:
        f.set_variation_by_axes([700])
    except Exception:
        pass
    w = int(f.getlength(text)) + 20
    h = int(size*1.4)
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).text((10, h//2), text, font=f, fill=255, anchor="lm")
    a = np.asarray(im, np.float32)/255
    # проявление слева направо по буквам
    xs = [10 + f.getlength(text[:i]) for i in range(len(text) + 1)]
    reveal = np.zeros(w, np.float32)
    for i in range(len(text)):
        k = ease_out((t - t0 - i*per)/0.12)
        reveal[int(xs[i]):int(xs[i + 1]) + 1] = k
    reveal[int(xs[-1]):] = reveal[int(xs[-1]) - 1] if len(text) else 0
    a = a*reveal[None, :]
    ox = int(x - (w/2 if anchor[0] == "m" else 10 if anchor[0] == "l" else w - 10))
    oy = int(y - h//2)
    _blend(img, a, ox, oy, color)


def _blend(img, a, ox, oy, color):
    h, w = a.shape
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(img.shape[1], ox + w), min(img.shape[0], oy + h)
    if x1 <= x0 or y1 <= y0:
        return
    aa = a[y0 - oy:y1 - oy, x0 - ox:x1 - ox, None]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1]*(1 - aa) + np.float32(color)*aa


# --------------------------------------------------------------------------- переходы

def _shift(f, dx, dy, fill=PAPER):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(f, M, (f.shape[1], f.shape[0]), borderMode=cv2.BORDER_CONSTANT,
                          borderValue=tuple(float(c) for c in fill))


def _motion_blur(f, vx, vy):
    """Смаз по направлению движения: длина — скорость за кадр."""
    n = int(min(90, math.hypot(vx, vy)*0.55))
    if n < 3:
        return f
    k = np.zeros((n, n), np.float32)
    c = (n - 1)/2
    ang = math.atan2(vy, vx)
    p0 = (int(c - c*math.cos(ang)), int(c - c*math.sin(ang)))
    p1 = (int(c + c*math.cos(ang)), int(c + c*math.sin(ang)))
    cv2.line(k, p0, p1, 1.0, 1)
    k /= k.sum()
    return cv2.filter2D(f, -1, k)


PUSH_SEC = 0.42


def push(A, B, u, direction="up", tilt=0.0, seed=0, fps=30):
    """Толчок: A уезжает, B входит следом без зазора; шов — линия тушью; смаз по скорости; tilt — поворот в
    градусах, который за переход возвращается в 0 (как в образце 8,9 с)."""
    h, w = A.shape[:2]
    e = ease_io(u)
    de = ease_io(min(1, u + 1/(fps*PUSH_SEC))) - e
    dx, dy = {"up": (0, -h), "down": (0, h), "left": (-w, 0), "right": (w, 0)}[direction]
    a = _shift(A, dx*e, dy*e)
    b = _shift(B, dx*(e - 1), dy*(e - 1))
    vx, vy = dx*de, dy*de
    m = np.zeros((h, w), np.float32)
    if direction in ("up", "down"):
        edge = h*(1 - e) if direction == "up" else h*e
        m[int(max(0, edge)) if direction == "up" else 0:int(min(h, edge)) if direction == "down" else h, :] = 1
        seam = [(-20, edge), (w + 20, edge)]
    else:
        edge = w*(1 - e) if direction == "left" else w*e
        if direction == "left":
            m[:, int(max(0, edge)):] = 1
        else:
            m[:, :int(min(w, edge))] = 1
        seam = [(edge, -20), (edge, h + 20)]
    out = a*(1 - m[..., None]) + b*m[..., None]
    out = _motion_blur(out, vx, vy)
    if 0.0 < u < 1.0:
        ink_line(out, seam, seed, thick=7, amp=2.0)
    if tilt:
        ang = tilt*(1 - ease_out(u))
        M = cv2.getRotationMatrix2D((w/2, h/2), ang, 1 + abs(ang)*0.012)
        out = cv2.warpAffine(out, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    return out


SLASH_SEC = 0.30


def slash(A, B, u, angle=62.0, band=46, seed=0, reverse=False):
    """Косая шторка: полоса бумаги с краями тушью идёт поперёк кадра; за ней — B."""
    h, w = A.shape[:2]
    e = ease_io(u)
    th = math.radians(angle)
    nx, ny = math.cos(th), math.sin(th)                    # нормаль к полосе
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = xx*nx + yy*ny
    lo, hi = float(d.min()) - band, float(d.max()) + band
    pos = lo + (hi - lo)*e if not reverse else hi - (hi - lo)*e
    side = (d < pos) if not reverse else (d > pos)
    out = np.where(side[..., None], B, A).astype(np.float32)
    strip = np.abs(d - pos) < band/2
    out[strip] = PAPER
    tx, ty = -ny, nx                                       # вдоль полосы
    L = math.hypot(w, h)
    for s in (-band/2, band/2):
        c = pos + s
        p0 = (nx*c - tx*L, ny*c - ty*L)
        p1 = (nx*c + tx*L, ny*c + ty*L)
        ink_line(out, [p0, p1], seed + int(s), thick=7, amp=2.2)
    return out


IRIS_SEC = 0.55


def iris(A, B, u, center, seed=0, ring=7, zoom_from=1.18):
    """Круг из точки: растёт с лёгким перелётом, кольцо тушью дрожит; B внутри доезжает из крупного в 1."""
    h, w = A.shape[:2]
    cx, cy = center
    rmax = max(math.hypot(cx - x, cy - y) for x in (0, w) for y in (0, h)) + 30
    e = back_out(u, 1.2) if u < 1 else 1.0
    r = max(1.0, rmax*e*min(1, u*1.4) if u < 0.7 else rmax*e)
    z = zoom_from + (1 - zoom_from)*ease_out(u)
    M = cv2.getRotationMatrix2D((cx, cy), 0, z)
    Bz = cv2.warpAffine(B, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    m = np.zeros((h, w), np.float32)
    pts = wobble(circle_pts(cx, cy, r, 64), seed, amp=min(3.0, r*0.03), closed=True)
    cv2.fillPoly(m, [np.int32(pts*4)], 1.0, cv2.LINE_AA, shift=2)
    out = A*(1 - m[..., None]) + Bz*m[..., None]
    if u < 1.0:
        cv2.polylines(out, [np.int32(pts*4)], True, tuple(float(c) for c in INK), ring, cv2.LINE_AA, shift=2)
    return out


SPLIT_SEC = 0.40


def split(A, B, u, x=None, seed=0):
    """Две линии тушью расходятся от x; между ними — B (образец 15,9 с)."""
    h, w = A.shape[:2]
    x = w/2 if x is None else x
    e = ease_io(u)
    half = max(w - x, x)*e + 2
    lx, rx = x - half, x + half
    out = A.copy()
    xl, xr = int(max(0, lx)), int(min(w, rx))
    out[:, xl:xr] = B[:, xl:xr]
    if u < 1.0:
        for k, xx in enumerate((lx, rx)):
            ink_line(out, [(xx, -20), (xx + 6, h + 20)], seed + k, thick=8, amp=2.0)
    return out


DEFOCUS_SEC = 0.45


def defocus(A, B, u, sigma=26):
    """Расфокус: A размывается и чуть растёт, на середине — смена на B, который так же собирается."""
    h, w = A.shape[:2]
    k = 1 - abs(2*u - 1)                     # 0 → 1 → 0
    src = A if u < 0.5 else B
    s = sigma*ease_out(k, 2) + 0.01
    z = 1 + 0.05*k
    M = cv2.getRotationMatrix2D((w/2, h/2), 0, z)
    f = cv2.warpAffine(src, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    small = cv2.resize(f, (w//4, h//4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), s/4 + 0.01)
    f2 = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    mix = min(1.0, k*2.5)
    return f*(1 - mix) + f2*mix


PAPER_SEC = 0.90
_NOISE = {}


def _paper_noise(h, w):
    if (h, w) not in _NOISE:
        rng = np.random.default_rng(5)
        n = rng.random((h//90 + 2, w//90 + 2)).astype(np.float32)
        n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), 30)
        n = (n - n.min())/(n.max() - n.min() + 1e-6)
        _NOISE[(h, w)] = n
    return _NOISE[(h, w)]


def paper_fade(A, B, u):
    """Рисунок уходит в бумагу, как стёртый: сначала заливки и тени, тушь — последней; новый проступает наоборот:
    сначала линии тушью, потом заливки (рисунок «рисуется»). Пятна — крупный мягкий шум, чтобы не было ряби."""
    h, w = A.shape[:2]
    n = _paper_noise(h, w)
    src, v = (A, u*2) if u < 0.5 else (B, (u - 0.5)*2)
    lum = cv2.GaussianBlur(src.mean(2), (0, 0), 2)/255
    dark = np.clip((0.97 - lum)/0.6, 0, 1)
    if u < 0.5:
        key = 0.65*dark + 0.35*n
        m = np.clip((v*1.35 - key)/0.3, 0, 1)
        return A*(1 - m[..., None]) + PAPER*m[..., None]
    key = 0.65*(1 - dark) + 0.35*n
    m = np.clip((v*1.35 - key)/0.3, 0, 1)
    return PAPER*(1 - m[..., None]) + B*m[..., None]


TRANSITION_SEC = {"push": PUSH_SEC, "slash": SLASH_SEC, "iris": IRIS_SEC, "split": SPLIT_SEC,
                  "defocus": DEFOCUS_SEC, "paper": PAPER_SEC}


def transition(kind, A, B, u, **kw):
    fn = {"push": push, "slash": slash, "iris": iris, "split": split, "defocus": defocus, "paper": paper_fade}[kind]
    return fn(A, B, u, **kw)


# --------------------------------------------------------------------------- рисованные сцены

class Battery:
    """Батарейка: контур рисуется пером, деления встают по одному (pop) на свои моменты.
    fills — [(t, tone)] на каждое деление; label — функция t -> строка счётчика (или None)."""

    def __init__(self, cx=W/2, cy=H*0.56, bw=900, bh=330, n=10, t_draw=0.0, fills=(), seed=11):
        self.cx, self.cy, self.bw, self.bh, self.n = cx, cy, bw, bh, n
        self.t_draw, self.fills, self.seed = t_draw, list(fills), seed

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        x0, y0 = self.cx - self.bw/2, self.cy - self.bh/2
        x1, y1 = self.cx + self.bw/2, self.cy + self.bh/2
        s = boil_seed(t, self.seed)
        draw = ease_out((t - self.t_draw)/0.6, 2)
        pad, gap = 26, 14
        cw = (self.bw - 2*pad - gap*(self.n - 1))/self.n
        for i, (ti, tone) in enumerate(self.fills[:self.n]):
            k = (t - ti)/0.16
            if k <= 0:
                continue
            sc = back_out(min(1, k), 2.2)
            sx0 = x0 + pad + i*(cw + gap)
            ccx, ccy = sx0 + cw/2, self.cy
            hw, hh = cw/2*sc, (self.bh/2 - pad)*sc
            pts = rrect(ccx - hw, ccy - hh, ccx + hw, ccy + hh, min(10, hw*0.3))
            ink_fill(f, wobble(pts, s + i, amp=1.0, closed=True), TONE[tone])
            ink_line(f, pts, s + 100 + i, thick=4, closed=True, amp=1.0)
        body = rrect(x0, y0, x1, y1, 34)
        ink_line(f, body, s, thick=9, closed=True, amp=2.2, upto=draw)
        nub = rrect(x1 + 4, self.cy - 60, x1 + 52, self.cy + 60, 14)
        if draw >= 1:
            ink_line(f, nub, s + 1, thick=8, closed=True, amp=1.6)
        return f


def _figure(f, cx, cy, s, fill, seed, cat=False):
    """Человечек-значок тушью (голова и плечи) или котик (уши) — для сетки «1 из 100»."""
    hr = (0.30 if cat else 0.25)*s
    head = (cx, cy - 0.40*s)
    body = rrect(cx - 0.38*s, cy + 0.0*s, cx + 0.38*s, cy + 0.70*s, 0.24*s)
    hp = circle_pts(head[0], head[1], hr, 20)
    if cat:
        e1 = [(head[0] - hr*0.95, head[1] - hr*0.25), (head[0] - hr*0.75, head[1] - hr*1.55),
              (head[0] - hr*0.10, head[1] - hr*0.85)]
        e2 = [(head[0] + hr*0.95, head[1] - hr*0.25), (head[0] + hr*0.75, head[1] - hr*1.55),
              (head[0] + hr*0.10, head[1] - hr*0.85)]
        for e in (e1, e2):
            ink_fill(f, e, fill)
            ink_line(f, e, seed + 7, thick=3, closed=True, amp=0.6)
    ink_fill(f, body, fill)
    ink_fill(f, hp, fill)
    ink_line(f, body, seed, thick=3, closed=True, amp=0.7)
    ink_line(f, hp, seed + 1, thick=3, closed=True, amp=0.7)


class People:
    """Сетка rows×cols значков: все белые, потом волна закрашивает их серым (по столбцам сверху вниз, с отскоком);
    special — индекс котика тёплым тоном, он встаёт первым и не закрашивается."""

    def __init__(self, rows=10, cols=10, cx=W*0.5, cy=H*0.52, cell=78, t_in=0.0, t_fill=1.2, fill_sec=1.6,
                 special=None, seed=21):
        self.rows, self.cols, self.cx, self.cy, self.cell = rows, cols, cx, cy, cell
        self.t_in, self.t_fill, self.fill_sec, self.seed = t_in, t_fill, fill_sec, seed
        self.special = rows*cols - 1 if special is None else special

    def pos(self, i):
        r, c = divmod(i, self.cols)
        return (self.cx + (c - (self.cols - 1)/2)*self.cell, self.cy + (r - (self.rows - 1)/2)*self.cell*1.22)

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        n = self.rows*self.cols
        for i in range(n):
            r, c = divmod(i, self.cols)
            appear = self.t_in + (r + c)*0.018                           # вход волной по диагонали
            k = (t - appear)/0.18
            if k <= 0:
                continue
            sc = back_out(min(1, k), 2.0)
            x, y = self.pos(i)
            if i == self.special:
                pulse = 1 + 0.06*math.sin(max(0.0, t - self.t_fill)*6)
                _figure(f, x, y, self.cell*0.86*sc*pulse, TONE["orange"], s + i, cat=True)
                continue
            order = (c*self.rows + r)/n                                  # волна: столбец за столбцом, сверху вниз
            v = (t - self.t_fill - order*self.fill_sec)/0.14
            tone = np.float32(TONE["white"])
            bump = 1.0
            if v > 0:
                tone = tone + (np.float32(TONE["grey"]) - tone)*ease_out(min(1, v))
                bump = 1 + 0.18*math.sin(math.pi*min(1, v))
            _figure(f, x, y, self.cell*0.74*sc*bump, tuple(tone), s + i)
        return f


class Graph:
    """График: оси рисуются, кривые ведёт перо по моментам (t0, t1) с точкой на кончике, подписи пишутся по буквам.
    curves — [{"pts": [(x 0..1, y 0..1)], "tone": "red", "t0": .., "t1": .., "label": "…", "at": (x, y)}]."""

    def __init__(self, box=(330, 170, 1650, 900), t_axes=0.0, curves=(), xlabel="время", seed=31):
        self.box, self.t_axes, self.curves, self.xlabel, self.seed = box, t_axes, list(curves), xlabel, seed

    def _px(self, p):
        x0, y0, x1, y1 = self.box
        return (x0 + p[0]*(x1 - x0), y1 - p[1]*(y1 - y0))

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        x0, y0, x1, y1 = self.box
        k = ease_out((t - self.t_axes)/0.45, 2)
        ink_line(f, [(x0, y0 - 30), (x0, y1)], s, thick=7, amp=1.5, upto=k)
        ink_line(f, [(x0, y1), (x1 + 30, y1)], s + 1, thick=7, amp=1.5, upto=k)
        if k >= 1:
            ink_line(f, [(x1 + 6, y1 - 16), (x1 + 32, y1), (x1 + 6, y1 + 16)], s + 2, thick=6, amp=0.8)
            ink_line(f, [(x0 - 16, y0 - 4), (x0, y0 - 32), (x0 + 16, y0 - 4)], s + 3, thick=6, amp=0.8)
            hand_text(f, self.xlabel, x1 - 10, y1 + 52, 58, t, self.t_axes + 0.45, anchor="rm")
        for j, c in enumerate(self.curves):
            u = (t - c["t0"])/(c["t1"] - c["t0"])
            if u <= 0:
                continue
            pts = [self._px(p) for p in c["pts"]]
            pts = _smooth(pts)
            p = ink_line(f, pts, s + 10 + j, thick=11, color=TONE[c["tone"]], amp=1.2, upto=min(1, ease_io(u)))
            if u < 1 and len(p):
                tip = p[-1]
                cv2.circle(f, (int(tip[0]), int(tip[1])), 13, tuple(float(v) for v in INK), -1, cv2.LINE_AA)
            if c.get("label") and u > 0.6:
                lx, ly = self._px(c["at"])
                hand_text(f, c["label"], lx, ly, 62, t, c["t0"] + 0.6*(c["t1"] - c["t0"]), anchor="lm")
        return f


def _smooth(pts, n=80):
    pts = np.asarray(pts, np.float32)
    if len(pts) < 3:
        return pts
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    q = np.linspace(0, s[-1], n)
    x, y = np.interp(q, s, pts[:, 0]), np.interp(q, s, pts[:, 1])
    k = np.ones(7)/7
    x = np.convolve(np.pad(x, 3, mode="edge"), k, "valid")
    y = np.convolve(np.pad(y, 3, mode="edge"), k, "valid")
    return np.stack([x, y], 1)


class Meter:
    """Шкала поверх рисунка: убывает рывками на ударах hits=[t…]; на ударе — вспышка бумагой, лучи тушью у
    кромки, встряска шкалы. Подпись — жирным словом (BoldWords) снаружи."""

    def __init__(self, box=(560, 70, 1360, 140), hits=(), steps=None, tone="red", seed=41, t_in=0.0):
        self.box, self.hits, self.tone, self.seed, self.t_in = box, list(hits), tone, seed, t_in
        self.steps = steps or [1 - (i + 1)/(len(self.hits) + 1) for i in range(len(self.hits))]

    def level(self, t):
        lv = 1.0
        for th, st in zip(self.hits, self.steps):
            if t >= th:
                lv = st + (lv - st)*math.exp(-(t - th)/0.06)
        return lv

    def shake(self, t):
        d = 0.0
        for th in self.hits:
            u = t - th
            if 0 <= u < 0.3:
                d += 14*math.exp(-u/0.07)*math.sin(2*math.pi*22*u)
        return d

    def frame(self, t, base):
        f = base.copy()
        if t < self.t_in:
            return f
        s = boil_seed(t, self.seed)
        k = back_out(min(1, (t - self.t_in)/0.25), 1.6)
        x0, y0, x1, y1 = self.box
        dx = self.shake(t)
        cy = (y0 + y1)/2
        hw = (x1 - x0)/2*k
        cx = (x0 + x1)/2 + dx
        bx0, bx1 = cx - hw, cx + hw
        inner = rrect(bx0 + 10, y0 + 10, bx0 + 10 + (bx1 - bx0 - 20)*self.level(t), y1 - 10, 10)
        bg = rrect(bx0, y0, bx1, y1, 18)
        ink_fill(f, bg, TONE["white"])
        if self.level(t) > 0.01:
            ink_fill(f, inner, TONE[self.tone])
        ink_line(f, bg, s, thick=7, closed=True, amp=1.4)
        for th in self.hits:
            u = t - th
            if 0 <= u < 0.22:
                fl = (1 - u/0.22)
                # вспышка — бумагой поверх полосы, лучи тушью от правого края заливки
                xe = bx0 + 10 + (bx1 - bx0 - 20)*self.level(t)
                m = np.zeros(f.shape[:2], np.float32)
                cv2.fillPoly(m, [np.int32(np.asarray(bg))], 1.0, cv2.LINE_AA)
                f[:] = f*(1 - 0.75*fl*m[..., None]) + PAPER*0.75*fl*m[..., None]
                rng = np.random.default_rng(int(th*1000))
                for a in rng.uniform(0, 2*math.pi, 9):
                    r0, r1 = 40 + 50*(1 - fl), 95 + 110*(1 - fl)
                    ink_line(f, [(xe + r0*math.cos(a), cy + r0*math.sin(a)), (xe + r1*math.cos(a), cy + r1*math.sin(a))],
                             int(a*100), thick=6, amp=0.5)
        return f


# --------------------------------------------------------------------------- жирный текст по словам

class BoldWords:
    """Жирная строка по словам: каждое слово встаёт на своё время (times), стиль focus | pop | drop.
    Один цвет: белый с чёрной обводкой и тенью (long_fx)."""

    def __init__(self, text, cx, cy, times, size=120, style="focus", t_out=None):
        self.words = text.split()
        self.times, self.style, self.size, self.t_out = list(times), style, size, t_out
        self.f = long_fx._font(size)
        sp = self.f.getlength(" ")
        ws = [self.f.getlength(w) for w in self.words]
        total = sum(ws) + sp*(len(ws) - 1)
        x = cx - total/2
        self.pos = []
        for w in ws:
            self.pos.append(x + w/2)
            x += w + sp
        self.cy = cy
        self.g = [long_fx._glyph_rgba(w, self.f, size)[0] for w in self.words]
        self.blur = {}

    def _blurred(self, i, s):
        key = (i, int(s))
        if key not in self.blur:
            self.blur[key] = cv2.GaussianBlur(self.g[i], (0, 0), max(0.1, int(s)))
        return self.blur[key]

    def composite(self, f, t):
        out = f
        fade, sk = 1.0, 1.0
        if self.t_out is not None and t > self.t_out:
            v = min(1, (t - self.t_out)/0.25)
            fade, sk = 1 - ease_out(v), 1 - 0.2*ease_out(v)
            if fade <= 0.01:
                return f
        for i, ti in enumerate(self.times):
            u = t - ti
            if u <= 0:
                continue
            x = W/2 + (self.pos[i] - W/2)*sk
            if self.style == "focus":                     # из расфокуса и чуть крупнее (образец: 0,15 с)
                v = ease_out(min(1, u/0.18))
                g = self._blurred(i, 9*(1 - v)) if v < 1 else self.g[i]
                out = long_fx._paste(out, g, x, self.cy, scale=(1.14 - 0.14*v)*sk, alpha=min(1, v*1.6)*fade)
            elif self.style == "pop":
                v = min(1, u/0.2)
                out = long_fx._paste(out, self.g[i], x, self.cy + 10*(1 - v), scale=max(0.05, back_out(v, 2.0))*sk,
                                     rot=(6 if i % 2 else -6)*(1 - v), alpha=fade)
            else:                                         # drop: падает сверху и встаёт с тряской
                v = min(1, u/0.16)
                y = self.cy - 120*(1 - ease_out(v, 2))
                jit = 0 if u < 0.16 else 6*math.exp(-(u - 0.16)/0.07)*math.sin(2*math.pi*18*(u - 0.16))
                out = long_fx._paste(out, self.g[i], x, y + jit, scale=sk, alpha=min(1, v*2)*fade, blur_x=0)
        return out
