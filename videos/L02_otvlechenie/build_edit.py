"""Монтаж L02 «Почему ты отвлекаешься» по стандартам эталона L01 (владелец 05.12: «переделываем наш L02 по новым
стандартам, чиним баги»). Основа — ручной монтаж 05.11 (edit_base_0511.json, fx_base_0511.json, sfx_base_0511.json):
каждый план там уже с причиной. Здесь — только доводка по правилам 04.12–05.12, у каждого решения причина:

- хук: другая картинка не реже раза в 5 с, приём не реже раза в 12 с (long_rules HOOK_PICTURE_EVERY_0412, TECH_GAP);
- дальше приём не реже раза в 30 с: рисунки тушью по смыслу (long_draw), переходы на смене мысли (long_joints);
- звуки 1–2 на 10 с без одинаковых подряд (sfx_0412): склейки без смысла молчат, звук — у перехода и события;
- баги версии 05.11: надписи у верхнего края («≈ 800 человек», «меньше минуты») — в якоря; серые углы картинки ленты;
- вид как у L01: look (перо, цветокоррекция, паузы Б1), без музыки (владелец 05.12).

    python videos/L02_otvlechenie/build_edit.py      # пишет edit.json, fx.json, sfx.json рядом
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


def draw(at, why, **spec):
    return {"at": at, "why": why, "stage": {"type": "draw", "why": why, "at": at, **spec}}


def joint(ph, kind, why, sound, at=None, **kw):
    """Переход на оба кадра у плана (по умолчанию — первый план картинки, смена мысли); звук перехода — его."""
    p = _plan(ph, at)
    p["transition"] = {"kind": kind, "why": why, **kw}
    p["sound"] = sound
    p["sound_why"] = f"звук перехода «{kind}»"


# ─────────────────────── звуки: склейки без смысла молчат (владелец 04.12: «лучше нет звука, чем не к месту») ─────────
KEEP_CUT = {"fast_glitch", "shock", "oof", "level_up", "keyboard_soft", "typing"}
for shots in E.values():
    for p in shots:
        if p.get("tear") or p.get("whip"):
            continue                                   # рваная бумага и хлёст — переходы, у них звук всегда                                   # рваная бумага всегда со своим звуком (stage_checks)
        if p.get("sound") and (p["sound"] not in KEEP_CUT or "смена картинки" in (p.get("sound_why") or "")):
            p.pop("sound", None)
            p.pop("sound_why", None)
# звуки смысла: в хуке было 3,8 на 10 с — убираем свист панорамы (движение и так видно) и печать в хуке
SFX = [s for s in SFX if not (s["phrase"] == 1 and s["name"] == "swoosh") and not (s["phrase"] == 4 and s["name"] == "typing")]

# ─────────────────────── ХУК (0–52 с): другая картинка ≤ 5 с, приём ≤ 12 с ─────────────────────────────────────────────
insert_before("1", "почему-то", pic("садишься", 14, "«садишься за дело» — кот за столом с листом, телефон в стороне: "
                                                     "дело начато"))
E["1"] = [p for p in E["1"] if not (p.get("at") == "садишься" and "pic" not in p)]     # прежний план стола — вместо него сам стол
joint("2", "slash", "«Это не слабая воля» — поворот: привычное объяснение обрывается шторкой", "swoosh", angle=64)
replace("3", "меньше", draw("меньше", "«уведомлений становится меньше, а люди начинают отвлекать себя сами» — "
                            "столбик уведомлений низкий, столбик «отвлекаю себя сам» растёт", kind="bars",
                            bars=[{"value": 0.25, "label": "уведомления", "tone": "blue"},
                                  {"value": 0.9, "label": "отвлекаю себя сам", "tone": "orange", "at": "отвлекать",
                                   "sound": "shock"}]))
E["3"] = [p for p in E["3"] if p.get("at") != "себя"]           # 0,46 с — не читался; рисунок держит конец фразы
joint("4", "push", "от исследования к моей истории: «я это знаю по себе» толкает кадр", "swoosh_deep", dir="left")
insert_before("4", "находил", pic("садился", 45, "«садился написать одно письмо» — кот за ноутбуком: письмо начато"))
E["4"] = [p for p in E["4"] if not (p.get("at") == "садился" and "pic" not in p)]
_plan("4", "находил")["win"], _plan("4", "находил")["to"] = [820, 500, 1380], [822, 502, 1320]   # без серых углов картинки
_plan("4", "находил")["spot"] = [560, 330, 300]
joint("5", "defocus", "от прошлого к «сейчас»: кадр расплывается, как воспоминание, и снова в резкость", "fast_whoosh")
replace("5", "минуту", draw("минуту", "«возвращаюсь за минуту, а не через час» — таймер: минута, а не час", kind="timer",
                            share=0.1, sec=0.9, label="1 минута", sound="keyboard_soft"))
# обещание под котом-ведущим: за размытием — превью трёх частей ролика другими картинками
for at, n, why in (("ворует", 9, "«где телефон правда ворует внимание» — за размытием телефон на столе у кота"),
                   ("почему", 31, "«почему ты отвлекаешь себя сам» — за размытием дверь в голове, куда сбегает кот"),
                   ("возвращаться", 42, "«как возвращаться к делу» — за размытием бумеранг: то, что ушло, вернётся")):
    p = pic(at, n, why)
    replace("5", at, p)
joint("7", "split", "три варианта, где лежит телефон: кадр раскрывается на три ответа", "swoosh")
insert_before("7", "другой", pic("другой", 19, "«или в другой комнате» — кот уносит телефон за дверь"))
E["7"] = [p for p in E["7"] if not (p.get("at") == "другой" and "pic" not in p)]
insert_before("7", "столе", pic("столе", 9, "«на столе экраном вниз» — кот прижал лапой телефон экраном вниз"))
E["7"] = [p for p in E["7"] if not (p.get("at") == "столе" and "pic" not in p)]
joint("8", "paper", "«запомни ответ» — вопрос стирается, остаётся кот с телефоном под лапой", "keyboard_soft")

# ─────────────────────── БЛОК 1: Экраном вниз ──────────────────────────────────────────────────────────────────────────
replace("10", "восьмистах", draw("восьмистах", "«почти на восьмистах людях» — много человечков: опыт большой",
                                 kind="people", rows=6, cols=14, fill_at="восьмистах", fill_sec=1.0))
joint("11", "slash", "три группы опыта: кадр режется на три стола", "swoosh_deep", angle=-60)
replace("13", "часть", draw("часть", "«часть ума всё равно держала его в голове» — доля круга занята телефоном",
                           kind="pie", share=0.3, tone="red", label="занято телефоном"))
joint("15", "ink", "«телефон молчал, а я косился» — тревога расползается кляксой", "swoosh", screen=[1280, 640])
joint("17", "iris", "из телефона в кастрюле — к новому опыту про сообщения", "fast_whoosh", screen=[1000, 250])
joint("19", "page", "первый приём — новая страница", "swoosh_deep")
joint("21", "sheet", "моя проверка приёма: лист пролетает, и я уже на кухне", "swoosh", dir="left")

# ─────────────────────── БЛОК 2: Кто отвлекает ─────────────────────────────────────────────────────────────────────────
joint("23", "push", "вопрос «кто?» толкает к исследованию Глории Марк", "fast_whoosh", dir="right")
replace("23", "почти", draw("почти", "«себя прерывают почти так же часто, как другие» — два столбика почти вровень",
                            kind="bars", bars=[{"value": 0.82, "label": "прерываю себя", "tone": "orange", "at": "себя"},
                                               {"value": 0.88, "label": "прерывают другие", "at": "другие"}]))
joint("25", "defocus", "другой университет, тот же вопрос: кадр плывёт и собирается на улице", "swoosh_deep")
replace("25", "половине", draw("половине", "«почти в половине ответов думали не о том, что делали» — половина круга",
                    kind="pie", share=0.47, tone="blue", label="мысли не здесь"))
joint("29", "slash", "«но вот что я заметил за собой» — от общей правды к моей истории", "swoosh", angle=58)
joint("31", "iris", "из цветка, куда я сбежал, — к двери в голове: куда сбегает мозг", "fast_whoosh", screen=[1300, 500])
joint("33", "paper", "«трудное место надо сделать меньше» — лист стирается до огромного пустого", "keyboard_soft")
joint("36", "push", "я перестал дробить в голове — ножницы толкают кадр", "swoosh_deep", dir="left")
replace("37", "маленькие", draw("маленькие", "«раскладывается на маленькие шаги, где первый занимает пару минут» — "
                                "ступеньки снизу вверх", kind="steps",
                                steps=[{"label": "пара минут", "at": "первый"}, {"label": "шаг"}, {"label": "шаг"},
                                       {"label": "дело"}]))
joint("38", "sheet", "таймер поставлен — лист пролетает, и мы уже сидим рядом", "swoosh", dir="right")

# ─────────────────────── БЛОК 3: Записка возврата ──────────────────────────────────────────────────────────────────────
joint("42", "slash", "«а что, если цель не в том, чтобы не отвлекаться?» — главный поворот ролика", "fast_glitch",
      angle=-62)
joint("44", "page", "история про звонок — новая страница", "swoosh")
replace("45", "минут", draw("минут", "«разговор минут на десять» — таймер отсчитывает десять минут", kind="timer",
                            share=10/60, sec=1.4, label="10 минут", sound="keyboard_soft"))
joint("47", "ink", "«через полчаса закрыл ноутбук» — вечер растекается тьмой", "swoosh_deep", screen=[960, 420])
replace("47", "Звонок", draw("Звонок", "«звонок десять минут, а вечер съело возвращение» — линия вечера: звонок "
                             "короткий, возвращение длинное", kind="timeline",
                             marks=[{"x": 0.08, "label": "звонок"}, {"x": 0.3, "label": "10 минут", "at": "десять"},
                                    {"x": 0.92, "label": "вечер съело", "at": "съело"}]))
joint("48", "push", "почему так — нити падают: кадр уходит вниз", "fast_whoosh", dir="down")
replace("50", "записать", draw("записать", "«записать, где остановились и с чего продолжат» — маркер по строчке "
                               "записки", kind="document", mode="marker", reveal="дальше: с чего продолжу"))
E["50"] = [p for p in E["50"] if p.get("at") != "осталось"]
joint("51", "sheet", "записка приклеена — лист пролетает к ноутбуку", "swoosh", dir="left")
joint("53", "iris", "из записки — снова в письмо", "swoosh_deep", screen=[1100, 600])
joint("56", "paper", "главный вывод — старое стирается, остаётся бумеранг", "keyboard_soft")
joint("58", "slash", "листок рядом — дело ждёт", "fast_whoosh", angle=60)
joint("60", "iris", "назад к холодильнику из начала ролика: круг закрывается", "swoosh", screen=[1200, 500])

# ─────────────────────── надписи: баги версии 05.11 (у верхнего края) — в якоря ────────────────────────────────────────
FX["10"].pop("hand", None)          # «≈ 800 человек» резалась верхним краем — якорем
FX["50"].pop("hand", None)          # «меньше минуты» резалась верхним краем — якорем
FX = {k: v for k, v in FX.items() if v}

# хук: акцентов 13 за 52 с — на волосок меньше 2,5 на 10 с; прожектор на телефоне «виноват меньше» (смысловое слово)
_t = _plan("2", "телефон")
_t["spot"] = [_t["win"][0], _t["win"][1], int(_t["win"][2]*0.2)]
SFX = [x for x in SFX if not (x["phrase"] == 3 and x["name"] == "shock")]     # удар уже у столбика «отвлекаю себя сам»

# два одинаковых звука подряд — никогда (владелец 04.12): по порядку монтажа свист меняется на соседний вид
WHOOSH = ("swoosh", "fast_whoosh", "swoosh_deep")


def _sound_slots():
    for k in sorted(E, key=int):
        for p in E[k]:
            if p.get("sound"):
                yield p, "sound"
            st = p.get("stage") or {}
            for key in ("items", "cards", "bars", "steps", "items"):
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

# точечно: доска по умолчанию свистит fast_whoosh на каждом переезде — третья карточка другим свистом; рядом со строкой
# «Напарник» (swoosh_deep) и «напиши одно дело» (fast_whoosh) переходы берут другой свист
E["27"][0]["stage"]["cards"][2]["sound"] = "swoosh"
_plan("36", None)["sound"] = "swoosh"
_plan("58", None)["sound"] = "swoosh_deep"

# 06.12, приёмка первой сборки (montage_qc): план > 3,54 с и склейки посреди слова — правки по местам
_plan("34", "Когда")["at"] = ["Когда", 2]          # «Когда застреваешь» (ph35), а не «когда тебе трудно» — план 4,1 с
insert_before("33", "одно", {"at": "Не", "win": [930, 520, 1000], "to": [935, 522, 950],
                             "why": "«не напишу письмо» — огромный лист, к которому страшно подступиться"})
insert_before("48", "нитей", {"at": "держит", "win": [765, 520, 1250], "to": [768, 520, 1200],
                              "why": "«сложное дело держит в голове» — кот под столом с клубком в лапах"})
insert_before("50", None, {"at": "продолжат", "win": [765, 520, 1400], "to": [770, 522, 1330],
                           "why": "«и с чего продолжат» — человек дописывает записку и спокойно переключается"})
_plan("21", "холодильника")["at"] = "у"           # «у холодильника»: склейка после запятой, а не посреди слова
E["27"][0]["stage"]["cards"][1]["at"] = "Так"      # переезд доски на начале фразы «Так устроены»
for _el in E["41"][0]["stage"]["items"]:
    _el.pop("at", None)                              # оба приёма встают вместе — без склейки посреди «телефоном»
E["55"][[p.get("at") for p in E["55"]].index("не")]["stage"]["cards"][1].pop("at", None)   # карточки — вместе
_plan("41", "уйдёшь")["at"] = "ты"                  # лист рвётся на «ты всё равно уйдёшь»: сцена стикеров ≤ 3,5 с
_p51 = _plan("51", None)
_p51.pop("transition", None)                         # лист пролетал посреди «такой» — простой рез на паузе
_p51.pop("sound", None)
_p51.pop("sound_why", None)

# 06.12, место под якоря (стандарт «ЯКОРЯ»: «в планах с якорем окно оставляет свободную полосу сверху»): на этих
# планах первая проверка якорей не нашла полосы без рисунка — камера чуть отъезжает и поднимается, герой опускается
ROOM = [("1", "почему-то"), ("4", "садился"), ("13", None), ("15", None), ("15", "занята"),
        ("17", "даже"), ("22", None), ("23", "норма"), ("27", "сбегаю"), ("29", "вдруг"), ("31", "трудном"), ("33", "одно"),
        ("34", None), ("38", "просто"), ("46", None), ("50", "меньше"), ("53", "через"), ("53", "Знаешь"), ("58", "листок")]


def make_room(ph, at):
    p = _plan(ph, at)
    n = int(p["pic"].split(":")[1]) if p.get("pic") else int(ph)
    pw, phh = Image.open(os.path.join(VD, "frames", f"{n:03d}.png")).size
    cx, cy, w = p["win"]
    nw = min(pw, phh*16/9, max(w*1.35, w + 300))
    nh = nw*9/16
    ncy = max(nh/2, min(phh - nh/2, cy - 0.12*nh))
    ncx = max(nw/2, min(pw - nw/2, cx))
    p["win"] = [round(ncx), round(ncy), round(nw)]
    p["to"] = [round(ncx), round(ncy), round(nw*0.96)]
    p["why"] += " (камера чуть шире: полоса сверху под слово-якорь)"


for _ph, _at in ROOM:
    make_room(_ph, _at)

for shots in E.values():
    for p in shots:
        if (p.get("stage") or {}).get("type") == "items":
            p["stage"]["soft"] = True           # стикеры — мягкая тень и парение, как в L01

edit = {
    "_": base["_"] if "_" in base else "",
    "note": "Монтаж L02 по стандартам L01 (build_edit.py, 06.12): хук — картинка ≤ 5 с и приём ≤ 12 с, дальше приём ≤ 30 с, "
            "рисунки тушью по смыслу, переходы на смене мысли, звуки 1–2 на 10 с без одинаковых подряд, без музыки.",
    "look": {"hand_speed": 1.12, "grade": {"lift": 10, "warm": 0.012}, "pause_targets": {"pause": 0.6, "short": 0.38},
             "music": False,
             "why": "06.12: как эталон L01 (владелец 05.12): перо быстрее, минимальная цветокоррекция, паузы Б1 0,6/0,38 с; "
                    "голос ×1,05 (voice_tempo.json); музыки нет (владелец 05.12: «пока без музыки»)"},
    "frames": {k: {**{x: y for x, y in base["frames"][k].items() if x != "shots"}, "shots": v} for k, v in E.items()},
}
json.dump(edit, open(os.path.join(VD, "edit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"_": "Надписи и кот-ведущий L02 (build_edit.py): редко и по делу; числа у верхнего края ушли в якоря.",
           "phrases": FX}, open(os.path.join(VD, "fx.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(SFX, open(os.path.join(VD, "sfx.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("edit.json:", sum(len(v) for v in E.values()), "планов на", len(E), "картинок")
