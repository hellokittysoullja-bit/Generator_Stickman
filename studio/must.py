#!/usr/bin/env python3
"""Обязательные элементы рилса-истории (студия, владелец 29.11 после пилота 110b): story_make не рисует клипы и не
собирает рилс, пока их нет. Флага обхода нет.

    python3 studio/must.py videos/NNN/story            # план (shots.json + сценарий) и, если клипы есть, кадры (boxes.json)

Что сценарий задаёт — то обязано быть в плане и в кадре:
  TITLE   крупная надпись хука `title` с кадра 0; кегль ≥ TITLE_MIN (замер эталонов 110 171, 129 164, 132 190, 136 103 →
          минимум 103); строка из 3+ слов, которую можно разбить на две строки с кеглем ×1,25 крупнее, — ошибка (110b:
          «С ПЕРВОГО РАЗА» одной строкой 112 против «С ПЕРВОГО\\nРАЗА» 171); текст = `hook_screen` reel.json.
  CHANGE  во фразе есть «Вот что я поменял(а)» → плашка `label`/`label2` «ВОТ ЧТО Я ПОМЕНЯЛ» встаёт на этой фразе
          (≤ 0,6 с от её начала) и видна ≥ 1,2 с.
  RESULT  итог задан (`result_screen` в reel.json, «итог «…»» в docs/story_brief_NNN.md или строке очереди) → плашка с
          этим текстом на фразе-итоге (`result_beat`, по умолчанию последняя фраза не-призыв), видна ≥ 0,7 с (как самый короткий план).
  CTA     призыв `code` → кодовое слово `kot` есть, и в кадре оно с первого кадра плана-призыва (≤ t0 + 1 кадр).
  LOOP    последний план — петля (scene "loop" или «ПЕТЛЯ» в описании) после последнего слова, и его frame_ рисует
          кадр хука (loop_view, hook_cam, hook_body или frame_<хук>).
Кадр: рамки надписей из clips/<id>.boxes.json (studio/render.py). Нет рамок (старый рилс) — проверяется только план.
"""
import ast
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TITLE_MIN = 103          # кегль big_title: минимум эталонов 110/129/132/136 (136 «ТРЕНИРОВКА ДЕЛ» — 103)
SPLIT_GAIN = 1.25        # во сколько раз две строки крупнее одной, чтобы одна строка считалась ошибкой
CHANGE_TEXT = "ВОТ ЧТО Я ПОМЕНЯЛ"
CHANGE_LAG = 0.6         # плашка решения не позже начала фразы + 0,6 с
CHANGE_TO_CTA = 0.15     # и держится на всех планах решения — до начала фразы призыва (эталон 110)
CHANGE_HOLD = 1.2        # и видна не меньше 1,2 с (эталон 110 — 13,4 с; самый короткий из готовых 108 — 1,38 с)
RESULT_MIN = 0.7         # плашка итога видна не меньше
FRAME = 1 / 30
CTA_RE = re.compile(r"\b(напиши|подпишись)", re.I)
LOOP_TOKENS = ("loop_view", "hook_cam", "hook_body")


def norm(s):
    return re.sub(r"[^0-9A-ZА-ЯЁ:+%]+", " ", str(s).upper().replace("Ё", "Е")).strip()


def _big_title(story):
    p = os.path.join(story, "common")
    sys.path.insert(0, p if os.path.exists(os.path.join(p, "big_title.py")) else os.path.join(HERE, "kit"))
    import big_title
    sys.path.pop(0)
    return big_title


def title_size(text, story=None):
    return _big_title(story or os.path.join(HERE, "x")).layout(text)[1]


def best_split(text, story=None):
    """Лучшее разбиение одной строки на две (по кеглю): (текст, кегль) или None."""
    bt = _big_title(story or os.path.join(HERE, "x"))
    ws = text.split()
    best = None
    for k in range(1, len(ws)):
        t2 = " ".join(ws[:k]) + "\n" + " ".join(ws[k:])
        sz = bt.layout(t2)[1]
        if best is None or sz > best[1]:
            best = (t2, sz)
    return best


def beats(story):
    """[(текст, i0, i1)] — фразы сценария с индексами слов voice/words.json (i1 включительно)."""
    texts = None
    for f, key in (("reel.json", "beats"), ("dialog.json", "utterances")):
        p = os.path.join(story, f)
        if os.path.exists(p):
            texts = [b["text"] for b in json.load(open(p, encoding="utf8")).get(key, [])]
            break
    out, i = [], 0
    for t in texts or []:
        n = len(t.split())
        out.append((t, i, i + n - 1))
        i += n
    return out


