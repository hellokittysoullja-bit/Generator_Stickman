# Каталог предметов студии (studio/props)

Картинка — `catalog.jpg` (ячейка на функцию, подпись — имя). Подключение: `from studio_props import <модуль>`. Пересборка: `python3 studio/props/catalog.py`. Ещё ~300 предметов кита — `PR.*` (props.py), список — `python3 studio/props/catalog.py --pr`.

- `phone.phone(x, y, k, inner, bg='#fbf8f1')` —  Пример: `phone(270, 290, .5, text('2 мин', 0, 20, 70, fill='#1d2448', stroke='#fff', sw=4))`
- `phone.phone_big(x, y, k, inner)` —  Пример: `phone_big(270, 290, .55, '')`
- `timer.timer_face(x, y, k, left, pulse=0.0)` —  Пример: `timer_face(270, 300, 1.4, 120)`
- `timer.timer_label(x, y, k, left, label='СЕЙЧАС')` —  Пример: `timer_label(270, 250, .7, 120, 'СЕЙЧАС')`
- `timer.timer_badge(x, y, k, secs, t, ring=0.0)` —  Пример: `timer_badge(270, 300, 1.0, 120, 1.0)`
- `calendar.cal30(x, y, k=1.0, circle=0.0, paw=0.0, crossed=0, mark2=0.0, glow=0.0, rot=0.0)` — Настенный календарь 30 дней (центр). circle — красный круг вокруг «1» рисуется; paw — отпечаток лапы на «1»; Пример: `cal30(270, 300, .5, circle=1.0, paw=1.0, crossed=3)`
- `calendar.big_cal(x, y, k, label, num, flip=0.0, seed=0)` —  Пример: `big_cal(270, 300, .6, 'ПН', 1)`
- `calendar.mini_cal(x, y, k, rot=0.0)` —  Пример: `mini_cal(270, 300, 1.0)`
- `calendar.cal_leaf(label, sub, x, y, k, rot=0.0)` —  Пример: `cal_leaf('ПН', 'дело', 270, 300, .7)`
- `calendar.wall_cal(x, y, k, year, t, circ=0.0, cross=0.0, seed=0)` — Настенный лист месяца с годом сверху; «ПН» в первой колонке обведён / перечёркнут. Пример: `wall_cal(270, 300, .5, '2026', 1.0, circ=1.0)`
- `screen.laptop_front(x, y, k, inner, glow=0.0)` — Ноутбук анфас (низ корпуса (x, y)): экран 640×400 с содержимым inner (центр экрана 0,0). Пример: `laptop_front(270, 420, .6, '')`
- `screen.mail_ui(inner, title='Письмо')` —  Пример: `tf(mail_ui(text('Привет', 0, 0, 60, fill='#1d2448', stroke='#fff', sw=2), 'Письмо'), 270, 300, .5)`
- `screen.envelope(x, y, k, open_u=0.0, dot=1.0, rot=0.0)` — Конверт письма на экране: красная точка «непрочитано»; open_u — клапан откидывается, лист выезжает. Пример: `envelope(270, 300, 1.2, open_u=.6)`
- `screen.monitor(x, y, k, inner)` — Монитор на столе: (x, y) — низ подставки. Пример: `monitor(270, 470, .6, '')`
- `screen.browser(n, w=900.0, h=1000.0, progress=None, page='doc', title='Отчёт', plus_x=False, active=0)` — Окно браузера (центр 0,0): n вкладок в полосе сверху, страница — документ. Пример: `tf(browser(4, w=700, h=600), 270, 300, .6)`
- `kitchen.boss_mug(x, y, k, t, hp=1.0, angry=1.0, fall=0.0, clean=0.0, glow=0.0)` — Кружка-босс (дно в (x, y)): грязная кружка с злыми глазами, над ней полоска здоровья; fall — падает набок; clean — чистая и довольная. Пример: `boss_mug(270, 470, 2.2, 1.0, hp=.6)`
- `kitchen.dish_pile(x, y, k=1.0, n=9, t=0.0, face=True, flies=True)` — Гора посуды (x, y — низ): тарелки, кружки; глаза на верхней тарелке; мухи. Пример: `dish_pile(270, 470, .7, t=1.0)`
- `kitchen.fridge(x, y, k=1.0, op=1.0, dashed=False)` — Холодильник, дно по центру, высота 900·k. dashed — только пунктирный контур (от него ничего не осталось). Пример: `fridge(270, 500, .5)`
- `door.door_ajar(x, y, u)` —  Пример: `tf(door_ajar(0, 0, .35), 270, 520, .8)`
- `paper.case_folder(x, y, k, close, stamp_t=None, t=0.0)` — Папка «ДЕЛО»: створка закрывается (close 0…1), штамп «ЗАКРЫТО». Пример: `case_folder(270, 300, .6, .5, stamp_t=.5, t=1.0)`
- `paper.folder(x, y, k, label='ОТЧЁТ', rot=0.0, web=0.0)` —  Пример: `folder(270, 300, .8)`
- `paper.plane(x, y, k, rot=0.0)` —  Пример: `plane(270, 300, 1.2, -10)`
- `paper.paper_plane(x, y, k, rot=0.0)` —  Пример: `paper_plane(270, 300, 1.2, -10)`
- `speech.bubble(x, y, w, h, u, words_, tail=(-60, 70), size=60)` —  Пример: `bubble(270, 280, 440, 220, 1.0, 'две минуты')`
- `rating.stars(x, y, r, n_on, u_list=None, gap=None)` — Ряд из 5 звёзд с центром (x, y): первые n_on — золотые (u_list — проявление каждой), остальные серые. Пример: `stars(270, 300, 40, 4)`
- `rating.review(x, y, k, n_on, lines, t=0.0, u=1.0, star_u=None, expr='calm', line_u=None, ticks=None)` — Карточка отзыва 860×(220+70·строк) (центр): аватар-мозг, звёзды, текст отзыва. Пример: `review(270, 300, .5, 5, ['Начал за 2 минуты'])`
- `badges.plaque(n, x, y, u)` —  Пример: `plaque(1, 270, 300, 1.0)`
- `badges.number_badge(n, x, y, u=1.0, r=78.0)` —  Пример: `number_badge(2, 270, 300)`
- `badges.stamp_word(x, y, k, u, word='СДАН', rot=-14.0)` — Красный штамп: u — шлепок (масштаб с перелётом). Пример: `stamp_word(270, 300, 1.0, 1.0)`
- `badges.check_stamp(x, y, u, t)` — Отметка: лаймовый круг маркера и галочка; u — проявление (0…1). Пример: `check_stamp(270, 300, 1.0, 1.0)`
- `badges.trophy(x, y, k, u=1.0)` —  Пример: `trophy(270, 330, 1.0)`
- `badges.battery(x, y, k, level, col=None)` — Батарейка горизонтально (центр x, y): корпус 300×150, ячейки по уровню. Пример: `battery(270, 300, 1.0, .3)`
- `badges.gift(x, y, k=1.0, lid=0.0, label='2 МИНУТЫ', col='#e2453a', sq=0.0)` — Коробка-подарок (дно по центру) с бантом и надписью; lid 0…1 — крышка слетает вверх-вбок. Пример: `gift(270, 440, .8)`
- `badges.confetti(t, t0, n=22, cx=540, y0=400, spread=1000)` —  Пример: `tf(confetti(1.2, 1.0, cx=540, y0=400), 0, 0, .5)`
- `comment.comment_field(x, y, digit, t, t_d, k=1.0)` — Поле комментария с крупной жёлтой цифрой (печатная цифра выскакивает на t_d). Пример: `comment_field(270, 300, '7', 1.0, .5, .5)`
- `things.padlock(x, y, k, state='red', shake_=0.0, t=0.0, tag='', open_=0.0)` — Огромный навесной замок: дужка, корпус, скважина, лампочка (red/green). open_ — дужка выскакивает. Пример: `padlock(270, 300, .5)`
- `things.mic(x, y, k=1.0, rot=0.0)` —  Пример: `mic(270, 300, 1.2)`
- `things.drill(x, y, k, rot=0.0, spin=0.0)` —  Пример: `drill(270, 300, .8)`
- `things.loupe(x, y, k, rot=0.0)` —  Пример: `loupe(270, 300, 1.2)`
- `things.cat_glasses(x, y, k)` — Круглые очки на кота draw(x, y, k): глаза в (±44, −234)·k от точки лап. Пример: `cat(270, 520, .9, 1.0) + cat_glasses(270, 520, .9)`
- `extra.alarm(cx, cy, size=200.0, hh=7.0, mm=0.0, ring=0.0, t=0.0, press=0.0, squash=1.0, rot=0.0, uid='al')` —  Пример: `alarm(270, 300, 230, hh=7, mm=0, ring=1.0, t=1.0)`

Предметы кита одной строкой (h4/PR): будильник `alarm.alarm`, призыв `h4.cta_code`, TG-карточка `story_cta_tg`, костюмы `costume.use(...)` — см. `extra.py` и STUDIO.md.

