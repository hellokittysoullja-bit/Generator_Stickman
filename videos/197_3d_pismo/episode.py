"""Рилс 197 «Письмо клиенту» — формат «3D-игра» (партия 10.12, videos/game3d_batch_1012.py). Призыв «ОТВЕТ».
Говорят: n — начальница (female), k — Дима (male2), c — кот (Daniel)."""
TITLE = 'Рилс 197 «Письмо клиенту»'
NAMES = {'n': 'начальница', 'k': 'Дима', 'c': 'кот'}
VOICE = {'n': 'female', 'k': 'male2'}
VISITOR = 'boss'
LINES = [
    ('n', 'Дима, ты ответил клиенту?', '[energetic] Дима, ты ответил клиенту?'),
    ('k', 'Ещё нет. Письмо сложное.', 'Ещё нет. Письмо сложное.'),
    ('c', 'Там вопрос: да или нет.', 'Там вопрос: да или нет.'),
    ('k', 'Но надо же ответить идеально!', '[energetic] Но надо же ответить идеально!'),
    ('c', 'Письмо висит три дня.', 'Письмо висит три дня.'),
    ('k', 'Он меня уже ненавидит!', '[energetic] Он меня уже ненавидит!'),
    ('c', 'Напиши «да». Одно слово.', 'Напиши «да». Одно слово.'),
    ('k', 'Да… Отправить… Всё?!', '[energetic] Да… [short pause] Отправить… [short pause] Всё?!'),
    ('n', 'Клиент пишет: спасибо, быстро!', 'Клиент пишет: спасибо, быстро!'),
    ('k', 'Быстро! Через три дня!', '[energetic] Быстро! Через три дня!'),
    ('c', 'Напиши «ОТВЕТ», чтобы письма не висели в голове неделями.', 'Напиши «ОТВЕТ», чтобы письма не висели в голове неделями.'),
]
GAPS = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
TAIL = 0.6
SHOTS = [
    {'set': 'office', 'dima': 'sit', 'face': {'vis': 'angry'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'office', 'dima': 'sit', 'face': {'dima': 'sad'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'office', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'office', 'dima': 'phone', 'face': {'dima': 'shock'}, 'cat': 'desk', 'cam': 'dima'},
    {'set': 'office', 'dima': 'sit', 'zoom': True, 'cat': 'desk', 'cam': 'cat'},
    {'set': 'office', 'dima': 'despair', 'face': {'dima': 'sad'}, 'zoom': True, 'cam': 'dima'},
    {'set': 'office', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
    {'set': 'office', 'dima': 'type', 'screen': 'Ответ:\nДа.\n\n[ОТПРАВЛЕНО]', 'cat': 'desk', 'cam': 'screen'},
    {'set': 'office', 'dima': 'sit', 'face': {'vis': 'smile'}, 'vis': 'stand', 'cam': 'vis'},
    {'set': 'office', 'dima': 'joy', 'face': {'dima': 'smile'}, 'zoom': True, 'cam': 'stand'},
    {'set': 'office', 'dima': 'sit', 'cat': 'desk', 'cam': 'cat'},
]
