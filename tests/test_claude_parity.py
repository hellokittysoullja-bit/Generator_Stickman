"""Сверка правил CLAUDE.md после сокращения 29.11: ни одно правило, порог, число с единицей, путь `scripts/…` `docs/…`,
дата владельца, нумерованный пункт и предложение с «нельзя / обязательно / всегда / никогда / не …», «⛔» из старого
CLAUDE.md не потеряно. Каждое найдено в новом CLAUDE.md или в файле, на который новый CLAUDE.md прямо ссылается из
ТОГО ЖЕ раздела (полный прежний текст раздела — docs/claude_history/NN_*.md).

    python3 tests/test_claude_parity.py        # пересобрать docs/claude_rules_parity.md (таблица по разделам)
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD = os.path.join(ROOT, "docs", "claude_history", "CLAUDE_full_2026-11-29.md")
NEW = os.path.join(ROOT, "CLAUDE.md")
LIMIT = 110 * 1024        # решение диспетчера 29.11 по требованию владельца «ничего не потерять»: цель 40 КБ снята

UNIT = r"(?:%|с|мс|мин|px|LUFS|дБ|dBFS|КБ|МБ|ГБ|к/с|Мбит/с|LU)"
RE_NUM = re.compile(r"(?<![\w.,])[−-]?\d+(?:[.,]\d+)?\s?" + UNIT + r"(?![\wА-Яа-яЁё])")
RE_PATH = re.compile(r"(?:scripts|docs|studio|tests|look|library|videos|experiments)/[\w./*<>{}-]*[\w*>}]")
RE_DATE = re.compile(r"(?<![\d.,])\d{2}\.(?:09|10|11)(?![\d.,])")
RE_KEY = re.compile(r"нельзя|обязательн|всегда|никогда|(?<![\wА-Яа-яЁё])не(?![\wА-Яа-яЁё])|⛔", re.I)
RE_LINK = re.compile(r"\]\(([^)]+)\)|`([\w./-]+\.(?:md|json|jsonl|py|txt))`")


def sections(text):
    """[(заголовок, текст)] по заголовкам «# » и «## » (текст до первого заголовка — свой раздел)."""
    out, cur = [], None
    for line in text.split("\n"):
        if line.startswith("## ") or line.startswith("# "):
            cur = [line]
            out.append(cur)
        elif cur is None:
            cur = [line]
            out.append(cur)
        else:
            cur.append(line)
    return [(c[0], "\n".join(c)) for c in out]


def norm(s):
    s = s.replace(" ", " ").replace("*", "").replace("`", "").replace("ё", "е").replace("Ё", "Е")
    return re.sub(r"\s+", " ", s).strip().lower()


def items(text):
    """Что обязано дожить: (вид, текст)."""
    body = re.sub(r"^#+ .*$", "", text, flags=re.M)
    out = set()
    for m in RE_NUM.finditer(body):
        out.add(("число", m.group(0)))
    for m in RE_PATH.finditer(body):
        out.add(("путь", m.group(0)))
    for m in RE_DATE.finditer(body):
        out.add(("дата", m.group(0)))
    flat = re.sub(r"\s*\n\s*", " ", body)
    for m in re.finditer(r"(?:^|\n)\s*(\d+)[.)] (.{0,60})", body):
        out.add(("пункт", m.group(1) + ". " + m.group(2).strip()))
    for sent in re.split(r"(?<=[.!?;])\s+(?=[А-ЯЁA-Z«*`⛔(\d])", flat):
        if RE_KEY.search(sent) and len(sent) > 12:
            out.add(("правило", sent.strip()))
    return out


def linked(section_text):
    """Файлы, на которые раздел прямо ссылается (markdown-ссылка или путь в `…`), что есть в репозитории."""
    out = []
    for m in RE_LINK.finditer(section_text):
        p = m.group(1) or m.group(2)
        for cand in (os.path.join(ROOT, p), os.path.join(ROOT, "docs", "reels_knowledge", p)):
            if os.path.isfile(cand):
                out.append(cand)
                break
    return out


