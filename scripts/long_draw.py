#!/usr/bin/env python3
"""Рисованные сцены-объяснялки длинного ролика (владелец 04.12: «навсегда… подбираться по смыслу… не надо
использовать просто так где угодно батарейку, если ничего не сказано о том, что именно этим надо показать»).

План edit.json с полем

    "stage": {"type": "draw", "kind": "<вид>", "why": "что зритель видит и зачем", ...}

рисует на бумаге тушью (scripts/long_motion.py) то, что говорит голос: деления, доли, кривые, шаги — на своих
словах ("at"). Сцена занимает время плана целиком вместо картинки: дорогих рисунков нужно меньше.

ВИДЫ И КОГДА ИХ СТАВИТЬ (MEANING — то, что обязано звучать в тексте картинки; иначе long_rules не пропустит):
  battery    запас сил, энергии, заряд, «осталось N %»          fills: [{"n", "tone", "at", "sound"?}], segments
  people     доля людей: «каждый пятый», «1 из 100», «N %»       rows, cols, special (котик — «ты»), fill_at, fill_n?
  graph      что-то меняется со временем, две линии расходятся   curves: [{"pts", "tone", "at", "sec", "label", "label_xy"}]
  bars       сравнение величин: «втрое больше», «меньше, чем»    bars: [{"value" 0..1, "tone", "label", "at"}]
  pie        часть целого: половина, треть, доля, «N %»          share, at, tone, label
  scales     выбор, перевешивает, одно против другого            left/right: {"label", "at", "tone"}, tip, tip_at
  timeline   события во времени: годы, дни, «сначала… потом»     marks: [{"x" 0..1, "label", "at"}]
  cycle      замкнутый круг: снова, опять, каждый раз, по кругу  nodes: [{"label", "at"}], loop_at
  steps      шаги, этапы, ступени, по порядку                     steps: [{"label", "at"}] снизу вверх
  timer      сколько времени: минуты, секунды, «за N минут»      share (доля круга), at, sec, label
  checklist  список дел, пункты, «сделал — галочка»              items: [{"label", "at", "check_at"?}]

У каждого элемента может быть "sound" (звук владельца) — он встаёт на кадр появления. Подписи внутри — от руки, тушью.
Числа на рисунке — только те, что звучат (как у надписей: число без источника не рисуется).

Шкала поверх картинки (не сцена, а слой на рисунке): план с полем
    "overlay": {"kind": "meter", "box": [x0, y0, x1, y1] (px экрана 1920×1080), "hits": ["слово", …],
                "steps": [доля после удара, …], "tone": "red", "why": …}
— «страх слабеет с каждым разом»: шкала убывает рывками на словах, на каждом — вспышка и лучи тушью."""
import re

import long_motion as M

KINDS = ("battery", "people", "graph", "bars", "pie", "scales", "timeline", "cycle", "steps", "timer", "checklist")
# слова, без которых приём не по смыслу (основа слова, регистр не важен); проверка — по тексту фраз картинки
MEANING = {
    "battery": (r"сил|энерги|заряд|батаре|запас|ресурс|осталось|процент|%|выдох|устал", "запас сил, энергия, заряд"),
    "people": (r"\d|каждый|кажд|из ста|из десяти|процент|%|людей|человек|большинств|почти все|\bвсе\b|многие|половин",
               "доля людей: число, «каждый пятый», «большинство»"),
    "graph": (r"со временем|растёт|растет|падает|снижа|сначала|потом|чем дальше|кривая|рост|спад|уходит|тает|"
              r"с каждым|год|недел|месяц|день", "изменение во времени"),
    "bars": (r"больше|меньше|чем|чаще|реже|слабее|сильнее|ярче|вместо|в \d|вдвое|втрое|раз[а]? |сравн|выше|ниже", "сравнение величин"),
    "pie": (r"половин|трет|четверт|доля|част|процент|%|из \d", "часть целого"),
    "scales": (r"против|перевеш|выбор|вместо|или|важнее|баланс|взвес|сильнее|победит|чаша", "выбор, одно против другого"),
    "timeline": (r"\d|лет|год|день|дня|недел|месяц|утро|вечер|сначала|потом|раньше|позже|когда|вчера|завтра",
                 "события во времени"),
    "cycle": (r"снова|опять|круг|каждый раз|повтор|замкнут|цикл|по новой|заново|и так", "повтор по кругу"),
    "steps": (r"шаг|ступен|сначала|потом|дальше|этап|первое|второе|третье|по порядку|лестниц", "шаги по порядку"),
    "timer": (r"минут|секунд|час|время|таймер|быстро|долго|\d", "сколько времени"),
    "checklist": (r"список|пункт|план|сделал|галочк|дела|первое|второе|три|дел[ао]|задач|почему.+почему", "список дел"),
}
DRAW_MIN_SEC = 2.5        # меньше — зритель не успевает понять рисунок
TONES = tuple(M.TONE)


