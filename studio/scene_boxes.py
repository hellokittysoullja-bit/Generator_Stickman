#!/usr/bin/env python3
"""Рамки кадров любого рилса-истории (формат 4) без рендера: сцена рисует SVG, движок студии (engine/layout) записывает
рамки Димы, кота и надписей. Для рилсов студии это делает их кит сам; у рилсов до студии (эталоны 110, 129–136) кит
старый — здесь он оборачивается на лету (people.dima82, people.dima_bed, кот, lib.cam), сам рисунок не меняется.

    python3 studio/scene_boxes.py videos/NNN/story [-o out.json]     # {sid: {t0, t1, closeup, samples: [...]}}

Нужен проверкам studio/must.py (EDGE, MOTION, TEXT_ON_PROP), чтобы сверять их с эталонами, у которых нет boxes.json.
"""
import argparse
import glob
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = (.1, .3, .5, .7, .9)
CAMS = []


def _scene_module(story, group):
    d = os.path.join(story, group)
    for p in sorted(glob.glob(os.path.join(d, "*.py"))):
        src = open(p, encoding="utf8").read()
        if "\ndef frame(sid, t)" in src:
            sys.path.insert(0, d)
            spec = importlib.util.spec_from_file_location("scene_" + group, p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            return m
    raise SystemExit(f"нет сцены с frame(sid, t) в {d}")


def collect(story, sids=None):
    story = os.path.abspath(story)
    sys.path.insert(0, os.path.join(story, "common"))
    sys.path.insert(1, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(story))), "scripts"))
    studio_kit = os.path.isdir(os.path.join(story, "common", "engine"))
    if not studio_kit:
        sys.path.append(HERE)                          # engine/ студии — только для записи рамок
    from engine import layout
    import lib
    import people
    import cat as CT
    if not getattr(people, "_studio_boxes", False):
        d82, bed, draw = people.dima82, getattr(people, "dima_bed", None), CT.draw

        def _d82(x, y, k, *a, **kw):
            fig = d82(x, y, k, *a, **kw)
            pose_ = a[1] if len(a) > 1 else kw.get("pose", "")
            sit = kw.get("feet") not in (None, "stand") or str(pose_).startswith("sit")
            try:
                layout.figure_boxes(fig, "Дима", feet=kw.get("feet"), hip=(x, y), pose="sit" if sit else "stand")
            except (KeyError, TypeError, ValueError):
                pass
            return fig
        people.dima82 = _d82
        if bed:
            def _bed(x, y, k=0.5, *a, **kw):
                fig = bed(x, y, k, *a, **kw)
                try:
                    layout.figure_boxes(fig, "Дима", pose="lie")
                except (KeyError, TypeError, ValueError):
                    pass
                return fig
            people.dima_bed = _bed

        def _cat(x, y, k, st, t):
            layout.cat_boxes(x, y, k)
            return draw(x, y, k, st, t)
        CT.draw = _cat
        people._studio_boxes = True
        cam0 = lib.cam

        def _cam(cx, cy, s, rot=0.0):
            layout.set_cam(cx, cy, s, rot)
            return cam0(cx, cy, s, rot)
        lib.cam = _cam
    if not getattr(people, "_studio_marks", False):         # метки героев: «детали обстановки» считаются без них
        def _mark(fn, key):
            def w(*a, **kw):
                r = fn(*a, **kw)
                if isinstance(r, dict) and isinstance(r.get(key), str):
                    r = dict(r)
                    r[key] = "<!--CH-->" + r[key] + "<!--/CH-->"
                elif isinstance(r, str):
                    r = "<!--CH-->" + r + "<!--/CH-->"
                return r
            return w
        people.dima82 = _mark(people.dima82, "svg")
        if hasattr(people, "dima_bed"):
            people.dima_bed = _mark(people.dima_bed, "svg")
        CT.draw = _mark(CT.draw, "svg")
        if hasattr(CT, "curl"):
            CT.curl = _mark(CT.curl, "svg")
        people._studio_marks = True
    if not getattr(lib, "_studio_cam_rec", False):          # запись строк камеры кадра: без них сравнивается только мир
        cam1 = lib.cam

        def _cam_rec(cx, cy, s, rot=0.0):
            r = cam1(cx, cy, s, rot)
            CAMS.append(r)
            return r
        lib.cam = _cam_rec
        lib._studio_cam_rec = True
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    mods = {}
    out = {}
    for s in sh["shots"]:
        if sids and s["id"] not in sids:
            continue
        g = s.get("group", "ext_a")
        if g not in mods:
            mods[g] = _scene_module(story, g)
        overs = [m.over for m in (mods[g], sys.modules.get("h4")) if m is not None and callable(getattr(m, "over", None))]
        smp, worlds = [], []
        for u in SAMPLES:
            t = s["t0"] + (s["t1"] - s["t0"]) * u
            layout.begin()
            CAMS.clear()
            svg = mods[g].frame(s["id"], t)
            boxes = [dict(b, box=[round(v, 1) for v in b["box"]]) for b in layout.screen_boxes()]
            world = [dict(b, box=[round(v, 1) for v in b["box"]]) for b in layout.REG["world"]]
            for c in CAMS:
                svg = svg.replace(c, "CAM")
            svg = re.sub(r'(id="|#)([A-Za-z_]+?)\d+', r"\1\2", svg)      # счётчики lib.uid растут от кадра к кадру
            for ov in overs:                       # надписи поверх кадра (заголовок, плашки) — не движение мира
                o_ = ov(t)
                if o_:
                    svg = svg.replace(o_, "")
            worlds.append(re.sub(r'<g transform="translate\([^"]*\) rotate\([^"]*\) scale\([^"]*\) translate\([^"]*\)"', "<g HOOK", svg)
                          if s is sh["shots"][0] else svg)
            smp.append({"t": round(t, 3), "boxes": boxes, "world": world})
        mid = re.sub(r"<!--CH-->.*?<!--/CH-->", "", worlds[len(worlds) // 2], flags=re.S)
        out[s["id"]] = {"t0": s["t0"], "t1": s["t1"], "closeup": bool(s.get("closeup")), "samples": smp,
                        "world_moves": len(set(worlds)) > 1, "detail": len(re.findall(r"<(?:path|rect|ellipse|circle|polygon|line)\b", mid))}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("ids", nargs="*")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    d = collect(a.story, a.ids or None)
    txt = json.dumps(d, ensure_ascii=False)
    if a.out:
        open(a.out, "w", encoding="utf8").write(txt)
    else:
        print(txt)


if __name__ == "__main__":
    main()
