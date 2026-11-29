#!/usr/bin/env python3
"""Рендер клипов рилса-истории с кэшем (студия). Клип перерисовывается, только если изменилось то, что его рисует:
код его frame_<id> (и функций frame_*, которые он зовёт), общий код сцены (всё в scenes.py, кроме чужих frame_*),
common/, время слов, время планов, сам план. Контракт клипа — как у make.py рилсов 101–136: clips/<id>.mp4, 1080×1920,
30 к/с, H.264 CRF 16 preset slow, yuv420p, клип = max(0, t0 − pad) … min(t1 + pad, end).

    python3 studio/render.py videos/NNN/story [s01 s05 …] [-P 3] [--preview] [--force]

--preview — черновик: каждый второй кадр повторяет SVG предыдущего (SVG-генерация — ~75 % времени), клипы в clips_preview/.
Рядом с клипом — <id>.boxes.json: рамки лиц, героев, кота, надписей и предметов (studio/engine/layout.py) на 5 моментах
плана и все надписи плана — по ним проверяет story_qc.py.
"""
import argparse
import ast
import re
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FPS = 30


def _h(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
        h.update(b"\0")
    return h.hexdigest()[:20]


def scene_file(story, group):
    d = os.path.join(story, group)
    for name in ("scenes.py",):
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    raise SystemExit(f"нет {group}/scenes.py в {story}")


def scene_slices(path):
    """{sid: исходник frame_<sid> и всех frame_*, которые он зовёт}, общий исходник (всё остальное)."""
    src = open(path, encoding="utf8").read()
    tree = ast.parse(src)
    lines = src.split("\n")
    frames, shared = {}, []
    for node in tree.body:
        seg = "\n".join(lines[node.lineno - 1 - len(getattr(node, "decorator_list", [])):node.end_lineno])
        if isinstance(node, ast.FunctionDef) and node.name.startswith("frame_"):
            calls = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and n.id.startswith("frame_")}
            frames[node.name[6:]] = (seg, calls - {node.name})
        else:
            shared.append(seg)
    out = {}
    for sid in frames:
        seen, stack, parts = set(), [sid], []
        while stack:
            k = stack.pop()
            if k in seen or k not in frames:
                continue
            seen.add(k)
            parts.append(frames[k][0])
            stack += [c[6:] for c in frames[k][1]]
        out[sid] = "\n".join(sorted(parts))
    return out, "\n".join(shared)


def _window(v):
    """(t_in, t_out) надписи плана (title, label, label2, kot) — или None, если это не надпись со временем."""
    if isinstance(v, dict) and "t_in" in v:
        return v["t_in"], max(v.get("t_out", 1e9), v.get("t_small", 0))
    return None


def tree_hash(d, exts=(".py", ".js", ".html", ".json")):
    h = hashlib.sha256()
    for root, dirs, files in sorted(os.walk(d)):
        dirs[:] = sorted(x for x in dirs if x not in ("__pycache__", "tmp"))
        for f in sorted(files):
            if f.endswith(exts):
                p = os.path.join(root, f)
                h.update(os.path.relpath(p, d).encode())
                h.update(open(p, "rb").read())
    return h.hexdigest()


