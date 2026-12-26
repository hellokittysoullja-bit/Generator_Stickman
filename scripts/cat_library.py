"""Библиотека оригиналов: каждая картинка, которую сгенерировала модель (кадры эпизодов с забракованными вариантами,
рисунки рилсов, позы и лица куклы, эталоны героя), лежит в library/cat/originals/ байт в байт, как пришла из шлюза
или как была положена в репозиторий (25.10, слово владельца: «библиотека, которая всё пополняется: оригиналы всех
сгенерированных фото с котом, старых и новых, и всегда пополняется с новой генерацией»).

Пополнение само: llm_gateway.Gateway.image() зовёт capture() на каждую полученную картинку. Выключить — CAT_LIBRARY=0
(так делают тесты). Повтор той же картинки (тот же sha256) не дублируется: к записи добавляется новое место, где она
используется. В git копия того же файла места не занимает — одинаковое содержимое хранится одним объектом.

    python scripts/cat_library.py --scan      # собрать все оригиналы, уже лежащие в репозитории, и пересобрать галерею
    python scripts/cat_library.py --gallery   # только пересобрать README и превью
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import contextlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.environ.get("CAT_LIBRARY_DIR") or os.path.join(ROOT, "library", "cat")
THUMB_W = 360

# Что в репозитории — оригинал генерации (а не производная: маски, листы, увеличенные src, обложки).
SCAN = [
    ("videos/*/frames/*.png", "кадр эпизода", "Gemini 3.1 Flash Image (кадры длинных роликов)"),
    ("videos/*/reel/gen/*.png", "рисунок рилса", "GPT-Image-2 medium (scripts/reel_draw.py)"),
    ("videos/*/reel_friend/gen/*.png", "рисунок рилса", "GPT-Image-2 medium (scripts/reel_draw.py, версия друга)"),
    ("look/hero.png", "герой: эталон", "референс героя"),
    ("look/states/*.png", "герой: состояние", "эталон состояния героя"),
    ("look/style/*.png", "образец стиля", "образец стиля"),
    ("experiments/alive_cat/doll/assets/hero_*.png", "кукла: поза", "GPT-Image-2 (позы рига)"),
    ("experiments/alive_cat/doll/faces/*_src.png", "кукла: лицо", "исходник лица рига"),
    ("experiments/alive_cat/doll/beckon.png", "кукла: поза", "поза рига"),
    ("experiments/alive_cat/doll/point.png", "кукла: поза", "поза рига"),
    ("experiments/alive_cat/doll/assets/envelope.png", "предмет", "ассет пилота куклы"),
]
SKIP = re.compile(r"_mask\.png$")


def enabled():
    return os.environ.get("CAT_LIBRARY", "1") != "0"


def _paths():
    o = os.path.join(LIB, "originals"); t = os.path.join(LIB, "thumbs"); os.makedirs(o, exist_ok=True); os.makedirs(t, exist_ok=True)
    return o, t, os.path.join(LIB, "catalog.json")


_TLOCK = threading.RLock()
_DEPTH = threading.local()


@contextlib.contextmanager
def locked():
    """Один писатель каталога за раз — потоки одного процесса (параллельная генерация кадров) и разные процессы
    (две сессии, скрипт рядом с генерацией). Без этого «прочитал — дописал — сохранил» двух писателей терял записи:
    26.12 найдено 42 оригинала без записи в каталоге (генерации 09–10.12 и картинки владельца L05)."""
    with _TLOCK:
        d = getattr(_DEPTH, "n", 0)
        _DEPTH.n = d + 1
        f = None
        try:
            if d == 0:
                os.makedirs(LIB, exist_ok=True)
                f = open(os.path.join(LIB, ".lock"), "a")
                try:
                    import fcntl
                    fcntl.flock(f, fcntl.LOCK_EX)
                except ImportError:                    # Windows: только блокировка потоков
                    pass
            yield
        finally:
            _DEPTH.n = d
            if f:
                f.close()


def _read():
    _, _, c = _paths()
    return json.load(open(c, encoding="utf8")) if os.path.exists(c) else []


def _record(fn, path):
    data = open(path, "rb").read()
    rec = dict(file=fn, sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), size=_size(path),
               date=fn[:10] if re.match(r"\d{4}-\d{2}-\d{2}_", fn) else None,
               kind="от владельца" if "_owner_" in fn else "генерация" if "_gen_" in fn else "без записи",
               used_in=[], note="запись восстановлена по файлу: в каталоге её не было")
    return rec


def heal(cat):
    """Каталог следует за папкой originals/: файл без записи получает запись; запись без файла остаётся (неполная
    выкачка репозитория не должна стирать промпты) и видна в check(); двойные записи одной картинки сливаются,
    снятые владельцем картинки (removed.json) в каталог не попадают."""
    o, _, _ = _paths()
    files = {f for f in os.listdir(o) if not f.endswith(".tmp")}
    gone = removed()
    out, seen = [], {}
    for r in sorted(cat, key=lambda r: r.get("file") not in files):     # записи с файлом — первыми
        if r.get("sha256") in gone:
            continue
        if r["sha256"] in seen:                        # одна картинка двумя записями — места использования вместе
            keep = seen[r["sha256"]]
            for u in r.get("used_in", []):
                if u not in keep.setdefault("used_in", []):
                    keep["used_in"].append(u)
            continue
        seen[r["sha256"]] = r
        out.append(r)
    have = {r["file"] for r in out}
    for fn in sorted(files - have):
        rec = _record(fn, os.path.join(o, fn))
        if rec["sha256"] in gone or rec["sha256"] in seen:
            continue
        seen[rec["sha256"]] = rec
        out.append(rec)
    return out


def load():
    return heal(_read())


def save(cat):
    """Сохранить каталог. Записи, которых нет в переданном списке, но чей файл лежит в originals/, остаются:
    устаревший список (прочитан до чужого add) больше не стирает чужие записи. Убрать картинку — только remove()."""
    _, _, c = _paths()
    with locked():
        mine = {r["file"] for r in cat}
        merged = list(cat) + [r for r in _read() if r.get("file") not in mine]
        merged = heal(merged)
        merged.sort(key=lambda r: (r.get("date") or "", r["file"]))
        tmp = c + f".{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "w", encoding="utf8") as f:
            json.dump(merged, f, ensure_ascii=False, indent=1)
        os.replace(tmp, c)


def _ext(data):
    return ".jpg" if data[:3] == b"\xff\xd8\xff" else ".webp" if data[8:12] == b"WEBP" else ".png"


def _slug(s):
    s = re.sub(r"[^0-9A-Za-z_-]+", "_", s).strip("_")
    return s[:48] or "image"


def _size(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return list(im.size)
    except Exception:
        return None


def _thumb(src, dst):
    from PIL import Image
    with Image.open(src) as im:
        im = im.convert("RGB"); im.thumbnail((THUMB_W, THUMB_W * 2)); im.save(dst, "JPEG", quality=84)


def removed():
    """sha256 картинок, которые владелец велел убрать из библиотеки (заменены исправленными): library/cat/removed.json.
    Без этого --scan достаёт их обратно из истории git (владелец 27.10: «старые удалены и заменены»)."""
    p = os.path.join(LIB, "removed.json")
    return {r["sha256"] for r in json.load(open(p, encoding="utf8"))} if os.path.exists(p) else set()


def add(data, name, kind, **meta):
    """Положить картинку (байты) в библиотеку. Возвращает запись каталога; та же картинка второй раз не копируется."""
    o, t, _ = _paths()
    if not data:
        raise ValueError(f"{name}: пустой файл")
    sha = hashlib.sha256(data).hexdigest()
    if sha in removed():                               # снят владельцем: из истории git не возвращается
        return None
    with locked():
        return _add(o, t, data, sha, name, kind, meta)


def _add(o, t, data, sha, name, kind, meta):
    cat = load()
    rec = next((r for r in cat if r["sha256"] == sha), None)
    used = meta.pop("used_in", None)
    if rec is None:
        date = meta.pop("date", None) or datetime.date.today().isoformat()
        fn = f"{date}_{_slug(name)}_{sha[:8]}{_ext(data)}"
        p = os.path.join(o, fn)
        with open(p + ".tmp", "wb") as f:
            f.write(data)
        os.replace(p + ".tmp", p)
        _thumb(p, os.path.join(t, fn.rsplit(".", 1)[0] + ".jpg"))
        rec = dict(file=fn, sha256=sha, bytes=len(data), size=_size(p), date=date, kind=kind, used_in=[], **meta)
        cat.append(rec)
    else:
        for k, v in meta.items():
            if v and not rec.get(k): rec[k] = v
    if used and used not in rec["used_in"]:
        rec["used_in"].append(used)
    save(cat)
    return rec


def remove(file, why, was=""):
    """Убрать картинку из библиотеки навсегда: файл, превью, запись, копии в кэшах кадров videos/*/media_plan/image_cache,
    и sha256 — в removed.json, чтобы --scan и история git её не вернули. Возвращает sha256."""
    import glob
    o, t, _ = _paths()
    with locked():
        p = os.path.join(o, file)
        if not os.path.exists(p):
            raise FileNotFoundError(f"нет в библиотеке: {file}")
        sha = hashlib.sha256(open(p, "rb").read()).hexdigest()
        rp = os.path.join(LIB, "removed.json")
        rem = json.load(open(rp, encoding="utf8")) if os.path.exists(rp) else []
        if sha not in {r["sha256"] for r in rem}:
            rem.append({"sha256": sha, "was": was or file, "date": datetime.date.today().isoformat(), "why": why})
            with open(rp + ".tmp", "w", encoding="utf8") as f:
                json.dump(rem, f, ensure_ascii=False, indent=1)
            os.replace(rp + ".tmp", rp)
        size = os.path.getsize(p)
        os.remove(p)
        th = os.path.join(t, file.rsplit(".", 1)[0] + ".jpg")
        if os.path.exists(th):
            os.remove(th)
        for c in glob.glob(os.path.join(ROOT, "videos", "*", "media_plan", "image_cache", "*")):
            try:                                       # копия снятой картинки в кэше кадров не должна вернуться в ролик
                if os.path.getsize(c) == size and hashlib.sha256(open(c, "rb").read()).hexdigest() == sha:
                    os.remove(c)
            except OSError:
                pass
        save([r for r in _read() if r.get("file") != file])
    return sha


def replace(old_file, data, name, kind="исправлена владельцем", why="заменён исправленным вариантом владельца", used_in=None):
    """Картинка владельца вместо старой: старая — remove(), новая — add(). Возвращает запись новой."""
    with locked():
        rec = add(data, name, kind, used_in=used_in)
        if rec is None:
            raise ValueError(f"{name}: эта картинка уже снята владельцем (removed.json)")
        if old_file != rec["file"]:
            _repoint(old_file, rec["file"])
            remove(old_file, why, was=used_in or old_file)
        gallery()
        return rec


def _plans():
    import glob
    v = os.path.join(ROOT, "videos", "*")
    return sorted(glob.glob(os.path.join(v, "storyboard.json")) + glob.glob(os.path.join(v, "edit.json")))


def _repoint(old, new):
    """Ссылки раскадровок и монтажа всех роликов — со старой картинки на новую: иначе сборка искала бы удалённый файл."""
    for p in _plans():
        with open(p, encoding="utf8") as f:
            s = f.read()
        if old in s:
            with open(p + ".tmp", "w", encoding="utf8") as f:
                f.write(s.replace(old, new))
            os.replace(p + ".tmp", p)


def broken_links():
    """Ссылки раскадровок и монтажа на картинки, которых в библиотеке нет."""
    o, _, _ = _paths()
    files, bad = set(os.listdir(o)), []
    for p in _plans():
        with open(p, encoding="utf8") as f:
            names = set(re.findall(r'"(?:lib:)?(\d{4}-\d\d-\d\d_[^"/]+\.(?:png|jpg|webp))"', f.read()))
        bad += [f"битая ссылка: {os.path.relpath(p, ROOT)} → {n}" for n in sorted(names - files)]
    return bad


def check():
    """Список расхождений библиотеки (пусто — всё в порядке): каталог против файлов, превью, снятые картинки."""
    o, t, _ = _paths()
    cat, files, gone = _read(), {f for f in os.listdir(o) if not f.endswith(".tmp")}, removed()
    names = [r.get("file") for r in cat]
    bad = [f"файл без записи: {f}" for f in sorted(files - set(names))]
    bad += [f"запись без файла: {f}" for f in sorted(set(names) - files)]
    bad += [f"двойная запись: {f}" for f in sorted({f for f in names if names.count(f) > 1})]
    shas = [r.get("sha256") for r in cat]
    bad += [f"одна картинка двумя записями: {s[:8]}" for s in sorted({s for s in shas if shas.count(s) > 1})]
    by_sha = {}
    for f in sorted(files):
        by_sha.setdefault(hashlib.sha256(open(os.path.join(o, f), "rb").read()).hexdigest(), []).append(f)
    bad += [f"одна картинка двумя файлами: {', '.join(fs)}" for fs in by_sha.values() if len(fs) > 1]
    for f in sorted(files):
        if hashlib.sha256(open(os.path.join(o, f), "rb").read()).hexdigest() in gone:
            bad.append(f"снятая владельцем картинка вернулась: {f}")
        if not os.path.exists(os.path.join(t, f.rsplit(".", 1)[0] + ".jpg")):
            bad.append(f"нет превью: {f}")
    return bad + broken_links()


def _referenced(file):
    import glob
    for p in glob.glob(os.path.join(ROOT, "videos", "*", "storyboard.json")) + glob.glob(os.path.join(ROOT, "videos", "*", "*", "*.json")):
        try:
            if file in open(p, encoding="utf8").read():
                return True
        except OSError:
            pass
    return False


def repair():
    """Починить то, что находит check(): снятые — удалить, превью — сделать, каталог — сверить с файлами."""
    o, t, _ = _paths()
    with locked():
        gone = removed()
        first = {}
        for f in sorted(os.listdir(o)):                # одна картинка двумя файлами: второй файл лишний, если на него
            if f.endswith(".tmp"):                     # не ссылается раскадровка ролика
                continue
            sha = hashlib.sha256(open(os.path.join(o, f), "rb").read()).hexdigest()
            if sha in first and not _referenced(f):
                os.remove(os.path.join(o, f))
                th = os.path.join(t, f.rsplit(".", 1)[0] + ".jpg")
                if os.path.exists(th):
                    os.remove(th)
            first.setdefault(sha, f)
        for f in os.listdir(o):
            p = os.path.join(o, f)
            if f.endswith(".tmp"):
                continue
            if hashlib.sha256(open(p, "rb").read()).hexdigest() in gone:
                os.remove(p)
                th = os.path.join(t, f.rsplit(".", 1)[0] + ".jpg")
                if os.path.exists(th):
                    os.remove(th)
                continue
            th = os.path.join(t, f.rsplit(".", 1)[0] + ".jpg")
            if not os.path.exists(th):
                _thumb(p, th)
        save(_read())
    return check()


def capture(images, model, prompt, size=None, quality=None, price=None):
    """Вызов из шлюза: каждая новая картинка генерации — в библиотеку. Ошибка библиотеки генерацию не ломает."""
    if not enabled():
        return
    who = " ".join(os.path.relpath(a, ROOT) if os.path.exists(a) else a for a in sys.argv[:3])
    for k, data in enumerate(images):
        try:
            add(data, f"gen_{_slug(model)}", "генерация", model=model, prompt=prompt, gen_size=size, quality=quality,
                price=price if k == 0 else 0, source=who)
        except Exception as e:                       # библиотека — не повод потерять оплаченную картинку
            print(f"  библиотека: не сохранено ({e})", file=sys.stderr)
    gallery()


def restore_frames(video_dir):
    """Кадры ролика — из библиотеки, бесплатно. frames/ и image_cache/ вне git: в новой сессии их нет, и генератор
    заказал бы оплаченные картинки заново (26.12: 87 кадров L01–L04). Источник кадра — запись отчёта: картинка
    библиотеки (chosen «lib_<файл>»), sha256 оригинала (chosen_sha) или задание, по которому он нарисован.
    Возвращает (восстановлено, не нашлось) — номера кадров с 1. Готовые файлы не трогает."""
    import shutil
    rp = os.path.join(video_dir, "media_plan", "frames_report.json")
    if not os.path.exists(rp):
        return [], []
    with open(rp, encoding="utf8") as f:
        recs = [r for r in json.load(f).get("frames", []) if r.get("chosen") and r.get("status") not in ("rejected", "failed")]
    frames, cache = os.path.join(video_dir, "frames"), os.path.join(video_dir, "media_plan", "image_cache")
    o, _, _ = _paths()
    lost = [r for r in recs if not os.path.exists(os.path.join(frames, f"{r['index'] + 1:03d}.png"))]
    if not lost:
        return [], []
    cat = load()
    by_sha, by_prompt, by_chosen = {r["sha256"]: r["file"] for r in cat}, {}, {}
    for r in sorted(cat, key=lambda r: r.get("date") or ""):       # одно задание рисовали дважды — берётся последняя
        if r.get("prompt"):
            by_prompt[r["prompt"]] = r["file"]
    for r in recs:                                                  # у повтора (same) своего задания нет — chosen общий
        fn = by_sha.get(r.get("chosen_sha")) or by_prompt.get(r.get("prompt"))
        if fn:
            by_chosen[r["chosen"]] = fn
    os.makedirs(frames, exist_ok=True)
    os.makedirs(cache, exist_ok=True)
    done, missing = [], []
    for r in lost:
        name, n = r["chosen"], r["index"] + 1
        src = os.path.join(cache, name)
        if not os.path.exists(src):
            fn = name[4:] if name.startswith("lib_") else by_chosen.get(name)
            if not fn or not os.path.exists(os.path.join(o, fn)):
                missing.append(n)
                continue
            shutil.copyfile(os.path.join(o, fn), src)
        if r.get("labels"):                                         # подписи кладёт генератор — из кэша, без оплаты
            missing.append(n)
            continue
        shutil.copyfile(src, os.path.join(frames, f"{n:03d}.png"))
        done.append(n)
    return done, missing


def _git_date(path):
    out = subprocess.run(["git", "-C", ROOT, "log", "--diff-filter=A", "--format=%as", "--", path],
                         capture_output=True, text=True).stdout.split()
    return out[-1] if out else None


def _prompt_for(path):
    side = path[:-4] + ".json"
    if os.path.exists(side):
        try:
            j = json.load(open(side, encoding="utf8"))
            return j.get("prompt"), j.get("model"), j.get("price")
        except ValueError:
            pass
    m = re.match(r".*/videos/([^/]+)/frames/(\d+)\.png$", path)
    if m:
        rep = os.path.join(ROOT, "videos", m.group(1), "media_plan", "frames_report.json")
        if os.path.exists(rep):
            r = json.load(open(rep, encoding="utf8"))
            fr = next((f for f in r.get("frames", []) if f.get("index") == int(m.group(2)) - 1), None)
            if fr:
                return fr.get("prompt"), r.get("model"), None
    return None, None, None


