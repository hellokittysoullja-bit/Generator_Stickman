"""Рилс 201 «Записаться к врачу» — формат «3D-игра» (партия 10.12, videos/game3d_batch_1012.py). Призыв «ЗВОНОК».
Говорят: n — мама (female2), k — Дима (male2), c — кот (Daniel)."""
TITLE = 'Рилс 201 «Записаться к врачу»'
NAMES = {'n': 'мама', 'k': 'Дима', 'c': 'кот'}
VOICE = {'n': 'female2', 'k': 'male2'}
VISITOR = 'mama'
LINES = [
    ('n', 'Ты записался к врачу?', '[energetic] Ты записался к врачу?'),
    ('k', 'Почти. Я на этапе «скоро».', 'Почти. Я на этапе «скоро».'),
    ('c', 'Ты на этом этапе месяц.', 'Ты на этом этапе месяц.'),
    ('k', 'А вдруг там спросят что-то сложное?', 'А вдруг там спросят что-то сложное?'),
    ('c', 'Спросят имя.', 'Спросят имя.'),
    ('k', 'А если я его забуду?!', '[energetic] А если я его забуду?!'),
    ('c', 'Я подскажу. Дима.', 'Я подскажу. Дима.'),
    ('k', 'Алло? Да. Запишите на пятницу.', 'Алло? Да. Запишите на пятницу.'),
    ('k', 'Я записался! Я взрослый!', '[energetic] Я записался! Я взрослый!'),
    ('n', 'Горжусь. Теперь стоматолог.', 'Горжусь. Теперь стоматолог.'),
    ('k', 'Нет!', '[energetic] Нет!'),
    ('c', 'Напиши «ЗВОНОК», чтобы страшные звонки не висели месяцами.', 'Напиши «ЗВОНОК», чтобы страшные звонки не висели месяцами.'),
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
TAIL = 0.6
SHOTS = [
    {'set': 'home', 'dima': 'sit', 'face': {'vis': 'angry'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'home', 'dima': 'sit', 'face': {'dima': 'smile'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'zoom': True, 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'phone', 'face': {'dima': 'shock'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'despair', 'face': {'dima': 'shock'}, 'zoom': True, 'cam': 'dima'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'home', 'dima': 'phone', 'face': {'dima': 'smile'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'home', 'dima': 'joy', 'face': {'dima': 'smile'}, 'zoom': True, 'cam': 'stand'},
    {'set': 'home', 'dima': 'stand', 'face': {'vis': 'smile'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'home', 'dima': 'floor', 'face': {'dima': 'shock'}, 'zoom': True, 'cam': 'floor'},
    {'set': 'home', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
]
