"""26.12, L05: огоньком считается только то, что горит на тёмном хвосте (песок в часах и рама зеркала — нет)."""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import alive_find  # noqa: E402


def _pic(tail):
    im = np.full((900, 1400, 3), 250, np.uint8)
    if tail:
        cv2.rectangle(im, (480, 395), (530, 700), (45, 44, 48), -1)
    cv2.ellipse(im, (505, 340), (34, 60), 0, 0, 360, (250, 120, 30), -1)
    cv2.ellipse(im, (505, 360), (18, 34), 0, 0, 360, (255, 205, 60), -1)
    return im


def test_flame_only_on_dark_tail():
    assert alive_find.find(_pic(True))["flame"] is not None
    assert alive_find.find(_pic(False))["flame"] is None
