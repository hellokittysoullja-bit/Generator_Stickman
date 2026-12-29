# вырезка поз и предметов + «оживление»: 3 дрожащих варианта (_0.._2), моргание (_b), живой огонёк
import sys,os,cv2,numpy as np
from scipy import ndimage as nd
O='/home/user/library_M/originals/';HERE=os.path.dirname(os.path.abspath(__file__))+'/'
def cut(im,gx,gy,soft=1):
    f=im.astype(np.float32);h,w=im.shape[:2]
    bgc=np.median(np.concatenate([f[:14].reshape(-1,3),f[:,:14].reshape(-1,3),f[:,-14:].reshape(-1,3)]),0)
    d=np.abs(cv2.GaussianBlur(f,(0,0),1)-bgc).max(2);like=d<24
    lab,k=nd.label(like);sz=nd.sum(like,lab,range(1,k+1));edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    ok=[i for i in range(1,k+1) if i in edge or (sz[i-1]>(20 if soft else 45) and np.abs(np.median(f[lab==i],0)-bgc).max()<(21 if soft else 10))]
    bgm=np.isin(lab,ok);fg=~bgm
    lab,k=nd.label(nd.binary_dilation(fg,iterations=5));sz=nd.sum(fg,lab,range(1,k+1))
    near=nd.binary_dilation(bgm,iterations=3)&fg;a=fg.astype(np.float32);lum=f.mean(2);L0=bgc.mean()
    a[near]=np.clip((L0-lum[near])/(L0-70),0,1);bright=near&(lum>L0+6);solid=nd.binary_opening(fg&(lum>L0+6),np.ones((6,6)));a[bright&~solid]=0;bright&=solid;a[bright]=1
    rgb=f.copy();dk=near&~bright;rgb[dk]=np.minimum(rgb[dk],38)
    cells={}
    for i,c in enumerate(nd.center_of_mass(fg,lab,range(1,k+1))):
        if sz[i]>150:cells.setdefault((min(gy-1,int(c[0]/(h/gy))),min(gx-1,int(c[1]/(w/gx)))),[]).append(i+1)
    r=[]
    for y in range(gy):
        for x in range(gx):
            ids=cells.get((y,x))
            if not ids:print('ПУСТО',y,x);r.append(None);continue
            A=a*np.isin(lab,ids);ys,xs=np.where(A>.05);p=10
            y0,y1,x0,x1=max(0,ys.min()-p),ys.max()+p,max(0,xs.min()-p),xs.max()+p
            r.append(np.dstack([rgb,A*255]).clip(0,255).astype(np.uint8)[y0:y1,x0:x1])
    return r
# у каждого места свой цвет стены (правило 1): RGB
HOME=(116,138,148);OF=(180,112,112);BED=(160,122,126);WALL=dict(sc_telegram=(108,134,150),bg_stena=HOME,sc_youtube=HOME,sc_krivo=HOME,sc_gosti=HOME,sc_final=HOME,sc_otchet=OF,sc_izvinyaetsya=OF,sc_zub=(140,166,156),sc_odinnadtsat_utra=(152,134,150),sc_zapiska=(98,100,124),sc_shkaf=BED,sc_perechital=BED,sc_tri=(122,142,118),sc_vidnet=(128,120,140))
def wall(im,to,skip=None):
    f=im.astype(np.float32);b=np.median(np.concatenate([f[:60,:300].reshape(-1,3),f[300:500,:60].reshape(-1,3)]),0)
    g=cv2.GaussianBlur(f,(0,0),1.2);d=np.abs(g-b).max(2);like=(d<20).astype(np.uint8);k,lab,st,_=cv2.connectedComponentsWithStats(like)
    m=np.isin(lab,[i for i in range(1,k) if st[i][4]>60 and np.abs(np.median(f[lab==i],0)-b).max()<13]).astype(np.float32)
    if skip:
        q=np.zeros(m.shape,np.uint8);cv2.fillPoly(q,[np.array(skip,np.int32)],1)
        for i in np.unique(lab[(m>0)&(q>0)]):
            if ((lab==i)&(q>0)).sum()>.6*(lab==i).sum():m[lab==i]=0
    m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),.8)[...,None];t=np.array(to[::-1],np.float32);print('стена',b.round(),round(float(m.mean()),2))
    return (f*(1-m)+np.clip(f+(t-b),0,255)*m*1.0).clip(0,255).astype(np.uint8) if 0 else (f+m*(t-b)).clip(0,255).astype(np.uint8)
