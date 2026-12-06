#!/usr/bin/env python3
"""Черновой голос рилса-истории, пока Lumean недоступен (06.12: ключ отклонён, владелец в отъезде).

    python3 scripts/story_voice_placeholder.py videos/NNN/story

Пишет voice/voice.wav (тишина) и voice/words.json с оценкой времени слов по слогам (темп Даниила по рилсам 33–48:
~0,135 с на слог, пауза между фразами 0,35 с) и метку voice/PLACEHOLDER. С ним работают шаги студии, которым нужен
только план: `--only plan`, `--only must`, `--only frames`, `--frame sNN`. План в студии привязан к индексам слов,
поэтому сцены после настоящего голоса не переписываются: удалить voice/ целиком и запустить студию заново — голос
закажется, клипы перерисуются по новому времени.

Чистовой рилс с этим голосом не собирать: метка PLACEHOLDER — знак, что голоса нет. Существующий код студии не
меняется; инструмент отдельный и ничего не трогает, кроме voice/ указанной папки (и только если там нет настоящего
голоса).
"""
import json
import os
import re
import subprocess
import sys

SYL = 0.135     # секунд на слог (сверено: рилсы 38, 40, 46 — 0,36–0,39 с на слово)
WORD_GAP = 0.05
PHRASE_GAP = 0.35
VOWELS = "аеёиоуыэюяaeiouy"


def words_of(text):
    return [w for w in re.split(r"\s+", text.strip()) if w]


def dur(word):
    n = sum(ch in VOWELS for ch in word.lower())
    return max(1, n) * SYL + (0.12 if word[-1:] in ".!?," else 0)


def main():
    story = sys.argv[1]
    vd = os.path.join(story, "voice")
    if os.path.exists(os.path.join(vd, "voice.wav")) and not os.path.exists(os.path.join(vd, "PLACEHOLDER")):
        sys.exit("в voice/ уже настоящий голос — не трогаю")
    beats = json.load(open(os.path.join(story, "reel.json")))["beats"]
    t, out = 0.15, []
    for b in beats:
        for w in words_of(b["text"]):
            d = dur(w)
            out.append({"word": w, "start": round(t, 3), "end": round(t + d, 3)})
            t += d + WORD_GAP
        t += PHRASE_GAP
    os.makedirs(vd, exist_ok=True)
    json.dump(out, open(os.path.join(vd, "words.json"), "w"), ensure_ascii=False, indent=1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{t + 0.5:.2f}",
                    os.path.join(vd, "voice.wav")], check=True)
    open(os.path.join(vd, "PLACEHOLDER"), "w").write("черновой голос: заменить настоящим (удалить voice/ и запустить студию)\n")
    print(f"черновой голос: {len(out)} слов, {t:.1f} с")


if __name__ == "__main__":
    main()
