"""Рилс 193 «Отчёт через час» — тест формата «3D-игра» (владелец 10.12 прислал образец: сценка-ситком в графике старой
3D-игры, реплики персонажей, пиксельные субтитры). Вид Х (комедия), призыв СТАРТ. Говорящие: n — начальница (female),
k — Дима (male2), c — кот (Даниил, шаблон по умолчанию)."""
TITLE = "Рилс 193 «Отчёт через час»"
NAMES = {"n": "начальница", "k": "Дима", "c": "кот"}
LINES = [
    ("n", "Дима, отчёт через час. Он готов?", "[energetic] Дима, отчёт через час. Он готов?"),
    ("k", "Конечно! Почти!", "[energetic] Конечно! Почти!"),
    ("c", "Ты даже файл не создал.", "Ты даже файл не создал."),
    ("k", "Я морально готовлюсь.", "Я морально готовлюсь."),
    ("c", "Пятьдесят минут.", "Пятьдесят минут."),
    ("k", "Сначала идеальный план!", "[energetic] Сначала идеальный план!"),
    ("c", "Двадцать минут.", "Двадцать минут."),
    ("k", "Всё. Мы обречены.", "Всё. Мы обречены."),
    ("c", "Напиши одну строку. Плохую.", "Напиши одну строку. [short pause] Плохую."),
    ("k", "Одну плохую… О, вторая! Третья!", "Одну плохую… [short pause] О, вторая! Третья!"),
    ("n", "Дима, ну что?", "Дима, ну что?"),
    ("k", "Отправил!", "[energetic] Отправил!"),
    ("c", "Напиши «СТАРТ», если ты тоже готовишься вместо того, чтобы начать.",
     "Напиши «СТАРТ», если ты тоже готовишься вместо того, чтобы начать."),
]
GAPS = [0.25, 0.3, 0.3, 0.35, 0.3, 0.35, 0.3, 0.35, 0.3, 0.35, 0.25, 0.4]
TAIL = 0.6

# ─── формат «3D-игра» (scripts/game3d/director.py): план на реплику ───
VISITOR = "boss"
O = "office"
SHOTS = [
    dict(set=O, dima="sit", vis="stand", cam="vis", face={"vis": "angry"}),
    dict(set=O, dima="sit", cat="desk", cam="dima", face={"dima": "smile"}, zoom=True),
    dict(set=O, dima="sit", cat="desk", cam="cat", zoom=True),
    dict(set=O, dima="sit", cat="desk", cam="dima", face={"dima": "smug"}),
    dict(set=O, dima="sit", cat="desk", cam="cat"),
    dict(set=O, dima="joy", cam="stand", face={"dima": "smile"}),
    dict(set=O, dima="sit", cat="desk", cam="cat", zoom=True),
    dict(set=O, dima="despair", cam="dima", face={"dima": "sad"}, zoom=True),
    dict(set=O, dima="sit", cat="desk", cam="dima_wide", face={"dima": "sad"}),
    dict(set=O, dima="type", cat="desk", cam="screen", screen="ОТЧЁТ\nплохая строка\nвторая!\nтретья!!"),
    dict(set=O, dima="type", vis="stand", cam="vis", face={"vis": "angry"}),
    dict(set=O, dima="joy", cam="stand", face={"dima": "smile"}, zoom=True),
    dict(set=O, dima="sit", cat="desk", cam="cat"),
]
