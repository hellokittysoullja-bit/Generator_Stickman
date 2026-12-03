"""Голос рилсов про Лизу (158+): та же сборка, что voice.py (реплики отдельно, тишина внутри режется, GAPS между
репликами), но свои говорящие: l — Лиза (female2, от первого лица), f — другая девушка (female3), m/b — мужчина (голос
канала male, по умолчанию). voice.py не правится: словари говорящих дополняются здесь.

    python videos/nikita_common/liza_voice.py videos/158_liza_spisok
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice  # noqa: E402

voice.VOICE.update({"l": "female2", "f": "female3"})
voice.NAMES.update({"l": "Лиза", "f": "коллега", "m": "начальник", "b": "начальник"})

if __name__ == "__main__":
    vd = os.path.abspath(sys.argv[1])
    e = voice.episode(vd)
    voice.NAMES.update(getattr(e, "NAMES", {}))
    voice.write_lines(vd, e)
    voice.build(vd, e)