def result_text(story, spec):
    """Надпись итога: reel.json result_screen → бриф → строка очереди (номер, потом номер без буквы)."""
    if spec.get("result_screen"):
        return spec["result_screen"]
    folder = os.path.basename(os.path.dirname(os.path.abspath(story)))
    num = folder.split("_")[0]
    pat = re.compile(r"итог\w*[\s:]*«([^»]{2,40})»(?!\s*/)", re.I)
    srcs = [os.path.join(REPO, "docs", f"story_brief_{num}.md")]
    for p in srcs:
        if os.path.exists(p):
            m = pat.search(open(p, encoding="utf8").read())
            if m and m.group(1) == m.group(1).upper():
                return m.group(1)
    q = os.path.join(REPO, "docs", "story_queue.md")
    if os.path.exists(q):
        rows = open(q, encoding="utf8").read().split("\n")
        for n in dict.fromkeys((num, re.sub(r"\D+$", "", num))):
            row = next((r for r in rows if r.startswith(f"| {n} |")), None)
            if row:
                m = pat.search(row)
                if m and m.group(1) == m.group(1).upper():
                    return m.group(1)
                break
    return None


def _frame_src(story, sid, group="ext_a"):
    """Исходник frame_<sid> (любой .py группы) — для проверки петли."""
    for p in sorted(glob.glob(os.path.join(story, group, "*.py"))):
        try:
            tree = ast.parse(open(p, encoding="utf8").read())
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name == "frame_" + sid:
                return ast.get_source_segment(open(p, encoding="utf8").read(), node) or ""
    return None


def labels(sh):
    """Все плашки плана: [(ключ, текст, t_in, t_out)]."""
    out = []
    for k, v in sh.items():
        if isinstance(v, dict) and "text" in v and "t_in" in v and k not in ("title", "kot"):
            out.append((k, v["text"], v["t_in"], v.get("t_out", sh.get("end", 1e9))))
    return out