def recol(im,m,F):
    f=im[...,:3].astype(np.float32);L=f.mean(2);hot=(f[...,2]-f[...,0]>25);m=cv2.GaussianBlur((m>0).astype(np.float32),(0,0),1.5);m[hot]=0
    t=np.clip(L/F.mean(),0,1)[...,None];o=im.copy();m=m[...,None];o[...,:3]=(f*(1-m)+F*t*m).clip(0,255);return o
def chin(im):
    f=im[...,:3].astype(np.float32);L=f.mean(2);b=((f[...,0]>f[...,2]+9)&(L>75)&(im[...,3]>0)).astype(np.uint8);h,w=b.shape;b[int(h*.8):]=0;b[:int(h*.45)]=0
    b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((5,5)));k,lab,st,_=cv2.connectedComponentsWithStats(b)
    if k<2:return im
    q=max(range(1,k),key=lambda i:st[i][4]);print('морда',st[q])
    if st[q][4]<200:return im
    b=cv2.dilate((lab==q).astype(np.uint8),np.ones((23,23)))
    fur=f[int(h*.3):int(h*.5),int(w*.2):int(w*.8)].reshape(-1,3);fl=fur.mean(1);F=np.median(fur[(fl>48)&(fl<85)&(np.ptp(fur,1)<20)],0);print('мех',F)
    return recol(im,b,F)
def chin2(im):
    f=im.astype(np.float32);L=f.mean(2);b=((f[...,0]>f[...,2]+5)&(L>66)&(L<150)).astype(np.uint8);k,lab,st,_=cv2.connectedComponentsWithStats(b);o=im.copy();n=0
    for i in range(1,k):
        x,y,w,h,a=st[i]
        if a<60 or a>9000 or w<h:continue
        m=(lab==i).astype(np.uint8);r=cv2.dilate(m,np.ones((17,17)))-cv2.dilate(m,np.ones((7,7)))
        if np.median(L[r>0])>74 or (L[r>0]<85).mean()<.72:continue
        g=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))).astype(np.float32),(0,0),1.5)[...,None];g*=(L>58)[...,None];o=(o*(1-g)+np.array([62,58,58])*g).clip(0,255).astype(np.uint8);n+=1
    print('подбородок',n);return o
def eyes(im):
    hsv=cv2.cvtColor(im[:,:,:3],cv2.COLOR_BGR2HSV);m=((hsv[...,0]>=26)&(hsv[...,0]<=36)&(hsv[...,1]>125)&(hsv[...,2]>125)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));k,lab,st,_=cv2.connectedComponentsWithStats(m);out=[]
    for i in range(1,k):
        x,y,w,h,ar=st[i]
        if ar<70 or ar>9000 or w>170 or h>120 or w<h*.6:continue
        ring=cv2.dilate((lab==i).astype(np.uint8),np.ones((15,15)))-cv2.dilate((lab==i).astype(np.uint8),np.ones((5,5)))
        if np.median(im[:,:,:3][ring>0].mean(1))<85:out.append((lab==i,x,y,w,h))
    return out
def flame(im):
    hsv=cv2.cvtColor(im[:,:,:3],cv2.COLOR_BGR2HSV);m=((hsv[...,0]>=8)&(hsv[...,0]<=19)&(hsv[...,1]>185)&(hsv[...,2]>215)).astype(np.uint8)
    k,lab,st,_=cv2.connectedComponentsWithStats(m);b=[i for i in range(1,k) if st[i][4]>220 and st[i][3]>st[i][2]*.7]
    return max((st[i] for i in b),key=lambda s:s[4],default=None)
