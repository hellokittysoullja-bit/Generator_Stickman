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

import long_polish  # noqa: E402

KINDS = ("battery", "people", "graph", "bars", "pie", "scales", "timeline", "cycle", "steps", "timer", "checklist") \
    + long_polish.DRAW_KINDS          # 05.12: виды из пачек владельца (поиск, документ, телефон, термометр…)
# слова, без которых приём не по смыслу (основа слова, регистр не важен); проверка — по тексту фраз картинки
MEANING = {   # аудит 05.12: основы — с границей слова (\b), иначе «сил» находилось в «просил», «час» в «сейчас», «год» в
    # «сегодня», «или» в «решили», «три» в «внутри» — правило «только по смыслу» почти не держало
    "battery": (r"\bсил[аыуе]?\b|энерги|\bзаряд(?!к)|батаре|\bзапас|\bресурс|\bосталось\b|процент|%|\bвыдох|\bустал",
                "запас сил, энергия, заряд"),
    "people": (r"\b\d+\s*(из|%)|\bкажд(ый|ая|ое)\s+(второй|третий|четвёртый|пятый|десятый)|\bиз (ста|десяти|тысячи)\b|"
               r"процент|\bлюд|\bчеловек|большинств|\bпочти все\b|\bвсе\b|\bмногие\b|половин",
               "доля людей: число, «каждый пятый», «большинство»"),
    "graph": (r"со временем|\bраст(ёт|ет|ут)\b|\bпада(ет|ют)\b|снижа|\bсначала\b|\bпотом\b|чем дальше|кривая|\bрост\b|"
              r"\bспад|\bуходит\b|\bтает\b|с каждым|\bнедел|\bмесяц|\bгод(а|ы|у)?\b|\bлет\b|\bпосле\b|\bминут",
              "изменение во времени"),
    "bars": (r"\bбольше\b|\bменьше\b|\bчем\b|\bчаще\b|\bреже\b|\bслабее\b|\bсильнее\b|\bярче\b|\bвместо\b|"
             r"\bв \d+ раз|\bвдвое\b|\bвтрое\b|\bраза?\b|\bсравн|\bвыше\b|\bниже\b", "сравнение величин"),
    "pie": (r"половин|\bтрет(ь|и)\b|\bчетверт|\bдол(я|и|ю)\b|\bчасть\b|\bчасти\b|процент|%|\bиз \d", "часть целого"),
    "scales": (r"\bпротив\b|перевеш|\bвыбор|\bвместо\b|\bили\b|\bважнее\b|баланс|взвес|\bсильнее\b|победит|\bчаш",
               "выбор, одно против другого"),
    "timeline": (r"\b\d+\b|\bлет\b|\bгод(а|ы|у)?\b|\bдень\b|\bдня\b|\bнедел|\bмесяц|\bутр|\bвечер|\bсначала\b|"
                 r"\bпотом\b|\bраньше\b|\bпозже\b|\bкогда\b|\bвчера\b|\bзавтра\b|понедельник|праздник",
                 "события во времени"),
    "cycle": (r"\bснова\b|\bопять\b|\bкруг|каждый раз|повтор|замкнут|\bцикл|по новой|\bзаново\b|\bи так\b",
              "повтор по кругу"),
    "steps": (r"\bшаг|\bступен|\bсначала\b|\bпотом\b|\bдальше\b|\bэтап|\bпервое\b|\bвторое\b|\bтретье\b|по порядку|"
              r"\bлестниц", "шаги по порядку"),
    "timer": (r"\bминут|\bсекунд|\bчас(а|ов)?\b|\bвремя\b|\bтаймер|\bбыстро\b|\bдолго\b", "сколько времени"),
    "checklist": (r"\bсписок|\bпункт|\bплан\b|\bсделал|\bгалочк|\bдела\b|\bдело\b|\bпервое\b|\bвторое\b|\bтри\b|"
                  r"\bзадач|\bпочему\b.+\bпочему\b", "список дел"),
}
DRAW_MIN_SEC = 2.5        # меньше — зритель не успевает понять рисунок
TONES = tuple(M.TONE)


MEANING.update(long_polish.DRAW_MEANING)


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
    if k == "graph" and any(float(c.get("sec", 1.3)) <= 0 for c in spec.get("curves") or []):
        err.append("у кривой графика sec — время, за которое её ведёт перо, больше нуля")
    if k == "people" and (int(spec.get("rows", 7)) < 2 or int(spec.get("cols", 13)) < 3):
        err.append("сетка людей: rows ≥ 2 и cols ≥ 3 (котик-«ты» стоит в последнем ряду)")
    if k in ("pie", "timer") and float(spec.get("sec", 1.0)) <= 0:
        err.append(f"у рисунка {k} sec больше нуля")
    if k in long_polish.DRAW_KINDS:
        err += long_polish.draw_check(spec)
    for e in _elements(spec):
        if e.get("sound") and not e.get("at"):
            err.append("звук у элемента без слова at: элемент стоит с начала плана — звук ставится на склейку плана")
    return err


