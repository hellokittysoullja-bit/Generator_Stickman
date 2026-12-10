"""Партия рилсов формата «3D-игра» 194–203 (владелец 10.12: «1 рилс такой как в тесте и ещё 10… сценарий, текст,
длина — всё на тебе»). Пишет videos/NN_slug/episode.py для voice.py и scripts/game3d/make_reel.py.

Реплика: (говорит, текст, план). План — строка слов: режим Димы (sit, type, despair, floor, stand, joy, phone),
cam:<камера>, cat:desk|floor, f:<лицо Димы>, v:<лицо гостя>, zoom, scr:<текст экрана, | — новая строка>.
По умолчанию: кот говорит — крупно кот на столе; Дима — крупно Дима; гость (n) — крупно гость."""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

VOICES = {"boss": "female", "mama": "female2", "girl": "female3"}
WHO = {"boss": "начальница", "mama": "мама", "girl": "подруга"}

REELS = [
    ("194_3d_telefon", "Пять минут в телефоне", "home", "mama", "ФОКУС", [
        ("k", "Проверю телефон. Пять минут.", "phone"),
        ("c", "Это было в шесть.", "sit"),
        ("k", "А сейчас сколько?", "phone"),
        ("c", "Девять.", "sit zoom"),
        ("k", "Как?! Я же только открыл!", "phone f:shock zoom"),
        ("c", "Ты посмотрел сорок видео про продуктивность.", "sit"),
        ("k", "Зато я теперь всё знаю.", "sit f:smug"),
        ("c", "И что ты сделал?", "sit"),
        ("k", "Ничего.", "despair f:sad zoom"),
        ("c", "Положи телефон в другую комнату. На десять минут.", "sit cam:dima_wide"),
        ("k", "Ладно… Ого, я уже пишу!", "type scr:ДИПЛОМ|Глава 1|я пишу!!"),
        ("n", "Дима, ужинать!", "sit v:smile"),
        ("k", "Мам, я работаю!", "joy f:smile zoom"),
        ("c", "Напиши «ФОКУС», чтобы вечером делать дела, а не листать.", "sit"),
    ]),
    ("195_3d_uborka", "Убери комнату", "home", "mama", "ШАГ", [
        ("n", "Дима, убери комнату. Сегодня.", "sit v:angry"),
        ("k", "Сейчас! Только план составлю.", "sit f:smile"),
        ("c", "Ты составляешь план уборки уже час.", "sit"),
        ("k", "Там четыре цвета маркеров!", "type scr:ПЛАН УБОРКИ|1. купить маркеры|2. красиво|3. ..."),
        ("c", "А носок на полу всё ещё там.", "floor cat:floor zoom"),
        ("k", "Комната слишком большая. Я сдаюсь.", "floor f:sad"),
        ("c", "Убери только стол. Одну вещь.", "floor cat:floor"),
        ("k", "Одну кружку… О, и тарелку… И книги!", "stand f:smile"),
        ("n", "Ничего себе. Кто ты и где мой сын?", "stand v:smile"),
        ("k", "Это всё одна кружка!", "joy f:smile zoom"),
        ("c", "Напиши «ШАГ», чтобы большие дела начинались с маленького.", "sit"),
    ]),
    ("196_3d_kursovaya", "Курсовая до полуночи", "home", "girl", "НАЧАТЬ", [
        ("k", "Курсовая до полуночи. Начинаю!", "type f:smile scr:Курсовая||"),
        ("c", "Ты открыл документ.", "sit"),
        ("k", "Да! И поменял шрифт.", "sit f:smug"),
        ("c", "Три раза.", "sit zoom"),
        ("k", "Шрифт важен для настроения!", "sit f:angry"),
        ("c", "Сейчас одиннадцать.", "sit"),
        ("k", "Почему время так быстро?!", "despair f:shock zoom"),
        ("c", "Напиши одно предложение. Самое тупое.", "sit cam:dima_wide"),
        ("k", "Тема важная, потому что… О, а дальше само!", "type scr:Курсовая|Тема важная,|потому что...|а дальше само!"),
        ("c", "Видишь? Страшно только до первой строки.", "sit"),
        ("k", "Я гений! Ну почти.", "joy f:smile zoom"),
        ("c", "Напиши «НАЧАТЬ», чтобы садиться за дело без паники в последний час.", "sit"),
    ]),
    ("197_3d_pismo", "Письмо клиенту", "office", "boss", "ОТВЕТ", [
        ("n", "Дима, ты ответил клиенту?", "sit v:angry"),
        ("k", "Ещё нет. Письмо сложное.", "sit f:sad"),
        ("c", "Там вопрос: да или нет.", "sit"),
        ("k", "Но надо же ответить идеально!", "phone f:shock"),
        ("c", "Письмо висит три дня.", "sit zoom"),
        ("k", "Он меня уже ненавидит!", "despair f:sad zoom"),
        ("c", "Напиши «да». Одно слово.", "sit"),
        ("k", "Да… Отправить… Всё?!", "type scr:Ответ:|Да.||[ОТПРАВЛЕНО]"),
        ("n", "Клиент пишет: спасибо, быстро!", "sit v:smile"),
        ("k", "Быстро! Через три дня!", "joy f:smile zoom"),
        ("c", "Напиши «ОТВЕТ», чтобы письма не висели в голове неделями.", "sit"),
    ]),
    ("198_3d_ponedelnik", "С понедельника", "home", "mama", "СЕГОДНЯ", [
        ("k", "С понедельника начинаю бегать!", "joy f:smile"),
        ("c", "Ты так говорил в прошлый понедельник.", "sit"),
        ("k", "Тогда у меня не было кроссовок.", "sit f:smug"),
        ("c", "Теперь есть.", "sit zoom"),
        ("k", "Теперь нужны новые наушники.", "phone f:smug"),
        ("c", "И идеальная погода. И настроение.", "sit"),
        ("k", "Ну да. А пока я полежу.", "floor f:smile"),
        ("c", "Встань и дойди до двери. Просто до двери.", "floor cat:floor zoom"),
        ("k", "До двери… А может, до подъезда?", "stand f:shock"),
        ("k", "Я пробежал целый двор!", "joy f:smile zoom"),
        ("c", "Напиши «СЕГОДНЯ», чтобы начинать не с понедельника, а сейчас.", "sit"),
    ]),
    ("199_3d_sozvon", "Созвон через минуту", "office", "boss", "ВОВРЕМЯ", [
        ("n", "Дима, созвон через минуту. Ты где?", "sit v:angry"),
        ("k", "Какой созвон?!", "sit f:shock zoom"),
        ("c", "Тот, что в календаре. Красный.", "sit"),
        ("k", "Я думал, это просто красивый цвет!", "phone f:shock"),
        ("c", "Камера, наушники. Десять секунд.", "sit zoom"),
        ("k", "Я не готов! Я в худи!", "despair f:shock zoom"),
        ("c", "Все в худи. Включай.", "sit"),
        ("n", "О, Дима! Отлично выглядишь.", "sit v:smile"),
        ("k", "Спасибо. Я всегда готов.", "sit f:smug"),
        ("c", "Конечно.", "sit zoom"),
        ("c", "Напиши «ВОВРЕМЯ», чтобы не узнавать о делах за минуту до них.", "sit"),
    ]),
    ("200_3d_spisok", "Список дел", "home", "mama", "ОДНО", [
        ("k", "Пишу список дел. Двадцать пунктов!", "type f:smile scr:ДЕЛА:|1. составить список|2. ...|3. ..."),
        ("c", "А первый пункт какой?", "sit"),
        ("k", "Составить список.", "sit f:smug"),
        ("c", "Вычеркни его.", "sit zoom"),
        ("k", "Готово! Я продуктивный!", "joy f:smile"),
        ("c", "Осталось девятнадцать.", "sit"),
        ("k", "Девятнадцать?! Я устал читать.", "floor f:sad zoom"),
        ("c", "Выбери один. Самый маленький.", "floor cat:floor"),
        ("k", "Выбросить фантик.", "stand f:smug"),
        ("k", "Всё! Минус один! Давай ещё!", "joy f:smile zoom"),
        ("c", "Напиши «ОДНО», чтобы список не пугал, а делался.", "sit"),
    ]),
    ("201_3d_vrach", "Записаться к врачу", "home", "mama", "ЗВОНОК", [
        ("n", "Ты записался к врачу?", "sit v:angry"),
        ("k", "Почти. Я на этапе «скоро».", "sit f:smile"),
        ("c", "Ты на этом этапе месяц.", "sit zoom"),
        ("k", "А вдруг там спросят что-то сложное?", "phone f:shock"),
        ("c", "Спросят имя.", "sit"),
        ("k", "А если я его забуду?!", "despair f:shock zoom"),
        ("c", "Я подскажу. Дима.", "sit"),
        ("k", "Алло? Да. Запишите на пятницу.", "phone f:smile"),
        ("k", "Я записался! Я взрослый!", "joy f:smile zoom"),
        ("n", "Горжусь. Теперь стоматолог.", "stand v:smile"),
        ("k", "Нет!", "floor f:shock zoom"),
        ("c", "Напиши «ЗВОНОК», чтобы страшные звонки не висели месяцами.", "sit"),
    ]),
    ("202_3d_vyhodnoy", "Выходной", "home", "girl", "ОТДЫХ", [
        ("n", "Что делаешь в выходной?", "sit v:smile"),
        ("k", "Отдыхаю! Ну, точнее, думаю о делах.", "floor f:smile"),
        ("c", "Он лежит и переживает.", "floor cat:floor"),
        ("k", "Это активный отдых.", "floor f:smug"),
        ("n", "А дела?", "floor v:angry"),
        ("k", "Дела я тоже не делаю. Двойной провал.", "despair f:sad zoom"),
        ("c", "Одно дело на двадцать минут. Потом отдыхай честно.", "sit"),
        ("k", "Ладно. Таймер. Пошли!", "type f:angry scr:ТАЙМЕР|20:00||погнали"),
        ("k", "Сделал! Теперь отдыхаю без вины!", "joy f:smile zoom"),
        ("n", "Кино?", "stand v:smile"),
        ("k", "Кино!", "joy f:smile"),
        ("c", "Напиши «ОТДЫХ», чтобы выходные были отдыхом, а не тревогой.", "sit"),
    ]),
    ("203_3d_ekzamen", "Экзамен завтра", "home", "mama", "УЧЁБА", [
        ("k", "Завтра экзамен. Начну учить вечером.", "sit f:smug"),
        ("c", "Сейчас вечер.", "sit"),
        ("k", "Поздним вечером!", "sit f:smile"),
        ("c", "Сейчас поздний вечер.", "sit zoom"),
        ("k", "Как ты это делаешь?!", "sit f:shock zoom"),
        ("c", "Смотрю на часы.", "sit"),
        ("k", "Сорок билетов! Я не успею!", "despair f:sad zoom"),
        ("c", "Один билет. Первый.", "sit cam:dima_wide"),
        ("k", "Билет один… Так, я это знаю!", "type f:smile scr:Билет 1|я это знаю!|"),
        ("k", "Я знаю три билета! Это почти сорок!", "joy f:smile zoom"),
        ("c", "Это три.", "sit zoom"),
        ("c", "Напиши «УЧЁБА», чтобы не учить всё в последнюю ночь.", "sit"),
    ]),
]


