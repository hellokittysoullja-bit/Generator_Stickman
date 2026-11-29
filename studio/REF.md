# Справка студии — читать по необходимости (STUDIO.md — порядок и правила)

Числа ниже — замер кодом кита (`studio/kit`, `studio/engine`), координаты мира сцены (до камеры), RFL = 1560 — пол.
Любой кадр проверить за ~1 с без клипов: `python3 studio/story_make.py videos/NNN/story --frame s05 [12.3]` →
`story/.frame_s05.png` + рамки (hero/face/cat/prop/text) и замечания `layout.check`.

## 0. Шпаргалка сцены `ext_a/scenes.py` (полная)
```python
from h4 import *                     # W(i), WE(i) — начало/конец слова i; T0(id), T1(id) — план; stress(i, u); ramp(t, a, d);
                                     # bump(t, a); pop(t, a); shake(t, a, amp); ease_io/ease_out/clamp; tf(svg, x, y, k, rot);
                                     # text(s, x, y, size, fill, stroke, sw) — жирная надпись; plain(...) — без обводки;
                                     # word_print(t, t0, x, y, size, word) — печатное жёлтое слово; RFL = 1560 — пол
from h4 import CT, PR, lib, people   # кот, предметы кита (PR.*), геометрия (lib.rrect, lib.rect_pts…), люди
from engine import camera, layout, motion, pose
from studio_props import timer, calendar, screen, badges     # предметы из рилсов 101–136 (CATALOG.md)

def frame_s03(t):
    a, b = T0("s03"), T1("s03")
    o = [plain_room(t)]                                       # комната: стена в полоску, плинтус, пол (wall=цвет)
    f = stand(300, t, "proud82", "d82_one", k=.78)            # Дима стоя; f["head"], f["wrist"], f["scale"]
    o.append(f["svg"])
    o.append(cat(800, RFL, 1.1, t, dict(look=(-.7, -.2), smile=1.0, paw=.6)))
    u = ease_io(ramp(t, a, b - a))
    return view("".join(o), 540, 1040, 1.05 + .05 * u, 0, t=t)   # камера: точка мира в центр кадра, масштаб; надписи сверху сами
```
- **Хук:** `return hook_view(body, t, HIT, cx, cy, s, dx=dx, dy=dy)` (HIT = `stress(0, .3)`), петля — `loop_view(body, t, a, b, HIT, cx, cy, s)`.
- **Дима:** `stand(x, t, expr, pose, k=.78, flip=False, head_add=…)`; сидя — `people.dima82(x, hip, k, expr, "sit_desk", t=t,
  feet=people.sit_kw(x, hip, k)["feet"], arms=…)`; `people.dima82(x, hip, k, expr, pose, t=t, feet="stand", arms={"n": ("ik",
  (x, y), -1)})` — рука к точке. Позы: d82_rest, d82_one, d82_hold, d82_press, d82_shrug, d82_mug, d82_look_up, d82_pocket,
  x82_point, x82_show, x82_talk, sit_desk, d81_phone, d81_cup. Мимика: calm82, proud82, laugh82, wow82, panic82, rush82,
  strain, relief, puzzled82, squint82, sure82, look82, focus, scared, sleepy, surprise, upset, calm_smile.
  Ходьба/бег — `people.dima82_walk(x, y, k, phase, t=t)`, `people.dima82_run(...)`: **y — таз, не пол** (на полу мест кита
  `y = PL.FLOOR - (people.LEG_LEN - 12) * k - 6`); в кровати — `people.dima_bed(...)`. На местах кита пол 1500, а `stand()`
  по умолчанию ставит на `RFL` 1560 — передавай `stand(..., fl=PL.FLOOR)`.
- **Кот:** `cat(x, y, k, t, st)` — (x, y) низ лап. st: `look=(dx, dy)` −1…1, `smile` 0…1, `perk` (уши), `tilt` (°),
  `blink`, `squint`, `paw`/`paw_dx` (правая лапа вверх), `paw_l`/`paw_l_dx` (левая), `legs` (прыжок), `walk` (фаза),
  `sleep`, `cross` (лапы на груди), `tail` (°), `flame_e`, `sx`/`sy`/`rot`. Клубком — `CT.curl(x, y, k, st, t)`.
