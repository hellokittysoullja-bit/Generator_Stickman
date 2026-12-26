#!/usr/bin/env python3
"""Рисунок тушью вместо платной картинки — решается ДО заказа картинок (владелец 04.12: «в будущих роликах и при
пересборке это учитывал… фраза „на треть чаще“ получала нужные ей столбики, а не платную картинку… и всё к месту»).

Порядок (длинный ролик): сценарий → `python scripts/long_draw_plan.py videos/NN` → раскадровка storyboard.json →
заказ картинок. Скрипт читает фразы и показывает, где текст сам просит рисунок (STRONG — число, доля, сравнение, круг,
шаги, время): там в раскадровке ставится не "new" (платная картинка), а

    "N": {"draw": {"kind": "bars", "why": "на треть чаще — два столбика"}}

— фраза идёт внутри клипа прошлой картинки, а в edit.json у неё план "stage": {"type": "draw", "kind": …} на её словах
(long_draw). Решает автор по смыслу: подсказка — не приказ (рисунок там, где он объясняет лучше картинки, а не везде,
где нашлось слово). Проверки кодом (long_rules → check):
  DRAW-PLAN  у фразы "draw" не может быть ещё и "new"/"lib" (две оплаты одного места); вид — из long_draw.KINDS;
             рисунок этой фразы есть в edit.json (план draw того же вида в клипе её картинки) и по смыслу (MEANING).
Советы (не останавливают сборку): фраза с сильным признаком рисунка, на которую заказана платная картинка, а рисунка
в монтаже нет, — «проверь: может, тут рисунок дешевле и понятнее».

Голос: слова, на которых рисунок оживает (число, «втрое», «снова»), должны звучать в озвучке так, как написаны в
сценарии, — рисунок встаёт на слове (at). Число в сценарии писать словами так, как его скажет голос."""
import json
import os
import re
import sys

import long_draw

# сильные признаки: текст прямо просит рисунок (число, доля, сравнение, круг, шаги, время)
STRONG = {
    "bars": r"на треть|вдвое|втрое|в \d+ раз|в (два|три|четыре|пять|десять) раза|чаще обычного|реже обычного",
    "people": r"\d+ из \d+|(один|одна|один человек) из (ста|десяти|тысячи)|каждый (второй|третий|четвёртый|пятый|десятый)|"
              r"большинство|почти все\b|\bвсе\b сдува",
    "pie": r"половин[ау] (всех|людей|дня|времени|жизни)|трет[ьи] (дня|жизни|времени)|четверт[ьи]|\d+ ?%|\d+ процент",
    "timer": r"(за|ровно|всего|через) (две|пять|десять|\d+) (минут|секунд)",
    "cycle": r"снова и снова|по кругу|замкнут|опять и опять|и так (каждый|по) ",
    "steps": r"шаг за шагом|следующий шаг|по ступен|сначала .{0,40} потом .{0,40} потом",
    "timeline": r"через (\d+|десять|пять|два|три) (лет|года|год|недел|месяц)|отодвигает|(\d+|одиннадцать|десять) лет",
    "battery": r"сил (нет|не даёт|не дает|кончил)|сил он не|на нуле|\bзаряд(?!к)|батаре|ещё \d+ ?%",
    "scales": r"вместо .{0,40} (позже|потом)|перевешива|или .{0,30}, или",
    "graph": r"с каждым (днём|разом|годом|днем)|со временем|всё меньше|всё больше|становится (всё )?(меньше|больше)",
    "checklist": r"(план|список|дела)[^.:]{0,30}:\s*[а-яё ]+,\s*[а-яё ]+,\s*[а-яё ]+",
}
PICTURE_KEYS = ("new", "lib", "same", "plan", "anim")


def candidates(text):
    """[(вид, найденные слова)] — где текст сам просит рисунок."""
    low = text.lower()
    out = []
    for kind, rx in STRONG.items():
        m = re.search(rx, low)
        if m:
            out.append((kind, m.group(0)))
    return out


