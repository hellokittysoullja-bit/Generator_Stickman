# Доделки по рисунку: плед без заплатки (tyl_b2), дверца шкафа с филёнкой из живой фактуры (dver3), длинный хвост для щели (hvost_dl). python3 v2/dop2.py
import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2');import kraski as K
D,O=K.D,K.O;R=np.random.default_rng(7);S='/tmp/claude-0/s/462109446119/scratchpad/';G=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s,borderType=cv2.BORDER_REFLECT)
def loskut(vys,h,w,n=110,ok=None):
    # фактура из случайных кусочков с мягкими краями: без зеркальных узоров
    o=np.zeros((h,w,3),np.float32);q=np.zeros((h,w,1),np.float32);t=np.hanning(n+2)[1:-1];f=(t[:,None]*t[None])[...,None].astype(np.float32)**.6;H,W=vys.shape[:2];s=n//2
    for y in range(-s,h,s):
        for x in range(-s,w,s):
            for _ in range(60):
                a,b=R.integers(0,H-n),R.integers(0,W-n)
                if ok is None or ok[a:a+n,b:b+n].mean()>.97:break
            y0,x0,y1,x1=max(y,0),max(x,0),min(y+n,h),min(x+n,w);p=vys[a:a+n,b:b+n][y0-y:y1-y,x0-x:x1-x];g=f[y0-y:y1-y,x0-x:x1-x];o[y0:y1,x0:x1]+=p*g;q[y0:y1,x0:x1]+=g**2
    return o/np.sqrt(q+1e-6)
def tush(h,w,lin,zer,tol=7,al=.88):
    # линия тушью, как на рисунке: край живой, внутри просветы бумаги
    m=np.zeros((h,w),np.float32)
    for P,t in lin:
        P=np.float32(P);k=[]
        for a,b in zip(P[:-1],P[1:]):
            n=max(2,int(np.hypot(*(b-a))/26));k+= [a+(b-a)*i/n for i in range(n)]
        k.append(P[-1]);k=np.float32(k);k[1:-1]+=R.normal(0,1.1,k[1:-1].shape);u=np.zeros((h,w),np.uint8);cv2.polylines(u,[(k*16).astype(np.int32)],False,255,int(t),cv2.LINE_AA,4);m=np.maximum(m,u/255.)
    m=G(m,.8);return np.clip(m*(1.02+zer*.055),0,1)[...,None]*al