- **Руки и лапы по цели:** `f = pose.reach(lambda arms: people.dima82(x, hip, k, "calm82", "d82_rest", t=t, feet="stand",
  arms=arms), n=(720, 980))` — локоть согнут, цель дальше руки подтягивается (`f["reach"]["n"]["clamped"]`).
  `st.update(pose.paw(x, y, k, (900, 1300)))` — лапа кота к точке; `pose.paw_tip(x, y, k, st)` — где подушечка.
- **Костюмы кота** (рисуются внутри групп кота — дышат, прыгают, наклоняются с ним, в призыве тоже):
  `import costume; costume.use("sport" | "overalls" | "host" | "forecast" | "detective" | "driver" | "anchor")` один раз
  в начале scenes.py. Свои костюмы: тело — `CT.WEAR["body"] = fn` или `st["wear_body"] = svg`; голова —
  `CT.WEAR["head"]` / `st["wear_head"]` (выше глаз, y < 1034 рисунка кота); предмет в лапе — `CT.WEAR["hold"] = fn(tip,
  raised)` (правая) / `st["paw_item"] = svg` (левая, хват в (0, 0)); рукава — `CT.WEAR["sleeve"]` / `st["sleeve"] = (цвет,
  тень)`. Координаты — рисунка кота: CX 836, низ 1306, шея (836, 1150), туловище 744…928 × 1142…1296, глаза 1072 ± 38.
  Образцы: `common/costume.py` (sport, overalls), `common/costume129.py` (detective).
- **Надписи:** заголовок хука — `extra()["title"]` в plan.py (рисуется сам, `big_title`), плашки — `"label"`, `"label2"`
  (`t_in`, `t_out`, `text`); кодовое слово — `"kot"` (`t_in`, `t_small`, `t_out`); рукописное — `hand_text` (мало букв).
  Сдвинуть надпись с лиц: `x, y = layout.place_text(x, y, w, h)` (после того как герои нарисованы).
- **Автокамера:** `cx, cy, s = camera.frame([hero_box, cat_box, prop_box], hero=hero_box)` — всё в полосе 140…1300,
  герой ≥ 45 %. Рамки — `layout.REG["world"]` после рисования или свои числа.
- **Вторичная анимация:** `motion.secondary(svg, x, y, t, breath=.02, sway=2, hit=W(5), pop=.15)`,
  `motion.windup(t, W(5))` (замах → удар), `motion.spring(t, W(5))`, `motion.shadow(x, RFL, w, lift)`, `motion.bob(t)`.
- **Главный предмет плана** отметь для проверки: `layout.prop("будильник", (x0, y0, x1, y1))`; предмет у лица — `layout.item`.
- **Будильник:** `import alarm; alarm.alarm(cx, cy, size, hh, mm, ring, t)`. **Призыв кодом:** `cta_code(t, a, b)`.
  **TG-карточка:** `import story_cta_tg as tg` (scripts/ уже в пути) → `return tg.frame(t, t0=W(i), press=W(j))`
  (press ≥ t0 + 1 с; всё главное выше 1300); слоем — `tg.prepare()`, `body, (cx, cy, s, rot) = tg.layer(t, t0, press)`.
- Предметы: `PR.*` (300+: mug, laptop, window, desk, clock, heart, sparkles, check_mark, phone_flat, calendar, door, bed,
  pillow, sweat, speed_arcs, glow …) — полный список `python3 studio/props/catalog.py --pr`; вынутые из рилсов —
  `studio/props/CATALOG.md` и `catalog.jpg`. Рисовать своё свободным кодом — можно и нужно: рилсы не одинаковые.

