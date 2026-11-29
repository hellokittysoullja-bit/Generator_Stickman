<!-- Раздел CLAUDE.md дословно, как был до сокращения 29.11 (git show dc3486bc:CLAUDE.md). Правила из него — в CLAUDE.md, здесь — всё целиком: замеры, история, рассуждения. -->
## Установка
```
python -m venv .venv && .venv/bin/pip install -r requirements.txt   # Windows: .venv\Scripts\pip
```
FFmpeg обязателен. `cp config.example.env .env`, вписать ключ шлюза. Положить образцы стиля в `look/style/` (и героя в `look/hero.png`, если он есть). Цены моделей картинок — `python scripts/list_models.py image`.