TU=np.float32([42,37,41])
# ---- 1. плед: картинка владельца, скрытая хвостом часть восстановлена
t=cv2.imread(D+'v2/x2/tyl.png').astype(np.float32);r=cv2.imread(O+'tyl_b.png').astype(np.float32);H,W=t.shape[:2];X0,X1,Y0,Y1=300,960,640,1600;a=t[Y0:Y1,X0:X1];h,w=a.shape[:2];yy,xx=np.mgrid[Y0:Y1,X0:X1]
KR=np.float32([(690,715),(735,800),(765,900),(800,1060),(826,1220),(842,1330),(846,1392),(828,1424),(780,1440),(680,1456),(590,1468),(500,1476),(430,1477)])
s=np.linspace(0,len(KR)-1,240);kr=np.stack([np.interp(s,range(len(KR)),KR[:,i]) for i in (0,1)],1);kr=np.stack([np.convolve(np.pad(kr[:,i],12,'edge'),np.hanning(27)[1:-1]/np.hanning(27).sum(),'same')[12:-12] for i in (0,1)],1)
pl=np.zeros((h,w),np.uint8);cv2.fillPoly(pl,[np.int32(np.vstack([kr,[(300,1477),(300,597),(620,640)]])-[X0,Y0])],1)
l=K.lab(a.astype(np.uint8));C=np.hypot(l[...,1],l[...,2]);H_=np.degrees(np.arctan2(l[...,2],l[...,1]))%360
sin=((H_>255)&(H_<295)&(C>12)).astype(np.uint8);sin=cv2.morphologyEx(sin,cv2.MORPH_OPEN,np.ones((9,9)));vid=(sin>0)&(pl>0)&(xx<452+np.clip(1000-yy,0,400)*.42)
cel=vid&(l[...,0]>66)&(l[...,0]<83);v=G(cel,46)[...,None];osn=G(a*cel[...,None],46)/(v+1e-4);dal=(v[...,0]<.02);osn[dal]=np.median(a[cel],0);osn=G(osn,30)
B=t[1010:1300,60:460];lb=K.lab(B.astype(np.uint8));ok=((lb[...,0]>66)&(lb[...,0]<83)).astype(np.float32);zer=loskut(B-G(B,10),h,w,46,ok);nov=osn+zer*.92
# лапки — с того же пледа
def lapka(x,y,rr,cx_,cy_,ug,ms):
    p=t[y-rr:y+rr,x-rr:x+rr];bs=np.median(p.reshape(-1,3),0);lp=K.lab(p.astype(np.uint8));m=G(cv2.morphologyEx(((G(lp[...,0],2)>np.median(lp[...,0])+6)&(np.hypot(*np.indices(p.shape[:2])-rr)<rr-4)).astype(np.float32),cv2.MORPH_OPEN,np.ones((9,9))),1.1);M=cv2.getRotationMatrix2D((rr,rr),ug,ms);M[:,2]+=[cx_-X0-rr,cy_-Y0-rr];return cv2.warpAffine(m,M,(w,h))[...,None]*.94,cv2.warpAffine(p,M,(w,h),borderMode=cv2.BORDER_REFLECT)
for q in [(415,978,96,655,1112,16,1.0),(118,1060,104,742,1330,-14,.98),(415,978,96,560,1392,-24,.96)]:
    m,p=lapka(*q);sv=np.median(t[985:1035,390:440].reshape(-1,3),0);nov=nov*(1-m)+(sv+zer*.55)*m