def plan_check(story):
    """Ошибки плана: [(код, текст)]."""
    story = os.path.abspath(story)
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    words = json.load(open(os.path.join(story, "voice", "words.json"), encoding="utf8"))
    rp = os.path.join(story, "reel.json")
    spec = json.load(open(rp, encoding="utf8")) if os.path.exists(rp) else {}
    shots = sh["shots"]
    bs = beats(story)
    W = lambda i: words[i]["start"]  # noqa: E731
    WE = lambda i: words[i]["end"]  # noqa: E731
    err = []
    # TITLE
    ti = sh.get("title")
    if not ti or not str(ti.get("text", "")).strip():
        err.append(("TITLE", "нет крупной надписи хука: extra()['title'] (2–4 слова, с кадра 0)"))
    else:
        txt = ti["text"]
        if ti.get("t_in", 0) > 1e-3:
            err.append(("TITLE", f"надпись хука с {ti['t_in']:.2f} с, а нужна с кадра 0 (t_in 0.0)"))
        sz = title_size(txt, story)
        if sz < TITLE_MIN:
            err.append(("TITLE", f"кегль надписи хука {sz} < {TITLE_MIN} (эталоны 110/129/132/136: 103–190): короче текст или две строки"))
        for line in txt.split("\n"):
            if len(re.findall(r"[A-ZА-ЯЁa-zа-яё]{1,}", line)) >= 3 and "\n" not in txt:
                bsplit = best_split(txt, story)
                if bsplit and bsplit[1] >= SPLIT_GAIN * sz:
                    err.append(("TITLE", f"надпись хука «{txt}» одной строкой — кегль {sz}; двумя строками "
                                         f"«{bsplit[0].replace(chr(10), '⏎')}» — {bsplit[1]} (как в эталоне 110)"))
        hs = spec.get("hook_screen")
        if hs and norm(hs) != norm(txt):
            err.append(("TITLE", f"надпись хука «{txt}» ≠ hook_screen reel.json «{hs}»"))
    labs = labels(sh)
    # CHANGE
    for j, (t, i0, _i1) in enumerate(bs):
        if "ВОТ ЧТО Я ПОМЕНЯЛ" in norm(t):
            a = W(i0)
            hit = [x for x in labs if norm(x[1]).startswith(norm(CHANGE_TEXT))]
            if not hit:
                err.append(("CHANGE", f"фраза {j + 1} «Вот что я поменял» ({a:.2f} с) без плашки «{CHANGE_TEXT}» (label)"))
            else:
                k, _, ti_, to_ = hit[0]
                if ti_ > a + CHANGE_LAG:
                    err.append(("CHANGE", f"плашка «{CHANGE_TEXT}» с {ti_:.2f} с, фраза с {a:.2f} с (норма ≤ +{CHANGE_LAG} с)"))
                if to_ - ti_ < CHANGE_HOLD:
                    err.append(("CHANGE", f"плашка «{CHANGE_TEXT}» видна {to_ - ti_:.2f} с (норма ≥ {CHANGE_HOLD} с: фраза и начало решения)"))
                cta_b = next((x for x in bs[j + 1:] if CTA_RE.search(x[0])), None)
                if cta_b and to_ < W(cta_b[1]) - CHANGE_TO_CTA:
                    err.append(("CHANGE", f"плашка «{CHANGE_TEXT}» уходит в {to_:.2f} с, а держится на всех планах решения — до "
                                          f"начала призыва {W(cta_b[1]):.2f} с (как в эталоне 110: t_out = W(начало призыва))"))
    # RESULT
    rt = result_text(story, spec)
    if rt:
        non_cta = [k for k, b in enumerate(bs) if not CTA_RE.search(b[0])]
        rb = spec.get("result_beat")
        rb = (rb - 1) if isinstance(rb, int) else (non_cta[-1] if non_cta else len(bs) - 1)
        if 0 <= rb < len(bs):
            a, b = W(bs[rb][1]), WE(bs[rb][2])
            hit = [x for x in labs if norm(x[1]) == norm(rt)]
            if not hit:
                err.append(("RESULT", f"итог «{rt}» задан, а плашки с ним нет (label2 на фразе {rb + 1}, {a:.2f}–{b:.2f} с)"))
            else:
                k, _, ti_, to_ = hit[0]
                if not (a - .3 <= ti_ <= b):
                    err.append(("RESULT", f"плашка итога «{rt}» с {ti_:.2f} с — не на фразе {rb + 1} ({a:.2f}–{b:.2f} с)"))
                if to_ - ti_ < RESULT_MIN:
                    err.append(("RESULT", f"плашка итога «{rt}» видна {to_ - ti_:.2f} с (норма ≥ {RESULT_MIN} с)"))
    # CTA
    cta = str(spec.get("cta", ""))
    cta_beat = next((b for b in bs if CTA_RE.search(b[0])), None)
    is_code = cta.lower().startswith(("code", "код")) or (not cta and "kot" in sh)
    if is_code and cta_beat:
        word = (cta.split(":", 1)[1].strip().split()[0] if ":" in cta else spec.get("code_word")) or None
        k = sh.get("kot")
        if not k:
            err.append(("CTA", "призыв с кодовым словом, а extra()['kot'] нет"))
        elif word and norm(word) != norm(k["text"]):
            err.append(("CTA", f"кодовое слово «{k['text']}» ≠ cta reel.json «{word}»"))
        a = W(cta_beat[1])
        sh_cta = next((s for s in shots if abs(s["t0"] - a) <= .45), None)
        if not sh_cta:
            err.append(("CTA", f"нет плана, который начинается с фразы призыва ({a:.2f} с ± 0,45)"))
    # LOOP
    last = shots[-1]
    if not (last.get("scene") == "loop" or "ПЕТЛ" in str(last.get("what", "")).upper()):
        err.append(("LOOP", f"последний план {last['id']} — не петля к хуку (scene 'loop' / «ПЕТЛЯ» в описании)"))
    else:
        if last["t0"] < WE(len(words) - 1) - .1:
            err.append(("LOOP", f"петля {last['id']} с {last['t0']:.2f} с — раньше конца речи {WE(len(words) - 1):.2f} с"))
        src = _frame_src(story, last["id"], last.get("group", "ext_a"))
        hook_id = shots[0]["id"]
        if src is not None and not any(x in src for x in LOOP_TOKENS + (f"frame_{hook_id}(",)):
            err.append(("LOOP", f"frame_{last['id']} не рисует кадр хука (loop_view / hook_cam / frame_{hook_id})"))
    return err


def _texts(story, sid):
    p = os.path.join(story, "clips", f"{sid}.boxes.json")
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf8")).get("texts", {})


