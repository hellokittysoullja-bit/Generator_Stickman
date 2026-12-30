# Особые слои пробы: стол без табуретки, кот и свёрток из вида «изнутри шкафа», дверцы, секундомер, крупный взгляд енота (x4)
import sys;sys.path.insert(0,'.')
import narezka as n,numpy as np,cv2,json
from PIL import Image
C=n.C;im=lambda k:np.asarray(Image.open(n.X+k+'.png').convert('RGB'));sv=lambda a,k:(Image.fromarray(a).save(C+k+'.png'),print(k,a.shape))
rng=np.random.default_rng(3)
def poly(sh,P):m=np.zeros(sh,np.uint8);cv2.fillPoly(m,[np.array(P,np.int32)],255,cv2.LINE_AA);return m
def krug(P,k=8):   # сглаженный контур по опорным точкам (Катмулл — Ром)
    P=np.array(P,float);N=len(P);o=[]
    for i in range(N):
        a,b,c,d=P[i-1],P[i],P[(i+1)%N],P[(i+2)%N]
        for u in np.linspace(0,1,k,endpoint=False):o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
def tush(a,P,w=13,zam=True,col=(38,28,30)):   # линия тушью с живым краем поверх RGB(A)
    h,wd=a.shape[:2];m=np.zeros((h,wd),np.uint8);cv2.polylines(m,[np.round(np.array(P)*16).astype(np.int32)],zam,255,w,cv2.LINE_AA,4)
    s=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.6);g=cv2.GaussianBlur(rng.normal(0,1,(h,wd)).astype(np.float32),(0,0),2.2);g/=g.std();A=np.clip((s-.5+g*.07)*5+.5,0,1)[...,None]
    a[...,:3]=(a[...,:3]*(1-A)+np.array(col)*A).astype(np.uint8)
    if a.shape[2]==4:a[...,3]=np.maximum(a[...,3],(A[...,0]*255).astype(np.uint8))
    return a
def stol():
    a=im('stol').copy();a[1252:1880,1090:2010]=254;Image.fromarray(a).save(C+'stol.png');print('stol',a.shape)