def history_name(head):
    return None


def parity():
    old = open(OLD, encoding="utf8").read()
    new = open(NEW, encoding="utf8").read()
    new_secs = sections(new)
    rows, missing = [], []
    for k, (head, text) in enumerate(sections(old)):
        hist = next((f for f in os.listdir(os.path.dirname(OLD)) if f.startswith(f"{k:02d}_")), None)
        if hist is None:                                   # «# DOODLE EXPLAINER» — один заголовок
            assert head in new, head
            continue
        holder = [(h, t) for h, t in new_secs if f"docs/claude_history/{hist}" in t]
        assert holder, f"раздел «{head[:60]}» не ссылается на docs/claude_history/{hist}"
        inline = norm(" ".join(t for _, t in holder))
        via = norm(" ".join(open(f, encoding="utf8").read() for _, t in holder for f in linked(t)))
        n_in = n_via = 0
        for kind, it in sorted(items(text)):
            x = norm(it)
            if x in inline:
                n_in += 1
            elif x in via:
                n_via += 1
            else:
                missing.append((head[:50], kind, it[:90]))
        rows.append((head, hist, n_in + n_via, n_in, n_via))
    return rows, missing


def test_claude_md_is_small():
    assert os.path.getsize(NEW) <= LIMIT


def test_every_old_rule_survives_in_claude_md_or_its_linked_section_file():
    _, missing = parity()
    assert not missing, "\n".join(" | ".join(m) for m in missing[:40])


def test_history_files_rebuild_the_old_claude_md_verbatim():
    hd = os.path.dirname(OLD)
    old = open(OLD, encoding="utf8").read()
    parts = []
    for k, (_head, text) in enumerate(sections(old)):
        hist = next((f for f in os.listdir(hd) if f.startswith(f"{k:02d}_")), None)
        if hist is None:
            parts.append(text)
            continue
        h = open(os.path.join(hd, hist), encoding="utf8").read().split("\n", 1)[1]
        assert h.rstrip() == text.rstrip(), hist
        parts.append(h.rstrip())
    assert norm("\n".join(parts)) == norm(old)


def test_iron_and_obligatory_sections_stay_first_in_old_order():
    new = open(NEW, encoding="utf8").read()
    heads = [h for h, _ in sections(new) if h.startswith("#")]
    iron = [h for h in heads if "⛔" in h]
    assert len(iron) == 6 and all(heads.index(h) < heads.index(next(x for x in heads if x.startswith("## ДЛИННЫЙ"))) for h in iron)
    order = ["## ⛔ ОЧЕРЕДЬ", "## ⛔ ЖЕЛЕЗНОЕ ПРАВИЛО 29", "## ⛔ ЖЕЛЕЗНОЕ ПРАВИЛО 28", "## ⛔ ЖЕЛЕЗНОЕ ПРАВИЛО 27",
             "## ⛔ ЖЕЛЕЗНОЕ ПРАВИЛО 26", "## ⛔ ЖЕЛЕЗНЫЕ ПРАВИЛА 25", "## ДЛИННЫЙ РОЛИК YOUTUBE — ОБЯЗАТЕЛЬНО",
             "## ХУК — ОБЯЗАТЕЛЬНО", "## ОБЯЗАТЕЛЬНО В КАЖДОМ РИЛСЕ"]
    pos = [new.index(o) for o in order]
    assert pos[:8] == sorted(pos[:8])


