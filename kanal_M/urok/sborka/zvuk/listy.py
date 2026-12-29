# листы: спектры звуков и фонов, уровни дорожек старое/новое; python3 listy.py
import sys,os;sys.path.insert(0,'/home/user/library_M/dvizhok');import audio2 as a;from audio2 import *;from PIL import Image,ImageDraw,ImageFont;import sint
Sh=lambda s:ImageFont.truetype('/home/user/library_M/dvizhok/sh.ttf',int(s*.95));C=np.array([[250,250,246],[190,214,235],[70,130,190],[20,50,110],[10,15,40]],float)
def spec(x,W,H,T):
    x=x if x.ndim==1 else x.mean(1);x=x[:int(T*SR)];f,tt,Z=sg.stft(np.pad(x,(0,2048)),SR,nperseg=2048,noverlap=2048-480);P_=D(np.abs(Z)+1e-9);fr=np.geomspace(60,16000,H)[::-1];fi=np.clip(np.searchsorted(f,fr),0,len(f)-1)
    im=np.full((H,W),-200.);n=min(W,int(W*len(x)/SR/T));ti=np.clip((np.arange(n)/W*T*100).astype(int),0,P_.shape[1]-1);im[:,:n]=P_[fi][:,ti];im=np.clip((im-im.max()+62)/62,0,1)*4;j=np.minimum(im.astype(int),3);r=(im-j)[...,None];return Image.fromarray((C[j]*(1-r)+C[j+1]*r).astype(np.uint8))
def setka(L,out,nc,W,H,T,zag):
    nr=-(-len(L)//nc);im=Image.new('RGB',(nc*(W+14)+14,nr*(H+36)+66),'white');d=ImageDraw.Draw(im);d.text((14,12),zag,font=Sh(24),fill='black')
    for i,(n,f) in enumerate(L):
        x=ld(f,2);X=14+(i%nc)*(W+14);Y=58+(i//nc)*(H+36);TT=T or 14;im.paste(spec(x,W,H,TT),(X,Y+24));d.rectangle((X,Y+24,X+W,Y+24+H),outline=(150,150,150));d.text((X,Y),f'{n}  {len(x)/SR:.1f} с',font=Sh(15),fill='black')
        for fq in(200,1000,5000):y=Y+24+H*(1-np.log(fq/60)/np.log(16000/60));d.line((X,y,X+5,y),fill=(220,60,40),width=2)
    im.save(out,quality=88);print(out,im.size)
V=[k for k in sint.V];z=lambda k:'zv/'+k.replace(':','-')+'.wav'
for i,(p,q) in enumerate(((0,54),(54,200)),1):setka([(k,z(k)) for k in V[p:q]],f'list_zvuki{i}.jpg',9,196,120,3.5,f'Новые звуки, часть {i}. По горизонтали 3,5 с, по вертикали 60 Гц - 16 кГц (красные риски: 200, 1000, 5000 Гц)')
setka([(k,f'zv/fon-{k}.wav') for k in a.MESTA],'list_fony.jpg',4,420,150,None,'Фоны мест, 14 с каждый, 60 Гц - 16 кГц')
# уровни
import json
P='M11n';N_={};a.sobrat(P,N_);src=open('/home/user/library_M/dvizhok/audio.py').read();src=src[:src.index('st=m+(voice')].replace("open(S+'s.json')","open('/home/user/library_M/M11/m/s.json')");sys.argv=['x','M11'];O={};exec(compile(src,'audio.py','exec'),O)
W,H=1800,330;im=Image.new('RGB',(W+90,3*H+190),'white');d=ImageDraw.Draw(im);VK=N_['VK'];d.text((14,10),'Уровни по слуху к голосу, дБ. Верх: старый audio.py (М11). Ниже: audio2.py, тот же ролик + пробные фоны, тишина, удары',font=Sh(22),fill='black')
KR=dict(golos=(40,40,40),muzyka=(40,110,220),fon=(30,160,90),zvuki=(225,80,40))
def graf(Y,S,t0,t1,zg):
    d.rectangle((70,Y,70+W,Y+H),outline=(120,120,120));d.text((78,Y+4),zg,font=Sh(18),fill='black')
    for b in(0,-10,-20,-30,-40,-50):y=Y+30+(H-30)*(-b/55);d.line((70,y,70+W,y),fill=(225,225,225));d.text((14,y-10),str(b),font=Sh(17),fill='black')
    for k,x in S.items():
        e=np.maximum(D(ogib(kw(x[int(t0*SR):int(t1*SR)]),.08)/VK),-55);n=len(e);p=[(70+i,Y+30+(H-30)*(-min(3,e[int(i*n/W)])/55)) for i in range(W)];d.line(p,fill=KR[k],width=2)
    for i in range(11):d.text((70+i*W/10-(30 if i==10 else 0),Y+H+2),f'{t0+(t1-t0)*i/10:.0f} с',font=Sh(16),fill='black')
q=dict(golos=O['voice'],muzyka=O['m'],zvuki=O['fx'])
graf(50,q,14,54,'было, 14-54 с');graf(50+H+28,{k:N_[k] for k in KR},14,54,'стало, 14-54 с: комната, 20 с удар и душ, 40 с улица');graf(50+2*(H+28),{k:N_[k] for k in KR},96,136,'стало, 96-136 с: поезд, тишина музыки 104-110, ночь со 110, удар на 120')
for i,(k,n) in enumerate((('golos','голос'),('muzyka','музыка'),('fon','фон места'),('zvuki','звуки'))):d.rectangle((90+i*220,3*H+148,116+i*220,3*H+166),fill=KR[k]);d.text((124+i*220,3*H+144),n,font=Sh(20),fill='black')
im.save('list_urovni.png')
# всё подряд для ушей
o=[]
for k in V:x=ld(z(k),2);o+=[x/max(1e-9,np.abs(x).max())*.6,np.zeros((int(.5*SR),2))]
wav('/tmp/claude-0/s/462109446119/scratchpad/p.wav',np.concatenate(o));tt=0
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/claude-0/s/462109446119/scratchpad/p.wav','-b:a','192k','proslushat_zvuki.m4a'])
with open('proslushat_zvuki.txt','w') as f:
    for k,x in zip(V,o[::2]):f.write(f'{int(tt//60)}:{tt%60:04.1f} {k}\n');tt+=len(x)/SR+.5
