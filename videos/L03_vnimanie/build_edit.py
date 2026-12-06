"""Монтаж L03 «Ты не досмотришь это видео» по стандартам эталона L01 (владелец 06.12: «начинай тоже переделывать
L03 в полной версии», как L02). Основа — ручной монтаж 05.11 (edit_base_0511.json, fx_base_0511.json,
sfx_base_0511.json): каждый план там уже с причиной. Здесь — только доводка по правилам 04.12–05.12, у каждого
решения причина:

- хук: другая картинка не реже раза в 5 с, приём не реже раза в 12 с (long_rules HOOK_PICTURE_EVERY_0412, TECH_GAP);
- дальше приём не реже раза в 30 с: рисунки тушью по смыслу (long_draw), переходы на смене мысли (long_joints);
- звуки 1–2 на 10 с без одинаковых подряд (sfx_0412): склейки без смысла молчат, звук — у перехода и события;
- надписи: не больше трёх за минуту; то, что теперь рисует тушь (таймер, линия лет, круг), надписью не дублируется;
- вид как у L01: look (перо, цветокоррекция, паузы Б1), без музыки (владелец 05.12).

    python videos/L03_vnimanie/build_edit.py      # пишет edit.json, fx.json, sfx.json рядом
"""
import copy
import json
import os

from PIL import Image

VD = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(VD, "edit_base_0511.json"), encoding="utf-8"))
E = {k: copy.deepcopy(v["shots"]) for k, v in base["frames"].items()}
FX = copy.deepcopy(json.load(open(os.path.join(VD, "fx_base_0511.json"), encoding="utf-8"))["phrases"])
SFX = copy.deepcopy(json.load(open(os.path.join(VD, "sfx_base_0511.json"), encoding="utf-8")))


def full(n, k=0.94):
    """Окно на всю картинку кадра n (её пиксели) с небольшим запасом — для планов "pic"."""
    w, h = Image.open(os.path.join(VD, "frames", f"{n:03d}.png")).size
    ww = min(w, h*16/9)*k
    return [round(w/2), round(h/2), round(ww)], [round(w/2), round(h/2), round(ww*0.95)]


def pic(at, n, why):
    win, to = full(n)
    return {"at": at, "pic": f"phrase:{n}", "win": win, "to": to, "why": why}


def _plan(ph, at):
    for sh in E[ph]:
        if sh.get("at") == at or (at is None and "at" not in sh):
            return sh
    raise KeyError(f"фраза {ph}: нет плана на «{at}»")


def insert_before(ph, at, plan):
    i = E[ph].index(_plan(ph, at)) if at is not None else len(E[ph])
    E[ph].insert(i, plan)


def replace(ph, at, plan):
    E[ph][E[ph].index(_plan(ph, at))] = plan


def drop(ph, *ats):
    E[ph] = [p for p in E[ph] if p.get("at") not in ats]


def draw(at, why, **spec):
    return {"at": at, "why": why, "stage": {"type": "draw", "why": why, "at": at, **spec}}


def joint(ph, kind, why, sound, at=None, **kw):
    """Переход на оба кадра у плана (по умолчанию — первый план картинки, смена мысли); звук перехода — его."""
    p = _plan(ph, at)
    p["transition"] = {"kind": kind, "why": why, **kw}
    p["sound"] = sound
    p["sound_why"] = f"звук перехода «{kind}»"


# ─────────────────────── звуки: склейки без смысла молчат (владелец 04.12: «лучше нет звука, чем не к месту») ─────────
KEEP_CUT = {"fast_glitch", "shock", "oof", "level_up", "riser"}
for shots in E.values():
    for p in shots:
        if p.get("tear") or p.get("whip"):
            continue                                   # рваная бумага и хлёст — переходы, у них звук всегда
        if p.get("sound") and p["sound"] not in KEEP_CUT:
            p.pop("sound", None)
            p.pop("sound_why", None)