def shot(spk, spec, setname):
    w = spec.split()
    mode = next((x for x in w if x in ("sit", "type", "despair", "floor", "stand", "joy", "phone")), "sit")
    opt = {x.split(":", 1)[0]: x.split(":", 1)[1] for x in w if ":" in x and not x.startswith("scr:")}
    scr = spec.split("scr:", 1)[1].replace("|", "\n") if "scr:" in spec else None
    d = dict(set=setname, dima=mode)
    face = {}
    if "f" in opt:
        face["dima"] = opt["f"]
    if "v" in opt:
        face["vis"] = opt["v"]
    if face:
        d["face"] = face
    if "zoom" in w:
        d["zoom"] = True
    if scr:
        d["screen"] = scr
    cat = opt.get("cat")
    if spk == "c":
        d["cat"] = cat or ("floor" if mode == "floor" else "desk")
        d["cam"] = opt.get("cam", "cat")
    elif spk == "k":
        if cat:
            d["cat"] = cat
        elif mode in ("sit", "type", "phone"):
            d["cat"] = "desk"
        d["cam"] = opt.get("cam") or {"joy": "stand", "stand": "stand", "despair": "dima", "floor": "floor"}.get(mode, "screen" if scr else "dima")
    else:
        d["vis"] = "stand"
        d["cam"] = opt.get("cam", "vis")
    return d