kd=cv2.distanceTransform(pl,cv2.DIST_L2,5);tn=np.exp(-kd/16.)*.16+np.exp(-kd/70.)*.07;nov*=(1-tn)[...,None]
# складка продолжается вниз и сходит на нет
sk=np.zeros((h,w),np.float32);P=np.int32([(516,930),(530,1000),(546,1090),(568,1180),(590,1250)])-[X0,Y0];cv2.polylines(sk,[P],False,1,46);sk=G(sk,13)*np.clip((1270-yy)/330,0,1);nov*=(1-.17*sk[...,None])
skr=((l[...,0]<63)&(C<16)|((l[...,1]>9)&(l[...,2]>14))).astype(np.uint8);skr[:,:140]=0;skr=cv2.morphologyEx(skr,cv2.MORPH_OPEN,np.ones((7,7)));skr=cv2.dilate(skr,np.ones((37,37)));skr[(yy>1000)&(xx>470)]=1;skr[(yy>900)&(xx>560)]=1;m=G(skr*pl,5)*pl;m=m[...,None]
o=r[Y0:Y1,X0:X1].copy();z=(yy>1440)&(xx<505);o[z]=a[z]
# пол: песочная доска с тенью под пледом
kom=cv2.imread(O+'komn.png').astype(np.float32);d=kom[1028:1112,2440:3060];d=d-G(d,14);pol=np.median(kom[1030:1110,2440:3060].reshape(-1,3),0)*.965+loskut(d,h,w,80);pm=((yy>1458)&(xx>420)).astype(np.float32);pm=np.minimum(pm,np.clip((xx-432)/62,0,1));kd2=cv2.distanceTransform(1-pl,cv2.DIST_L2,5);ten=np.clip(1.25-kd2/34.,0,1);ten=G(ten,2);pol=pol*(1-ten[...,None]*np.float32([.27,.24,.17]));yl=1547-(xx-430)*.071;pol*=(1-np.float32([.24,.2,.15])*np.clip((yy-yl)/3.,0,1)[...,None]*np.clip((yl+34-yy)/3.,0,1)[...,None]);pm=pm*(1-pl);o=o*(1-pm[...,None])+pol*pm[...,None]
o=o*(1-m)+nov*m;st=t[60:500,1880:2240];st=np.median(st.reshape(-1,3),0)+loskut(st-G(st,12),h,w,90);vne=((pl==0)&(yy<1456)&(xx>690)).astype(np.float32);kk=G(vne,1.2)*np.clip((xx-690)/8.,0,1)*((yy>770));o=o*(1-kk[...,None])+st*kk[...,None]
zr=G(R.normal(0,1,(h,w)),1.5);zr/=zr.std();lin=tush(h,w,[(kr[kr[:,1]>772]-[X0,Y0],7),([(800-X0,1459-Y0),(X1-X0,1458-Y0)],5),([(478-X0,1544-Y0),(X1-X0,1509-Y0)],8),([(478-X0,1578-Y0),(X1-X0,1543-Y0)],4)],zr*3.2);o=o*(1-lin)+TU*lin
r[Y0:Y1,X0:X1]=o;fl=(np.arange(W)>=X1)&(np.arange(W)<2470);PP=np.median(kom[1030:1110,2440:3060].reshape(-1,3),0)*.965+loskut(d,150,W,80);r[1462:1600,fl]=PP[:138,fl];cv2.imwrite(O+'tyl_b2.png',r.clip(0,255).round().astype(np.uint8))
# ---- 2. дверца снаружи: фактура с распахнутых дверец рисунка, филёнка тушью
def gran(n,x0):
    q=cv2.imread(O+n+'.png',-1);A=q[...,3];xs=np.where(A.max(0)>200)[0];a_,b_=xs[0],xs[-1];f=lambda x:(np.where(A[:,x]>200)[0][0],np.where(A[:,x]>200)[0][-1]);p,k=a_+60,b_-14;t0,b0=f(p);t1,b1=f(k);print(n,q.shape,'грань',a_,b_,t0,b0,t1,b1);w_=b_-a_-74
    M=cv2.getPerspectiveTransform(np.float32([(p,t0+16),(k,t1+16),(k,b1-16),(p,b0-16)]),np.float32([(0,0),(w_,0),(w_,1545),(0,1545)]));return cv2.warpPerspective(q[...,:3],M,(w_,1545),flags=cv2.INTER_AREA).astype(np.float32)
A,B_=gran('dver2_l',0),gran('dver2_r',2700)
def bez(i):
    # ручка убирается той же фактурой снизу
    j=i.copy();l=K.lab(i.clip(0,255).astype(np.uint8));m=((l[...,0]<74)|(np.hypot(l[...,1],l[...,2])<7)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));m=G(cv2.dilate(m,np.ones((41,41))),6)[...,None];s=np.roll(i,430,0);return j*(1-m)+s*m
A,B_=bez(A),bez(B_);h,w=1545,1100;d=np.zeros((h,w,3),np.float32);q=np.zeros((h,w,1),np.float32);x=0;i=0
while x<w:
    p=[A,B_,A[::-1],B_[::-1]][i%4];n=min(p.shape[1],w-x);g=np.minimum(np.clip(np.arange(p.shape[1])/110,.004,1),np.clip((p.shape[1]-np.arange(p.shape[1]))/110,.004,1))[None,:n,None];d[:,x:x+n]+=p[:,:n]*g;q[:,x:x+n]+=g;x+=p.shape[1]-110;i+=1
