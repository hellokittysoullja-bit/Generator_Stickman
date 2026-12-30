# лист вырезанных фигур с сеткой координат (в пикселях слоя): python3 setka.py out.png шаг имя…
import sys;from PIL import Image,ImageDraw,ImageFont
o,sh,K=sys.argv[1],int(sys.argv[2]),sys.argv[3:];f=ImageFont.truetype('/home/user/Generator_Stickman/assets/fonts/ShantellSans-ExtraBold.ttf',17)
cols=min(3,len(K));W=1950//cols;R=[]
for k in K:
    i=Image.open('sloi/'+k+'.png');s=min(W/i.width,900/i.height);a=Image.new('RGB',i.size,'#cfe3f5');a.paste(i,(0,0),i);a=a.resize((int(i.width*s),int(i.height*s)),3);d=ImageDraw.Draw(a)
    for x in range(0,i.width,sh):d.line([(x*s,0),(x*s,a.height)],fill='#e03030' if x%(sh*5)==0 else '#f0a0a0');d.text((x*s+2,1),str(x),fill='#c00',font=f)
    for y in range(0,i.height,sh):d.line([(0,y*s),(a.width,y*s)],fill='#3050e0' if y%(sh*5)==0 else '#a0b0f0');d.text((1,y*s+1),str(y),fill='#00a',font=f)
    d.text((a.width//2-60,a.height-24),f'{k} {i.width}x{i.height}',fill='#000',font=f);R.append(a)
rows=[R[i:i+cols] for i in range(0,len(R),cols)];H=sum(max(i.height for i in r)+6 for r in rows);c=Image.new('RGB',(1960,H),'#777');y=0
for r in rows:
    x=0
    for i in r:c.paste(i,(x,y));x+=W+4
    y+=max(i.height for i in r)+6
c.save(o)