def frame_original(path):
    """Кадр эпизода — производная (генератор кладёт подписи и выравнивает бумагу): его оригинал — картинка шлюза из
    image_cache, записанная в отчёте как chosen. sha256 оригинала или None."""
    import hashlib
    m = re.match(r".*/videos/([^/]+)/frames/(\d+)\.png$", path)
    if not m:
        return None
    mp = os.path.join(ROOT, "videos", m.group(1), "media_plan")
    try:
        r = json.load(open(os.path.join(mp, "frames_report.json"), encoding="utf8"))
    except (OSError, ValueError):
        return None
    fr = next((f for f in r.get("frames", []) if f.get("index") == int(m.group(2)) - 1), None)
    src = os.path.join(mp, "image_cache", fr["chosen"]) if fr and fr.get("chosen") else None
    return hashlib.sha256(open(src, "rb").read()).hexdigest() if src and os.path.exists(src) else None


def scan(extra=()):
    """Все оригиналы, уже лежащие в репозитории (и прежние версии из истории git), — в библиотеку."""
    import glob
    n0 = len(load())
    for pat, kind, origin in SCAN:
        for p in sorted(glob.glob(os.path.join(ROOT, pat))):
            if SKIP.search(p):
                continue
            orig = frame_original(p)
            if orig and any(r["sha256"] == orig for r in load()):   # оригинал кадра уже в библиотеке — дубль не нужен
                continue
            rel = os.path.relpath(p, ROOT)
            prompt, model, price = _prompt_for(p)
            add(open(p, "rb").read(), rel.replace("/", "_").rsplit(".", 1)[0], kind, used_in=rel, origin=origin,
                prompt=prompt, model=model, price=price, date=_git_date(rel))
            for sha, date in _history(rel):           # прежние версии того же файла (перерисованные кадры)
                data = subprocess.run(["git", "-C", ROOT, "cat-file", "-p", sha], capture_output=True).stdout
                add(data, rel.replace("/", "_").rsplit(".", 1)[0] + "_old", kind, used_in=f"{rel} (прежняя версия)",
                    origin=origin, date=date)
    import fnmatch                                     # удалённые из репозитория оригиналы (снятые как брак) — из истории
    hist = subprocess.run(["git", "-C", ROOT, "log", "--all", "--format=", "--name-only", "--", "*.png", "*.jpg"],
                          capture_output=True, text=True).stdout.split()
    for rel in sorted(set(hist)):
        if os.path.exists(os.path.join(ROOT, rel)) or SKIP.search(rel):
            continue
        hit = next(((k, o) for pat, k, o in SCAN if fnmatch.fnmatch(rel, pat)), None)
        if not hit:
            continue
        for sha, date in _history(rel):
            data = subprocess.run(["git", "-C", ROOT, "cat-file", "-p", sha], capture_output=True).stdout
            if data:
                add(data, rel.replace("/", "_").rsplit(".", 1)[0], hit[0], used_in=f"{rel} (удалён из репозитория)",
                    origin=hit[1], date=date)
    for p, kind, origin in extra:
        if os.path.exists(p):
            add(open(p, "rb").read(), os.path.basename(p).rsplit(".", 1)[0], kind, used_in=p, origin=origin)
    gallery()
    return len(load()) - n0