d/=q;niz=G(d,60);d=d-niz+niz.mean((0,1))*.6+niz*.4
# тёплые мазки волокон вдоль двери
vl=G(R.normal(0,1,(h,w)),1);vl=cv2.GaussianBlur(vl,(0,0),sigmaX=5,sigmaY=95);vl/=vl.std();d*=(1-.018*np.clip(vl,-2,2.4))[...,None]*np.float32([.985,.995,1])
yy,xx=np.mgrid[0:h,0:w];F=(148,146,952,1399);k=30;I=(F[0]+k,F[1]+k,F[2]-k,F[3]-k);vn=(xx>I[0])&(xx<I[2])&(yy>I[1])&(yy<I[3]);ram=(xx>F[0])&(xx<F[2])&(yy>F[1])&(yy<F[3])&~vn
lev=ram&(xx-F[0]<np.minimum(yy-F[1],F[3]-yy));ver=ram&(yy-F[1]<np.minimum(xx-F[0],F[2]-xx));niz_=ram&(F[3]-yy<np.minimum(xx-F[0],F[2]-xx));pr=ram&~lev&~ver&~niz_
sv=np.ones((h,w),np.float32);sv[lev]=.90;sv[ver]=.86;sv[pr]=1.03;sv[niz_]=1.045;sv=G(sv,1.2);u=np.where(vn,np.maximum(np.exp(-(xx-I[0])/20.),np.exp(-(yy-I[1])/26.)),0);sv*=1-.13*u
kr_=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy));sv*=1-.09*np.exp(-kr_/16.);d=d*(sv[...,None]**np.float32([1.12,1.02,.94]))
zr=G(R.normal(0,1,(h,w)),1.5);zr/=zr.std();P=lambda a:[(a[0],a[1]),(a[2],a[1]),(a[2],a[3]),(a[0],a[3]),(a[0],a[1])];lin=tush(h,w,[(P((4,4,w-5,h-5)),8),(P(F),6),(P(I),4)]+[([(F[i],F[j]),(I[i],I[j])],4) for i in (0,2) for j in (1,3)],zr*3.2);d=d*(1-lin)+TU*lin;cv2.imwrite(O+'dver3.png',d.clip(0,255).round().astype(np.uint8))
# ---- 3. хвост подлиннее: низ уходит за дверцу
c=cv2.imread(O+'hvost_shk.png',-1).astype(np.float32);a0,b0=318,468;k=c[a0:b0];n=b0-a0;out=np.zeros((b0+n*3,c.shape[1],4),np.float32);out[:b0]=c[:b0];gx=lambda y:np.where(c[y,:,3]>128)[0][[0,-1]]
L0,L1=gx(b0-1),gx(a0)
ov=46;pre=lambda v:np.dstack([v[...,:3]*v[...,3:]/255.,v[...,3]]);k=pre(c[a0-ov:b0]);out=pre(out);xs=np.arange(c.shape[1],dtype=np.float32)
for j in range(3):
    for y in range(-ov,n):
        f=1-max(y,0)/n;e=np.where(k[y+ov,:,3]>128)[0][[0,-1]];mp=xs-np.interp(xs,e,[(L0[0]-L1[0])*f,(L0[1]-L1[1])*f]);row=cv2.remap(k[y+ov:y+ov+1],np.float32(mp[None]),np.zeros((1,len(xs)),np.float32),cv2.INTER_LINEAR)[0];g=min(1,(y+ov)/ov);Y=b0+j*n+y;out[Y]=out[Y]*(1-g)+row*g
out=np.dstack([out[...,:3]*255./np.maximum(out[...,3:],1),out[...,3]])
cv2.imwrite(O+'hvost_dl.png',out.clip(0,255).round().astype(np.uint8))
q=cv2.resize(r[640:1640,0:1100].clip(0,255).astype(np.uint8),(880,800),interpolation=cv2.INTER_AREA);p=cv2.resize(d.clip(0,255).astype(np.uint8),(570,800),interpolation=cv2.INTER_AREA);v=out[...,3:]/255.;z=out[...,:3]*v+np.float32([200,220,235])*(1-v);z=cv2.resize(z.clip(0,255).astype(np.uint8),(int(350*800/out.shape[0]),800),interpolation=cv2.INTER_AREA);cv2.imwrite(S+'q.png',np.hstack([q,p,z]))