# пороги железных правил и «ОБЯЗАТЕЛЬНО», которые обязаны стоять в самом CLAUDE.md, а не только по ссылке
INLINE = ["≥ 5 звуков на 10 с", "≥ 5 разных", "HOOK28_MIN", "HOOK28_MAX", "влёт до 50 %", "быстрее до 0,18 с", "перелёт до 7 %",
          "поворот 3–4,2°", "удар до +11 %", "60/40 px", "с 40 % дальше за 0,22 с", "перелёт 5 %", "поворот −3°", "+8 % на ударном",
          "≥ 65 % высоты", "HOOK_FILL_MIN", "ANCHOR_SCALE", "HOOK_CAP_SPEED", "проявлен к 0,35 с", "≥ 1,8", "NICHE_RE",
          "≥ 3 крючков", "за 0,1 с ≥ 12 %", "≥ 6,5 % на кадр", "≥ 3 смен плана", "0,1 с ≥ 10 %", "первой секунды ≥ 5 %",
          "первой секунды < 2 %", "EXPLAIN_RE", "--force", "66 правил", "≤ 55 знаков", "не короче 40 с", "планы 0,7–3 с",
          "первая склейка ≤ 2 с", "средний план ≤ 2,2 с", "раза в 7 с", "≥ 2,5 на 10 с", "тишина ≤ 6 с", "рукописных ≥ 60 %",
          "90–180 с", "в 0,15 с от склейки", "кегль ≥ 100", "≤ 30 знаков", "к 4,5 с", "≥ 0,35 с тишины", "55–70 %",
          "520 знаков", "35–45 с", "≥ 0,3 % пикселей", "≥ 0,5 с до склейки", "≥ 20 кандидатов", "4–10 сильнейших",
          "md5 клипа", "300 слов", "< 1360 px", "SAFE_BOTTOM", "76 px", "1024×1536", "BOLD_AFTER_NARRATOR", "BOLD_EXIT_SEC",
          "обводка чёрная 6 px", "кегль 172", "generic_whys", "long_sfx.snap", "dark_why", "1024×1792"]


def test_key_thresholds_stay_inline():
    new = norm(open(NEW, encoding="utf8").read())
    miss = [x for x in INLINE if norm(x) not in new]
    assert not miss, miss


# ─── строгая проверка: решения владельца, «никогда / нельзя / всегда / не берём / навсегда», исключения ───
# В этих разделах ссылка на архив НЕ засчитывается: правило обязано стоять в самом CLAUDE.md (по сути — по ключевой
# фразе или идентификатору). Номер — порядковый номер раздела старого файла (как у docs/claude_history/NN_*.md).
STRICT = {0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30}
RE_STRICT = re.compile(r"никогда|нельзя|всегда|не бер[её]м|навсегда|⛔|владел|решени", re.I)
# история, а не правило: замеры, живые промахи, прогоны — уходят в архив (список печатается в docs/claude_rules_parity.md)
RE_HISTORY = re.compile(r"замер[^ ]* до|замер:|промах|живой случай|живые |прогон|потрачено|токенов|сдвинуто|до 22\.10|прежнее|"
                        r"первая версия|нашёл тест", re.I)
RE_HARD = re.compile(r"никогда|нельзя|всегда|не бер[её]м|навсегда|⛔|обнулен|не предлагать", re.I)   # такое историей не бывает
RE_ANCHOR = re.compile(r"`([^`]{2,60})`|«([^»]{2,50})»")
STOP = set("который которые которая потому только больше меньше теперь всегда никогда нельзя владелец владельца "
           "решение решения рилсов рилса рилсе ролика ролике каждый каждой каждом".split())


def stems(text):
    return {w[:6] for w in re.findall(r"[а-яёa-z]{6,}", norm(text)) if w not in STOP}


def strict_sentences(text):
    body = re.sub(r"^#+ .*$", "", text, flags=re.M)
    body = re.sub(r"^\|.*$", "", body, flags=re.M)          # строки таблиц замеров — история
    flat = re.sub(r"\s*\n\s*", " ", body)
    out = []
    for sent in re.split(r"(?<=[.!?;])\s+(?=[А-ЯЁA-Z«*`⛔(\d])|(?<=\))\s+(?=\d+\. )|\s(?=\d+\. \*\*)|\s(?=- \*\*)", flat):
        if RE_STRICT.search(sent) and len(sent) > 20:
            out.append(sent.strip())
    return out


