#!/usr/bin/env python3
"""Обязательная структура длинного ролика YouTube (владелец 27.10: «без которой вообще невозможно сделать ролик»).

  python scripts/long_rules.py videos/NN_тема            — проверка до плана кадров, картинок и озвучки
  python scripts/long_rules.py videos/NN_тема --final    — то же + проверки готового ролика (F1–F4)
  python scripts/long_rules.py videos/NN_тема --template — заготовка long_passport.json со всеми полями

Правила — docs/long_knowledge/checklist.json (каждое из роликов, прочитанных целиком, конспект 01_notes.md).
kind=code проверяется здесь по script.txt и long_passport.json; kind=decide требует в паспорте items[id]
{"how": ...} или {"skip": ...}. make_video.py зовёт check() до первого платного шага и не идёт дальше при ошибке.
Код 0 — чисто, 1 — есть дыры."""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from reel_rules import human_issues  # noqa: E402  (тот же «человеческий текст», что у рилсов)
from long_sfx import MOTION_SNAP_SEC, MOTION_SOUNDS  # noqa: E402  (свист — звук движения: правило и сборка одни)

CHECKLIST = os.path.join(ROOT, "docs", "long_knowledge", "checklist.json")
PASSPORT = "long_passport.json"
LONG_WORDS = 300            # сценарий длиннее — это длинный ролик, структура обязательна (эп.01/02 — пробы по 30 слов)
TITLE_MAX = 55              # Aprilynne Alter: дальше YouTube режет название троеточием
URGENCY = ("срочно", "успей", "последний шанс", "только сегодня", "пока не поздно", "осталось мало")
WARMUP = ("привет", "здравствуй", "добро пожаловать", "сегодня мы", "сегодня я", "в этом видео", "в этом ролике",
          "на нашем канале", "на моём канале", "на моем канале", "мой канал", "наш канал")
GOODBYE = ("спасибо за просмотр", "подписывайтесь", "подпишись", "ставьте лайк", "поставь лайк", "до встречи",
           "до новых встреч", "всем пока")
YOU = re.compile(r"\b(ты|тебя|тебе|тобой|твой|твоя|твоё|твое|твои|твоих|твоим|твою|твоей|твоего|твоему)\b")
CLIMAX_WORDS = 10
SKELETON = (6, 10)
CUT_SHARE = 0.10            # Jon Dorman: «если не вырезал 10 %, ты не старался»
EMOTIONS_MIN = 3


def checklist(path=CHECKLIST):
    return json.load(open(path, encoding="utf-8"))["items"]


def norm(s):
    s = (s or "").lower().replace("ё", "е")
    s = re.sub(r"\[[^\]]*\]", " ", s)
    s = re.sub(r"[^\w\s]", " ", s)
    return " ".join(s.split())


def sections(script_text):
    """[(ИМЯ, текст для голоса)] секций HOOK / BLOCK* / FINAL и title из METADATA."""
    parts = re.split(r"===\s*(.*?)\s*===", script_text)
    out, title = [], ""
    for i in range(1, len(parts), 2):
        name, body = parts[i].strip().upper(), parts[i + 1] if i + 1 < len(parts) else ""
        if name.startswith("METADATA"):
            m = re.search(r"^\s*TITLE\s*:\s*(.+)$", body, re.M)
            title = m.group(1).strip() if m else ""
        elif name.startswith(("HOOK", "BLOCK", "FINAL")):
            out.append((name, re.sub(r"\[[^\]]*\]", " ", body).strip()))
    return title, out


def sentences(text):
    return [x.strip() for x in re.split(r"(?<=[.!?…])\s+", text) if x.strip()]


def words(text):
    return re.findall(r"[а-яёa-z0-9]+", text.lower())


def is_long(video_dir):
    """Структура обязательна для длинного ролика: есть паспорт или сценарий длиннее LONG_WORDS слов."""
    if os.path.exists(os.path.join(video_dir, PASSPORT)):
        return True
    p = os.path.join(video_dir, "script.txt")
    if not os.path.exists(p):
        return False
    _, secs = sections(open(p, encoding="utf-8").read())
    return sum(len(words(t)) for _, t in secs) >= LONG_WORDS


def template(items=None):
    items = items or checklist()
    return {
        "standard": 1,
        "questions": ["", "", "", "", ""],
        "promise": ["", "", ""],
        "climax": "",
        "skeleton": ["", "", "", "", "", ""],
        "hook_candidates": [""] * 10,
        "hook_voiced": ["", ""],
        "points": [{"block": "BLOCK 1", "rehook": "", "unpack": "story", "unpack_quote": "", "payoff_quote": "",
                    "emotion": ""}],
        "end_hook": "",
        "facts": {},
        "revision": {"words_before": 0, "words_after": 0},
        "approved": {"title": False, "hook": False, "script": False},
        "items": {it["id"]: {"how": ""} for it in items if it["kind"] == "decide"},
        "final_checks": {"viewer_watch": [], "distraction_test": "", "phone_audio": "", "outsider": ""},
    }


def _filled(x):
    return isinstance(x, str) and x.strip() != ""


def check(video_dir, final=False, items=None):
    """Список дыр (пусто — структура соблюдена). Каждая строка начинается с id правила."""
    items = items or checklist()
    err = []
    sp = os.path.join(video_dir, "script.txt")
    pp = os.path.join(video_dir, PASSPORT)
    if not os.path.exists(sp):
        return [f"нет {sp}"]
    if not os.path.exists(pp):
        return [f"нет {pp}: заготовка — python scripts/long_rules.py {video_dir} --template "
                "(правила — docs/long_knowledge/checklist.json)"]
    title, secs = sections(open(sp, encoding="utf-8").read())
    try:
        p = json.load(open(pp, encoding="utf-8"))
    except ValueError as e:
        return [f"{pp} не читается как JSON: {e}"]
    hook = " ".join(t for n, t in secs if n.startswith("HOOK"))
    blocks = [(n, t) for n, t in secs if n.startswith("BLOCK")]
    final_txt = " ".join(t for n, t in secs if n.startswith("FINAL"))
    spoken = " ".join(t for _, t in secs)

    # T1 название
    if not title:
        err.append("T1: нет названия — === METADATA === и строка TITLE: …")
    else:
        if len(title) > TITLE_MAX:
            err.append(f"T1: название {len(title)} знаков > {TITLE_MAX} — YouTube обрежет конец («{title}»)")
        if any(u in title.lower() for u in URGENCY):
            err.append(f"T1: «срочность» в названии — у нас запрет давления («{title}»)")
    # Q1 вопросы и обещание
    qs = [q for q in p.get("questions") or [] if _filled(q)]
    if len(qs) < 5:
        err.append(f"Q1: выписано вопросов зрителя {len(qs)} < 5 (все вопросы, которые рождает название)")
    promise = [x for x in p.get("promise") or [] if _filled(x)]
    if len(promise) != 3:
        err.append(f"H3: обещаний {len(promise)}, нужно ровно три конкретные вещи (passport.promise)")
    for x in promise:
        if norm(x) not in norm(hook):
            err.append(f"H3: обещание «{x}» не стоит в HOOK дословно")
    # Q2, Q4 кульминация и скелет
    cl = p.get("climax") or ""
    if not _filled(cl):
        err.append("Q2: нет одной кульминации (passport.climax)")
    elif len(words(cl)) > CLIMAX_WORDS:
        err.append(f"Q2: кульминация {len(words(cl))} слов > {CLIMAX_WORDS} — сжать в одну короткую фразу")
    sk = [x for x in p.get("skeleton") or [] if _filled(x)]
    if not SKELETON[0] <= len(sk) <= SKELETON[1]:
        err.append(f"Q4: скелет {len(sk)} продвижений, нужно {SKELETON[0]}–{SKELETON[1]}")
    # H1, H2 первая фраза и разговор
    first = (sentences(hook) or [""])[0]
    low = norm(hook)[:200]
    for w in WARMUP:
        if norm(w) in low:
            err.append(f"H1: разгон в начале («{w}») — тема и ставка в первой фразе, без «о канале»")
            break
    if not first:
        err.append("H1: нет секции HOOK")
    if "?" not in hook or not YOU.search(hook.lower()):
        err.append("H2: в хуке нет вопроса зрителю на «ты» — ролик должен стать разговором")
    # H4 варианты вступления
    if len([x for x in p.get("hook_candidates") or [] if _filled(x)]) < 10:
        err.append("H4: вариантов вступления меньше 10 (hook_candidates)")
    if len([x for x in p.get("hook_voiced") or [] if _filled(x)]) < 2:
        err.append("H4: озвучено и прослушано меньше двух вариантов вступления (hook_voiced)")
    # P1–P5 пункты
    if len(blocks) < 3:
        err.append(f"P1: пунктов (=== BLOCK …) {len(blocks)} < 3")
    pts = p.get("points") or []
    by_block = {norm(x.get("block")): x for x in pts}
    emos = set()
    for n, t in blocks:
        pt = by_block.get(norm(n)) or by_block.get(norm(n.split(":")[0]))
        if not pt:
            err.append(f"P2: у «{n}» нет записи в passport.points (rehook, unpack, unpack_quote, payoff_quote, emotion)")
            continue
        head = norm(" ".join(sentences(t)[:2]))
        if not _filled(pt.get("rehook")) or norm(pt["rehook"]) not in head:
            err.append(f"P2: «{n}» не начинается своим хуком (rehook дословно в первых двух предложениях)")
        un, pay, body = norm(pt.get("unpack_quote")), norm(pt.get("payoff_quote")), norm(t)
        if pt.get("unpack") not in ("story", "metaphor"):
            err.append(f"P3: «{n}»: unpack — story или metaphor")
        if not un or un not in body:
            err.append(f"P3: «{n}»: история или метафора (unpack_quote) не найдена в тексте блока")
        elif not pay or pay not in body:
            err.append(f"P3: «{n}»: вывод (payoff_quote) не найден в тексте блока")
        elif body.index(un) > body.index(pay):
            err.append(f"P3: «{n}»: вывод звучит раньше истории — ответ выплачен сразу, кривая уйдёт ступенькой")
        if "?" not in t:
            err.append(f"P4: в «{n}» нет вопроса зрителю")
        if _filled(pt.get("emotion")):
            emos.add(norm(pt["emotion"]))
    if blocks and len(emos) < EMOTIONS_MIN:
        err.append(f"P5: эмоций по пунктам {len(emos)} < {EMOTIONS_MIN} — волна, а не ровная линия")
    # E1 конец
    eh = p.get("end_hook") or ""
    if not final_txt:
        err.append("E1: нет секции FINAL")
    elif not _filled(eh) or norm(eh) not in norm(final_txt):
        err.append("E1: конец-хук (end_hook) не стоит в FINAL дословно")
    for g in GOODBYE:
        if norm(g) in norm(final_txt):
            err.append(f"E1: «{g}» в конце — конец должен вести дальше, а не прощаться")
    # R1 правка
    rv = p.get("revision") or {}
    before, after = rv.get("words_before") or 0, rv.get("words_after") or 0
    now = len(words(spoken))
    if not before or not after:
        err.append("R1: нет замера правки (revision.words_before / words_after)")
    else:
        if after > before * (1 - CUT_SHARE):
            err.append(f"R1: правка вырезала {100 * (1 - after / before):.0f} % < {100 * CUT_SHARE:.0f} %")
        if abs(now - after) > max(10, 0.03 * after):
            err.append(f"R1: words_after {after}, а в тексте сейчас {now} слов — замер не от этого текста")
    # R3 цифры
    facts = {str(k) for k in (p.get("facts") or {})}
    for num in sorted(set(re.findall(r"\d+(?:[.,]\d+)?", spoken))):
        if num not in facts:
            err.append(f"R3: у цифры «{num}» нет источника в passport.facts")
    # R4 человеческий текст
    for i, m in human_issues([t for _, t in secs]):
        err.append(f"R4: {secs[i][0]}: {m}")
    # A1 одобрение
    ap = p.get("approved") or {}
    for k in ("title", "hook", "script"):
        if ap.get(k) is not True:
            err.append(f"A1: владелец не одобрил {k} — до плана кадров, картинок и озвучки нельзя")
    # decide-пункты
    got = p.get("items") or {}
    for it in items:
        if it["kind"] != "decide":
            continue
        d = got.get(it["id"])
        if not isinstance(d, dict) or not (_filled(d.get("how")) or _filled(d.get("skip"))):
            err.append(f"{it['id']}: нет решения — {it['rule']}")
    # хук и надписи — как у нынешних рилсов, с раскадровки
    err += hook_build(video_dir)
    # F1–F4 проверки готового ролика
    if final:
        fc = p.get("final_checks") or {}
        if not [x for x in fc.get("viewer_watch") or [] if _filled(x)]:
            err.append("F1: нет пометок просмотра целиком как зритель (final_checks.viewer_watch)")
        for k, rid, what in (("distraction_test", "F2", "теста на отвлечение"),
                             ("phone_audio", "F3", "проверки звука с телефона без наушников"),
                             ("outsider", "F4", "показа вступления человеку не из ниши")):
            if not _filled(fc.get(k)):
                err.append(f"{rid}: нет {what} (final_checks.{k})")
    return err


