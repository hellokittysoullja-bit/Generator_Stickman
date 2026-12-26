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
import paper as paper_color

W, H = 1920, 1080
PAPER = np.float32(paper_color.color())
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


_PAPER_TPL = {}


def paper(h=H, w=W):
    """Чистый лист кадра. Заготовка на размер — одна на процесс, наружу всегда копия (05.12: раньше zeros + PAPER на
    каждом кадре, 24 мс против 4; значения те же байт в байт — каждый пиксель ровно PAPER float32)."""
    tpl = _PAPER_TPL.get((h, w))
    if tpl is None:
        tpl = _PAPER_TPL[(h, w)] = np.zeros((h, w, 3), np.float32) + PAPER
        tpl.flags.writeable = False                    # заготовку не испортить: правят только копию
    return tpl.copy()


# --------------------------------------------------------------------------- лист в клетку (07.12)
# Владелец 07.12 по образцу конкурента: «столбики оформлялись как на бумажном листике», на нашей кремовой бумаге.
GRID = np.float32((214, 224, 236))
SHEET = np.float32((253, 252, 248))
# скотч — не жёлтый, как у конкурента: голубой и тёмно-розовый, чередуются от листа к листу (владелец 07.12)
TAPE = {"blue": np.float32((150, 190, 226)), "pink": np.float32((206, 112, 140))}


def grid_sheet(f, box, t, title=None, tilt=-1.2, seed=7, tape="blue"):
    """Лист в клетку на бумаге кадра f: мягкая тень, клетка, край тушью, полоска скотча сверху, заголовок от руки.
    f меняется на месте и возвращается."""
    x0, y0, x1, y1 = (int(v) for v in box)
    sh = np.zeros(f.shape[:2], np.float32)
    cv2.rectangle(sh, (x0 + 14, y0 + 18), (x1 + 14, y1 + 18), 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 16)*0.22
    f *= (1 - sh[..., None])
    m = np.zeros(f.shape[:2], np.uint8)
    cv2.rectangle(m, (x0, y0), (x1, y1), 255, -1)
    lay = np.zeros_like(f) + SHEET
    for gx in range(x0, x1, 46):
        cv2.line(lay, (gx, y0), (gx, y1), GRID.tolist(), 2)
    for gy in range(y0, y1, 46):
        cv2.line(lay, (x0, gy), (x1, gy), GRID.tolist(), 2)
    R = cv2.getRotationMatrix2D(((x0 + x1)/2, (y0 + y1)/2), tilt, 1.0)
    m = cv2.warpAffine(m, R, (f.shape[1], f.shape[0]))
    lay = cv2.warpAffine(lay, R, (f.shape[1], f.shape[0]))
    a = (m.astype(np.float32)/255)[..., None]
    f[:] = f*(1 - a) + lay*a
    c = np.c_[np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]), np.ones(4)] @ R.T
    ink_line(f, [tuple(p) for p in c], boil_seed(t, seed), thick=5, closed=True, amp=1.0)
    cx = (x0 + x1)/2
    tp = np.zeros(f.shape[:2], np.uint8)
    cv2.rectangle(tp, (int(cx - 80), y0 - 26), (int(cx + 80), y0 + 22), 255, -1)
    tp = cv2.warpAffine(tp, cv2.getRotationMatrix2D((cx, y0), tilt + 3, 1.0), (f.shape[1], f.shape[0]))
    ta = (tp.astype(np.float32)/255*0.78)[..., None]
    f[:] = f*(1 - ta) + TAPE[tape]*ta
    if title:
        hand_text(f, title, cx, y0 + 92, 96, t, 0.0, anchor="mm")
    return f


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
    rng = np.random.default_rng(abs(int(seed)))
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


HAND_DEADLINE = None   # 10.12: конец плана (с плана), ставит long_draw.Draw — подпись успевает дописаться и прочитаться
HAND_READ = 0.7


def hand_text(img, text, x, y, size, t=0.0, t0=0.0, per=0.05, anchor="lm", color=INK):
    """Подпись от руки (Caveat), пишется по буквам с t0: буква проявляется за 0,12 с. Если до конца плана
    (HAND_DEADLINE) не успевает дописаться и простоять HAND_READ, пишется быстрее, а то и сразу целиком."""
    if HAND_DEADLINE is not None and per > 0 and text:
        avail = HAND_DEADLINE - HAND_READ - 0.12 - t0
        if avail < len(text)*per:
            per = max(0.0, avail/len(text)) if avail >= len(text)*0.012 else 0.0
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


def push(A, B, u, direction="up", tilt=0.0, seed=0, fps=30, sec=PUSH_SEC):
    """Толчок: A уезжает, B входит следом без зазора; шов — линия тушью; смаз по скорости; tilt — поворот в
    градусах, который за переход возвращается в 0 (как в образце 8,9 с). sec — длина перехода (смаз по ней)."""
    h, w = A.shape[:2]
    e = ease_io(u)
    de = ease_io(min(1, u + 1/(fps*sec))) - e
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


