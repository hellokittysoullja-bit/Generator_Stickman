"""Библиотека ПРЕДМЕТОВ студии (не сцен): параметрические функции, вынутые из рилсов 101–136. Брать по желанию, рисовать
заново тоже можно. Список с подписями и картинкой — studio/props/CATALOG.md и catalog.jpg.

В рилсе студии папка копируется в common/studio_props/:
    from studio_props import timer, calendar, screen, badges
    o.append(timer.timer_face(860, 560, .85, 120))           # секундомер «2:00» — число только из текста фразы
Ещё предметы — в ките (common/): PR.* (props.py: 300+ функций — PR.mug, PR.laptop, PR.window, PR.desk, PR.clock, PR.heart,
PR.sparkles, PR.check_mark …), alarm.alarm (будильник), h4.cta_code (призыв кодовым словом), story_cta_tg (TG-карточка),
costume (костюмы кота). Модуль studio_props.extra собирает их ссылками в одном месте."""