def save(im,name,amp=1.1,char=1):
    h,w=im.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);rng=np.random.default_rng(abs(hash(name))%9999 if 0 else sum(map(ord,name)))
    def nz(s):
        g=cv2.resize(rng.normal(0,1,(h//s+3,w//s+3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);return g/g.std()
    fl=flame(im) if char else None;pre=im.astype(np.float32)
    if im.shape[2]==4:pre[...,:3]*=pre[...,3:]/255
    def warp(src,k):
        dx,dy=nz(26)*amp*.6,nz(26)*amp*.6
        if fl is not None:
            x,y,fw,fh,_=fl;t=np.clip((y+fh-yy)/fh,0,1.25)*np.exp(-((xx-x-fw/2)/(fw*.8))**4)*(yy>y-fh*.4)*(yy<y+fh)
            dx+=t*fw*(.13,-.12,.04)[k]*np.sin(2+3*t);dy-=t*fh*(.0,.07,-.07)[k]
        r=cv2.remap(src,xx+dx.astype(np.float32),yy+dy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        if r.shape[2]==4:r[...,:3]/=np.maximum(r[...,3:],1)/255
        return r.clip(0,255).astype(np.uint8)
    for k in range(3):cv2.imwrite(HERE+f'{name}_{k}.png',warp(pre,k),[cv2.IMWRITE_PNG_COMPRESSION,1])
    E=eyes(im) if char else []
    if E:
        b=im.copy();
        for m,x,y,ew,eh in E:
            q=cv2.dilate(m.astype(np.uint8),np.ones((3,3)));hull=np.zeros_like(q);cs,_=cv2.findContours(q,0,2);cv2.fillConvexPoly(hull,cv2.convexHull(np.vstack(cs)),1)
            ring=cv2.dilate(hull,np.ones((13,13)))-cv2.dilate(hull,np.ones((7,7)));c=im[ring>0][:,:3];c=np.median(c[c.mean(1)>38] if (c.mean(1)>38).any() else c,0)
            b[...,:3][hull>0]=c;cv2.ellipse(b,(x+ew//2,y+int(eh*.55)),(ew//2,max(2,int(eh*.3))),0,15,165,(14,14,14,255)[:b.shape[2]],max(2,ew//14),cv2.LINE_AA)
        p=b.astype(np.float32)
        if p.shape[2]==4:p[...,:3]*=p[...,3:]/255
        cv2.imwrite(HERE+f'{name}_b.png',warp(p,0),[cv2.IMWRITE_PNG_COMPRESSION,1])
    return len(E),fl is not None
for a in sys.argv[1:]:
    v,n=a.split('_',1);p=O+a+'.png'
    if not os.path.exists(p):print('нет',n);continue
    im=cv2.imread(p)
    if n[:2] in('sh','ob'):
        if n[:2]=='sh' and 'lica' not in n:im=chin2(im)
        for j,c in enumerate(cut(im,*((2,2) if n[:2]=='sh' else (3,2)),n[:2]=='sh')):
            if c is not None:c=chin(c) if 'lica' in n else c;print(n,j,c.shape[:2],save(c,f'cut/{(v if v!="m04" else "")}{n[3:] if n!="ob_polka" else "ob_polka"}{j}',1.0,n[:2]=='sh'))
    else:
        P={'sc_zapiska':[(1024,339),(1143,341),(1124,360),(1083,374),(1043,364)],'sc_youtube':[(1194,428),(1250,419),(1290,417),(1311,425),(1306,444),(1270,458),(1237,459),(1204,449)]}
        if n in P:
            q=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(q,[np.array(P[n])],1);q=cv2.dilate(q,np.ones((3,3)));im=recol(im,q,np.array([66,65,65],np.float32))
        elif n[:2]=='sc':im=chin2(im)
        if n in WALL and (v=='m04' or n=='sc_telegram'):im=wall(im,WALL[n],{'sc_odinnadtsat_utra':[(1255,375),(1475,340),(1400,545),(1185,585)]}.get(n))
        print(n,save(im,'pic/'+(v if v!='m04' else '')+n,1.1,n[:2]=='sc'))
