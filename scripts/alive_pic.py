"""Живой кот на готовой картинке (владелец 09.12: «кот живой на всех картинках… постарайся дорого»).
Без разметки руками: глаза и огонёк находит find.py. Три тонких движения, каждое по живому таймингу:
- моргание: веко из шерсти над глазом опускается за 0,07 с, держится 0,05 с, поднимается за 0,13 с; пауза 2,6–4,8 с,
  иногда двойное — как у кошки, а не метроном;
- огонёк: язык пламени колышется (смещение растёт к кончику, шум из трёх синусов), яркость дрожит, тёплое свечение
  вокруг дышит; под огоньком — фон, восстановленный заранее (inpaint), поэтому дыр не остаётся;
- дыхание: кот чуть-чуть растягивается вверх от лап (±0,9 %), фон не трогается.
Только где без артефактов: каждая часть проходит свою проверку (why — почему нет), иначе её на картинке нет.
В сборке длинного — edit.json look.alive = true (frame_clip: мир кадра и картинки планов "pic"); без поля — прежняя.
    python scripts/alive_pic.py OUT.mp4 картинка.png [...]      # пробник было/стало"""
import math
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alive_find import find  # noqa: E402

W, H, FPS = 1920, 1080, 30


def _inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


def _ease(u):
    u = min(max(u, 0.0), 1.0)
    return u*u*(3 - 2*u)


