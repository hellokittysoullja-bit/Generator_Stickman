"""Рисовалка под рисунки владельца: тушь и акварель. Краска и зерно бумаги взяты с его же картинок, поэтому нарисованный
экран выглядит как телевизор с игрой на его рисунке, а не как интерфейс из кода. Всё — в экранных пикселях, слои вдвое крупнее."""

import os, glob, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(D, '..', '..', '..'))
S = os.path.join(D, 'sloi')
SH = os.path.join(D, 'shrift')
os.makedirs(S, exist_ok=True)
B = os.path.join(R, 'library', 'cat', 'originals')
PR = os.path.join(R, 'library', 'predmety')
K = 2
TUSH = (24, 19, 18)
hexc = lambda c: (
    np.array([int(c[i : i + 2], 16) for i in (1, 3, 5)], np.float32)
    if isinstance(c, str)
    else np.array(c, np.float32)
)
kart = lambda n: Image.open(glob.glob(os.path.join(B, f'*{n}*'))[0]).convert('RGB')
F = {}


def shr(n, z):
    q = (n, int(round(z)))
    F[q] = F.get(q) or ImageFont.truetype(os.path.join(SH, n + '.ttf'), q[1])
    return F[q]


# ---- фактура: отношение рисунка к своему же размытию — зерно и подтёки без цвета
_T = {}


def beslosh(a, m=40):
    h, w = a.shape
    t = np.linspace(0, 1, m, dtype=np.float32)
    b = a.copy()
    b[:m] = a[:m] * t[:, None] + a[h - m :] * (1 - t[:, None])
    b = b[: h - m]
    c = b.copy()
    c[:, :m] = b[:, :m] * t + b[:, w - m :] * (1 - t)
    return c[:, : w - m]


def faktura(n):
    if n not in _T:
        if n == 'kraska':
            a = (
                np.array(
                    Image.open(os.path.join(D, 'x2', '94b46fdf.png'))
                    .convert('RGB')
                    .crop((1440, 60, 2080, 420))
                )
                .astype(np.float32)
                .mean(2)
            )
            sg = 9
        else:
            a = cv2.resize(
                np.array(kart('ed4e01e1').crop((170, 190, 420, 420)))
                .astype(np.float32)
                .mean(2),
                None,
                fx=2,
                fy=2,
                interpolation=cv2.INTER_CUBIC,
            )
            sg = 14
        r = a / cv2.GaussianBlur(a, (0, 0), sg, borderType=cv2.BORDER_REFLECT)
        _T[n] = beslosh(np.clip(r, 0.85, 1.15), 48)
    return _T[n]


