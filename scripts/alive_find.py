"""Находит на рисунке глаза кота (жёлто-зелёные круги) и огонёк на хвосте (оранжевое пятно) — для «живого кота»."""
import sys

import cv2
import numpy as np


TAIL_MIN = 0.35      # огонёк горит на хвосте: доля тёмной шерсти сразу под ним


def on_tail(v, box):
    """Под огоньком — тёмный хвост кота. 26.12 (L05): жёлтый песок в часах, деревянная рама и парта в крупном окне сходили
    за огонь, и «пламя» разъезжалось прямоугольником поверх рисунка."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    under = v[y1 - h//10:min(v.shape[0], y1 + int(0.35*h)), max(0, x0 + w//6):x1 - w//6]
    return under.size > 0 and float((under < 120).mean()) >= TAIL_MIN


def find(img):
    """img RGB uint8 -> dict(eyes=[(x0,y0,x1,y1)], flame=(x0,y0,x1,y1)|None, cat=mask float)."""
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    eye = ((h >= 26) & (h <= 48) & (s > 90) & (v > 140)).astype(np.uint8)
    eye = cv2.morphologyEx(eye, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(eye, 8)
    dark = v < 70

    def pupil(x, y, w, hh):                             # в глазу — тёмный зрачок: жёлтые предметы не глаза
        return dark[y:y + hh, x:x + w].mean() > 0.04
    cand = [(st[i, 4], tuple(st[i, :4])) for i in range(1, n)
            if st[i, 4] > 150 and 0.4 < st[i, 2]/max(1, st[i, 3]) < 2.4 and pupil(*st[i, :4])]
    cand.sort(reverse=True)
    eyes = []
    for a, (x, y, w, hh) in cand[:6]:
        for b, (x2, y2, w2, h2) in cand[:6]:
            if (x2, y2) != (x, y) and 0.22 < a/b < 4.5 and abs(y - y2) < max(hh, h2) and 0.5*w < abs(x - x2) < 5*w:
                eyes = sorted([(x, y, x + w, y + hh), (x2, y2, x2 + w2, y2 + h2)])
                break
        if eyes:
            break
    fl = ((h >= 5) & (h <= 22) & (s > 140) & (v > 170)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(fl, np.ones((7, 7), np.uint8)), 8)
    flame = None
    best = 0
    for i in range(1, n):
        x, y, w, hh, a = st[i]
        core = ((h[y:y + hh, x:x + w] >= 18) & (h[y:y + hh, x:x + w] <= 34) & (v[y:y + hh, x:x + w] > 225)).mean()
        if 200 < a < img.shape[0]*img.shape[1]*0.02 and hh > w*0.8 and core > 0.03 and a > best \
                and on_tail(v, (x, y, x + w, y + hh)):   # пламя: выше, чем
            # шире, с жёлтой серединой (подушечки лап — оранжевые, но без неё)
            best, flame = a, (x, y, x + w, y + hh)
    return dict(eyes=eyes, flame=flame)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
        print(p.split("/")[-1][:50], im.shape[:2], find(im))
