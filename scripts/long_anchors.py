#!/usr/bin/env python3
"""Слова-якоря длинного ролика (владелец 05.12, по образцу конкурента; одобрено на L01: «вариант 2», шрифт 65, красный 2).

Зачем: зритель с рассеянным вниманием и «туманом» смотрит, но главное не закрепляется. Якорь — 1–3 слова самого
главного, которые встают на экране ровно тогда, когда их говорит голос, чтобы мозг цеплялся за суть и за вехи
истории от начала до конца. Это не субтитры: не целые фразы и не мусорные слова.

Вид (решения владельца 05.12):
- слово проступает бледным призраком и за 0,2 с становится ярким с маленьким подскоком, на 0,1 с раньше голоса;
  несколько слов группы — друг за другом, на своих словах; группа уходит до склейки, не висит на чужом кадре;
- белые — наш шрифт жирных строк (long_fx); плохое/ловушка — красный, решение — зелёный: свой шрифт
  Rubik Spray Paint (OFL, assets/fonts/anchors) с тёмным «выдавленным» объёмом; кистью не закрашиваются;
- место — только верхняя или нижняя полоса (по центру, в углу, по бокам героя, две строки в углу); код смотрит все
  кадры, пока группа на экране, и ставит туда, где нет рисунка (линии туши, тёмное, цветное); места нет — якорь не
  ставится (рисунок не закрываем никогда), это попадает в отчёт; последнее слово видно ≥ 0,9 с, иначе группа
  остаётся и на следующем плане, если там свободно.

Вход — videos/NN/anchors.json:
    {"groups": [{"phrase": 13, "why": "веха истории: план на неделю",
                 "words": [{"text": "ПЛАН НА НЕДЕЛЮ", "word": "план", "tone": ""}]}]}
"cover_max" у группы — допуск доли рисунка под словом, если глазами проверено, что задета только линия фона
(стена, край листа), а не предмет; причина — в "why". phrase — номер фразы (0 — первая фраза хука, как в
phrase_timeline.json); word — слово голоса, на котором встаёт якорь («слово» или ["слово", k] — k-е вхождение
во фразе); tone — "" (белый), "bad" (красный), "good" (зелёный).
Без anchors.json ничего не меняется.

    python scripts/long_anchors.py videos/NN [--out final_anchors.mp4] [--crf 12]
Отчёт — media_plan/anchors_report.json (что встало, где, сколько видно последнее слово, что пропущено и почему)."""
import argparse
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import long_fx  # noqa: E402
import long_polish as P  # noqa: E402
import paper  # noqa: E402
import words as wordmatch  # noqa: E402

W, H, FPS = 1920, 1080, 24
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLOR_FONT = os.path.join(ROOT, "assets/fonts/anchors/RubikSprayPaint-Regular.ttf")
RED, RED_EXT = (214, 36, 36), (95, 12, 12)          # владелец 05.12: красный «2», тёмный объём как у конкурента
GREEN, GREEN_EXT = (52, 168, 70), (16, 66, 24)       # зелёный по той же схеме
GHOST = (200, 196, 188), (120, 116, 110)
LEAD = 0.10                # якорь встаёт чуть раньше слова — успеть прочитать
MARGIN, GAP = 56, 40
READ_MIN = 0.9             # последнее слово висит не меньше 0,9 с, иначе группа остаётся и на следующем плане
COVER_MAX = 0.03           # доля рисунка под якорем, выше — якорь не ставится
SIZES = (150, 135, 120, 108)


