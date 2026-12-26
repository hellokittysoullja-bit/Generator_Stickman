#!/usr/bin/env python3
"""Сборка final.mp4 из кадров генератора и озвучки.

Картинка (решения владельца и критиков 04.10, подробности — frame_clip.py,
shots.py, camera.py):
  * фон — кремовая бумага, 16:9 дополняется той же бумагой (рисунок на
    бумаге) или обрезается по центру рисунка (нарисовано место целиком);
    лёгкая фактура бумаги едет вместе с рисунком;
  * рисунок увеличивается нейросетью (upscale.py) — крупные планы резкие;
  * один рисунок держится 6-10 с, а план меняется каждые 2-4 с: подписи
    схемы появляются, когда голос их называет; быстрый наезд на предмет на
    его слове (не чаще раза в 15 с по ролику); длинный план — склейкой на
    средний план главного предмета; внутри плана движение не больше 4%;
  * главная мысль пишется карандашом (writeon.py) со звуком (pencil_sound.py),
    не чаще раза в 10 с; подписи — обычный жирный шрифт;
  * конец ролика — плавно в крем, не в чёрное.
Резы между кадрами — жёсткие, по кадровой сетке, ошибка округления
переносится на следующий клип; клип проверяется ffprobe. Отчёт по планам —
media_plan/shots_report.json.

Тайминг и звук — код старого генератора, логика без изменений
(speech_timing, audio_master, subtitles):
  * PHRASE LOCK: рез ровно на начале следующей фразы по alignment озвучки;
    не сошлось — оценка по реальной длине речи блоков и громко в логе;
  * голос: срез низов, EQ, де-эссер, компрессор; музыка (первый файл в
    assets/music, если есть) с уровнем по ЗАМЕРУ и приглушением под голос
    теми же параметрами; карандаш — на PENCIL_GAP_LU ниже голоса по замеру;
    двухпроходный loudnorm -14 LUFS + лимитер;
    проверка звука входа и готового файла;
  * субтитры (2 строки, ~42 символа) и главы YouTube.

Кадр, который генератор пометил rejected/failed или которого нет, на экран
не идёт — его время получает предыдущий кадр («ни карточек, ни повторов»).
Пишет media_plan/phrase_timeline.json в формате старого рендера — по нему
verify_timing.py меряет резы в пикселях готового файла.

Коды: 0 — чисто, 2 — собран с замечаниями, 1 — не собран.
Usage: python scripts/assemble_frames.py <video_dir>"""
import glob
import hashlib
import json
import math
import os
import subprocess
import sys
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import easing  # noqa: E402
import env  # noqa: E402
import paper  # noqa: E402

EXIT_OK, EXIT_FAILED, EXIT_WARN = 0, 1, 2
FPS, W, H = 24, 1920, 1080
CRF = "18"
CLIP_TOLERANCE = 0.5 / FPS


def run(cmd, timeout=900):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:4])}...: {r.stderr[-800:]}")
    return r


def probe_duration(path):
    try:
        return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", path], 60).stdout.strip())
    except Exception:  # noqa: BLE001
        return None


def quantize(durs):
    out, carry = [], 0.0
    for d in durs:
        target = d + carry
        q = max(1, round(target * FPS)) / FPS
        carry = target - q
        out.append(q)
    return out


MAX_AVG_VIEW_SEC = 3.6   # средний план на экране не дольше (брендбук 1,2-3,5 с)
KEY_GAP_SEC = 10.0     # главная мысль карандашом — не чаще раза в 10 с (решение владельца: 1 на 10-30 с)
WRITE_WORDS_MAX = 3    # брендбук: 1-3 рукописных ключевых слова за WRITE_WINDOW_SEC — мысль и акцент вместе
WRITE_WINDOW_SEC = 30.0


def frame_source(video_dir, i, rec):
    """Исходник кадра для сборки: чистая картинка генератора + подписи отдельно
    (появятся по словам), иначе готовый кадр с уже впечёнными подписями."""
    placed = rec.get("labels_placed") or []
    chosen = rec.get("chosen")
    raw = os.path.join(video_dir, "media_plan", "image_cache", chosen) if chosen else None
    if raw and os.path.exists(raw) and not any(r.get("fallback") for r in placed):
        return raw, placed
    return os.path.join(video_dir, "frames", f"{i + 1:03d}.png"), []


def prepare_stages(video_dir, edits, report):
    """Вырезки и карточки сцен на бумаге (edit.json "stage") — один раз, с кэшем в media_plan/stage_cache; путь
    готового PNG — в поле _png элемента (его читает отрисовка клипа)."""
    import long_stage
    cache = os.path.join(video_dir, "media_plan", "stage_cache")

    import long_board
    code = hashlib.sha256(b"".join(open(m.__file__, "rb").read() for m in (long_stage, long_board, easing))
                          ).hexdigest()[:12]                                  # правка вида сцены -> новый клип

    def phrase_src(n):
        return frame_source(video_dir, n - 1, report.get(n - 1) or {})[0]
    for v in edits.values():
        for sh in v.get("shots") or []:
            sp = sh.get("stage")
            if not sp or sp.get("type") == "draw":         # рисунок-объяснялка тушью (long_draw): вырезок нет, рисует код
                continue
            sp["_code"] = code
            items = sp["items"] if sp["type"] == "items" else sp["cards"]
            for it in items:
                path = long_stage.resolve_src(it["src"], video_dir, phrase_src)
                if sp["type"] == "board":                  # доска: фото-карточка рисуется из всей картинки
                    it["_png"] = path
                    continue
                rgba = long_stage.card(path, cache) if sp["type"] == "cards" else \
                    long_stage.cutout(path, it.get("box"), it.get("poly"), cache, point=it.get("point"),
                                      solid=bool(it.get("solid")))
                key = hashlib.sha256(rgba.tobytes() + str(rgba.shape).encode()).hexdigest()[:16]   # весь PNG: у
                # вырезок верх — прозрачные строки, по началу байтов две разные вырезки совпали бы
                out = os.path.join(cache, f"use_{key}.png")
                if not os.path.exists(out):
                    from PIL import Image
                    os.makedirs(cache, exist_ok=True)
                    Image.fromarray(rgba).save(out)
                it["_png"] = out
    long_stage.sam_close()                                 # 4 ГБ SAM не держим во время рендера