def _load(video_dir):
    import script_parser
    blocks = script_parser.parse_blocks(os.path.join(video_dir, "script.txt"))
    sb = os.path.join(video_dir, "storyboard.json")
    frames = (json.load(open(sb, encoding="utf-8")).get("frames") or {}) if os.path.exists(sb) else {}
    if isinstance(frames, list):                       # другой вид раскадровки: список пар [фраза, кадр] или по порядку
        frames = {str(f[0]) if isinstance(f, (list, tuple)) else str(i + 1): (f[1] if isinstance(f, (list, tuple)) else f)
                  for i, f in enumerate(frames)}
    frames = {k: v for k, v in frames.items() if isinstance(v, dict)}
    ep = os.path.join(video_dir, "edit.json")
    edit = (json.load(open(ep, encoding="utf-8")).get("frames") or {}) if os.path.exists(ep) else {}
    return blocks, frames, edit


def _picture_of(n, frames, nblocks):
    """Номер фразы, чья картинка идёт на фразе n (ближайшая слева с картинкой)."""
    for k in range(n, 0, -1):
        if set(frames.get(str(k)) or {}) & set(PICTURE_KEYS):
            return k
    return 1


def _draw_kinds_in(edit, pic_n):
    return {(s.get("stage") or {}).get("kind") for s in (edit.get(str(pic_n)) or {}).get("shots") or []
            if (s.get("stage") or {}).get("type") == "draw"}


def check(video_dir, blocks=None):
    """Ошибки DRAW-PLAN (см. модуль)."""
    b2, frames, edit = _load(video_dir)
    blocks = blocks or b2
    err = []
    for k, v in frames.items():
        d = (v or {}).get("draw")
        if not d:
            continue
        n = int(k)
        where = f"DRAW-PLAN: фраза {n}"
        kind = d.get("kind")
        if kind not in long_draw.KINDS:
            err.append(f"{where}: вид «{kind}» — один из {', '.join(long_draw.KINDS)}")
            continue
        if set(v) & {"new", "lib"}:
            err.append(f"{where}: и рисунок, и картинка — два раза платим за одно место; оставить одно")
        if len((d.get("why") or "").split()) < 3:
            err.append(f"{where}: нет why — что рисунок объясняет из сказанного")
        if 0 < n <= len(blocks) and not long_draw.meaning_ok(kind, blocks[n - 1]["text"]):
            err.append(f"{where}: рисунок «{kind}» не по смыслу фразы — в ней не звучит {long_draw.MEANING[kind][1]}")
        if edit and kind not in _draw_kinds_in(edit, _picture_of(n, frames, len(blocks))):
            err.append(f"{where}: в раскадровке рисунок «{kind}», а в edit.json его нет — план "
                       f"\"stage\": {{\"type\": \"draw\", \"kind\": \"{kind}\"}} на словах фразы")
    return err


def hints(video_dir):
    """Советы: фраза просит рисунок, а на неё заказана платная картинка и рисунка нет."""
    blocks, frames, edit = _load(video_dir)
    out = []
    for i, b in enumerate(blocks, 1):
        c = candidates(b["text"])
        if not c:
            continue
        v = frames.get(str(i)) or {}
        if v.get("draw"):
            continue
        have = _draw_kinds_in(edit, _picture_of(i, frames, len(blocks)))
        c = [x for x in c if x[0] not in have]
        if not c:
            continue
        paid = "new" in v
        out.append((i, paid, c))
    return out


def main():
    vd = os.path.abspath(sys.argv[1])
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    blocks, frames, edit = _load(vd)
    print(f"Где текст сам просит рисунок тушью вместо картинки ({os.path.basename(vd)}, фраз {len(blocks)}):")
    for i, b in enumerate(blocks, 1):
        c = candidates(b["text"])
        if not c:
            continue
        v = frames.get(str(i)) or {}
        state = "рисунок в раскадровке" if v.get("draw") else ("ПЛАТНАЯ картинка" if "new" in v else
                                                                "внутри прошлой картинки")
        kinds = ", ".join(f"{k} («{w}»)" for k, w in c)
        print(f"  фраза {i:>2} [{state}]: {kinds}\n           {b['text'][:110]}")
    errs = check(vd)
    for e in errs:
        print("✗", e)


if __name__ == "__main__":
    main()