def words_of(spec):
    """Все слова at рисунка (для проверки, что они звучат в клипе картинки)."""
    out = [spec.get(k) for k in ("at", "fill_at", "tip_at", "loop_at", "tap_at")]
    for e in _elements(spec):
        out += [e.get("at"), e.get("check_at")]
    return [w for w in out if w]


def times(spec, word_time, t0):
    """Слова -> секунды от начала плана (на месте, поля t*)."""
    def wt(at, default=0.0):
        return max(0.0, word_time(at) - t0) if at else default
    k = spec["kind"]
    spec["t_in"] = wt(spec.get("at"), 0.0)
    for key in ("fills", "curves", "bars", "marks", "nodes", "steps", "items", "levels"):
        for i, e in enumerate(spec.get(key) or []):
            e["t"] = wt(e.get("at"), -0.3 if i == 0 else 0.4*i)   # первый без слова — уже стоит: сцена не пустая
            if e.get("check_at"):
                e["check_t"] = wt(e["check_at"])
    for c in spec.get("curves") or []:                    # 07.12: точки кривой — каждая на своём слове
        for i, p in enumerate(c.get("points") or []):
            p["t"] = wt(p.get("at"), 0.0 if i == 0 else c.get("t", 0.0) + 0.6*i)
    if spec.get("verdict"):                               # 07.12: вывод на графике — на своём слове
        spec["verdict"]["t"] = wt(spec["verdict"].get("at"), 0.0)
    for side in ("left", "right"):
        if spec.get(side):
            spec[side]["t"] = wt(spec[side].get("at"), 0.2)
    for key in ("fill_at", "tip_at", "loop_at", "tap_at"):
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
    for key in ("curves", "bars", "marks", "nodes", "steps", "items", "levels"):
        if spec.get(key):
            return spec[key]
    return []


def beats(spec):
    """Моменты на экране (секунды от начала плана): к ним прилипает звук слова (long_sfx.snap)."""
    out = [e["t"] for e in _elements(spec) if "t" in e]
    out += [spec[k] for k in ("fill_t", "tip_t", "loop_t", "t_run", "tap_t") if spec.get(k) is not None]
    if spec["kind"] in long_polish.DRAW_KINDS and spec.get("t_in") is not None:
        out.append(spec["t_in"])
    # элемент без слова стоит с начала (t < 0 — только для рисования): событие на экране — начало плана, а не
    # 0,3 с внутри прошлого (аудит 05.12: фантомная склейка и звук раньше плана)
    return sorted({max(0.0, t) for t in out})


def sounds(spec):
    """[(секунды от начала плана, звук, why)]."""
    out = [(max(0.0, e["t"]), e["sound"], f"рисунок {spec['kind']}: {e.get('label') or 'элемент'}")
           for e in _elements(spec) if e.get("sound") and "t" in e]
    for k in ("fill", "tip", "loop"):
        if spec.get(f"{k}_sound") and spec.get(f"{k}_t") is not None:
            out.append((spec[f"{k}_t"], spec[f"{k}_sound"], f"рисунок {spec['kind']}: {k}"))
    if spec.get("sound") and spec.get("t_run") is not None and spec["kind"] in ("pie", "timer"):
        out.append((spec["t_run"], spec["sound"], f"рисунок {spec['kind']}"))
    if spec.get("sound") and spec["kind"] in long_polish.DRAW_KINDS:     # звук нового вида — на его слове at
        out.append((spec.get("t_in", 0.0), spec["sound"], f"рисунок {spec['kind']}"))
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
                {"pts": c.get("pts") or [(p["x"], p["y"]) for p in c["points"]], "tone": c.get("tone", "red"),
                 "t0": c["t"], "t1": c["t"] + float(c.get("sec", 1.3)), "points": c.get("points"),
                 "label": c.get("label"), "at": c.get("label_xy", [0.5, 0.5])} for c in s["curves"]])
        elif k == "bars":
            self.obj = M.Bars([{"value": float(b["value"]), "tone": b.get("tone", "grey"), "label": b.get("label"),
                                "value_label": b.get("value_label"), "t": b["t"]} for b in s["bars"]],
                              pop=bool(s.get("pop", s.get("presenter"))))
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
        elif k in long_polish.DRAW_KINDS:
            self.obj = long_polish.DrawScene(s, dur)
        else:
            raise ValueError(k)

        self.presenter = None
        if s.get("presenter"):                     # 07.12: рисунок на листе в клетку справа, кот-ведущий слева
            self.presenter = Presenter(s, dur)

        self.verdict = s.get("verdict")

    def frame(self, t):
        f = self.obj.frame(t)
        f = self.presenter.frame(f, t) if self.presenter else f
        return verdict(f, self.verdict, t, bool(self.presenter)) if self.verdict else f


