# Новый шкаф → слои: stena (чистая стена с полом), shk2_fon (шкаф без кота и дверец), kot_shkaf (кот с полотенцем), dver2 (дверца), dver2_l/dver2_r (распахнутые), ruchka. python3 v2/shkaf.py
import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2');import kraski as K
D,O,ss=K.D,K.O,K.ss;El=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def plitka(t,h,w):   # зеркальная укладка куска без швов
    r=np.concatenate([t,t[::-1]],0);r=np.concatenate([r,r[:,::-1]],1);return np.tile(r,(h//r.shape[0]+1,w//r.shape[1]+1,1))[:h,:w]
# --- стена и пол из комнаты
k=cv2.imread(O+'komn.png');H,W=k.shape[:2];st=plitka(k[14:470,1370:2190],H,W);p=plitka(k[1660:1882,640:2760],444,W)[:222];f=ss(np.arange(222),0,20)[:,None,None];st[1660:]=(st[1660:]*(1-f)+p*f).round().astype(np.uint8);cv2.imwrite(O+'stena.png',st)
# --- дерево песочное, как стол
a=cv2.imread(D+'v2/x2/shkaf.png');l=K.lab(a);L,A,B=[l[...,i] for i in range(3)];C=np.hypot(A,B);h=np.degrees(np.arctan2(B,A));w=(1-ss(C,20,28))*ss(L,46,62)*ss(h,8,24)*(1-ss(h,96,110))*ss(C,1.5,4)
roz=(h<44)&(C>13);w=w*(1-cv2.GaussianBlur(cv2.dilate(roz.astype(np.uint8),El(9)).astype(np.float32),(0,0),3));l[...,1]=A*(1-.24*w);l[...,2]=B*(1+.30*w)+.6*w;a=K.bgr(l)
# --- кот: тёмный мех, розовое полотенце, телефон внутри
l=K.lab(a);L,A,B=[l[...,i] for i in range(3)];C=np.hypot(A,B);h=np.degrees(np.arctan2(B,A));yy,xx=np.mgrid[0:H,0:W]
z=(xx>960)&(xx<2400)&(yy>490)&(yy<1700)&~((xx<1236)&(yy<1400))&~((xx>2290)&(yy>1120)&(yy<1500));mk=z&(L<60)&(C<15);pk=z&(C>12.5)&((h<44)|(h>330))&(L>34)&(yy>1100);gl=z&(((h>95)&(h<128)&(C>38))|((h>20)&(h<62)&(C>26)&(yy<1120)&(xx>1290)&(xx<2010)))
m=(mk|pk|gl).astype(np.uint8);q=cv2.morphologyEx(m,cv2.MORPH_OPEN,El(15));_,lb,s,_=cv2.connectedComponentsWithStats(q);q=(np.isin(lb,[i for i in range(1,len(s)) if s[i,4]>9000])).astype(np.uint8)
# пряди и кромка: тёмное рядом с телом, но не линии полки и штанги
lin=((yy>462)&(yy<478)|(yy>526)&(yy<545)|(yy>562)&(yy<580)|(yy>610)&(yy<630))&~(cv2.erode(q,El(5))>0);r=cv2.dilate(q,El(31))&((L<56)&(C<17)&~lin&z).astype(np.uint8)
m=cv2.morphologyEx(q|r,cv2.MORPH_CLOSE,El(5));hh,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);b=np.zeros_like(m);cv2.drawContours(b,[c for c in hh if cv2.contourArea(c)>4000],-1,1,-1)
# просвет внутри завитка хвоста и между хвостом и телом остаётся фоном
pr=((L>66)&(C<22)&(xx>2060)&(xx<2330)&(yy>1030)&(yy<1520)&~((h<44)&(C>12.5))).astype(np.uint8);pr=cv2.morphologyEx(pr,cv2.MORPH_OPEN,El(7));b[pr>0]=0
# усы: тонкие тёмные линии по бокам морды
us=(((xx>1238)&(xx<1420))|((xx>1960)&(xx<2140)))&(yy>985)&(yy<1140)&(cv2.GaussianBlur(L,(0,0),14)-L>16)&(cv2.GaussianBlur(L,(0,0),14)>58)&(L<62);us=cv2.morphologyEx(us.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3)));_,lb,s,_=cv2.connectedComponentsWithStats(us,connectivity=8);us=np.isin(lb,[i for i in range(1,len(s)) if s[i,2]>40 and s[i,4]>110 and s[i,2]>s[i,3]*.6]).astype(np.uint8);us=cv2.dilate(us,np.ones((3,3)))
niz=((yy>1655)&(xx>1372)&(xx<2008)&(L>50)&(C<18)&~((h<44)&(C>12.5))).astype(np.uint8);niz=cv2.morphologyEx(niz,cv2.MORPH_OPEN,El(5));b[niz>0]=0;b=cv2.morphologyEx(b,cv2.MORPH_OPEN,El(9))|cv2.morphologyEx(b,cv2.MORPH_OPEN,El(3))*(yy<1650)
al=np.maximum(cv2.GaussianBlur(b.astype(np.float32),(0,0),1.0),cv2.GaussianBlur(us.astype(np.float32),(0,0),.9)*.95);al=np.clip((al-.25)/.55,0,1)
o=np.dstack([a,(al*255).round().astype(np.uint8)]);x0,y0,x1,y1=950,480,2410,1710;kot=o[y0:y1,x0:x1].copy()
# --- фон за котом: стенка заново — цвет по чистым местам слева и справа, зерно и доски с чистого куска; полка, штанга и дно — зеркальной укладкой чистого отрезка
dy=cv2.dilate(((b|us)>0).astype(np.uint8),El(17));f32=a.astype(np.float32);fon=f32.copy()
def gor(y0,y1,xa,xb):   # строки y0..y1 продолжить чистым отрезком xa..xb
    t=f32[y0:y1,xa:xb];r=np.concatenate([t,t[:,::-1]],1);r=np.tile(r,(1,W//r.shape[1]+2,1))[:,(-xa)%r.shape[1]:][:,:W];g=dy[y0:y1]>0;v=fon[y0:y1];v[g]=r[g]
def stolb(cl):          # цвет стенки по строкам: медиана по чистым кускам, между ними плавно
    yy2=[];cc=[]
    for y0,y1,xa,xb in cl:
        for y in range(y0,y1,12):yy2.append(y+6);cc.append(np.median(f32[y:y+12,xa:xb].reshape(-1,3),0))
    o=np.stack([np.interp(np.arange(H),yy2,np.array(cc)[:,i]) for i in range(3)],1);return cv2.GaussianBlur(o[:,None,:],(1,0),sigmaX=.1,sigmaY=14)[:,0]
pl=stolb([(640,980,1244,1286),(1400,1530,1010,1080)]);pr2=stolb([(650,900,2070,2140),(1360,1590,2345,2395)]);t=np.clip((xx-1240)/(2100-1240),0,1)[...,None];sten=pl[:,None,:]*(1-t)+pr2[:,None,:]*t
z0=f32[650:880,2062:2146];z0=z0-cv2.GaussianBlur(z0,(0,0),16,borderType=cv2.BORDER_REFLECT);zr=plitka(z0,H,W);pol=np.zeros((H,W),np.float32)
for X in (1236,1464,1692,1920,2150):   # щели между досками, как на рисунке: через ~228
    xq=X+2.2*np.sin(np.arange(H)/90.+X);pol=np.maximum(pol,np.exp(-((xx-xq[:,None])/3.2)**2)*(.75+.25*np.sin(yy/7.+X)))
sten=sten+zr;sten=sten*(1-.17*pol[...,None])
rg=(dy>0)&(yy>=636)&(yy<1596);fon[rg]=sten[rg];gor(458,640,2066,2380);gor(1590,1712,690,950)
# свитер под хвостом: цвет и вязка с его же чистого места
sv=np.zeros((H,W),np.uint8);cv2.fillPoly(sv,[np.int32([(2256,760),(2330,740),(2420,740),(2420,1300),(2320,1296),(2312,1130),(2296,1130),(2226,1130),(2232,940)])],1);g=(dy>0)&(sv>0);t=f32[860:1180,2380:2540];svt=plitka(t,H,W);fon[g]=svt[g]
P=np.random.default_rng(7);kon=np.zeros((H,W),np.uint8);Q=[(2256,760),(2242,850),(2232,940),(2226,1040),(2224,1130),(2262,1142),(2300,1134),(2312,1180),(2314,1240),(2320,1296)]
for (u0,v0),(u1,v1) in zip(Q[:-1],Q[1:]):cv2.line(kon,(u0,v0),(u1,v1),255,7,cv2.LINE_AA)
kn=(cv2.GaussianBlur(kon,(0,0),1)/255.*.9*(dy>0))[...,None];fon=fon*(1-kn)+np.float32([52,56,62])*kn
fon=fon.clip(0,255).round().astype(np.uint8)
# --- распахнутые дверцы и ручка
def vyr(P,n,bx):
    m=np.zeros((H*2,W*2),np.uint8);cv2.fillPoly(m,[np.int32(np.float32(P)*2)],255);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA);i=np.dstack([a,m])[bx[1]:bx[3],bx[0]:bx[2]];cv2.imwrite(O+n+'.png',i);return i
vyr([(70,72),(106,70),(576,164),(576,1704),(104,1800),(70,1796)],'dver2_l',(0,0,640,1882));vyr([(3275,72),(3238,70),(2768,164),(2768,1704),(3240,1800),(3275,1796)],'dver2_r',(2700,0,3344,1882))
yr,xr=np.mgrid[0:80,0:80];rm=np.clip(34.5-np.hypot(xr-40,yr-40),0,1)*255;cv2.imwrite(O+'ruchka.png',np.dstack([a[926-40:926+40,162-40:162+40],rm.astype(np.uint8)]))
# --- закрытая дверца 1100×1545: то же дерево зеркальной укладкой, кромка тушью
t=plitka(a[240:860,215:535],1545,1100).astype(np.float32);nz=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(1545,1100)).astype(np.float32),(0,0),60);t+=nz[...,None]*60*np.float32([1.2,1,.8]);P=np.random.default_rng(4);m=np.zeros((1545,1100),np.uint8)
def kr(p,q,n=70):
    v=np.linspace(0,1,n)[:,None];z=np.float32(p)*(1-v)+np.float32(q)*v+cv2.GaussianBlur(P.normal(0,1,(n,2)).astype(np.float32),(1,9),2)*2.2
    for i in range(n-1):cv2.line(m,tuple(int(c*8) for c in z[i]),tuple(int(c*8) for c in z[i+1]),255,int(8+P.integers(0,3)),cv2.LINE_AA,3)