def load_plan_frames(video_dir):
    try:
        return {f["index"]: f for f in json.load(open(os.path.join(video_dir, "media_plan", "frame_plan.json"),
                                                      encoding="utf-8"))["frames"]}
    except (OSError, ValueError, KeyError):
        return {}


# ---- работа воркеров (процессы: письмо карандашом — чистый Python)
_TEX = {}


def _tex(path):
    if path not in _TEX:
        from PIL import Image
        _TEX[path] = Image.open(path).convert("L")
    return _TEX[path]


def writing_budget(written, T0, key, accent, reserved=0):
    """Брендбук: 1-3 рукописных ключевых слова за WRITE_WINDOW_SEC — главная мысль и
    акцент вместе, мысль важнее. written — [(глобальное время, число слов)] уже
    написанного; reserved — слова главных мыслей следующих кадров в пределах окна:
    акцент их не вытесняет (живой прогон 05.10: «пять минут» в начале съели место
    «только открыть»). Возвращает (key, accent, замечания)."""
    recent = sum(n for t, n in written if t > T0 - WRITE_WINDOW_SEC)
    notes = []
    if key and recent + len(key.split()) > WRITE_WORDS_MAX:
        notes.append(f"главная мысль «{key}» пропущена: за {WRITE_WINDOW_SEC:.0f} с на экране уже {recent} "
                     "рукописных слов")
        key = None
    if accent and recent + (len(key.split()) if key else 0) + reserved + len(accent.split()) > WRITE_WORDS_MAX:
        notes.append(f"акцент «{accent}» пропущен: лимит рукописных слов")
        accent = None
    return key, accent, notes


def labels_for(job, last_key, written, reserved, manual):
    """Главная мысль и акцент кадра. manual — надписи расставил оркестратор по смыслу (есть storyboard.json): владелец
    04.11 — «их должно быть больше… не в какое-то количество времени, а просто когда нужно, всегда»; таймер не режет
    ни одной (место на экране и время письма проверяет frame_clip.plan_clip). Без раскадровки (мысли пишет модель
    планировщика) — прежний бюджет брендбука: мысль не чаще KEY_GAP_SEC и 1–3 слова за WRITE_WINDOW_SEC."""
    if manual:
        return job["key"], job.get("accent"), []
    key = job["key"] if job["key"] and job["T0"] - last_key >= KEY_GAP_SEC else None
    notes = [f"главная мысль «{job['key']}» пропущена: прошлая {job['T0'] - last_key:.1f} с назад"] \
        if job["key"] and not key else []
    key, accent, why = writing_budget(written, job["T0"], key, job.get("accent"), reserved)
    return key, accent, notes + why


def _prepare(job):
    import frame_clip
    return frame_clip.prepare(job["src"], job["recs"], job["objects"], job["work"], seed=job["seed"],
                              tex=_tex(job["tex"]))


def _prepare_pics(job):
    """Картинки планов "pic" этого клипа (edit.json, 04.12): {spec: кадр frame_clip.prepare}; нет — {}."""
    import frame_clip
    return {spec: frame_clip.prepare(path, [], [], job["work"], seed=job["seed"], tex=_tex(job["tex"]))
            for spec, path in (job.get("pics") or {}).items()}


def _warm(job):
    _prepare(job)
    _prepare_pics(job)
    return True