def keys(story, preview=False):
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    words = open(os.path.join(story, "voice", "words.json"), "rb").read()
    glob = {k: v for k, v in sh.items() if k != "shots" and k != "_"}
    times = {s["id"]: (s["t0"], s["t1"]) for s in sh["shots"]}
    common = tree_hash(os.path.join(story, "common"))
    ext = _h(*[open(os.path.join(REPO, "scripts", f), "rb").read() for f in ("anim.py", "story_cta_tg.py", "story_cta_laptop.py")
               if os.path.exists(os.path.join(REPO, "scripts", f))])
    cache = {}
    out = {}
    for s in sh["shots"]:
        g = s.get("group", "ext_a")
        if g not in cache:
            p = scene_file(story, g)
            sl, shared = scene_slices(p)
            side = _h(*[open(os.path.join(os.path.dirname(p), f), "rb").read() for f in sorted(os.listdir(os.path.dirname(p)))
                        if f.endswith(".py") and f != "scenes.py"])     # прочие модули группы: свой костюм, помощники
            cache[g] = (sl, shared, side)
        sl, shared, side = cache[g]
        plan = {k: v for k, v in s.items() if k not in ("what",)}
        a, b = max(0.0, s["t0"] - sh["pad"]), min(s["t1"] + sh["pad"], sh["end"])
        own_glob = {k: v for k, v in glob.items() if not _window(v) or (_window(v)[0] <= b + .2 and _window(v)[1] >= a - .2)}
        src = sl.get(s["id"], "?") + shared
        if any(x in src for x in ('SH["shots"]', "SH['shots']", "SHOT.", "SHOT[", "for s in SHOT")):
            ref = sorted(times)                       # код перебирает все планы — ключ от всех времён
        else:
            ref = sorted({s["id"]} | {m for m in re.findall(r"[\"']([a-z]\w*\d\w*)[\"']", src) if m in times})
        out[s["id"]] = _h("v2", preview, sl.get(s["id"], "?"), shared, side, common, words, json.dumps(own_glob, sort_keys=True, ensure_ascii=False),
                          json.dumps([(r, times[r]) for r in ref]), json.dumps(plan, sort_keys=True, ensure_ascii=False), ext)
    return sh, out