for p,q in (((6,6),(1094,6)),((1094,6),(1094,1539)),((1094,1539),(6,1539)),((6,1539),(6,6))):kr(p,q)
v=m[...,None]/255.*.9;t=t*(1-v)+np.float32([38,33,38])*v;cv2.imwrite(O+'dver2.png',t.clip(0,255).round().astype(np.uint8))
# --- шкаф без дверец на чистой стене
m=np.zeros((H,W),np.uint8)
for P2 in ([(536,82),(550,74),(2790,74),(2806,84),(2806,150),(2792,166),(550,166),(534,150)],[(566,150),(2778,150),(2778,1712),(566,1712)],[(536,1704),(2804,1704),(2804,1736),(2794,1748),(548,1748),(536,1736)],[(600,1740),(770,1740),(770,1818),(598,1818)],[(2566,1740),(2738,1740),(2738,1818),(2566,1818)]):cv2.fillPoly(m,[np.int32(P2)],255)
m=cv2.GaussianBlur(m,(0,0),1.0)[...,None]/255.;s=st.astype(np.float32);y=yy.astype(np.float32)[...,None];sh=np.exp(-(((yy-1812)/26.)**2))*np.clip((1-np.abs((xx-1672)/1220.)**6),0,1)*.22;s=s*(1-sh[...,None]*np.float32([.8,.95,1]))
cv2.imwrite(O+'shk2_fon.png',(s*(1-m)+fon*m).clip(0,255).round().astype(np.uint8))
o2,pp=K.mekh(kot,None,cel=31);kot=kot if pp[1]<34 else o2;print('шерсть в шкафу',pp);cv2.imwrite(O+'kot_shkaf.png',kot)
g=lambda i:(lambda q:(i[...,:3]*q+np.array([205,222,205])*(1-q)).astype(np.uint8))(i[...,3:]/255.) if i.shape[2]==4 else i
F=cv2.imread(O+'shk2_fon.png');S='/tmp/claude-0/s/462109446119/scratchpad/';F2=F.astype(np.float32).copy();q=kot[...,3:]/255.;F2[y0:y1,x0:x1]=F2[y0:y1,x0:x1]*(1-q)+kot[...,:3]*q
cv2.imwrite(S+'q.png',np.hstack([cv2.resize(i,(960,540),interpolation=cv2.INTER_AREA) for i in (F,F2.astype(np.uint8))]));v=g(kot);cv2.imwrite(S+'q2.png',np.hstack([v[760:1230,0:960],v[760:1230,960:1460]]))