# Просмотрено глазами 09.12 по листу закрытых глаз всех картинок L03: проверка кода пропустила, а артефакт виден —
# моргания здесь нет (sha256 первых 12 знаков → причина).
DENY_EYES = {"704a0335712d": "кот с лупой: один глаз за стеклом — веко ложится на лупу"}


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
        self.why = {}
        import hashlib
        self.sha = hashlib.sha256(np.ascontiguousarray(img).tobytes()).hexdigest()[:12]
        self._eyes()
        if self.sha in DENY_EYES and self.eyes:
            self.eyes, self.why["eyes"] = [], DENY_EYES[self.sha]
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
            if fur is None or best < 0.85:
                self.why["eyes"] = f"нет чистой шерсти рядом для века ({best:.2f} < 0,85)"
                self.eyes = []
                return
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
                                  cols=cols, top=top, bot=bot, shut=shut, th=th, ring=ring,
                                  solid=float(core.sum())/max(1.0, float(hull.sum())), w=x1 - x0))
        self._gate_eyes(img8)

    def _gate_eyes(self, img8):
        """Моргание — только без артефактов (владелец 09.12: «только где несложно сделать это без артефактов»):
        оба глаза, не мелкие, оболочка глаза без лишнего, а в закрытом кадре не осталось жёлтого и шерсть века по
        цвету как вокруг. Не прошло хоть одно — моргания на этой картинке нет совсем."""
        why = None
        if len(self.eyes) != 2:
            why = f"глаз найдено {len(self.eyes)}, нужно 2"
        elif min(e["w"] for e in self.eyes) < 0.022*img8.shape[1]:
            why = "глаза мелкие — моргание не разглядеть, а шов заметить можно"
        elif max(e["w"] for e in self.eyes) > 0.12*img8.shape[1]:
            why = "сверхкрупный глаз — на нём виден любой шов века"
        elif max(e["w"] for e in self.eyes)/max(1, min(e["w"] for e in self.eyes)) > 1.9 \
                and max(e["hull"].shape[0] for e in self.eyes)/max(1, min(e["hull"].shape[0] for e in self.eyes)) > 1.6:
            why = "глаза разного размера (лупа, ракурс) — моргание выйдет неестественным"
        elif min(e["solid"] for e in self.eyes) < 0.55:
            why = "в оболочку глаза попало лишнее"
        else:
            shut = self.img.copy()
            self._apply_eyes(shut, None, k=1.0)
            hsv = cv2.cvtColor(np.clip(shut, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
            for e in self.eyes:
                X0, Y0, X1, Y1 = e["box"]
                hs, m = hsv[Y0:Y1, X0:X1], e["hull"] > 0.5
                yel = ((hs[..., 0] >= 24) & (hs[..., 0] <= 50) & (hs[..., 1] > 70) & (hs[..., 2] > 120))[m].mean()
                lid = shut[Y0:Y1, X0:X1][m & (np.arange(m.shape[0])[:, None] < (e["top"].mean() + e["bot"].mean())/2)]
                ring = self.img[Y0:Y1, X0:X1][e["ring"]] if e["ring"].sum() > 50 else None
                if yel > 0.01:
                    why = f"веко не закрывает глаз целиком (жёлтого {yel:.1%})"
                elif ring is None or not len(lid) or np.abs(lid.mean(0) - ring.mean(0)).max() > 16:
                    why = "шерсть века отличается по тону от шерсти вокруг"
                if why:
                    break
        if why:
            self.eyes = []
            self.why["eyes"] = why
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

    def _apply_eyes(self, f, t, k=None):
        k = self.lid(t) if k is None else k
        if k <= 0.01:
            return
        for e in self.eyes:
            X0, Y0, X1, Y1 = e["box"]
            self._lid_on(f[Y0:Y1, X0:X1], e, k)

    def _lid_on(self, reg, e, k):
        if k > 0:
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
        _, lab = cv2.connectedComponents(m, connectivity=8)                 # 26.12: только само пламя — рядом бывают ухо,
        own = np.setdiff1d(np.unique(lab[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]), [0])       # рука и дерево того же цвета
        m = np.isin(lab, own).astype(np.uint8)
        if m.sum() < 250:
            self.why["flame"] = "огонёк слишком маленький"
            return
        band = (cv2.dilate(m, np.ones((21, 21), np.uint8)) - m).astype(bool)
        tail = (hsv[..., 2] < 110) & band                                   # хвост под огоньком — это нормально
        paper = band & ~cv2.dilate(tail.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
        if paper.sum() < 100 or hsv[..., 2][paper].mean() < 200 or hsv[..., 2][paper].std() > 28:
            self.why["flame"] = "за огоньком не чистый фон — под колыханием проступил бы рисунок"
            return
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
        self._flame_on(f[Y0:Y1, X0:X1], t)

    def _flame_on(self, reg, t):
        fl = self.flame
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
        catm = (lab == best).astype(np.uint8)
        m = cv2.dilate(catm, np.ones((31, 31), np.uint8)).astype(np.float32)
        band = (cv2.dilate(catm, np.ones((61, 61), np.uint8)) - catm).astype(bool)
        other = ((v < 170) & band & ~cv2.dilate(catm, np.ones((9, 9), np.uint8)).astype(bool)).mean() if band.any() else 1
        if h < 0.18*self.img.shape[0] or other > 0.04*band.mean():
            self.why["breath"] = "рядом с котом другие линии рисунка — дыхание их бы гнуло" if h >= 0.18*self.img.shape[0] \
                else "кот мелкий"
            return
        mk = cv2.GaussianBlur(m, (0, 0), 14)
        ys_, xs_ = np.nonzero(mk > 0.01)
        H_, W_ = self.img.shape[:2]
        box = (max(0, xs_.min() - 4), max(0, ys_.min() - 4), min(W_, xs_.max() + 5), min(H_, ys_.max() + 5))
        self.cat = dict(mask=mk, bottom=y + h, top=y, box=tuple(int(v) for v in box))

    def _apply_breath(self, f, t):
        if self.cat is None:
            return f
        a = 0.009*math.sin(2*math.pi*t/3.3 + self.ph[0])
        H_, W_ = f.shape[:2]
        yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
        b = self.cat["bottom"]
        dy = (b - yy)*(1 - 1/(1 + a))*self.cat["mask"]
        return cv2.remap(f, xx, (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def regions(self):
        """Прямоугольники, которые меняются: глаза, огонёк, кот (дыхание)."""
        out = [e["box"] for e in self.eyes]
        if self.flame is not None:
            out.append(self.flame["box"])
        if self.cat is not None:
            out.append(self.cat["box"])
        return out

    def frame_u8(self, t):
        """Кадр uint8 для сборки: копия картинки один раз, дальше на каждом кадре правятся только свои области."""
        if not hasattr(self, "_u8"):
            self._base8 = np.clip(self.img, 0, 255).astype(np.uint8)
            self._u8 = self._base8.copy()
            self._regs = self.regions()
        if not self._regs:
            return self._base8
        for x0, y0, x1, y1 in self._regs:
            self._u8[y0:y1, x0:x1] = self._base8[y0:y1, x0:x1]
        if self.cat is not None:                             # дыхание — по области кота, остальное — на ней же
            x0, y0, x1, y1 = self.cat["box"]
            sub = self.img[y0:y1, x0:x1].copy()
            self._apply_eyes_local(sub, t, x0, y0)
            self._apply_flame_local(sub, t, x0, y0)
            sub = self._breath_local(sub, t, x0, y0)
            self._u8[y0:y1, x0:x1] = np.clip(sub, 0, 255).astype(np.uint8)
            rest_e = [e for e in self.eyes if not _inside(e["box"], self.cat["box"])]
            rest_f = self.flame is not None and not _inside(self.flame["box"], self.cat["box"])
        else:
            rest_e, rest_f = self.eyes, self.flame is not None
        if rest_e or rest_f:
            for e in rest_e:
                X0, Y0, X1, Y1 = e["box"]
                sub = self.img[Y0:Y1, X0:X1].copy()
                self._apply_eyes_local(sub, t, X0, Y0, only=e)
                self._u8[Y0:Y1, X0:X1] = np.clip(sub, 0, 255).astype(np.uint8)
            if rest_f:
                X0, Y0, X1, Y1 = self.flame["box"]
                sub = self.img[Y0:Y1, X0:X1].copy()
                self._apply_flame_local(sub, t, X0, Y0)
                self._u8[Y0:Y1, X0:X1] = np.clip(sub, 0, 255).astype(np.uint8)
        return self._u8

    def _apply_eyes_local(self, sub, t, ox, oy, only=None):
        k = self.lid(t)
        if k <= 0.01:
            return
        for e in ([only] if only else self.eyes):
            X0, Y0, X1, Y1 = e["box"]
            a0, b0 = Y0 - oy, X0 - ox
            if a0 < 0 or b0 < 0 or a0 + (Y1 - Y0) > sub.shape[0] or b0 + (X1 - X0) > sub.shape[1]:
                continue
            view = sub[a0:a0 + (Y1 - Y0), b0:b0 + (X1 - X0)]
            self._lid_on(view, e, k)

    def _apply_flame_local(self, sub, t, ox, oy):
        if self.flame is None:
            return
        X0, Y0, X1, Y1 = self.flame["box"]
        a0, b0 = Y0 - oy, X0 - ox
        if a0 < 0 or b0 < 0 or a0 + (Y1 - Y0) > sub.shape[0] or b0 + (X1 - X0) > sub.shape[1]:
            return
        self._flame_on(sub[a0:a0 + (Y1 - Y0), b0:b0 + (X1 - X0)], t)

    def _breath_local(self, sub, t, ox, oy):
        a = 0.009*math.sin(2*math.pi*t/3.3 + self.ph[0])
        h, w = sub.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        b = self.cat["bottom"] - oy
        m = self.cat["mask"][oy:oy + h, ox:ox + w]
        dy = (b - yy)*(1 - 1/(1 + a))*m
        return cv2.remap(sub, xx, (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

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