## 1. Размеры фигур
| что | вызов | (x, y) — это | замер |
|---|---|---|---|
| Дима стоя | `stand(x, t, expr, pose, k=.78)` | x — середина, ноги на RFL | k .78: голова центр (x+46, 660), верх ~497, рост ~1060 (55 % кадра при s 1); k .6: голова 867, рост ~820; k 1.0: голова 408, рост ~1360 |
| Дима за столом | `dima_desk(t, …, x=360)` в `desk_room` | x — таз, DHIP 1010, стол DESK_Y 1000, пол FL 1300 | голова (434, 744), рамка 342…510 × 639…1163 |
| Дима сидя (свой) | `people.dima82(x, hip, k, expr, "sit_desk", t=t, feet=people.sit_kw(x, hip, k)["feet"])` | (x, hip) — таз | голова ≈ hip − 270·k (k .5) |
| Дима в кровати | `people.dima_bed(x, y, k, expr, roll, sit, t=…, cover="chest"/"nose", flip=False)` | **(x, y) — таз** | лёжа (sit 0): голова **слева** (x − 550·k, y − 30·k), подушка (x − 590·k, y + 70·k) — её рисует сама; ноги вправо до x + 680·k; сидя (sit 1): голова (x − 30·k, y − 380·k); `flip=True` — голова справа. Ставить таз на матрас: y ≈ низ кровати − 126·k_кровати |
| кот сидит | `cat(x, y, k, t, st)` | (x, y) — низ лап | k 1: рамка x − 154…x + 232 × y − 387…y + 9 (хвост с огоньком справа), морда x − 80…+80 × y − 310…y − 160 |
| кот клубком | `CT.curl(x, y, k, st, t)` | (x, y) — середина низа клубка | k 1: рамка x − 240…+230 × y − 220…+40, голова слева на лапах (x − 140, y − 88) |
| кровать | `PR.bed(x, y, k)` | ножки на (x, y) | изголовье слева x − 288·k…x − 246·k, верх y − 330·k; матрас y − 126·k…y − 96·k (постель класть на y − 118·k); низкая спинка справа x + 258·k…x + 290·k, верх y − 190·k |
| дверь | `PR.door(x, y, k, ajar)` | низ по центру | ширина x ± 236·k, верх y − 960·k; ручка (x + 150·k, y − 470·k) |
| табурет | `PR.stool(x, y, k)` | **центр сиденья сверху** | сиденье эллипс ±112·k × 30·k; ножки до y + 300·k (ставить y = пол − 300·k) |
| окно | `PR.window(x, y, w=520, h=640, mode, t, seed, far=False, curtain=True)` | центр дна рамы | рама x ± w/2, верх y − h, рама 18 px, подоконник y…y + 22 |

`PR.window`: `mode` — `night` (луна, звёзды мерцают с t), `evening` (синий с тёплой полосой), `day`, `snow` (бледное
небо, дальше как day); `far=True` — холмы и дорога вдаль; `curtain=True` — шторы по бокам (цвет по mode: ночь
фиолетовые, вечер сливовые, день жёлтые), открыты, не анимируются — «раздвинуть» рисуй своими прямоугольниками поверх.

## 2. Рисование своим кодом (`from h4 import *` даёт всё)
- `shape(pts, fill, inner="", w=5, seed=0)` — замкнутая фигура с обводкой тушью от руки; `inner` — SVG внутри (тени,
  блики, обрезаны по фигуре). Точка `(x, y, 1)` — острый угол, `(x, y)` — сглаживается.
- `blob(pts, color, op=1)` — заливка без обводки (тень, блик, пятно).
- `line(pts, w=4, color=INK, taper=.6, wmin=.12, seed=3, op=1)` — линия тушью, сужается к концам (`taper=0` — ровная).
- `ellipse_pts(cx, cy, rx, ry, n=12, rot=0)` — точки эллипса для shape/blob; `lib.rrect(x0, y0, x1, y1, r)` —
  скруглённый прямоугольник; `lib.rect_pts`; `ink.band(pts, w0, w1)` — «колбаска» вдоль линии (хвост, палец).
