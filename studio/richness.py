#!/usr/bin/env python3
"""Богатство сцен рилса по рамкам движка (ТЗ студии §2.2) и сравнение с медианой эталонов 110, 129, 132, 136.

    python3 studio/richness.py videos/NNN/story            # метрики рилса и эталонов, ниже медианы — ошибка (код 1)

Метрики (доли — от числа планов, кроме петли и призыва):
  moving   — планы, где фигура (Дима, кот) или предмет двигается в мире ≥ MOVE_PX, а не только камера;
  inserts  — вставки: план без Димы и кота (только предмет), либо "closeup", либо предмет ≥ 35 % высоты кадра;
  acting   — планы, где рамка Димы меняется ≥ ACT_PX (руки, поза, шаг), а не стоит;
  labels   — надписей плана (title, label, label2, kot), штук;
  hero_ok  — из планов с Димой стоя (не крупно): доля, где он ≥ 45 % высоты кадра.
Медианы эталонов посчитаны тем же кодом по их сценам (studio/scene_boxes.py) и записаны в ETALON (пересчёт: --etalons).
"""
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ETALONS = ["110_budilnik", "129_detektiv", "132_novosti", "136_trener"]
MOVE_PX, ACT_PX = 8.0, 20.0
KEYS = ("moving", "inserts", "acting", "labels", "hero_ok")
ETALON = {}          # заполняется ниже из etalon_richness.json (кэш, пересчёт --etalons)


def metrics(story, boxes=None):
    story = os.path.abspath(story)
    if boxes is None:
        sys.path.insert(0, HERE)
        import must
        boxes = must.scene_boxes(story)
    sh = json.load(open(os.path.join(story, "shots.json"), encoding="utf8"))
    shots = [s for s in sh["shots"] if s.get("scene") != "loop" and "cta" not in s.get("scene", "") and "ПРИЗЫВ" not in s.get("what", "")]
    n = mov = ins = act = 0
    hero_tot = hero_big = 0
    for s in shots:
        d = boxes.get(s["id"])
        if not d:
            continue
        n += 1
        smp = d["samples"]
        figs = [[b for b in sm["world"] if b["kind"] in ("hero", "cat", "prop", "item")] for sm in smp]
        moved = False
        for i in range(1, len(smp)):
            for a, b in zip(figs[0], figs[i]):
                if a["kind"] == b["kind"] and max(abs(x - y) for x, y in zip(a["box"], b["box"])) >= MOVE_PX:
                    moved = True
        mov += moved
        heroes = [[b for b in sm["world"] if b["kind"] == "hero"] for sm in smp]
        if any(heroes) and all(len(h) == len(heroes[0]) for h in heroes) and heroes[0]:
            if any(max(abs(x - y) for x, y in zip(heroes[0][0]["box"], h[0]["box"])) >= ACT_PX for h in heroes[1:]):
                act += 1
        kinds = {b["kind"] for sm in smp for b in sm["boxes"]}
        bigprop = any(b["kind"] == "prop" and b["box"][3] - b["box"][1] >= .35 * 1920 for sm in smp for b in sm["boxes"])
        if s.get("closeup") or bigprop or not ({"hero", "cat"} & kinds):
            ins += 1
        for b in smp[len(smp) // 2]["boxes"]:
            if b["kind"] == "hero" and b.get("pose", "stand") == "stand" and not s.get("closeup"):
                hero_tot += 1
                hero_big += (b["box"][3] - b["box"][1]) >= .45 * 1920
    labels = sum(1 for k in ("title", "label", "label2", "kot") if isinstance(sh.get(k), dict))
    n = max(1, n)
    return {"moving": round(mov / n, 3), "inserts": round(ins / n, 3), "acting": round(act / n, 3), "labels": labels,
            "hero_ok": round(hero_big / hero_tot, 3) if hero_tot else 1.0}


CACHE = os.path.join(HERE, "etalon_richness.json")


def etalons(recompute=False):
    if not recompute and os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf8"))
    d = {n: metrics(os.path.join(REPO, "videos", n, "story")) for n in ETALONS}
    d["median"] = {k: statistics.median(d[n][k] for n in ETALONS) for k in KEYS}
    json.dump(d, open(CACHE, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    return d


def check(story, boxes=None):
    """[(код, текст)] — метрики ниже медианы эталонов."""
    m = metrics(story, boxes)
    med = etalons()["median"]
    names = {"moving": "планов с движением фигур", "inserts": "вставок крупным предметом", "acting": "планов, где Дима действует",
             "labels": "надписей плана", "hero_ok": "планов с Димой ≥ 45 % высоты"}
    return [("RICH", f"{names[k]}: {m[k]:g} — ниже медианы эталонов 110/129/132/136 ({med[k]:g})") for k in KEYS if m[k] < med[k] - 1e-9], m


def main():
    if "--etalons" in sys.argv:
        print(json.dumps(etalons(True), ensure_ascii=False, indent=1))
        return
    err, m = check(sys.argv[1])
    print("богатство:", m, "медиана эталонов:", etalons()["median"])
    for c, t in err:
        print("ОБЯЗАТЕЛЬНО", c + ":", t)
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