def meaning_ok(kind, text):
    return bool(re.search(MEANING[kind][0], text.lower()))


def check(spec):
    """Ошибки формы сцены draw (список строк)."""
    err = []
    k = spec.get("kind")
    if k not in KINDS:
        return [f"вид рисунка «{k}» — один из: {', '.join(KINDS)}"]
    why = (spec.get("why") or "").strip()
    if len(why.split()) < 3:
        err.append(f"у рисунка {k} нет why по смыслу (что именно он показывает из сказанного)")

    def tones(objs):
        for o in objs:
            if o.get("tone") and o["tone"] not in TONES:
                err.append(f"тон «{o['tone']}» — один из {', '.join(TONES)}")

    need = {"battery": "fills", "graph": "curves", "bars": "bars", "timeline": "marks", "cycle": "nodes",
            "steps": "steps", "checklist": "items"}
    if k in need:
        els = spec.get(need[k]) or []
        if not els:
            err.append(f"у рисунка {k} нет {need[k]}")
        tones(els)
        lim = {"bars": (2, 5), "timeline": (2, 6), "cycle": (3, 5), "steps": (2, 6), "checklist": (2, 5), "graph": (1, 3)}
        if k in lim and els and not lim[k][0] <= len(els) <= lim[k][1]:
            err.append(f"у рисунка {k} элементов {len(els)} — от {lim[k][0]} до {lim[k][1]}, иначе мелко")
        for e in els:
            if len((e.get("label") or "").split()) > 3:
                err.append(f"подпись «{e['label']}» длиннее трёх слов")
    if k == "battery" and sum(int(f.get("n", 0)) for f in spec.get("fills") or []) > int(spec.get("segments", 10)):
        err.append("делений в fills больше, чем segments")
    if k in ("pie", "timer") and not 0 < float(spec.get("share", 0)) <= 1:
        err.append(f"у рисунка {k} share — доля от 0 до 1")
    if k == "scales" and not (spec.get("left") and spec.get("right")):
        err.append("у весов нужны обе чаши: left и right")
    return err


def times(spec, word_time, t0):
    """Слова -> секунды от начала плана (на месте, поля t*)."""
    def wt(at, default=0.0):
        return max(0.0, word_time(at) - t0) if at else default
    k = spec["kind"]
    spec["t_in"] = wt(spec.get("at"), 0.0)
    for key in ("fills", "curves", "bars", "marks", "nodes", "steps", "items"):
        for i, e in enumerate(spec.get(key) or []):
            e["t"] = wt(e.get("at"), -0.3 if i == 0 else 0.4*i)   # первый без слова — уже стоит: сцена не пустая
            if e.get("check_at"):
                e["check_t"] = wt(e["check_at"])
    for side in ("left", "right"):
        if spec.get(side):
            spec[side]["t"] = wt(spec[side].get("at"), 0.2)
    for key in ("fill_at", "tip_at", "loop_at"):
        if spec.get(key):
            spec[key.replace("_at", "_t")] = wt(spec[key])
    if k in ("pie", "timer"):
        spec["t_run"] = wt(spec.get("at"), 0.6)
    return spec


def _elements(spec):
    k = spec["kind"]
    if k == "battery":
        return spec.get("fills") or []
    if k == "scales":
        return [s for s in (spec.get("left"), spec.get("right")) if s]
    for key in ("curves", "bars", "marks", "nodes", "steps", "items"):
        if spec.get(key):
            return spec[key]
    return []