- `seed` — разный у разных фигур, иначе дрожание линий одинаковое.

## 3. Надписи плана — `extra()` в plan.py
```python
def extra(W, WE, T, T1, end):            # T, T1 — словари {id: секунды}: T["s14"], T1["s14"] (не функции)
    return {
        "title": {"text": "С ПЕРВОГО\nРАЗА", "t_in": 0.0, "t_out": T["s03"], "hits": [1, 2, 5], "why": "хук с кадра 0"},
        "label": {"text": "ВОТ ЧТО Я ПОМЕНЯЛ", "t_in": W(21), "t_out": W(57), "why": "фраза решения и решение"},
        "label2": {"text": "8:00 И КОФЕ", "t_in": W(73), "t_out": T["s18"] - .12, "why": "итог", "w": 560},
        "kot": {"text": "КОТ", "t_in": T["s14"], "t_small": T["s15"], "t_out": W(70), "small": 120, "why": "кодовое слово"},
    }
```
- `title` — крупная, экранная, камера её не двигает; 3+ слова — **две строки через `\n`** (кегль под ширину 968 px,
  ≤ 190). `hits` — индексы слов, на которых надпись вздрагивает.
- `label` — жёлтая плашка y 220 (кегль 58, ширина 660), `label2` — y 220, кегль 70, ширина `w` (560). Обе выскакивают
  на `t_in`, тают на `t_out`. Две плашки одновременно не ставить.
- `kot` — кодовое слово: крупно рисует план-призыв (`cta_code`), с `t_small` до `t_out` — маленьким (кегль `small`)
  в углу; угол выбирается сам на первом кадре плана: верх-лево (60, 330) → верх-право → ниже (y 470), где не задевает
  лиц (`h4.small_spot`).

## 4. Обязательные элементы — `studio/must.py` (story_make: шаг `must` до клипов и проверка кадров после)
| код | что сценарий задаёт | что обязано быть |
|---|---|---|
| TITLE | всегда | `title` с t_in 0; кегль ≥ 103 (эталоны 110 — 171, 129 — 164, 132 — 190, 136 — 103); одна строка из 3+ слов, если две строки дают кегль ×1,25 — ошибка (110b: 112 против 171); текст = `hook_screen`; в кадре 0 |
| CHANGE | фраза «Вот что я поменял(а)» | плашка «ВОТ ЧТО Я ПОМЕНЯЛ» с ≤ +0,6 с от начала фразы, видна ≥ 1,2 с; в кадре |
| RESULT | `result_screen` в reel.json, «итог «…»» в брифе `docs/story_brief_NNN.md` или в строке очереди | плашка с этим текстом на фразе-итоге (`result_beat`, номер с 1; по умолчанию последняя фраза не-призыв), ≥ 0,7 с; в кадре |
| CTA | `cta: "code: СЛОВО"` и фраза «Напиши…» | `kot` с тем же словом; план начинается с фразы призыва (± 0,45 с); слово в кадре на его первом кадре |
| LOOP | всегда | последний план — `loop` после последнего слова; его `frame_` рисует хук (`loop_view`, `hook_cam`, `hook_body`, `frame_<хук>`) |
Сверено: эталоны 110, 129, 132, 136 и рилсы 109–136 — чисто; 110b — три ошибки (TITLE, CHANGE, RESULT).
`init --from-reel` переносит итог исходного рилса (`label2`) в `result_screen`.

## 5. Хук: кадр 0 и «≥ 30 %»
`hook_view` даёт влёт `anim.hook_cam`: на кадре 0 масштаб ×0,68 (и поворот −3,4°), к 0,2 с — ×1,0, на ударе — ×1,07.
Правило «главный предмет хука на кадре 0 ≥ 30 % высоты кадра» меряется **с влётом**: значит в камере плана (без влёта)
предмет ≥ 0,30 / 0,68 ≈ **44 % высоты** (≈ 850 px). Отметь его `layout.prop("будильник", box)` — render меряет кадр 0
хука и пишет HOOK0_SMALL. Надпись хука занимает верх 135…~520: предмет ниже 560 (`layout.SAFE_TOP_HOOK`).

