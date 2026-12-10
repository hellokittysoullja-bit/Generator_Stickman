"""Рилс 203 «Экзамен завтра» — формат «3D-игра» (партия 10.12, videos/game3d_batch_1012.py). Призыв «УЧЁБА».
Говорят: n — мама (female2), k — Дима (male2), c — кот (Daniel)."""
TITLE = 'Рилс 203 «Экзамен завтра»'
NAMES = {'n': 'мама', 'k': 'Дима', 'c': 'кот'}
VOICE = {'n': 'female2', 'k': 'male2'}
VISITOR = 'mama'
LINES = [
    ('k', 'Завтра экзамен. Начну учить вечером.', '[energetic] Завтра экзамен. Начну учить вечером.'),
    ('c', 'Сейчас вечер.', 'Сейчас вечер.'),
    ('k', 'Поздним вечером!', '[energetic] Поздним вечером!'),
    ('c', 'Сейчас поздний вечер.', 'Сейчас поздний вечер.'),
    ('k', 'Как ты это делаешь?!', '[energetic] Как ты это делаешь?!'),
    ('c', 'Смотрю на часы.', 'Смотрю на часы.'),
    ('k', 'Сорок билетов! Я не успею!', '[energetic] Сорок билетов! Я не успею!'),
    ('c', 'Один билет. Первый.', 'Один билет. Первый.'),
    ('k', 'Билет один… Так, я это знаю!', '[energetic] Билет один… [short pause] Так, я это знаю!'),
    ('k', 'Я знаю три билета! Это почти сорок!', '[energetic] Я знаю три билета! Это почти сорок!'),
    ('c', 'Это три.', 'Это три.'),
    ('c', 'Напиши «УЧЁБА», чтобы не учить всё в последнюю ночь.', 'Напиши «УЧЁБА», чтобы не учить всё в последнюю ночь.'),
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
TAIL = 0.6
SHOTS = [
    {'set': 'home', 'dima': 'sit', 'face': {'dima': 'smug'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'sit', 'face': {'dima': 'smile'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'zoom': True, 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'sit', 'face': {'dima': 'shock'}, 'zoom': True, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'despair', 'face': {'dima': 'sad'}, 'zoom': True, 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'dima_wide'},
    {'set': 'home', 'dima': 'type', 'face': {'dima': 'smile'}, 'screen': 'Билет 1\nя это знаю!\n', 'cat': 'desk', 'cam': 'screen'},
    {'set': 'home', 'dima': 'joy', 'face': {'dima': 'smile'}, 'zoom': True, 'cam': 'stand'},
    {'set': 'home', 'dima': 'sit', 'zoom': True, 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
]