def pole(n, h, w, sd=0):
    t = faktura(n)
    r = np.random.default_rng(sd)
    y, x = r.integers(0, t.shape[0]), r.integers(0, t.shape[1])
    return np.tile(
        np.roll(t, (y, x), (0, 1)), (h // t.shape[0] + 1, w // t.shape[1] + 1)
    )[:h, :w]


def shum(h, w, s, sd=0):
    r = np.random.default_rng(sd)
    a = r.standard_normal((max(2, int(h / s) + 3), max(2, int(w / s) + 3))).astype(
        np.float32
    )
    a = cv2.resize(a, (w + int(2 * s), h + int(2 * s)), interpolation=cv2.INTER_CUBIC)[
        int(s) : int(s) + h, int(s) : int(s) + w
    ]
    return a


def drozh(P, am, dl, sd):
    """живая рука: точки пути чуть гуляют"""
    r = np.random.default_rng(sd)
    n = len(P)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    g = r.standard_normal((int(L[-1] / dl) + 4, 2))
    t = L / dl
    i = t.astype(int)
    f = (t - i)[:, None]
    f = f * f * (3 - 2 * f)
    return P + am * (g[i] * (1 - f) + g[i + 1] * f)


def gusto(P, sh=6):
    o = []
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / sh))
        o += [
            (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            for i in range(n)
        ]
    return np.array(o + [P[-1]], np.float64)


def pr(x, y, w, h, r=0):
    """прямоугольник со скруглением — точками"""
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    o = []
    for cx, cy, a in (
        (x + w - r, y + r, -90),
        (x + w - r, y + h - r, 0),
        (x + r, y + h - r, 90),
        (x + r, y + r, 180),
    ):
        o += [
            (
                cx + r * math.cos(math.radians(a + i * 9)),
                cy + r * math.sin(math.radians(a + i * 9)),
            )
            for i in range(11)
        ]
    return o


def krug(x, y, rx, ry=None, a0=0, a1=360, n=60):
    ry = ry or rx
    return [
        (
            x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            y + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + (a1 - a0 < 360))
    ]


class Sloi:
    def __init__(s, w, h, k=K):
        s.w, s.h, s.k = w, h, k
        s.c = np.zeros((int(h * k), int(w * k), 3), np.float32)
        s.a = np.zeros((int(h * k), int(w * k)), np.float32)
        s.n = 0

    def _box(s, P, z=6):
        P = np.array(P) * s.k
        H, W = s.a.shape
        x0, y0 = np.floor(P.min(0) - z).astype(int)
        x1, y1 = np.ceil(P.max(0) + z).astype(int)
        return max(0, x0), max(0, y0), min(W, x1), min(H, y1)

    def maska(s, P, b):
        m = np.zeros((b[3] - b[1], b[2] - b[0]), np.uint8)
        cv2.fillPoly(
            m,
            [np.round((np.array(P) * s.k - (b[0], b[1])) * 16).astype(np.int32)],
            255,
            cv2.LINE_AA,
            4,
        )
        return m.astype(np.float32) / 255

    def nal(s, b, c, m):
        """обычное наложение"""
        y, x = slice(b[1], b[3]), slice(b[0], b[2])
        A = s.a[y, x]
        o = m + A * (1 - m)
        q = o > 1e-4
        C = s.c[y, x]
        C[q] = ((c * m[..., None] + C * (A * (1 - m))[..., None])[q]) / o[q][..., None]
        s.c[y, x] = C
        s.a[y, x] = o

    def zaliv(
        s,
        P,
        col,
        kray=0.09,
        pigm=1.0,
        volna=0.035,
        grad=None,
        fak='kraska',
        a=1,
        klip=None,
        a2=None,
    ):
        """акварель: зерно, подтёки, краска темнее у края; grad — цвет внизу"""
        s.n += 1
        b = s._box(P)
        m = s.maska(P, b)
        if klip is not None:
            m *= s.maska(klip, b)
        h, w = m.shape
        if h < 1 or w < 1:
            return s
        v = (
            1
            + (pole(fak, h, w, s.n) - 1) * pigm
            + shum(h, w, 46 * s.k, s.n) * volna * 0.6
            + shum(h, w, 13 * s.k, s.n + 7) * volna * 0.35
        )
        if kray:
            d = (
                cv2.distanceTransform(
                    (np.pad(m, 1) > 0.5).astype(np.uint8), cv2.DIST_L2, 5
                )[1:-1, 1:-1]
                / s.k
            )
            v = v - kray * np.exp(-d / 2.6) - kray * 0.45 * np.exp(-d / 9)
        c = hexc(col)[None, None] * np.ones((h, w, 1), np.float32)
        if grad is not None:
            t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            c = c * (1 - t) + hexc(grad) * t
        s.nal(
            b,
            np.clip(c * v[..., None], 0, 255),
            m * (a if a2 is None else np.linspace(a, a2, h, dtype=np.float32)[:, None]),
        )
        return s

    def ten(s, P, dx=5, dy=7, col='#8d86a6', a=0.38, myag=2.2):
        """тень — плоская размывка кистью, как под листами на его рисунках"""
        s.n += 1
        Q = np.array(P) + (dx, dy)
        b = s._box(Q, int(8 * s.k))
        m = cv2.GaussianBlur(s.maska(Q, b), (0, 0), myag * s.k)
        h, w = m.shape
        m = np.clip(
            m
            * (
                1
                + (pole('kraska', h, w, s.n) - 1) * 2
                + shum(h, w, 20 * s.k, s.n) * 0.05
            ),
            0,
            1,
        )
        y, x = slice(b[1], b[3]), slice(b[0], b[2])
        A = s.a[y, x]
        C = s.c[y, x]
        t = m[..., None] * a
        C[:] = np.where(A[..., None] > 0.01, C * (1 - t) + C * hexc(col) / 255 * t, C)
        o = m * a * (1 - A)
        s.a[y, x] = A + o
        q = (A < 0.01) & (o > 0)
        C[q] = hexc(col) * 0.62
        return s

    def liniya(s, P, w=4, col=TUSH, zam=False, zhiv=1.0, suho=0.22, a=1):
        """тушь: ширина гуляет, край шершавый, местами линия суше"""
        s.n += 1
        P = gusto(list(P) + ([P[0]] if zam else []))
        Q = drozh(P, 0.55 * zhiv, 34, s.n)
        if zam:
            J = Q - P
            t = np.clip(np.arange(len(Q))[::-1] / max(2, min(12, len(Q) // 3)), 0, 1)[
                :, None
            ]
            Q = P + J * t + J[0] * (1 - t)
        d = np.gradient(Q, axis=0)
        d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        nr = np.stack([-d[:, 1], d[:, 0]], 1)
        r = np.random.default_rng(s.n + 99)
        g = r.standard_normal(len(Q) // 7 + 4)
        t = np.arange(len(Q)) / 7
        i = t.astype(int)
        f = t - i
        v = w / 2 * (1 + 0.13 * zhiv * (g[i] * (1 - f) + g[i + 1] * f))
        if not zam:
            e = np.minimum(np.arange(len(Q)), np.arange(len(Q))[::-1])
            v = v * np.clip(0.55 + e * 0.16, 0, 1)
        b = s._box(Q, int(w * s.k + 8))
        m = np.zeros((b[3] - b[1], b[2] - b[0]), np.uint8)
        A, Bb = Q + nr * v[:, None], Q - nr * v[:, None]
        o = np.array((b[0], b[1]))
        for j in range(len(Q) - 1):
            cv2.fillConvexPoly(
                m,
                np.round(
                    (np.array([A[j], A[j + 1], Bb[j + 1], Bb[j]]) * s.k - o) * 16
                ).astype(np.int32),
                255,
                cv2.LINE_AA,
                4,
            )
        for j in range(0, len(Q)):
            cv2.circle(
                m,
                tuple(np.round((Q[j] * s.k - o) * 16).astype(int)),
                int(v[j] * s.k * 16),
                255,
                -1,
                cv2.LINE_AA,
                4,
            )
        m = m.astype(np.float32) / 255
        h, w_ = m.shape
        z = pole('kraska', h, w_, s.n) - 1
        m = np.clip(
            m * (1.04 - suho * np.clip(shum(h, w_, 3.2 * s.k, s.n), 0, 2) * 0.35)
            + z * 0.5 * (m > 0.02) * (m < 0.98),
            0,
            1,
        )
        c = np.clip(
            hexc(col)[None, None] * (1 + z[..., None] * 2.2)
            + np.clip(shum(h, w_, 5 * s.k, s.n + 3), 0, 3)[..., None] * 3.5,
            0,
            255,
        )
        s.nal(b, c, m * a)
        return s

    def forma(s, P, col, w=4, ten=None, **k):
        if ten:
            s.ten(P, *(ten if isinstance(ten, tuple) else ()))
        s.zaliv(P, col, **k)
        if w:
            s.liniya(P, w, zam=True)
        return s

    def tekst(s, x, y, t, z, shrift='Ruka600', col=TUSH, al='l', zhiv=1.0, a=1):
        """буквы — рукой: каждая чуть повёрнута и чуть гуляет; y — середина строки"""
        s.n += 1
        f = shr(shrift, z * s.k)
        r = np.random.default_rng(s.n * 13 + len(t))
        W = f.getlength(t)
        X = x * s.k - (W if al == 'r' else W / 2 if al == 'm' else 0)
        asc = f.getmetrics()[0]
        cap = f.getbbox('Н')
        Y = y * s.k - (cap[1] + cap[3]) / 2
        H = int(z * s.k * 1.9)
        pad = int(z * s.k * 0.5)
        L = Image.new('L', (int(W) + 2 * pad, H + pad), 0)
        for i, ch in enumerate(t):
            if ch == ' ':
                continue
            q = f.getlength(t[: i + 1]) - f.getlength(ch)
            g = Image.new('L', (int(f.getlength(ch)) + pad, H + pad), 0)
            ImageDraw.Draw(g).text((pad // 2, pad // 2), ch, font=f, fill=255)
            an = r.normal(0, 1.1) * zhiv
            if zhiv:
                g = g.rotate(
                    an, Image.BICUBIC, center=(g.width / 2, pad // 2 + asc * 0.7)
                )
            L.paste(
                255,
                (
                    int(round(pad + q)) - pad // 2,
                    int(round(r.normal(0, 0.012) * z * s.k * zhiv)),
                ),
                g,
            )
        m = np.array(L).astype(np.float32) / 255
        x0, y0 = int(round(X)) - pad, int(round(Y)) - pad // 2
        H_, W_ = s.a.shape
        xa, ya = max(0, x0), max(0, y0)
        xb, yb = min(W_, x0 + m.shape[1]), min(H_, y0 + m.shape[0])
        m = m[ya - y0 : yb - y0, xa - x0 : xb - x0]
        h, w = m.shape
        if h < 1 or w < 1:
            return s
        z_ = pole('kraska', h, w, s.n) - 1
        c = np.clip(
            hexc(col)[None, None] * (1 + z_[..., None] * 1.6)
            + np.clip(shum(h, w, 4 * s.k, s.n), 0, 3)[..., None] * 4,
            0,
            255,
        )
        s.nal((xa, ya, xb, yb), c, np.clip(m * (1 + z_ * 0.9), 0, 1) * a)
        return s

    def vstav(s, im, x, y, w=None, h=None, r=0, klip=None, a=1):
        """настоящий рисунок: x,y — левый верх"""
        im = im if isinstance(im, Image.Image) else Image.open(im)
        im = im.convert('RGBA')
        w = w or h * im.width / im.height
        h = h or w * im.height / im.width
        q = im.resize(
            (max(1, int(round(w * s.k))), max(1, int(round(h * s.k)))), Image.LANCZOS
        )
        if r:
            q = q.rotate(r, Image.BICUBIC, expand=True)
        x0, y0 = (
            int(round((x + w / 2) * s.k - q.width / 2)),
            int(round((y + h / 2) * s.k - q.height / 2)),
        )
        A = np.array(q).astype(np.float32)
        H_, W_ = s.a.shape
        xa, ya = max(0, x0), max(0, y0)
        xb, yb = min(W_, x0 + q.width), min(H_, y0 + q.height)
        if xb <= xa or yb <= ya:
            return s
        A = A[ya - y0 : yb - y0, xa - x0 : xb - x0]
        b = (xa, ya, xb, yb)
        m = A[..., 3] / 255 * a
        if klip is not None:
            m = m * s.maska(klip, b)
        s.nal(b, A[..., :3], m)
        return s

    def img(s):
        return Image.fromarray(
            np.dstack([np.clip(s.c, 0, 255), np.clip(s.a, 0, 1) * 255])
            .round()
            .astype(np.uint8),
            'RGBA',
        )

    def save(s, n):
        im = s.img()
        im.save(os.path.join(S, n + '.png'))
        print(n, im.size)
        return im
