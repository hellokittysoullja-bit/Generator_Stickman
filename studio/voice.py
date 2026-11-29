#!/usr/bin/env python3
"""Голос рилса-истории (студия): озвучка одним или несколькими голосами, автопочинка сбитых слов, общая дорожка.

    python3 studio/voice.py videos/NNN/story            # всё: голоса → починка слов → общая дорожка voice/
    python3 studio/voice.py videos/NNN/story --check    # только показать сбитые слова, ничего не писать

reel.json рилса:
  • один голос — "voice": "male2" (или без поля — Даниил по умолчанию), beats без "who": озвучка прямо в voice/;
  • несколько — у фраз "who" ("kot", "dima", "p2" …), голоса по ролям — "voices": {"kot": null, "dima": "male2"} (null —
    Даниил; по умолчанию dima → male2, остальные → Даниил). Для каждой роли пишется v_<роль>/reel.json, озвучка в
    v_<роль>/voice/, затем общая дорожка voice/voice.wav + words.json + speakers.json (порядок реплик — как в beats).
Озвучка платная (Lumean, ключ в .env) и кэшируется по тексту и шаблону: готовый голос не переозвучивается и без ключа.

Починка (владелец 21.11: «после тега Lumean теряет время 1–4 слов — выставлять по огибающей громкости»): исходные
слова — voice/words_raw.json (не трогать), исправленные — voice/words.json. Слово сбито, если оно вне звука своей
фразы, идёт назад во времени, длится < 0,03 с или > 1,6 с; подряд идущие сбитые слова раскладываются по звучащим
кускам между исправными соседями пропорционально числу букв.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
SR = 48000
GAP = 0.22          # пауза между репликами в общей дорожке (voice_merge.py рилсов 126–136)
THR = 0.03          # огибающая: звук, если RMS 20 мс выше (voice.wav нормирован к −16 LUFS)
DEFAULT_VOICE = {"dima": "male2"}


def nwords(s):
    import reel
    return len(reel.tokens([{"text": s}])[0])


# ─── огибающая и фразы ───
def envelope(wav, sr=8000, hop=80):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    r = np.sqrt(np.convolve(a * a, np.ones(160) / 160, "same"))[::hop]
    return r, sr / hop          # значения, кадров в секунду (100)


def regions(env, fps, n, thr=THR, min_gap=.2):
    """n звучащих кусков — фразы: границы по n−1 самым длинным паузам (fixalign2.py рилсов 120/126)."""
    act = np.where(env > thr)[0]
    if len(act) == 0:
        return []
    gaps = [(q - p, p, q) for p, q in zip(act[:-1], act[1:]) if q - p > min_gap * fps]
    gaps = sorted(sorted(gaps, reverse=True)[:max(0, n - 1)], key=lambda g: g[1])
    b = [act[0]] + [x for g in gaps for x in (g[1], g[2])] + [act[-1]]
    return [(b[2 * i] / fps, (b[2 * i + 1] + 1) / fps) for i in range(len(b) // 2)]


def _letters(w):
    return max(1, len(re.sub(r"[^\w]", "", w["word"])))


def fix_words(words, counts, env, fps, thr=THR):
    """words — слова голоса, counts — число слов в каждой фразе (для отчёта). Сбитое слово: идёт назад во времени
    (начало раньше конца предыдущего исправного), длится < 0,02 с или > 1,6 с, стоит в тишине (звука под ним < 10 %) или
    без времени. Подряд идущие сбитые слова раскладываются по звучащим кадрам между исправными соседями пропорционально
    числу букв. Возвращает (исправленные, отчёт)."""
    out = [dict(w) for w in words]
    rep = []
    n = len(out)
    act_all = np.where(env > thr)[0]
    t_on = act_all[0] / fps if len(act_all) else 0.0
    t_off = (act_all[-1] + 1) / fps if len(act_all) else len(env) / fps

    def voiced(s, e):
        a, b = int(s * fps), max(int(s * fps) + 1, int(e * fps))
        seg = env[max(0, a):min(len(env), b)]
        return float((seg > thr).mean()) if len(seg) else 0.0

    bad, why = [], []
    prev_end = t_on - .1
    for w in out:
        s, e = w.get("start"), w.get("end")
        hard = s is None or e is None or e - s < .02 or e - s > 1.6 or s < prev_end - .05 or s < t_on - .12 or e > t_off + .2
        soft = not hard and e - s >= .05 and voiced(s, e) < .1
        bad.append(hard or soft)
        why.append("hard" if hard else ("silence" if soft else ""))
        if not (hard or soft):
            prev_end = e
    j = 0
    while j < n:
        if not bad[j]:
            j += 1
            continue
        k = j
        while k < n and bad[k]:
            k += 1
        left = out[j - 1]["end"] + .02 if j > 0 else t_on
        right = out[k]["start"] - .02 if k < n else t_off
        fr = np.arange(int(left * fps), max(int(left * fps) + 2, int(right * fps)))
        on = env[np.clip(fr, 0, len(env) - 1)] > thr
        runs, r0 = [], None                     # звучащие куски в просвете
        for q, v in zip(fr, on):
            if v and r0 is None:
                r0 = q
            if not v and r0 is not None:
                runs.append((r0, q))
                r0 = None
        if r0 is not None:
            runs.append((r0, fr[-1] + 1))
        edge = fr[0] + 2
        while j > 0 and runs and runs[0][0] <= edge:     # хвост звука предыдущего слова (с провалами ≤ 0,03 с) — не наш
            edge = runs[0][1] + 3
            runs = runs[1:]
        if not runs:
            if all(x == "silence" for x in why[j:k]):
                j = k                           # звука в просвете нет вовсе: слово оставить, где стояло
                continue
            span = min(right - left, .12 * (k - j))
            runs = [(int((right - span) * fps), max(int((right - span) * fps) + 2, int(right * fps)))]
        act = np.concatenate([np.arange(a, b) for a, b in runs])
        L = np.array([_letters(w) for w in out[j:k]], float)
        cum = np.concatenate([[0], np.cumsum(L)]) / L.sum()
        idx = np.clip((cum * (len(act) - 1)).round().astype(int), 0, len(act) - 1)
        for m in range(k - j):
            s_ = act[idx[m]] / fps
            e_ = act[idx[m + 1]] / fps - (.01 if m < k - j - 1 else -1 / fps)
            old = (out[j + m].get("start"), out[j + m].get("end"))
            out[j + m]["start"], out[j + m]["end"] = round(float(s_), 3), round(float(max(s_ + .04, e_)), 3)
            rep.append(f"«{out[j + m]['word']}»: {old[0]}–{old[1]} → {out[j + m]['start']}–{out[j + m]['end']}")
        j = k
    return out, rep


# ─── озвучка ───
def roles(spec):
    whos = [b.get("who") for b in spec["beats"]]
    if not any(whos) or len({w for w in whos if w}) < 2:
        return None
    return list(dict.fromkeys(w for w in whos if w))


def sig_of(vdir):
    """Подпись голоса как у reel_voice.build: шаблон + текст с тегами."""
    import reel_voice as RV
    spec = json.load(open(os.path.join(vdir, "reel.json"), encoding="utf8"))
    tpl = RV.voice_template(spec.get("voice"))
    text = "\n".join(RV.phrase_texts(spec["beats"]))
    return hashlib.sha1(f"{tpl}\n{text}".encode()).hexdigest()[:16]


def tts(vdir):
    """Озвучить, если голоса для этого текста ещё нет (кэш reel_voice по подписи). Без ключа — только из кэша."""
    meta = os.path.join(vdir, "voice", "meta.json")
    try:
        if os.path.exists(meta) and json.load(open(meta, encoding="utf8")).get("sig") == sig_of(vdir):
            return False
    except (SystemExit, KeyError, ValueError):
        pass
    subprocess.check_call([sys.executable, os.path.join(REPO, "scripts", "reel_voice.py"), vdir])
    return True


def fix_dir(vdir, check=False):
    """Починить слова одного голоса: voice/words_raw.json → voice/words.json. Возвращает отчёт."""
    vd = os.path.join(vdir, "voice")
    raw = os.path.join(vd, "words_raw.json")
    meta = json.load(open(os.path.join(vd, "meta.json"), encoding="utf8")) if os.path.exists(os.path.join(vd, "meta.json")) else {}
    mark = os.path.join(vd, "words_raw.sig")
    if not os.path.exists(raw) or (os.path.exists(mark) and open(mark).read().strip() != meta.get("sig", "")):
        shutil.copy(os.path.join(vd, "words.json"), raw)
        open(mark, "w").write(meta.get("sig", ""))
    words = json.load(open(raw, encoding="utf8"))
    spec = json.load(open(os.path.join(vdir, "reel.json"), encoding="utf8"))
    counts = [nwords(b["text"]) for b in spec["beats"]]
    env, fps = envelope(os.path.join(vd, "voice.wav"))
    fixed, rep = fix_words(words, counts, env, fps)
    pins = os.path.join(vd, "words_pin.json")         # ручная поправка: {"индекс слова": [начало, конец]}
    if os.path.exists(pins):
        for k, (s_, e_) in json.load(open(pins, encoding="utf8")).items():
            fixed[int(k)].update(start=float(s_), end=float(e_))
            rep.append(f"«{fixed[int(k)]['word']}»: закреплено вручную {s_}–{e_}")
    if not check:
        json.dump(fixed, open(os.path.join(vd, "words.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    return rep


def write_roles(story, spec):
    """v_<роль>/reel.json из общих beats (текст и теги voice каждой реплики своей роли)."""
    rs = roles(spec)
    voices = dict(DEFAULT_VOICE, **spec.get("voices", {}))
    for r in rs:
        d = os.path.join(story, f"v_{r}")
        os.makedirs(d, exist_ok=True)
        beats = []
        for b in spec["beats"]:
            if b.get("who") == r:
                nb = {"text": b["text"]}
                if b.get("voice") and "[" in b["voice"]:
                    nb["voice"] = b["voice"]
                beats.append(nb)
        sub = {"_": f"реплики «{r}» (studio/voice.py из reel.json)", "beats": beats}
        if voices.get(r):
            sub["voice"] = voices[r]
        p = os.path.join(d, "reel.json")
        old = json.load(open(p, encoding="utf8")) if os.path.exists(p) else None
        same_text = old and [b["text"] for b in old.get("beats", [])] == [b["text"] for b in beats]
        if not same_text or old.get("voice") != sub.get("voice"):     # тот же текст — свой файл роли (с его тегами) не трогаем
            json.dump(sub, open(p, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    return rs


def load_pcm(wav):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def merge(story, spec, gap=GAP):
    """Общая дорожка из голосов ролей (voice_merge.py рилсов 126–136): реплика вырезается по времени её слов, реплики
    подряд с паузой gap. Пишет voice/voice.wav, words.json, speakers.json."""
    src = {r: (load_pcm(os.path.join(story, f"v_{r}", "voice", "voice.wav")),
               json.load(open(os.path.join(story, f"v_{r}", "voice", "words.json"), encoding="utf8"))) for r in roles(spec)}
    pos = {r: 0 for r in src}
    out, words, spk = [], [], []
    t = 0.0
    for b in spec["beats"]:
        r = b["who"]
        a, W = src[r]
        i0 = pos[r]
        n = nwords(b["text"])
        ws = W[i0:i0 + n]
        pos[r] = i0 + n
        nxt = W[i0 + n]["start"] if i0 + n < len(W) else len(a) / SR
        s0 = max(0.0, ws[0]["start"] - .06)
        s1 = min(len(a) / SR, max(ws[-1]["end"] + .22, min(nxt - .04, ws[-1]["end"] + .35)))
        seg = a[int(s0 * SR):int(s1 * SR)].copy()
        f = int(.01 * SR)
        seg[:f] *= np.linspace(0, 1, f)[:, None]
        seg[-f:] *= np.linspace(1, 0, f)[:, None]
        for w in ws:
            words.append({"word": w["word"], "start": round(t + w["start"] - s0, 3), "end": round(t + w["end"] - s0, 3)})
        spk.append({"who": r, "text": b["text"], "start": round(t, 3), "end": round(t + len(seg) / SR, 3), "w0": len(words) - n, "w1": len(words) - 1})
        out.append(seg)
        t += len(seg) / SR
        out.append(np.zeros((int(gap * SR), 2), np.float32))
        t += gap
    audio = np.concatenate(out[:-1])
    vd = os.path.join(story, "voice")
    os.makedirs(vd, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le",
                    os.path.join(vd, "voice.wav")], input=audio.tobytes(), check=True)
    json.dump(words, open(os.path.join(vd, "words.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    json.dump(spk, open(os.path.join(vd, "speakers.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    return len(audio) / SR, len(words)


def run(story, check=False, no_fix=False):
    story = os.path.abspath(story)
    spec = json.load(open(os.path.join(story, "reel.json"), encoding="utf8"))
    rs = roles(spec)
    report = {}
    dirs = [os.path.join(story, f"v_{r}") for r in write_roles(story, spec)] if rs else [story]
    for d in dirs:
        if not check:
            tts(d)
        if not no_fix:
            report[os.path.basename(d)] = fix_dir(d, check)
    if rs and not check:
        dur, n = merge(story, spec)
        report["_merge"] = [f"общая дорожка {dur:.2f} с, слов {n}"]
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-fix", action="store_true")
    a = ap.parse_args()
    for k, v in run(a.story, a.check, a.no_fix).items():
        print(k, ":", "\n  ".join(v) if v else "все слова на месте")


if __name__ == "__main__":
    main()
