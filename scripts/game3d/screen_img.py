"""Экран ноутбука для формата «3D-игра»: документ с синей шапкой и строками пиксельным шрифтом."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

text, path = sys.argv[1], sys.argv[2]
img = Image.new("RGB", (660, 420), (245, 246, 250))
d = ImageDraw.Draw(img)
d.rectangle((0, 0, 660, 36), fill=(45, 90, 200))
font = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "PressStart2P-Regular.ttf"), 26)
y = 64
for ln in text.split("\n"):
    d.text((24, y), ln, font=font, fill=(20, 20, 30))
    y += 46
img.save(path)
