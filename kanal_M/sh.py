import sys,math
from PIL import Image,ImageDraw
n=sys.argv[2:];c=3;W=Image.new('RGB',(c*620,math.ceil(len(n)/c)*414))
for i,x in enumerate(n):
    im=Image.open(f'originals/{x}.png').convert('RGB').resize((616,410));ImageDraw.Draw(im).text((6,6),x,fill='red');W.paste(im,(i%c*620,i//c*414))
W.save(sys.argv[1],quality=88)