_VERDICT = {}


def _verdict_glyph(text, tone, side):
    """Глиф вывода; на листе с котом — в колонку над котом (≤ 640 px шириной): слова переносятся строками."""
    import long_anchors
    key = (text, tone, side)
    if key in _VERDICT:
        return _VERDICT[key]
    size = 96 if side else 116
    lines, cur = [], []
    for w in text.split():
        g = long_anchors.glyph(" ".join(cur + [w]), size, tone)
        if cur and side and g.shape[1] > 640:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    lines.append(" ".join(cur))
    gs = [long_anchors.glyph(ln, size, tone) for ln in lines]
    w = max(g.shape[1] for g in gs)
    step = int(size*1.02)
    h = step*(len(gs) - 1) + gs[-1].shape[0]
    pad = int(0.25*max(w, h))                          # запас под отскок и наклон: глиф не режется рамкой
    out = M.np.zeros((h + 2*pad, w + 2*pad, 4), M.np.float32)
    for k, g in enumerate(gs):
        y, x = pad + k*step, pad + (w - g.shape[1])//2
        a = g[..., 3:4]
        out[y:y + g.shape[0], x:x + g.shape[1]] = out[y:y + g.shape[0], x:x + g.shape[1]]*(1 - a) + g
    _VERDICT[key] = out
    return out


def verdict(f, v, t, side):
    """Вывод на графике (07.12, по образцу конкурента: «почти в 4 раза», «сдаются слишком рано»): шрифт якорей,
    красный ("tone": "bad") или зелёный ("good"), выскакивает с отскоком на своём слове, чуть наклонён; на листе с
    котом — над котом слева (там пусто), без кота — сверху по центру. v — {"text", "at"/"t", "tone"}."""
    if t < v.get("t", 0.0):
        return f
    g = _verdict_glyph(v["text"], v.get("tone", "bad"), side)
    k = M.back_out(min(1.0, (t - v["t"])/0.22), 2.4)
    if k <= 0.02:
        return f
    h, w = g.shape[:2]
    R = M.cv2.getRotationMatrix2D((w/2, h/2), 5, max(0.05, k))
    g2 = M.cv2.warpAffine(g, R, (w, h))
    cx, cy = (PRESENTER_CX*M.W + 60, 300) if side else (M.W/2, 140)
    x, y = int(cx - w/2), int(cy - h/2)
    xa, ya, xb, yb = max(0, x), max(0, y), min(M.W, x + w), min(M.H, y + h)
    p = g2[ya - y:yb - y, xa - x:xb - x]
    a = p[..., 3:4]
    out = f.copy()
    out[ya:yb, xa:xb] = out[ya:yb, xa:xb]*(1 - a) + p[..., :3]
    return out


# 07.12, владелец по пробнику и образцу конкурента: «кот как был, когда обращался к зрителю, только теперь слева…
# на инфографиках… 50 % именно этих инфографиков… переход такой же». Поле "presenter": true у сцены draw: рисунок
# уменьшается на лист в клетку справа (заголовок "title" — от руки), слева вырастает снизу тот же кот-ведущий
# (long_fx.Narrator, тот же рост), смотрит на рисунок. Скотч листа — "tape": "blue" | "pink" (владелец 07.12: «чтоб не
# один в один, как у конкурента… голубой, а иногда темно-розовый… чередоваться»). Сцена не размыта: кот не перед ней, а рядом.
PRESENTER_SHEET = (720, 110, 1830, 1010)
PRESENTER_CROP = (220, 140, 1700, 1010)    # где рисунки long_motion живут на кадре: середина без пустых полей
PRESENTER_CX = 0.17
PRESENTER_SHEET_IN = 0.26     # лист влетает за столько секунд
PRESENTER_PUSH = 0.035        # наезд камеры за план


def presenter_scale(t):
    """Выход кота у инфографики (владелец 07.12: «быстрее… не так сильно, чтобы не закрывал»; потом: «не должен
    появляться в таком маленьком виде»): с 82 % до 105 % за 0,12 с, к 0,26 с — 100 %. У кота-ведущего при обращении к
    зрителю — прежний long_fx.narrator_scale."""
    if t < 0.12:
        return 0.82 + (1.05 - 0.82)*M.ease_out(t/0.12, 3)
    return 1.05 - 0.05*min(1.0, (t - 0.12)/0.14)


def presenter_alpha(t):
    return min(1.0, t/0.08)                  # проявляется за 0,08 с вместе с ростом, без «крошки» в первом кадре