def _history(rel):
    log = subprocess.run(["git", "-C", ROOT, "log", "--all", "--format=%H %as", "--", rel], capture_output=True, text=True).stdout
    seen, out = set(), []
    cur = subprocess.run(["git", "-C", ROOT, "rev-parse", "--verify", "-q", f"HEAD:{rel}"], capture_output=True,
                         text=True).stdout.strip()
    for line in log.splitlines():
        c, d = line.split()
        b = subprocess.run(["git", "-C", ROOT, "rev-parse", "--verify", "-q", f"{c}:{rel}"], capture_output=True,
                           text=True).stdout.strip()
        if b and b != cur and b not in seen:
            seen.add(b); out.append((b, d))
    return out


def gallery():
    """README.md библиотеки: превью по видам, ссылка на оригинал, где используется, промпт."""
    cat = load()
    groups = {}
    for r in cat:
        groups.setdefault(r["kind"], []).append(r)
    total = sum(r["bytes"] for r in cat)
    lines = ["# Библиотека оригиналов: кот и всё, что сгенерировано", "",
             f"Картинок: **{len(cat)}**, {total / 1e6:.0f} МБ. Оригиналы — `originals/` байт в байт, как пришли из модели "
             "(PNG без пересжатия); `thumbs/` — превью для этой страницы; `catalog.json` — промпт, модель, цена, где "
             "используется.", "",
             "Пополняется сама: каждая генерация через шлюз (`llm_gateway.Gateway.image`) кладёт картинку сюда, "
             "включая забракованные варианты. Собрать уже лежащее в репозитории: `python scripts/cat_library.py --scan`.", ""]
    for kind in sorted(groups):
        rs = sorted(groups[kind], key=lambda r: (r.get("date") or "", r["file"]))
        lines += [f"## {kind} ({len(rs)})", "", "| превью | оригинал | где | промпт |", "|---|---|---|---|"]
        for r in rs:
            th = "thumbs/" + r["file"].rsplit(".", 1)[0] + ".jpg"
            sz = "×".join(map(str, r["size"])) if r.get("size") else ""
            used = "<br>".join(f"`{u}`" for u in r.get("used_in", [])[:3]) or (r.get("source") or "")
            pr = (r.get("prompt") or "").replace("|", "/").replace("\n", " ")
            pr = (pr[:220] + "…") if len(pr) > 220 else pr
            lines.append(f"| ![]({th}) | [{r['file']}](originals/{r['file']})<br>{sz}, {r.get('date') or ''} | {used} | {pr} |")
        lines.append("")
    with open(os.path.join(LIB, "README.md"), "w", encoding="utf8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", action="store_true"); ap.add_argument("--gallery", action="store_true")
    ap.add_argument("--check", action="store_true", help="расхождения каталога и файлов; код 1, если есть")
    ap.add_argument("--repair", action="store_true", help="починить расхождения и пересобрать галерею")
    ap.add_argument("--extra", nargs="*", default=[], help="ещё файлы: путь — вне репозитория (эталоны сайта)")
    a = ap.parse_args()
    if a.check:
        bad = check()
        print("\n".join(bad) or "библиотека в порядке")
        sys.exit(1 if bad else 0)
    if a.repair:
        bad = repair()
        print("\n".join(bad) or "библиотека в порядке")
    if a.scan:
        print("добавлено", scan([(p, "эталон сайта", "сайт «Напарник»") for p in a.extra]))
    if a.gallery or not a.scan:
        gallery()
    print(len(load()), "картинок в", os.path.relpath(LIB, ROOT))