def strict_parity(new=None):
    """[(раздел, предложение)] — чего нет в самом CLAUDE.md; и список предложений-историй (ушли в архив)."""
    old = open(OLD, encoding="utf8").read()
    new = new if new is not None else open(NEW, encoding="utf8").read()
    new_secs = sections(new)
    miss, hist = [], []
    for k, (head, text) in enumerate(sections(old)):
        if k not in STRICT:
            continue
        hname = next(f for f in os.listdir(os.path.dirname(OLD)) if f.startswith(f"{k:02d}_"))
        inline = " ".join(t for _, t in new_secs if f"docs/claude_history/{hname}" in t)
        ninl, sinl = norm(inline), stems(inline)
        for sent in strict_sentences(text):
            if RE_HISTORY.search(sent) and not RE_HARD.search(sent):
                hist.append((head[:40], sent))
                continue
            anchors = [norm(a or b) for a, b in RE_ANCHOR.findall(sent)]
            anchors = [a for a in anchors if len(a) >= 3]
            if anchors:
                ok = sum(a in ninl for a in anchors) >= max(1, (len(anchors) + 2) // 3)
            else:
                st = stems(sent)
                ok = not st or len(st & sinl) >= .6 * len(st)
            if not ok:
                miss.append((head[:40], sent))
    return miss, hist


def test_owner_decisions_and_never_rules_stay_in_claude_md_itself():
    miss, _ = strict_parity()
    assert not miss, "\n".join(" | ".join(m) for m in miss[:60]) + f"\n… всего {len(miss)}"


def test_cutting_any_strict_section_body_is_caught():
    """Опыт рецензента 29.11: вырезать тело раздела, оставив заголовок и ссылку на архив, — тест обязан упасть."""
    new = open(NEW, encoding="utf8").read()
    secs = sections(new)
    old = sections(open(OLD, encoding="utf8").read())
    for k in sorted(STRICT):
        if not [x for x in strict_sentences(old[k][1]) if not (RE_HISTORY.search(x) and not RE_HARD.search(x))]:
            continue                                   # в разделе нет решений (например, «Установка»)
        hname = next(f for f in os.listdir(os.path.dirname(OLD)) if f.startswith(f"{k:02d}_"))
        head, text = next((h, t) for h, t in secs if f"docs/claude_history/{hname}" in t)
        cut = new.replace(text, head + f"\n→ [дословно](docs/claude_history/{hname})\n", 1)
        miss, _ = strict_parity(cut)
        assert miss, f"вырезал «{head[:40]}» — строгая проверка не заметила"


def test_sections_keep_old_order():
    old = open(OLD, encoding="utf8").read()
    new = open(NEW, encoding="utf8").read()
    pos = []
    for k, (_head, _) in enumerate(sections(old)):
        h = next((f for f in os.listdir(os.path.dirname(OLD)) if f.startswith(f"{k:02d}_")), None)
        if h:
            pos.append(new.index(f"docs/claude_history/{h}"))
    assert pos == sorted(pos)
    assert new.index("## ОБЯЗАТЕЛЬНО В КАЖДОМ РИЛСЕ") > new.index("## Библиотека оригиналов")       # как было: перед волной 9
    assert new.index("## ОБЯЗАТЕЛЬНО В КАЖДОМ РИЛСЕ") < new.index("## Рилсы: важнейшие правила волны 9")


# ─── ключевые фразы решений с отрицанием или «навсегда»: точное совпадение, вместе с «не / никогда» (рецензент 29.11) ───
KEY_PHRASES = [
    "Анализ конкурентов не делаем", "разбор ниши не делаем", "обложки не изучали", "ограничения РФ к каналу не относятся",
    "Сценарии v7–v9 и воронки 15–19 обнулены", "строка никогда не выходит вместе с котом", "над графиком и исследованием не ставить",
    "«первое берём", "«текст за котом» — не берём", "не на первом плане картинки и всегда со своим", "навсегда принимаю",
    "пока без кодового слова", "в кадре 0 — никогда", "прыгающего кота) не нужен",
    "обязательной надписи «на каждой фразе с числом» больше нет",
    "долю добирать не новыми подписями", "на рукописной подписи свиста нет", "секунды от начала фразы (`at`) запрещены",
    "Готовых хуков для копирования нет намеренно", "повторять его слова, первый кадр или якорь нельзя", "Буквы нейросеть не пишет никогда",
    "на рисунок подпись не ставится", "запрета словами нет", "стиль не описывается никогда", "Фон картинки — чисто белый",
    "Сгенерированную картинку образцом стиля не ставить никогда",
    "Музыки в рилсах нет", "не предлагать", "бионический Fast-Font отклонён владельцем", "1024×1792 не заказывать",
    "давящие слова и закреп-приманка «напиши 1/2» не рендерятся", "без включённого автоответа рилс с кодовым словом не публиковать",
    "Никогда: стыд, давление", "Без манипуляций, никогда", "Никогда не учитель сверху", "кадр с нарисованным героем не трогается",
    "Жестов лап план не ставит", "Кукла не умеет", "отказ только за чужого персонажа", "Плашки с числами в стиле интерфейса отклонены",
    "Конец ролика — плавно в крем, не в чёрное", "Мелкий предмет не наезжается", "никогда не режет отдельный предмет",
    "`--force` НЕ снимает", "`--force` не снимает", "удалён из кода", "Вторая фраза — всегда второй крючок, никогда не объяснение",
    "Ни одного объяснения до 10-й секунды", "озвучка и рендер — только после «да» владельца", "ПРИЗЫВ ЕСТЬ ВСЕГДА",
    "флага обхода нет", "только с согласия владельца", "«гиперфреймс по КД везде используем»", "numpy-сцены — история",
    "Remotion не взят", "отклонён владельцем 25.10", "ТОЛЬКО мимикой", "оригинал не перезаписывается",
    "устарело: действует стандарт 19 (26.10)", "действует рилс 17 (правило 29, 03.11)",
    "действует более позднее железное правило 25.2 (03.11)", "действует более позднее решение 04.11", "вылечить не обещать",
]
FLIPS = [("никогда", "можно"), ("НИКОГДА", "МОЖНО"), ("Никогда", "Можно"), ("нельзя", "можно"), ("НЕ ", ""), ("не ", ""),
         ("Не ", ""), ("нет", "есть"), ("всегда", "иногда"), ("ВСЕГДА", "ИНОГДА"), ("навсегда", "временно"), ("обнулены", "действуют"),
         ("отклонён", "принят"), ("отклонены", "приняты"), ("запрещены", "разрешены"), ("берём", "отложим"), ("только", "также"),
         ("ТОЛЬКО", "ТАКЖЕ"), ("без ", "с "), ("действует", "отменено"), ("Ни одного", "Хотя бы одно"), ("больше нет", "есть"),
         ("Без ", "С "), ("кремовая", "любая"), ("отказ только", "отказ также"), ("мимикой", "чем угодно"), ("устарело", "действует"),
         ("удалён", "оставлен"), ("везде", "местами"), ("история", "основа"), ("чисто белый", "любой")]


def _flat(text):
    return re.sub(r"\s+", " ", text.replace("*", ""))


def key_missing(new=None):
    t = _flat(new if new is not None else open(NEW, encoding="utf8").read())
    return [k for k in KEY_PHRASES if _flat(k) not in t]


def flip(phrase):
    for a, b in FLIPS:
        if a in phrase:
            return phrase.replace(a, b, 1)
    return None


def test_key_phrases_of_negative_and_forever_decisions_are_exact():
    assert key_missing() == []


def test_deleting_or_flipping_any_key_phrase_is_caught():
    """Опыт рецензента 29.11: удалить каждую ключевую фразу и перевернуть её («никогда» → «можно», «не» → ничего…)."""
    flat = _flat(open(NEW, encoding="utf8").read())
    for k in KEY_PHRASES:
        fk = _flat(k)
        assert fk in key_missing(flat.replace(fk, "")), f"удаление «{k}» не замечено"
        f = flip(fk)
        assert f is not None, f"для «{k}» нет переворота"
        assert fk in key_missing(flat.replace(fk, f)), f"переворот «{k}» → «{f}» не замечен"


def write_doc():
    rows, missing = parity()
    lines = ["# Сверка правил CLAUDE.md (сокращение 29.11)", "",
             "Старая версия — `docs/claude_history/CLAUDE_full_2026-11-29.md` (git `dc3486bc:CLAUDE.md`). Тест — "
             "`tests/test_claude_parity.py`: из каждого старого раздела берутся нумерованные пункты, предложения с «нельзя / "
             "обязательно / всегда / никогда / не …» и «⛔», числа с единицами (%, с, мс, px, LUFS, дБ, КБ, к/с…), пути "
             "`scripts/…` `docs/…` и др., даты владельца; каждое ищется в новом CLAUDE.md, иначе — в файлах, на которые "
             "ссылается тот же раздел нового CLAUDE.md (в первую очередь его полный прежний текст `docs/claude_history/NN_*.md`). "
             f"Не найдено: **{len(missing)}**. Плюс {len(INLINE)} порогов железных правил и «ОБЯЗАТЕЛЬНО» проверяются в самом CLAUDE.md.",
             "", "| раздел | полный текст | элементов | в CLAUDE.md | по ссылке |", "|---|---|---|---|---|"]
    for head, hist, n, a, b in rows:
        lines.append(f"| {head.lstrip('# ')[:70]} | `docs/claude_history/{hist}` | {n} | {a} | {b} |")
    lines += ["", "«По ссылке» — правило есть в полном тексте раздела, а в CLAUDE.md стоит его сжатая суть или ссылка."]
    smiss, hist = strict_parity()
    old = open(OLD, encoding="utf8").read()
    n_strict = sum(len(strict_sentences(t)) for k, (_, t) in enumerate(sections(old)) if k in STRICT)
    lines += ["", "## Строгая проверка (рецензент 29.11)", "",
              f"Разделы ⛔, «ОБЯЗАТЕЛЬНО», волна 9, «Рилс 9:16», «Что откуда», «Сборка», «Кадр», «Сценарий: стиль», «Модель», "
              f"«Цвет», «Живая кукла», «Откаты эп.01»: каждое предложение с «никогда / нельзя / всегда / не берём / навсегда / ⛔ / "
              f"владелец / решение» ({n_strict}) ищется в самом CLAUDE.md, ссылка на архив не засчитывается (по идентификатору "
              f"или «цитате» из предложения, без них — по ≥ 60 % его слов). Не найдено: **{len(smiss)}**. Опыт «вырезал тело "
              f"раздела — тест упал» — `test_cutting_any_strict_section_body_is_caught`, по каждому строгому разделу.",
              "", f"Ключевые фразы решений с отрицанием или «навсегда» ({len(KEY_PHRASES)}) — точное совпадение; удаление и "
              f"переворот каждой роняют тест (`test_deleting_or_flipping_any_key_phrase_is_caught`).",
              "", f"Признаны историей и ушли только в архив ({len(hist)}; замеры, живые промахи, прежние версии) — проверить глазами:", ""]
    lines += [f"- {h.lstrip('# ')[:30]} — {t[:200]}" for h, t in hist]
    open(os.path.join(ROOT, "docs", "claude_rules_parity.md"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    return rows, missing


if __name__ == "__main__":
    r, m = write_doc()
    print(f"разделов {len(r)}, элементов {sum(x[2] for x in r)}, в CLAUDE.md {sum(x[3] for x in r)}, по ссылке {sum(x[4] for x in r)}, "
          f"не найдено {len(m)}")
    for x in m[:30]:
        print(x)