# звуки смысла: в хуке было 5,7 на 10 с, дальше 4,0 — свисты движения дают переходы, печать и щелчки — лишние
MOTION = {"swoosh", "fast_whoosh", "swoosh_deep", "typing", "keyboard_soft"}
SFX = [s for s in SFX if s["name"] not in MOTION]

# ─────────────────────── ХУК (0–53 с): другая картинка ≤ 5 с, приём ≤ 12 с ─────────────────────────────────────────────
joint("3", "slash", "«под одним роликом кто-то написал» — из моего хука в чужой комментарий: шторка", "swoosh", angle=62)
replace("3", "восемью", pic("восемью", 26, "«с восемью перерывами на шортс» — кот тонет в бесконечной ленте шортсов"))
replace("4", "восемь", draw("восемь", "«внимание у людей восемь секунд» — таймер отсчитывает восемь секунд: так мало",
                            kind="timer", share=8/60, sec=0.9, label="8 секунд?", sound="fast_glitch"))
FX["4"].pop("hand", None)                          # «8 секунд?» теперь подпись таймера тушью
joint("5", "push", "от чужого мифа ко мне: «и я в это верил» толкает кадр", "swoosh_deep", dir="left")
replace("5", "гордился", pic("гордился", 24, "«даже немного гордился» — счастливый кот с сердечком над телефоном"))
joint("6", "defocus", "«а потом заметил» — гордость расплывается, в резкости провал у телевизора", "fast_whoosh")
joint("7", "sheet", "«сейчас я досматриваю» — лист пролетает, и вот как стало", "swoosh", dir="right")
# обещание под котом-ведущим: за размытием — превью трёх частей ролика другими картинками
for at, n, why in (("твоё", 4, "«правда ли твоё внимание стало как у рыбки» — за размытием рыбка и секундомер"),
                   ("палец", 2, "«почему палец сам тянется пролистать» — за размытием кот на диване с телефоном"),
                   ("досматривать", 54, "«как снова досматривать» — за размытием кот перед длинным мультиком")):
    replace("7", at, pic(at, n, why))
joint("7", "defocus", "«за восемь минут покажу» — сцена уходит в размытие, вперёд выходит кот-ведущий", "swoosh_deep",
      at=["За", 2])
joint("9", "iris", "от обещания к проверке «сколько вкладок?» — круг раскрывается из ноутбука", "swoosh_deep",
      screen=[960, 640])
replace("9", "Запомни", pic("Запомни", 48, "«запомни число» — кот записывает на листке: число запомнено"))

# ─────────────────────── БЛОК 1: Рыбка и настоящая цифра ─────────────────────────────────────────────────────────────────
joint("10", "page", "«почему ты бросаешь видео?» — первый пункт, новая страница", "swoosh")
joint("12", "slash", "«рыбку тоже оклеветали» — миф обрывается шторкой", "fast_glitch", angle=-60)
joint("14", "push", "«есть цифра правда настоящая» — к исследованию Глории Марк", "fast_whoosh", dir="right")
replace("15", "половиной", draw("половиной", "«в 2004 около двух с половиной минут, в 2012 семьдесят пять секунд, "
                                "сейчас сорок семь» — линия лет: внимание на одном экране тает", kind="timeline",
                                marks=[{"x": 0.08, "label": "2004: 2,5 мин", "at": "половиной"},
                                       {"x": 0.5, "label": "2012: 75 с", "at": "семьдесят"}]))
drop("15", "семьдесят", "сорока")
# 06.12, приёмка первой сборки: линия лет одна держала 6,5 с (план ≤ 3,54) — «а в последние годы около сорока семи
# секунд» встаёт отдельным планом на догоревшую свечу, после запятой; «47 СЕКУНД» — якорем
insert_before("15", None, {"at": "а", "win": [760, 450, 1500], "to": [765, 452, 1420],
                           "why": "«а в последние годы около сорока семи секунд» — третья свеча почти догорела"})