def beats(spec):
    """Моменты на экране (секунды от начала плана): к ним прилипает звук слова (long_sfx.snap)."""
    out = [e["t"] for e in _elements(spec) if "t" in e]
    out += [spec[k] for k in ("fill_t", "tip_t", "loop_t", "t_run") if spec.get(k) is not None]
    return sorted(out)


def sounds(spec):
    """[(секунды от начала плана, звук, why)]."""
    out = [(e["t"], e["sound"], f"рисунок {spec['kind']}: {e.get('label') or 'элемент'}")
           for e in _elements(spec) if e.get("sound") and "t" in e]
    for k in ("fill", "tip", "loop"):
        if spec.get(f"{k}_sound") and spec.get(f"{k}_t") is not None:
            out.append((spec[f"{k}_t"], spec[f"{k}_sound"], f"рисунок {spec['kind']}: {k}"))
    if spec.get("sound") and spec.get("t_run") is not None and spec["kind"] in ("pie", "timer"):
        out.append((spec["t_run"], spec["sound"], f"рисунок {spec['kind']}"))
    return out


class Draw:
    """Сцена draw: кадр в момент t плана."""

    def __init__(self, spec, dur):
        k, s = spec["kind"], spec
        if k == "battery":
            fills = []
            for g in s.get("fills") or []:
                fills += [(g["t"] + 0.13*j, g.get("tone", "orange")) for j in range(int(g.get("n", 1)))]
            self.obj = M.Battery(n=int(s.get("segments", 10)), t_draw=s["t_in"] - 0.3, fills=fills)
        elif k == "people":
            rows, cols = int(s.get("rows", 7)), int(s.get("cols", 13))
            special = rows*cols - 4 if s.get("special", True) else -1
            self.obj = M.People(rows=rows, cols=cols, cy=M.H*0.56, cell=min(92, 1500/cols, 760/rows/1.22),
                                t_in=s["t_in"] - 0.2, t_fill=s.get("fill_t", s["t_in"] + 1.0),
                                fill_sec=float(s.get("fill_sec", 1.8)), special=special)
        elif k == "graph":
            self.obj = M.Graph(t_axes=s["t_in"] - 0.6, xlabel=s.get("xlabel", "время"), curves=[
                {"pts": c["pts"], "tone": c.get("tone", "red"), "t0": c["t"], "t1": c["t"] + float(c.get("sec", 1.3)),
                 "label": c.get("label"), "at": c.get("label_xy", [0.5, 0.5])} for c in s["curves"]])
        elif k == "bars":
            self.obj = M.Bars([{"value": float(b["value"]), "tone": b.get("tone", "grey"), "label": b.get("label"),
                                "t": b["t"]} for b in s["bars"]])
        elif k == "pie":
            self.obj = M.Pie(float(s["share"]), s["t_run"], tone=s.get("tone", "orange"), label=s.get("label"),
                             t_draw=s["t_in"] - 0.3)
        elif k == "scales":
            self.obj = M.Scales(s["left"], s["right"], tip=-1 if s.get("tip") == "left" else 1, tip_t=s.get("tip_t"))
        elif k == "timeline":
            self.obj = M.Timeline(s["marks"], t_draw=s["t_in"] - 0.3)
        elif k == "cycle":
            self.obj = M.Cycle(s["nodes"], t_loop=s.get("loop_t"))
        elif k == "steps":
            self.obj = M.Steps(s["steps"])
        elif k == "timer":
            self.obj = M.Timer(float(s["share"]), s["t_run"], run_sec=float(s.get("sec", 2.0)), tone=s.get("tone", "green"),
                               label=s.get("label"))
        elif k == "checklist":
            self.obj = M.Checklist(s["items"])
        else:
            raise ValueError(k)

    def frame(self, t):
        return self.obj.frame(t)


class Overlay:
    """Слой поверх рисунка (сейчас — шкала meter)."""

    def __init__(self, spec, word_time, t0):
        hits = [max(0.0, word_time(w) - t0) for w in spec.get("hits") or []]
        self.obj = M.Meter(box=tuple(spec["box"]), hits=hits, steps=spec.get("steps"), tone=spec.get("tone", "red"),
                           t_in=max(0.0, word_time(spec["at"]) - t0) if spec.get("at") else 0.0)
        self.hits = hits

    def apply(self, f, t):
        return self.obj.frame(t, f)