# ── Хук длинного ролика — как у нынешних рилсов (владелец 04.11: «проверь, динамичный ли хук как в рилсах нынешних и
# имеются ли все sfx… субтитры не надо, но не забывай про все надписи поясняющие»). Действует с раскадровки
# (storyboard.json) для всех длинных роликов, кроме двух уже собранных (LEGACY): у L01/L02 влёт без удара и 5 звуков за
# первые 10 с — ниже эталона рилс 17. Пороги — те же, что у рилсов (reel_rules, правила 28–29), без своих чисел.
LEGACY = set()              # L01 перемонтируется по правилам 04.12 (владелец: «работай плотно с L01»), L02 — по 05.11
# Звук длинного ролика 04.12 (владелец по L01: «звуки ещё уменьшить, 1–2 на каждые 10 секунд… если звук вообще не
# подходит, лучше его не делать ради какого-то правила… свуши должны быть разными, никогда два одинаковых подряд»):
# в среднем не больше SFX_0412_MEAN_MAX на 10 с (и в хуке, и после), нижней планки и лимита тишины нет; два одинаковых
# звука подряд — ошибка. Кот-ведущий — только по смыслу: «не реже раза в 3 мин» снято. Ролики, собранные до 04.12,
# проверяются прежними порогами (OLD_SFX_0412) — владелец: «L02, L03 и L04 не трогай».
OLD_SFX_0412 = {"L04_ambicii"}   # L02, L03 переделываются по стандартам эталона L01 (владелец 05.12, 06.12)
SFX_0412_MEAN_MAX = 2.0
HOOK_PICTURE_EVERY_0412 = 5.0   # владелец 04.12: «в хуке… хотя бы 5 секунд уже должна точно другая картинка быть»
EST_WPS = 2.4               # темп L02 до озвучки (слов в секунду); после озвучки — время слов из alignment
LONG_SFX_PER_10S = 2.0      # звуков в длинном ролике — не меньше 2 в каждом куске 10 с (владелец 05.11 по L02: «звуков
LONG_SFX_WINDOW = 10.0      # 2–3 на каждые 10 с по смыслу», для всех длинных; 04.11 вечером было 3–4, утром — 4)
LONG_SFX_MEAN_MAX = 3.0     # и в среднем после хука не больше 3 на 10 с: кусок с важным событием может нести 4–5,
                            # тогда соседние тише; хук — по правилам рилса (≥ 5 разных, тишина ≤ 3,5 с)
SFX_MEAN_0411 = {"L03_vnimanie": 4.0}   # собран по правилу 04.11 (3–4 на 10 с, вышло 3,9); пересборка — уже по 2–3
LONG_SFX_GAP_MAX = 6.0      # после хука тишина без звуков не длиннее 6 с (L03 до правки: 4,6 звука на 10 с)
MANUAL_MONTAGE_SEC = 180    # первые 3 минуты — монтаж руками, без автоматики (владелец 04.11: «ручной у тебя будет на
                            # 3 минуты… собственноручно, по смыслу, без шаблонности и автоматики»); хук 40–60 с — как рилс
MANUAL_MAX_SHOT = 3.5       # план ручных минут после хука — не дольше нормы ролика (shots.MAX_VIEW_SEC)
VIDEO_HOOK_MIN_SEC = 40     # «видеохук» — весь HOOK, но не короче 40 с (владелец 04.11: «первые 40–60 секунд… как рилс»)
PICTURE_EVERY_SEC = 7.0     # новая картинка в видеохуке не реже раза в 7 с (рилс 17: 6 рисунков на 35 с)
VIDEO_HOOK_ACCENT_PER_10S = 2.5   # акцентов в видеохуке на 10 с (владелец 05.11 по L02: «побольше, но не сильно больше» —
                            # для всех длинных; рилс — 4, reel_rules.ACCENT_PER_10S; L02 до правки — 1,3)
VIDEO_HOOK_MEAN_SHOT = 2.2  # средний план видеохука (рилс 17 — 1,67 с; L02 в хуке — автоматика до 3,5 с)
HOOK_CAM_RE = re.compile(r"hook_cam\(\s*t\s*,\s*hit\s*=")


_WORD_TIMES = {}            # video_dir -> время слов фраз из alignment (после озвучки), для _word_t


def _phrase_times(video_dir, blocks):
    """Начало и длина каждой фразы: по alignment, если ролик озвучен, иначе оценка по словам (EST_WPS) и паузам."""
    try:
        from speech_timing import SpeechTiming
        st = SpeechTiming(video_dir)
        on = st.onsets(blocks)
        _WORD_TIMES[os.path.abspath(video_dir)] = st.word_times if on else None
    except Exception:
        on = None
    est, acc = [], 0.0
    for b in blocks:
        est.append(acc)
        acc += max(1, b["words"]) / EST_WPS + b.get("pause_after", 0.0)
    starts = [0.0] + list(on[1:]) if on else est
    ends = starts[1:] + [acc if not on else starts[-1] + max(1, blocks[-1]["words"]) / EST_WPS]
    return starts, ends


def _word_t(blocks, starts, ends, idx, at, wt=None):
    """Время момента в клипе картинки (фразы idx, с 0: своя и поглощённые absorb): секунды от начала клипа или слово
    (["слово", k] — k-е вхождение). Слово ищется тем же правилом, что у сборщика (words.occurrences: точное совпадение
    важнее начала слова) — иначе проверка ставит склейку на «вот-вот», а сборщик на «Вот». До озвучки — по месту слова
    во фразе. Нет слова — None."""
    import script_parser
    import words as wordmatch
    if isinstance(at, (int, float)):
        return starts[idx[0]] + float(at)
    stem, k = (at, 1) if isinstance(at, str) else (at[0], int(at[1]))
    if wt:                                   # ролик озвучен — настоящее время слова
        ws = [w for i in idx for w in (wt[i] if i < len(wt) else [])]
    else:
        ws = []
        for i in idx:
            tw = words(script_parser.strip_pipeline_only_tags(blocks[i]["text"]))
            ws += [{"word": w, "start": starts[i] + (ends[i] - starts[i]) * j / max(1, len(tw))} for j, w in enumerate(tw)]
    hits = wordmatch.occurrences(stem, ws)
    return hits[k - 1]["start"] if 0 < k <= len(hits) else None