## 6. Проверки рамок (`layout.check`, story_qc)
- HERO_SMALL (< 45 % высоты) не действует: `"closeup": True` в плане; Дима сидя (`feet` не "stand" или поза `sit_*`) и
  лёжа (`dima_bed`) — pose sit/lie в рамке.
- TEXT_ON_FACE / ITEM_ON_FACE — ошибки; CAT_OVER_PROP, CAT_OVER_HERO, HERO_CUT, HOOK0_SMALL — замечания.
- Кот клубком (`CT.curl`) и Дима в кровати (`dima_bed`) регистрируют рамки сами (раньше — нет).

## 7. Помощники приёмов — `from engine import fx` (одна строка, по желанию)
`fx.spring_in(svg, x, y, t, t0)` появление с пружинкой; `fx.type_text(t, t0, "ПЯТЬ РАЗ", x, y, 90)` печать по буквам;
`fx.strike(t, t0, x0, y0, x1, y1)` зачёркивание; `fx.count_to(t, t0, 5, x, y, 160, unit=" РАЗ")` число из фразы
(выскакивает целым: бегущих счётчиков нет, правило 11); `fx.stamp(t, t0, "ГОТОВО", x, y)` штамп;
`dx, dy = fx.shake(t, t0)` тряска камеры; `fx.card_in(svg, t, t0, x, y, side="right")` влёт карточки.
Также `motion.secondary/windup/spring/shadow/bob`, `pose.reach/paw`, `camera.frame` (STUDIO.md).

## 8. Что перерисовывает клипы (кэш `studio/render.py`, ключ клипа)
| правка | что перерисуется |
|---|---|
| `frame_sNN` (и `frame_*`, которые он зовёт) | только этот клип |
| код scenes.py вне `frame_*` (помощники сцены), другие .py группы (свой костюм) | **все клипы группы** |
| `common/` (кит) | **все** |
| `voice/words.json` (переозвучка, `words_pin.json`) | **все** |
| границы плана (начало в P) | этот клип, соседний, и клипы, чей код называет его id (`T0("s05")`); код, перебирающий `SH["shots"]`, — все |
| надпись `extra()` | клипы, чьё окно (t0 − pad … t1 + pad) задевает её время |
| описание `what` | ничего |
| `scripts/anim.py`, `story_cta_tg.py`, `story_cta_laptop.py` | **все** |
Поэтому: общие помощники сцены писать сразу, потом планы; правки по листу — внутри `frame_sNN`.

## 9. Лист и кадр
`.sheet.jpg` — кадр с середины каждого плана, 360 px в ширину, 6 в ряд, подпись «id время сцена». Один кадр —
`--frame sNN [t]` (PNG 1080×1920, ~1 с).

## 10. Ответы на вопросы пилота 110c
- **Хук: HOOK0 и надпись.** На кадре 0 главное — ≥ 30 % высоты кадра с влётом (×0,68), всё значимое — ниже y 560 (под
  надписью хука). Если главное — «герой с предметом», отметь их общую рамку одним предметом:
  `layout.prop("Дима с будильником", camera.union([hero_box, alarm_box]))` — HOOK0_SMALL меряет её. Рамку героя бери
  после рисования: `next(b["box"] for b in layout.REG["world"] if b["kind"] == "hero")`.
- **Формат `sfx()`** в plan.py: `def sfx(W, T): return [(имя, почему, где), …]`, имя — из `assets/sfx/reels/library.json`,
  где — `{"word": i}` (пик на начале слова i, `"offset": 0.1` — сдвиг), или `{"t": секунды}`; громкость —
  `"gain_db": -4`. Пример: `[("oof", "провал: дверь закрыта", {"word": 13}), ("level_up", "итог", {"t": T["s16"] + .2, "gain_db": -3})]`.
  Ручные звуки главнее авто.
