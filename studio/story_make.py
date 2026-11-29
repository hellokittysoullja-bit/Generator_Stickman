#!/usr/bin/env python3
"""Студия рилсов-историй (формат 4): одна команда на всю рутину. Шаги идемпотентны и с кэшем — повторный запуск делает
только то, что изменилось.

    python3 studio/story_make.py init NNN_имя [--voice-from videos/XXX/story] [--from-reel videos/XXX/story]
    python3 studio/story_make.py videos/NNN_имя/story              # всё: голос → план → клипы → сборка → громкость → проверки → лист
    python3 studio/story_make.py videos/NNN_имя/story --preview    # черновик: каждый 2-й кадр, сборка veryfast → reel_preview.mp4
    python3 studio/story_make.py videos/NNN_имя/story --only render s05 s06 -P 3
    python3 studio/story_make.py videos/NNN_имя/story --ship       # + строка очереди + коммит своих путей + push

--bg — тот же запуск в фоне (лог story/.make.log), --status — шаг, клипы, хвост лога. Шаги (--only <шаг>): voice, plan, must, render, build, loud, qc, sheet, queue, commit. --frame sNN [t] — один кадр в PNG.
must (studio/must.py) не пускает к клипам план без обязательных элементов; после клипов — проверка их в кадре.
Голос платный только при новом тексте (кэш по подписи reel_voice). Клипы — studio/render.py (кэш по коду своего плана).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
LUFS_LO, LUFS_HI, PEAK_MAX = -18.0, -15.0, -1.0
GITIGNORE = "clips/\nclips_preview/\n.qc_preview/\n*/tmp/\n.sheet*.jpg\n.frame_*.png\n.sheet_frames.jpg\n.make.log\n.make.status\n.preview/\nreel_preview.mp4\n.build.key*\n.qc.txt\n.video.mp4\n.mix.f32\n"


def sh(cmd, **kw):
    print("$", " ".join(cmd) if isinstance(cmd, list) else cmd, flush=True)
    return subprocess.run(cmd, check=True, **kw)


def repo_of(path):
    r = subprocess.run(["git", "-C", path, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else REPO


# ─── init ───
SCENES_TEMPLATE = '''"""Рилс {num}: все планы. frame(sid, t) -> SVG 1080×1920, t — время ролика. Время — только из shots.json и
voice/words.json (W(i) — начало слова i, WE(i) — конец, T0/T1 — границы плана). Справка — studio/STUDIO.md."""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "common"))
from h4 import *  # noqa: E402,F401,F403
from h4 import CT, PR, lib, people  # noqa: E402,F401
from engine import camera, layout, motion, pose  # noqa: E402,F401

HIT = stress(0, .3)           # ударный слог хука


def frame_s01(t):
    """ХУК: …"""
    o = [plain_room(t)]
    f = stand(380, t, "proud82", "d82_rest", k=.8)
    o.append(f["svg"])
    o.append(cat(800, RFL, 1.0, t))
    return hook_view("".join(o), t, HIT, 560, 1040, 1.0)


def frame_s02(t):
    """ПЕТЛЯ: кадр хука, камера разгоняется к его первому кадру."""
    o = [plain_room(t)]
    o.append(stand(380, t, "proud82", "d82_rest", k=.8)["svg"])
    o.append(cat(800, RFL, 1.0, t))
    return loop_view("".join(o), t, T0("s02"), T1("s02"), HIT, 560, 1040, 1.0)


def frame(sid, t):
    lib.DEFS.clear()
    return globals()["frame_" + sid](t)
'''

PLAN_TEMPLATE = '''"""План рилса {num} по голосу: python3 plan.py (studio/story_make.py зовёт сам) → shots.json и sound.json."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "common"))
import plan_studio  # noqa: E402

# (id, сцена, начало: индекс слова | секунды | None — петля после последнего слова, хлёст, что в кадре[, опции])
# опции: {{"events": [("hit", слово), ("fly", секунды), …], "closeup": True, "group": "ext_a"}}
P = [
    ("s01", "hook", 0.0, False, "ХУК с 0 с: …", {{"events": [("hit", 0)]}}),
    ("s02", "loop", None, True, "ПЕТЛЯ: кадр хука"),
]