def load_scene(path, fr, words):
    """Сцена движения внутри рисунка (videos/NN/anim/<имя>.py, класс Scene) — хук длинного ролика (27.10)."""
    import importlib.util
    import frame_clip
    spec = importlib.util.spec_from_file_location("scene_" + os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Scene(fr, words, frame_clip.UPSCALE)


STALL_SEC = 600     # пул завис, если ни один клип не дорисовался И процессы пула (с детьми) не тратят процессор
                    # столько секунд (05.11, пробник L02: задача клипа потерялась, сборка ждала 40 мин). Только по
                    # времени без готового клипа нельзя: длинный клип с котом-ведущим честно рисуется дольше 20 мин,
                    # и первая версия защиты убивала его дважды — сборка L02 встала на клипах 5 и 38
POOL_TRIES = 2
POLL_SEC = 30


def _tree_cpu(pids):
    """Процессорное время (тики) процессов pids и всех их потомков по /proc; None — не Linux."""
    try:
        stat = {}
        for d in os.listdir("/proc"):
            if d.isdigit():
                try:
                    with open(f"/proc/{d}/stat") as fh:
                        f = fh.read().rsplit(")", 1)[1].split()
                    stat[int(d)] = (int(f[1]), int(f[11]) + int(f[12]))   # ppid, utime + stime
                except (OSError, IndexError, ValueError):
                    continue
    except OSError:
        return None
    kids = {}
    for pid, (pp, _) in stat.items():
        kids.setdefault(pp, []).append(pid)
    todo, seen, total = list(pids), set(), 0
    while todo:
        pid = todo.pop()
        if pid in seen or pid not in stat:
            continue
        seen.add(pid)
        total += stat[pid][1]
        todo += kids.get(pid, [])
    return total


def render_all(jobs, workers, render=None, stall=STALL_SEC, tries=POOL_TRIES, poll=None):
    """Клипы параллельно, без вечного ожидания: пул завис, если за stall секунд не дорисовался ни один клип и его
    процессы не тратили процессор (медленный клип работает — его не трогаем), или пул сломался; тогда процессы пула
    убиваются, а недоделанные клипы идут в новый пул (до tries раз). {номер: результат}."""
    import time
    render = render or _render
    poll = poll or min(POLL_SEC, max(0.5, stall/4))
    out, todo = {}, list(range(len(jobs)))
    for attempt in range(tries):
        if not todo:
            break
        ex = ProcessPoolExecutor(workers)
        fut = {ex.submit(render, jobs[k]): k for k in todo}
        pending, stuck = set(fut), False
        last, cpu = time.time(), None
        try:
            while pending:
                done, pending = wait(pending, timeout=poll, return_when=FIRST_COMPLETED)
                for f in done:
                    try:
                        out[fut[f]] = f.result()
                    except BrokenProcessPool:
                        stuck = True
                if stuck:
                    break
                now = time.time()
                c = _tree_cpu(list(getattr(ex, "_processes", {}) or {}))
                if done or (c is not None and cpu is not None and c > cpu):
                    last = now
                cpu = c
                if now - last > stall:
                    stuck = True
                    break
        finally:
            if stuck:
                for pr in list(getattr(ex, "_processes", {}).values()):
                    pr.kill()
            ex.shutdown(wait=not stuck, cancel_futures=True)
        todo = [k for k in todo if k not in out]
        if todo and attempt + 1 < tries:
            print(f"ВНИМАНИЕ: пул клипов завис или сломался — заново {len(todo)} клип(ов)")
    return out


def _render(job):
    import frame_clip
    fr = _prepare(job)
    tmp = job["out"]
    scene = load_scene(job["anim"], fr, job["words"]) if job.get("anim") else None
    import contextlib
    import anim as anim_mod                              # «мягче влёт» длинного (edit.json hook_soft, владелец 03.12)
    soft = anim_mod.hook_soft(job["hook_soft"]) if job.get("hook_soft") is not None else contextlib.nullcontext()
    import writeon                                       # 04.12: рукописный чуть быстрее (edit.json look.hand_speed)
    writeon.SPEED_BOOST = float((job.get("look") or {}).get("hand_speed", 1.0))
    with soft:
        cues = frame_clip.render(fr, job["plan"], job["dur"], tmp, fps=FPS, end_fade=job["end_fade"], crf=CRF,
                                 anim=scene, fx=job.get("fx"), look=job.get("look"), pics=_prepare_pics(job) or None)
    d = probe_duration(tmp)
    if d is None or abs(d - round(job["dur"]*FPS)/FPS) > CLIP_TOLERANCE + 1e-6:
        os.remove(tmp)
        return None, []
    with open(tmp + ".cues.json", "w") as fh:
        json.dump(cues, fh)
    return tmp, cues


def load_report(video_dir):
    try:
        return {r["index"]: r for r in json.load(
            open(os.path.join(video_dir, "media_plan", "frames_report.json"), encoding="utf-8"))["frames"]}
    except (OSError, ValueError, KeyError):
        return {}


def kept_frames(video_dir, blocks):
    """Кадр идёт на экран, только если он нарисован под ЭТУ фразу: ключ фразы
    в отчёте совпал с текстом блока. Вставили фразу в сценарий — кадры не
    съезжают под чужие фразы, а честно отсутствуют до перерисовки."""
    from frame_planner import unit_key
    report = load_report(video_dir)
    kept, absorbed = [], []
    for i, b in enumerate(blocks):
        path = os.path.join(video_dir, "frames", f"{i + 1:03d}.png")
        rec = report.get(i) or {}
        if not (os.path.exists(path) and os.path.getsize(path) > 0):
            absorbed.append({"index": i, "reason": "no_frame"})
        elif rec.get("key") != unit_key(b["text"]):
            absorbed.append({"index": i, "reason": "frame_for_another_line"})
        elif rec.get("status") in ("rejected", "failed"):
            absorbed.append({"index": i, "reason": rec["status"]})
        else:
            kept.append(i)
    return kept, absorbed


def find_audio(video_dir):
    for name in ("audio_fixed.flac", "audio.mp3", "audio.wav", "audio.flac", "audio.m4a"):
        p = os.path.join(video_dir, name)
        if os.path.exists(p):
            return p
    return None


PREVIEW_EDGE_IN, PREVIEW_EDGE_OUT = 0.01, 0.04   # края пробника: без щелчка на обрыве и без начала чужого слова


def preview_clips(video_dir, work, premix, af, total, picks):
    """Пробные клипы (ASSEMBLE_ONLY): видео клипа + кусок мастер-дорожки ролика на его экранном времени. Мастер считается
    по всей дорожке, как у final.mp4, поэтому громкость и звуки в пробнике те же, что будут в ролике. Края — короткое
    затухание: в ролике звук там непрерывен, а отдельный кусок иначе щёлкает и ловит первый слог следующей фразы
    (картинка меняется на кадре после начала голоса, до 42 мс)."""
    master = os.path.join(work, "master_preview.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", premix, "-af", af, "-ar", "48000", "-t", f"{total:.3f}", master])
    for i, clip, at, dur in picks:
        outp = os.path.join(video_dir, "media_plan", f"preview_{i + 1:03d}.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-i", clip, "-ss", f"{at:.4f}", "-t", f"{dur:.4f}", "-i", master,
             "-af", f"afade=t=in:d={PREVIEW_EDGE_IN},afade=t=out:st={max(0.0, dur - PREVIEW_EDGE_OUT):.4f}:"
                    f"d={PREVIEW_EDGE_OUT}",
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", outp])
        print(f"Пробный клип: {outp}")
    return EXIT_OK


def music_file(video_dir=None):
    """Своя дорожка ролика (videos/NN/music/) главнее общей assets/music: у каждого ролика может быть своя музыка."""
    for d in ([os.path.join(video_dir, "music")] if video_dir else []) + [os.path.join(env.ROOT, "assets", "music")]:
        files = sorted(f for f in glob.glob(os.path.join(d, "*"))
                       if f.lower().endswith((".mp3", ".flac", ".wav", ".ogg", ".m4a")))
        if files:
            return files[0]
    return None


def main(video_dir):
    env.load_env()
    paper.from_video(video_dir)                          # до импорта модулей, которые берут цвет бумаги
    import cat_library                                  # frames/ вне git: в новой сессии кадры берутся из библиотеки
    back, _lost = cat_library.restore_frames(video_dir)
    if back:
        print(f"Кадры восстановлены из библиотеки: {len(back)}")
    import audio_master as am
    import script_parser
    import shots
    import subtitles
    from speech_timing import SpeechTiming

    video_dir = os.path.abspath(video_dir)
    import long_rules
    if long_rules.is_long(video_dir):                # хук и надписи как у рилсов (04.11): без них длинный не собирается
        holes = long_rules.hook_build(video_dir)
        for h in holes:
            print("✗", h)
        if holes:
            print("Хук длинного ролика ниже нынешних рилсов — сборка остановлена (python scripts/long_rules.py).")
            return EXIT_FAILED
    speech = SpeechTiming(video_dir)
    blocks = script_parser.parse_blocks(os.path.join(video_dir, "script.txt"))
    audio = find_audio(video_dir)
    if not audio:
        print("Нет озвучки (audio.mp3) в папке ролика")
        return EXIT_FAILED
    am.audio_qc(audio)
    total = am.get_media_duration(audio)

    kept, absorbed = kept_frames(video_dir, blocks)
    if not kept:
        print("Ни одного проверенного кадра — сборка остановлена (ролик из брака не собирается).")
        return EXIT_FAILED
    for a in absorbed:
        print(f"  [{a['index'] + 1}] кадра нет ({a['reason']}) — время отдано соседнему кадру")

    real_weights = speech.weights(blocks)
    onsets = speech.onsets(blocks)
    if onsets:
        starts, timing = [0.0] + list(onsets[1:]), "phrase_lock"
    else:
        f = speech.failure or {"reason": "alignment не найден"}
        print(f"  ВНИМАНИЕ: PHRASE LOCK ВЫКЛЮЧЕН — {f['reason']}. Кадры по ОЦЕНКЕ длины речи.")
        words = [max(1, b["words"]) + 2 * b.get("pause_after", 0.0) for b in blocks]
        starts, acc = [], 0.0
        for w in words:
            starts.append(acc)
            acc += total * w / sum(words)
        timing = "estimate"
    base = [(starts[i + 1] if i + 1 < len(starts) else total) - starts[i] for i in range(len(starts))]

    kept_starts = [0.0] + [starts[i] for i in kept[1:]]
    durs = quantize([e - s for s, e in zip(kept_starts, kept_starts[1:] + [total])])
    print(f"Тайминг: {timing}; кадров на экране {len(kept)} из {len(blocks)}, средний {sum(durs) / len(durs):.1f} с")

    mp = os.path.join(video_dir, "media_plan")
    os.makedirs(mp, exist_ok=True)
    with open(os.path.join(mp, "phrase_timeline.json"), "w", encoding="utf-8") as fh:
        json.dump({"locked": timing == "phrase_lock", "fps": FPS, "audio_total_sec": total,
                   "blocks": [{"index": i, "section": blocks[i]["section"], "text": blocks[i]["text"][:120],
                               "speech_onset_sec": kept_starts[k] if timing == "phrase_lock" else None,
                               "duration_sec": durs[k]} for k, i in enumerate(kept)]},
                  fh, ensure_ascii=False, indent=2)
    subtitles.write_subtitles(video_dir, blocks, starts, base, real_weights=real_weights)
    subtitles.write_chapters(video_dir, blocks, starts)

    work = os.path.join(video_dir, "temp_render")
    os.makedirs(work, exist_ok=True)
    import canvas
    import frame_clip
    tex_path = os.path.join(work, f"paper_texture_{canvas.TEX_W}.png")
    if not os.path.exists(tex_path):
        canvas.paper_texture().save(tex_path + ".tmp.png")
        os.replace(tex_path + ".tmp.png", tex_path)

    report = load_report(video_dir)
    plan_frames = load_plan_frames(video_dir)
    word_times = speech.word_times if timing == "phrase_lock" else []
    doll_look = None
    import long_fx
    fx_spec = long_fx.load(video_dir)                   # кот-ведущий и жирный текст по фразам (fx.json, 28.10)
    jobs = []
    import long_edit
    soft_k = long_edit.hook_soft(video_dir)             # «мягче влёт» хука длинного (владелец 03.12), без поля — None
    film_look = long_edit.look(video_dir)               # вид ролика (владелец 04.12): скорость пера, цветокоррекция
    if film_look and film_look.get("hand_speed"):       # и в главном процессе: время письма считают и для звука
        import writeon
        writeon.SPEED_BOOST = float(film_look["hand_speed"])
    for k, i in enumerate(kept):
        rec = report.get(i) or {}
        src, recs = frame_source(video_dir, i, rec)
        nxt = kept[k + 1] if k + 1 < len(kept) else len(blocks)
        words = [{"word": w["word"], "start": w["start"] - kept_starts[k], "end": w["end"] - kept_starts[k]}
                 for b in range(i, nxt) if b < len(word_times) for w in word_times[b]]
        pf = plan_frames.get(i) or {}
        # живая кукла героя — только где план просит героя живьём, а картинка сгенерирована без него
        mascot = None
        if pf.get("hero_live") and not rec.get("hero"):
            if doll_look is None:
                import mascot_live
                doll_look = mascot_live.episode_look(video_dir, list(report.values()))
                print(f"  живая кукла: насыщенность x{doll_look['sat']:.2f} (нарисованные коты эпизода: "
                      f"{[round(v) for v in doll_look['drawn_sat']]})")
            mascot = dict(text=blocks[i]["text"], state=pf.get("hero_state"), action=pf.get("hero_action"), seed=k,
                          mood=pf.get("hero_mood"), look=doll_look)
        fx, hand = [], []
        for b in range(i, nxt):
            if b not in fx_spec:
                continue
            p0 = starts[b] - kept_starts[k]
            p1 = min(durs[k], (starts[b + 1] if b + 1 < len(starts) else total) - kept_starts[k])
            ws = [w for w in words if p0 - 0.05 <= w["start"] < p1]
            fx += long_fx.events(fx_spec[b], p0, p1, ws, blocks[b]["text"], seed=b)
            hand += long_fx.hand_events(fx_spec[b], p0, p1, ws)
        jobs.append(dict(src=src, recs=recs, objects=rec.get("objects") or [], work=work, tex=tex_path, fx=fx, hand=hand,
                         seed=k, key=(pf.get("key_thought") or "").strip() or None, words=words, mascot=mascot,
                         accent=(pf.get("accent") or "").strip() or None,
                         dur=durs[k], T0=kept_starts[k], end_fade=(k == len(kept) - 1),
                         anim=os.path.join(video_dir, "anim", pf["anim"] + ".py") if pf.get("anim") else None))
        if soft_k is not None and pf.get("anim") and k == 0:     # только сцена хука на 0 с
            jobs[-1]["hook_soft"] = soft_k
        if film_look:                                           # 04.12: вид ролика (opt-in), без поля — ключа нет
            jobs[-1]["look"] = film_look

    import long_edit as _le                             # 04.12: картинки планов "pic" — до прогрева (увеличение с кэшем)
    _edits0 = _le.load(video_dir)
    for k, i in enumerate(kept):
        specs = sorted({sh["pic"] for sh in (_edits0.get(i) or {}).get("shots") or [] if sh.get("pic")})
        if specs:
            import long_stage
            jobs[k]["pics"] = {sp: long_stage.resolve_src(
                sp, video_dir, lambda n: frame_source(video_dir, n - 1, report.get(n - 1) or {})[0]) for sp in specs}
    workers = int(os.environ.get("RENDER_WORKERS", str(max(1, min(4, (os.cpu_count() or 2) - 1)))))
    with ProcessPoolExecutor(workers) as ex:              # увеличение рисунков — дорого, параллельно и с кэшем
        list(ex.map(_warm, jobs))
    import long_edit
    edits = long_edit.load(video_dir)
    prepare_stages(video_dir, edits, report)
    manual_labels = os.path.exists(os.path.join(video_dir, "storyboard.json"))   # надписи по смыслу, без таймера
    trans_used = any(sh.get("transition") for v in edits.values() for sh in v.get("shots") or [])

    def _clip_out(job, k):
        """Файл клипа по подписи всего, что видно на нём (смена любого поля плана — новый клип)."""
        p = job["plan"]
        h = hashlib.sha256(open(job["src"], "rb").read()).hexdigest()[:12]
        scene_sig = hashlib.sha256(open(job["anim"], "rb").read()).hexdigest()[:12] if job.get("anim") else None
        head = [h, scene_sig] if scene_sig else [h]          # клипы без сцены — прежний ключ кэша
        if job["fx"]:                                         # клипы без эффектов — прежний ключ кэша
            head += [frame_clip.without_sound(job["fx"]), hashlib.sha256(open(long_fx.__file__, "rb").read()
                                                                        + open(easing.__file__, "rb").read()).hexdigest()[:12]]
        if job.get("hook_soft") is not None:                  # без поля hook_soft — прежний ключ кэша
            head += [["hook_soft", job["hook_soft"]]]
        if job.get("pics"):                                   # 04.12: картинки планов "pic" — по содержимому файла
            head += [["pics", {sp: hashlib.sha256(open(pp, "rb").read()).hexdigest()[:12]
                               for sp, pp in sorted(job["pics"].items())}]]
        if job.get("look"):                                   # без поля look — прежний ключ кэша
            head += [["look", {k: v for k, v in job["look"].items() if k != "why"}]]
            if job["look"].get("alive"):                      # 09.12: живой кот — по коду оживления
                import alive_find
                import alive_pic
                head += [["alive", hashlib.sha256(b"".join(open(m.__file__, "rb").read()
                                                           for m in (alive_pic, alive_find))).hexdigest()[:12]],
                         ["blink", [frame_clip.BLINK_SETTLE, frame_clip.BLINK_LEN, frame_clip.BLINK_TAIL,
                                    frame_clip.BLINK_MIN_PLAN, frame_clip.BLINK_MIN_EYE_PX, frame_clip.BLINK_MAX_EYE_PX,
                                    frame_clip.BLINK_EVERY_RUN, list(frame_clip.BLINK_BUSY)]]]
        if trans_used:                                        # клипы ролика без переходов — прежний ключ кэша
            import long_transitions
            head += [hashlib.sha256(open(long_transitions.__file__, "rb").read()).hexdigest()[:12]]
        if any(s_.get("fx") for s_ in p["segments"]):  # 05.12: приёмы на кадре — по коду long_polish (без них ключ прежний)
            import long_polish
            head += [["fx", hashlib.sha256(open(long_polish.__file__, "rb").read()).hexdigest()[:12]]]
        if any((s_.get("stage") or {}).get("type") == "draw" or s_.get("overlay") for s_ in p["segments"]):
            import long_draw                                  # 04.12: рисунки тушью — по коду рисования (без них ключ прежний)
            import long_motion
            head += [["draw", hashlib.sha256(b"".join(open(m.__file__, "rb").read()
                                                      for m in (long_draw, long_motion))).hexdigest()[:12]]]
        sig = hashlib.sha256(json.dumps(head + [job["recs"], job["objects"], frame_clip.plan_record(p), job["dur"],
                                         job["end_fade"], job["seed"], FPS, CRF, frame_clip.RENDER_VERSION,
                                         canvas.TEXTURE, frame_clip.UPSCALE, frame_clip.upscale_sig()],
                                        sort_keys=True, default=str).encode()).hexdigest()[:16]
        return os.path.join(work, f"clip_{k:04d}_{sig}.mp4")
    last_punch, last_key, shot_log, written = -1e9, -1e9, [], []
    alive_runs = 0                                         # 09.12: показов картинок до клипа (моргание через один)
    for k, job in enumerate(jobs):                         # план — по порядку: наезды и мысли не чаще порога
        fr = _prepare(job)
        reserved = sum(len(j["key"].split()) for j in jobs[k + 1:]
                       if j.get("key") and j["T0"] < job["T0"] + WRITE_WINDOW_SEC)
        key, accent, why = labels_for(job, last_key, written, reserved, manual_labels)
        shot_log += [{"index": kept[k], "note": n} for n in why]
        p = frame_clip.plan_clip(fr, job["dur"], job["words"], key=key, last_punch=last_punch,
                                 T0=job["T0"], zoom_in=(k % 2 == 0), fps=FPS, accent=accent, mascot=job.get("mascot"),
                                 first_of_film=(k == 0))
        if p["punch_at"] is not None:
            last_punch = p["punch_at"]
        if p.get("key_time") is not None and p.get("key"):
            last_key = job["T0"] + p["key_time"]
            written.append((last_key, len(p["key"]["text"].split())))
        else:
            p["key_time"] = None
        if p.get("accent_time") is not None and p.get("accent"):
            written.append((job["T0"] + p["accent_time"], len(p["accent"]["text"].split())))
        if kept[k] in edits:                               # ручной монтаж оркестратора (edit.json)
            import long_edit
            p["segments"] = long_edit.segments(fr, edits[kept[k]]["shots"], job["words"], job["dur"],
                                               pics=_prepare_pics(job))
            p["punch_at"] = None
            long_edit.relayout_text(fr, p, frame_clip)
        if job.get("hand"):                                # рукописные подписи со стрелкой (fx.json hand, 04.11)
            frame_clip.hand_plan(fr, p, job["hand"], D=job["dur"])
        job["plan"] = p
        if trans_used:                                     # переход на стыке картинок (edit.json "transition" у первого
            job["edge_rgb"] = frame_clip.edge_colors(fr, p, job["dur"], FPS)   # плана): уходящая половина — в прошлом
            first = p["segments"][0] if p["segments"] else {}                  # клипе, тон — с другой стороны стыка
            if k and first.get("trans"):
                prev = jobs[k - 1]
                last = prev["plan"]["segments"][-1]
                last["trans_out"] = first["trans"]
                if first["trans"]["kind"] == "light":
                    last["light_to"] = job["edge_rgb"][0]
                    first["light_from"] = prev["edge_rgb"][1]
                prev["out"] = _clip_out(prev, k - 1)
        if (job.get("look") or {}).get("alive"):         # 09.12: моргает каждый второй показ картинки — счёт через весь ролик
            job["look"] = dict(job["look"], alive_run0=alive_runs)
            alive_runs += len(frame_clip.picture_runs(p["segments"]))
        job["out"] = _clip_out(job, k)
        shot_log.append({"index": kept[k], "duration": round(job["dur"], 3),
                         "views": [[round(s_["t0"], 2), "lean" if s_.get("lean") else ("assemble" if s_.get("pushes")
                                                                                     else s_["kind"])]
                                   for s_ in p["segments"]],
                         "labels_at": [round(t, 2) for t in p["label_times"]],
                         "punch": p.get("punch_name"), "key": (p.get("key") or {}).get("text") if p.get("key_time") is not None else None,
                         "key_at": None if p.get("key_time") is None else round(p["key_time"], 2),
                         # до этого момента дописанная мысль стоит на экране: приёмка не считает такой план длинным
                         "key_hold_until": next((round(h["t1"], 2) for h in p.get("holds", []) if h["kind"] == "key"), None),
                         "accent": (p.get("accent") or {}).get("text") if p.get("accent_time") is not None else None,
                         "hand": [[h["text"], round(h["t"], 2), "стрелка" if h.get("arrow") else "без стрелки", round(h["end"], 2)]
                                  for h in p.get("hand") or []],
                         # кот-ведущий перед размытой сценой: живой персонаж говорит со зрителем, склеек под ним нет
                         "narrator": [[round(e["t0"], 2), round(e["t1"], 2)] for e in job.get("fx") or []
                                      if e["kind"] == "narrator"],
                         # сцена на бумаге (стикеры, карточки, доска) — своя картинка: приёмка меряет направление
                         # камеры внутри неё отдельно от рисунка (montage_qc.stage_windows)
                         "stage": [[round(s_["t0"], 2), round(s_["t1"], 2)] for s_ in p["segments"] if s_.get("stage")],
                         "notes": p["notes"]})

    if manual_labels and os.path.basename(video_dir) not in long_rules.LEGACY:
        # доля рукописного — по тому, что реально напишется (план), а не по заявленному: подпись или мысль, которой не
        # нашлось места, не считается (L03: заявлено 61 %, план дал 47 % — 10 подписей и 8 мыслей не встали)
        hand_n = sum(len(c.get("hand") or []) + bool(c.get("key")) + bool(c.get("accent")) for c in shot_log)
        bold_n = sum(1 for j in jobs for e in j.get("fx") or [] if e["kind"] == "bold" and not e.get("narrator"))
        if hand_n + bold_n and hand_n/(hand_n + bold_n) < long_rules.HAND_SHARE_MIN - 1e-9:
            print(f"✗ TEXT-SHARE по плану: рукописных {hand_n}, жирных {bold_n} — {hand_n/(hand_n + bold_n):.0%} < "
                  f"{long_rules.HAND_SHARE_MIN:.0%}; что не встало — shots_report_plan.json, notes кадров")
            with open(os.path.join(mp, "shots_report_plan.json"), "w", encoding="utf-8") as fh:
                json.dump({"clips": shot_log}, fh, ensure_ascii=False, indent=1)
            return EXIT_FAILED
        print(f"Надписи: рукописных {hand_n} (подписи со стрелкой и мысли), жирных строк {bold_n} — "
              f"рукописного {hand_n/max(1, hand_n + bold_n):.0%}")
    if os.environ.get("ASSEMBLE_PLAN_ONLY") == "1":       # план и раскладка надписей без рендера — проверить до 20 минут сборки
        with open(os.path.join(mp, "shots_report_plan.json"), "w", encoding="utf-8") as fh:
            json.dump({"clips": shot_log}, fh, ensure_ascii=False, indent=1)
        print("Только план: media_plan/shots_report_plan.json")
        return 0

    def cached(job):
        c = job["out"] + ".cues.json"
        if os.path.exists(job["out"]) and os.path.exists(c) and probe_duration(job["out"]) is not None:
            return job["out"], json.load(open(c))
        return None

    # ASSEMBLE_ONLY="7,16,56" — только клипы картинок этих фраз, без сборки всего ролика: проверить правку за минуты.
    # Звук пробника — кусок той же дорожки, что у final.mp4 (голос, звуки склеек, сцен и надписей, карандаш, мастер),
    # а не голый голос: пробник с голым голосом прятал промахи звуков и обрывал слова на краях (04.11).
    only = os.environ.get("ASSEMBLE_ONLY")
    pick = [k for k, i in enumerate(kept) if i in {int(x) - 1 for x in only.split(",") if x.strip()}] if only else None
    results = [cached(j) for j in jobs]
    todo = [k for k, r in enumerate(results) if r is None and (pick is None or k in pick)]
    for i, r in render_all([jobs[k] for k in todo], workers).items():
        results[todo[i]] = r
    clips = [r[0] if r else None for r in results]
    cues = [(jobs[k]["T0"] + a, jobs[k]["T0"] + b, kind, 0.0) for k, r in enumerate(results) if r
            for a, b, kind in r[1]]
    with open(os.path.join(mp, "shots_report.json" if pick is None else "shots_report_preview.json"), "w",
              encoding="utf-8") as fh:                     # пробник не затирает отчёты настоящей сборки
        json.dump({"punch_gap_sec": shots.PUNCH_GAP_SEC, "key_gap_sec": KEY_GAP_SEC, "clips": shot_log},
                  fh, ensure_ascii=False, indent=1)
    views = sum(len(c.get("views", [])) for c in shot_log)
    print(f"Планов на экране: {views} на {len(kept)} кадров (в среднем {sum(durs)/max(1, views):.1f} с), "
          f"наездов {sum(1 for c in shot_log if c.get('punch'))}, мыслей карандашом "
          f"{sum(1 for c in shot_log if c.get('key'))}")
    avg_view = sum(durs)/max(1, views)
    if avg_view > MAX_AVG_VIEW_SEC:     # 20.10: рамки предметов не нашлись (модель со зрением молчала) — планы по 7-8 с, ролик «пресный»
        no_obj = [kept[k] + 1 for k, j in enumerate(jobs) if not j["objects"]]
        print(f"ВНИМАНИЕ: планы в среднем {avg_view:.1f} с (норма до {MAX_AVG_VIEW_SEC} с) — ролик будет статичным. "
              f"Кадры без рамок предметов: {no_obj or 'нет'}. Дозаполнить: python scripts/objects.py <video_dir> "
              f"(модель — OBJECTS_MODEL), затем собрать снова.")
    failed = [kept[k] + 1 for k, c in enumerate(clips) if not c]
    with open(os.path.join(mp, "render_manifest.json" if pick is None else "render_manifest_preview.json"), "w",
              encoding="utf-8") as fh:                     # пробник не затирает отчёт настоящей сборки
        status = {i: {"index": i, "status": "ok" if clips[k] else "failed", "dur": round(durs[k], 4)}
                  for k, i in enumerate(kept)}
        status.update({a["index"]: {"index": a["index"], "status": "absorbed", "reason": a["reason"]}
                       for a in absorbed})
        json.dump({"total_blocks": len(blocks), "timing": timing, "clips": [status[i] for i in sorted(status)]},
                  fh, ensure_ascii=False, indent=1)
    if pick is not None:
        failed = [kept[k] + 1 for k in pick if not clips[k]]
    if failed:
        print(f"СТОП: клипы не собраны {failed} — final.mp4 НЕ собирается (перезапуск достроит только их).")
        return EXIT_FAILED

    video = None
    if pick is None:
        lst = os.path.join(work, "concat.txt")
        with open(lst, "w", encoding="utf-8") as fh:
            fh.writelines(f"file '{c}'\n" for c in clips)
        video = os.path.join(work, "video.mp4")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])
        joints, at = [], 0.0                               # 04.12: переходы на оба кадра (long_joints) — вторым проходом
        for k, job in enumerate(jobs):
            for sg in job["plan"]["segments"]:
                if (sg.get("trans") or {}).get("joint"):
                    joints.append((round(at + math.ceil(sg["t0"]*FPS - 1e-6)/FPS, 4), sg["trans"]))
            at += durs[k]
        if joints:
            import long_joints
            import long_motion
            # кэш прохода (оптимизация 05.12): тот же склеенный видеоряд, те же переходы и тот же код — тот же файл
            # байт в байт; правка только звука или надписей вне клипов больше не стоит 8 минут перекодирования
            h = hashlib.sha256()
            with open(video, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 22), b""):
                    h.update(chunk)
            h.update(json.dumps([joints, FPS, W, H], sort_keys=True, default=str).encode())
            mods = [long_joints, long_motion]
            if any(j[1]["kind"] in long_joints.POLISH_KINDS for j in joints):   # 05.12: клякса, лист, комок — свой код
                import long_polish
                mods.append(long_polish)
            for m in mods:
                h.update(open(m.__file__, "rb").read())
            jv = os.path.join(work, f"video_joints_{h.hexdigest()[:16]}.mp4")
            if os.path.exists(jv):
                print("  Переходы на оба кадра: из кэша (видеоряд и переходы не менялись)")
            else:
                long_joints.apply(video, jv + ".tmp.mp4", joints, FPS, W, H)
                os.replace(jv + ".tmp.mp4", jv)
                old_j = sorted(glob.glob(os.path.join(work, "video_joints_*.mp4")), key=os.path.getmtime)[:-2]
                for f in old_j:                            # кэш держит два последних прохода (~0,3 ГБ каждый): место на
                    os.remove(f)                           # диске сессии ограничено, а старые варианты не нужны
            video = jv
            print(f"  Переходы на оба кадра: {len(joints)} ({', '.join(sorted({j[1]['kind'] for j in joints}))})")

    # --- звук: цепочка старого генератора
    voice = am.process_voice(audio, os.path.join(work, "voice_processed.wav"))
    music = music_file(video_dir)
    if (film_look or {}).get("music") is False:
        # 06.12, владелец по L02: «пока что без музыки… потом отдельно вшить» — edit.json look "music": false
        # выключает и свою, и общую дорожку assets/music; без поля — как раньше
        music = None
        print("  Музыка: выключена (edit.json look.music = false)")
    premix = voice
    if music:
        gain, why = am.music_bed_gain_db(voice, music)
        premix = os.path.join(work, "premix.wav")
        mus = f"[1:a]atrim=0:{total:.3f},{am.MUSIC_COMPRESS},volume={gain:.2f}dB[m];"
        if (film_look or {}).get("narrator_lowpass"):
            # 05.12, пачка 3 владельца: пока сцена размыта под котом-ведущим, музыка глуше («из-за стены»), потом звук
            # открывается; переход 0,15 с — плавно, без щелчка. Без поля look — цепочка прежняя.
            import long_fx
            nar = []
            for k, j in enumerate(jobs):
                for e in (frame_clip.final_fx(j["plan"], j["fx"], FPS) if j.get("fx") else []):
                    if e["kind"] == "narrator":
                        a0 = sum(durs[:k]) + e["t0"] + long_fx.ENTER_SEC
                        nar.append((a0, sum(durs[:k]) + e["t1"]))
            if nar:
                lp = "+".join(f"clip(min((t-{a:.3f})/0.15,({b:.3f}-t)/0.15),0,1)" for a, b in nar)
                mus = (f"[1:a]atrim=0:{total:.3f},{am.MUSIC_COMPRESS},volume={gain:.2f}dB,asplit=2[dry][wet];"
                       f"[wet]lowpass=f=650,lowpass=f=650,volume='min(1,{lp})':eval=frame[w];"
                       f"[dry]volume='1-min(1,{lp})':eval=frame[d];[d][w]amix=inputs=2:normalize=0[m];")
                print(f"  Музыка глуше под котом-ведущим: {len(nar)} раз")
        run(["ffmpeg", "-y", "-v", "error", "-i", voice, "-stream_loop", "-1", "-i", music, "-filter_complex",
             mus + "[0:a]asplit=2[v][sc];"
             f"[m][sc]sidechaincompress=threshold={am.MUSIC_DUCK_THRESHOLD}:ratio={am.MUSIC_DUCK_RATIO}:"
             f"attack={am.MUSIC_DUCK_ATTACK_MS}:release={am.MUSIC_DUCK_RELEASE_MS}[md];"
             f"[v][md]amix=inputs=2:duration=first:normalize=0[a]", "-map", "[a]", "-ar", "48000", premix])
        print(f"  Музыка: {os.path.basename(music)}, {gain:+.1f} дБ ({why})")
    import long_sfx                                       # звуки на событиях (videos/NN/sfx.json), как в рилсах
    sfx_wav = os.path.join(work, "sfx.wav")
    # время склейки на экране — кадр, на котором она видна: клип k начинается на сумме округлённых до кадра длин
    # прошлых клипов, план внутри клипа — на первом кадре не раньше своего слова (до 42 мс после слова при 24 к/с)
    clip_at = [sum(durs[:k]) for k in range(len(jobs))]
    screen_cuts, cut_sounds = [], []
    for k, j in enumerate(jobs):
        for sg in (j.get("plan") or {}).get("segments", []):
            t = round(clip_at[k] + math.ceil(sg["t0"]*FPS - 1e-6)/FPS, 4)
            screen_cuts.append(t)
            if sg.get("sound"):
                cut_sounds.append(dict(name=sg["sound"], t=t, gain_db=sg.get("sound_gain", 0.0),
                                       why=f"склейка: {sg.get('sound_why') or sg.get('why', '')}",
                                       **long_sfx.pan_for(sg.get("trans"))))
            for e in sg.get("fx") or []:                   # 05.12: звук приёма на кадре (fx "sound") — на его слове
                if e.get("sound"):
                    tt = round(clip_at[k] + math.ceil((sg["t0"] + e["t"])*FPS - 1e-6)/FPS, 4)
                    cut_sounds.append(dict(name=e["sound"], t=tt, why=f"приём {e['kind']}: {e.get('why', '')}"))
            if sg.get("stage"):                            # появления и сдвиги сцены на бумаге — на своём кадре
                import long_stage

                def on_screen(dt, t0=sg["t0"], at=clip_at[k]):
                    return round(at + math.ceil((t0 + dt)*FPS - 1e-6)/FPS, 4)
                screen_cuts += [on_screen(dt) for dt in long_stage.beats(sg["stage"])]   # и без своего звука: к
                for dt, name, why in long_stage.sounds(sg["stage"]):                    # ним прилипает звук слова
                    cut_sounds.append(dict(name=name, t=on_screen(dt), why=why))
        for dt, e in frame_clip.text_moments(j.get("plan") or {}, j.get("fx"), FPS):   # кадр надписи
            screen_cuts.append(round(clip_at[k] + dt, 4))
            if e.get("sound"):
                cut_sounds.append(dict(name=e["sound"], t=round(clip_at[k] + dt, 4), gain_db=e.get("sound_gain", 0.0),
                                       why=f"надпись «{e['text']}»: {e.get('sound_why') or ''}"))
    rep = long_sfx.build(video_dir, starts, speech.word_times if timing == "phrase_lock" else [], total, voice, sfx_wav,
                         cut_sounds=cut_sounds, cuts=sorted(set(screen_cuts)),
                         report="sfx_report.json" if pick is None else "sfx_report_preview.json")
    if rep:
        mixed = os.path.join(work, "premix_sfx.wav")
        run(["ffmpeg", "-y", "-v", "error", "-i", premix, "-i", sfx_wav, "-filter_complex",
             "[1:a]aresample=48000[s];[0:a][s]amix=inputs=2:duration=first:normalize=0[a]", "-map", "[a]",
             "-ar", "48000", mixed])
        premix = mixed
        print(f"  Звуки: {len(rep['sounds'])} на событиях (голос p95 {rep['voice_p95']} dBFS)")
    import pencil_sound
    voice_lufs = pencil_sound.integrated_lufs(voice)          # один замер голоса: карандаш и мастер решают по нему
    if cues:
        trk = pencil_sound.track(cues, total)
        pencil = os.path.join(work, "pencil.wav")
        pencil_sound.write_wav(trk, pencil)
        pg, why = pencil_sound.gain_for(voice_lufs, pencil)
        if pg is None:
            print(f"  ВНИМАНИЕ: звук карандаша не сведён — {why}")
        else:
            mixed = os.path.join(work, "premix_pencil.wav")
            run(["ffmpeg", "-y", "-v", "error", "-i", premix, "-i", pencil, "-filter_complex",
                 f"[1:a]volume={pg:.2f}dB,aformat=channel_layouts=mono[p];[0:a][p]amix=inputs=2:duration=first:"
                 f"normalize=0[a]", "-map", "[a]", "-ar", "48000", mixed])
            premix = mixed
            print(f"  Карандаш: {len(cues)} штрихов, {pg:+.1f} дБ ({why})")
    voiceless = not pencil_sound.has_voice(voice_lufs)
    if voiceless:
        print("  Голоса в дорожке нет (превью/заглушка): мастер без loudnorm, уровни как сведены")
    # затухание — после последнего слова: с 2-секундным уходом под конец оно съедало хук на следующий ролик
    # (аудит звука L02: «жить» −3,5 дБ, «здесь» −10 дБ). Слов нет (немое превью) — прежние 2 с.
    last = max((w["end"] for ws in (speech.word_times if timing == "phrase_lock" else []) for w in ws), default=None)
    fade_st = max(0.0, total - 2.0) if last is None else min(max(0.0, total - 0.25), last + 0.08)
    af = am.build_master_af(am.measure_loudnorm_stats(premix), fade_st, 0.05, voiceless=voiceless,
                            fade_out_d=max(0.15, total - fade_st))
    if pick is not None:
        return preview_clips(video_dir, work, premix, af, total, [(kept[k], clips[k], clip_at[k], durs[k]) for k in pick])
    final = os.path.join(video_dir, "final.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", premix, "-af", af, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}",
         "-movflags", "+faststart", final + ".tmp.mp4"])
    os.replace(final + ".tmp.mp4", final)
    am.audio_qc(final, label="Audio QC финала")
    print(f"Готово. Файл: {final}")
    return EXIT_WARN if absorbed or timing != "phrase_lock" else EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
