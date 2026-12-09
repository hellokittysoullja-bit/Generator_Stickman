"""Живой кот на готовой картинке (владелец 09.12: «кот живой на всех картинках… постарайся дорого»).
Без разметки руками: глаза и огонёк находит find.py. Три тонких движения, каждое по живому таймингу:
- моргание: веко из шерсти над глазом опускается за 0,07 с, держится 0,05 с, поднимается за 0,13 с; пауза 2,6–4,8 с,
  иногда двойное — как у кошки, а не метроном;
- огонёк: язык пламени колышется (смещение растёт к кончику, шум из трёх синусов), яркость дрожит, тёплое свечение
  вокруг дышит; под огоньком — фон, восстановленный заранее (inpaint), поэтому дыр не остаётся;
- дыхание: кот чуть-чуть растягивается вверх от лап (±0,9 %), фон не трогается.
    python experiments/alive_pic/alive.py OUT.mp4 картинка.png [...]"""
import math
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from find import find  # noqa: E402

W, H, FPS = 1920, 1080, 30


def _ease(u):
    u = min(max(u, 0.0), 1.0)
    return u*u*(3 - 2*u)


class Alive:
    def __init__(self, img, seed=0):
        self.img = img.astype(np.float32)
        self.f = find(img)
        rng = np.random.default_rng(seed)
        t, self.blinks = rng.uniform(0.6, 1.4), []
        while t < 60:
            self.blinks.append(t)
            if rng.random() < 0.22:
                self.blinks.append(t + 0.34)                  # двойное моргание
            t += rng.uniform(2.6, 4.8)
        self.ph = rng.uniform(0, 6.28, 4)
        self._eyes()
        self._flame()
        self._cat()

    # ------------------------------------------------------------------ глаза
    def _eyes(self):
        """Глаз — сам рисунок глаза с обводкой (жёлтое + зрачок + блик + тушь), выпуклая оболочка; веко — шерсть,
        восстановленная inpaint по этой области: опускается по изгибу глаза, край века — линия тушью той же толщины."""
        self.eyes = []
        img8 = np.clip(self.img, 0, 255).astype(np.uint8)
        hsv = cv2.cvtColor(img8, cv2.COLOR_RGB2HSV).astype(int)
        for x0, y0, x1, y1 in self.f["eyes"]:
            p = max(10, int((x1 - x0)*0.18))
            X0, Y0, X1, Y1 = int(x0) - p, int(y0) - p, int(x1) + p, int(y1) + p
            hs = hsv[Y0:Y1, X0:X1]
            yel = (hs[..., 0] >= 24) & (hs[..., 0] <= 50) & (hs[..., 1] > 70) & (hs[..., 2] > 120)
            n, lab, st, _ = cv2.connectedComponentsWithStats(yel.astype(np.uint8), 8)
            if n < 2:
                continue
            k = 1 + int(np.argmax(st[1:, 4]))
            kx, ky, kw, kh = st[k, :4]
            keep = [i for i in range(1, n) if st[i, 4] > 20 and st[i, 0] < kx + kw + kw//2 and st[i, 0] + st[i, 2] > kx - kw//2
                    and st[i, 1] < ky + kh + kh//2 and st[i, 1] + st[i, 3] > ky - kh//2]   # зрачок делит глаз на части
            core = cv2.dilate(np.isin(lab, keep).astype(np.uint8), np.ones((3, 3), np.uint8))
            ink = (hs[..., 2] < 55) | ((hs[..., 2] > 215) & (hs[..., 1] < 50))     # зрачок, обводка, блик
            near = cv2.dilate(core, np.ones((15, 15), np.uint8)).astype(bool)
            eye = (core.astype(bool) | (ink & near)).astype(np.uint8)
            cnt, _ = cv2.findContours(eye, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            hull = np.zeros_like(eye)
            cv2.fillPoly(hull, [cv2.convexHull(np.vstack(cnt))], 1)
            hull = cv2.dilate(hull, np.ones((5, 5), np.uint8))
            # шерсть века — настоящая шерсть рядом (сдвиг, где меньше всего не-шерсти: без полосок, ушей и глаз);
            # inpaint размазывал рыжие полоски щёк по веку
            hh_, ww_ = hull.shape
            v_all, s_all = hsv[..., 2], hsv[..., 1]
            furlike = ((v_all > 40) & (v_all < 125) & (s_all < 60)).astype(np.float32)
            best, fur = -1, None
            ii = cv2.integral(furlike)
            step = max(6, hh_//6)
            cand = [(dy, dx) for dy in range(-3*hh_, 2*hh_, step) for dx in range(-3*ww_, 3*ww_, step)
                    if abs(dy) >= hh_ or abs(dx) >= ww_]                                 # не сам глаз
            for dy, dx in cand:
                a0, b0 = Y0 + dy, X0 + dx
                if a0 < 0 or b0 < 0 or a0 + hh_ > img8.shape[0] or b0 + ww_ > img8.shape[1]:
                    continue
                sc = (ii[a0 + hh_, b0 + ww_] - ii[a0, b0 + ww_] - ii[a0 + hh_, b0] + ii[a0, b0])/(hh_*ww_)
                sc -= 0.0004*(abs(dy) + abs(dx))/max(hh_, 1)                       # при равенстве — ближе
                if sc > best:
                    best, fur = sc, img8[a0:a0 + hh_, b0:b0 + ww_]
            if fur is None:
                continue
            fur = cv2.GaussianBlur(fur, (0, 0), 1.2).astype(np.float32)
            ring = (cv2.dilate(hull, np.ones((25, 25), np.uint8)) - hull).astype(bool) & furlike[Y0:Y1, X0:X1].astype(bool)
            if ring.sum() > 50:                                                 # тон шерсти века — как вокруг глаза
                src = img8[Y0:Y1, X0:X1][ring].astype(np.float32)
                fm, fs = fur.reshape(-1, 3).mean(0), fur.reshape(-1, 3).std(0) + 1
                fur = (fur - fm)/fs*src.std(0) + src.mean(0)
            cols = np.where(hull.any(0))[0]
            top = np.array([np.argmax(hull[:, c]) for c in cols], np.float32)
            bot = np.array([hull.shape[0] - 1 - np.argmax(hull[::-1, c]) for c in cols], np.float32)
            mid = (top + bot)/2
            shut = mid + (bot - mid)*0.45                                       # закрытый глаз — неглубокая дуга
            th = max(3, int(round((x1 - x0)*0.055)))
            soft = cv2.GaussianBlur(hull.astype(np.float32), (0, 0), 1.6)
            self.eyes.append(dict(box=(X0, Y0, X1, Y1), fur=fur, hull=np.maximum(soft, hull*0.0),
                                  cols=cols, top=top, bot=bot, shut=shut, th=th))

    def lid(self, t):
        k = 0.0
        for b in self.blinks:
            u = t - b
            if 0 <= u < 0.07:
                k = max(k, _ease(u/0.07))
            elif 0.07 <= u < 0.12:
                k = 1.0
            elif 0.12 <= u < 0.25:
                k = max(k, 1 - _ease((u - 0.12)/0.13))
        return k

    def _apply_eyes(self, f, t):
        k = self.lid(t)
        if k <= 0.01:
            return
        for e in self.eyes:
            X0, Y0, X1, Y1 = e["box"]
            reg = f[Y0:Y1, X0:X1]
            edge = e["top"] + (e["bot"] - e["top"])*k                    # край века по изгибу глаза
            line = e["top"] + (e["shut"] - e["top"])*k                    # линия ресниц: к закрытию — мягкая дуга
            ys = np.arange(reg.shape[0], dtype=np.float32)[:, None]
            cover = np.zeros(reg.shape[:2], np.float32)
            cover[:, e["cols"]] = np.clip(edge[None, :] - ys + 0.5, 0, 1)
            a = (cover*e["hull"])[..., None]
            reg[:] = reg*(1 - a) + e["fur"]*a
            n = len(e["cols"])
            lo, hi = int(n*0.07), max(int(n*0.93), int(n*0.07) + 2)           # без вертикальных боков оболочки
            pts = np.c_[e["cols"][lo:hi], line[lo:hi]][::2].astype(np.int32).reshape(-1, 1, 2)
            cv2.polylines(reg, [np.ascontiguousarray(pts)], False, (30, 27, 31), e["th"], cv2.LINE_AA)

    # ------------------------------------------------------------------ огонёк
    def _flame(self):
        self.flame = None
        if not self.f["flame"]:
            return
        x0, y0, x1, y1 = (int(v) for v in self.f["flame"])
        w, h = x1 - x0, y1 - y0
        X0, Y0 = max(0, x0 - w), max(0, y0 - h//2)
        X1, Y1 = min(self.img.shape[1], x1 + w), min(self.img.shape[0], y1 + h//3)
        reg = self.img[Y0:Y1, X0:X1]
        hsv = cv2.cvtColor(np.clip(reg, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
        m = ((hsv[..., 0] <= 36) & (hsv[..., 1] > 90) & (hsv[..., 2] > 150)).astype(np.uint8)
        m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        bg = cv2.inpaint(np.clip(reg, 0, 255).astype(np.uint8), m, 5, cv2.INPAINT_TELEA).astype(np.float32)
        ys, xs = np.nonzero(m)
        base = ys.max() if len(ys) else h
        self.flame = dict(box=(X0, Y0, X1, Y1), src=reg.copy(), bg=bg, mask=cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0),
                          base=base, top=ys.min() if len(ys) else 0)

    def _apply_flame(self, f, t):
        fl = self.flame
        if fl is None:
            return
        X0, Y0, X1, Y1 = fl["box"]
        hh, ww = Y1 - Y0, X1 - X0
        yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
        lift = np.clip((fl["base"] - yy)/max(1, fl["base"] - fl["top"]), 0, 1)**1.4     # к кончику — сильнее
        p = self.ph
        n = (math.sin(2*math.pi*1.7*t + p[0]) + 0.6*math.sin(2*math.pi*2.9*t + p[1]) + 0.35*math.sin(2*math.pi*5.3*t + p[2]))/1.95
        dx = lift*(5.5*n + 2.0*np.sin(yy*0.09 + 7*t))
        sy = 1 + 0.06*math.sin(2*math.pi*2.3*t + p[3])
        dy = (fl["base"] - yy)*(1 - 1/sy)
        mx, my = (xx - dx).astype(np.float32), (yy + dy).astype(np.float32)
        src = cv2.remap(fl["src"], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        a = cv2.remap(fl["mask"], mx, my, cv2.INTER_LINEAR)[..., None]
        bri = 1 + 0.07*n
        out = fl["bg"]*(1 - a) + np.clip(src*bri, 0, 255)*a
        glow = cv2.GaussianBlur(a[..., 0], (0, 0), max(6, ww/7))[..., None]
        out = out + glow*np.float32((255, 160, 60))*(0.22 + 0.06*n)              # тёплое свечение дышит
        orig = fl["mask"][..., None]
        keep = np.clip(np.maximum(orig, glow*1.5), 0, 1)                         # правим только у огонька
        reg = f[Y0:Y1, X0:X1]
        reg[:] = reg*(1 - keep) + np.clip(out, 0, 255)*keep

    # ------------------------------------------------------------------ дыхание
    def _cat(self):
        self.cat = None
        if not self.eyes:
            return
        v = cv2.cvtColor(np.clip(self.img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)[..., 2]
        dark = (v < 105).astype(np.uint8)
        dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(dark, 8)
        ex, ey = self.eyes[0]["box"][0], self.eyes[0]["box"][1]
        best = None
        for i in range(1, n):
            x, y, w, h, a = st[i]
            if x - 40 <= ex <= x + w + 40 and y - 40 <= ey <= y + h + 40 and (best is None or a > st[best][4]):
                best = i
        if best is None:
            return
        x, y, w, h, _ = st[best]
        m = cv2.dilate((lab == best).astype(np.uint8), np.ones((31, 31), np.uint8)).astype(np.float32)
        self.cat = dict(mask=cv2.GaussianBlur(m, (0, 0), 14), bottom=y + h, top=y)

    def _apply_breath(self, f, t):
        if self.cat is None:
            return f
        a = 0.009*math.sin(2*math.pi*t/3.3 + self.ph[0])
        H_, W_ = f.shape[:2]
        yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
        b = self.cat["bottom"]
        dy = (b - yy)*(1 - 1/(1 + a))*self.cat["mask"]
        return cv2.remap(f, xx, (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def frame(self, t, life=True):
        f = self.img.copy()
        if life:
            self._apply_flame(f, t)
            self._apply_eyes(f, t)
            f = self._apply_breath(f, t)
        return f


def fit(img):
    h, w = img.shape[:2]
    k = max(W/w, H/h)
    return cv2.resize(img, (max(W, math.ceil(w*k)), max(H, math.ceil(h*k))), interpolation=cv2.INTER_LANCZOS4)


def render(out, paths, dur=5.0):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for j, p in enumerate(paths):
        img = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
        A = Alive(img, seed=j)
        print(os.path.basename(p)[:40], "глаз", len(A.eyes), "огонёк", A.flame is not None, "кот", A.cat is not None, flush=True)
        for life in (False, True):
            for i in range(int(dur*FPS)):
                t = i/FPS
                f = fit(A.frame(t, life))
                z = 1 + 0.04*t/dur
                R = cv2.getRotationMatrix2D((f.shape[1]/2, f.shape[0]/2), 0, z)
                f = cv2.warpAffine(f, R, (f.shape[1], f.shape[0]), borderMode=cv2.BORDER_REPLICATE)
                y0, x0 = (f.shape[0] - H)//2, (f.shape[1] - W)//2
                fr = np.ascontiguousarray(np.clip(f[y0:y0 + H, x0:x0 + W], 0, 255).astype(np.uint8))
                cv2.putText(fr, "STALO" if life else "BYLO", (40, 70), cv2.FONT_HERSHEY_DUPLEX, 1.6, (255, 255, 255), 8, cv2.LINE_AA)
                cv2.putText(fr, "STALO" if life else "BYLO", (40, 70), cv2.FONT_HERSHEY_DUPLEX, 1.6, (20, 20, 20), 3, cv2.LINE_AA)
                enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    enc.wait()


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2:])
