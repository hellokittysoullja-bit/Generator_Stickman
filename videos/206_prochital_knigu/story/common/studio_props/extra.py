"""Предметы кита и scripts/ одной точкой входа: будильник, призыв кодовым словом, TG-карточка, костюмы кота."""
import os
import sys

import alarm as _alarm
import costume  # noqa: F401  (costume.use("sport"|"overalls"|"host"|"forecast"|"detective"|"driver"|"anchor"))
import h4

alarm = _alarm.alarm            # alarm(cx, cy, size=200, hh=7, mm=0, ring=0, t=0, press=0, squash=1, rot=0, uid="al")
alarm_shadow = _alarm.shadow    # shadow(cx, floor_y, size=200)
alarm_ring = _alarm.ring_marks  # ring_marks(cx, cy, size=200, t=0, amp=1)
cta_code = h4.cta_code          # cta_code(t, a, b, word=None, size=None) — целый план призыва кодовым словом


def tg():
    """Модуль TG-карточки призыва (scripts/story_cta_tg.py): tg().frame(t, t0=…, press=…) — готовый кадр;
    tg().prepare(); tg().layer(t, t0, press) — слоем в своей сцене. press ≥ t0 + 1,0 с."""
    sys.path.insert(0, os.path.join(h4.REPO, "scripts"))
    import story_cta_tg
    return story_cta_tg


def laptop_cta():
    """Призыв «ноутбук» 2D (scripts/story_cta_laptop.py): laptop_cta().frame(t, t0=…, press=…), как tg()."""
    sys.path.insert(0, os.path.join(h4.REPO, "scripts"))
    import story_cta_laptop
    return story_cta_laptop