FX.pop("15", None)                                  # «2,5 мин → 75 с → 47 с» теперь на линии тушью
joint("16", "paper", "вывод пункта: миф стирается, остаются прыжки", "keyboard_soft")
replace("17", "через", draw("через", "«через пять минут смотришь поверх телефона» — таймер: всего пять минут",
                            kind="timer", share=5/60, sec=0.9, label="5 минут"))
joint("19", "defocus", "«и тут я вспомнил про вкладки» — память всплывает из размытия", "swoosh_deep")

# ─────────────────────── БЛОК 2: Кто нажимает на кнопку ───────────────────────────────────────────────────────────────
joint("21", "iris", "«кто нажимает на кнопку?» — круг сходится на пальце над экраном", "fast_whoosh", screen=[700, 520])
joint("23", "page", "моя история про погоду — новая страница", "swoosh")
joint("25", "slash", "«так работает игровой автомат» — поворот к механизму", "swoosh_deep", angle=58)
joint("27", "defocus", "другой опыт, Мюнхен: кадр плывёт и собирается на скамейке", "fast_whoosh")
joint("30", "ink", "«оставлял людей одних в пустой комнате» — пустота расползается тьмой", "swoosh_deep",
      screen=[1000, 450])
replace("30", "две", draw("две", "«две трети мужчин нажимали кнопку» — две трети круга", kind="pie", share=2/3,
                          tone="red", label="2/3 мужчин"))
FX.pop("32", None)                                  # «2/3 мужчин, 1/4 женщин» — круг тушью и якорь
joint("33", "paper", "«вот что такое десятая секунда» — главная находка, старое стирается", "keyboard_soft")
joint("36", "sheet", "«поэтому в „Напарнике“ нет ленты» — лист пролетает, мы работаем рядом", "swoosh", dir="left")

# ─────────────────────── БЛОК 3: Три приёма ──────────────────────────────────────────────────────────────────────────
joint("38", "page", "«можно ли вернуть? можно» — третий пункт, новая страница", "fast_whoosh")
joint("40", "ink", "«вечером посмотрел сто штук» — ночь растекается тьмой", "swoosh_deep", screen=[900, 400])
joint("42", "push", "«поэтому первый приём» — от провала к решению", "swoosh", dir="right")
replace("43", "десяти", draw("десяти", "«обычно десяти секунд хватает» — таймер: десять секунд, и скука прошла",
                             kind="timer", share=10/60, sec=1.0, label="10 секунд", sound="level_up"))
FX["43"].pop("hand", None)                          # «волна желания» — волна и так нарисована; четвёртая надпись в минуту
joint("47", "slash", "«второй приём: одно окно» — лишнее отрезается шторкой", "fast_whoosh", angle=-62)
joint("50", "page", "«третий приём» — новая страница", "swoosh")
replace("51", "таймер", draw("таймер", "«ставишь таймер на десять минут» — таймер на десять минут", kind="timer",
                             share=10/60, sec=1.2, label="10 минут"))
joint("53", "paper", "«а теперь про тот мультик» — возврат к началу ролика: стирается, проступает кадр хука",
      "swoosh_deep")
joint("56", "slash", "кульминация: «внимание не сломалось» — поворот", "fast_glitch", angle=60)
joint("58", "iris", "«если ты сейчас здесь, в конце» — круг раскрывается из кота, который зовёт сесть", "swoosh",
      screen=[960, 560])
joint("59", "page", "следующий ролик — новая страница", "fast_whoosh")

FX = {k: v for k, v in FX.items() if v}

# звуки смысла после переходов и рисунков: 1–2 на 10 с, без одинаковых подряд — остаётся сильнейший на своём слове
DROP = {(4, "рыбки"), (7, "двадцать"), (9, "Запомни"), (11, "исследования"), (12, "месяцами"), (19, "потом"),
        (22, "попал"), (25, "сейчас"), (31, "больно"), (32, "мужчин"), (34, "кнопке"), (38, "воли"), (39, "вышло"),
        (42, "дальше"), (44, "хватает"), (51, "рядом"), (56, "сломалось"), (57, "Напарнике")}