- **`label2` до конца слова:** `"label2": {"text": "8:00 И КОФЕ", "t_in": W(73), "t_out": WE(77), "why": "итог", "w": 560}` —
  `WE(i)` — конец слова i; плашка тает 0,15 с после `t_out`.
- **`people.dima_bed(x, y, k, expr, roll, sit, t=…, cover, arm, col, seed, pillow_col, flip)`** возвращает
  `dict(svg, head=(x, y) центр головы, wrist={"f": …, "n": …} запястья, pillow=(x, y) подушки, scale=k)`; (x, y) — таз.
- **Руки:** `f = pose.reach(lambda arms: stand(x, t, expr, pose, k=.85, arms=arms), n=(tx, ty), f=None)` — `stand` передаёт
  `arms` в `people.dima82`; цель ближней руки `n`, дальней `f`. В результате: `f["wrist"]`, `f["elbow"]`, `f["hold"]` —
  точка в ладони ближней руки (куда класть кружку, телефон), `f["hold_f"]` — дальней, `f["reach"]["n"]["clamped"]` —
  рука не достала. Пробная фигура `pose.reach` больше не оставляет второй рамки героя (было: две рамки на кадр).
- **`room.kitchen_scene(t, mode)`** (координаты мира): стена до y 1440, пол с y 1400 (линия плинтуса 1400–1446); окно с
  деревом — центр дна (70, 920), 470 × 720; фартук плитки x 560…1760, y 640…940; верхние шкафы x 620…1360, y 160…560;
  столешница y 934…970 от x 540, раковина (900, 940); нижние шкафы до y 1400. Возвращает dict(bg, chairs_back, table, front).
- **`--status`** показывает ошибки story_qc (из `.qc.txt` этого запуска) и строки «ОБЯЗАТЕЛЬНО …» из лога.
- **`--preview` с шагом qc** гоняет story_qc по черновику (reel_preview.mp4 и clips_preview во временной папке).

## 11. Новые проверки 29.11 (must, до клипов; рамки — `studio/scene_boxes.py`, ~10–25 с)
EDGE (Диму с кистями режет боковой край > 2 %; главный предмет за краем > 15 %), TEXT_ON_PROP (надпись > 50 % на
предмете), STILL (в плане меняется только камера), PAIN (на каждую боль из `"pains"` — вставка), CHANGE (плашка решения
на каждом плане до призыва), RICH (`studio/richness.py`: богатство не ниже медианы эталонов — планы с движением фигур,
вставки, действия Димы, надписи, герой ≥ 45 %). Все сверены с эталонами 110, 129, 132, 136: на них 0 ошибок.

## 12. Обставленные места и акценты (29.11, после слепого теста 110d)
`studio/kit/places.py`: `bedroom`, `kitchen` (окно на улицу, `bus_u` — автобус), `hall`, `study`, `corridor` (`number` на
двери), `street` (`bus_u`). Каждое: `P = PL.<место>(t, tod, v, …)` → `P["svg"]` (фон с обстановкой), `P["fg"]` (свет
поверх), `P["a"]` (якоря мира), `P["cam"]` (общий план ≈ вся комната). Пол — y 1500 (`PL.FLOOR`), улица — 1400.
Детали по отдельности: `PL.sky_window`, `PL.curtains`, `PL.rug`, `PL.picture`, `PL.shelf`, `PL.street_view`, `PL.wall`.
Акценты эмоций — `engine/fx.py`: `idea`, `zzz`, `sweat`, `sparks`, `heart`, `exclaim`, `question`, `steam` (x, y, t, t0, dur).
Проверка DETAIL (`must.scene_check`): медиана элементов обстановки (SVG мира без героев и надписей) в планах с Димой —
не меньше 90 % оригинала того же рилса (110b/c/d → 110: 271 → порог 244), без оригинала — не меньше наименьшей медианы
эталонов 110, 129–136 (130: 156). Медианы эталонов — `studio/etalon_detail.json` (пересчёт: `must.detail_ref(…, recompute=True)`).
