# Чистая озвучка L02 (06.12)

**`daniel_one_take_clean.mp3` — весь сценарий ОДНИМ тейком** (владелец 05.12: «да на платную озвучку тейком… голос
сохраняй рядом с видосом, чтоб можно было его использовать снова»; `scripts/lumean_one_take.py`, заказ
01a248bd-57a5-73aa-95bc-68d0585d86b8, 430,7 с). Голос Daniel по шаблону бренда (`docs/reels_brand.json`,
voice_template 01a17014-ca70-7107-9d46-066b80ccf709). Только голос: без музыки, без звуков, без правки пауз и темпа.

- `one_take_alignment/NN.csv` — посимвольная разметка по секциям (HOOK, BLOCK 1–3, FINAL), время от начала секции;
- `one_take_section_offsets.json` — где каждая секция начинается в тейке;
- `lumean_order.json` — заказ.

В ролике голос ускорен ×1,05 без смены высоты (`python scripts/voice_tempo.py videos/L02_otvlechenie 1.05`) и паузы
сжаты до 0,6/0,38 с (`fix_pauses.py`, `edit.json look.pause_targets`) — как в эталоне L01; этот файл не меняется.