# (4 — удар у таймера «8 секунд»; 7 — свист листа; 9, 12, 56 — у перехода свой звук; 25, 44, 57 — тот же level_up рядом;
#  22, 31–34, 38–39 — три одинаковых удара или «уф» подряд; 42 — приём уже выдан жирной строкой)
SFX = [s for s in SFX if (s["phrase"], s.get("word")) not in DROP]
for _b, _s in zip(FX["8"]["bold"], ("swoosh", "swoosh_deep", "fast_whoosh")):
    if _b.get("sound"):
        _b["sound"] = _s                                 # три обещания — три разных свиста, не один fast_whoosh трижды

# хлёст — тоже переход: звук у него всегда (на базе 05.11 часть хлёстов молчала)
for shots in E.values():
    for p in shots:
        if p.get("whip") and not p.get("sound"):
            p["sound"] = "swoosh"
            p["sound_why"] = "хлёст: свист движения камеры"

# два одинаковых звука подряд — никогда (владелец 04.12): по порядку монтажа свист меняется на соседний вид
WHOOSH = ("swoosh", "fast_whoosh", "swoosh_deep")


def _sound_slots():
    for k in sorted(E, key=int):
        for p in E[k]:
            if p.get("sound"):
                yield p, "sound"
            st = p.get("stage") or {}
            for key in ("items", "cards", "bars", "steps"):
                for el in st.get(key) or []:
                    if isinstance(el, dict) and el.get("sound"):
                        yield el, "sound"
            if st.get("sound"):
                yield st, "sound"
            if st.get("focus_sound"):
                yield st, "focus_sound"


_prev = None
_slots = list(_sound_slots())
for _i, (_d, _key) in enumerate(_slots):
    if _d[_key] == _prev and _d[_key] in WHOOSH:
        _nxt = _slots[_i + 1][0][_slots[_i + 1][1]] if _i + 1 < len(_slots) else None
        _d[_key] = next(w for w in WHOOSH if w not in (_prev, _nxt))
    _prev = _d[_key]

# свисты у обещаний под котом-ведущим (fx.json) в счёт тоже: за «досматривать» (fast_whoosh) круг из ноутбука — swoosh,
# за ним страница пункта 1 — swoosh_deep
_plan("9", None)["sound"] = "swoosh"
_plan("10", None)["sound"] = "swoosh_deep"

for shots in E.values():
    for p in shots:
        if (p.get("stage") or {}).get("type") == "items":
            p["stage"]["soft"] = True           # стикеры — мягкая тень и парение, как в L01

edit = {
    "_": base["_"] if "_" in base else "",
    "note": "Монтаж L03 по стандартам L01 (build_edit.py, 06.12): хук — картинка ≤ 5 с и приём ≤ 12 с, дальше приём ≤ 30 с, "
            "рисунки тушью по смыслу, переходы на смене мысли, звуки 1–2 на 10 с без одинаковых подряд, без музыки.",
    "look": {"hand_speed": 1.12, "grade": {"lift": 10, "warm": 0.012}, "pause_targets": {"pause": 0.6, "short": 0.38},
             "music": False,
             "why": "06.12: как эталон L01 (владелец 05.12): перо быстрее, минимальная цветокоррекция, паузы Б1 0,6/0,38 с; "
                    "голос ×1,05 (voice_tempo.json); музыки нет (владелец 05.12: «пока без музыки»)"},
    "frames": {k: {**{x: y for x, y in base["frames"][k].items() if x != "shots"}, "shots": v} for k, v in E.items()},
}
json.dump(edit, open(os.path.join(VD, "edit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"_": "Надписи и кот-ведущий L03 (build_edit.py): редко и по делу; то, что рисует тушь, надписью не дублируется.",
           "phrases": FX}, open(os.path.join(VD, "fx.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(SFX, open(os.path.join(VD, "sfx.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("edit.json:", sum(len(v) for v in E.values()), "планов на", len(E), "картинок")