def glyph(text, size, tone, ghost=False):
    """Слово: белые — шрифт жирных строк; красные и зелёные — Rubik Spray Paint с тёмным объёмом вниз-вправо."""
    if tone not in ("bad", "good"):
        fill, stroke = GHOST if ghost else ((255, 255, 255), (0, 0, 0))
        return P.glyph(text, size, fill, stroke)
    fill, stroke = GHOST if ghost else ((RED if tone == "bad" else GREEN), (0, 0, 0))
    f = ImageFont.truetype(COLOR_FONT, size)
    st = long_fx.STROKE
    depth = max(4, int(round(9*size/150)))
    pad = st + 14 + depth
    w = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f)) + 2*pad
    h = int(size*1.35) + 2*pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if not ghost:
        ext = RED_EXT if tone == "bad" else GREEN_EXT
        for k in range(depth, 0, -1):
            d.text((pad + k, pad + k), text, font=f, fill=ext + (255,), stroke_width=st, stroke_fill=(20, 6, 6, 255))
    d.text((pad, pad), text, font=f, fill=tuple(fill) + (255,), stroke_width=st, stroke_fill=tuple(stroke) + (255,))
    a = np.asarray(im, np.float32)
    al = a[..., 3:]/255
    return np.dstack([a[..., :3]*al, al[..., 0]]).astype(np.float32)


def ink_box(rgba):
    a = rgba[..., 3] > 0.08
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return xs.min(), ys.min(), xs.max(), ys.max()


