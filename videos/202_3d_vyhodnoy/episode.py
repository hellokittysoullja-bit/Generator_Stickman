"""Рилс 202 «Выходной» — формат «3D-игра» (партия 10.12, videos/game3d_batch_1012.py). Призыв «ОТДЫХ».
Говорят: n — подруга (female3), k — Дима (male2), c — кот (Daniel)."""
TITLE = 'Рилс 202 «Выходной»'
NAMES = {'n': 'подруга', 'k': 'Дима', 'c': 'кот'}
VOICE = {'n': 'female3', 'k': 'male2'}
VISITOR = 'girl'
LINES = [
    ('n', 'Что делаешь в выходной?', '[energetic] Что делаешь в выходной?'),
    ('k', 'Отдыхаю! Ну, точнее, думаю о делах.', 'Отдыхаю! Ну, точнее, думаю о делах.'),
    ('c', 'Он лежит и переживает.', 'Он лежит и переживает.'),
    ('k', 'Это активный отдых.', 'Это активный отдых.'),
    ('n', 'А дела?', 'А дела?'),
    ('k', 'Дела я тоже не делаю. Двойной провал.', 'Дела я тоже не делаю. Двойной провал.'),
    ('c', 'Одно дело на двадцать минут. Потом отдыхай честно.', 'Одно дело на двадцать минут. Потом отдыхай честно.'),
    ('k', 'Ладно. Таймер. Пошли!', '[energetic] Ладно. Таймер. Пошли!'),
    ('k', 'Сделал! Теперь отдыхаю без вины!', '[energetic] Сделал! Теперь отдыхаю без вины!'),
    ('n', 'Кино?', 'Кино?'),
    ('k', 'Кино!', '[energetic] Кино!'),
    ('c', 'Напиши «ОТДЫХ», чтобы выходные были отдыхом, а не тревогой.', 'Напиши «ОТДЫХ», чтобы выходные были отдыхом, а не тревогой.'),
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
TAIL = 0.6
SHOTS = [
    {'set': 'home', 'dima': 'sit', 'face': {'vis': 'smile'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'home', 'dima': 'floor', 'face': {'dima': 'smile'}, 'cam': 'floor'},
    {'set': 'home', 'dima': 'floor', 'cat': 'floor', 'cam': 'cat'},
    {'set': 'home', 'dima': 'floor', 'face': {'dima': 'smug'}, 'cam': 'floor'},
    {'set': 'home', 'dima': 'floor', 'face': {'vis': 'angry'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'home', 'dima': 'despair', 'face': {'dima': 'sad'}, 'zoom': True, 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'type', 'face': {'dima': 'angry'}, 'screen': 'ТАЙМЕР\n20:00\n\nпогнали', 'cat': 'desk', 'cam': 'screen'},
    {'set': 'home', 'dima': 'joy', 'face': {'dima': 'smile'}, 'zoom': True, 'cam': 'stand'},
    {'set': 'home', 'dima': 'stand', 'face': {'vis': 'smile'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'home', 'dima': 'joy', 'face': {'dima': 'smile'}, 'cam': 'stand'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
]