class Presenter:
    def __init__(self, spec, dur):
        import long_fx
        self.title = spec.get("title")
        self.tape = spec.get("tape", "blue")           # "blue" | "pink" — чередовать от листа к листу в edit.json
        n = long_fx.Narrator(dur, cx=PRESENTER_CX, height=0.62, seed=11)
        acts = [dict(t=long_fx.GROW_SEC + 0.1, do="look", x=0.9, y=0.1, dur=max(0.5, dur - 0.6))]
        n.state0 = n.M._mod().plan(dur, acts, seed=11)
        self.cat, self.dur = n, dur

    def frame(self, f, t):
        g = self.sheet(f, t)
        u = t/PRESENTER_SHEET_IN
        if u < 1:                                       # лист влетает справа со смазом
            dx = (1 - M.ease_out(u, 3))*M.W*0.55
            g = M._motion_blur(M._shift(g, dx, 0), -M.W*0.55*3*(1 - u)**2/PRESENTER_SHEET_IN/30, 0)
        z = 1 + PRESENTER_PUSH*min(1.0, t/max(1.0, self.dur))    # камера медленно наезжает: кадр не стоит
        if z > 1.0005:
            R = M.cv2.getRotationMatrix2D((M.W*0.62, M.H*0.52), 0, z)
            g = M.cv2.warpAffine(g, R, (M.W, M.H), borderMode=M.cv2.BORDER_REPLICATE)
        return self.put_cat(g, t)

    def put_cat(self, f, t):
        """Кот на кадре: тень размыта по всему кадру, а не в рамке кота (в рамке её край давал серый прямоугольник,
        владелец 07.12: «будто со своим фоном серым»)."""
        n = self.cat
        st = n.state(t)
        rgba = n.R.frame_rgba(st, t)
        x0, y0, x1, y1 = n.R.bb_for(st)
        sub = M.np.ascontiguousarray(rgba[y0:y1, x0:x1])
        k = n.height*M.H/sub.shape[0]*presenter_scale(t)
        nw, nh = max(1, int(sub.shape[1]*k)), max(1, int(sub.shape[0]*k))
        small = M.cv2.resize(sub, (nw, nh), interpolation=M.cv2.INTER_AREA if k < 1 else M.cv2.INTER_CUBIC)
        x, y = int(n.cx*M.W - nw/2), int(M.H + 4 - nh)
        xa, ya, xb, yb = max(0, x), max(0, y), min(M.W, x + nw), min(M.H, y + nh)
        if xb <= xa or yb <= ya:
            return f
        piece = small[ya - y:yb - y, xa - x:xb - x]
        a = M.np.clip(piece[..., 3:4], 0, 1)*presenter_alpha(t)
        full = M.np.zeros((M.H, M.W), M.np.float32)
        full[ya:yb, xa:xb] = a[..., 0]
        sh = M.cv2.GaussianBlur(full, (0, 0), 18)[..., None]*0.20
        out = f*(1 - sh)
        out[ya:yb, xa:xb] = out[ya:yb, xa:xb]*(1 - a) + M.np.clip(piece[..., :3], 0, 255)*a
        return out

    def sheet(self, f, t):
        x0, y0, x1, y1 = PRESENTER_SHEET
        top = y0 + (150 if self.title else 40)
        g = M.grid_sheet(M.paper(), PRESENTER_SHEET, t, self.title, tape=self.tape)
        cx0, cy0, cx1, cy1 = PRESENTER_CROP
        k = min((x1 - x0 - 70)/(cx1 - cx0), (y1 - top - 30)/(cy1 - cy0))
        w, h = int((cx1 - cx0)*k), int((cy1 - cy0)*k)
        small = M.cv2.resize(f[cy0:cy1, cx0:cx1], (w, h), interpolation=M.cv2.INTER_AREA)
        ink = M.np.clip(M.np.abs(small - M.PAPER).max(axis=2, keepdims=True)/18.0, 0, 1)   # тушь и заливки, бумага — нет
        ox, oy = int((x0 + x1 - w)/2), int(top + (y1 - top - h)/2)
        reg = g[oy:oy + h, ox:ox + w]
        g[oy:oy + h, ox:ox + w] = reg*(1 - ink) + small*ink
        return g


class Overlay:
    """Слой поверх рисунка (сейчас — шкала meter)."""

    def __init__(self, spec, word_time, t0):
        hits = [max(0.0, word_time(w) - t0) for w in spec.get("hits") or []]
        self.obj = M.Meter(box=tuple(spec["box"]), hits=hits, steps=spec.get("steps"), tone=spec.get("tone", "red"),
                           t_in=max(0.0, word_time(spec["at"]) - t0) if spec.get("at") else 0.0)
        self.hits = hits

    def apply(self, f, t):
        return self.obj.frame(t, f)
