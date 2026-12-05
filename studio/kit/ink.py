"""Кривые и тушь для SVG-сцены: сплайн через точки, контур переменной толщины ЗАЛИВКОЙ.

Точка — (x, y) или (x, y, 1): единица = угол (касательные не сглаживаются).
fill_d(pts)        — гладкий путь для заливки (кубические Безье, векторно).
ink_closed(pts, w) — кольцо туши вокруг замкнутой фигуры: толщина «дышит» и толще на теневой стороне.
ink_open(pts, w)   — штрих: тонкий на концах, утолщение в середине (как кисть/перо).
"""
import math

import numpy as np


def _pts(pts):
    P, C = [], []
    for p in pts:
        P.append((float(p[0]), float(p[1])))
        C.append(len(p) > 2 and bool(p[2]))
    return np.array(P), C


def _beziers(pts, closed, tension=0.5):
    """Векторно (оптимизация 05.12): те же операции в том же порядке, что у прежних tan_out/tan_in по точке, —
    поэлементно те же числа, SVG байт в байт тот же (сверено по всем кадрам рилсов)."""
    P, C = _pts(pts)
    n = len(P)
    if n == 0:
        return []
    C = np.array(C, bool)
    nxt, prv = np.roll(P, -1, 0), np.roll(P, 1, 0)
    corner_out = C.copy()
    corner_in = C.copy()
    if not closed:
        corner_out[0] = True
        corner_in[n - 1] = True
    smooth = (nxt - prv) * tension
    t_out = np.where(corner_out[:, None], (((nxt - P) * 2) * tension) * 0.6, smooth)
    t_in = np.where(corner_in[:, None], (((P - prv) * 2) * tension) * 0.6, smooth)
    A = P
    B = np.roll(P, -1, 0)
    C1 = A + t_out / 3
    C2 = B - np.roll(t_in, -1, 0) / 3
    m = n if closed else n - 1
    return [(A[i], C1[i], C2[i], B[i]) for i in range(m)]


def f(v):
    # то же, что f"{v:.1f}".rstrip("0").rstrip("."): у .1f ровно одна цифра после точки — снимается только «.0»
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


def fill_d(pts, closed=True):
    segs = _beziers(pts, closed)
    d = [f"M{f(segs[0][0][0])} {f(segs[0][0][1])}"]
    for _, c1, c2, b in segs:
        d.append(f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(b[0])} {f(b[1])}")
    if closed:
        d.append("Z")
    return "".join(d)


_BERN = {}


def _bern(m):
    """Коэффициенты Безье для m точек — те же выражения, что были в sample, посчитанные один раз на m."""
    r = _BERN.get(m)
    if r is None:
        t = np.linspace(0, 1, m, endpoint=False)[:, None]
        r = _BERN[m] = ((1 - t) ** 3, 3 * ((1 - t) ** 2) * t, 3 * (1 - t) * t * t, t ** 3)
    return r


def _len(d):
    return np.sqrt(d.dot(d))        # ровно то, что делает np.linalg.norm для одномерного вектора (numpy 2.x)


def sample(pts, closed=True, step=2.5):
    out = []
    segs = _beziers(pts, closed)
    for a, c1, c2, b in segs:
        L = _len(c1 - a) + _len(c2 - c1) + _len(b - c2)
        m = max(2, int(L / step))
        k0, k1, k2, k3 = _bern(m)
        q = k0 * a + k1 * c1 + k2 * c2 + k3 * b
        out.append(q)
    if not closed:
        out.append(np.array([segs[-1][3]]))
    S = np.vstack(out)
    # убрать совпадающие подряд
    keep = np.ones(len(S), bool)
    keep[1:] = np.linalg.norm(np.diff(S, axis=0), axis=1) > 1e-3
    return S[keep]


def _normals(S, closed):
    if closed:
        T = np.roll(S, -1, 0) - np.roll(S, 1, 0)
    else:
        T = np.gradient(S, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    return np.stack([-T[:, 1], T[:, 0]], 1)


_NOISE = {}


def _noise(n, seed, scale=0.06):
    key = (n, seed, scale)
    r = _NOISE.get(key)
    if r is None:
        if len(_NOISE) > 20000:
            _NOISE.clear()
        r = _NOISE[key] = _noise_raw(n, seed, scale)
    return r.copy()


def _noise_raw(n, seed, scale=0.06):
    rs = np.random.RandomState(seed)
    k = max(3, int(n * scale))
    ctrl = rs.uniform(-1, 1, k + 3)
    x = np.linspace(0, k, n)
    i = np.floor(x).astype(int)
    t = x - i
    t = t * t * (3 - 2 * t)
    return ctrl[i] * (1 - t) + ctrl[i + 1] * t


def _poly(L, R):
    pts = np.vstack([L, R[::-1]])
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts.tolist()) + "Z"


