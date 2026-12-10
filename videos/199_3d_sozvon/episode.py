"""Рилс 199 «Созвон через минуту» — формат «3D-игра» (партия 10.12, videos/game3d_batch_1012.py). Призыв «ВОВРЕМЯ».
Говорят: n — начальница (female), k — Дима (male2), c — кот (Daniel)."""
TITLE = 'Рилс 199 «Созвон через минуту»'
NAMES = {'n': 'начальница', 'k': 'Дима', 'c': 'кот'}
VOICE = {'n': 'female', 'k': 'male2'}
VISITOR = 'boss'
LINES = [
    ('n', 'Дима, созвон через минуту. Ты где?', '[energetic] Дима, созвон через минуту. Ты где?'),
    ('k', 'Какой созвон?!', '[energetic] Какой созвон?!'),
    ('c', 'Тот, что в календаре. Красный.', 'Тот, что в календаре. Красный.'),
    ('k', 'Я думал, это просто красивый цвет!', '[energetic] Я думал, это просто красивый цвет!'),
    ('c', 'Камера, наушники. Десять секунд.', 'Камера, наушники. Десять секунд.'),
    ('k', 'Я не готов! Я в худи!', '[energetic] Я не готов! Я в худи!'),
    ('c', 'Все в худи. Включай.', 'Все в худи. Включай.'),
    ('n', 'О, Дима! Отлично выглядишь.', 'О, Дима! Отлично выглядишь.'),
    ('k', 'Спасибо. Я всегда готов.', 'Спасибо. Я всегда готов.'),
    ('c', 'Конечно.', 'Конечно.'),
    ('c', 'Напиши «ВОВРЕМЯ», чтобы не узнавать о делах за минуту до них.', 'Напиши «ВОВРЕМЯ», чтобы не узнавать о делах за минуту до них.'),
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
TAIL = 0.6
SHOTS = [
    {'set': 'office', 'dima': 'sit', 'face': {'vis': 'angry'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'office', 'dima': 'sit', 'face': {'dima': 'shock'}, 'zoom': True, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'office', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'office', 'dima': 'phone', 'face': {'dima': 'shock'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'office', 'dima': 'sit', 'zoom': True, 'cat': 'desk', 'cam': 'cat'},
    {'set': 'office', 'dima': 'despair', 'face': {'dima': 'shock'}, 'zoom': True, 'cam': 'dima'},
    {'set': 'office', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'office', 'dima': 'sit', 'face': {'vis': 'smile'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'office', 'dima': 'sit', 'face': {'dima': 'smug'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'office', 'dima': 'sit', 'zoom': True, 'cat': 'desk', 'cam': 'cat'},
    {'set': 'office', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
]
