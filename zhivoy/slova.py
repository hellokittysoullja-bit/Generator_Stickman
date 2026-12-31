"""Слова ролика с секундами: python3 zhivoy/slova.py videos/NN [ПАПКА] → ПАПКА/slova.json (без ПАПКИ — videos/NN/zhivoy)

Берёт разметку озвучки от scripts/lumean_one_take.py с поправкой fix_pauses.py: media_plan/alignment, section_offsets, pause_cuts.
Формат: [{"n": номер, "t": текст, "on": начало, "end": конец, "w": [{"word", "start", "end"}, …]}, …], время от начала audio_fixed."""

import json
import os
import sys

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(R, 'scripts'))


def slova(video):
    from long_anchors import word_times

    return [{'n': i + 1, 't': ' '.join(w['word'] for w in ws), 'on': round(ws[0]['start'], 3), 'end': round(ws[-1]['end'], 3),
             'w': [{'word': w['word'], 'start': round(w['start'], 3), 'end': round(w['end'], 3)} for w in ws]}
            for i, ws in enumerate(word_times(video)) if ws]


if __name__ == '__main__':
    video = sys.argv[1].rstrip('/')
    kuda = sys.argv[2].rstrip('/') if len(sys.argv) > 2 else video + '/zhivoy'
    L = slova(video)
    if not L:
        raise SystemExit('нет разметки слов: проверь media_plan/alignment и section_offsets.json')
    os.makedirs(kuda, exist_ok=True)
    json.dump(L, open(kuda + '/slova.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{kuda}/slova.json: фраз {len(L)}, слов {sum(len(f["w"]) for f in L)}, до {L[-1]["end"]:.1f} с')
