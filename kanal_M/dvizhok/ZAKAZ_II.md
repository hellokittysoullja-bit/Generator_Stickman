# Как заказывать картинки ИИ с 29.12 (канал М)

Картинка остаётся целой. На слои не режем, лицо и лапы нарисованного Сёмы не двигаем. Живёт она тем, что сверху: кукла, вещи, знаки, погода, мысль, текст, переходы (`ozhiv.js`). Поэтому и заказываем иначе.

## Два вида заказа
1. **Фон без героя** — по нему ходит кукла. Нужны: ровный пол до обоих краёв (нижние 15–20 % кадра), свободная стена, место, где сесть или встать, один «живой» предмет (окно, экран, дверь, лампа) целиком в кадре.
2. **Цельная сложная сцена** — то, что кукла не умеет: Сёма лежит, скрючен, в толпе, держит сложную вещь, необычный ракурс. Нужны: треть кадра спокойная, голова не ближе 12 % к верху (туда встаёт знак или облако), вещь фразы видна целиком и не закрыта лапой.

Все остальные персонажи — коты разных пород и цветов, не люди.

## Не заказывать, это уже есть кодом
- Места: `mesta1.js`, `mesta2.js`, `mesta3.js`. Вещи: `veshi1.js`–`veshi3.js`, `pom.js`. Сначала посмотреть их KAT.
- Труппа: `aktery.js` (мама, начальник, кассирша, сосед и другие). Простые позы Сёмы: `kukla.js`. Крупные планы лица, лап и вещей: `krup.js`.
- Отдельную вещь на пустом фоне, график, часы, экран телефона с содержимым, дождь, снег, пар, ночь вместо дня, надпись.
- Вторую картинку ради другой мимики или крупности: крупность даёт камера. Исходник 1672×941, поэтому дальше 1,5× не наезжать.

## Обязательно в запросе
- Образец `originals/m02_proba_a.png` и начало из готовых запросов ниже, слово в слово.
- Никаких букв и цифр. Экраны, вывески, плакаты, календари — пустые: их заполняет код.
- Предмет, который оживёт, — прямо к зрителю, без перспективы и без руки поверх.
- Приглушённые цвета, 3–4 на кадр; каждый новый фон другого цвета, не третий подряд серо-зелёный.
- После получения: разметить в `mesta_ii.json`, проверить `node urok/sborka2/ozhiv/list.js para файл.jpg имя`.

## Начало запроса
**СТИЛЬ (во все):** Draw in EXACTLY the same hand-drawn style as the reference image: thick uneven slightly shaky black marker line that overshoots at corners, flat muted colour fills laid by hand, minimal face with plain flat eyes and small black pupils. No gloss, no gradients, no airbrush, no glow, no big sparkling eyes, no house plants, no string lights, no clutter. No letters, numbers or writing anywhere; every screen, sign and poster is blank.

**ФОН (после стиля):** EMPTY BACKGROUND, wide 16:9, absolutely no characters, no cat. Three or four muted colours. The floor is a flat clear strip across the whole bottom fifth of the picture, the wall continues to every edge, large free areas for a character and text to be added later.

**СЦЕНА (после стиля):** Character: the same black cat as in the reference: ear on the viewer's left folded down, ear on the right upright, three orange stripes on each cheek, yellow-green eyes, grey hoodie, dark jeans, white sneakers, black tail with a small orange flame. Two arms, two legs, one tail. He never looks at the viewer. Every other character is also a cat of a different breed and colour, never a human. SCENE, wide 16:9, three or four muted colours, one third of the picture left calm and free, clear space above every head, the floor and wall continue to every edge, no object is cut off.

## Готовые запросы (платно, только после «да» владельца)
1. **Фон, прачечная.** СТИЛЬ + ФОН + Self-service laundromat at night: a row of four washing machines facing the viewer with large round blank glass doors, one long wooden bench on the left, dusty blue wall, dark window on the right.
2. **Фон, автобус изнутри.** СТИЛЬ + ФОН + Inside of an old city bus seen from the side: two empty double seats on the left, one tall handrail in the middle, three large plain windows with nothing outside, mustard walls, empty aisle floor in front.
3. **Фон, лестничная клетка.** СТИЛЬ + ФОН + Apartment building landing: one closed brown door in the middle seen straight on, a row of blank mailboxes on the left, stairs going up on the right, brick-red lower wall and cream upper wall, a bare ceiling lamp.
4. **Фон, врач.** СТИЛЬ + ФОН + Small doctor's office: an empty desk seen from the front with a blank monitor, one chair on each side, an examination couch on the right, a large blank poster on the wall, pale pink wall.
5. **Сцена, толпа в метро.** СТИЛЬ + СЦЕНА + Crowded metro carriage: the cat is squeezed between a huge fluffy white cat and a tall thin ginger cat, his cheek pressed against the door glass, one arm stuck above his head holding a phone with a blank screen facing the viewer. Free wall on the left.
6. **Сцена, под столом.** СТИЛЬ + СЦЕНА + The cat has crawled under his own desk and sits curled up, hugging his knees; above him on the desk stand an open laptop with a blank screen facing the viewer and a leaning tower of papers. Dark teal wall, free on the right.
7. **Сцена, семейный ужин.** СТИЛЬ + СЦЕНА + Family dinner at a long table seen from the front: an old grey grandmother cat, a stout tabby father cat and a small kitten all lean towards our cat, who sits in the middle sunk low behind a mountain of dumplings. Empty wine-red wall above them takes the upper third.
8. **Сцена, вид сверху.** СТИЛЬ + СЦЕНА + Seen straight from above: the cat lies on his back on a round rug, arms and legs spread, eyes open; around him in a loose ring lie one sock, an open empty notebook, a cup and a phone with a blank screen. Plain wooden floor, wide free area on both sides.
