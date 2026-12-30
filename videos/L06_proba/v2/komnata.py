# Комната второй версии → слои: komn (без табуретки, экран белый), skam (табуретка), steklo_noch (те же стёкла ночью). python3 v2/komnata.py
import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2');import kraski as K
D=K.D;O=K.O;a=cv2.imread(D+'v2/x2/komnata.png');H,W=a.shape[:2];ss=K.ss
def lab(i):return cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
l=lab(a);L,A,B=l[...,0].copy(),l[...,1].copy(),l[...,2].copy();C=np.hypot(A,B);yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# пол светлее и без розового; стены белее (бумага остаётся)
pol=ss(yy,1702,1712)*(1-ss(C,12,18))*ss(L,60,74);L+=(98-L)*.42*pol;A*=1-.55*pol;B*=1-.35*pol
st=(1-ss(yy,1690,1702))*(1-ss(C,5,9))*ss(L,90,95);L+=(99.4-L)*.45*st;A*=1-.5*st;B*=1-.5*st
# подушка — пыльно-розовая, как на стуле владельца
q=((xx>990)&(xx<1750)&(yy>1440)&(yy<1585))*ss(C,8,13)*ss(L,40,55)*(1-ss(np.abs(np.degrees(np.arctan2(B,A))-30),24,36));L*=1-.13*q;A*=1-.02*q;B*=1-.12*q
a=(np.clip(cv2.cvtColor(np.dstack([L,A,B]).astype(np.float32),cv2.COLOR_LAB2BGR),0,1)*255).round().astype(np.uint8)
# --- табуретка: сиденье построчно по внешнему краю туши, ножки — по точкам
SS=4
def mnog(P,h,w,x0,y0):
    m=np.zeros((h*SS,w*SS),np.uint8);cv2.fillPoly(m,[np.round((np.float32(P)-[x0,y0])*SS).astype(np.int32)],255);return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
x0,y0,x1,y1=980,1430,1760,1860;h,w=y1-y0,x1-x0;s=a[y0:y1,x0:x1];d=lab(s);t=(d[...,0]<62)|(np.hypot(d[...,1],d[...,2])>9);t=cv2.morphologyEx(t.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
lv,pr=[],[]
for y in range(1451,1632):
    r=np.where(t[y-y0])[0]
    if len(r):lv.append((x0+r.min(),y));pr.append((x0+r.max()+1,y))
sg=lambda P:[(float(x),y) for x,y in zip(cv2.medianBlur(np.float32([p[0] for p in P])[:,None],5)[:,0],[p[1] for p in P])]
lv,pr=sg(lv),sg(pr);m=mnog(lv+pr[::-1],h,w,x0,y0)
for P in ([(1070,1626),(1190,1626),(1187,1715),(1181,1808),(1159,1809),(1158,1842),(1062,1842),(1067,1700)],[(1558,1626),(1678,1626),(1683,1730),(1691,1842),(1590,1842),(1589,1809),(1566,1808),(1561,1700)]):m=np.maximum(m,mnog(P,h,w,x0,y0))
cv2.imwrite(O+'skam.png',np.dstack([s,(m*255).round().astype(np.uint8)]));print('табуретка',s.shape,'верх подушки y',min(p[1] for p in lv)+0)
# --- комната без неё: чистый кусок стены и пола справа, шов растушёван
k=a.copy();X0,X1,Y0=905,1850,1425;dx=905;src=a[Y0:,X0+dx:X1+dx].astype(np.float32);f=np.minimum(ss(np.arange(X1-X0),0,45),1-ss(np.arange(X1-X0),X1-X0-45,X1-X0))[None,:,None]*ss(np.arange(H-Y0),0,18)[:,None,None]
k[Y0:,X0:X1]=(k[Y0:,X0:X1]*(1-f)+src*f).round().astype(np.uint8)
k[526:999,1313:2013]=255;cv2.imwrite(O+'komn.png',k)
# --- стёкла ночью: тот же рисунок, краски ночные (замер по ночному окну владельца)
n=cv2.imread('/home/user/Generator_Stickman/library/cat/originals/2026-12-04_owner_kot_za_stolom_telefon_3929cffd.png');z=lab(n[240:340,960:1180]);nL,nA,nB=[float(np.median(z[...,i])) for i in range(3)];print('ночь владельца L,a,b',nL,nA,nB)
x0,y0,x1,y1=2322,122,3099,835;g=lab(a[y0:y1,x0:x1]);gL,gC,gH=g[...,0],np.hypot(g[...,1],g[...,2]),np.degrees(np.arctan2(g[...,2],g[...,1]))%360
fakt=gL-cv2.GaussianBlur(gL,(0,0),14);zel=ss(gH,95,110)*(1-ss(gH,165,185))*ss(gC,10,18);obl=(1-ss(gC,4,10))*ss(gL,90,95)*(1-zel);Ln=nL+fakt*.42;An=np.full_like(Ln,nA);Bn=np.full_like(Ln,nB-3)
Ln=Ln+obl*7+0*An;kust=(gL-62)*.16+9.5;Ln=Ln*(1-zel)+(kust+fakt*.25)*zel;An=An*(1-zel)-3.5*zel;Bn=Bn*(1-zel)+1.0*zel
gr=ss(np.arange(y1-y0)/float(y1-y0),.1,1)[:,None]*5*(1-zel);Ln+=gr
noch=(np.clip(cv2.cvtColor(np.dstack([np.clip(Ln,2,60),An,Bn]).astype(np.float32),cv2.COLOR_LAB2BGR),0,1)*255).round().astype(np.uint8);al=np.zeros(noch.shape[:2],np.uint8);al[0:466-y0]=255;al[519-y0:]=255
cv2.imwrite(O+'steklo_noch.png',np.dstack([noch,al]))
b=k.copy();s2=cv2.imread(O+'skam.png',-1);t=a.copy();q=al[...,None]/255.;t2=t[y0:y1,x0:x1];t[y0:y1,x0:x1]=(t2*(1-q)+noch*q).astype(np.uint8)
cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.vstack([cv2.resize(b,(1672,941),interpolation=cv2.INTER_AREA),cv2.resize(t,(1672,941),interpolation=cv2.INTER_AREA)]))
