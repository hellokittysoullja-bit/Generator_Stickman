#!/usr/bin/env python3
"""Формат «ночь»: проверка раскладки ВСЕГО ролика на каждом кадре (рилс 137, правка 29.11).

Слои размечены в SVG атрибутом data-ck: scene (фон сцены: стена комнаты, поле плиток), dima, cat (части тела), moon, label
(надписи, плашки, карточки, вкладки, штампы, шапка), icon (значки без текста), panel (макеты экрана, документ, стикер — на них надписи лежать могут).
nf_layout.js отдаёт для каждого слоя четыре угла его рамки на экране с учётом камеры. Проверки:
  1. край сцены не виден: стена или поле плиток покрывает весь кадр над столом (0…1080 × 0…1358);
  2. надпись не лежит на Диме, коте и на другой надписи (рамки не пересекаются; непрозрачность < 0,15 не считается);
  3. надписи, Дима (голова, телефон), кот и панели не ближе MARGIN px к краю кадра (снизу граница — стол 1358 px;
     тело Димы срезано столом по задумке).
Слои размытого влёта (data-ghost) не проверяются: это копии того же кадра.

    python scripts/night_format/nf_check_layout.py videos/NN [--margin 40] [--step 1]
"""
import json
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import tempfile

import nf_render

HERE = os.path.dirname(os.path.abspath(__file__))
TOP, BOTTOM = 0, 1358
ALLOWED = {("label:stamp", "panel")}


def bbox(q):
    xs, ys = [p[0] for p in q], [p[1] for p in q]
    return min(xs), min(ys), max(xs), max(ys)


def inside(q, x, y):
    """Точка внутри четырёхугольника (углы в порядке getBBox: tl, tr, bl, br)."""
    poly = [q[0], q[1], q[3], q[2]]
    s = 0
    for i in range(4):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % 4]
        c = (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)
        if c != 0:
            if s == 0:
                s = 1 if c > 0 else -1
            elif (c > 0) != (s > 0):
                return False
    return True


def inter(a, b, pad=0.0):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def main():
    vdir = os.path.abspath(sys.argv[1])
    margin = int(sys.argv[sys.argv.index("--margin") + 1]) if "--margin" in sys.argv else 40
    step = int(sys.argv[sys.argv.index("--step") + 1]) if "--step" in sys.argv else 1
    m = nf_render.load(vdir)
    n = int(round(m.DURATION * 30))
    base = os.environ.get("NF_TMP", "/tmp/nf_tmp")
    os.makedirs(base, exist_ok=True)
    tmp = tempfile.mkdtemp(dir=base)
    jobs = [(k / 30, os.path.join(tmp, f"f{k:05d}.svg")) for k in range(0, n, step)]
    with mp.Pool(4, nf_render._init, (vdir,)) as p:
        p.map(nf_render._job, jobs, chunksize=20)
    open(os.path.join(tmp, "list.txt"), "w").write("\n".join(f"{t:.4f}\t{f}" for t, f in jobs))
    out = os.path.join(tmp, "layout.jsonl")
    subprocess.check_call(["node", os.path.join(HERE, "nf_layout.js"), os.path.join(tmp, "list.txt"), out, "4"])
    probs = {"scene": [], "overlap": [], "edge": []}
    seen = set()
    for line in open(out):
        fr = json.loads(line)
        t = fr["t"]
        els = [e for e in fr["els"] if e["op"] >= 0.15]
        scenes = [e for e in els if e["ck"] == "scene"]
        corners = [(0, TOP), (1080, TOP), (0, BOTTOM), (1080, BOTTOM)]
        if scenes and not any(all(inside(e["q"], x, y) for x, y in corners) for e in scenes):
            probs["scene"].append(t)
        labels = [e for e in els if e["ck"] == "label"]
        icons = [e for e in els if e["ck"] == "icon"]      # значки без текста (40 мини-вкладок): между собой не проверяются
        bodies = [e for e in els if e["ck"] in ("dima", "cat", "moon")]
        for i, a in enumerate(labels + icons):
            ba = bbox(a["q"])
            others = (labels[i + 1:] + icons + bodies) if i < len(labels) else bodies
            for b in others:
                if b["n"] == a["n"]:
                    continue
                if inter(ba, bbox(b["q"])):
                    key = (a["n"], b["n"])
                    probs["overlap"].append((t, a["n"], b["n"]))
                    seen.add(key)
        for e in els:
            if e["ck"] == "scene" or (e["ck"] == "dima" and bbox(e["q"])[3] > BOTTOM - 5):
                continue                                   # фон и тело Димы, срезанное столом
            x0, y0, x1, y1 = bbox(e["q"])
            if y0 > BOTTOM:
                continue                                   # под столом не видно
            d = min(x0, 1080 - x1, y0)
            if d < margin:
                probs["edge"].append((t, e["n"], round(d)))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"проверено кадров: {len(jobs)}")
    for k, v in probs.items():
        print(f"{k}: {len(v)}")
        groups = {}
        for x in v:
            key = x[1:] if isinstance(x, tuple) else ("",)
            key = tuple(k_ for k_ in key if not isinstance(k_, (int, float)))
            groups.setdefault(key, []).append(x[0] if isinstance(x, tuple) else x)
        for key, ts in groups.items():
            print(f"   {key}: {len(ts)} кадров, {min(ts):.2f}–{max(ts):.2f} с")
    sys.exit(1 if any(probs.values()) else 0)


if __name__ == "__main__":
    main()