def _video_hook_montage(video_dir, blocks, frames, starts, ends, hook_n, fx_path):
    """Видеохук длинного ролика спроектирован как рилс (владелец 04.11: «не просто слайд-шоу»). Зона — весь HOOK, но не
    короче VIDEO_HOOK_MIN_SEC. Пороги — рилсовые (reel_rules): план MIN_SHOT_SEC–MAX_SHOT_SEC, первая склейка ≤
    FIRST_CUT_SEC, акцентов ≥ VIDEO_HOOK_ACCENT_PER_10S на 10 с (мягче рилса) и ≥ ACCENT_KINDS_MIN видов."""
    from reel_rules import ACCENT_KINDS_MIN, FIRST_CUT_SEC, MAX_SHOT_SEC, MIN_SHOT_SEC
    err = []
    zone = max(ends[hook_n - 1] if hook_n else 0.0, VIDEO_HOOK_MIN_SEC)
    zn = [i for i in range(len(blocks)) if starts[i] < zone - 0.5]          # фразы видеохука (с 0)
    pic = [i for i in zn if {"new", "lib", "same", "plan", "anim"} & set(frames.get(str(i + 1)) or {})]   # своя картинка
    if not pic or pic[0] != 0:
        err.append("VIDEO-HOOK: у первой фразы нет своей картинки в раскадровке")
        return err
    need = int(zone // PICTURE_EVERY_SEC)
    if len(pic) < need:
        err.append(f"VIDEO-HOOK: картинок в видеохуке ({zone:.0f} с) {len(pic)} < {need} — новая картинка не реже раза в "
                   f"{PICTURE_EVERY_SEC:.0f} с, как в рилсе (рилс 17: 6 на 35 с)")
    ep = os.path.join(video_dir, "edit.json")
    edit = (json.load(open(ep, encoding="utf-8")).get("frames") or {}) if os.path.exists(ep) else {}
    cuts, acc, missing = [], [], False
    srcs = []                                  # (время, что на экране) — смена картинки (04.12: «раз в 5 с другая»)
    for n, i in enumerate(pic):
        nxt = pic[n + 1] if n + 1 < len(pic) else zn[-1] + 1
        sh = (edit.get(str(i + 1)) or {}).get("shots") or []
        if not sh:
            err.append(f"VIDEO-HOOK: картинка фразы {i + 1} без ручного монтажа (edit.json) — в видеохуке нет "
                       "автоматической раскладки, каждый план со смыслом и why, как в рилсе")
            missing = True
            continue
        for k, p in enumerate(sh):
            if not (p.get("why") or "").strip():
                err.append(f"VIDEO-HOOK: фраза {i + 1}, план {k + 1}: нет why — монтаж со смыслом, а не ради склейки")
            t = starts[i] if k == 0 else _word_t(blocks, starts, ends, list(range(i, nxt)), p.get("at", 0.0),
                                                    _WORD_TIMES.get(os.path.abspath(video_dir)))
            if t is None:
                err.append(f"VIDEO-HOOK: фраза {i + 1}, план {k + 1}: слова «{p.get('at')}» нет во фразе")
                continue
            cuts.append(t)
            srcs.append((t, p.get("pic") or ("stage", i, k) if p.get("stage") else p.get("pic") or ("phrase", i)))
            cuts += _stage_beats(p, blocks, starts, ends, list(range(i, nxt)), video_dir)
            if p.get("stage"):
                acc.append(("stage", t))
            for kind in ("punch", "shake", "spot", "whip", "parallax"):
                if p.get(kind):
                    acc.append((kind, t))
    if os.path.basename(os.path.normpath(video_dir)) not in OLD_SFX_0412 and srcs:
        ch = [t for k, (t, src) in enumerate(srcs) if k == 0 or src != srcs[k - 1][1]] + [zone]
        long_ = [(a, b) for a, b in zip(ch, ch[1:]) if b - a > HOOK_PICTURE_EVERY_0412 + 0.25]
        for a, b in long_:
            err.append(f"VIDEO-HOOK: с {a:.1f} с одна картинка {b - a:.1f} с > {HOOK_PICTURE_EVERY_0412:.0f} — владелец "
                       f"04.12: в хуке не реже раза в 5 с другая картинка (план \"pic\", сцена или новая фраза)")
    if (frames.get("1") or {}).get("anim"):
        acc.append(("anim", 0.0))
    for i in zn:
        v = frames.get(str(i + 1)) or {}
        for kind in ("key", "accent"):
            if v.get(kind):
                acc.append((kind, starts[i]))
    fx = (json.load(open(fx_path, encoding="utf-8")).get("phrases") or {}) if os.path.exists(fx_path) else {}
    for i in zn:
        v = fx.get(str(i + 1)) or {}
        acc += [("bold", starts[i])] * len(v.get("bold") or [])
        acc += [("hand", starts[i])] * len(v.get("hand") or [])
        if v.get("narrator"):
            acc.append(("narrator", starts[i]))
    cuts = sorted(set(round(c, 2) for c in cuts))
    if not missing and cuts:
        if len(cuts) > 1 and cuts[1] > FIRST_CUT_SEC + 0.02:
            err.append(f"VIDEO-HOOK: первая склейка на {cuts[1]:.1f} с > {FIRST_CUT_SEC} — «решают первые 1–2 секунды»")
        cuts = [c for c in cuts if c < zone]                 # за краем видеохука — обычный монтаж ролика
        plans = [(a, b - a) for a, b in zip(cuts, cuts[1:] + [min(zone, ends[zn[-1]])]) if b > a]
        for a, d in plans:
            if d > MAX_SHOT_SEC + 0.05:
                err.append(f"VIDEO-HOOK: план с {a:.1f} с идёт {d:.1f} с > {MAX_SHOT_SEC} — разрежьте вторым планом")
            elif d < MIN_SHOT_SEC - 0.05:
                err.append(f"VIDEO-HOOK: план с {a:.1f} с идёт {d:.2f} с < {MIN_SHOT_SEC} — не читается")
        if plans:
            mean = sum(d for _, d in plans) / len(plans)
            if mean > VIDEO_HOOK_MEAN_SHOT:
                err.append(f"VIDEO-HOOK: средний план {mean:.1f} с > {VIDEO_HOOK_MEAN_SHOT} (рилс 17 — 1,67 с) — больше смен плана")
    rate = len(acc) / zone * 10
    if rate < VIDEO_HOOK_ACCENT_PER_10S:
        err.append(f"VIDEO-HOOK: акцентов {len(acc)} за {zone:.0f} с — {rate:.1f} на 10 с < {VIDEO_HOOK_ACCENT_PER_10S}: удар-наезд, "
                   "тряска, прожектор, хлёст, жирный текст, мысль карандашом, котик-ведущий — на смысловых словах")
    kinds = {k for k, _ in acc}
    if len(kinds) < ACCENT_KINDS_MIN:
        err.append(f"VIDEO-HOOK: видов акцентов {len(kinds)} ({', '.join(sorted(kinds)) or 'нет'}) < {ACCENT_KINDS_MIN}")
    return err


def _manual_minutes(video_dir, blocks, frames, starts, ends):
    """Каждая картинка, которая начинается в первые MANUAL_MONTAGE_SEC, смонтирована руками в edit.json (у плана why);
    планы не дольше MANUAL_MAX_SHOT (в хуке строже — _video_hook_montage)."""
    err = []
    ep = os.path.join(video_dir, "edit.json")
    edit = (json.load(open(ep, encoding="utf-8")).get("frames") or {}) if os.path.exists(ep) else {}
    pic = [i for i in range(len(blocks)) if {"new", "lib", "same", "plan", "anim"} & set(frames.get(str(i + 1)) or {})]
    for n, i in enumerate(pic):
        if starts[i] >= MANUAL_MONTAGE_SEC:
            break
        nxt = pic[n + 1] if n + 1 < len(pic) else len(blocks)
        f_end = starts[nxt] if nxt < len(blocks) else ends[-1]
        sh = (edit.get(str(i + 1)) or {}).get("shots") or []
        if not sh:
            err.append(f"MANUAL: картинка фразы {i + 1} ({int(starts[i] // 60)}:{int(starts[i] % 60):02d}) без ручного монтажа — "
                       f"первые {MANUAL_MONTAGE_SEC // 60} минуты монтируются руками (edit.json, why у каждого плана)")
            continue
        ts = []
        for k, p in enumerate(sh):
            if not (p.get("why") or "").strip():
                err.append(f"MANUAL: фраза {i + 1}, план {k + 1}: нет why")
            t = starts[i] if k == 0 else _word_t(blocks, starts, ends, list(range(i, nxt)), p.get("at", 0.0),
                                                    _WORD_TIMES.get(os.path.abspath(video_dir)))
            if t is None:
                err.append(f"MANUAL: фраза {i + 1}, план {k + 1}: слова «{p.get('at')}» нет в клипе картинки")
                continue
            ts.append(t)
            ts += _stage_beats(p, blocks, starts, ends, list(range(i, nxt)), video_dir)
        ts = sorted(ts) + [f_end]
        for a, b in zip(ts, ts[1:]):
            if b - a > MANUAL_MAX_SHOT + 0.3 and a < MANUAL_MONTAGE_SEC:
                err.append(f"MANUAL: план с {int(a // 60)}:{a % 60:04.1f} идёт {b - a:.1f} с > {MANUAL_MAX_SHOT} — вторым планом по смыслу")
    return err


def _stage_beats(p, blocks, starts, ends, idx, video_dir):
    """Моменты внутри сцены на бумаге (появление элемента, сдвиг карточки) — для темпа они как склейки: сцена с тремя
    событиями за 4 с не «план 4 с»."""
    sp = p.get("stage")
    if not sp:
        return []
    els = sp.get("items") or sp.get("cards") or []
    extra = []
    if sp.get("type") == "draw":                     # рисунок тушью: элементы и события на своих словах (long_draw)
        import long_draw
        els = long_draw._elements(sp)
        extra = [sp.get("fill_at"), sp.get("tip_at"), sp.get("loop_at"), sp.get("at")] + \
                [e.get("check_at") for e in els]
    out = []
    for at in [e.get("at") for e in els] + [sp.get("focus_at"), sp.get("overview_at")] + extra:
        if at:
            t = _shot_t(video_dir, blocks, starts, ends, idx, at)     # тем же поиском слова, что у сборщика
            if t is not None:
                out.append(t)
    return out


TEXT_WHY_RE = re.compile(r"влета|на экран|появля|надпис|строк[аиуе]|подпис|пишется|дописан", re.I)
CUT_WHY_RE = re.compile(r"склейк|смена плана|новая картинка|переход на|влёт картинки", re.I)
GENERIC_WHY_RE = re.compile(r"\W*(общий|средний|крупный|ещё один|другой)?\s*(план|кадр)\W*|\W*смена плана\W*|\W*склейка\W*",
                            re.I)


def edit_sounds(video_dir, blocks, frames, starts, ends):
    _TRANSITION_SOUND_T[os.path.abspath(video_dir)] = []     # заново на каждый проход (аудит 05.12: копилось в процессе)
    return _edit_sounds(video_dir, blocks, frames, starts, ends)


def _edit_sounds(video_dir, blocks, frames, starts, ends):
    """[(время, фраза, звук)] звуков склеек: план монтажа с "sound" — на начале своего плана (первый — на начале
    картинки), тем же поиском слова, что у сборщика."""
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    import long_edit
    edit = json.load(open(ep, encoding="utf-8")).get("frames") or {}
    wt = _WORD_TIMES.get(os.path.abspath(video_dir))
    pic = [i for i in range(len(blocks)) if {"new", "lib", "same", "plan", "anim"} & set(frames.get(str(i + 1)) or {})]
    out = []
    for n, i in enumerate(pic):
        nxt = pic[n + 1] if n + 1 < len(pic) else len(blocks)
        ws = [dict(word=w["word"], start=w["start"] - starts[i]) for k in range(i, nxt) for w in wt[k]] if wt else None
        for k, p in enumerate((edit.get(str(i + 1)) or {}).get("shots") or []):
            sp = p.get("stage")
            if sp and ws is not None:                     # появления и сдвиги сцены на бумаге — на своих словах
                els = sp.get("items") or sp.get("cards") or []
                marks = [(e.get("at"), e.get("sound")) for e in els] + [(sp.get("focus_at"), sp.get("focus_sound"))]
                if sp.get("type") == "draw":          # рисунок тушью: звуки элементов и событий (long_draw.sounds)
                    import long_draw
                    marks = [(e.get("at"), e.get("sound")) for e in long_draw._elements(sp)] + \
                            [(q.get("at"), q.get("sound")) for c in sp.get("curves") or [] for q in c.get("points") or []] + \
                            [(sp.get(f"{x}_at"), sp.get(f"{x}_sound")) for x in ("fill", "tip", "loop")] + \
                            ([(sp.get("at"), sp.get("sound"))] if sp.get("kind") in ("pie", "timer") else [])
                if sp.get("type") == "board":         # доска: звук на каждом переезде камеры (long_board.sounds)
                    marks = [(c.get("at"), c.get("sound", "fast_whoosh")) for c in els[1:]] + \
                            [(sp.get("overview_at"), sp.get("overview_sound", "swoosh_deep"))]
                # 09.12, владелец: «звуки на каждом событии инфографики» — тихие щелчки и удары инфографики с котом
                # и карточек исследования в лимит «≤ 2 на 10 с» не идут, как звуки переходов
                infx = sp.get("type") == "draw" and (sp.get("presenter") or sp.get("pop") or sp.get("kind") == "study")
                for at, snd in marks:
                    if at and snd:
                        try:
                            tt = starts[i] + long_edit.word_time(at, ws)
                            out.append((tt, i, snd))
                            if infx:
                                _TRANSITION_SOUND_T.setdefault(os.path.abspath(video_dir), []).append(round(tt, 3))
                        except ValueError:
                            pass
            if not p.get("sound"):
                continue
            if k == 0:
                t = starts[i]
            elif ws is not None:
                try:
                    t = starts[i] + long_edit.word_time(p.get("at", 0.0), ws)
                except ValueError:
                    continue
            else:
                t = _word_t(blocks, starts, ends, list(range(i, nxt)), p.get("at", 0.0))
            if t is not None:
                out.append((t, i, p["sound"]))
                if p.get("transition") or p.get("whip") or p.get("tear"):   # звук перехода — всегда (владелец 04.12)
                    _TRANSITION_SOUND_T.setdefault(os.path.abspath(video_dir), []).append(round(t, 3))
    return out


_TRANSITION_SOUND_T = {}
# 04.12, владелец по L01: приёмы (рисунок тушью, сцена на бумаге, переход на оба кадра, рваная бумага, шкала) — «не по
# количеству… равномерно по всему ролику… в хуке вообще не было никаких переходов… первая минута слишком скучно».
# Не планка числа, а предел пустоты: дольше этого без приёма — дыра (в хуке строже, там решают секунды).
TECH_GAP_HOOK = 12.0
TECH_GAP_BODY = 30.0


def technique_gaps(video_dir, blocks, frames, starts, ends, hook_end):
    """TECH-GAP: участки без единого приёма монтажа длиннее TECH_GAP_HOOK в хуке и TECH_GAP_BODY после него."""
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    import long_edit
    edit = json.load(open(ep, encoding="utf-8")).get("frames") or {}
    wt = _WORD_TIMES.get(os.path.abspath(video_dir))
    pic = [i for i in range(len(blocks)) if {"new", "lib", "same", "plan", "anim"} & set(frames.get(str(i + 1)) or {})]
    marks = []
    for n, i in enumerate(pic):
        nxt = pic[n + 1] if n + 1 < len(pic) else len(blocks)
        ws = [dict(word=w["word"], start=w["start"] - starts[i]) for k in range(i, nxt) for w in wt[k]] if wt else None
        for k, p in enumerate((edit.get(str(i + 1)) or {}).get("shots") or []):
            if not (p.get("stage") or p.get("transition") or p.get("tear") or p.get("overlay")):
                continue
            if k == 0:
                marks.append(starts[i])
            elif ws is not None:
                try:
                    marks.append(starts[i] + long_edit.word_time(p.get("at", 0.0), ws))
                except ValueError:
                    pass
    total = ends[-1] if ends else 0.0
    pts = sorted([0.0] + marks + [total])
    err = []
    for a, b in zip(pts, pts[1:]):
        lim = TECH_GAP_HOOK if a < hook_end else TECH_GAP_BODY
        if b - a > lim + 1e-6:
            err.append(f"TECH-GAP: с {int(a // 60)}:{a % 60:04.1f} {b - a:.0f} с без единого приёма (рисунок тушью, сцена, "
                       f"переход, рваная бумага, шкала) > {lim:.0f} с — владелец 04.12: равномерно по всему ролику, по "
                       f"смыслу; найти здесь то, что текст просит показать (long_draw_plan) или поворот мысли для перехода")
    return err


# 07.12, владелец: «картинка должна меняться… сама картинка… не позже чем 4 секунды», потом: «после хука максимум 6 с
# на новую картинку… если эта новая картинка — таблица или что-то нарисованное кодом, то считается за новую картинку».
# Новая картинка — другая картинка фразы, план "pic", сцена на бумаге (stage: рисунок тушью, стикеры, карточки, доска)
# и возврат с неё. Ракурс той же картинки — не новая. L01 и L02 сданы до правила и не меняются.
PICTURE_HOOK_0712 = 4.0
PICTURE_BODY_0712 = 6.0
PICTURE_0712_SKIP = {"L01_potom", "L02_otvlechenie"}


def picture_gap_errors(changes, hook_end, total):
    """Ошибки PICTURE-GAP по моментам смены картинки (секунды): в хуке дольше PICTURE_HOOK_0712, после —
    PICTURE_BODY_0712. Отдельно от разметки, чтобы проверять тестом."""
    pts = sorted(set([0.0] + [t for t in changes if 0.0 < t < total] + [total]))
    err = []
    for a, b in zip(pts, pts[1:]):
        lim = PICTURE_HOOK_0712 if a < hook_end else PICTURE_BODY_0712
        if b - a > lim + 0.05:
            err.append(f"PICTURE-GAP: с {int(a // 60)}:{a % 60:04.1f} одна картинка {b - a:.1f} с > {lim:.0f} с — владелец "
                       f"07.12: в хуке новая картинка не позже {PICTURE_HOOK_0712:.0f} с, после — не позже "
                       f"{PICTURE_BODY_0712:.0f} с (другая картинка, план \"pic\", рисунок тушью или сцена)")
    return err


def picture_gaps(video_dir, blocks, frames, starts, ends, hook_end):
    """PICTURE-GAP по ручному монтажу (edit.json): где одна и та же картинка стоит дольше предела."""
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    import long_edit
    edit = json.load(open(ep, encoding="utf-8")).get("frames") or {}
    wt = _WORD_TIMES.get(os.path.abspath(video_dir))
    pic = [i for i in range(len(blocks)) if {"new", "lib", "same", "plan", "anim"} & set(frames.get(str(i + 1)) or {})]
    seq = []
    for n, i in enumerate(pic):
        nxt = pic[n + 1] if n + 1 < len(pic) else len(blocks)
        ws = [dict(word=w["word"], start=w["start"] - starts[i]) for k in range(i, nxt) for w in wt[k]] if wt else None
        shots = (edit.get(str(i + 1)) or {}).get("shots") or [{}]
        for k, p in enumerate(shots):
            if k == 0:
                t = starts[i]
            elif ws is None:
                continue
            else:
                try:
                    t = starts[i] + long_edit.word_time(p.get("at", 0.0), ws)
                except ValueError:
                    continue
            src = p.get("pic") or (("stage", i, k) if p.get("stage") else ("phrase", i))
            seq.append((t, src))
    seq.sort(key=lambda x: x[0])
    changes = [t for k, (t, src) in enumerate(seq) if k == 0 or src != seq[k - 1][1]]
    return picture_gap_errors(changes, hook_end, ends[-1] if ends else 0.0)


def motion_events(video_dir, blocks, frames, starts, ends):
    """Моменты движения на экране по ручному монтажу (edit.json): начало картинки, склейки планов, появления и сдвиги
    сцены на бумаге — тем же поиском слова, что у сборщика. Картинки без ручного монтажа — None (их склейки выбирает
    сборщик, до сборки их нет)."""
    ep = os.path.join(video_dir, "edit.json")
    edit = (json.load(open(ep, encoding="utf-8")).get("frames") or {}) if os.path.exists(ep) else {}
    pic = [i for i in range(len(blocks)) if {"new", "lib", "same", "plan", "anim"} & set(frames.get(str(i + 1)) or {})]
    out = []
    for n, i in enumerate(pic):
        nxt = pic[n + 1] if n + 1 < len(pic) else len(blocks)
        shots = (edit.get(str(i + 1)) or {}).get("shots")
        if not shots or (frames.get(str(i + 1)) or {}).get("anim"):   # сцена движения: рисунок движется сам, свист
            out.append((i, nxt, None))                                  # на её событии законен (рилсы так же)
            continue
        idx = list(range(i, nxt))
        ts = [starts[i]]
        for k, p in enumerate(shots):
            if k:
                t = _shot_t(video_dir, blocks, starts, ends, idx, p.get("at", 0.0))
                if t is not None:
                    ts.append(t)
            ts += _stage_beats(p, blocks, starts, ends, idx, video_dir)
        out.append((i, nxt, ts))
    return out


def _shot_t(video_dir, blocks, starts, ends, idx, at):
    """Время плана тем же поиском слова, что у сборщика (long_edit.word_time: сначала слово целиком, потом начало)."""
    wt = _WORD_TIMES.get(os.path.abspath(video_dir))
    if wt:
        import long_edit
        ws = [dict(word=w["word"], start=w["start"] - starts[idx[0]]) for k in idx for w in wt[k]]
        try:
            return starts[idx[0]] + long_edit.word_time(at, ws)
        except ValueError:
            return None
    return _word_t(blocks, starts, ends, idx, at)


def motion_sounds(video_dir, blocks, frames, starts, ends, motion):
    """Свист из sfx.json — только на движении (long_sfx.MOTION_SOUNDS): не дальше MOTION_SNAP_SEC от склейки или
    появления элемента сцены (сборщик ставит его ровно на их кадр). Свист в пустоту — ошибка: звук движения у события
    (план edit.json, элемент сцены, надпись fx.json "sound") или звук смысла на слове."""
    err = []
    spans = motion_events(video_dir, blocks, frames, starts, ends)
    for t, i, e in motion:
        span = next((s for s in spans if s[0] <= i < s[1]), None)
        if span is None or span[2] is None:
            continue
        d = min(abs(t - m) for m in span[2])
        if d > MOTION_SNAP_SEC + 1e-6:
            err.append(f"SFX: свист «{e['name']}» во фразе {i + 1} на «{e['word']}» ({e.get('why')}) — в {d:.2f} с от "
                       f"ближайшего движения на экране: звук движения ставится у самого события (план edit.json "
                       f"\"sound\", элемент сцены, надпись fx.json \"sound\") или меняется на звук смысла")
    return err


def text_sounds(video_dir, blocks, starts, ends):
    """[(время, фраза, звук)] звуков надписей fx.json ("sound" у bold/hand, у подписи — с приставкой «hand:»): на слове
    надписи, строка кота-ведущего —
    не раньше, чем он сел (long_fx.bold_after_narrator; точное время ставит сборщик по отрисовке)."""
    fp = os.path.join(video_dir, "fx.json")
    if not os.path.exists(fp):
        return []
    import long_fx
    ready = long_fx.ENTER_SEC + long_fx.GROW_SEC + long_fx.SETTLE_SEC + long_fx.BOLD_AFTER_NARRATOR
    out = []
    for n, v in (json.load(open(fp, encoding="utf-8")).get("phrases") or {}).items():
        i = int(n) - 1
        if not 0 <= i < len(blocks):
            continue
        for kind in ("bold", "hand"):
            for e in v.get(kind) or []:
                if not e.get("sound"):
                    continue
                t = _shot_t(video_dir, blocks, starts, ends, [i], e["word"]) if e.get("word") else None
                t = starts[i] + 0.3 if t is None else t
                if kind == "bold" and v.get("narrator"):
                    t = max(t, starts[i] + ready)
                out.append((t, i, ("hand:" if kind == "hand" else "") + e["sound"]))
    return out


def stage_checks(video_dir):
    """Сцены на бумаге (edit.json "stage", long_stage): вид items (1–3 вырезки) или cards (ровно две карточки), у
    вырезки — рамка box или многоугольник poly, исходник существует, подпись — до трёх слов."""
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    import long_stage
    err = []
    for n, v in (json.load(open(ep, encoding="utf-8")).get("frames") or {}).items():
        for k, p in enumerate(v.get("shots") or [], 1):
            if p.get("tear") and k == 1:
                err.append(f"TEAR: фраза {n}, план 1 — рваная бумага рвёт кадр прошлого плана той же картинки; на "
                           f"первом плане его нет (он в чужом клипе) — поставить на следующий план")
            if p.get("tear") and not p.get("sound"):
                err.append(f"TEAR: фраза {n}, план {k} — разрыв бумаги без звука: у плана нужен \"sound\" (движение)")
            sp = p.get("stage")
            if not sp:
                continue
            where = f"STAGE: фраза {n}, план {k}"
            kind = sp.get("type")
            if kind == "draw":                        # рисунок-объяснялка тушью — draw_checks (нужен текст фраз)
                continue
            if kind == "board":                       # доска расследования (long_board)
                cards = sp.get("cards") or []
                if not 2 <= len(cards) <= 5:
                    err.append(f"{where}: на доске {len(cards)} карточек — от двух до пяти (цепочка, а не стена)")
                for j, c in enumerate(cards):
                    if j and not c.get("at"):
                        err.append(f"{where}: карточка {j + 1} без слова at — камера приходит на неё на слове")
                    if len((c.get("caption") or "").split()) > 5:
                        err.append(f"{where}: подпись карточки «{c['caption']}» длиннее пяти слов")
                    if len(((c.get("note") or {}).get("lines")) or []) > 3:
                        err.append(f"{where}: на стикере карточки {j + 1} больше трёх строк")
                    src = c.get("src") or ""
                    if src.startswith("lib:") and not os.path.exists(long_stage.resolve_src(src, video_dir)):
                        err.append(f"{where}: в библиотеке нет {src[4:]}")
                continue
            els = sp.get("items") if kind == "items" else sp.get("cards") if kind == "cards" else None
            if els is None:
                err.append(f"{where}: вид сцены «{kind}» — items (вырезки), cards (две карточки) или board (доска)")
                continue
            if kind == "items" and not 1 <= len(els) <= 3:
                err.append(f"{where}: вырезок {len(els)} — от одной до трёх, иначе мелко и не читается")
            if kind == "cards" and len(els) != 2:
                err.append(f"{where}: карточек {len(els)} — ровно две (сравнение, одна уезжает, другая на весь экран)")
            for e in els:
                src = e.get("src") or ""
                if kind == "items" and not (e.get("box") or e.get("poly")):
                    err.append(f"{where}: у вырезки {src} нет рамки box или многоугольника poly")
                if src.startswith("lib:") and not os.path.exists(long_stage.resolve_src(src, video_dir)):
                    err.append(f"{where}: в библиотеке нет {src[4:]}")
                if len((e.get("label") or "").split()) > 3:
                    err.append(f"{where}: подпись «{e['label']}» длиннее трёх слов")
    return err


def _has_word(text, at):
    """Слово at (или ["слово", k] — k-е вхождение) есть в тексте — тем же сравнением слов, что у сборщика."""
    import words as wordmatch
    w, k = (at[0], int(at[1])) if isinstance(at, list) else (at, 1)
    toks = [{"word": t} for t in text.split()]
    return len(list(wordmatch.occurrences(w, toks))) >= k


def draw_checks(video_dir, blocks):
    """04.12, владелец: рисованные приёмы (long_draw, long_joints) — только по смыслу, «не использовать просто так где
    угодно батарейку, если ничего не сказано о том, что именно этим надо показать». Кодом:
      DRAW      — форма сцены (long_draw.check) и смысл: в тексте фраз картинки звучит то, что рисунок показывает
                  (long_draw.MEANING); один и тот же вид рисунка не идёт двумя сценами подряд;
      OVERLAY   — шкала поверх рисунка: why, рамка, удары на словах, «убывает/растёт» звучит в тексте;
      JOINT     — переходы на оба кадра: why по смыслу, со своим звуком, два одинаковых подряд — нельзя."""
    import long_draw
    import long_joints
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    frames = json.load(open(ep, encoding="utf-8")).get("frames") or {}
    keys = sorted(int(n) for n in frames)
    err, draws, joints = [], [], []
    # монтаж нового набора (переходы на оба кадра): у любого перехода, и у хлёста, свой звук (владелец 04.12)
    new_kit = any((p.get("transition") or {}).get("kind") in long_joints.KINDS
                  for v in frames.values() for p in v.get("shots") or [])
    for j, n in enumerate(keys):
        nxt = keys[j + 1] if j + 1 < len(keys) else len(blocks) + 1
        text = " ".join(blocks[i - 1]["text"] for i in range(n, nxt) if 0 < i <= len(blocks))
        for k, p in enumerate(frames[str(n)].get("shots") or [], 1):
            where = f"фраза {n}, план {k}"
            sp = p.get("stage") or {}
            if sp.get("type") == "draw":
                for e in long_draw.check(sp):
                    err.append(f"DRAW: {where}: {e}")
                for w in long_draw.words_of(sp):           # слово не нашлось — сборка упала бы трейсбэком (аудит 05.12)
                    if not _has_word(text, w):
                        err.append(f"DRAW: {where}: слова «{w}» нет в тексте картинки — элемент встаёт на слове")
                kd = sp.get("kind")
                if kd in long_draw.MEANING and not long_draw.meaning_ok(kd, text):
                    err.append(f"DRAW: {where}: рисунок «{kd}» не по смыслу — в тексте картинки не звучит "
                               f"{long_draw.MEANING[kd][1]}; без этого рисунок ставить нельзя (владелец 04.12)")
                if sp.get("enter") is not False:           # 07.12: продолжение того же листа в следующем плане — не повтор
                    # 10.12: титул статьи и её строки крупно — одна цепочка исследования, а не тот же рисунок дважды
                    draws.append((n, k, kd + (":" + sp.get("view", "card") if kd == "quote" else "")))
            ov = p.get("overlay")
            if ov:
                if ov.get("kind") != "meter":
                    err.append(f"OVERLAY: {where}: вид слоя «{ov.get('kind')}» — пока только meter")
                if len((ov.get("why") or "").split()) < 3:
                    err.append(f"OVERLAY: {where}: нет why по смыслу")
                if not (isinstance(ov.get("box"), list) and len(ov["box"]) == 4):
                    err.append(f"OVERLAY: {where}: нужна рамка box [x0, y0, x1, y1] на экране 1920×1080")
                if not ov.get("hits"):
                    err.append(f"OVERLAY: {where}: у шкалы нет ударов hits — слов, на которых она меняется")
                for w in list(ov.get("hits") or []) + ([ov["at"]] if ov.get("at") else []):
                    if not _has_word(text, w):
                        err.append(f"OVERLAY: {where}: слова «{w}» нет в тексте картинки")
                st = ov.get("steps")
                if st is not None and (len(st) != len(ov.get("hits") or []) or any(b > a for a, b in zip(st, st[1:]))):
                    err.append(f"OVERLAY: {where}: steps — по одному на удар и по убыванию (иначе шкала прыгает назад)")
                if not re.search(r"меньше|слабе|уход|тает|убыва|сниж|пропа|растёт|растет|сильнее|больше|кажд", text.lower()):
                    err.append(f"OVERLAY: {where}: шкала не по смыслу — в тексте не звучит, что что-то убывает или растёт")
            for e in p.get("fx") or []:                    # 05.12: приёмы пачек владельца на кадре (long_polish)
                import long_polish
                err += [f"FX: {where}: {x}" for x in long_polish.fx_check(e)]
                if e.get("at") is not None and isinstance(e.get("at"), str) and not _has_word(text, e["at"]):
                    err.append(f"FX: {where}: слова «{e['at']}» нет в тексте картинки — приём встаёт на слове")
                kd = e.get("kind")
                if kd in long_polish.FX_MEANING and not re.search(long_polish.FX_MEANING[kd][0], text.lower()):
                    err.append(f"FX: {where}: приём «{kd}» не по смыслу — в тексте не звучит {long_polish.FX_MEANING[kd][1]}")
            if new_kit and (p.get("whip") or (p.get("transition") or {}).get("kind") in ("move", "through")) \
                    and not p.get("sound"):
                err.append(f"JOINT: {where}: переход без звука — на переходе звук есть всегда (владелец 04.12)")
            tr = p.get("transition") or {}
            if tr.get("kind") in long_joints.KINDS:
                joints.append((n, k, tr["kind"] + (":" + tr.get("dir", "left") if tr["kind"] == "push" else "")))
                fast = float(tr.get("sec") or 9) <= FAST_JOINT_SEC   # 10.12: быстрый переход — звук по смыслу, не всегда
                if not p.get("sound") and not fast:
                    err.append(f"JOINT: {where}: переход «{tr['kind']}» — движение, ему нужен свой \"sound\" у плана")
                if p.get("whip") or p.get("tear"):
                    err.append(f"JOINT: {where}: переход «{tr['kind']}» вместе с whip/tear — один переход на стык")
    for a, b in zip(draws, draws[1:]):
        if a[2] == b[2] and (a[0], a[1] + 1) == (b[0], b[1]):
            err.append(f"DRAW: фраза {b[0]}, план {b[1]}: тот же рисунок «{b[2]}» второй сценой подряд")
    for i in long_joints.same_in_a_row([j[2] for j in joints]):
        err.append(f"JOINT: фраза {joints[i][0]}, план {joints[i][1]}: переход «{joints[i][2]}» второй раз подряд — "
                   f"переходы разные (владелец 04.12)")
    return err


# 11.12, владелец: «всегда по смыслу… ничего автоматически, всё вручную… ничего нельзя терять: если L01 объективно в
# чём-то силён, всё следующее должно быть не слабее». Код ловит следы автоматики и потери против эталона L01 (05.12:
# 34 рисунка тушью 20 видов на 6,8 мин, 24 перехода 11 видов, у каждого свой смысл).
MANUAL_SKIP = {"L01_potom", "L02_otvlechenie", "L04_ambicii"}     # сданы до правила
TEMPLATE_WHY_MAX = 5          # одно и то же начало why (3 слова) у переходов — не больше 5 раз: дальше это шаблон
JOINT_KIND_SHARE_MAX = 0.4    # один вид перехода (толчок в любую сторону — один вид) — не больше 40 % переходов
ETALON_DRAW_KINDS, ETALON_MIN = 20, 6.8
DRAW_KINDS_SHARE = 0.75       # видов рисунков тушью не меньше 75 % эталона на ту же длину


def manual_strength(video_dir, total):
    """MANUAL / STRENGTH (владелец 11.12): следы автоматики (одинаковые why переходов), один вид перехода на большей
    части стыков, видов рисунков тушью меньше эталона L01 на ту же длину."""
    if os.path.basename(os.path.normpath(video_dir)) in MANUAL_SKIP:
        return []
    import collections
    import long_joints
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    edit = json.load(open(ep, encoding="utf-8")).get("frames") or {}
    shots = [p for v in edit.values() for p in (v.get("shots") or [])]
    joints = [p["transition"] for p in shots if (p.get("transition") or {}).get("kind") in long_joints.KINDS]
    err = []
    pref = collections.Counter(" ".join((t.get("why") or "").lower().split()[:3]) for t in joints)
    for w, n in pref.items():
        if w and n > TEMPLATE_WHY_MAX:
            err.append(f"MANUAL: у {n} переходов why начинается одинаково («{w}…») — это шаблон, а не смысл стыка; "
                       f"владелец 11.12: «ничего не должно быть автоматически, всё вручную» — каждый переход и его вид "
                       f"выбрать по тому, что продолжается через склейку")
    kinds = collections.Counter(t["kind"] for t in joints)
    if len(joints) >= 10:
        k, n = kinds.most_common(1)[0]
        if n/len(joints) > JOINT_KIND_SHARE_MAX:
            err.append(f"STRENGTH: переход «{k}» — {n} из {len(joints)} ({n/len(joints):.0%}) > {JOINT_KIND_SHARE_MAX:.0%}; "
                       f"у эталона L01 11 видов, каждый по смыслу — владелец 11.12: «ничего нельзя терять»")
    import long_draw
    for v_ in edit.values():
        for p in v_.get("shots") or []:
            sp = p.get("stage") or {}
            if sp.get("type") == "draw" and long_draw.needs_headline(sp) and not sp.get("headline"):
                err.append(f"STRENGTH: рисунок «{sp.get('kind')}» на «{p.get('at')}» без строки-пояснения сверху "
                           f"(\"headline\": {{\"text\", \"at\"}}) — владелец 11.12: «не просто бессмысленный рисунок», "
                           f"как у конкурента: над рисунком жирная надпись, зачем он")
    dk = {(p["stage"].get("kind") or p["stage"].get("type")) for p in shots if p.get("stage")}
    need = int(round(DRAW_KINDS_SHARE*ETALON_DRAW_KINDS*total/60/ETALON_MIN))
    if total > 120 and len(dk) < need:
        err.append(f"STRENGTH: видов рисунков и сцен {len(dk)} ({', '.join(sorted(dk))}) < {need} — у эталона L01 "
                   f"{ETALON_DRAW_KINDS} видов на {ETALON_MIN} мин; подобрать по смыслу фраз (long_draw_plan, long_polish), "
                   f"красиво и с деталями, как у конкурента (владелец 11.12)")
    return err


def riser_from_zero(peaks_named):
    """RISER (владелец 04.12 и 11.12: «райзер… ни в коем случае не должен быть обрезан… поставлен прям на 0 секунду,
    сразу, а не на 5 секунде»): первый райзер ролика начинается с 0 с и звучит целиком — его пик (время в отчёте) не
    позже собственной длины до пика, иначе начало звука уехало от нуля."""
    import reel
    rs = sorted(t for t, n in peaks_named if n == "riser")
    if not rs:
        return ["RISER: в ролике нет райзера на 0 с — интрига хука с первого кадра (владелец 11.12)"]
    peak = reel.SFX["riser"][1]
    if rs[0] - peak > 0.05:
        return [f"RISER: первый райзер начинается на {rs[0] - peak:.2f} с, а не с 0 с — владелец 11.12: «прям на 0 секунду, "
                f"сразу… и не обрезан»; ставить на план или слово раньше {peak:.2f} с (long_sfx.track кладёт его целиком с 0 с)"]
    return []


FAST_JOINT_SEC = 0.35     # 10.12, владелец по образцу: почти каждая смена картинки — быстрый переход 0,2–0,33 с; звук
#                           на каждом был бы шумом — у быстрого перехода звук по смыслу (поворот мысли), не обязателен


def head_cuts(video_dir):
    """Ручной план (edit.json) не режет голову героя: она в окне целиком или вне его, как у автоматических планов
    (shots.make_view_ok: краешек до HEAD_SLIVER); макро морды — если голова занимает пол-окна и больше. L02 05.11:
    десять ручных окон резали коту глаза и уши у края кадра, а код ручные окна на это не смотрел. Рамка головы —
    роль hero_head судьи в media_plan/frames_report.json, окно [cx, cy, w] 16:9 — в пикселях того же рисунка."""
    from shots import DETAIL_TIGHT_FILL, HEAD_SLIVER
    ep, rp = os.path.join(video_dir, "edit.json"), os.path.join(video_dir, "media_plan", "frames_report.json")
    if not (os.path.exists(ep) and os.path.exists(rp)):
        return []
    heads = {r["index"] + 1: [o["box"] for o in (r.get("objects") or []) if o.get("role") == "hero_head" and o.get("box")]
             for r in json.load(open(rp, encoding="utf-8")).get("frames", [])}
    err = []
    ed = json.load(open(ep, encoding="utf-8"))
    pic_heads = ed.get("pic_heads") or {}          # 04.12: рамки головы на картинках планов "pic" (её пиксели)
    for n, v in (ed.get("frames") or {}).items():
        for k, p in enumerate(v.get("shots") or []):
            for key in ("win", "to"):
                w = p.get(key)
                if not w or p.get("stage"):
                    continue
                cx, cy, ww = w; hh = ww*9/16
                x0, y0, x1, y1 = cx - ww/2, cy - hh/2, cx + ww/2, cy + hh/2
                for b in (pic_heads.get(p["pic"], []) if p.get("pic") else heads.get(int(n), [])):
                    inter = max(0, min(x1, b[2]) - max(x0, b[0]))*max(0, min(y1, b[3]) - max(y0, b[1]))
                    area = max(1.0, (b[2] - b[0])*(b[3] - b[1]))
                    share = inter/area
                    if HEAD_SLIVER < share < 1 - HEAD_SLIVER and inter/(ww*hh) < DETAIL_TIGHT_FILL:
                        err.append(f"HEAD-CUT: фраза {n}, план {k + 1} ({key}) режет голову героя — в окне {share:.0%} "
                                   f"головы: целиком, вне окна или морда на пол-окна")
    return err


def generic_whys(video_dir):
    """Планы монтажа без смысла в why («общий план», «смена плана»): склейка ради ритма, а не по смыслу."""
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    err = []
    for n, v in (json.load(open(ep, encoding="utf-8")).get("frames") or {}).items():
        for k, p in enumerate(v.get("shots") or [], 1):
            w = (p.get("why") or "").strip()
            if GENERIC_WHY_RE.fullmatch(w) or len(w.split()) < 2:
                err.append(f"EDIT-WHY: фраза {n}, план {k}: «{w}» — зачем план по смыслу (что зритель видит и на каком "
                           f"слове), а не «общий план»")
    return err


def _edit_order(video_dir, blocks, frames, starts):
    wt = _WORD_TIMES.get(os.path.abspath(video_dir))
    ep = os.path.join(video_dir, "edit.json")
    if not wt or not os.path.exists(ep):
        return []
    import long_edit
    edit = json.load(open(ep, encoding="utf-8")).get("frames") or {}
    pic = [i for i in range(len(blocks)) if {"new", "lib", "same", "plan", "anim"} & set(frames.get(str(i + 1)) or {})]
    err = []
    for n, i in enumerate(pic):
        nxt = pic[n + 1] if n + 1 < len(pic) else len(blocks)
        ws = [dict(word=w["word"], start=w["start"] - starts[i]) for k in range(i, nxt) for w in wt[k]]
        prev = 0.0
        for k, p in enumerate(((edit.get(str(i + 1)) or {}).get("shots") or [])[1:], 2):
            try:
                t = long_edit.word_time(p.get("at", 0.0), ws)
            except ValueError as e:
                err.append(f"EDIT-ORDER: фраза {i + 1}, план {k}: {e}")
                continue
            if t <= prev + 0.3:
                err.append(f"EDIT-ORDER: фраза {i + 1}, план {k} «{p.get('at')}» на {t:.2f} с не после прошлого ({prev:.2f} с): "
                           "слово звучит в клипе не раз — [\"слово\", номер вхождения]")
            prev = max(prev, t)
    return err


def hook_soft_checks(video_dir):
    """Поле «мягче влёт» (edit.json "hook_soft", владелец 03.12) — только длинный ролик, только с why по смыслу, k в
    anim.HOOK_SOFT_RANGE (на 10–20 % медленнее и слабее). Это единственное исключение из «не слабее эталона рилс 17»
    (правила 28–29), и только для длинного: рилсы edit.json не читают. Без поля — ничего."""
    ep = os.path.join(video_dir, "edit.json")
    if not os.path.exists(ep):
        return []
    spec = json.load(open(ep, encoding="utf-8")).get("hook_soft")
    if spec is None:
        return []
    import anim
    lo, hi = anim.HOOK_SOFT_RANGE
    if not isinstance(spec, dict):
        return [f"HOOK-SOFT: edit.json \"hook_soft\" — объект {{\"k\": {lo}–{hi}, \"why\": …}}, а не {spec!r}"]
    err = []
    k = spec.get("k")
    if not isinstance(k, (int, float)) or not lo - 1e-9 <= k <= hi + 1e-9:
        err.append(f"HOOK-SOFT: k = {k!r} — допустимо {lo}–{hi} (владелец 03.12: влёт на 10–20 % медленнее и слабее, "
                   "не больше)")
    if len((spec.get("why") or "").strip()) < 8:
        err.append("HOOK-SOFT: нет why — мягче влёт только осознанно (решение владельца 03.12), словами, зачем")
    return err


# 10.12, владелец по образцу (видео, где «залипательно смотреть»): «вместо всех этих тупых правил лучше всегда
# ориентироваться на то, чтобы реально сцена жила… где-то 2 секунды, где-то 3, где-то 4… смотреть, где, как, что
# сделать по уму». Длина плана, средний план, частота новой картинки, первая склейка, число акцентов и участки без
# приёма — не ошибки, а советы: печатаются, сборку не останавливают; решение — глазами по смыслу сцены.
ADVICE_PREFIXES = ("VIDEO-HOOK: план с", "VIDEO-HOOK: средний план", "VIDEO-HOOK: первая склейка",
                   "VIDEO-HOOK: картинок в видеохуке", "VIDEO-HOOK: акцентов", "VIDEO-HOOK: видов акцентов",
                   "MANUAL: план с", "PICTURE-GAP", "TECH-GAP")


def is_advice(e):
    return e.startswith(ADVICE_PREFIXES) or (e.startswith("VIDEO-HOOK: с ") and "одна картинка" in e)


def hook_build(video_dir, strict=False):
    """Дыры хука и надписей (без советов — они печатаются, ADVICE_PREFIXES); strict — вместе с советами (тесты)."""
    err = _hook_build_all(video_dir)
    if strict:
        return err
    for e in err:
        if is_advice(e):
            print("· СОВЕТ:", e)
    return [e for e in err if not is_advice(e)]


def _hook_build_all(video_dir):
    """Дыры хука и надписей по раскадровке, сцене и звукам (пусто — как у нынешних рилсов). Без storyboard.json — []."""
    sb_path = os.path.join(video_dir, "storyboard.json")
    if os.path.basename(os.path.normpath(video_dir)) in LEGACY or not os.path.exists(sb_path):
        return []
    import script_parser
    from reel_rules import SOUND_GAP_MAX, SOUND_KINDS_MIN
    err = []
    sb = json.load(open(sb_path, encoding="utf-8"))
    frames = dict(sb.get("frames") or [])
    blocks = script_parser.parse_blocks(os.path.join(video_dir, "script.txt"))
    hook_n = sum(1 for b in blocks if b.get("section") == "HOOK")
    starts, ends = _phrase_times(video_dir, blocks)
    hook_end = ends[hook_n - 1] if hook_n else 0.0
    # 1. сцена движения на первой фразе, влёт с ударом (правила 28–29)
    a = (frames.get("1") or {}).get("anim")
    path = os.path.join(video_dir, "anim", f"{a}.py") if a else None
    if not a:
        err.append("HOOK-MOTION: у первой фразы нет сцены движения (storyboard frames[1].anim) — хук стоит, как "
                   "фото; нужен рисунок, который двигается с кадра 0 (скилл reel-anim, HyperFrames)")
    elif not os.path.exists(path):
        err.append(f"HOOK-MOTION: сцены anim/{a}.py ещё нет — хук без движения не собирается")
    elif not HOOK_CAM_RE.search(open(path, encoding="utf-8").read()):
        err.append(f"HOOK-MOTION: anim/{a}.py — камера не anim.hook_cam(t, hit=…): влёт без удара на ударном слоге "
                   "слабее эталона рилс 17 (правило 29)")
    # 2. звуки — в каждом куске 10 с не меньше 3, после хука в среднем не больше 4 (владелец 04.11); в хуке ещё ≥ 5 разных и тишина ≤ 3,5 с
    sp = os.path.join(video_dir, "sfx.json")
    ev = json.load(open(sp, encoding="utf-8")) if os.path.exists(sp) else []
    peaks, hook_kinds, motion = [], set(), []
    peaks_named = []               # (время, звук) — для правила 04.12 «два одинаковых подряд»
    for e in ev:
        i = int(e.get("phrase", 0)) - 1
        if not 0 <= i < len(blocks):
            err.append(f"SFX: «{e.get('name')}»: фразы {e.get('phrase')} нет")
            continue
        if "word" not in e:                  # секунды от начала фразы промахиваются (L03: 3 свиста на 0,5–0,9 с мимо)
            err.append(f"SFX: «{e.get('name')}» во фразе {i + 1} без слова — звук на слово (word) или на склейку "
                       f"(edit.json, \"sound\" у плана): тогда он встаёт точно")
            continue
        if CUT_WHY_RE.search(e.get("why") or ""):
            err.append(f"SFX: «{e.get('name')}» во фразе {i + 1} — «{e.get('why')}»: звук склейки ставится у плана "
                       f"монтажа (edit.json \"sound\"), тогда его пик ровно на склейке, как в рилсах")
        elif TEXT_WHY_RE.search(e.get("why") or ""):
            err.append(f"SFX: «{e.get('name')}» во фразе {i + 1} — «{e.get('why')}»: звук надписи ставится у самой "
                       f"надписи (fx.json bold/hand \"sound\") — сборщик кладёт его на кадр, где она видна, после всех "
                       f"сдвигов (кот-ведущий, дописанная мысль)")
        t = _shot_t(video_dir, blocks, starts, ends, [i], e["word"])   # тем же поиском, что long_sfx.resolve:
        if t is None:                                                    # «кот» — это «кот,», а не «котик»
            err.append(f"SFX: «{e.get('name')}»: слова «{e['word']}» нет во фразе {i + 1}")
            continue
        peaks.append(t + e.get("offset", 0.0))
        peaks_named.append((t + e.get("offset", 0.0), e.get("name")))
        if e.get("name") in MOTION_SOUNDS:
            motion.append((t + e.get("offset", 0.0), i, e))
        if i < hook_n:
            hook_kinds.add(e.get("name"))
    for t, i, name in edit_sounds(video_dir, blocks, frames, starts, ends):   # звуки склеек из монтажа
        peaks.append(t)
        peaks_named.append((t, name))
        if i < hook_n:
            hook_kinds.add(name)
    for t, i, name in text_sounds(video_dir, blocks, starts, ends):          # звуки надписей (fx.json "sound")
        if name.startswith("hand:"):
            name = name[5:]
            if name in MOTION_SOUNDS:     # подпись не влетает — её пишет карандаш со своим звуком
                err.append(f"SFX: свист «{name}» на рукописной подписи во фразе {i + 1}: подпись пишется карандашом "
                           f"(его звук уже есть), а не влетает — свист без движения; звук смысла — можно")
                continue
        peaks.append(t)
        peaks_named.append((t, name))
        if i < hook_n:
            hook_kinds.add(name)
    err += motion_sounds(video_dir, blocks, frames, starts, ends, motion)
    total = ends[-1] if ends else 0.0
    std0412 = os.path.basename(os.path.normpath(video_dir)) not in OLD_SFX_0412
    if std0412:
        err += sfx_0412(peaks_named, hook_end, total, _TRANSITION_SOUND_T.get(os.path.abspath(video_dir), ()))
        err += riser_from_zero(peaks_named)
        err += technique_gaps(video_dir, blocks, frames, starts, ends, hook_end)
        if os.path.basename(os.path.normpath(video_dir)) not in PICTURE_0712_SKIP:
            err += picture_gaps(video_dir, blocks, frames, starts, ends, hook_end)
    thin = []
    chunks = 0 if std0412 else int(math.ceil(total / LONG_SFX_WINDOW))   # 04.12: нижней планки на кусок нет
    for a in range(chunks):
        lo, hi = a * LONG_SFX_WINDOW, min(total, (a + 1) * LONG_SFX_WINDOW)
        need = LONG_SFX_PER_10S * (hi - lo) / LONG_SFX_WINDOW
        got = sum(lo <= p < hi for p in peaks)
        if hi - lo >= 3 and got < math.floor(need):
            thin.append(f"{int(lo // 60)}:{int(lo % 60):02d}–{int(hi // 60)}:{int(hi % 60):02d} ({got})")
    body = sorted(p for p in peaks if hook_end <= p < total)
    if total - hook_end >= LONG_SFX_WINDOW and not std0412:
        mean = len(body)/(total - hook_end)*LONG_SFX_WINDOW
        cap = SFX_MEAN_0411.get(os.path.basename(os.path.normpath(video_dir)), LONG_SFX_MEAN_MAX)
        if mean > cap + 1e-9:
            err.append(f"SFX: после хука в среднем {mean:.1f} звука на 10 с > {cap:.0f} — слишком часто "
                       f"(владелец 05.11: 2–3 на 10 с): оставить удары на событиях, свисты на смене картинки, звуки на смысловых словах")
        pts = [hook_end] + body + [total]
        gap, at = max((b - a_, a_) for a_, b in zip(pts, pts[1:]))
        if gap > LONG_SFX_GAP_MAX:
            err.append(f"SFX: тишина без звуков {gap:.1f} с с {int(at // 60)}:{int(at % 60):02d} > {LONG_SFX_GAP_MAX:.0f} с")
    if thin:
        err.append(f"SFX: звуков меньше {LONG_SFX_PER_10S:.0f} на 10 с в {len(thin)} кусках из "
                   f"{int(math.ceil(total / LONG_SFX_WINDOW))}: {', '.join(thin[:8])}{' …' if len(thin) > 8 else ''} — "
                   "свист на смене картинки и плана, удар на событии рисунка, звук на смысловом слове (sfx.json, why)")
    if hook_end and not std0412:
        if len(hook_kinds) < SOUND_KINDS_MIN:
            err.append(f"HOOK-SFX: разных звуков в хуке {len(hook_kinds)} < {SOUND_KINDS_MIN}")
        pts = [0.0] + sorted(p for p in peaks if p < hook_end) + [hook_end]
        gap, at = max((b - a_, a_) for a_, b in zip(pts, pts[1:]))
        if gap > SOUND_GAP_MAX:
            err.append(f"HOOK-SFX: тишина без звуков {gap:.1f} с с {at:.1f} с > {SOUND_GAP_MAX} с")
    # 3. видеохук смонтирован как рилс: ручной монтаж каждой картинки, планы 0,7–3 с, смены картинок, акценты
    err += _video_hook_montage(video_dir, blocks, frames, starts, ends, hook_n, fx_path=os.path.join(video_dir, "fx.json"))
    # 4. первые 3 минуты — ручной монтаж каждой картинки (после хука — планы не дольше нормы ролика)
    err += _manual_minutes(video_dir, blocks, frames, starts, ends)
    # 4а. планы ручного монтажа идут по порядку — тем же поиском слова, что у сборщика (long_edit.word_time): «я»,
    # «рядом», «это» звучат в длинном клипе не раз, и план вставал на первое вхождение (сборка L03 упала 04.11)
    err += _edit_order(video_dir, blocks, frames, starts)
    err += generic_whys(video_dir)
    err += head_cuts(video_dir)
    err += stage_checks(video_dir)
    err += draw_checks(video_dir, blocks)
    err += manual_strength(video_dir, ends[-1] if ends else 0.0)
    import long_draw_plan               # 04.12: рисунок вместо платной картинки — решение в раскадровке до заказа
    err += long_draw_plan.check(video_dir, blocks)
    import long_montage                 # переходы по смыслу (edit.json "transition") — форма, why, звук; без поля — ничего
    err += long_montage.transition_checks(video_dir)
    err += hook_soft_checks(video_dir)
    # 5. надписи — только где добавляют то, чего нет ни в картинке, ни сразу на слух, и не чаще лимита (владелец 04.11,
    # вечер: «рисунков карандашом слишком много… даже там, где не надо»; L03: 65 надписей на 7 мин — раз в 6,5 с)
    fp = os.path.join(video_dir, "fx.json")
    fx = (json.load(open(fp, encoding="utf-8")).get("phrases") or {}) if os.path.exists(fp) else {}
    err += label_density(video_dir, blocks, frames, fx, starts, ends, hook_end)
    err += narrator_rhythm(fx, starts, ends, max_gap=os.path.basename(os.path.normpath(video_dir)) in OLD_SFX_0412)
    err += text_share(frames, fx)
    return err


def sfx_0412(peaks_named, hook_end, total, exempt=()):
    """Звук длинного ролика по правилу 04.12: в среднем не больше SFX_0412_MEAN_MAX на 10 с — отдельно в хуке и после
    него (где звук не подходит, его нет: нижней планки и лимита тишины нет); два одинаковых звука подряд — ошибка
    (свисты переходов разные, владелец 04.12). Звуки ближе 0,05 с друг к другу — один составной звук события.
    exempt — времена звуков переходов: они есть всегда и в лимит не входят (владелец 04.12: «все равно… на переходах
    всегда делай звук»)."""
    err = []
    pts = sorted(peaks_named)
    from collections import Counter
    for name, lo, hi in (("в хуке", 0.0, hook_end), ("после хука", hook_end, total)):
        ex = Counter(round(t, 3) for t in exempt)          # одно освобождение на один звук перехода, не на всех в ту же
        n = 0                                              # секунду (аудит 05.12)
        for t, _ in pts:
            if not lo <= t < hi:
                continue
            if ex[round(t, 3)] > 0:
                ex[round(t, 3)] -= 1
            else:
                n += 1
        if hi - lo >= LONG_SFX_WINDOW and n / (hi - lo) * LONG_SFX_WINDOW > SFX_0412_MEAN_MAX + 1e-9:
            err.append(f"SFX: {name} в среднем {n / (hi - lo) * LONG_SFX_WINDOW:.1f} звука на 10 с > "
                       f"{SFX_0412_MEAN_MAX:.0f} (владелец 04.12: 1–2 на 10 с, лишний звук не ставить)")
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        if na == nb and b - a >= 0.05:
            err.append(f"SFX: «{na}» дважды подряд ({int(a // 60)}:{a % 60:04.1f} и {int(b // 60)}:{b % 60:04.1f}) — "
                       f"владелец 04.12: два одинаковых звука подряд никогда, свисты переходов разные")
    return err


HOOK_LABEL_EVERY = 5.0  # в видеохуке — не чаще одной надписи в 5 с (там ещё удары, хлёсты, прожектор)
LABEL_WINDOW, LABEL_MAX = 60.0, 3   # после хука — не больше 3 надписей на любую минуту (одна в ~20 с)


def label_times(video_dir, blocks, frames, fx, starts, ends):
    """[(время, вид, текст)] всех надписей ролика: жирные и рукописные fx.json (на своём слове), мысль и акцент
    карандашом раскадровки (на своей картинке, с начала фразы)."""
    wt = _WORD_TIMES.get(os.path.abspath(video_dir))
    out = []
    for n, v in fx.items():
        i = int(n) - 1
        if not 0 <= i < len(blocks):
            continue
        for kind in ("bold", "hand"):
            if kind == "bold" and v.get("narrator"):    # строка кота-ведущего — его часть, её частоту держит
                continue                                  # narrator_rhythm (раз в 1,5–3 мин)
            for e in v.get(kind) or []:
                t = _word_t(blocks, starts, ends, [i], e["word"], wt) if e.get("word") else None
                out.append((starts[i] if t is None else t, kind, e.get("text", "")))
    for n, v in frames.items():
        i = int(n) - 1
        if 0 <= i < len(blocks) and {"new", "lib", "same", "plan", "anim"} & set(v):
            out += [(starts[i], k, v[k]) for k in ("key", "accent") if v.get(k)]
    return sorted(out)


def label_density(video_dir, blocks, frames, fx, starts, ends, hook_end):
    """Не больше одной надписи в HOOK_LABEL_EVERY с в видеохуке и LABEL_MAX на любые LABEL_WINDOW с после него.
    Надпись ставится там, где добавляет то, чего нет ни в картинке, ни сразу на слух: число, имя, название приёма,
    главный вывод. Повтор нарисованного («прыжок» у прыгающего кота, «скука» у скучающего) — не нужен."""
    err = []
    labels = label_times(video_dir, blocks, frames, fx, starts, ends)
    zone = max(hook_end, VIDEO_HOOK_MIN_SEC)
    hook = [x for x in labels if x[0] < zone]
    cap = int(zone // HOOK_LABEL_EVERY)
    if len(hook) > cap:
        err.append(f"LABELS: в видеохуке {len(hook)} надписей за {zone:.0f} с > {cap} (одна в {HOOK_LABEL_EVERY:.0f} с) — "
                   f"оставить те, что добавляют число, имя или суть, которых нет в картинке")
    body = [x for x in labels if x[0] >= zone]
    worst = None
    for k, (t0, _, _) in enumerate(body):
        inside = [x for x in body[k:] if x[0] < t0 + LABEL_WINDOW]
        if len(inside) > LABEL_MAX and (worst is None or len(inside) > len(worst[1])):
            worst = (t0, inside)
    if worst:
        t0, inside = worst
        err.append(f"LABELS: с {int(t0 // 60)}:{int(t0 % 60):02d} за минуту {len(inside)} надписей > {LABEL_MAX} "
                   f"({', '.join('«' + x[2] + '»' for x in inside)}) — надпись только там, где добавляет то, чего нет ни "
                   f"в картинке, ни на слух: число, имя, приём, главный вывод")
    return err


NARRATOR_NOT_BEFORE = 10.0                 # кот-ведущий (размытый фон) — не в первые 10 с ролика
NARRATOR_MIN_GAP, NARRATOR_MAX_GAP = 90.0, 180.0   # не чаще раза в 1,5 мин и не реже раза в 3 мин (владелец 04.11)


def narrator_rhythm(fx, starts, ends, max_gap=True):
    """Кот-ведущий перед размытой сценой (fx.json narrator): не раньше 10-й секунды, между выходами не меньше 1,5 мин и
    не больше 3 мин (и от начала ролика до первого, и от последнего до конца). Где именно — по смыслу: прямое
    обращение к зрителю (why обязателен, long_fx.load)."""
    err = []
    total = ends[-1] if ends else 0.0
    ts = sorted(starts[int(n) - 1] for n, v in fx.items() if v.get("narrator") and 0 < int(n) <= len(starts))
    for n, v in fx.items():                      # кот говорит со зрителем, сцена размыта — карандашу там не место,
        if v.get("narrator") and not v.get("bold"):   # смысл несёт жирная строка (владелец 04.11)
            err.append(f"NARRATOR: фраза {n} — кот-ведущий без жирной строки (fx.json bold): при размытом фоне смысл "
                       f"всегда несёт жирный текст")
    early = [t for t in ts if t < NARRATOR_NOT_BEFORE]
    if early:
        err.append(f"NARRATOR: кот-ведущий на {early[0]:.1f} с — не в первые {NARRATOR_NOT_BEFORE:.0f} с ролика")
    def mmss(t):
        return f"{int(t // 60)}:{int(t % 60):02d}"
    for a, b in zip(ts, ts[1:]):
        if b - a < NARRATOR_MIN_GAP:
            err.append(f"NARRATOR: выходы на {mmss(a)} и {mmss(b)} — через {b - a:.0f} с, чаще раза в "
                       f"{NARRATOR_MIN_GAP / 60:.1f} мин")
    if max_gap and total > NARRATOR_MAX_GAP:   # 04.12: у новых роликов кот-ведущий только по смыслу, без «не реже»
        for a, b in zip([0.0] + ts, ts + [total]):
            if b - a > NARRATOR_MAX_GAP:
                err.append(f"NARRATOR: с {mmss(a)} до {mmss(b)} нет кота-ведущего {b - a:.0f} с — реже раза в "
                           f"{NARRATOR_MAX_GAP / 60:.0f} мин: поставить на прямое обращение к зрителю в этом куске")
    return err


HAND_SHARE_MIN = 0.60   # владелец 04.11: рукописного (подписи со стрелками, мысль, акцент) не меньше 60 %, жирного ≤ 40 %


def text_share(frames, fx):
    """Доля рукописного среди надписей ролика (владелец 04.11, по L03: «90 % занимает жирный шрифт, а я хочу, чтобы 60 %
    рисованный и только 40 % жирный… вдумчиво, не пихать»). Рукописное — fx.json hand (подпись со стрелкой к предмету),
    карандаш key и accent раскадровки; жирное — fx.json bold. Доля добирается не новыми подписями ради числа, а тем,
    что жирная строка остаётся только там, где сверху нужно пояснение (мысль героя, суть), остальное — рукой у предмета."""
    hand = sum(len((fx.get(n) or {}).get("hand") or []) for n in fx)
    hand += sum(bool(v.get(k)) for v in frames.values() for k in ("key", "accent")
                if {"new", "lib", "same", "plan", "anim"} & set(v))
    bold = sum(len((fx.get(n) or {}).get("bold") or []) for n in fx if not (fx.get(n) or {}).get("narrator"))
    if hand + bold and hand/(hand + bold) < HAND_SHARE_MIN - 1e-9:
        return [f"TEXT-SHARE: рукописных надписей {hand}, жирных {bold} — рукописного {hand/(hand + bold):.0%} < "
                f"{HAND_SHARE_MIN:.0%}: жирная строка — только поясняющая сверху, остальное — подпись рукой со стрелкой "
                f"к предмету (fx.json hand) или мысль карандашом; новых подписей ради доли не добавлять"]
    return []


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir")
    ap.add_argument("--final", action="store_true", help="плюс проверки готового ролика F1–F4")
    ap.add_argument("--template", action="store_true", help="записать заготовку long_passport.json")
    a = ap.parse_args()
    vd = os.path.abspath(a.video_dir)
    if a.template:
        p = os.path.join(vd, PASSPORT)
        if os.path.exists(p):
            sys.exit(f"{p} уже есть — не перезаписываю")
        json.dump(template(), open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Заготовка: {p}")
        return
    err = check(vd, final=a.final)
    for e in err:
        print("✗", e)
    try:                                # советы: где текст просит рисунок тушью, а заказана картинка (не останавливают)
        import long_draw_plan
        for n, paid, c in long_draw_plan.hints(vd):
            if paid:
                kinds = ", ".join(f"{k} («{w}»)" for k, w in c)
                print(f"· DRAW-HINT: фраза {n} — текст просит рисунок {kinds}, а заказана картинка и рисунка в монтаже нет: "
                      f"может, тут рисунок понятнее и бесплатно (storyboard \"draw\")")
    except Exception as e:              # совет не должен ломать проверку
        print(f"· DRAW-HINT: не посчитан ({e})")
    print(f"Структура длинного ролика: {'соблюдена' if not err else f'{len(err)} дыр'}")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