def voice_text(i, spk, text):
    v = text.replace("… ", "… [short pause] ")
    if i == 0 or (spk == "k" and text.endswith("!")):
        v = "[energetic] " + v
    return v


def write(slug, title, setname, visitor, word, lines):
    d = os.path.join(ROOT, slug)
    os.makedirs(d, exist_ok=True)
    num = slug.split("_")[0]
    L = [(s, t, voice_text(i, s, t)) for i, (s, t, *_) in enumerate(lines)]
    shots = [shot(s, " ".join(rest), setname) for s, _, *rest in lines]
    src = [f'"""Рилс {num} «{title}» — формат «3D-игра» (партия 10.12, videos/game3d_batch_1012.py). Призыв «{word}».',
           f'Говорят: n — {WHO[visitor]} ({VOICES[visitor]}), k — Дима (male2), c — кот (Daniel)."""',
           f"TITLE = {('Рилс ' + num + ' «' + title + '»')!r}",
           f"NAMES = {{'n': {WHO[visitor]!r}, 'k': 'Дима', 'c': 'кот'}}",
           f"VOICE = {{'n': {VOICES[visitor]!r}, 'k': 'male2'}}",
           f"VISITOR = {visitor!r}",
           "LINES = ["] + [f"    {x!r}," for x in L] + ["]",
           f"GAPS = {[0.3] * (len(L) - 1)!r}", "TAIL = 0.6", "SHOTS = ["] + [f"    {x!r}," for x in shots] + ["]"]
    open(os.path.join(d, "episode.py"), "w").write("\n".join(src) + "\n")


if __name__ == "__main__":
    for r in REELS:
        write(*r)
        print(r[0], len(r[5]))