def frame_check(story, preview=False):
    """Ошибки по кадрам (boxes.json готовых клипов): надпись, заданная планом, обязана появиться в кадре вовремя."""
    story = os.path.abspath(story)
    cdir = "clips_preview" if preview else "clips"
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    words = json.load(open(os.path.join(story, "voice", "words.json"), encoding="utf8"))
    shots = sh["shots"]
    texts = {}
    for s in shots:
        p = os.path.join(story, cdir, f"{s['id']}.boxes.json")
        if os.path.exists(p):
            texts[s["id"]] = json.load(open(p, encoding="utf8")).get("texts", {})
    if not texts:
        return []

    def seen(label, a, b):
        """Первое появление надписи label (по нормализованному тексту) в кадре на отрезке [a, b] — или None."""
        best = None
        for s in shots:
            if s["id"] not in texts or s["t1"] < a - .3 or s["t0"] > b:
                continue
            for txt, t in texts[s["id"]].items():
                if norm(txt).replace(" ", "") == norm(label).replace(" ", "") and t <= b + 1e-6 and t >= s["t0"] - sh.get("pad", .2) - 1e-6:
                    best = t if best is None else min(best, t)
        return best

    err = []
    ti = sh.get("title")
    if ti and shots[0]["id"] in texts:
        t = seen(ti["text"], 0, FRAME + 1e-3)
        if t is None:
            err.append(("TITLE", f"надписи хука «{ti['text']}» нет в кадре 0 ({shots[0]['id']}.boxes.json)"))
    for _k, txt, a, b in labels(sh):
        if seen(txt, a - .3, b) is None and any(s["id"] in texts for s in shots if s["t0"] <= b and s["t1"] >= a):
            err.append(("LABEL", f"плашка «{txt}» ({a:.2f}–{b:.2f} с) задана планом, а в кадре её нет"))
    k = sh.get("kot")
    bs = beats(story)
    cta_beat = next((x for x in bs if CTA_RE.search(x[0])), None)
    if k and cta_beat:
        a = words[cta_beat[1]]["start"]
        sc = next((s for s in shots if abs(s["t0"] - a) <= .45), None)
        if sc and sc["id"] in texts:
            t = seen(k["text"], sc["t0"] - .5, sc["t0"] + FRAME + 1e-3)
            if t is None:
                err.append(("CTA", f"кодового слова «{k['text']}» нет на первом кадре призыва {sc['id']} ({sc['t0']:.2f} с)"))
    return err


def yellow_word(video, t):
    """Доля жёлтого кодового слова (#FFD23F ± 40) в верхних 60 % кадра на момент t (для рилсов без boxes.json)."""
    import subprocess
    import numpy as np
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf", "scale=270:480",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    im = np.frombuffer(raw, np.uint8).reshape(480, 270, 3)[:288].astype(int)
    m = (abs(im[..., 0] - 255) < 40) & (abs(im[..., 1] - 210) < 40) & (im[..., 2] < 110)
    return float(m.mean())


# ─── проверки по рамкам кадров сцены (studio/scene_boxes.py: без рендера, ~10 с; сверены с эталонами 110, 129–136) ───
EDGE_PAD = 0.05          # рамка героя у кита — по запястьям и голове; кисть и рукав шире: + 5 % высоты фигуры с боков
EDGE_MAX = 0.02          # выход за левый/правый край больше 2 % ширины фигуры — герой обрезан (эталоны: 0; 110c s13: 9 %)
PROP_EDGE_MAX = 0.15     # главный предмет плана за краем больше чем на 15 % ширины
TEXT_ON_PROP = 0.5       # надпись больше чем наполовину внутри рамки главного предмета (если не prop(..., text_ok=True))
INSERT_H = 0.35          # вставка с предметом боли: предмет ≥ 35 % высоты кадра или план "closeup"


DETAIL_ETALONS = ["110_budilnik", "129_detektiv", "130_navigator", "131_otzyvy", "132_novosti", "133_instrukciya", "134_igra",
                  "135_kvest", "136_trener"]
DETAIL_ORIG = 0.9        # рилс по сценарию готового (110b/c/d → 110): обстановки не меньше 90 % оригинала
DETAIL_CACHE = os.path.join(HERE, "etalon_detail.json")


