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
LIMIT = 40 * 1024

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
    for k, (head, text) in enumerate(sections(old)):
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
INLINE = ["≥ 5 звуков на 10 с", "≥ 5 разных", "≤ 3,5 с", "HOOK28_MIN", "HOOK28_MAX", "до 50 %", "0,18 с", "до 7 %", "3–4,2°",
          "+11 %", "60/40 px", "40 %", "0,22 с", "перелёт 5 %", "−3°", "+8 %", "≥ 65 %", "HOOK_FILL_MIN", "15 %", "1,15", "0,5",
          "0,35 с", "≥ 1,8", "NICHE_RE", "≥ 3 крючков", "≥ 12 %", "≥ 6,5 %", "< 3 %", "≥ 3 смен плана", "≥ 10 %", "≥ 5 %", "< 2 %",
          "EXPLAIN_RE", "--force", "66 правилами", "≤ 55 знаков", "≥ 40 с", "0,7–3 с", "≤ 2 с", "≤ 2,2 с", "раза в 7 с",
          "≥ 2,5 на 10 с", "≤ 3,5 с", "≤ 6 с", "≥ 60 %", "90–180 с", "0,15 с", "кегль ≥ 100", "≤ 30 знаков", "≥ 80", "4,5 с",
          "≥ 0,35 с", "55–70 %", "520 знаков", "35–45 с", "≥ 0,3 %", "≥ 0,5 с", "≥ 20 кандидатов", "4–10", "md5 клипа",
          "300 слов", "1360 px", "SAFE_BOTTOM", "1560", "76 px", "≤ 3", "1024×1536"]


def test_key_thresholds_stay_inline():
    new = norm(open(NEW, encoding="utf8").read())
    miss = [x for x in INLINE if norm(x) not in new]
    assert not miss, miss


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
    lines += ["", "«По ссылке» — правило есть в полном тексте раздела, а в CLAUDE.md стоит его сжатая суть или ссылка. "
              "Разделы, ушедшие почти целиком (история замеров, разборы промахов), — ниже 30 % в CLAUDE.md."]
    open(os.path.join(ROOT, "docs", "claude_rules_parity.md"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    return rows, missing


if __name__ == "__main__":
    r, m = write_doc()
    print(f"разделов {len(r)}, элементов {sum(x[2] for x in r)}, в CLAUDE.md {sum(x[3] for x in r)}, по ссылке {sum(x[4] for x in r)}, "
          f"не найдено {len(m)}")
    for x in m[:30]:
        print(x)
