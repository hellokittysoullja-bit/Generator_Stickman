"""Автозвук по событиям сцены (студия): только звуки владельца из assets/sfx/reels/library.json, пик — на кадр события.

В plan.py (кит: plan_studio.build) звуки собираются так: ручные (sfx(W, T) — главнее всего) + авто:
  • хук: fast_whoosh 0.1 с и riser 0.2 с (как 129–136);
  • каждая склейка с whip — свист (swoosh / swoosh_deep / fast_whoosh по очереди, не два одинаковых подряд);
  • события планов: в P у плана поле events=[("hit", слово | секунды), …] — виды EVENT ниже;
  • надписи плана (extra(): title, kot, label) — звук появления;
  • тишина длиннее 3,5 с — звук на ключевом слове в её середине (keyboard_soft / fast_whoosh).
check(entries, words, end) — нормы стандарта 28 у рилсов-историй: ≥ 5 звуков на 10 с, ≥ 5 разных, тишина ≤ 3,5 с.
"""
import json
import os

EVENT = {           # вид события → звук библиотеки
    "fly": "fast_whoosh",       # влетел, прыгнул, пронёсся
    "cut": "swoosh",            # хлёст склейки
    "hit": "swoosh_deep",       # удар, приземлился, тяжёлое появилось
    "text": "keyboard_soft",    # появилась надпись, щёлкнул экран
    "type": "typing",           # печатает
    "win": "level_up",          # получилось, галочка, награда
    "meme": "shock",            # нелепость, свисток, «что?!»
    "fail": "oof",              # провал, тяжело
    "glitch": "fast_glitch",    # сбой, переворот
}
WHIPS = ("swoosh", "swoosh_deep", "fast_whoosh")
GAP_MAX = 3.5
PER10_MIN = 5.0
DISTINCT_MIN = 5
CLOSE = .12

_HERE = os.path.dirname(os.path.abspath(__file__))


def library(repo=None):
    for base in [repo] if repo else [os.path.join(_HERE, *[".."] * k) for k in range(2, 7)]:
        p = os.path.join(base, "assets", "sfx", "reels", "library.json")
        if os.path.exists(p):
            return {k: v for k, v in json.load(open(p, encoding="utf8")).items() if not k.startswith("_")}
    raise FileNotFoundError("assets/sfx/reels/library.json не найден")


def when(e, words):
    return e["t"] if "t" in e else words[e["word"]]["start"] + e.get("offset", 0.0)


def auto(shots, words, events=(), texts=(), keys=(), manual=()):
    """shots — планы (id, t0, whip, hook); events — [(вид, слово | секунды, почему)]; texts — [(секунды, что)].
    manual — ручные записи (главнее). Возвращает полный список записей sound.json, по времени."""
    out = [dict(e, src="manual") for e in manual]
    if shots and shots[0].get("hook"):
        out += [{"name": "fast_whoosh", "why": "удар хука с кадра 0", "t": 0.1, "src": "auto"},
                {"name": "riser", "why": "нарастание хука", "t": 0.2, "src": "auto"}]
    j = 0
    for s in shots[1:]:
        if s.get("whip"):
            out.append({"name": WHIPS[j % len(WHIPS)], "why": f"хлёст к плану {s['id']}", "t": round(s["t0"], 3), "src": "auto"})
            j += 1
    for ev in events:
        kind, at = ev[0], ev[1]
        why = ev[2] if len(ev) > 2 else kind
        name = EVENT.get(kind, kind)
        e = {"name": name, "why": why, "src": "auto"}
        if isinstance(at, int):
            e["word"] = at
        else:
            e["t"] = round(float(at), 3)
        if name == "typing":
            e["gain_db"] = -4
        out.append(e)
    for t, what in texts:
        out.append({"name": "keyboard_soft", "why": f"появилась надпись «{what}»", "t": round(t + .03, 3), "src": "auto"})
    out = dedup(out, words)
    end = max([w["end"] for w in words] + [0.0]) + .9
    out = fill_gaps(out, words, keys, end)
    out.sort(key=lambda e: when(e, words))
    return out


def dedup(entries, words):
    """Ручные остаются; авто-звук выкидывается, если рядом (ближе CLOSE) уже есть такой же или свист на свист, и если
    любой звук стоит ближе 0,05 с (один момент — один звук). riser не мешает остальным."""
    keep = [e for e in entries if e.get("src") == "manual"]
    swish = set(WHIPS) | {"fast_glitch"}
    for e in sorted((e for e in entries if e.get("src") != "manual"), key=lambda e: when(e, words)):
        t = when(e, words)

        def clash(k):
            d = abs(t - when(k, words))
            if "riser" in (e["name"], k["name"]) and e["name"] != k["name"]:
                return False
            return d < .05 or (d < CLOSE and (k["name"] == e["name"] or (k["name"] in swish and e["name"] in swish)))
        if not any(clash(k) for k in keep):
            keep.append(e)
    return keep


def fill_gaps(entries, words, keys, end, gap=GAP_MAX):
    alt = ("keyboard_soft", "fast_whoosh")
    for _ in range(40):
        ts = sorted([0.0] + [when(e, words) for e in entries] + [end])
        holes = [(b - a, a, b) for a, b in zip(ts, ts[1:]) if b - a > gap]
        if not holes:
            break
        _, a, b = max(holes)
        mid = (a + b) / 2
        cand = [i for i in (keys or range(len(words))) if a + .3 < words[i]["start"] < b - .3]
        if not cand:
            cand = [i for i in range(len(words)) if a + .3 < words[i]["start"] < b - .3]
        if cand:
            i = min(cand, key=lambda i: abs(words[i]["start"] - mid))
            entries.append({"name": alt[len(entries) % 2], "why": f"тишина {b - a:.1f} с: слово «{words[i]['word']}»", "word": i, "src": "auto"})
        else:
            entries.append({"name": alt[len(entries) % 2], "why": f"тишина {b - a:.1f} с", "t": round(mid, 3), "src": "auto"})
    return entries


def check(entries, words, end, lib=None):
    """[(код, текст)] нарушений норм звука."""
    lib = lib or library()
    bad = []
    for e in entries:
        if e["name"] not in lib:
            bad.append(("SFX_NOT_IN_LIBRARY", f"звука «{e['name']}» нет в library.json"))
    ts = sorted(when(e, words) for e in entries)
    if end > 0 and len(ts) / end * 10 < PER10_MIN:
        bad.append(("SFX_SPARSE", f"{len(ts) / end * 10:.1f} звука на 10 с (норма ≥ {PER10_MIN:g})"))
    if len({e['name'] for e in entries}) < DISTINCT_MIN:
        bad.append(("SFX_FEW_KINDS", f"{len({e['name'] for e in entries})} разных звуков (норма ≥ {DISTINCT_MIN})"))
    pts = [0.0] + ts + [end]
    g = max(b - a for a, b in zip(pts, pts[1:]))
    if g > GAP_MAX + 1e-6:
        bad.append(("SFX_SILENCE", f"тишина без звуков {g:.1f} с (норма ≤ {GAP_MAX})"))
    return bad