def detail_median(boxes):
    """Медиана «деталей обстановки» по планам с Димой (не крупно): элементы SVG мира без героев и надписей поверх."""
    import statistics
    v = [d["detail"] for d in boxes.values() if "detail" in d and not d.get("closeup")
         and any(b["kind"] == "hero" for b in d["samples"][len(d["samples"]) // 2]["boxes"])]
    return statistics.median(v) if v else None


def detail_ref(story, recompute=False):
    """(порог, откуда): оригинал того же рилса (номер без буквы), иначе наименьшая медиана эталонов 110, 129–136."""
    cache = json.load(open(DETAIL_CACHE, encoding="utf8")) if os.path.exists(DETAIL_CACHE) and not recompute else {}
    if recompute or not cache:
        cache = {n: detail_median(scene_boxes(os.path.join(REPO, "videos", n, "story"))) for n in DETAIL_ETALONS}
        json.dump(cache, open(DETAIL_CACHE, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    folder = os.path.basename(os.path.dirname(os.path.abspath(story)))
    num = folder.split("_")[0]
    base = re.sub(r"[a-z]+$", "", num)
    if base != num:
        orig = next((d for d in sorted(os.listdir(os.path.join(REPO, "videos"))) if d.startswith(base + "_")), None)
        if orig:
            med = cache.get(orig)
            if med is None:
                med = detail_median(scene_boxes(os.path.join(REPO, "videos", orig, "story")))
            return DETAIL_ORIG * med, f"оригинал {orig}: {med:g} × {DETAIL_ORIG:g}"
    lo = min((v, k) for k, v in cache.items() if v)
    return lo[0], f"наименьшая медиана эталонов ({lo[1]}: {lo[0]:g})"


def scene_boxes(story):
    import subprocess
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        out = f.name
    subprocess.run([sys.executable, os.path.join(HERE, "scene_boxes.py"), story, "-o", out], check=True, stdout=subprocess.DEVNULL)
    d = json.load(open(out, encoding="utf8"))
    os.remove(out)
    return d


def is_studio(story):
    return os.path.isdir(os.path.join(story, "common", "engine"))


def scene_check(story, boxes=None):
    """Ошибки по рамкам кадров: EDGE (герой или главный предмет обрезан краем), TEXT_ON_PROP (надпись на предмете),
    STILL (в плане движется только камера — мир на 5 моментах плана одинаковый), PAIN (на каждую боль из reel.json
    "pains" — план или вставка с крупным предметом), CHANGE (плашка решения в кадре на каждом плане до призыва)."""
    story = os.path.abspath(story)
    boxes = boxes if boxes is not None else scene_boxes(story)
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    words = json.load(open(os.path.join(story, "voice", "words.json"), encoding="utf8"))
    rp = os.path.join(story, "reel.json")
    spec = json.load(open(rp, encoding="utf8")) if os.path.exists(rp) else {}
    err = []
    for s in sh["shots"]:
        d = boxes.get(s["id"])
        if not d:
            continue
        hero_cut = prop_cut = on_prop = 0.0
        for sm in d["samples"]:
            bs_ = sm["boxes"]
            for b in bs_:
                x0, y0, x1, y1 = b["box"]
                if b["kind"] == "hero" and b.get("pose", "stand") == "stand":
                    p = EDGE_PAD * (y1 - y0)
                    hero_cut = max(hero_cut, max(p - x0, x1 + p - 1080, 0) / max(1.0, x1 - x0 + 2 * p))
                if b["kind"] == "prop":
                    prop_cut = max(prop_cut, max(-x0, x1 - 1080, 0) / max(1.0, x1 - x0))
            for tb in (b for b in bs_ if b["kind"] == "text"):
                for pb in (b for b in bs_ if b["kind"] == "prop" and not b.get("text_ok")):
                    tx = tb["box"]
                    ar = max(1.0, (tx[2] - tx[0]) * (tx[3] - tx[1]))
                    ix = max(0.0, min(tx[2], pb["box"][2]) - max(tx[0], pb["box"][0])) * max(0.0, min(tx[3], pb["box"][3]) - max(tx[1], pb["box"][1]))
                    if ix / ar > TEXT_ON_PROP:
                        on_prop = max(on_prop, ix / ar)
                        lab = (tb["label"], pb["label"])
        if hero_cut > EDGE_MAX and not d.get("closeup"):
            err.append(("EDGE", f"{s['id']}: Диму режет боковой край кадра на {hero_cut:.0%} (рамка с кистями; эталоны — 0 %); "
                                "сдвинь камеру или героя, или \"closeup\": True для осознанного крупного плана"))
        if prop_cut > PROP_EDGE_MAX and not d.get("closeup"):
            err.append(("EDGE", f"{s['id']}: главный предмет за краем кадра на {prop_cut:.0%}"))
        if on_prop:
            err.append(("TEXT_ON_PROP", f"{s['id']}: надпись «{lab[0]}» на {on_prop:.0%} лежит на предмете «{lab[1]}» — подвинь "
                                        "(layout.place_text) или, если это подпись к нему, layout.prop(..., text_ok=True)"))
        if "world_moves" in d and not d["world_moves"]:
            err.append(("STILL", f"{s['id']}: в плане движется только камера — нужен хотя бы один ход рисунка (рука, предмет, кот, "
                                 "пружинка fx.spring_in…)"))
    # DETAIL: обстановки и декора в планах с Димой не меньше, чем у оригинала того же рилса (или эталонов)
    med = detail_median(boxes)
    if med is not None and is_studio(story):
        ref, why = detail_ref(story)
        if med < ref:
            err.append(("DETAIL", f"обстановки в планах с Димой {med:g} элементов (медиана) — меньше, чем нужно ({ref:g}: {why}); "
                                  "строй интерьер на обставленном месте кита (import places as PL: bedroom, kitchen, hall, study, "
                                  "corridor, street) и ставь акценты эмоций (fx.idea, fx.zzz, fx.sweat …)"))
    # PAIN: на каждую боль — план или вставка с крупным предметом
    bs = beats(story)
    has_change = any("ВОТ ЧТО Я ПОМЕНЯЛ" in norm(b[0]) for b in bs)
    pains = spec.get("pains")
    if is_studio(story) and has_change and not pains:
        err.append(("PAIN", "reel.json без \"pains\": перечисли боли словами сценария (\"pains\": [\"переставлял его пять раз\", …]) — "
                            "на каждую нужен план или вставка с крупным предметом"))
    ws = [norm(w["word"]) for w in words]
    for pain in pains or []:
        pw = norm(pain).split()
        i = next((k for k in range(len(ws) - len(pw) + 1) if ws[k:k + len(pw)] == pw), None)
        if i is None:
            err.append(("PAIN", f"боль «{pain}» не найдена в словах озвучки"))
            continue
        a, b = words[i]["start"], words[i + len(pw) - 1]["end"]
        ok = False
        for s in sh["shots"]:
            if s["t1"] <= a - .3 or s["t0"] >= b + .8:
                continue
            d = boxes.get(s["id"], {})
            big = any(bx["kind"] == "prop" and (bx["box"][3] - bx["box"][1]) >= INSERT_H * 1920
                      for sm in d.get("samples", []) for bx in sm["boxes"])
            if s.get("closeup") or big:
                ok = True
        if not ok:
            err.append(("PAIN", f"боль «{pain}» ({a:.2f}–{b:.2f} с) без вставки с крупным предметом: нужен план \"closeup\" или "
                                f"layout.prop ≥ {INSERT_H:.0%} высоты кадра (как «×1» у будильника в 110)"))
    # CHANGE в кадре на каждом плане решения
    lab = next((v for k, v in sh.items() if isinstance(v, dict) and norm(v.get("text", "")).startswith(norm(CHANGE_TEXT))), None)
    if lab and boxes and is_studio(story):
        cta_b = next((x for x in bs if CTA_RE.search(x[0])), None)
        end = words[cta_b[1]]["start"] if cta_b else lab.get("t_out", 0)
        for s in sh["shots"]:
            if s["t0"] < lab["t_in"] - .05 or s["t0"] >= end - .05 or s["id"] not in boxes:
                continue
            seen = any(norm(b["label"]).startswith(norm(CHANGE_TEXT)) for sm in boxes[s["id"]]["samples"] for b in sm["boxes"])
            if not seen:
                err.append(("CHANGE", f"{s['id']}: план решения без плашки «{CHANGE_TEXT}» (держать до призыва)"))
    return err


def check(story, preview=False):
    return plan_check(story) + frame_check(story, preview)


def main():
    story = sys.argv[1]
    err = check(story, "--preview" in sys.argv)
    for c, m in err:
        print(f"ОБЯЗАТЕЛЬНО {c}: {m}")
    if not err:
        print("обязательные элементы: на месте")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