class Word:
    def __init__(self, text, t, cx, cy, size, tone):
        self.t, self.cx, self.cy = t - LEAD, cx, cy
        self.solid = glyph(text, size, tone)
        self.ghost = glyph(text, size, tone, ghost=True)
        if self.ghost.shape != self.solid.shape:              # у цветных объём шире — выравниваем слои
            g = np.zeros_like(self.solid)
            h, w = self.ghost.shape[:2]
            g[:h, :w] = self.ghost[:self.solid.shape[0], :self.solid.shape[1]]
            self.ghost = g

    def apply(self, f, t):
        u = t - self.t
        if u < 0:
            return f
        jx, jy = [(0, 0), (1, -1), (-1, 1), (1, 1)][(int(t*FPS)//2) % 4]     # дрожь на двойках, как у рисунка
        g = min(1.0, max(0.0, (u - 0.05)/0.15))                              # призрак → ярко за 0,2 с
        g = g*g*(3 - 2*g)
        img = self.ghost*(1 - g) + self.solid*g
        a = min(1.0, u/0.05)*(0.5 + 0.5*g)
        s = 0.9 + 0.1*long_fx.back_out(min(1.0, u/0.22))
        sh = img.copy()
        sh[..., :3] = 0
        f = long_fx._paste(f, sh, self.cx + 7 + jx, self.cy + 9 + jy, scale=s, alpha=a*0.32)
        return long_fx._paste(f, img, self.cx + jx, self.cy + jy, scale=s, alpha=a)


def grab(src, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(H, W, 3)


def busy_map(src, t0, t1):
    """Где рисунок за всё время группы: линии туши, тёмное, цветное (ровный фон — свободен), с запасом 13 px."""
    acc = np.zeros((H, W), bool)
    c = paper.color()                          # старая бумага сама тёплая: цветное — то, что ярче её тона (кремовая — 40)
    colour = 40 if max(c) - min(c) <= 12 else 40 + max(c) - min(c)
    for t in np.arange(t0, max(t0 + 0.05, t1 - 0.04), 0.2):
        f = grab(src, t).astype(np.int16)
        lum = f.mean(2).astype(np.float32)
        chroma = f.max(2) - f.min(2)
        g = cv2.GaussianBlur(lum, (0, 0), 2)
        edge = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
        acc |= (edge > 40) | (lum < 175) | (chroma > colour)
    return cv2.dilate(acc.astype(np.uint8), np.ones((27, 27), np.uint8)).astype(bool)


def place(words, busy):
    """Только верхняя или нижняя полоса: строкой (центр, слева, справа), по бокам героя, двумя строками в углу."""
    best = None
    for size in SIZES:
        dims = []
        for w in words:
            x0, y0, x1, y1 = ink_box(glyph(w["text"], size, w.get("tone", "")))
            dims.append((x1 - x0, y1 - y0))
        hh = max(d[1] for d in dims)
        line_w = sum(d[0] for d in dims) + GAP*(len(dims) - 1)
        for band in ("top", "bottom"):
            cy = MARGIN + hh/2 if band == "top" else H - MARGIN - hh/2
            lays = []
            if line_w <= W - 2*MARGIN:
                for x_start in ((W - line_w)/2, MARGIN, W - MARGIN - line_w):
                    xs, x = [], x_start
                    for d in dims:
                        xs.append(x + d[0]/2)
                        x += d[0] + GAP
                    lays.append(("line", xs, [cy]*len(xs)))
            if len(dims) == 2:
                if dims[0][0] + dims[1][0] + 200 <= W:
                    lays.append(("sides", [MARGIN + dims[0][0]/2, W - MARGIN - dims[1][0]/2], [cy, cy]))
                ys = ([MARGIN + hh/2, MARGIN + hh*1.5 + 14] if band == "top"
                      else [H - MARGIN - hh*1.5 - 14, H - MARGIN - hh/2])
                mw = max(d[0] for d in dims)
                for xc in (MARGIN + mw/2, W - MARGIN - mw/2):
                    lays.append(("stack", [xc, xc], ys))
            for kind, xs, cys in lays:
                cover = area = 0
                for (dw, dh), cx, cyy in zip(dims, xs, cys):
                    r = busy[int(cyy - dh/2):int(cyy + dh/2), int(cx - dw/2):int(cx + dw/2)]
                    cover += r.sum()
                    area += r.size
                share = cover/max(1, area)
                score = share + (0.004 if band == "bottom" else 0) + (150 - size)*0.0004
                if best is None or score < best[0]:
                    best = (score, share, size, list(zip(xs, cys)), band, kind)
        if best and best[1] <= 0.005:
            break
    return best


def cuts(video_dir):
    c = json.load(open(os.path.join(video_dir, "media_plan/shots_report.json")))["clips"]
    r = json.load(open(os.path.join(video_dir, "media_plan/render_manifest.json")))["clips"]
    by = {x["index"]: x for x in c}
    t, out = 0.0, []
    for x in r:
        if x["status"] != "ok":
            continue
        out += [round(t + a, 3) for a, _ in by[x["index"]]["views"]]
        t += x["dur"]
    return out + [t]


def word_times(video_dir):
    from speech_timing import SpeechTiming
    import script_parser
    s = SpeechTiming(video_dir)
    s.onsets(script_parser.parse_blocks(os.path.join(video_dir, "script.txt")))
    return s.word_times


def resolve(spec, wt):
    """Время каждого слова якоря по голосу (как sfx.json: слово по началу, k-е вхождение во фразе)."""
    out = []
    for g in spec["groups"]:
        ph = int(g["phrase"])
        ws = []
        for w in g["words"]:
            at = w["word"]
            stem, k = (at, 1) if isinstance(at, str) else (at[0], int(at[1]))
            hits = [x["start"] for x in wordmatch.occurrences(stem, wt[ph])]
            if len(hits) < k:
                raise SystemExit(f"якорь «{w['text']}»: слова «{stem}» (вхождение {k}) нет во фразе {ph}")
            ws.append({**w, "t": hits[k - 1]})
        out.append({**g, "words": ws})
    return out


def frames(src, t0, t1):
    n = int(round((t1 - t0)*FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{t1 - t0:.3f}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-r", str(FPS), "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for _ in range(n):
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.kill()


def snap(cs, t):
    """Склейка, что приходится на само слово (от LEAD до него и до 0,25 с после начала): склейки длинного ставятся на
    смысловое слово, и якорь с упреждением LEAD встал бы в прошлом плане и снялся бы склейкой через 0,1 с (L03 06.12:
    15 групп «видно 0,12 с»). Такой якорь встаёт ровно на склейке."""
    return next((c for c in cs if t - LEAD - 0.02 < c <= t + 0.25), None)


def plan(video_dir, src):
    spec = json.load(open(os.path.join(video_dir, "anchors.json"), encoding="utf-8"))
    groups = resolve(spec, word_times(video_dir))
    cs = cuts(video_dir)
    built, report = [], []
    for g in groups:                     # 06.12 (L03): склейка на самом слове — якорь встаёт с неё, в новом плане
        for w in g["words"]:
            c = snap(cs, w["t"])
            w["t"] = c + LEAD + 0.01 if c is not None else w["t"]
    for i, g in enumerate(groups):
        t0 = g["words"][0]["t"] - LEAD
        last = g["words"][-1]["t"] - LEAD
        end = next((c for c in cs if c > last + 0.05), cs[-1])
        if i + 1 < len(groups):
            end = min(end, groups[i + 1]["words"][0]["t"] - LEAD - 0.05)
        # 26.12, поле ролика "skip_transition": занятость — по самому плану, без хвоста перехода в начале и конце (слэш,
        # хлёст, шторка на 0,3 с проходят по всему кадру, и чистая полоса считалась занятой: L05 — 8 якорей из 37)
        a, b = (t0 + 0.36, max(t0 + 0.42, end - 0.2)) if spec.get("skip_transition") else (t0 - 0.02, end)
        busy = busy_map(src, a, b)
        res = place(g["words"], busy)
        if end - last < READ_MIN:
            nxt = next((c for c in cs if c > end + 0.01), None)
            cap = groups[i + 1]["words"][0]["t"] - LEAD - 0.05 if i + 1 < len(groups) else cs[-1]
            if nxt and nxt <= cap:
                r2 = place(g["words"], busy | busy_map(src, end + 0.02, nxt))
                if r2[1] <= max(COVER_MAX, float(g.get("cover_max", COVER_MAX))):   # 10.12: допуск группы (глазами)
                    end, res = nxt, r2
        _score, share, size, pos, band, kind = res
        row = {"phrase": g["phrase"], "text": " / ".join(w["text"] for w in g["words"]), "start": round(t0, 2),
               "end": round(end, 2), "band": band, "kind": kind, "size": size, "cover": round(float(share), 3),
               "last_visible": round(end - last, 2), "why": g.get("why", "")}
        if share > float(g.get("cover_max", COVER_MAX)):   # поле группы — допуск, проверенный глазами (с причиной)
            row["skipped"] = "нет места без рисунка ни сверху, ни снизу (крупный план) — якорь не ставится"
            report.append(row)
            continue
        ws = []
        for w, (cx, cy) in zip(g["words"], pos):
            gl = glyph(w["text"], size, w.get("tone", ""))
            ink = ink_box(gl)
            ws.append(Word(w["text"], w["t"], cx + gl.shape[1]/2 - (ink[0] + ink[2])/2,
                           cy + gl.shape[0]/2 - (ink[1] + ink[3])/2, size, w.get("tone", "")))
        built.append((t0, end, ws))
        report.append(row)
    return built, report, cs[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir")
    ap.add_argument("--out", default="final_anchors.mp4")
    ap.add_argument("--crf", default="12")
    a = ap.parse_args()
    vd = os.path.abspath(a.video_dir)
    paper.from_video(vd)                       # тон бумаги ролика — в карте занятости
    src = os.path.join(vd, "final.mp4")
    built, report, total = plan(vd, src)
    json.dump({"groups": report}, open(os.path.join(vd, "media_plan/anchors_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for r in report:
        print(("✗ " if "skipped" in r else "✓ ") + f"{r['start']:7.2f} {r['text']:<36} {r['band']}/{r['kind']} "
              f"кегль {r['size']} рисунка {r['cover']*100:.1f}% видно {r['last_visible']} с")
    tmp = os.path.join(vd, ".anchors_v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
                            str(FPS), "-i", "-", "-c:v", "libx264", "-crf", a.crf, "-preset", "slow", "-pix_fmt", "yuv420p",
                            tmp], stdin=subprocess.PIPE)
    for i, fr in enumerate(frames(src, 0.0, total)):
        t = i/FPS
        live = [ws for t0, end, ws in built if t0 - 0.001 <= t < end - 0.06]      # уходит до склейки
        if not live:
            enc.stdin.write(fr.tobytes())
            continue
        f = fr.astype(np.float32)
        for ws in live:
            for w in ws:
                f = w.apply(f, t)
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    out = os.path.join(vd, a.out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", src, "-map", "0:v", "-map", "1:a", "-c", "copy",
                    "-shortest", out], check=True)
    os.remove(tmp)
    print("Готово:", out)


if __name__ == "__main__":
    main()
