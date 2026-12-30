# Предметы пробы, которых нет отдельно на рисунках: телефон, полотенце, карандаш, табуретка, огоньки, фактура бумаги
import sys;sys.path.insert(0,'.')
import narezka as n,maski as M,numpy as np,cv2
from PIL import Image
C=n.C;im=M.im;sv=M.sv;tush=M.tush;poly=M.poly;rng=np.random.default_rng(8)
def fakt(h,w,k=(.012,.016,.022)):   # акварель: крупные затёки + зерно бумаги, среднее 1 (бесшовная плитка 640)
    N=640;o=np.zeros((N,N),np.float32)
    for s,a in zip((1.1,5,34),k):
        p=int(s*4)+2;g=cv2.GaussianBlur(np.pad(rng.normal(0,1,(N,N)).astype(np.float32),p,mode='wrap'),(0,0),s)[p:p+N,p:p+N];o+=g/g.std()*a
    return np.tile(1+o,(h//N+1,w//N+1))[:h,:w]
def rr(w,h,m,r,k=14):   # точки скруглённого прямоугольника с живым краем
    P=[]
    for cx,cy,a0 in ((w-m-r,m+r,-90),(w-m-r,h-m-r,0),(m+r,h-m-r,90),(m+r,m+r,180)):
        for a in np.linspace(a0,a0+90,k):P.append((cx+r*np.cos(np.radians(a)),cy+r*np.sin(np.radians(a))))
    P=np.array(P);return P+rng.normal(0,.5,P.shape)
def telefon():
    w,h=440,900;o=np.zeros((h,w,4),np.uint8);T=fakt(h,w)[...,None]
    kn=poly((h,w),[(424,230),(438,230),(438,330),(424,330)]);o[...,:3]=np.clip(np.array([112,116,130])*T,0,255);o[...,3]=kn;o=tush(o,[(424,230),(436,232),(436,328),(424,330)],7,False)
    P=rr(w-10,h,8,74);k=poly((h,w),P);b=np.clip(np.array([150,154,168])*T,0,255);o[...,:3]=np.where(k[...,None]>0,b,o[...,:3]);o[...,3]=np.maximum(o[...,3],k);o=tush(o,P,10)
    Q=rr(w-10,h,26,58);e=poly((h,w),Q);o[...,3]=np.where(e>128,0,o[...,3]);o=tush(o,Q,8);u=rr(118,34,2,14);z=u+np.array([(w-10)/2-59,46]);k=poly((h,w),z);o[...,:3][k>0]=(34,30,36);o[...,3]=np.maximum(o[...,3],k);sv(o,'telefon')
def steg(src,H,W,K=84,kon=1.7):   # новая ткань без повторов: случайные лоскуты настоящей фактуры внахлёст
    B=[p.astype(np.float32)/cv2.GaussianBlur(p.astype(np.float32),(0,0),16) for p in src];o=np.zeros((H+2*K,W+2*K,3),np.float32);v=np.zeros((H+2*K,W+2*K,1),np.float32);w=np.hanning(K+2)[1:-1];w=(w[:,None]*w[None])[...,None].astype(np.float32)
    for y in range(0,H+K,K//2):
        for x in range(0,W+K,K//2):
            b=B[rng.integers(len(B))];a=rng.integers(0,b.shape[0]-K+1);c=rng.integers(0,b.shape[1]-K+1);q=b[a:a+K,c:c+K];q=q[:, ::-1] if rng.random()<.5 else q;q=q[::-1] if rng.random()<.5 else q;o[y:y+K,x:x+K]+=q*w;v[y:y+K,x:x+K]+=w
    return 1+((o/np.maximum(v,1e-3))[K:K+H,K:K+W]-1)*kon
def polotenze():
    a=im('shkaf_iznutri');e=im('shkaf_enot');src=[a[1556:1642,1170:1620],a[1556:1642,1720:2150]];W,H=1290,1010;col=np.array([246,132,118],np.float32)
    t=col*steg(src,H,W)*fakt(H,W,(0,.008,.028))[...,None];y=np.arange(H)[:,None,None];kr=np.array([255,238,214],np.float32)*steg(src,H,W,84,.6)
    for y0,q in ((74,24),(116,11),(H-98,24),(H-127,11)):t=np.where((y>y0)&(y<y0+q),t*.12+kr*.88,t)
    q=np.zeros((H+36,W+36,4),np.uint8);q[18:18+H,18:18+W]=np.dstack([np.clip(t,0,255).astype(np.uint8),np.full((H,W),255,np.uint8)]);P=rr(W+20,H+20,18,34,8);P[:,0]-=8;P[:,1]-=8
    D=[]
    for k in range(len(P)):
        p,r=P[k],P[(k+1)%len(P)];m=max(1,int(np.hypot(*(r-p))//26))
        for u in range(m):D.append(p+(r-p)*u/m+rng.normal(0,1.5,2))
    P=M.krug(D,4);k=poly(q.shape[:2],P);q[...,3]=np.minimum(q[...,3],k);q=tush(q,P,10,True,(66,34,34));w=(W+36)//3
    for i,k in enumerate(('pol_l','pol_s','pol_r')):sv(np.ascontiguousarray(q[:,i*w:(i+1)*w]),k)
def karandash():
    a=im('stol_sverhu');h,w=a.shape[:2];P=[(912,1222),(924,1232),(924,1298),(908,1330),(706,1768),(700,1800),(668,1800),(648,1782),(652,1752),(836,1300),(866,1262)]
    m=cv2.dilate(poly((h,w),P),np.ones((9,9),np.uint8));x0,y0,x1,y1=630,1200,940,1812
    c=a[y0:y1,x0:x1].copy();mk=np.full(c.shape[:2],cv2.GC_BGD,np.uint8);mk[m[y0:y1,x0:x1]>0]=cv2.GC_PR_FGD;inn=cv2.erode(poly((h,w),P),np.ones((23,23),np.uint8));mk[inn[y0:y1,x0:x1]>0]=cv2.GC_FGD
    A=np.zeros((1,65));B=np.zeros((1,65));cv2.grabCut(c[...,::-1].copy(),mk,None,A,B,4,cv2.GC_INIT_WITH_MASK);k=((mk==1)|(mk==3)).astype(np.uint8);nn,lab,st,_=cv2.connectedComponentsWithStats(k);k=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
    k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));k[cv2.dilate(poly((h,w),P),np.ones((5,5),np.uint8))[y0:y1,x0:x1]==0]=0;k=cv2.GaussianBlur(k.astype(np.float32),(0,0),1.1);sv(np.dstack([c,(np.clip((k-.35)*2.4,0,1)*255).astype(np.uint8)]),'karandash')
    b=a.copy();m2=cv2.dilate(m,np.ones((21,21),np.uint8))>0;yy,xx=np.mgrid[:h,:w];st=yy<1722-(xx-600)*.193-34;pg=a[1290:1390,250:420].reshape(-1,3).mean(0);z=m2&st;b[z]=np.clip(pg*fakt(h,w,(.004,.004,.004))[...,None][z],0,255)
    z=m2&~st;Y,X=np.nonzero(z);b[Y,X]=a[Y-31,X+160];Image.fromarray(b).save(C+'stol_sv_ch.png');print('чистый стол')
def taburet():
    a=im('stol');q=np.full_like(a,255);q[1252:1880,1090:2010]=a[1252:1880,1090:2010];o=n.alfa(q,True);sv(np.ascontiguousarray(o[1252:1880,1090:2010]),'taburet')
def ogni():
    a=np.asarray(Image.open(C+'ogon.png')).copy();h,w=a.shape[:2];a[h-30:h-10,:,3]=(a[h-30:h-10,:,3]*np.linspace(1,0,20)[:,None]).astype(np.uint8);a[h-10:,:,3]=0;Image.fromarray(a).save(C+'ogon_n.png')
    s=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2HSV).astype(np.float32);ink=np.clip((95-a[...,:3].max(2).astype(np.float32))/50,0,1)
    z=s.copy();z[...,0]=np.clip(z[...,0]*.62-2,0,179);z[...,1]=np.clip(z[...,1]*1.05,0,255);z[...,2]*=.80;r=cv2.cvtColor(z.astype(np.uint8),cv2.COLOR_HSV2RGB);r=(r*(1-ink[...,None])+a[...,:3]*ink[...,None]).astype(np.uint8);sv(np.dstack([r,a[...,3]]),'ogon_z')
    z=s.copy();z[...,0]=np.clip(z[...,0]*.75+10,0,179);z[...,1]=np.clip(z[...,1]*.92,0,255);z[...,2]=np.clip(z[...,2]*1.06,0,255);r=cv2.cvtColor(z.astype(np.uint8),cv2.COLOR_HSV2RGB);r=(r*(1-ink[...,None])+a[...,:3]*ink[...,None]).astype(np.uint8);sv(np.dstack([r,a[...,3]]),'ogon_g')
def bumaga():t=np.clip(fakt(640,640,(.013,.012,.02))*249,0,255).astype(np.uint8);sv(np.dstack([t]*3),'bumaga')
if __name__=='__main__':
    for f in sys.argv[1:] or ['telefon','polotenze','karandash','taburet','ogni','bumaga']:globals()[f]()