def shkaf():
    a=im('shkaf_iznutri');h,w=a.shape[:2]
    # свёрток: контур руками; угол под лапами дорисован тем же полотенцем
    P=krug([(1045,1680),(1062,1590),(1130,1515),(1230,1462),(1330,1414),(1480,1402),(1650,1400),(1830,1402),(1985,1410),(2100,1455),(2200,1520),(2262,1600),(2276,1690),(2262,1765),(2200,1808),(1960,1820),(1660,1822),(1330,1820),(1130,1808),(1062,1760)])
    m=poly((h,w),P);b=a.copy();hs=cv2.cvtColor(a,cv2.COLOR_RGB2HSV).astype(int)
    lapy=np.zeros((h,w),np.uint8);cv2.fillPoly(lapy,[np.array([(1000,1270),(1335,1270),(1335,1400),(1300,1500),(1235,1492),(1130,1545),(1050,1640),(1000,1640)],np.int32)],1);cv2.fillPoly(lapy,[np.array([(1995,1270),(2340,1270),(2340,1640),(2268,1640),(2190,1545),(2100,1490),(2020,1500),(1995,1410)],np.int32)],1)
    src=a[1500:1640,1420:1600];t=np.tile(np.vstack([src,src[::-1]]),(8,20,1))[:h,:w];z=(lapy>0)&(m>0);b[z]=t[z]
    o=np.dstack([b,m]);o=tush(o,P,10,True,(58,34,32));sv(o[1330:1850,1000:2320],'shk_svertok');inf['shk_svertok']=[1000,1330,1320,520]
    ban=im('shkaf_iznutri');bow=((hs[...,0]>8)&(hs[...,0]<28)&(hs[...,1]>45)&(hs[...,1]<130)&(hs[...,2]>205));print('бант',bow[1330:1560,1380:1940].mean())
    # бант выше края полотенца — отдельным слоем
    q=np.zeros((h,w),np.uint8);B0=(1420,1330,1910,1470);r=bow[B0[1]:B0[3],B0[0]:B0[2]].astype(np.uint8);r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));nn,lab,st,_=cv2.connectedComponentsWithStats(r,8)
    for i in range(1,nn):
        if st[i,4]>900:q[B0[1]:B0[3],B0[0]:B0[2]][lab==i]=255
    q=cv2.dilate(q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)));q=cv2.GaussianBlur(q,(0,0),1.2);dark=(a.max(2)<95)
    # от дилатации оставляем только тушь и сам бант
    keep=((dark|(bow))&(q>120)).astype(np.uint8)*255;keep=cv2.GaussianBlur(keep,(0,0),1);sv(np.dstack([a,np.minimum(keep,q)])[1330:1500,1400:1930],'shk_bant');inf['shk_bant']=[1400,1330,530,170]
    # кот: всё не белое внутри проёма, кроме свёртка
    ok=np.zeros((h,w),bool);ok[136:1624,622:2752]=True;ok[121:136,2040:2100]=True;c=a.copy();fr=a[1235:1375,1420:1900];fr=np.tile(np.vstack([fr,fr[::-1]]),(8,8,1))[:h,:w];gr=np.zeros((h,w),bool);gr[1385:1624,1300:2030]=True;c[gr]=fr[gr];c[~ok]=255;c[(m>0)&(lapy==0)&~gr]=255
    A=n.alfa(c,False);A[...,3][(m>0)&(lapy==0)&~gr]=0;nn,lab,st,_=cv2.connectedComponentsWithStats((cv2.dilate((A[...,3]>20).astype(np.uint8),np.ones((7,7),np.uint8))),8);i=1+int(np.argmax(st[1:,4]));A[...,3][lab!=i]=0
    x,y,ww,hh=st[i,:4];sv(A[y:y+hh,x:x+ww],'shk_kot');inf['shk_kot']=[int(x),int(y),int(ww),int(hh)]
    d=a.copy();z=(A[...,3]>0)|((m>0));z=cv2.dilate(z.astype(np.uint8),np.ones((9,9),np.uint8))>0;up=z.copy();up[1630:]=False;up[:134]=False;d[up]=254;d[60:134,1990:2140]=a[60:134,1700:1850]
    niz=z.copy();niz[:1630]=False;t=d[1700:1860,300:800];t=np.tile(np.hstack([t,t[:,::-1]]),(12,6,1))[:h,:w];d[niz]=t[niz];xs=np.arange(1000,2330);d=tush(d,[(980,1634),(1500,1632),(2330,1634)],12,False,(60,38,32));sv(d,'shk_ram')
def dveri():
    a=im('shkaf_enot');h,w=a.shape[:2]
    p=a[340:1480,300:540].astype(np.float32);p=p/cv2.GaussianBlur(p,(0,0),60)*p.reshape(-1,3).mean(0)   # чистая доска: только фактура
    W,H=1076,1540;t=np.hstack([p,p[:,::-1]]);t=np.vstack([t,t[::-1]]);t=np.tile(t,(1,3,1))[:H,:W];t=np.clip(t,0,255).astype(np.uint8);o=np.dstack([t,np.full((H,W),255,np.uint8)])
    v=[(190,190),(W-190,190),(W-190,H-190),(190,H-190)];k=poly((H,W),v)>0;o[...,:3][k]=(o[...,:3][k]*.955).astype(np.uint8);sh=cv2.GaussianBlur((~k).astype(np.float32),(0,0),14)[...,None];o[...,:3]=np.where(k[...,None],o[...,:3]*(1-.16*sh),o[...,:3]).astype(np.uint8)
    o=tush(o,v,6,True,(140,84,66));o=tush(o,[(7,7),(W-8,7),(W-8,H-8),(7,H-8)],11,True,(62,38,33))
    # ручка — как петли на рисунке: светлое золото
    cx,cy=W-86,H//2;yy,xx=np.mgrid[:H,:W];r=np.hypot(xx-cx,yy-cy);kn=r<34;o[...,:3][kn]=np.array([238,190,104]);o[...,:3][(np.hypot(xx-cx+10,yy-cy+11)<11)]=np.array([255,231,176]);u=np.linspace(0,2*np.pi,60);o=tush(o,np.c_[cx+34*np.cos(u),cy+34*np.sin(u)],7,True,(62,38,33));sv(o,'dver')
    # шкаф без раскрытых дверей
    c=a.copy();z=poly((h,w),[(0,0),(604,0),(604,140),(572,140),(572,60),(0,60)])
    pet=c.copy();q=np.zeros((h,w),bool);q[:,:616]=True;q[:,2726:]=True;karn=np.zeros((h,w),bool);karn[52:152,560:2790]=True;karn[1650:1882,560:2790]=True;q&=~karn;c[q]=254
    c=tush(c,[(606,146),(606,1654)],12,False);c=tush(c,[(2736,146),(2736,1654)],12,False);sv(c,'shk_bez')
    e=c.copy();b=a[1662:1760,640:900];b=np.tile(np.hstack([b,b[:,::-1]]),(1,6,1))[:,:1520];e[1662:1760,930:2450]=b;t=a[1640:1662,640:920];e[1640:1662,930:2450]=np.tile(np.hstack([t,t[:,::-1]]),(1,6,1))[:,:1520];e[1630:1672,540:577]=254;e[1630:1672,2768:2800]=254;sv(e,'shk_zakr')
    l=a[:, :640].copy();L=n.alfa(np.where(np.dstack([karn[:, :640]]*3),255,l).astype(np.uint8),True);L[:,626:,3]=0;sv(L,'dver_l');inf['dver_l']=[0,0,640,h]
    l=a[:, 2700:].copy();L=n.alfa(np.where(np.dstack([karn[:, 2700:]]*3),255,l).astype(np.uint8),True);L[:, :16,3]=0;sv(L,'dver_r');inf['dver_r']=[2700,0,w-2700,h]
