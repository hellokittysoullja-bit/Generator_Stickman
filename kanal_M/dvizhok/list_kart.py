#!/usr/bin/env python3
"""Лист картинок с подписями: python3 dvizhok/list_kart.py out.jpg имя имя … (2 в ряд, 836 px, сетка координат 1920×1080 по краям)."""
import sys
from PIL import Image,ImageDraw,ImageFont
import os
B='/home/user/library_M/originals/';n=[q for q in sys.argv[2:] if os.path.exists(B+q+'.png') or print('нет',q)];K=2;w,h=900,506
o=Image.new('RGB',(K*w,(len(n)+K-1)//K*h),'#000');d=ImageDraw.Draw(o);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
for i,q in enumerate(n):
    im=Image.open(B+q+'.png').convert('RGB').resize((w-6,h-6),Image.LANCZOS);x,y=i%K*w,i//K*h;o.paste(im,(x+3,y+3))
    for t in range(200,1920,200):d.line([(x+3+t*(w-6)/1920,y+3),(x+3+t*(w-6)/1920,y+11)],fill='#ff2020',width=2);d.text((x-8+t*(w-6)/1920,y+10),str(t//100),font=f,fill='#ff2020',stroke_width=2,stroke_fill='#fff')
    for t in range(200,1080,200):d.line([(x+3,y+3+t*(h-6)/1080),(x+11,y+3+t*(h-6)/1080)],fill='#ff2020',width=2);d.text((x+12,y-8+t*(h-6)/1080),str(t//100),font=f,fill='#ff2020',stroke_width=2,stroke_fill='#fff')
    d.text((x+10,y+h-34),q,font=f,fill='#ffff00',stroke_width=3,stroke_fill='#000')
o.save(sys.argv[1],quality=90)
