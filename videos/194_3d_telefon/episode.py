"""Рилс 194 «Пять минут в телефоне» — формат «3D-игра» (партия 10.12, videos/game3d_batch_1012.py). Призыв «ФОКУС».
Говорят: n — мама (female2), k — Дима (male2), c — кот (Daniel)."""
TITLE = 'Рилс 194 «Пять минут в телефоне»'
NAMES = {'n': 'мама', 'k': 'Дима', 'c': 'кот'}
VOICE = {'n': 'female2', 'k': 'male2'}
VISITOR = 'mama'
LINES = [
    ('k', 'Проверю телефон. Пять минут.', '[energetic] Проверю телефон. Пять минут.'),
    ('c', 'Это было в шесть.', 'Это было в шесть.'),
    ('k', 'А сейчас сколько?', 'А сейчас сколько?'),
    ('c', 'Девять.', 'Девять.'),
    ('k', 'Как?! Я же только открыл!', '[energetic] Как?! Я же только открыл!'),
    ('c', 'Ты посмотрел сорок видео про продуктивность.', 'Ты посмотрел сорок видео про продуктивность.'),
    ('k', 'Зато я теперь всё знаю.', 'Зато я теперь всё знаю.'),
    ('c', 'И что ты сделал?', 'И что ты сделал?'),
    ('k', 'Ничего.', 'Ничего.'),
    ('c', 'Положи телефон в другую комнату. На десять минут.', 'Положи телефон в другую комнату. На десять минут.'),
    ('k', 'Ладно… Ого, я уже пишу!', '[energetic] Ладно… [short pause] Ого, я уже пишу!'),
    ('n', 'Дима, ужинать!', 'Дима, ужинать!'),
    ('k', 'Мам, я работаю!', '[energetic] Мам, я работаю!'),
    ('c', 'Напиши «ФОКУС», чтобы вечером делать дела, а не листать.', 'Напиши «ФОКУС», чтобы вечером делать дела, а не листать.'),
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
TAIL = 0.6
SHOTS = [
    {'set': 'home', 'dima': 'phone', 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'phone', 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'zoom': True, 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'phone', 'face': {'dima': 'shock'}, 'zoom': True, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'sit', 'face': {'dima': 'smug'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'despair', 'face': {'dima': 'sad'}, 'zoom': True, 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'dima_wide'},
    {'set': 'home', 'dima': 'type', 'screen': 'ДИПЛОМ\nГлава 1\nя пишу!!', 'cat': 'desk', 'cam': 'screen'},
    {'set': 'home', 'dima': 'sit', 'face': {'vis': 'smile'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'home', 'dima': 'joy', 'face': {'dima': 'smile'}, 'zoom': True, 'cam': 'stand'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
]