# ─── один клип (в своём процессе) ───
def render_one(story, sid, preview=False, nproc=1):
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    shot = next(s for s in sh["shots"] if s["id"] == sid)
    g = shot.get("group", "ext_a")
    common = os.path.join(story, "common")
    sys.path.insert(0, common)
    sys.path.insert(0, os.path.join(story, g))
    import scenes  # noqa: E402
    from engine import layout  # noqa: E402
    a = max(0.0, shot["t0"] - sh["pad"])
    b = min(shot["t1"] + sh["pad"], sh["end"])
    n = int(round((b - a) * FPS))
    times = [a + k / FPS for k in range(n)]
    samples = sorted({min(n - 1, max(0, int(round((shot["t0"] + (shot["t1"] - shot["t0"]) * u - a) * FPS)))) for u in (.03, .25, .5, .75, .97)}
                     | ({0} if shot.get("hook") else set()))
    cdir = os.path.join(story, "clips_preview" if preview else "clips")
    os.makedirs(cdir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix=sid + "_", dir=os.environ.get("STORY_TMP") or None)
    texts, snaps = {}, []
    t_start = time.time()
    B = 30
    segs = []
    rjs = os.path.join(common, "render.js")
    srv = None
    if nproc == 1 and "--serve" in open(rjs, encoding="utf8").read() and not os.environ.get("STUDIO_COLD"):
        srv = subprocess.Popen(["node", rjs, "--serve"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)   # тёплый Chromium
    try:
        for bi in range(0, n, B):
            lst = []
            for k in range(bi, min(n, bi + B)):
                if preview and k % 2 == 1 and lst:
                    lst.append(lst[-1])
                    continue
                layout.begin()
                svg = scenes.frame(sid, times[k])
                p = os.path.join(tmp, f"f{k:05d}.svg")
                open(p, "w").write(svg)
                lst.append(p)
                for bx in layout.REG["world"] + layout.REG["screen"]:
                    if bx["kind"] in ("text", "text_local") and bx["label"] not in texts:
                        texts[bx["label"]] = round(times[k], 3)
                if k in samples:
                    bs = layout.screen_boxes()
                    snaps.append({"t": round(times[k], 3), "boxes": [dict(b_, box=[round(v, 1) for v in b_["box"]]) for b_ in bs],
                                  "issues": _check(layout, [b_ for b_ in bs if b_["kind"] != "text_local"], shot.get("closeup"),
                                                   bool(shot.get("hook")) and k == 0)})
            lf = os.path.join(tmp, "list.txt")
            open(lf, "w").write("\n".join(lst))
            pre = os.path.join(tmp, f"seg{bi // B:04d}")
            if srv:
                srv.stdin.write(f"{lf}\tmp4\t{pre}\n")
                srv.stdin.flush()
                if srv.stdout.readline().strip() != "ok":
                    raise RuntimeError(f"render.js --serve не ответил на {sid}")
            else:
                subprocess.check_call(["node", rjs, lf, "mp4", str(nproc), pre])
            segs += sorted(os.path.join(tmp, x) for x in os.listdir(tmp) if x.startswith(os.path.basename(pre) + "_") and x.endswith(".mp4"))
            for p in set(lst):
                os.remove(p)
        cat = os.path.join(tmp, "concat.txt")
        open(cat, "w").write("".join(f"file '{s}'\n" for s in segs))
        out = os.path.join(cdir, f"{sid}.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", cat, "-c", "copy",
                               "-movflags", "+faststart", out + ".tmp.mp4"])
        os.replace(out + ".tmp.mp4", out)
    finally:
        if srv:
            srv.stdin.close()
            srv.wait(timeout=60)
        shutil.rmtree(tmp, ignore_errors=True)
    json.dump({"id": sid, "t0": shot["t0"], "t1": shot["t1"], "texts": texts, "samples": snaps},
              open(os.path.join(cdir, f"{sid}.boxes.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print(f"{sid}: {n} кадров за {time.time() - t_start:.0f} с", flush=True)


def _check(layout, boxes, closeup, hook0):
    """layout.check рилса (у рилса своя замороженная копия движка: старые копии не знают hook0)."""
    try:
        return layout.check(boxes, closeup=closeup, hook0=hook0)
    except TypeError:
        return layout.check(boxes, closeup=closeup)


def frame_png(story, sid, t=None, out=None):
    """Один кадр плана в PNG без клипов (в своём процессе): t — время ролика, по умолчанию середина плана.
    Печатает путь и замечания layout.check по рамкам этого кадра."""
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    shot = next(s for s in sh["shots"] if s["id"] == sid)
    t = (shot["t0"] + shot["t1"]) / 2 if t is None else t
    common = os.path.join(story, "common")
    sys.path.insert(0, common)
    sys.path.insert(0, os.path.join(story, shot.get("group", "ext_a")))
    import scenes  # noqa: E402
    from engine import layout  # noqa: E402
    layout.begin()
    svg = scenes.frame(sid, t)
    bs = layout.screen_boxes()
    issues = _check(layout, [b for b in bs if b["kind"] != "text_local"], shot.get("closeup"), bool(shot.get("hook")) and t < 1e-3)
    out = out or os.path.join(story, f".frame_{sid}.png")
    tmp = tempfile.mkdtemp(prefix="png_")
    try:
        sp = os.path.join(tmp, "f.svg")
        open(sp, "w").write(svg)
        lf = os.path.join(tmp, "l.txt")
        open(lf, "w").write(f"{sp}\t{out}")
        subprocess.check_call(["node", os.path.join(common, "render.js"), lf, "png", "1", os.path.join(tmp, "x")])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"кадр {sid} t={t:.2f}: {out}")
    for code, msg in issues:
        print(f"  {code}: {msg}")
    for b in bs:
        if b["kind"] in ("hero", "face", "cat", "prop", "text"):
            print(f"  {b['kind']:5s} {b['label'][:24]:24s} {[round(v) for v in b['box']]}" + (f" pose={b['pose']}" if b.get("pose") else ""))
    return out


def frames_sheet(story, out=None, width=360, cols=6):
    """Лист «кадр с середины каждого плана» без клипов: SVG всех середин → один запуск render.js → лист .sheet_frames.jpg.
    ~5–15 с на рилс вместо черновика (~2,5 мин). Рамки и замечания layout.check печатаются по каждому плану."""
    from PIL import Image, ImageDraw
    story = os.path.abspath(story)
    common = os.path.join(story, "common")
    tmp = tempfile.mkdtemp(prefix="frames_")
    code = (f"import sys, json\nsys.path.insert(0, {common!r})\nfrom engine import layout\nmods = {{}}\nout = []\n"
            f"sh = json.load(open({os.path.join(story, 'shots.json')!r}))\n"
            "for s in sh['shots']:\n"
            "    g = s.get('group', 'ext_a')\n"
            f"    sys.path.insert(0, {story!r} + '/' + g)\n"
            "    import importlib\n"
            "    if g not in mods:\n"
            "        mods[g] = importlib.import_module('scenes')\n"
            "    t = (s['t0'] + s['t1']) / 2\n"
            "    layout.begin()\n"
            "    svg = mods[g].frame(s['id'], t)\n"
            f"    p = {tmp!r} + '/' + s['id'] + '.svg'\n"
            "    open(p, 'w').write(svg)\n"
            "    bs = [b for b in layout.screen_boxes() if b['kind'] != 'text_local']\n"
            "    out.append({'id': s['id'], 't': t, 'issues': layout.check(bs, closeup=s.get('closeup'))})\n"
            "print(json.dumps(out, ensure_ascii=False))\n")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    info = json.loads(r.stdout.strip().split("\n")[-1])
    lf = os.path.join(tmp, "l.txt")
    open(lf, "w").write("\n".join(f"{tmp}/{x['id']}.svg\t{tmp}/{x['id']}.png" for x in info))
    subprocess.check_call(["node", os.path.join(common, "render.js"), lf, "png", "3", os.path.join(tmp, "x")])
    h = width * 16 // 9
    rows = (len(info) + cols - 1) // cols
    sheet = Image.new("RGB", (width * cols, h * rows), "#222")
    for k, x in enumerate(info):
        im = Image.open(f"{tmp}/{x['id']}.png").convert("RGB").resize((width, h))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, width, 24), fill="#000")
        d.text((6, 5), f"{x['id']} {x['t']:.1f}s", fill="#fff")
        sheet.paste(im, ((k % cols) * width, (k // cols) * h))
        for code_, msg in x["issues"]:
            print(f"  {x['id']}: {code_} {msg}")
    out = out or os.path.join(story, ".sheet_frames.jpg")
    sheet.save(out, quality=85)
    shutil.rmtree(tmp, ignore_errors=True)
    print("лист кадров без клипов:", out)
    return out


def render(story, ids=None, P=3, preview=False, force=False):
    """Перерисовать устаревшие клипы параллельно (P процессов). Возвращает (перерисованные, взятые из кэша)."""
    story = os.path.abspath(story)
    sh, ks = keys(story, preview)
    cdir = os.path.join(story, "clips_preview" if preview else "clips")
    os.makedirs(cdir, exist_ok=True)
    todo, cached = [], []
    for s in sh["shots"]:
        sid = s["id"]
        if ids and sid not in ids:
            continue
        kp = os.path.join(cdir, f"{sid}.key")
        ok = os.path.exists(os.path.join(cdir, f"{sid}.mp4")) and os.path.exists(kp) and open(kp).read().strip() == ks[sid]
        (cached if ok and not force else todo).append(sid)
    if cached:
        print("из кэша:", " ".join(cached))
    run, fails = {}, []
    queue = list(todo)
    while queue or run:
        while queue and len(run) < P:
            sid = queue.pop(0)
            cmd = [sys.executable, os.path.abspath(__file__), story, sid, "--one"] + (["--preview"] if preview else [])
            run[sid] = subprocess.Popen(cmd)
        for sid, pr in list(run.items()):
            if pr.poll() is not None:
                del run[sid]
                if pr.returncode == 0:
                    open(os.path.join(cdir, f"{sid}.key"), "w").write(ks[sid])
                else:
                    fails.append(sid)
        time.sleep(.3)
    if fails:
        raise SystemExit(f"клипы не нарисованы: {' '.join(fails)}")
    return todo, cached


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("ids", nargs="*")
    ap.add_argument("-P", type=int, default=3)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--one", action="store_true")
    ap.add_argument("--png", nargs="?", const=-1.0, type=float, help="один кадр в PNG: время ролика (без числа — середина плана)")
    a = ap.parse_args()
    if a.png is not None:
        frame_png(os.path.abspath(a.story), a.ids[0], None if a.png < 0 else a.png)
    elif a.one:
        render_one(os.path.abspath(a.story), a.ids[0], a.preview)
    else:
        render(a.story, a.ids or None, a.P, a.preview, a.force)


if __name__ == "__main__":
    main()
