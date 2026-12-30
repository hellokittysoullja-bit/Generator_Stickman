# Комната вокруг кота: стена с картинки владельца без его кота (tyl_b), комната без кружки (komn_bk), облака и кусты за окном, полка и фото для умножения, «глазами телефона» без старой лампы, серый ноутбук сверху, хвост для щели шкафа
import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2');import kraski as K
D,O,ss=K.D,K.O,K.ss;El=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def plitka(t,h,w,sy=0,sx=0):r=np.concatenate([t,t[::-1]],0);r=np.concatenate([r,r[:,::-1]],1);r=np.roll(r,(sy,sx),(0,1));return np.tile(r,(h//r.shape[0]+1,w//r.shape[1]+1,1))[:h,:w]
def gorc(t,w,xa):r=np.concatenate([t,t[:,::-1]],1);return np.tile(r,(1,w//r.shape[1]+2,1))[:,(-xa)%r.shape[1]:][:,:w]
def sm(m,s=1.6):return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)[...,None]
vid=[]
# 1. другая сторона комнаты — картинка владельца, его кот и мышь убраны
t=cv2.imread(D+'v2/x2/tyl.png').astype(np.float32);H,W=t.shape[:2];st=plitka(t[40:720,1860:2260],H,W);pv=t[1440:1562,2486:2676];pv=np.concatenate([pv,pv[::-1][:40]*0+pv[60:100],plitka(pv[34:118],280,190)],0)[:442];pol=gorc(pv,W,2486);yy,xx=np.mgrid[0:H,0:W]
pl=np.zeros((H,W),np.uint8);cv2.fillPoly(pl,[np.int32([(300,597),(420,600),(540,622),(620,655),(690,715),(735,800),(765,900),(800,1060),(832,1220),(846,1330),(850,1420),(560,1470),(300,1470)])],1)
r=t.copy();zn=(xx>440)&(xx<2462)&(yy>1448)|(xx>2300)&(yy>1566)&(xx<3344);r[1440:][zn[1440:]]=pol[zn[1440:]]
w=np.zeros((H,W),np.uint8);cv2.fillPoly(w,[np.int32([(800,400),(905,390),(930,560),(1500,640),(2300,640),(2330,1340),(2462,1340),(2462,1452),(430,1452),(430,1000),(560,900),(730,900),(720,640),(760,560)])],1);w[(pl>0)]=0;cv2.rectangle(w,(965,95),(1830,640),1,-1);m=sm(w,2);r=r*(1-m)+st*m
lt=K.lab(t.astype(np.uint8));odn=((lt[...,0]<63)&(np.hypot(lt[...,1],lt[...,2])<14)&(xx>446)&(xx<900)&(yy>905)&(yy<1700)).astype(np.uint8);odn=cv2.morphologyEx(odn,cv2.MORPH_OPEN,El(7));_,lb,s,_=cv2.connectedComponentsWithStats(odn);odn=cv2.dilate((lb==1+s[1:,4].argmax()).astype(np.uint8),El(33));odn[((xx>560)&(yy>880)&(yy<1130))|((xx>700)&(yy>880))]=1;ogn=((lt[...,1]>12)&(lt[...,2]>18)&(xx>690)&(xx<960)&(yy>640)&(yy<960)).astype(np.uint8);odn[cv2.dilate(ogn,El(11))>0]=1;cv=np.median(t[1010:1300,380:450].reshape(-1,3),0);z=t[1072:1184,322:452]-cv2.GaussianBlur(t[1072:1184,322:452],(0,0),12,borderType=cv2.BORDER_REFLECT);z=plitka(z,H,W);m=sm(odn*pl,2);r=r*(1-m)+(cv+z*.8)*m
kr=np.zeros((H,W),np.uint8);P=np.int32([(735,800),(765,900),(800,1060),(832,1220),(846,1330),(850,1420)]);cv2.polylines(kr,[P],False,255,8,cv2.LINE_AA);cv2.line(kr,(430,1478),(850,1424),255,8,cv2.LINE_AA);kr[:880]=0;m=cv2.GaussianBlur(kr,(0,0),1)[...,None]/255.*.85;r=r*(1-m)+np.float32([46,40,44])*m
# тень от кота на бумажке и мышь — под стол, ниже 1568 не видно
cv2.imwrite(O+'tyl_b.png',r.clip(0,255).round().astype(np.uint8));vid.append(r)
# 2. комната без кружки
k=cv2.imread(O+'komn.png').astype(np.float32);g=k.copy();x0,x1=2108,2376
src=gorc(k[:,2420:2680],W,2420);pr=np.zeros((H,W),np.uint8);pr[926:1128,x0:x1]=1;pr[896:926,x0:2212]=1
s2=src.copy();s2[872:1012,2084:2214]=plitka(k[640:700,2110:2200],140,130);s2[896:918,2204:2226]=k[872:894,2204:2226];pr[896:926,x0:2300]=1;m=sm(pr,1.2);g=g*(1-m)+s2*m
g=g.clip(0,255).round().astype(np.uint8);cv2.imwrite(O+'komn_bk.png',g);vid.append(g)
# 3. облака целиком (достроены зеркалом) и кусты
S=k[122:466,2322:3098].astype(np.uint8);l=K.lab(S);C=np.hypot(l[...,1],l[...,2]);ob=((l[...,0]>92.5)&(C<9)).astype(np.uint8);ob=cv2.morphologyEx(cv2.morphologyEx(ob,cv2.MORPH_OPEN,El(9)),cv2.MORPH_CLOSE,El(9));_,lb,s,_=cv2.connectedComponentsWithStats(ob);id_=sorted(range(1,len(s)),key=lambda i:-s[i,4])[:2]
for n,i in enumerate(sorted(id_,key=lambda i:s[i,0])):
    x,y,ww,hh,_=s[i];x+=12*(n==0);ww-=12;a=(lb==i)[y:y+hh,x:x+ww].astype(np.float32);c=S[y:y+hh,x:x+ww];c=np.where(a[...,None]>0,c,252)
    a,c=(np.concatenate([a[:,::-1],a],1),np.concatenate([c[:,::-1],c],1)) if n==0 else (np.concatenate([a,a[:,::-1]],1),np.concatenate([c,c[:,::-1]],1))
    a=np.pad(a,6);c=np.pad(c,((6,6),(6,6),(0,0)),constant_values=252);a=np.clip((cv2.GaussianBlur(a,(0,0),1.6)-.2)/.6,0,1);cv2.imwrite(O+f'obl{n+1}.png',np.dstack([c,(a*255).astype(np.uint8)]).astype(np.uint8));print('облако',n+1,a.shape)
S=k[518:834,2322:3098].astype(np.uint8);l=K.lab(S);zel=(((l[...,1]<-9)&(l[...,2]>4))|(l[...,0]<62)).astype(np.uint8);zel[:26]=0;zel=cv2.morphologyEx(zel,cv2.MORPH_CLOSE,El(9));top=np.array([np.where(zel[:,i])[0].min() if zel[:,i].any() else 300 for i in range(zel.shape[1])]);top[:14]=top[14];top[-14:]=top[-15];top=cv2.medianBlur(top.astype(np.float32)[None],5)[0];a=np.clip(np.arange(S.shape[0])[:,None]-top[None]+1,0,1);cv2.imwrite(O+'kusty.png',np.dstack([S,(cv2.GaussianBlur(a.astype(np.float32),(0,0),.8)*255).astype(np.uint8)]))
nb=k[122:466,2322:3098];print('небо верх/низ BGR',np.median(nb[8:40].reshape(-1,3),0),np.median(k[530:560,2400:2900].reshape(-1,3),0))
# 4. предметы на белой стене — для умножения (стена = чистый белый)
def um(n,b):
    x0,y0,x1,y1=b;c=k[y0:y1,x0:x1];bl=np.percentile(c.reshape(-1,3),80 if n=='foto' else 85,0);c=np.clip(c/np.minimum(bl,250)*255,0,255);l=K.lab(c.astype(np.uint8));w=ss(l[...,0],95.5,98.5)*(1-ss(np.hypot(l[...,1],l[...,2]),2.5,5));c=c*(1-w[...,None])+255*w[...,None];cv2.imwrite(O+n+'.png',c.round().astype(np.uint8));return c
vid.append(um('polka',(40,24,790,800)));vid.append(um('foto',(800,60,1360,486)))
# 5. глазами телефона: лампы нет
import subprocess;subprocess.run([sys.executable,D+'v2/figury.py','glazami_telefona'],check=False,stdout=subprocess.DEVNULL);q=cv2.imread(D+'v2/sloi/glazami_telefona.png');l=K.lab(q);n=((l[...,0]<94)|(np.hypot(l[...,1],l[...,2])>5)).astype(np.uint8);n[:,:2560]=0;_,lb,s,_=cv2.connectedComponentsWithStats(n);i=1+s[1:,4].argmax();m=cv2.dilate((lb==i).astype(np.uint8),El(21));hh,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);m=np.zeros_like(m);cv2.drawContours(m,hh,-1,1,-1);bel=plitka(q[120:560,120:900].astype(np.float32),H,W);m=sm(m,3);q=q*(1-m)+bel*m;q=q.clip(0,255).round().astype(np.uint8);pk=cv2.imread(O+'polka.png').astype(np.float32);M=cv2.getRotationMatrix2D((0,0),7,1.22);M[:,2]+=(2560,150);pk=cv2.warpAffine(pk,M,(W,H),borderValue=(255,255,255),flags=cv2.INTER_AREA);q=(q*pk/255.).clip(0,255).round().astype(np.uint8);cv2.imwrite(O+'glazami_telefona.png',q);vid.append(q)
# 6. стол сверху: ноутбук и телефонная рамка серые, тени нейтральные
for nm in ('stol_sverhu','stol_sv_ch'):
    i=cv2.imread(O+nm+'.png');l=K.lab(i);L,A,B=[l[...,j] for j in range(3)];C=np.hypot(A,B);h=np.degrees(np.arctan2(B,A));ww=np.zeros(i.shape[:2],np.uint8);cv2.rectangle(ww,(540,0),(1762,836),1,-1);sr=ww*(B<6)*(C<16);sr=cv2.GaussianBlur(sr.astype(np.float32),(0,0),1.2);l[...,1]=A*(1-sr)+.4*sr;l[...,2]=B*(1-sr)+.9*sr;l[...,0]=L*(1-sr)+(L*.9)*sr
    A,B=l[...,1].copy(),l[...,2].copy();C=np.hypot(A,B);h=np.degrees(np.arctan2(B,A));te=((h>20)&(h<64)&(C>9)&(C<34)&(L>62)&(L<88)).astype(np.uint8);cv2.circle(te,(2970,360),296,0,-1)
    kc=np.zeros_like(te);cv2.circle(kc,(310,574),190,1,-1);te[kc>0]=0;te=cv2.GaussianBlur(cv2.morphologyEx(te,cv2.MORPH_OPEN,El(5)).astype(np.float32),(0,0),2);C2=np.minimum(C,17);l[...,1]=A*(1-te)+C2*np.cos(np.radians(72))*te;l[...,2]=B*(1-te)+C2*np.sin(np.radians(72))*te;o=K.bgr(l);cv2.imwrite(O+nm+'.png',o)
vid.append(o)
# 7. хвост отдельно — торчит из щели шкафа
c=cv2.imread(O+'kot_shkaf.png',-1);h_,w_=c.shape[:2];m=np.zeros((h_,w_),np.uint8);cv2.fillPoly(m,[np.int32([(1130,560),(1140,430),(1230,405),(1360,415),(1459,520),(1459,640),(1380,700),(1330,1040),(1262,1060),(1230,1010),(1172,900),(1130,700)])],1);l=K.lab(c[...,:3]);roz=((np.hypot(l[...,1],l[...,2])>10)&(np.degrees(np.arctan2(l[...,2],l[...,1]))<50)).astype(np.uint8);m[cv2.dilate(cv2.morphologyEx(roz,cv2.MORPH_OPEN,El(5)),El(7))>0]=0;_,lb,s,_=cv2.connectedComponentsWithStats(((m>0)&(c[...,3]>90)).astype(np.uint8));m=(lb==1+s[1:,4].argmax()).astype(np.uint8);a=c[...,3]*cv2.dilate(m,El(3));a[500:548,:1152]=0;a[575:606,:1140]=0;o=np.dstack([c[...,:3],a])[395:1070,1110:1460];cv2.imwrite(O+'hvost_shk.png',o);print('хвост',o.shape)
R=[]
for v in vid[:5]+[vid[-1]]:
    v=np.asarray(v).clip(0,255).astype(np.uint8);s_=min(638/v.shape[1],360/v.shape[0]);v=cv2.resize(v,None,fx=s_,fy=s_,interpolation=cv2.INTER_AREA);u=np.full((362,640,3),200,np.uint8);u[:v.shape[0],:v.shape[1]]=v;R.append(u)
q=o[...,3:]/255.;hv=(o[...,:3]*q+np.array([205,222,205])*(1-q)).astype(np.uint8);hv=cv2.resize(hv,None,fx=.53,fy=.53);u=np.full((362,640,3),(205,222,205),np.uint8);u[:hv.shape[0],:hv.shape[1]]=hv[:362];X=200
for n in ('obl1','obl2','kusty'):
    b=cv2.imread(O+n+'.png',-1);q=b[...,3:]/255.;b=(b[...,:3]*q+np.array([220,160,120])*(1-q)).astype(np.uint8);b=cv2.resize(b,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA);y=[4,120,226][('obl1','obl2','kusty').index(n)];b=b[:362-y,:640-X];u[y:y+b.shape[0],X:X+b.shape[1]]=b
R.append(u);R+=[np.full_like(R[0],255)]*2;cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.vstack([np.hstack(R[i:i+3]) for i in (0,3,6)]))
