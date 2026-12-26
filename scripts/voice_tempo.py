#!/usr/bin/env python3
"""Голос длинного ролика быстрее без смены высоты (владелец 05.12 по пробе темпа на L01: «на 5 % быстрее»).

Из ЧИСТОГО тейка (voice_clean/, не трогается) делается audio.mp3 через ffmpeg atempo, а посимвольная разметка
media_plan/alignment/NN.csv и section_offsets.json делятся на темп — весь конвейер (паузы, кадры, звуки на словах)
видит голос так, будто его сразу озвучили быстрее. Повторный запуск всегда идёт от чистого тейка, темп не копится.

    python scripts/voice_tempo.py videos/NN [1.05]

Источник по умолчанию — одним тейком: voice_clean/daniel_one_take_clean.mp3, voice_clean/one_take_alignment/,
voice_clean/one_take_section_offsets.json. Что сделано — media_plan/voice_tempo.json."""
import csv
import json
import os
import shutil
import subprocess
import sys

DEFAULT_TEMPO = 1.05      # владелец 05.12


def scale_rows(rows, k):
    """[(символ, начало, конец)] — время делится на темп k (то же округление, что у lumean_one_take)."""
    return [(c, round(st/k, 5), round(en/k, 5)) for c, st, en in rows]


def read_csv(path):
    with open(path, encoding="utf-8") as f:
        return [(r["char"], float(r["start"]), float(r["end"])) for r in csv.DictReader(f)]


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["char", "start", "end"])
        w.writerows(rows)


def apply(video_dir, tempo=DEFAULT_TEMPO, src=None, align_src=None, offsets_src=None):
    vc = os.path.join(video_dir, "voice_clean")
    src = src or os.path.join(vc, "daniel_one_take_clean.mp3")
    align_src = align_src or os.path.join(vc, "one_take_alignment")
    offsets_src = offsets_src or os.path.join(vc, "one_take_section_offsets.json")
    for p in (src, align_src, offsets_src):
        if not os.path.exists(p):
            raise SystemExit(f"нет чистого источника: {p}")
    if not 0.8 <= tempo <= 1.25:
        raise SystemExit(f"темп {tempo} вне 0,8–1,25 — так голос не ускоряют")
    out = os.path.join(video_dir, "audio.mp3")
    tmp = out + ".tmp.mp3"
    af = [] if abs(tempo - 1.0) < 1e-9 else ["-af", f"atempo={tempo}"]
    if af:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, *af, "-c:a", "libmp3lame", "-b:a", "320k", tmp],
                       check=True)
    else:
        shutil.copyfile(src, tmp)
    os.replace(tmp, out)
    al = os.path.join(video_dir, "media_plan", "alignment")
    if os.path.isdir(al):
        shutil.rmtree(al)
    os.makedirs(al)
    for name in sorted(os.listdir(align_src)):
        if name.endswith(".csv"):
            write_csv(os.path.join(al, name), scale_rows(read_csv(os.path.join(align_src, name)), tempo))
    offs = json.load(open(offsets_src, encoding="utf-8"))
    with open(os.path.join(video_dir, "media_plan", "section_offsets.json"), "w", encoding="utf-8") as f:
        json.dump({k: round(v/tempo, 5) for k, v in offs.items()}, f, ensure_ascii=False, indent=2)
    if os.path.exists(os.path.join(video_dir, "audio_fixed.flac")):
        # сборка берёт audio_fixed.flac раньше audio.mp3: старый файл с прежним темпом разошёлся бы с новой разметкой
        # (живой промах 05.12: пересборка L01 пошла на старых паузах) — паузы считаются заново от нового голоса
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_pauses.py"),
                        video_dir], check=True, cwd=video_dir)
    rec = {"tempo": tempo, "source": os.path.relpath(src, video_dir), "why": "владелец 05.12: голос на 5 % быстрее"}
    with open(os.path.join(video_dir, "media_plan", "voice_tempo.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    return out


def main():
    vd = os.path.abspath(sys.argv[1])
    k = float(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_TEMPO
    print("Готово:", apply(vd, k), f"— темп ×{k}")


if __name__ == "__main__":
    main()