def meloch():
    a=im('enot');A=np.asarray(Image.open(C+'enot_vzglyad.png'));cx,cy=536,1190;q=A[1050:1300,420:650].copy();yy,xx=np.mgrid[:250,:230];r=np.hypot(xx-(cx-420),yy-(cy-1050));kn=(np.abs((xx-196)*.77-(yy-52)*.64+0)<40)&(np.hypot(xx-203,yy-43)<34);ver=(np.abs(xx-116)<30)&(yy<52)&(yy>14);q[...,3][~((r<104)|kn|ver)]=0;sv(q,'sekundomer')
    f=np.asarray(Image.open(n.G+'enot.png').convert('RGB'));box=(126//2,219//2,(126+1066)//2,(219+720)//2);x2=im('enot')[219:219+700,126:126+1066]
    L=np.asarray(Image.fromarray(x2).resize((x2.shape[1]*2,x2.shape[0]*2),Image.LANCZOS),np.float32);y=np.clip(n.U._waifu2x(x2,n.U.session(),L),0,255).round().astype(np.uint8);sv(y,'enot_krupno')
def dvoe():
    o=n.alfa(im('dvoe'),False,(),11);o[...,3]=np.where(cv2.connectedComponents((o[...,3]>20).astype(np.uint8))[1]>0,o[...,3],0)
    a=im('dvoe');o2=n.alfa(a,True,((1700,1100),),0);K=o2[:, :1368];ys,xs=np.nonzero(K[...,3]>20);b=[xs.min(),ys.min(),xs.max()+1,ys.max()+1];sv(np.ascontiguousarray(K[b[1]:b[3],b[0]:b[2]]),'dvoe_kot');inf['dvoe_kot']=[int(v) for v in (b[0],b[1],b[2]-b[0],b[3]-b[1])]
    e=n.alfa(a,True,((1700,1100),),11);e[:, :1368,3]=0;ys,xs=np.nonzero(e[...,3]>20);b=[xs.min(),ys.min(),xs.max()+1,ys.max()+1];sv(np.ascontiguousarray(e[b[1]:b[3],b[0]:b[2]]),'dvoe_enot');inf['dvoe_enot']=[int(v) for v in (b[0],b[1],b[2]-b[0],b[3]-b[1])]
def sverhu():
    a=im('sverhu')
    for sh,N in ((0,('lapa_kota','lapa_enota','golova_kota',None)),(11,(None,None,None,'golova_enota'))):
        o=n.alfa(a,True,(),sh);B,lab=n.kuski(o)
        for (x,y,w,h,i),k in zip(B,N):
            if k:q=o[y:y+h,x:x+w].copy();q[...,3][lab[y:y+h,x:x+w]!=i]=0;q=q[:, ::-1] if k=='golova_kota' else q;sv(np.ascontiguousarray(q),k)
if __name__=='__main__':
    inf=json.load(open(C+'inf.json'))
    for f in sys.argv[1:] or ['stol','shkaf','dveri','meloch','sverhu']:globals()[f]()
    json.dump(inf,open(C+'inf.json','w'))