def extra(W, WE, T, T1, end):
    # studio/must.py проверяет: title с кадра 0 (3+ слова — две строки через \n, кегль ≥ 103); фраза «Вот что я поменял»
    # → label «ВОТ ЧТО Я ПОМЕНЯЛ»; итог (reel.json result_screen) → label2 на фразе-итоге; призыв code → kot с t0 призыва.
    return {{
        "title": {{"text": "ХУК\nНА ЭКРАНЕ", "t_in": 0.0, "t_out": T["s02"], "hits": [0], "why": "надпись хука с кадра 0"}},
        # "label": {{"text": "ВОТ ЧТО Я ПОМЕНЯЛ", "t_in": W(21), "t_out": W(57), "why": "фраза решения и решение"}},
        # "label2": {{"text": "8:00 И КОФЕ", "t_in": W(73), "t_out": T["s18"] - .12, "why": "итог"}},
        # "kot": {{"text": "КОТ", "t_in": T["s14"], "t_small": T["s15"], "t_out": W(70), "why": "кодовое слово"}},
    }}


def sfx(W, T):
    return []      # ручные звуки (главнее авто): ("level_up", "почему", {{"word": 12}})


if __name__ == "__main__":
    plan_studio.build(HERE, "{num}", P, extra, sfx)
'''


def init(name, voice_from=None, from_reel=None):
    story = os.path.join(REPO, "videos", name, "story")
    os.makedirs(story, exist_ok=True)
    common = os.path.join(story, "common")
    if os.path.exists(common):
        print("common/ уже есть — кит не копирую (рилс заморожен на своей версии кита)")
    else:
        shutil.copytree(os.path.join(HERE, "kit"), common, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(os.path.join(HERE, "engine"), os.path.join(common, "engine"), ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(os.path.join(HERE, "props"), os.path.join(common, "studio_props"), ignore=shutil.ignore_patterns("__pycache__", "*.jpg", "*.md"))
    num = name.split("_")[0]
    os.makedirs(os.path.join(story, "ext_a"), exist_ok=True)
    for p, txt in ((os.path.join(story, "ext_a", "scenes.py"), SCENES_TEMPLATE), (os.path.join(story, "plan.py"), PLAN_TEMPLATE)):
        if not os.path.exists(p):
            open(p, "w", encoding="utf8").write(txt.format(num=num))
    gi = os.path.join(story, ".gitignore")
    if not os.path.exists(gi):
        open(gi, "w").write(GITIGNORE)
    src = from_reel or voice_from
    if src:
        for f in ("reel.json", "script.txt", "dialog.json"):
            if os.path.exists(os.path.join(src, f)) and not os.path.exists(os.path.join(story, f)):
                shutil.copy(os.path.join(src, f), os.path.join(story, f))
    if from_reel and os.path.exists(os.path.join(from_reel, "shots.json")):     # надписи исходного рилса — в reel.json
        rp = os.path.join(story, "reel.json")
        if os.path.exists(rp):
            spec, src_sh = json.load(open(rp, encoding="utf8")), json.load(open(os.path.join(from_reel, "shots.json"), encoding="utf8"))
            for k in ("label", "label2"):
                txt = (src_sh.get(k) or {}).get("text", "")
                if txt and not txt.upper().startswith("ВОТ ЧТО Я ПОМЕНЯЛ") and not spec.get("result_screen") and k == "label2":
                    spec["result_screen"] = txt
            if src_sh.get("title", {}).get("text"):
                spec.setdefault("hook_title", src_sh["title"]["text"])
            json.dump(spec, open(rp, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    if voice_from:
        for d in ["voice"] + [x for x in os.listdir(voice_from) if x.startswith("v_")]:
            s_, d_ = os.path.join(voice_from, d), os.path.join(story, d)
            if os.path.isdir(s_) and not os.path.exists(d_):
                shutil.copytree(s_, d_)
    if not os.path.exists(os.path.join(story, "reel.json")):
        json.dump({"_": f"рилс {num}, формат 4 (студия)", "title": "", "kind": "Х", "voice": "male2", "hook_screen": "", "cta": "",
                   "pains": [], "result_screen": "",
                   "beats": [{"text": "…", "voice": "[energetic] [enthusiastic] [fast] …!"}]},
                  open(os.path.join(story, "reel.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("готово:", story)
    return story


# ─── шаги ───
def step_voice(story, args):
    import voice
    for k, v in voice.run(story).items():
        print(f"голос {k}:", "; ".join(v) if v else "все слова на месте")


def step_plan(story, args):
    sh([sys.executable, os.path.join(story, "plan.py")], cwd=story)


def step_must(story, args):
    """Обязательные элементы по плану (studio/must.py): нет — клипы не рисуются. Флага обхода нет."""
    import must
    err = must.plan_check(story)
    import richness
    t = time.time()
    boxes = must.scene_boxes(story)
    err += must.scene_check(story, boxes)
    rich, m = richness.check(story, boxes)
    err += rich
    print(f"рамки кадров сцены: {time.time() - t:.0f} с; богатство {m} (медиана эталонов {richness.etalons()['median']})")
    for c, m in err:
        print(f"ОБЯЗАТЕЛЬНО {c}: {m}")
    if err:
        raise SystemExit("план без обязательных элементов: исправь plan.py (extra) или reel.json и запусти снова")
    print("обязательные элементы плана: на месте")


def step_frames(story, args):
    """Кадр с середины каждого плана без клипов (~10 с) — по нему решать, нужен ли черновик: если лист и must чистые,
    сразу чистовой (ТЗ §3а). Лист — story/.sheet_frames.jpg."""
    import render
    t = time.time()
    render.frames_sheet(story)
    print(f"лист кадров: {time.time() - t:.0f} с")


def step_render(story, args):
    import must
    import render
    t = time.time()
    todo, cached = render.render(story, args.ids or None, args.P, args.preview, args.force)
    print(f"клипы: нарисовано {len(todo)}, из кэша {len(cached)}, {time.time() - t:.0f} с")
    err = must.frame_check(story, args.preview)
    for c, m in err:
        print(f"ОБЯЗАТЕЛЬНО В КАДРЕ {c}: {m}")
    if err:
        raise SystemExit("в кадре нет того, что задал план: сборка не идёт")


def _build_key(story, preview):
    h = hashlib.sha256()
    d = os.path.join(story, "clips_preview" if preview else "clips")
    for f in sorted(os.listdir(d)):
        if f.endswith(".key"):
            h.update(open(os.path.join(d, f), "rb").read())
    for f in ("shots.json", "sound.json", "voice/words.json", "voice/voice.wav"):
        h.update(open(os.path.join(story, f), "rb").read())
    h.update(open(os.path.join(REPO, "scripts", "story_reel.py"), "rb").read())
    return h.hexdigest()


def step_build(story, args):
    out = os.path.join(story, "reel_preview.mp4" if args.preview else "reel.mp4")
    kp = os.path.join(story, ".build.key" + (".preview" if args.preview else ""))
    key = _build_key(story, args.preview)
    if os.path.exists(out) and os.path.exists(kp) and open(kp).read() == key and not args.force:
        print("сборка не нужна: ничего не менялось")
        return
    asm = os.path.join(HERE, "assemble.py")
    if not args.preview:
        sh([sys.executable, asm, story])
    else:
        tmp = os.path.join(story, ".preview")
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        for f in ("shots.json", "sound.json", "voice"):
            os.symlink(os.path.join(story, f), os.path.join(tmp, f))
        os.symlink(os.path.join(story, "clips_preview"), os.path.join(tmp, "clips"))
        sh([sys.executable, asm, tmp, "--preview"])
        shutil.move(os.path.join(tmp, "reel.mp4"), out)
        shutil.rmtree(tmp, ignore_errors=True)
    open(kp, "w").write(key)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", txt).group(1))
    pk = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", txt).group(1))
    return i, pk


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode())


def step_loud(story, args):
    out = os.path.join(story, "reel_preview.mp4" if args.preview else "reel.mp4")
    i, pk = loudness(out)
    print(f"громкость {i:.1f} LUFS, пик {pk:.1f} dBFS (норма {LUFS_LO:g}…{LUFS_HI:g}, пик < {PEAK_MAX:g})")
    if LUFS_LO <= i <= LUFS_HI and pk < PEAK_MAX:
        return i, pk
    gain = min(max(-16.3 - i, -12.0), 12.0)
    gain = min(gain, PEAK_MAX - 0.5 - pk) if gain > 0 else gain
    tmp = out + ".loud.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "copy", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.85:level=false",
        "-c:a", "aac", "-b:a", "256k", tmp])
    os.replace(tmp, out)
    i, pk = loudness(out)
    print(f"после поправки {gain:+.1f} дБ: {i:.1f} LUFS, пик {pk:.1f} dBFS")
    return i, pk


def step_qc(story, args):
    """story_qc по чистовому рилсу; с --preview — по черновику (reel_preview.mp4 и clips_preview, временная папка)."""
    target = story
    tmp = None
    if args.preview:
        tmp = os.path.join(story, ".qc_preview")
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        for src, dst in (("shots.json", "shots.json"), ("voice", "voice"), ("reel_preview.mp4", "reel.mp4"), ("clips_preview", "clips")):
            if os.path.exists(os.path.join(story, src)):
                os.symlink(os.path.join(story, src), os.path.join(tmp, dst))
        target = tmp
    r = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "story_qc.py"), target], capture_output=True, text=True)
    print(r.stdout.strip() + (" (по черновику)" if tmp else ""))
    open(os.path.join(story, ".qc.txt"), "w").write(r.stdout)
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    return r.returncode


SHEET_W, SHEET_COLS = 360, 6      # кадр с середины каждого плана, 360 px в ширину (было 135 px раз в секунду), 6 в ряд


def step_sheet(story, args):
    """Лист: кадр с середины каждого плана, SHEET_W px в ширину, подпись «id время сцена»; 18 планов ≈ 2160×1920."""
    from PIL import Image, ImageDraw
    src = os.path.join(story, "reel_preview.mp4" if args.preview else "reel.mp4")
    out = os.path.join(story, ".sheet_preview.jpg" if args.preview else ".sheet.jpg")
    shots = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))["shots"]
    h = SHEET_W * 16 // 9
    rows = (len(shots) + SHEET_COLS - 1) // SHEET_COLS
    sheet = Image.new("RGB", (SHEET_W * SHEET_COLS, h * rows), "#222")
    for k, s in enumerate(shots):
        t = (s["t0"] + s["t1"]) / 2
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", f"scale={SHEET_W}:{h}",
                                       "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        im = Image.frombytes("RGB", (SHEET_W, h), raw)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, SHEET_W, 24), fill="#000")
        d.text((6, 5), f"{s['id']} {t:.1f}s {s.get('scene', '')}"[:44], fill="#fff")
        sheet.paste(im, ((k % SHEET_COLS) * SHEET_W, (k // SHEET_COLS) * h))
    sheet.save(out, quality=80)
    print("лист:", out, f"({len(shots)} планов, {SHEET_W} px)")


def step_frame(story, args):
    """--frame sNN [t]: один кадр в PNG без клипов (studio/render.py --png), ~1 с. Рамки и замечания печатаются."""
    sid = args.frame[0]
    cmd = [sys.executable, os.path.join(HERE, "render.py"), story, sid, "--png"] + args.frame[1:2]
    subprocess.run(cmd, check=True)


def step_queue(story, args):
    num = os.path.basename(os.path.dirname(story)).split("_")[0]
    folder = os.path.basename(os.path.dirname(story))
    root = repo_of(story)
    qp = os.path.join(root, "docs", "story_queue.md")
    spec = json.load(open(os.path.join(story, "reel.json"), encoding="utf8"))
    i, pk = loudness(os.path.join(story, "reel.mp4"))
    dur = duration(os.path.join(story, "reel.mp4"))
    qc = open(os.path.join(story, ".qc.txt")).read() if os.path.exists(os.path.join(story, ".qc.txt")) else ""
    qcs = "story_qc чисто" if "чисто" in qc else "story_qc: есть замечания"
    cta = spec.get("cta", "")
    status = f"готов ({dur:.1f} с, {i:.1f} LUFS, пик {pk:.1f} dBFS){', ' + cta if cta else ''}, {qcs}, студия"
    lines = open(qp, encoding="utf8").read().split("\n")
    row = next((k for k, l_ in enumerate(lines) if l_.startswith(f"| {num} |")), None)
    if row is not None:
        cells = lines[row].split("|")
        cells[-2] = f" {status} "
        lines[row] = "|".join(cells)
    else:
        last = max(k for k, l_ in enumerate(lines) if re.match(r"\| \d+ \|", l_))
        theme = spec.get("title") or spec.get("_", "")
        lines.insert(last + 1, f"| {num} | {folder} | {spec.get('kind', 'Х')} |  |  | {theme} | — | {status} |")
    open(qp, "w", encoding="utf8").write("\n".join(lines))
    print("очередь:", status)


def step_commit(story, args):
    root = repo_of(story)
    rel = os.path.relpath(story, root)
    sh(["git", "-C", root, "add", "--", rel, "docs/story_queue.md"])
    msg = args.message or f"Reel {os.path.basename(os.path.dirname(story))} (studio, format 4)"
    msg += "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01WL83YHdupNJiw52fjyDVVG"
    r = subprocess.run(["git", "-C", root, "commit", "-m", msg, "--", rel, "docs/story_queue.md"])
    if r.returncode:
        print("коммит: нечего коммитить")
    branch = subprocess.run(["git", "-C", root, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True).stdout.strip()
    for _ in range(3):
        subprocess.run(["git", "-C", root, "pull", "--rebase", "--no-autostash", "origin", "main"])
        if subprocess.run(["git", "-C", root, "push", "origin", f"{branch}:main"]).returncode == 0:
            break
        time.sleep(4)
    print("коммит:", subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip())


STEPS = ["voice", "plan", "must", "frames", "render", "build", "loud", "qc", "sheet"]


def report(story, args):
    out = os.path.join(story, "reel_preview.mp4" if args.preview else "reel.mp4")
    if not os.path.exists(out):
        return
    i, pk = loudness(out)
    qc = open(os.path.join(story, ".qc.txt")).read().strip().split("\n") if os.path.exists(os.path.join(story, ".qc.txt")) else []
    head = subprocess.run(["git", "-C", repo_of(story), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    print("\n── отчёт (studio/REPORT.md) ──")
    print(f"Путь: {os.path.relpath(out, repo_of(story))}")
    print(f"Длина: {duration(out):.1f} с")
    print(f"LUFS: {i:.1f} (пик {pk:.1f} dBFS)")
    print(f"Коммит: {head}")
    errs = [q for q in qc if q and "чисто" not in q and not q.startswith("замечание")]
    warns = [q.split(": ", 2)[-1] for q in qc if q.startswith("замечание")]
    kinds = sorted({re.sub(r"[\d,.]+ ?%.*|«.*", "", w).strip() for w in warns})
    txt = "; ".join(errs) if errs else "story_qc чисто"
    if warns:
        txt += f"; замечаний {len(warns)} ({', '.join(kinds)})"
    print("Недостатки: " + txt + "; глазами по листу: …")


# ─── фон: --bg и --status (Bash обрывает команду через 120 с, чистовой рилс идёт 3–6 мин) ───
def _status_path(story):
    return os.path.join(story, ".make.status")


def set_status(story, **kw):
    p = _status_path(story)
    st = {}
    if os.path.exists(p):
        try:
            st = json.load(open(p))
        except ValueError:
            st = {}
    st.update(kw, updated=time.strftime("%H:%M:%S"))
    json.dump(st, open(p + ".tmp", "w"), ensure_ascii=False)
    os.replace(p + ".tmp", p)


def run_bg(story, argv):
    """Запустить тот же story_make без --bg отдельным процессом (не умирает с консолью), лог — story/.make.log."""
    log = os.path.join(story, ".make.log")
    args = [a for a in argv if a != "--bg"]
    pr = subprocess.Popen([sys.executable, os.path.abspath(__file__)] + args, stdout=open(log, "w"), stderr=subprocess.STDOUT,
                          stdin=subprocess.DEVNULL, start_new_session=True, env=dict(os.environ, PYTHONUNBUFFERED="1", STORY_MAKE_BG="1"))
    json.dump({"pid": pr.pid, "cmd": " ".join(args), "state": "running", "step": "start", "started": time.time(),
               "updated": time.strftime("%H:%M:%S")}, open(_status_path(story), "w"), ensure_ascii=False)
    print(f"запущено в фоне (pid {pr.pid}), лог {os.path.relpath(log, REPO)}")
    print(f"смотреть: python3 studio/story_make.py {os.path.relpath(story, REPO)} --status")


def show_status(story):
    p = _status_path(story)
    if not os.path.exists(p):
        print("фоновых запусков не было")
        return 1
    st = json.load(open(p))
    alive = False
    try:
        os.kill(st.get("pid", 0), 0)
        alive = True
    except (OSError, TypeError):
        pass
    state = st.get("state")
    if state == "running" and not alive:
        state = "оборвался (процесса нет)"
    el = time.time() - st.get("started", time.time())
    print(f"состояние: {state}, шаг: {st.get('step')}, прошло {el:.0f} с, команда: {st.get('cmd')}")
    log = os.path.join(story, ".make.log")
    if os.path.exists(log):
        txt = open(log, encoding="utf8", errors="replace").read().split("\n")
        done = [x for x in txt if re.match(r"s\w+: \d+ кадров за", x)]
        if st.get("clips"):
            print(f"клипы: {len(done)} из {st['clips']} нарисовано")
        qc = os.path.join(story, ".qc.txt")
        if os.path.exists(qc) and os.path.getmtime(qc) >= st.get("started", 0):
            q = [x for x in open(qc, encoding="utf8").read().split("\n") if x.strip()]
            errs = [x for x in q if not x.startswith("замечание") and "чисто" not in x]
            print(f"story_qc: {'чисто' if not errs else 'ошибок ' + str(len(errs))}; замечаний {sum(x.startswith('замечание') for x in q)}")
            for x in errs:
                print("  ОШИБКА", x)
        must_err = [x for x in txt if x.startswith("ОБЯЗАТЕЛЬНО")]
        for x in must_err:
            print(" ", x)
        print("── хвост лога ──")
        print("\n".join(x for x in txt[-12:] if x.strip()))
    return 0 if state in ("running", "done") else 1


def main():
    if "--status" in sys.argv[1:] and len(sys.argv) > 1:
        sys.exit(show_status(os.path.abspath(sys.argv[1])))
    if "--bg" in sys.argv[1:] and len(sys.argv) > 1 and sys.argv[1] != "init":
        run_bg(os.path.abspath(sys.argv[1]), sys.argv[1:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "init":
        ap = argparse.ArgumentParser()
        ap.add_argument("cmd")
        ap.add_argument("name")
        ap.add_argument("--voice-from")
        ap.add_argument("--from-reel")
        a = ap.parse_args()
        init(a.name, a.voice_from and os.path.abspath(a.voice_from), a.from_reel and os.path.abspath(a.from_reel))
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--only", choices=STEPS + ["queue", "commit"])
    ap.add_argument("--from", dest="start", choices=STEPS)
    ap.add_argument("--until", dest="stop", choices=STEPS, help="остановиться после этого шага (например, frames)")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--ship", action="store_true", help="после проверок: строка очереди, коммит своих путей, push")
    ap.add_argument("-P", type=int, default=3)
    ap.add_argument("-m", "--message")
    ap.add_argument("--bg", action="store_true", help="в фоне: лог story/.make.log, ход — --status")
    ap.add_argument("--status", action="store_true", help="состояние фонового запуска")
    ap.add_argument("--frame", nargs="+", metavar=("ID", "T"), help="один кадр плана в PNG без клипов: --frame s05 [12.3]")
    a = ap.parse_args()
    story = os.path.abspath(a.story)
    if a.frame:
        step_frame(story, a)
        return
    steps = [a.only] if a.only else STEPS[STEPS.index(a.start) if a.start else 0:(STEPS.index(a.stop) + 1 if a.stop else None)]
    if a.ship and not a.only:
        steps += ["queue", "commit"]
    t0 = time.time()
    rc = 0
    bg = os.environ.get("STORY_MAKE_BG") == "1"
    try:
        for s in steps:
            print(f"\n══ {s} ══  ({time.time() - t0:.0f} с)", flush=True)
            if bg:
                kw = {"step": s}
                if s == "render":
                    kw["clips"] = len(json.load(open(os.path.join(story, "shots.json")))["shots"])
                set_status(story, **kw)
            r = globals()["step_" + s](story, a)
            if s == "qc" and r:
                rc = r
    except BaseException as e:
        if bg:
            set_status(story, state="error", error=str(e)[:300])
        raise
    print(f"\nвсё за {time.time() - t0:.0f} с")
    report(story, a)
    if bg:
        set_status(story, state="done" if rc == 0 else "done, story_qc: ошибки", rc=rc)
    sys.exit(rc)


if __name__ == "__main__":
    main()
