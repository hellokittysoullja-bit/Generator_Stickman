# сетка поверх картинки x2: python3 setka2.py out.png имя x0 y0 x1 y1 шаг [ширина]
import sys;from PIL import Image,ImageDraw,ImageFont
o,k,x0,y0,x1,y1,sh=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]);W=int(sys.argv[8]) if len(sys.argv)>8 else 1900
f=ImageFont.truetype('/home/user/Generator_Stickman/assets/fonts/ShantellSans-ExtraBold.ttf',18);i=Image.open('x2/'+k+'.png').convert('RGB');print(i.size);a=i.crop((x0,y0,x1,y1));s=W/a.width;a=a.resize((W,int(a.height*s)),3);d=ImageDraw.Draw(a)
for x in range((x0+sh-1)//sh*sh,x1,sh):d.line([((x-x0)*s,0),((x-x0)*s,a.height)],fill='#e03030');d.text(((x-x0)*s+2,1),str(x),fill='#c00',font=f,stroke_width=3,stroke_fill='white')
for y in range((y0+sh-1)//sh*sh,y1,sh):d.line([(0,(y-y0)*s),(a.width,(y-y0)*s)],fill='#3050e0');d.text((1,(y-y0)*s+1),str(y),fill='#00a',font=f,stroke_width=3,stroke_fill='white')
a.save(o)