LIGHT = np.array([-0.45, -0.9])  # свет сверху-слева: теневая сторона — низ и право
LIGHT /= np.linalg.norm(LIGHT)


def ink_closed(pts, w=5.0, var=0.28, weight=0.45, seed=1, step=2.5):
    S = sample(pts, True, step)
    N = _normals(S, True)
    # наружная нормаль: по знаку площади
    area = 0.5 * np.sum(S[:, 0] * np.roll(S[:, 1], -1) - np.roll(S[:, 0], -1) * S[:, 1])
    if area > 0:
        N_out = -N
    else:
        N_out = N
    shade = np.clip(-(N_out @ LIGHT), 0, 1)  # 1 — нормаль от света
    W = w * (1 + var * _noise(len(S), seed)) * (1 - weight * 0.5 + weight * shade)
    W = np.maximum(W, w * 0.35)
    S2 = np.vstack([S, S[:2]])
    N2 = np.vstack([N, N[:2]])
    W2 = np.concatenate([W, W[:2]])
    return _poly(S2 + N2 * W2[:, None] / 2, S2 - N2 * W2[:, None] / 2)


def ink_open(pts, w=4.0, taper=0.5, wmin=0.15, var=0.15, seed=2, step=2.0, peak=0.5):
    """Штрих с нажимом: толщина = w в «пике» (peak — где по длине), к концам падает до w*wmin."""
    S = sample(pts, False, step)
    if len(S) < 3:
        return ""
    N = _normals(S, False)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    u = d / max(d[-1], 1e-6)
    left = np.clip(u / max(peak, 1e-3), 0, 1)
    right = np.clip((1 - u) / max(1 - peak, 1e-3), 0, 1)
    prof = np.minimum(left, right)
    prof = np.sin(prof * math.pi / 2) ** taper
    W = w * (wmin + (1 - wmin) * prof) * (1 + var * _noise(len(S), seed))
    # круглые концы: добавить полукруг из 4 точек не обязательно — концы сходятся к острию
    return _poly(S + N * W[:, None] / 2, S - N * W[:, None] / 2)


def ellipse_pts(cx, cy, rx, ry, n=12, rot=0.0, jitter=0.0, seed=0):
    rs = np.random.RandomState(seed)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    out = []
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for t in a:
        j = 1 + jitter * rs.uniform(-1, 1)
        x, y = rx * math.cos(t) * j, ry * math.sin(t) * j
        out.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return out


def fur(pts, depth=10, every=3, seed=0, closed=True):
    """Пушистый край: между исходными точками вставляет зубцы-пряди наружу."""
    S = sample(pts, closed, step=4)
    N = _normals(S, closed)
    area = 0.5 * np.sum(S[:, 0] * np.roll(S[:, 1], -1) - np.roll(S[:, 0], -1) * S[:, 1])
    N_out = -N if area > 0 else N
    rs = np.random.RandomState(seed)
    out = []
    step_n = max(3, int(every))
    for i in range(0, len(S), step_n):
        p = S[i]
        out.append((p[0], p[1]))
        j = i + step_n // 2
        if j < len(S):
            q = S[j] + N_out[j] * depth * rs.uniform(0.5, 1.2)
            # прядь чуть наклонена «по шерсти» (вниз)
            q = q + np.array([0, depth * 0.25])
            out.append((q[0], q[1], 1))
    return out


def band(pts, w0, w1, step=6.0, wmid=None, cap=True):
    """Контур «колбаски» вдоль средней линии (хвост, палец): толщина w0 в начале → w1 в конце."""
    S = sample(pts, False, step)
    N = _normals(S, False)
    u = np.linspace(0, 1, len(S))
    if wmid is None:
        W = w0 + (w1 - w0) * u
    else:
        W = np.where(u < 0.5, w0 + (wmid - w0) * u * 2, wmid + (w1 - wmid) * (u - 0.5) * 2)
    L = S + N * W[:, None] / 2
    R = S - N * W[:, None] / 2
    out = [tuple(p) for p in L]
    if cap:
        T = S[-1] - S[-2]
        T = T / (np.linalg.norm(T) + 1e-9)
        out.append(tuple(S[-1] + T * W[-1] * 0.45))
    out += [tuple(p) for p in R[::-1]]
    return out
# --- кэш чистых функций штриха (ускорение рендера, вывод байт в байт тот же) ---
def _memo(fn, size=50000):
    cache = {}

    def w(pts, *a, **k):
        try:
            P = np.asarray(pts, dtype=float)
            key = (P.shape, P.tobytes(), a, tuple(sorted(k.items())))
            hash(key)
        except (TypeError, ValueError):
            return fn(pts, *a, **k)
        r = cache.get(key)
        if r is None:
            if len(cache) > size:
                cache.clear()
            r = cache[key] = fn(pts, *a, **k)
        return r
    w.__wrapped__ = fn
    return w


ink_closed = _memo(ink_closed)
ink_open = _memo(ink_open)
fill_d = _memo(fill_d)
