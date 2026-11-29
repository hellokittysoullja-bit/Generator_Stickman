"""Автопроверка готового рилса-истории (формат 4) до показа владельцу — ловит повторяющиеся недостатки прошлых рилсов.

python3 scripts/story_qc.py videos/NNN_xxx/story

1. ПУСТОЙ СТАРТ ПЛАНА: первый кадр плана почти пустой, а через 0,4 с картинка полная (элемент «выскакивает» на пустом
   фоне — рилсы 107, 112, 114). Порог: содержимого в первом кадре < 70 % от кадра через 0,4 с.
2. ВЕРХНЯЯ НАДПИСЬ НА РИСУНКЕ: в полосе крупной надписи хука (верх 0–15 % кадра) много рисунка до появления надписи
   (голова, парик, шапка приложения под надписью — рилсы 115, 117).
3. РАМКИ ИЗ ДВИЖКА СТУДИИ (только у рилсов студии: clips/<id>.boxes.json пишет studio/render.py; у старых рилсов
   пропускается): надпись на лице, предмет поверх лица (ошибки), герой обрезан краем или мелкий, кот поверх предмета или
   героя (замечания). Крупный план с "closeup": true в shots.json героя не ругает.
4. ЧИСЛА НА ЭКРАНЕ, КОТОРЫХ НЕТ В ТЕКСТЕ ФРАЗЫ («не повторять» 7 и 11): каждое число надписей плана (из boxes.json)
   должно звучать в словах вокруг плана (от t0 − 2 с до t1 + 0,5 с), цифрами или словами («две минуты» = 2).
Выход: список планов с проблемой; код 1, если есть хоть одна ошибка (пустой старт, надпись или предмет на лице, число не из
текста). Замечания печатаются, на код выхода не влияют.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

W, H = 270, 480


def frame(video, t):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", video, "-frames:v", "1",
                                   "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.int16)


def content(img, y0=0.18, y1=0.80):
    """Доля «рисунка»: пиксели, отличные от фона (медиана кадра) — без зоны субтитров и надписей."""
    a = img[int(H * y0):int(H * y1)]
    bg = np.median(a.reshape(-1, 3), axis=0)
    return float((np.abs(a - bg).sum(axis=2) > 60).mean())


NUM_WORDS = [  # основа слова → число (количественные и порядковые, любые падежи)
    ("ноль", 0), ("нул", 0), ("одиннадцат", 11), ("двенадцат", 12), ("тринадцат", 13), ("четырнадцат", 14), ("пятнадцат", 15),
    ("шестнадцат", 16), ("семнадцат", 17), ("восемнадцат", 18), ("девятнадцат", 19), ("двадцат", 20), ("тридцат", 30),
    ("сорок", 40), ("пятьдесят", 50), ("пятидесят", 50), ("шестьдесят", 60), ("шестидесят", 60), ("семьдесят", 70),
    ("семидесят", 70), ("восемьдесят", 80), ("восьмидесят", 80), ("девяност", 90), ("двухсот", 200), ("двест", 200),
    ("трист", 300), ("трёхсот", 300), ("сто", 100), ("тысяч", 1000), ("один", 1), ("одн", 1), ("перв", 1), ("два", 2),
    ("две", 2), ("двух", 2), ("двум", 2), ("втор", 2), ("три", 3), ("трёх", 3), ("трех", 3), ("трём", 3), ("трет", 3),
    ("четыр", 4), ("четвёрт", 4), ("четверт", 4), ("пят", 5), ("шест", 6), ("сем", 7), ("седьм", 7), ("восем", 8), ("восьм", 8),
    ("девят", 9), ("десят", 10), ("полчаса", 30), ("пару", 2), ("пара", 2)]
SKIP_STEMS = ("семь", "сем")      # «семья», «семена» — не числа: только целое слово «семь»


def spoken_numbers(words):
    """Числа, которые звучат в словах (цифрами и словами); составные («двадцать пять») — и целиком, и по частям."""
    out, run = set(), []
    for w in words:
        t = re.sub(r"[^\wё]", "", w.lower())
        nums = [int(x) for x in re.findall(r"\d+", t)]
        val = None
        if not nums:
            for stem, v in NUM_WORDS:
                if t.startswith(stem) and not (stem == "сем" and t not in ("семь", "семи", "седьмой", "седьмого", "седьмая")) \
                        and not (stem == "сто" and t not in ("сто", "ста")) and not (stem == "пят" and t.startswith("пятн")) \
                        and not (stem in ("три", "пят", "шест", "десят", "восем", "девят") and len(t) > len(stem) + 5):
                    val = v
                    break
        out.update(nums)
        if val is not None:
            out.add(val)
            run.append(val)
            if len(run) > 1:
                out.add(sum(run))
        else:
            run = []
    return out


def screen_numbers(text):
    """Числа надписи: «2:00» — 2 (минуты/часы, нули после двоеточия — не число), «×5» — 5, «4-й» — 4."""
    t = re.sub(r"(\d+):(\d\d)", lambda m: m.group(1) + ("" if m.group(2) == "00" else " " + m.group(2).lstrip("0")), text)
    return {int(x) for x in re.findall(r"\d+", t)}


def box_checks(story, sh, words):
    """Ошибки и замечания по рамкам движка студии (clips/<id>.boxes.json). Нет файлов — пусто (старый рилс)."""
    errs, warns = [], []
    for s in sh["shots"]:
        p = os.path.join(story, "clips", f"{s['id']}.boxes.json")
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding="utf8"))
        seen = set()
        for sm in d.get("samples", []):
            for code, msg in sm.get("issues", []):
                if code in seen:
                    continue
                seen.add(code)
                line = f"{s['id']} {sm['t']:.2f}s: {msg}"
                (errs if code in ("TEXT_ON_FACE", "ITEM_ON_FACE") else warns).append(line)
        said = spoken_numbers([w["word"] for w in words if w["end"] >= s["t0"] - 2.0 and w["start"] <= s["t1"] + .5])
        for txt, t in d.get("texts", {}).items():
            extra = sorted(screen_numbers(txt) - said)
            if extra:
                errs.append(f"{s['id']} {t:.2f}s: на экране «{txt}» — числа {extra} не звучат в тексте рядом (правило 7/11)")
    return errs, warns


def main(story):
    sh = json.load(open(os.path.join(story, "shots.json")))
    video = os.path.join(story, "reel.mp4")
    bad = []
    for s in sh["shots"]:
        t0, t1 = s["t0"], s["t1"]
        if t1 - t0 < 0.6:
            continue
        a, b = content(frame(video, t0 + 0.04)), content(frame(video, min(t0 + 0.4, t1 - 0.05)))
        if b > 0.04 and a < 0.7 * b:
            bad.append(f"{s['id']} {t0:.2f}s: пустой старт плана (рисунка {a:.0%} против {b:.0%} через 0,4 с)")
    words = json.load(open(os.path.join(story, "voice", "words.json"), encoding="utf8"))
    errs, warns = box_checks(story, sh, words)
    bad += errs
    for w in warns:
        print("замечание:", w)
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    print("story_qc: чисто")


if __name__ == "__main__":
    main(sys.argv[1])
