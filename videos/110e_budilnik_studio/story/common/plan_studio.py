"""План рилса-истории по голосу (студия; обобщение plan_base.py рилсов 111–136): shots.json и sound.json из voice/words.json.

plan.py рилса:
    import plan_studio
    P = [  # (id, сцена, начало, хлёст, что в кадре[, опции])
        ("s01", "hook", 0.0, False, "ХУК: …", {"events": [("hit", 2)]}),
        ("s02", "pain", 4, True, "«…»: …"),          # начало — индекс слова (склейка на его начале) или секунды (float)
        ("s18", "loop", None, True, "ПЕТЛЯ: кадр хука"),  # None — после последнего слова
    ]
    def extra(W, WE, T, T1, end):                       # надписи (как в 129–136): title, kot, label, label2
        return {"title": {...}, "kot": {...}}
    def sfx(W, T): return [("swoosh", "почему", {"t": T["s02"]}), ("level_up", "почему", {"word": 30})]   # по желанию
    plan_studio.build(HERE, "NNN «Тема»", P, extra, sfx, keys=[…])

Опции плана: events — [(вид, слово | секунды[, почему])] для автозвука (studio/engine/sfx.py: fly, cut, hit, text, type,
win, meme, fail, glitch); group — папка сцены (по умолчанию ext_a); closeup — осознанный крупный план (проверка героя по
рамкам его не ругает). Ручные звуки sfx() главнее авто; авто добавляет хук (fast_whoosh + riser), свист на каждом whip,
звуки событий и надписей и закрывает тишину > 3,5 с. Нормы звука проверяются (≥ 5 на 10 с, ≥ 5 разных, тишина ≤ 3,5 с).
"""
import json
import os
import sys

COMMON = os.path.dirname(os.path.abspath(__file__))
if COMMON not in sys.path:
    sys.path.insert(0, COMMON)
try:
    from engine import sfx as SFX
except ImportError:
    sys.path.insert(1, os.path.dirname(COMMON))
    from engine import sfx as SFX


def build(here, name, P, extra=None, sfx=None, keys=None, tail=0.95, auto_sfx=True, quiet=False):
    words = json.load(open(os.path.join(here, "voice", "words.json"), encoding="utf8"))
    W = lambda i: round(words[i]["start"], 3)  # noqa: E731
    WE = lambda i: round(words[i]["end"], 3)  # noqa: E731
    end = round(WE(len(words) - 1) + tail, 2)
    shots, events = [], []
    for row in P:
        sid, scene, st, wh, what = row[:5]
        opt = row[5] if len(row) > 5 else {}
        t0 = round(WE(len(words) - 1) + 0.06, 3) if st is None else (st if isinstance(st, float) else W(st))
        s = dict(id=sid, scene=scene, t0=t0, what=what, group=opt.get("group", "ext_a"), **({"whip": True} if wh else {}))
        if opt.get("closeup"):
            s["closeup"] = True
        shots.append(s)
        events += [tuple(e) for e in opt.get("events", [])]
    for a, b in zip(shots, shots[1:]):
        a["t1"] = b["t0"]
    shots[-1]["t1"] = end
    shots[0]["hook"] = True
    shots[0]["hit_word"] = 0
    for s in shots:
        s["dur"] = round(s["t1"] - s["t0"], 2)
    T = {s["id"]: s["t0"] for s in shots}
    T1 = {s["id"]: s["t1"] for s in shots}
    spec = {"_": f"Рилс {name} (формат 4, история кодом, студия). План пересчитывает plan.py по voice/words.json.",
            "fps": 30, "size": [1080, 1920], "pad": 0.2, "end": end}
    ex = extra(W, WE, T, T1, end) if extra else {}
    spec.update(ex)
    spec["shots"] = shots
    json.dump(spec, open(os.path.join(here, "shots.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    manual = []
    for n, why, at in (sfx(W, T) if sfx else []):
        e = {"name": n, "why": why}
        e.update(at)
        manual.append(e)
    texts = [(v["t_in"], v["text"]) for k, v in ex.items() if isinstance(v, dict) and "t_in" in v and "text" in v and k != "title"]
    if keys is None:
        keys = [i for i, w in enumerate(words) if any(c.isdigit() for c in w["word"]) or "«" in w["word"]]
    out = SFX.auto(shots, words, events, texts, keys, manual) if auto_sfx else manual
    for e in out:
        e.pop("src", None)
        if "word" in e:
            e["word_text"] = words[e["word"]]["word"]
    json.dump({"_": f"Звуки рилса {name} (plan.py, авто studio/engine/sfx.py). t — пик звука; word — индекс voice/words.json. "
                    "Только assets/sfx/reels/library.json.", "keys": keys, "sfx": out},
              open(os.path.join(here, "sound.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    issues = check(shots, out, words, end)
    if not quiet:
        for s in shots:
            print(s["id"], s["scene"], s["t0"], s["t1"], s["dur"], "!!" if s["dur"] > 3.0 or s["dur"] < .7 else "")
        print("end", end, "sfx", len(out))
        for i in issues:
            print("ПЛАН:", i)
    return spec, out, issues


def check(shots, sfx_entries, words, end):
    """Нормы плана рилса-истории: первый план ≤ 1,5 с, планы 0,7–3 с, 13–20 планов, нормы звука."""
    out = []
    if shots[0]["dur"] > 1.5 + 1e-6 and len(shots) > 1 and shots[1]["t0"] > 1.5:
        out.append(f"первая склейка на {shots[1]['t0']:.2f} с (норма ≤ 1,5 с)")
    for s in shots:
        if s["dur"] > 3.0 + 1e-6:
            out.append(f"{s['id']} длится {s['dur']:.2f} с (норма ≤ 3 с)")
        if s["dur"] < .7 and s is not shots[-1]:
            out.append(f"{s['id']} длится {s['dur']:.2f} с (норма ≥ 0,7 с)")
    if not 13 <= len(shots) <= 20:
        out.append(f"планов {len(shots)} (обычно 14–18)")
    out += [m for _, m in SFX.check(sfx_entries, words, end)]
    return out
