#!/usr/bin/env python3
"""Озвучка длинного ролика ОДНИМ ТЕЙКОМ (владелец 04.12 по L01: «на каких-то отрезках голоса резкий обрывок, как
будто голоса соединялись… нужно всё записывать одним полным… сразу весь ролик одним тейком, одним проходом»).

lumean_tts.py заказывает каждую секцию (HOOK, BLOCK N, FINAL) отдельно и клеит файлы с паузами на стыках — на стыке
меняется дыхание и тембр, слышен обрыв. Здесь весь текст ролика — ОДИН заказ Lumean (сервис сам режет его на чанки
и сшивает дорожку у себя, §5 Lumean Public API), а для остального конвейера разметка режется обратно по секциям:
media_plan/alignment/NN.csv (время от начала секции) и section_offsets.json (где секция начинается в общем файле) —
тот же формат, что пишет lumean_tts.py, audio.mp3 — сам файл заказа, без склейки.

    python scripts/lumean_one_take.py videos/NN [--order=<id уже созданного заказа>] [--confirm-payg]

Шаблон голоса — всегда `voice_template` бренда (docs/reels_brand.json), не из .env."""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import env  # noqa: E402
import lumean_tts as L  # noqa: E402

SEP = "\n\n"


def split_alignment(rows, sections):
    """rows — [(символ, начало, конец)] всего тейка; sections — [(имя, текст)]. -> [(имя, смещение, строки секции с
    временем от её начала)]. Секции ищутся по тексту без пробелов: сервис может нормализовать пробелы и переносы."""
    flat, idx = [], []
    for k, (c, _, _) in enumerate(rows):
        if not c.isspace():
            flat.append(c)
            idx.append(k)
    s = "".join(flat)
    out, pos = [], 0
    starts = []
    for name, text in sections:
        key = "".join(ch for ch in text if not ch.isspace())
        probe = key[:40]
        at = s.find(probe, pos)
        if at < 0:
            raise ValueError(f"секция «{name}» не найдена в разметке тейка — тайминг не собрать честно")
        starts.append(at)
        pos = at + max(1, len(key) - 5)
    for i, (name, _) in enumerate(sections):
        a = idx[starts[i]]
        b = idx[starts[i + 1]] if i + 1 < len(sections) else len(rows)
        part = rows[a:b]
        off = part[0][1]
        out.append((name, off, [(c, round(st - off, 5), round(en - off, 5)) for c, st, en in part]))
    return out


def main():
    env.load_env()
    vd = os.path.abspath(sys.argv[1])
    order = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--order=")), None)
    payg = "--confirm-payg" in sys.argv
    key = os.environ.get("LUMEAN_API_KEY")
    # голос — всегда шаблон бренда (CLAUDE.md, «ХУК», 58: не из .env)
    tpl = json.load(open(os.path.join(os.path.dirname(HERE), "docs", "reels_brand.json"), encoding="utf-8"))["voice_template"]
    sections = L.extract_section_texts(os.path.join(vd, "script.txt"))
    text = SEP.join(t for _, t in sections)
    temp = os.path.join(vd, "media_plan", "lumean_one_take")
    os.makedirs(temp, exist_ok=True)
    print(f"Один тейк: {len(sections)} секций, {len(text)} знаков, шаблон {tpl}")
    r = L.process_section(key, tpl, temp, 0, "ONE TAKE", text, os.path.basename(vd), confirm_payg=payg, order_id=order)
    json.dump({k: v for k, v in r.items() if k != "alignment"}, open(os.path.join(temp, "order.json"), "w",
              encoding="utf-8"), ensure_ascii=False, indent=1)
    if not r.get("audio_path") or not r.get("alignment"):
        sys.exit(f"СТОП: тейк не получен или без разметки ({r.get('reason')}); заказ {r.get('order_id')}")
    parts = split_alignment(r["alignment"], sections)
    al = os.path.join(vd, "media_plan", "alignment")
    if os.path.isdir(al):
        shutil.rmtree(al)
    offsets = {}
    for i, (name, off, rows) in enumerate(parts):
        L.write_alignment_csv(al, i, rows)
        offsets[name] = round(off, 5)
    L.atomic_write_json(os.path.join(vd, "media_plan", "section_offsets.json"), offsets)
    shutil.copyfile(r["audio_path"], os.path.join(vd, "audio.mp3"))
    L.atomic_write_json(os.path.join(vd, "media_plan", "lumean_generation_report.json"),
                        {"ok": True, "one_take": True, "order_id": r["order_id"], "sections": list(offsets),
                         "duration_sec": round(L.audio_duration(r["audio_path"]), 2)})
    print(f"Готово: {os.path.join(vd, 'audio.mp3')} — один тейк, {L.audio_duration(r['audio_path']):.1f} с; "
          f"секции с {', '.join(f'{v:.1f}' for v in offsets.values())} с")


if __name__ == "__main__":
    main()
