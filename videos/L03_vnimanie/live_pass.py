"""⛔ ЗАПРЕЩЁН владельцем 11.12: «ничего не должно быть автоматически, всё вручную» — переходы этой программы (95 толчков
из 129, why по шаблону) — причина правила; L03 переделывается руками (docs/LONG_PLAYBOOK.md, «ВСЁ ВРУЧНУЮ»).

10.12, владелец по образцу: «сцена живёт» — проход по всему монтажу L03 (build_edit.py зовёт live() перед записью).

1. Вставка короче SHORT_SEC, которая не несёт своего (не сцена, не удар-наезд на той же картинке), убирается: такие
   мелькания в 0,9–1,2 с и давали «прерывисто» (образец: смена картинки раз в ~3 с).
2. Каждая смена картинки — быстрый переход 0,24–0,33 с, вид по смыслу стыка: в строки статьи — влёт (zoom); на рисунок
   кодом — выезд снизу; на «но / а / однако» — косая шторка (поворот); начало нового блока сценария — расфокус; иначе
   толчок, направление чередуется. Два одинаковых подряд не ставятся. Звук — только где он уже был у плана.
Ручные места (KEEP) и планы со своим переходом, хлёстом или рваной бумагой не трогаются."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

SHORT_SEC = 1.2
LEAD = 0.12                # с: картинка встаёт на 0,12 с раньше своего слова (образец: на слове или до 0,3 с раньше)
SEC = {"push": 0.26, "slash": 0.26, "zoom": 0.28, "defocus": 0.3, "iris": 0.33}
TURN = {"но", "а", "однако", "зато", "хотя", "только"}
DIRS = ("left", "up", "right", "down")


def _src(p):
    st = p.get("stage") or {}
    if st:
        return ("stage", st.get("kind") or st.get("type"), st.get("view", ""), st.get("key", ""))
    return p.get("pic") or "own"


def _short(why, n=70):
    why = (why or "").split("—")[-1].strip() or (why or "")
    return why[:n]


def live(E, vd, keep=(), hook_end=0.0):
    import long_rules
    import script_parser
    blocks = script_parser.parse_blocks(os.path.join(vd, "script.txt"))
    starts, ends = long_rules._phrase_times(vd, blocks)
    wt = long_rules._WORD_TIMES.get(os.path.abspath(vd))
    keys = sorted((int(k) for k in E), key=int)
    sections = {i for i in range(1, len(blocks)) if blocks[i].get("section") != blocks[i - 1].get("section")}
    seq = []                                     # (время, фраза-ключ, индекс плана, план)
    for n, ph in enumerate(keys):
        i = ph - 1
        nxt = keys[n + 1] - 1 if n + 1 < len(keys) else len(blocks)
        for k, p in enumerate(E[str(ph)]):
            t = starts[i] if k == 0 else long_rules._word_t(blocks, starts, ends, list(range(i, nxt)), p.get("at", 0.0), wt)
            if t is None:
                continue
            seq.append([t, str(ph), k, p])
    seq.sort(key=lambda r: r[0])
    total = ends[-1]
    # 1. мелькания
    drop = set()
    for j in range(1, len(seq)):
        t, ph, k, p = seq[j]
        t1 = seq[j + 1][0] if j + 1 < len(seq) else total
        if ph in keep or k == 0 or t < hook_end or t1 - t >= SHORT_SEC:
            continue
        if p.get("stage") or p.get("transition") or p.get("tear") or p.get("whip"):
            continue
        same = _src(p) == _src(seq[j - 1][3])
        if same and (p.get("punch") or p.get("spot") or p.get("shake")):
            continue                                 # удар-наезд на той же картинке — акцент, не мелькание
        drop.add(id(p))
    if os.environ.get("LIVE_DUMP"):
        import json as _j
        _j.dump([[r[1], r[3].get("at"), r[3].get("why", "")[:60]] for r in seq if id(r[3]) in drop],
                open(os.environ["LIVE_DUMP"], "w"), ensure_ascii=False, indent=0)
    for ph in E:
        E[ph] = [p for p in E[ph] if id(p) not in drop]
    seq = [r for r in seq if id(r[3]) not in drop]
    # 2. переходы на смене картинки
    last_kind, d = None, 0
    for j in range(1, len(seq)):
        t, ph, k, p = seq[j]
        prev = seq[j - 1][3]
        tr = p.get("transition")
        if tr:
            last_kind = tr["kind"] + (":" + tr.get("dir", "left") if tr["kind"] == "push" else "")
            continue
        if p.get("whip") or p.get("tear"):
            continue                                 # хлёст — не переход на оба кадра: соседство проверяется без него
        if ph in keep or _src(p) == _src(prev):
            continue
        st = p.get("stage") or {}
        word = (p.get("at") if isinstance(p.get("at"), str) else "") or ""
        i = int(ph) - 1
        if st.get("kind") == "quote" and st.get("view") == "lines":
            kind, why = "zoom", "влёт в строки той же статьи"
        elif st:
            kind, why = "push", f"рисунок выезжает снизу: {_short(p.get('why'))}"
        elif k == 0 and i in sections:
            kind, why = "defocus", f"новый блок — кадр собирается заново: {_short(p.get('why'))}"
        elif word.lower() in TURN:
            kind, why = "slash", f"поворот на «{word}» — косой полосой: {_short(p.get('why'))}"
        else:
            kind, why = "push", f"рассказ идёт дальше: {_short(p.get('why'))}"
        tr = {"kind": kind, "why": why, "sec": SEC[kind]}
        if kind == "push":
            dirs = DIRS if not st else ("up", "left", "down", "right")
            for _ in range(4):
                key = "push:" + dirs[d % 4]
                d += 1
                if key != last_kind:
                    break
            tr["dir"] = key.split(":")[1]
            last_kind = key
        else:
            if kind == last_kind:                    # два одинаковых подряд — толчок вместо
                tr = {"kind": "push", "why": why, "sec": SEC["push"], "dir": DIRS[d % 4]}
                d += 1
                last_kind = "push:" + tr["dir"]
            else:
                last_kind = kind
        if kind == "zoom":
            tr["screen"] = [960, 500]
        tr["auto"] = True
        p["transition"] = tr
    # 3. свой переход сразу за поставленным тем же видом — поставленный меняет направление (или вид)
    joints = [r[3] for r in seq if (r[3].get("transition") or {}).get("kind") not in (None, "move", "through", "light")]

    def key(tr):
        return tr["kind"] + (":" + tr.get("dir", "left") if tr["kind"] == "push" else "")
    for a, b in zip(joints, joints[1:]):
        ta, tb = a["transition"], b["transition"]
        if key(ta) == key(tb):
            fix = ta if ta.get("auto") else tb
            if not fix.get("auto"):
                continue
            other = tb if fix is ta else ta
            for dd in DIRS:
                if dd != other.get("dir"):
                    fix.update(kind="push", dir=dd, sec=SEC["push"])
                    fix.pop("screen", None)
                    break
    for r in seq:
        (r[3].get("transition") or {}).pop("auto", None)
        if r[2] > 0 and not isinstance(r[3].get("at"), (int, float)):
            r[3]["lead"] = LEAD                      # склейка чуть до слова, не посреди его начала
    return E
