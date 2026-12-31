"""Глаза новых картинок: зрачки отдельным слоем, глаз без зрачков, закрытые глаза из меха самой мордочки. Работает по данным poz (eye = овал радужки)."""

from obsch import *

rng = np.random.default_rng(3)


def oval(sh, x, y, rx, ry, r=0):
    m = np.zeros(sh[:2], np.uint8)
    cv2.ellipse(m, (int(x * 16), int(y * 16)), (int(rx * 16), int(ry * 16)), math.degrees(r), 0, 360, 255, -1, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def lab_(a):
    return cv2.cvtColor(a[..., :3].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def zrachki5(a, glaza, vid=None, zrk=None):
    """a — RGB(A) uint8; glaza — [[x,y,rx,ry,поворот],…] овалы радужки; vid — маска видимой части глаз (по желанию).
    Возвращает картинку без зрачков, слой зрачков, маску видимых радужек. zrk — овалы самих зрачков, если зрачок частью спрятан: рисуется целиком"""
    b = a.astype(np.float32).copy()
    L = lab_(a)
    C = np.hypot(L[..., 1], L[..., 2])
    h, w = a.shape[:2]
    zr = np.zeros((h, w, 4), np.float32)
    gm = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    for ie, e in enumerate(glaza):
        x, y, rx, ry = e[:4]
        r = e[4] if len(e) > 4 else 0
        I = oval(a.shape, x, y, rx, ry, r)
        Z = zrk[ie] if zrk and zrk[ie] else None
        if vid is not None:
            I = I * vid
        V = I > 0.5
        gr = V & (C > 30) & (L[..., 0] > 45) & (L[..., 1] < 5)
        t = V & (L[..., 0] < 52) & (C < 34)
        t = cv2.morphologyEx(t.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        k, lb, s, _ = cv2.connectedComponentsWithStats(t, 8)
        if Z:
            t = oval(a.shape, *Z) > 0.5
        elif k < 2:
            print('  нет зрачка', e)
            continue
        else:
            t = lb == 1 + int(np.argmax(s[1:, 4]))
        bk = V & (L[..., 0] > 76) & (C < 26)
        bk = cv2.morphologyEx(bk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        z = cv2.morphologyEx((t | bk).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        z = cv2.dilate(z, np.ones((3, 3), np.uint8))
        al = cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.0) * (1 if Z else np.minimum(1, I * 1.5))
        q = al > zr[..., 3]
        # край зрачка не тащит за собой зелень: там чернота
        ch = np.where((bk | (t & (L[..., 0] < 30)))[..., None], b[..., :3], np.array([12, 10, 12], np.float32))
        ch = np.where((cv2.dilate(bk.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)[..., None] & (L[..., 0] > 60)[..., None], np.maximum(b[..., :3], 236), ch)
        zr[q, :3] = ch[q]
        zr[..., 3] = np.maximum(zr[..., 3], al)
        gm = np.maximum(gm, I)
        # радужка под зрачком: плавный цвет по видимой зелени
        g = gr & (cv2.dilate(z, np.ones((9, 9), np.uint8)) == 0) & (oval(a.shape, x, y, rx * 0.95, ry * 0.95, r) > 0.5)
        A = np.stack([np.ones(int(g.sum())), xx[g] - x, yy[g] - y], 1)
        f = np.zeros((h, w, 3), np.float32)
        for j in range(3):
            v = np.linalg.lstsq(A, b[..., j][g], rcond=None)[0]
            f[..., j] = v[0] + v[1] * (xx - x) + v[2] * (yy - y)
        n = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 2.2)
        f *= (1 + n / n.std() * 0.012)[..., None]
        m = (cv2.GaussianBlur(cv2.dilate(z, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 1.4) * I)[..., None]
        b[..., :3] = b[..., :3] * (1 - m) + f * m
    zr[..., 3] *= 255
    return np.clip(b, 0, 255).round().astype(np.uint8), np.clip(zr, 0, 255).round().astype(np.uint8), (gm * 255).round().astype(np.uint8)


# закрытые глаза — та же нарезка меха, что у кота пробы (veki.py)
_s = open(os.path.join(L6, 'veki.py')).read()
_n = {'cv2': cv2, 'np': np}
exec(_s[_s.index('def shov') : _s.index('rows=[]')], _n)


def zakryt(a, glaza, thr=47, lim=1.42, seed=5):
    """картинка с закрытыми глазами без линии века"""
    al = a[..., 3] if a.shape[2] == 4 else np.full(a.shape[:2], 255, np.uint8)
    im = a[..., :3][..., ::-1].copy()
    r = np.random.default_rng(seed)
    _n['OS'] = {'x': (thr, lim)}
    for e in glaza:
        _n['odin'](im, al, list(e), r, 'x')
    o = im[..., ::-1]
    return np.dstack([o, al]) if a.shape[2] == 4 else o.copy()