ZOOM_SEC = 0.28


def _zoom_about(img, k, cx, cy):
    h, w = img.shape[:2]
    M = np.float32([[k, 0, cx*(1 - k)], [0, k, cy*(1 - k)]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def zoom(A, B, u, center=None, n=14, **_):
    """Влёт в деталь (10.12, по образцу владельца — так входят в текст статьи): A летит на камеру к точке center с
    радиальным смазом, на середине — B, который долетает из крупного и садится, смаз гаснет. Точка — то, что
    связывает две мысли (карточка статьи → её строки)."""
    h, w = A.shape[:2]
    cx, cy = center or (w/2, h/2)
    if u < 0.5:
        v = ease_io(u*2)
        src, k, spread = A, 1 + 0.9*v**2, 0.22*v
    else:
        v = 1 - ease_out((u - 0.5)*2)
        src, k, spread = B, 1 + 0.35*v, 0.18*v
    f = _zoom_about(src, k, cx, cy)
    if spread > 0.01:                                      # радиальный смаз: среднее копий, увеличенных от центра
        small = cv2.resize(f, (w//3, h//3), interpolation=cv2.INTER_AREA)
        acc = small.astype(np.float32).copy()
        for i in range(1, n):
            acc += _zoom_about(small, 1 + spread*i/(n - 1), cx/3, cy/3)
        blur = cv2.resize(cv2.GaussianBlur(acc/n, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_LINEAR)
        mix = min(1.0, spread/0.12)
        f = f*(1 - mix) + blur*mix
    return f


TRANSITION_SEC = {"push": PUSH_SEC, "slash": SLASH_SEC, "iris": IRIS_SEC, "split": SPLIT_SEC,
                  "defocus": DEFOCUS_SEC, "paper": PAPER_SEC, "zoom": ZOOM_SEC}


def transition(kind, A, B, u, **kw):
    fn = {"push": push, "slash": slash, "iris": iris, "split": split, "defocus": defocus, "paper": paper_fade,
          "zoom": zoom}[kind]
    return fn(A, B, u, **kw)


# --------------------------------------------------------------------------- рисованные сцены

def shade(c, k):
    """Тон светлее (k > 1) или темнее (k < 1) — объём заливки."""
    return tuple(float(min(255.0, max(0.0, v*k + (18 if k > 1 else 0)))) for v in c)


def card(f, box, tone, seed, r=24, shadow=True, thick=6, alpha=1.0):
    """Карточка с деталями (владелец 11.12, «как у конкурента»): мягкая тень, заливка тоном, светлая полоса сверху,
    тень снизу, контур тушью."""
    x0, y0, x1, y1 = box
    c = TONE[tone] if isinstance(tone, str) else tone
    if shadow:
        sh = np.zeros(f.shape[:2], np.float32)
        cv2.rectangle(sh, (int(x0 + 10), int(y0 + 16)), (int(x1 + 10), int(y1 + 16)), 1.0, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), 12)[..., None]*0.20*alpha
        f[:] = f*(1 - sh)
    pts = rrect(x0, y0, x1, y1, r)
    ink_fill(f, pts, c)
    hh = (y1 - y0)
    ink_fill(f, rrect(x0 + 10, y0 + 8, x1 - 10, y0 + max(10, hh*0.22), min(r, hh*0.1)), shade(c, 1.12))
    ink_fill(f, rrect(x0 + 8, y1 - max(8, hh*0.16), x1 - 8, y1 - 6, min(r, hh*0.08)), shade(c, 0.86))
    ink_line(f, pts, seed, thick=thick, closed=True, amp=1.0)


def charge_tone(level):
    """Цвет заряда (владелец 11.12, по образцу конкурента: «сначала батарейка оранжевая, когда меньше заряда, а когда
    наполняется — зелёная»): мало — оранжевый, середина — жёлтый, полный — зелёный, плавно."""
    o, y, g = (np.float32(TONE[k]) for k in ("orange", "yellow", "green"))
    v = min(1.0, max(0.0, level))
    return tuple(o + (y - o)*(v/0.5)) if v < 0.5 else tuple(y + (g - y)*((v - 0.5)/0.5))


def _bolt(f, cx, cy, s, seed, alpha=1.0):
    """Молния зарядки тушью с жёлтой заливкой."""
    pts = [(cx + s*x, cy + s*y) for x, y in ((0.10, -1.0), (-0.45, 0.12), (-0.02, 0.12), (-0.18, 1.0), (0.48, -0.18),
                                               (0.05, -0.18), (0.22, -1.0))]
    if alpha < 1.0:
        base = f.copy()
    ink_fill(f, pts, TONE["yellow"])
    ink_line(f, pts, seed, thick=5, closed=True, amp=0.8)
    if alpha < 1.0:
        f[:] = base*(1 - alpha) + f*alpha


class Battery:
    """Батарейка: контур рисуется пером, деления встают по одному (pop) на свои моменты.
    fills — [(t, tone)] на каждое деление. 11.12, владелец по образцу конкурента: цвет всей батарейки — от заряда
    (charge_tone: оранжевый → жёлтый → зелёный, перекрашивается, пока наполняется), больше деталей: второй контур
    внутри, блик стекла, объём делений (светлый верх, тень низа), закрашенный контакт, тень под батарейкой, молния,
    пока заряд растёт. keep_tones — прежний вид: у каждого деления свой тон из fills."""

    def __init__(self, cx=W/2, cy=H*0.56, bw=1240, bh=440, n=10, t_draw=0.0, fills=(), seed=11, keep_tones=False):
        self.cx, self.cy, self.bw, self.bh, self.n = cx, cy, bw, bh, n
        self.t_draw, self.fills, self.seed, self.keep = t_draw, list(fills), seed, keep_tones

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        x0, y0 = self.cx - self.bw/2, self.cy - self.bh/2
        x1, y1 = self.cx + self.bw/2, self.cy + self.bh/2
        s = boil_seed(t, self.seed)
        draw = ease_out((t - self.t_draw)/0.6, 2)
        if not self.keep and draw > 0:                       # мягкая тень под батарейкой
            sh = np.zeros(f.shape[:2], np.float32)
            cv2.ellipse(sh, (int(self.cx), int(y1 + 34)), (int(self.bw*0.46), 26), 0, 0, 360, 1.0, -1)
            sh = cv2.GaussianBlur(sh, (0, 0), 18)[..., None]*0.18*draw
            f[:] = f*(1 - sh)
        pad, gap = 26, 14
        cw = (self.bw - 2*pad - gap*(self.n - 1))/self.n
        lit = [(ti, tone) for ti, tone in self.fills[:self.n] if t > ti]
        level = len(lit)/max(1, self.n)
        col = charge_tone(level)
        for i, (ti, tone) in enumerate(self.fills[:self.n]):
            k = (t - ti)/0.16
            if k <= 0:
                continue
            sc = back_out(min(1, k), 2.2)
            sx0 = x0 + pad + i*(cw + gap)
            ccx, ccy = sx0 + cw/2, self.cy
            hw, hh = cw/2*sc, (self.bh/2 - pad)*sc
            pts = rrect(ccx - hw, ccy - hh, ccx + hw, ccy + hh, min(10, hw*0.3))
            c = TONE[tone] if self.keep else col
            ink_fill(f, wobble(pts, s + i, amp=1.0, closed=True), c)
            if not self.keep:                                # объём деления: светлый верх, тень низа
                top = rrect(ccx - hw*0.78, ccy - hh*0.86, ccx + hw*0.78, ccy - hh*0.55, min(6, hw*0.2))
                ink_fill(f, top, tuple(min(255.0, v*1.18 + 18) for v in c))
                bot = rrect(ccx - hw*0.9, ccy + hh*0.62, ccx + hw*0.9, ccy + hh*0.92, min(6, hw*0.2))
                ink_fill(f, bot, tuple(v*0.82 for v in c))
            ink_line(f, pts, s + 100 + i, thick=4, closed=True, amp=1.0)
        body = rrect(x0, y0, x1, y1, 34)
        if not self.keep and draw > 0:                       # блик стекла и второй контур внутри
            gl = rrect(x0 + 40, y0 + 18, x0 + self.bw*0.55, y0 + 34, 8)
            base = f.copy()
            ink_fill(f, gl, TONE["white"])
            f[:] = base*0.45 + f*0.55
            inner = rrect(x0 + 12, y0 + 12, x1 - 12, y1 - 12, 26)
            ink_line(f, inner, s + 3, thick=3, closed=True, amp=1.2, upto=draw, color=np.float32((120, 116, 122)))
        ink_line(f, body, s, thick=9, closed=True, amp=2.2, upto=draw)
        nub = rrect(x1 + 4, self.cy - 60, x1 + 52, self.cy + 60, 14)
        if draw >= 1:
            if not self.keep:
                ink_fill(f, nub, TONE["grey"])
            ink_line(f, nub, s + 1, thick=8, closed=True, amp=1.6)
        if not self.keep and lit:                            # молния, пока заряд растёт (0,9 с после деления)
            last = max(ti for ti, _ in lit)
            if t - last < 0.9 and len(lit) > 1 and len(lit) < self.n + 1:
                a = min(1.0, (t - last)/0.12)*min(1.0, (0.9 - (t - last))/0.25)
                _bolt(f, self.cx, self.cy, self.bh*0.30*back_out(min(1.0, (t - last)/0.2), 2.0), s + 7, alpha=a)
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
                 special=None, seed=21, fill_tone="grey", spare=()):
        # 11.12: fill_tone — цвет волны («почти всем» — тёплым), spare — индексы, что остаются белыми (не все)
        self.fill_tone, self.spare = fill_tone, set(spare)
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
            if v > 0 and i not in self.spare:
                tone = tone + (np.float32(TONE[self.fill_tone]) - tone)*ease_out(min(1, v))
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
            hand_text(f, self.xlabel, x1 - 10, y1 + 56, 68, t, self.t_axes + 0.45, anchor="rm")
        for j, c in enumerate(self.curves):
            if c.get("points"):
                self._points_curve(f, t, c, s + 10 + j)
                continue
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
                hand_text(f, c["label"], lx, ly, 74, t, c["t0"] + 0.6*(c["t1"] - c["t0"]), anchor="lm")
        return f


    SEG_SEC = 0.24          # линия добегает до следующей точки за столько (07.12: «динамичнее, как у конкурента»)

    def _points_curve(self, f, t, c, seed):
        """Кривая по точкам, каждая на своём слове: линия рывком бежит к точке, точка на кончике, заливка под линией,
        цифра над точкой выскакивает, в конце стрелка. c["points"] — [{"x", "y" 0..1, "label", "t"}]."""
        P = c["points"]
        tone = TONE[c.get("tone", "red")]
        pts, done = [], True
        for i, p in enumerate(P):
            if t < p["t"]:
                done = False
                break
            xy = self._px((p["x"], p["y"]))
            if i == 0:
                pts.append(xy)
                continue
            u = ease_out(min(1.0, (t - p["t"])/self.SEG_SEC), 2)
            a = pts[-1]
            pts.append((a[0] + (xy[0] - a[0])*u, a[1] + (xy[1] - a[1])*u))
            if u < 1:
                done = False
                break
        if not pts:
            return
        x0, y0, x1, y1 = self.box
        if len(pts) > 1:
            poly = np.int32([(pts[0][0], y1)] + [(int(x), int(y)) for x, y in pts] + [(pts[-1][0], y1)])
            lay = f.copy()
            cv2.fillPoly(lay, [poly], tuple(float(v) for v in tone), cv2.LINE_AA)
            f[:] = f*0.82 + lay*0.18
            ink_line(f, pts, seed, thick=11, color=tone, amp=1.0)
        for i, p in enumerate(P):
            if t < p["t"] or i >= len(pts):
                continue
            xy = self._px((p["x"], p["y"]))
            reached = i == 0 or (i < len(pts) and abs(pts[i][0] - xy[0]) < 2)
            if not reached:
                continue
            k = back_out(min(1.0, (t - p["t"] - (0 if i == 0 else self.SEG_SEC*0.8))/0.18), 2.2)
            if k > 0:
                cv2.circle(f, (int(xy[0]), int(xy[1])), int(15*k), tuple(float(v) for v in INK), -1, cv2.LINE_AA)
                if p.get("label"):
                    hand_text(f, p["label"], xy[0], xy[1] - 62*k, int(110*max(0.3, k)), t, p["t"], per=0.0, anchor="mm")
        last = max((i for i, p in enumerate(P) if t >= p["t"] and i < len(pts)), default=None)
        if last is not None and len(pts) > 1:            # 09.12: от последней точки расходится кольцо — график живой
            xy = self._px((P[last]["x"], P[last]["y"]))
            u = ((t - P[last]["t"] - 0.3) % 1.15)/1.15
            if t - P[last]["t"] > 0.3:
                lay = f.copy()
                cv2.circle(lay, (int(xy[0]), int(xy[1])), int(16 + 34*u), tuple(float(v) for v in tone), 4, cv2.LINE_AA)
                a = 0.55*(1 - u)
                f[:] = f*(1 - a) + lay*a
        tip = pts[-1]
        if not done:
            cv2.circle(f, (int(tip[0]), int(tip[1])), 13, tuple(float(v) for v in tone), -1, cv2.LINE_AA)
        elif len(pts) > 1:
            a, b = pts[-2], pts[-1]
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            _arrow_head(f, b, ang, seed + 5, size=34, thick=9, color=tone)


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

    def __init__(self, box=(560, 70, 1360, 140), hits=(), steps=None, tone="red", seed=41, t_in=0.0, label=None):
        self.box, self.hits, self.tone, self.seed, self.t_in = box, list(hits), tone, seed, t_in
        self.label = label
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
        if self.label:                                  # подпись шкалы от руки над ней, слева
            hand_text(f, self.label, x0 + 6, y0 - 46, 72, t, self.t_in + 0.1, anchor="lm")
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


def _pop(t, t0, sec=0.18, s=2.0):
    """Масштаб появления с отскоком (0 до t0)."""
    return 0.0 if t < t0 else back_out(min(1.0, (t - t0)/sec), s)


def _arrow_head(f, tip, ang, seed, size=26, thick=6, color=INK):
    a1, a2 = ang + math.radians(150), ang - math.radians(150)
    ink_line(f, [(tip[0] + size*math.cos(a1), tip[1] + size*math.sin(a1)), tip,
                 (tip[0] + size*math.cos(a2), tip[1] + size*math.sin(a2))], seed, thick=thick, amp=0.6, color=color)


class Bars:
    """Столбики сравнения: растут со дна до своей доли на своём слове; подпись под столбиком от руки.
    bars — [{"value": 0..1, "tone", "label", "t"}]."""

    def __init__(self, bars, box=(360, 230, 1560, 880), seed=51, pop=False):
        self.bars, self.box, self.seed = list(bars), box, seed
        self.pop = pop          # 07.12: столбик выстреливает за 0,3 с с отскоком, над ним цифра (владелец: «динамичнее»)

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        x0, y0, x1, y1 = self.box
        n = len(self.bars)
        slot = (x1 - x0)/n
        bw = min(260, slot*0.55)
        ink_line(f, [(x0 - 30, y1), (x1 + 30, y1)], s, thick=7, amp=1.4)
        for i, b in enumerate(self.bars):
            if t < b["t"]:
                continue
            cx = x0 + slot*(i + 0.5)
            if self.pop:
                u = (t - b["t"])/0.30
                top = y1 - (y1 - y0)*b["value"]*back_out(u, 1.9)
            else:
                u = ease_out((t - b["t"])/0.55, 3)
                top = y1 - (y1 - y0)*b["value"]*min(1.0, u*1.04 if u < 0.96 else 1.0)
            if y1 - top > 6:
                pts = rrect(cx - bw/2, top, cx + bw/2, y1, 12)
                ink_fill(f, wobble(pts, s + i, amp=1.0, closed=True), TONE[b.get("tone", "grey")])
                ink_line(f, pts, s + 10 + i, thick=6, closed=True, amp=1.2)
            if b.get("label"):
                hand_text(f, b["label"], cx, y1 + 66, 80, t, b["t"] + 0.15, anchor="mm")
            if b.get("value_label") and t >= b["t"] + 0.22:              # цифра над столбиком — только звучащая
                k = back_out(min(1.0, (t - b["t"] - 0.22)/0.18), 2.4)
                bob = 5*math.sin(2*math.pi*(t - b["t"])/1.6) if self.pop and t - b["t"] > 0.5 else 0.0   # 09.12: цифра дышит
                hand_text(f, b["value_label"], cx, top - 78*k + bob, int(132*max(0.3, k)), t, b["t"] + 0.22, per=0.0,
                          anchor="mm")
        return f


class Pie:
    """Доля кругом: круг рисуется пером, потом сектор заполняется от 12 часов до share на своём слове."""

    def __init__(self, share, t_fill, tone="orange", label=None, cx=W/2, cy=H*0.56, r=300, t_draw=0.0, seed=61):
        self.share, self.t_fill, self.tone, self.label = share, t_fill, tone, label
        self.cx, self.cy, self.r, self.t_draw, self.seed = cx, cy, r, t_draw, seed

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        u = ease_io((t - self.t_fill)/0.8)
        if u > 0:
            a1 = -math.pi/2 + 2*math.pi*self.share*u
            pts = [(self.cx, self.cy)] + [(self.cx + self.r*math.cos(a), self.cy + self.r*math.sin(a))
                                           for a in np.linspace(-math.pi/2, a1, max(3, int(80*self.share*u)))]
            ink_fill(f, pts, TONE[self.tone])
            ink_line(f, [(self.cx, self.cy), (self.cx, self.cy - self.r)], s + 3, thick=5, amp=0.8)
            ink_line(f, [(self.cx, self.cy), pts[-1]], s + 4, thick=5, amp=0.8)
        ink_line(f, circle_pts(self.cx, self.cy, self.r, 72), s, thick=8, closed=True, amp=1.8,
                 upto=ease_out((t - self.t_draw)/0.6, 2))
        if self.label and u >= 1:
            a = -math.pi/2 + math.pi*self.share
            hand_text(f, self.label, self.cx + (self.r + 70)*math.cos(a), self.cy + (self.r + 40)*math.sin(a), 70, t,
                      self.t_fill + 0.8, anchor="lm" if math.cos(a) >= 0 else "rm")
        return f


class Scales:
    """Весы: стойка и коромысло, на чашах подписи от руки (на своих словах); на tip_t коромысло перевешивает в сторону
    tip (-1 влево, 1 вправо) с перелётом и покачиванием."""

    def __init__(self, left, right, tip=1, tip_t=None, cx=W/2, cy=H*0.40, seed=71):
        self.left, self.right, self.tip, self.tip_t = left, right, tip, tip_t
        self.cx, self.cy, self.seed = cx, cy, seed

    def angle(self, t):
        if self.tip_t is None or t < self.tip_t:
            return 2.0*math.sin(t*2.2)                    # пока не решено — чуть качается
        u = t - self.tip_t
        target = 14*self.tip
        return target*(1 - math.exp(-u/0.12)*math.cos(2*math.pi*2.2*u))

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        cx, cy, L = self.cx, self.cy, 520
        card(f, (cx - 180, cy + 420, cx + 180, cy + 462), "grey", s + 9, r=16)       # 11.12: подставка с объёмом
        ink_fill(f, rrect(cx - 12, cy, cx + 12, cy + 425, 8), shade(TONE["grey"], 0.9))
        ink_line(f, rrect(cx - 12, cy, cx + 12, cy + 425, 8), s, thick=6, closed=True, amp=0.8)
        cv2.circle(f, (int(cx), int(cy)), 16, tuple(float(c) for c in INK), -1, cv2.LINE_AA)
        a = math.radians(self.angle(t))
        ends = [(cx - L*math.cos(a), cy - L*math.sin(a)), (cx + L*math.cos(a), cy + L*math.sin(a))]
        ink_line(f, ends, s + 2, thick=10, amp=1.2)
        for k, (side, e) in enumerate(((self.left, ends[0]), (self.right, ends[1]))):
            px, py = e
            bowl_y = py + 190
            ink_line(f, [(px, py), (px - 120, bowl_y)], s + 3 + k, thick=4, amp=0.6)
            ink_line(f, [(px, py), (px + 120, bowl_y)], s + 5 + k, thick=4, amp=0.6)
            bowl = [(px - 160, bowl_y)] + [(px + 160*math.cos(q), bowl_y + 60*math.sin(q))
                                           for q in np.linspace(math.pi, 0, 18)[::-1]][::-1] + [(px + 160, bowl_y)]
            ink_fill(f, bowl, TONE[side.get("tone", "white")])
            ink_line(f, bowl, s + 7 + k, thick=7, closed=True, amp=1.0)
            wt = _pop(t, side.get("t", 0.0))                # 11.12: гиря на чаше — вес стороны (тяжелее у той, что перевесит)
            if wt > 0:
                heavy = (k == 1) == (self.tip > 0)
                gw, gh = (120 if heavy else 74)*wt, (96 if heavy else 58)*wt
                g = rrect(px - gw/2, bowl_y - gh, px + gw/2, bowl_y + 4, 14)
                ink_fill(f, g, shade(TONE[side.get("weight", "orange" if heavy else "blue")], 1.0))
                ink_fill(f, rrect(px - gw/2 + 8, bowl_y - gh + 6, px + gw/2 - 8, bowl_y - gh + 6 + gh*0.2, 6),
                         shade(TONE[side.get("weight", "orange" if heavy else "blue")], 1.15))
                ink_line(f, g, s + 60 + k, thick=5, closed=True, amp=0.8)
            if side.get("label"):
                hand_text(f, side["label"], px, bowl_y + 125, 84, t, side.get("t", 0.0), anchor="mm")
        return f


class Timeline:
    """Линия времени: стрелка ведётся пером, отметки встают на своих словах точкой с подписью (сверху и снизу через
    одну). marks — [{"x": 0..1, "label", "t", "tone"?}]."""

    def __init__(self, marks, y=H*0.58, x0=200, x1=1720, t_draw=0.0, seed=81):
        self.marks, self.y, self.x0, self.x1, self.t_draw, self.seed = list(marks), y, x0, x1, t_draw, seed

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        k = ease_out((t - self.t_draw)/0.6, 2)
        if k > 0:                                       # 11.12: дорога времени — полоса с объёмом, светлеет к концу
            xe = self.x0 + (self.x1 - self.x0)*k
            band = rrect(self.x0, self.y - 22, max(self.x0 + 30, xe), self.y + 22, 20)
            ink_fill(f, band, TONE["grey"])
            ink_fill(f, rrect(self.x0 + 8, self.y - 18, max(self.x0 + 30, xe) - 8, self.y - 8, 6), shade(TONE["grey"], 1.15))
            ink_line(f, band, s + 5, thick=5, closed=True, amp=1.0)
        if k >= 1:
            _arrow_head(f, (self.x1 + 30, self.y), 0.0, s + 1, size=40, thick=8)
        for i, m in enumerate(self.marks):
            sc = _pop(t, m["t"])
            if sc <= 0:
                continue
            x = self.x0 + (self.x1 - self.x0)*m["x"]
            r = 20*sc
            cv2.circle(f, (int(x), int(self.y)), int(r + 6), tuple(float(c) for c in INK), -1, cv2.LINE_AA)
            cv2.circle(f, (int(x), int(self.y)), max(1, int(r)), tuple(float(c) for c in TONE[m.get("tone", "orange")]),
                       -1, cv2.LINE_AA)
            up = i % 2 == 0
            ly = self.y - 110 if up else self.y + 110
            ink_line(f, [(x, self.y + (-30 if up else 30)), (x, ly + (48 if up else -48))], s + 10 + i, thick=4, amp=0.6)
            fw = ImageFont.truetype(HAND_FONT, 74).getlength(m["label"])
            hw = (fw/2 + 40)*sc
            card(f, (x - hw, ly - 46*sc, x + hw, ly + 46*sc), m.get("card", "white"), s + 30 + i, r=22)
            if sc >= 0.95:
                hand_text(f, m["label"], x, ly, 74, t, m["t"] + 0.1, anchor="mm")
        return f


class Cycle:
    """Замкнутый круг: узлы по кругу встают на своих словах, стрелки-дуги между ними ведёт перо; когда круг замкнут,
    по нему бежит точка — «снова и снова». nodes — [{"label", "t"}], t_loop — когда побежит точка."""

    def __init__(self, nodes, t_loop=None, cx=W/2, cy=H*0.58, r=300, seed=91):
        self.nodes, self.t_loop, self.cx, self.cy, self.r, self.seed = list(nodes), t_loop, cx, cy, r, seed

    def _p(self, a, r=None):
        r = self.r if r is None else r
        return (self.cx + r*math.cos(a), self.cy + r*math.sin(a))

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        n = len(self.nodes)
        angs = [-math.pi/2 + 2*math.pi*i/n for i in range(n)]
        gap = 0.42 if n <= 4 else 0.32
        for i in range(n):
            t_arc = self.nodes[(i + 1) % n]["t"] if i + 1 < n else (self.t_loop or self.nodes[-1]["t"] + 0.6)
            u = ease_io((t - (t_arc - 0.45))/0.45)
            if u <= 0:
                continue
            a0, a1 = angs[i] + gap, angs[i] + 2*math.pi/n - gap
            pts = [self._p(a) for a in np.linspace(a0, a0 + (a1 - a0)*u, 30)]
            ink_line(f, pts, s + i, thick=7, amp=0.9)
            if u >= 1:
                tip = pts[-1]
                _arrow_head(f, tip, a1 + math.pi/2, s + 20 + i)
        for i, nd in enumerate(self.nodes):
            sc = _pop(t, nd["t"])
            if sc <= 0:
                continue
            x, y = self._p(angs[i])
            fw = ImageFont.truetype(HAND_FONT, 76).getlength(nd["label"])
            w, h = max(300, fw + 70)*sc, 130*sc
            card(f, (x - w/2, y - h/2, x + w/2, y + h/2), nd.get("tone", "white"), s + 40 + i, r=30*sc)
            if sc >= 0.95:
                hand_text(f, nd["label"], x, y, 76, t, nd["t"] + 0.12, anchor="mm")
        if self.t_loop is not None and t >= self.t_loop:
            a = -math.pi/2 + (t - self.t_loop)*2.6
            x, y = self._p(a)
            cv2.circle(f, (int(x), int(y)), 22, tuple(float(c) for c in INK), -1, cv2.LINE_AA)
            cv2.circle(f, (int(x), int(y)), 15, tuple(float(c) for c in TONE["orange"]), -1, cv2.LINE_AA)
        return f


class Steps:
    """Лестница шагов: ступени рисуются, подпись на ступени — на её слове, огонёк кота прыгает на ступень.
    steps — [{"label", "t"}] снизу вверх."""

    def __init__(self, steps, box=(300, 260, 1620, 900), seed=101):
        self.steps, self.box, self.seed = list(steps), box, seed

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        x0, y0, x1, y1 = self.box
        n = len(self.steps)
        sw, sh = (x1 - x0)/n, (y1 - y0)/n
        tones = [charge_tone(0.15 + 0.85*i/max(1, n - 1)) for i in range(n)]   # 11.12: ступени теплеют к зелёному
        for i in range(n):                                                     # кубики ступеней с объёмом
            u = ease_out((t - 0.12*i)/0.5, 2)
            if u <= 0:
                continue
            top = y1 - sh*(i + 1)*u
            card(f, (x0 + sw*i + 6, top, x0 + sw*(i + 1) - 6, y1), tones[i], s + 70 + i, r=14)
        ink_line(f, [(x0 - 20, y1), (x1 + 20, y1)], s + 1, thick=6, amp=1.0)
        cur = -1
        for i, st in enumerate(self.steps):
            if t >= st["t"]:
                cur = i
                hand_text(f, st["label"], x0 + sw*(i + 0.5), y1 - sh*(i + 1) + 62, 70, t, st["t"] + 0.12, anchor="mm")
        if cur >= 0:                                   # огонёк перепрыгивает на ступень по дуге
            u = min(1.0, (t - self.steps[cur]["t"])/0.3)
            pa = (x0 + sw*(cur - 0.5), y1 - sh*cur) if cur > 0 else (x0 - 40, y1)
            pb = (x0 + sw*(cur + 0.5), y1 - sh*(cur + 1))
            x = pa[0] + (pb[0] - pa[0])*ease_io(u)
            y = pa[1] + (pb[1] - pa[1])*ease_io(u) - 90*math.sin(math.pi*u)
            _flame(f, x, y - 60, 1.7 + 0.12*math.sin(t*9))
        return f


def _flame(f, x, y, sc=1.0):
    """Огонёк кота (палитра: тёплое — только кот и огонёк)."""
    h, w = 70*sc, 44*sc
    outer = [(x, y - h)] + [(x + w/2*math.sin(q), y - h*0.1 + h*0.35*(1 - math.cos(q))) for q in np.linspace(0.3, math.pi, 12)] + \
            [(x - w/2*math.sin(q), y - h*0.1 + h*0.35*(1 - math.cos(q))) for q in np.linspace(math.pi, 0.3, 12)]
    ink_fill(f, outer, TONE["orange"])
    inner = [(x, y - h*0.55)] + [(x + w/4*math.sin(q), y - h*0.05 + h*0.2*(1 - math.cos(q))) for q in np.linspace(0.3, math.pi, 8)] + \
            [(x - w/4*math.sin(q), y - h*0.05 + h*0.2*(1 - math.cos(q))) for q in np.linspace(math.pi, 0.3, 8)]
    ink_fill(f, inner, TONE["yellow"])


class Timer:
    """Таймер: циферблат рисуется, на слове стрелка обегает share круга за run_sec, за ней — заливка тоном; в
    конце — встряска (звон). label — от руки под часами."""

    def __init__(self, share, t_run, run_sec=2.0, tone="green", label=None, cx=W/2, cy=H*0.55, r=290, seed=111):
        self.share, self.t_run, self.run_sec, self.tone, self.label = share, t_run, run_sec, tone, label
        self.cx, self.cy, self.r, self.seed = cx, cy, r, seed

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        u = ease_io((t - self.t_run)/self.run_sec)
        done = t - (self.t_run + self.run_sec)
        jx = 8*math.exp(-done/0.08)*math.sin(2*math.pi*20*done) if 0 <= done < 0.4 else 0.0
        cx, cy, r = self.cx + jx, self.cy, self.r
        if u > 0:
            a1 = -math.pi/2 + 2*math.pi*self.share*u
            pts = [(cx, cy)] + [(cx + (r - 14)*math.cos(a), cy + (r - 14)*math.sin(a))
                                for a in np.linspace(-math.pi/2, a1, max(3, int(80*self.share*u)))]
            ink_fill(f, pts, TONE[self.tone])
        ink_line(f, circle_pts(cx, cy, r, 72), s, thick=9, closed=True, amp=1.6, upto=ease_out(t/0.6, 2))
        for i in range(12):
            a = -math.pi/2 + 2*math.pi*i/12
            ink_line(f, [(cx + (r - 40)*math.cos(a), cy + (r - 40)*math.sin(a)), (cx + (r - 14)*math.cos(a), cy + (r - 14)*math.sin(a))],
                     s + 5 + i, thick=5, amp=0.4)
        ink_line(f, [(cx - 30, cy - r - 30), (cx + 30, cy - r - 30)], s + 30, thick=9, amp=0.6)   # кнопка сверху
        ink_line(f, [(cx, cy - r - 30), (cx, cy - r)], s + 31, thick=9, amp=0.4)
        a = -math.pi/2 + 2*math.pi*self.share*max(0.0, u)
        ink_line(f, [(cx, cy), (cx + (r - 60)*math.cos(a), cy + (r - 60)*math.sin(a))], s + 32, thick=9, amp=0.4)
        cv2.circle(f, (int(cx), int(cy)), 16, tuple(float(c) for c in INK), -1, cv2.LINE_AA)
        if self.label:
            hand_text(f, self.label, self.cx, cy + r + 75, 74, t, self.t_run, anchor="mm")
        return f


class Checklist:
    """Список: строка — квадратик и подпись от руки на своём слове; галочку перо ставит на check_t (или сразу).
    items — [{"label", "t", "check_t"?}]."""

    def __init__(self, items, x=560, y0=300, dy=175, seed=121):
        self.items, self.x, self.y0, self.dy, self.seed = list(items), x, y0, dy, seed

    def frame(self, t, base=None):
        f = paper() if base is None else base.copy()
        s = boil_seed(t, self.seed)
        n = len(self.items)                                     # 11.12: лист бумаги со скотчем и линейками
        sx0, sy0, sx1, sy1 = self.x - 150, self.y0 - 120, self.x + 900, self.y0 + self.dy*(n - 1) + 120
        card(f, (sx0, sy0, sx1, sy1), "white", s + 90, r=10)
        for j in range(n + 1):
            yy = self.y0 - self.dy/2 + self.dy*j + 2
            ink_line(f, [(sx0 + 30, yy), (sx1 - 30, yy)], s + 91 + j, thick=2, amp=0.5, color=np.float32((176, 196, 222)))
        ink_fill(f, rrect((sx0 + sx1)/2 - 90, sy0 - 26, (sx0 + sx1)/2 + 90, sy0 + 22, 6), (226, 214, 180))
        for i, it in enumerate(self.items):
            sc = _pop(t, it["t"])
            if sc <= 0:
                continue
            y = self.y0 + self.dy*i
            b = 56*sc
            box = rrect(self.x - b, y - b, self.x + b, y + b, 10)
            ct0 = it.get("check_t")
            ink_fill(f, box, shade(TONE["green"], 1.25) if ct0 is not None and t >= ct0 else TONE["white"])
            ink_line(f, box, s + i, thick=6, closed=True, amp=1.0)
            hand_text(f, it["label"], self.x + 105, y, 92, t, it["t"] + 0.1, anchor="lm")
            ct = it.get("check_t")
            if ct is not None and t >= ct:
                u = min(1.0, (t - ct)/0.22)
                tick = [(self.x - 40, y - 2), (self.x - 8, y + 36), (self.x + 62, y - 62)]
                ink_line(f, tick, s + 50 + i, thick=11, amp=0.8, upto=u, color=TONE["green"])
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
