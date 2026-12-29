#!/usr/bin/env python3
"""СЛОИ ДЛЯ ОЖИВЛЕНИЯ СГЕНЕРИРОВАННЫХ КАРТИНОК (показ — dvizhok/ozhiv.js). 29.12
Картинка → «клетки раскраски» (места между чёрными линиями) → слои по номерам клеток. Линия остаётся у переднего предмета,
край вырезан по тёмноте линии, поэтому нет ни белой, ни оливковой каймы. Оригинал только читается.
  python3 sloi_ii.py --kletki m07_sc_lift [x0 y0 x1 y1 k]   карта клеток с номерами → /tmp или --out: по ней пишется разметка
  python3 sloi_ii.py m07_sc_lift ...                          слои → dvizhok/ii/<имя>/ + data.json
  python3 sloi_ii.py --vse"""
import cv2,numpy as np,sys,json,os
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));ORI=HERE+'/../originals/';OUT=HERE+'/ii/'
INK=np.array([22,20,20],np.float32)
def chitat(n):return cv2.imread(f'{ORI}{n}.png')
# клетки: светлое между линиями; стена и пол — отдельным классом по цвету, чтобы серое худи не слилось со стеной через щель в линии
def kletki(im,th=44,er=1,stena=None,dst=15):
    L=im.max(2);f=cv2.GaussianBlur(im.astype(np.float32),(0,0),1.2);free=L>=th
    if stena is None:stena=np.median(im[60:400:4,20:260:4].reshape(-1,3),0)
    # отношение к стене по цвету с поправкой на свет
    q=f-np.array(stena,np.float32);wl=(np.abs(q-q.mean(2,keepdims=True)).max(2)<7)&(np.abs(q.mean(2))<dst)
    wl=nd.median_filter(wl.astype(np.uint8),7)>0
    lab=np.zeros(L.shape,np.int32);k=0
    for cls in(1,0):
        core=cv2.erode((free&(wl==cls)).astype(np.uint8),np.ones((3,3)),iterations=er);n,l=cv2.connectedComponents(core,connectivity=4)
        lab=np.where(l>0,l+k,lab);k+=n-1
    ix=nd.distance_transform_edt(lab==0,return_distances=True,return_indices=True);lab=np.where(free&(ix[0]<=er*2+3),lab[ix[1][0],ix[1][1]],0)
    return lab,k+1
def karta(n,box=None,k=1.6,out=None):
    R=RAZM.get(n,{});im=chitat(n);lab,m=kletki(im,**R.get('kl',{}));x0,y0,x1,y1=box or(0,0,im.shape[1],im.shape[0])
    rng=np.random.default_rng(3);col=rng.integers(90,255,(m,3)).astype(np.uint8);col[0]=0;V=cv2.resize(col[lab][y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_NEAREST)
    I=cv2.resize(im[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for i,sl in enumerate(nd.find_objects(lab)):
        if sl is None:continue
        M=(lab[sl]==i+1)
        if M.sum()<60:continue
        d=cv2.distanceTransform(np.pad(M.astype(np.uint8),1),cv2.DIST_L2,3);y,x=np.unravel_index(d.argmax(),d.shape);X=int((x-1+sl[1].start-x0)*k);Y=int((y-1+sl[0].start-y0)*k)
        for w,c in((3,(0,0,0)),(1,(255,255,255))):cv2.putText(V,str(i+1),(X-9,Y+4),0,.42,c,w)
    for A in(I,V):
        for g in range((x0//50+1)*50,x1,50):
            X=int((g-x0)*k);cv2.line(A,(X,0),(X,A.shape[0]),(0,0,255) if g%100==0 else (60,60,150),1);cv2.putText(A,str(g),(X+1,10),0,.36,(0,255,255),1)
        for g in range((y0//50+1)*50,y1,50):
            Y=int((g-y0)*k);cv2.line(A,(0,Y),(A.shape[1],Y),(0,0,255) if g%100==0 else (60,60,150),1);cv2.putText(A,str(g),(1,Y-1),0,.36,(0,255,255),1)
    cv2.imwrite(out or f'/tmp/kl_{n}.png',np.hstack([I,V]))

# ---------- слои ----------
P=lambda a:np.array(a,np.int32).reshape(-1,2)
def oblast(sh,polys):
    m=np.zeros(sh,np.uint8)
    for p in polys:cv2.fillPoly(m,[P(p)],1)
    return m>0
def splayn(pts,n=14,sd=0):
    q=np.array(pts,np.float32)
    if len(q)<3:q=np.array([q[0]+(q[-1]-q[0])*t for t in np.linspace(0,1,max(3,int(np.hypot(*(q[-1]-q[0]))/45)+2))],np.float32)
    if sd:q=q+np.random.default_rng(sd).normal(0,.9,q.shape)
    g=lambda i:q[min(max(i,0),len(q)-1)];o=[]
    for i in range(len(q)-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[q[-1]],np.float32)
def liniya(im,mask,pts,w=7.2,sd=1):
    z=np.zeros(im.shape[:2],np.uint8);q=(splayn(pts,sd=sd)*16).round().astype(np.int32);cv2.polylines(z,[q],False,255,int(round(w)),cv2.LINE_AA,4)
    a=(z/255.*mask)[...,None];return im*(1-a)+INK*a
def gladko(im,good,want):
    """гладкая заливка из соседей того же места: от мелкого радиуса к крупному"""
    o=im.astype(np.float32).copy();todo=want.copy();g=good.astype(np.float32)
    for s in(9,25,70,190):
        k=4 if s>9 else 1;G=cv2.resize(g,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA);F=cv2.resize(im.astype(np.float32)*g[...,None],None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA)
        b=cv2.GaussianBlur(G,(0,0),s/k);f=cv2.GaussianBlur(F,(0,0),s/k);b=cv2.resize(b,im.shape[1::-1]);f=cv2.resize(f,im.shape[1::-1]);ok=todo&(b>.04);o[ok]=f[ok]/b[ok][:,None];todo&=~ok
    if todo.any() and good.any():o[todo]=np.median(im[good],0)
    return o
def zerno(im,good):
    r=im.astype(np.float32)-cv2.GaussianBlur(im.astype(np.float32),(0,0),6);t=r[80:360,30:310].copy();t=np.clip(t,-6,6);t=np.concatenate([t,t[::-1]],0);t=np.concatenate([t,t[:,::-1]],1);h,w=im.shape[:2];return np.tile(t,(h//t.shape[0]+1,w//t.shape[1]+1,1))[:h,:w]
def risuy(o,mask,ops,src,noise):
    for k,op in enumerate(ops):
        if op[0]=='poly':
            m=oblast(mask.shape,[op[1]])&mask;x,y=op[2];c=np.median(src[y-4:y+5,x-4:x+5].reshape(-1,3),0) if not isinstance(op[2][0],str) else None;o[m]=c+noise[m]*.7
        else:o=liniya(o,mask,op[1],op[2] if len(op)>2 else 7.2,k+3)
    return o
def dug(m):return nd.distance_transform_edt(m)
def sobrat(n):
    R=RAZM[n];im=chitat(n);f=im.astype(np.float32);H,W=im.shape[:2];lab,K=kletki(im,**R.get('kl',{}));L=im.max(2);ink=lab==0
    ids=np.arange(1,K);area=nd.sum(np.ones_like(lab),lab,ids);fl=R.get('fl')
    own=np.full(K,-1);parts=R.get('chasti',[]);D=dict(imya=n,w=W,h=H,fl=fl,sloi=[])
    allp=[]
    if 'hvost' in R:allp.append(dict(n='hvost',plus=[R['hvost']]));allp.append(dict(n='ogon',plus=[R['ogon']]))
    allp+= [dict(p) for p in parts];pri=R.get('hvost_posle')
    if pri is not None:  # хвост поверх какой-то части
        h=allp[:2];allp=allp[2:];i=[p['n'] for p in allp].index(pri)+1;allp=allp[:i]+h+allp[i:]
    for i,p in enumerate(allp):
        for q in p.get('poly',[]):
            m=oblast(lab.shape,[q]);c=nd.sum(m,lab,ids)/np.maximum(area,1);own[1:][c>p.get('dol',.62)]=i
    for i,p in enumerate(allp):
        for x,y in p.get('plus',[]):
            if lab[y,x]==0:print('  !! точка на линии',n,p['n'],x,y);continue
            own[lab[y,x]]=i
    for p in allp:
        for x,y in p.get('bez',[]):
            if lab[y,x]:own[lab[y,x]]=-1
    for x,y in R.get('bez',[]):
        if lab[y,x]:own[lab[y,x]]=-1
    cell=np.where(lab>0,own[lab],-1);N=len(allp)
    # линия — самой передней части, к которой она прилегает
    inkown=np.full(lab.shape,-1);r=R.get('r',8.6);dn=np.full(lab.shape,99.);dc=[]
    for i in range(N):
        d=dug(cell!=i) if (cell==i).any() else np.full(lab.shape,99.);dc.append(d)
    for i in range(N):
        rr=np.full(lab.shape,float(allp[i].get('r',r)))
        if fl:rr[max(0,fl-11):fl+12]=np.minimum(rr[max(0,fl-11):fl+12],6.2)  # хвостики линии пола к ногам не прилипают
        m=ink&(dc[i]<=rr);inkown[m]=i
    for i in range(N):  # внутренняя тушь (зрачки, толстые углы): ближайшей части целиком внутри
        fill=nd.binary_fill_holes((cell==i)|(inkown==i))&ink&(inkown<0);inkown[fill]=i
    for i,p in enumerate(allp):
        if p.get('ink'):inkown[oblast(lab.shape,p['ink'])&(L<78)&((ink)|(nd.binary_dilation(ink,iterations=1)))]=i
    full=np.where(cell>=0,cell,np.where(ink,inkown,-1))
    # сглаженный край линии (1 px) отдаём той же части
    e=nd.distance_transform_edt(full<0,return_indices=True);near=(e[0]>0)&(e[0]<=1.5)&(L<np.where(True,125,0))&(cell<0)&ink;full=np.where(near,full[e[1][0],e[1][1]],full)
    # крошки клеток, зажатые внутри части, — ей же
    for i in range(N):
        h=nd.binary_fill_holes(full==i)&(full!=i);lb,k=nd.label(h)
        for j,sl in enumerate(nd.find_objects(lb)):
            if (lb[sl]==j+1).sum()<130:full[sl][lb[sl]==j+1]=i
    for i,p in enumerate(allp):  # оторванные штрихи, не касающиеся своей части, — фону
        if p['n']=='golova' :continue
        lb,k=nd.label(full==i,np.ones((3,3)))
        if k>1:
            has=nd.maximum(cell==i,lb,range(1,k+1));sz=nd.sum(np.ones_like(lb),lb,range(1,k+1))
            for j in range(k):
                if not has[j] and sz[j]<900:full[lb==j+1]=-1
    # ---- фон ----
    any_=full>=0;hole=nd.binary_dilation(any_,iterations=3);noise=zerno(im,None)
    wallok=(lab>0)&~hole&(dug(~ink)>4);up=np.zeros(lab.shape,bool);up[:fl or H]=1
    stena=np.median(im[60:400:4,20:260:4].reshape(-1,3),0);q=cv2.GaussianBlur(f,(0,0),1.5)-stena;like=(np.abs(q-q.mean(2,keepdims=True)).max(2)<9)&(np.abs(q.mean(2))<26)
    ub=np.zeros(lab.shape,bool)
    for z in R.get('ubrat',[]):  # стереть рисованный дождь, капли: их заново рисует код
        m=oblast(lab.shape,[z])&~hole;g=cv2.medianBlur(cv2.resize(im,None,fx=.5,fy=.5),61);g=cv2.resize(g,(W,H)).astype(np.float32);ub|=nd.binary_dilation(m&(np.abs(f-g).max(2)>5),iterations=2)&m
    fon=f.copy();hole2=hole|ub
    fon=gladko(np.where(True,f,f),wallok&up&like&~ub,hole2&up);a=gladko(f,wallok&~up&(like if not R.get('pol_svoy') else np.ones_like(like)),hole2&~up) if fl else fon
    o=f.copy();o[hole2&up]=fon[hole2&up]+noise[hole2&up]*.8;o[hole2&~up]=a[hole2&~up]+noise[hole2&~up]*.8
    if fl and not R.get('bez_linii'):
        lb,k=nd.label(hole2[fl-6:fl+7].any(0));yy=np.arange(-16,17)
        for sl in nd.find_objects(lb):
            x0,x1=sl[0].start,sl[0].stop
            def yl(x):
                x=min(max(x,0),W-1);c=L[fl-16:fl+17,x].astype(float);w=np.clip(70-c,0,None)*(~hole2[fl-16:fl+17,x]);return fl+float((w*yy).sum()/w.sum()) if w.sum()>60 else None
            a0,b0=yl(x0-5),yl(x1+4);a0=a0 or b0 or fl;b0=b0 or a0;o=liniya(o,hole2,[(x0-4,a0),(x1+4,b0)],R.get('lw_pol',7),x0+1)
    o=risuy(o,hole2,R.get('fon',[]),f,noise)
    fon=o.clip(0,255);D['fon_dyra']=round(float(hole2.mean()),3)
    # ---- части ----
    LAY=[('fon',fon.astype(np.uint8),None)]
    bord=nd.distance_transform_edt((ink)|(L<75),return_indices=True)  # ближайший светлый сосед для матирования
    for i,p in enumerate(allp):
        M=full==i
        if not M.any():print('  !! пусто',n,p['n']);continue
        front=np.isin(full,range(i+1,N));C=f.copy()
        # спрятанное под передними частями: тянем край внутрь
        FD=nd.binary_dilation(front,iterations=2);band=p.get('polosa',R.get('polosa',30));src=(~FD)
        ix=nd.distance_transform_edt(~src,return_indices=True);d=ix[0];ni=(ix[1][0],ix[1][1]);ext=FD&(d<=band)&((full==i)|(full<0)|front)[ni]&(full[ni]==i)&~(M&~FD)
        ext=ext&(front|M|(nd.binary_dilation(front,iterations=2)&~(full==i)&(full!=-1)))
        C[ext]=f[ni][ext];Mx=(M|ext)
        for z in p.get('dop',[]):
            if z[0]=='poly':g=oblast(lab.shape,[z[1]])&(FD);Mx|=g
        if p.get('dop'):C=risuy(C,FD&Mx,[z for z in p['dop'] if z[0]=='poly'],f,noise)
        for k,z in enumerate(p.get('dop',[])):
            if z[0]=='line':
                t=np.zeros(lab.shape,np.uint8);cv2.polylines(t,[(splayn(z[1],sd=k+1)*16).round().astype(np.int32)],False,255,7,cv2.LINE_AA,4);C=liniya(C,FD,z[1],7.2,k+1);Mx|=(t>100)&FD
        # матовый край по тёмноте линии
        A=Mx.astype(np.float32);dout=dug(Mx);edge=Mx&(dout<=2.2)&~ext;out=~Mx;IN=nd.distance_transform_edt(~(out&~ink&(L>75)&(dug(~Mx)>1.5)),return_indices=True)[1];Lo=L[IN[0],IN[1]].astype(np.float32)
        ring=nd.binary_dilation(Mx,iterations=1)&~Mx&~front;z=(edge|ring)&~FD;t=np.clip((Lo-L)/(np.maximum(Lo,60)-26),0,1)
        z&=(Lo>70);A=np.where(z,t,A);C[z]=np.minimum(C[z],INK+8);sm=cv2.GaussianBlur(A,(0,0),.7);A=np.where(FD&(dout<=2),np.minimum(A,sm),A);A[(~Mx)&~ring]=0
        LAY.append((p['n'],np.dstack([C.clip(0,255),A*255]).astype(np.uint8),p))
    return R,D,im,lab,full,allp,LAY

def elips(m):
    c=np.concatenate([q.reshape(-1,2) for q in cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]]);h=cv2.convexHull(c)
    ys,xs=np.where(cv2.fillConvexPoly(np.zeros(m.shape,np.uint8),h,1)>0);cx,cy=xs.mean(),ys.mean();return float(cx),float(cy),float((xs.max()-xs.min())/2),float((ys.max()-ys.min())/2)
def lico(R,D,im,lab,full,allp,LAY):
    """глаза, брови, нос и рот измеряем и стираем: их рисует ozhiv.js той же линией"""
    gi=[p['n'] for p in allp].index('golova');G=full==gi;L=im.max(2);f=im.astype(np.float32);hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);k=[i for i,(n,_,_) in enumerate(LAY) if n=='golova'][0];n,rgba,p=LAY[k]
    ids=[i for i in np.unique(lab[G]) if i];main=max(ids,key=lambda i:(lab==i).sum());ko=R.get('koja') and lab[R['koja'][1],R['koja'][0]] or main;fur=(lab==ko)&(hsv[...,1]<(70 if not R.get('koja') else 256))&(L<92 if not R.get('koja') else True);D['mex']=[int(v) for v in np.median(im[fur],0)[::-1]]
    E=[];er=np.zeros(L.shape,bool);iris=[]
    for i in ids:
        m=lab==i
        if m.sum()<120 or i==main:continue
        h=np.median(hsv[m],0)
        if 22<=h[0]<=38 and h[1]>95 and h[2]>105:iris.append(i)
    if R.get('glaza'):
        for g in R['glaza']:E.append(dict(x=g[0],y=g[1],rx=g[2],ry=g[3]))
    else:
        for i in iris:
            m=lab==i;ys,xs=np.where(m);w=xs.max()-xs.min();cand=[j for j in ids if j not in(i,main) and (lab==j).sum()>.35*m.sum()]
            best=None
            for j in cand:
                q=lab==j;yy,xx=np.where(q)
                if abs(xx.mean()-xs.mean())<w*.45 and yy.mean()<ys.mean() and ys.min()-yy.max()<16:best=j
            u=m|(lab==best) if best is not None else m;x,y,rx,ry=elips(u);E.append(dict(x=x,y=y,rx=rx+2.5,ry=ry+2.5))
    E.sort(key=lambda e:e['x'])
    for e in E:
        yy,xx=np.mgrid[0:L.shape[0],0:L.shape[1]];el=((xx-e['x'])/e['rx'])**2+((yy-e['y'])/e['ry'])**2
        ir=[i for i in iris if ((lab==i)&(el<1.1)).sum()>.6*(lab==i).sum()]
        if ir:
            m=np.isin(lab,ir);ys,xs=np.where(m);top=[(x,ys[xs==x].min()) for x in range(xs.min()+6,xs.max()-5)];a,b=np.polyfit([t[0] for t in top],[t[1] for t in top],1);yv=a*e['x']+b-3.5
            e['v']=round(float((yv-(e['y']-e['ry']))/(2*e['ry'])),3);e['al']=round(float(np.arctan(a)),3);D['raduj']=[int(v) for v in np.median(im[m],0)[::-1]]
            z=cv2.morphologyEx(((L<48)&(el<.97)&(yy>yv+6)).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0
            if z.sum()>25:
                y2,x2=np.where(z);wd=(x2.max()-x2.min()+1)/2;hg=(y2.max()-y2.min()+1)/2;e['zx']=round(float(x2.min()+wd-e['x']),1);e['zy']=round(float(y2.min()+hg-e['y']),1);e['zr']=round(float(max(wd,hg)),1)
        else:e['v']=R.get('v',1);e['al']=0
        er|=(el<(1+7/min(e['rx'],e['ry']))**2)
    B=R.get('brovi',[])
    for b in B:
        if b:t=np.zeros(L.shape,np.uint8);cv2.polylines(t,[(splayn(b)).round().astype(np.int32)],False,1,17);er|=t>0
    if R.get('nos'):
        x,y,w=R['nos'];rx_,ry_,rw=R['rot'];er|=oblast(L.shape,[[(x-w,y-w*.8),(x+w,y-w*.8),(rx_+rw*1.35,ry_-rw*.2),(rx_+rw*1.35,ry_+rw*.75),(rx_-rw*1.35,ry_+rw*.75),(rx_-rw*1.35,ry_-rw*.2)]])
        m=np.isin(lab,ids)&oblast(L.shape,[[(x-w,y-w),(x+w,y-w),(x+w,y+w),(x-w,y+w)]])&(L>95);D['nos_c']=[int(v) for v in np.median(im[m],0)[::-1]] if m.sum()>8 else [138,128,120]
    er&=G;bad=er|((lab!=ko)&nd.binary_dilation(er,iterations=2));good=G&fur&~er&(dug(lab==ko)>3)
    fill=gladko(f,good,er);z=nd.binary_dilation(er,iterations=1)&G;rgb=rgba[...,:3].astype(np.float32);a=cv2.GaussianBlur(er.astype(np.float32),(0,0),.8)[...,None]*G[...,None]
    # тушь под стёртым целиком
    rgb=np.where(er[...,None],fill,rgb);LAY[k]=(n,np.dstack([rgb.clip(0,255).astype(np.uint8),rgba[...,3]]),p)
    D['glaza']=E;D['brovi']=B;D['nos']=R.get('nos');D['rot']=R.get('rot');D['ugol']=R.get('ugol',0)
def hvost(R,D,im,lab,full,allp):
    """хвост: осевая линия и ширина, дальше рисует ozhiv.js; огонёк остаётся картинкой"""
    from skimage.morphology import skeletonize
    x,y=R['hvost'];m=lab==lab[y,x];fx,fy=R['ogon'];o=lab==lab[fy,fx];oy,ox=np.where(o);tip=np.array([ox.mean(),oy.max()+6.])
    m=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)>.5;sk=skeletonize(m);d=dug(m);Y,X=np.where(sk);pt=np.stack([X,Y],1);N=len(pt)
    from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    pr=cKDTree(pt).query_pairs(1.6,output_type='ndarray');w=np.hypot(*(pt[pr[:,0]]-pt[pr[:,1]]).T);g=csr_matrix((w,(pr[:,0],pr[:,1])),(N,N))
    a=R.get('hvost_ot');s0=np.argmin(np.hypot(*(pt-np.array(a or pt[0])).T));dd=dijkstra(g,False,s0);dd[np.isinf(dd)]=-1;s1=dd.argmax() if a is None else s0
    dd,pre=dijkstra(g,False,s1,return_predecessors=True);dd[np.isinf(dd)]=-1;j=dd.argmax();path=[j]
    while pre[path[-1]]>=0:path.append(pre[path[-1]])
    q=pt[path].astype(float)
    dq=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];t=np.linspace(0,dq[-1],26);xs=np.interp(t,dq,q[:,0]);ys=np.interp(t,dq,q[:,1]);rw=np.array([d[int(b),int(a)] for a,b in zip(xs,ys)])
    # конец у тела: тот, что касается других частей героя
    body=np.isin(full,[i for i,p in enumerate(allp) if p['n'] not in('hvost','ogon')]) ;db=nd.distance_transform_edt(~body)
    if db[int(ys[0]),int(xs[0])]>db[int(ys[-1]),int(xs[-1])]:xs,ys,rw=xs[::-1],ys[::-1],rw[::-1]
    W=float(np.percentile(rw[3:-3],50));rw=np.clip(nd.gaussian_filter1d(rw,1.2),W*.72,W*1.15);ex=np.array([xs[0]-xs[2],ys[0]-ys[2]]);ex=ex/(np.hypot(*ex)+1e-6)*R.get('hvost_vnutr',34);xs=np.r_[xs[0]+ex[0],xs];ys=np.r_[ys[0]+ex[1],ys];rw=np.r_[rw[0],rw]
    # огонёк стоит на хвосте: ближайшая к нему точка дуги
    i=int(np.argmin(np.hypot(xs-tip[0],ys-tip[1])));D['hvost']=dict(p=[[round(a,1),round(b,1),round(c,1)] for a,b,c in zip(xs,ys,rw)],og=i,osn=[round(float(tip[0]),1),round(float(tip[1]),1)])
def sohranit(n,D,LAY,bez=()):
    d=OUT+n+'/';os.makedirs(d,exist_ok=True);[os.remove(d+x) for x in os.listdir(d)]
    H,W=D['h'],D['w'];rng=np.random.default_rng(sum(map(ord,n)));yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    def nz(s=26):
        g=cv2.resize(rng.normal(0,1,(H//s+3,W//s+3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);return g/g.std()
    Wo=[(nz()*.62,nz()*.62) for _ in range(3)]
    for nm,im,p in LAY:
        if nm in bez:continue
        a=im.astype(np.float32)
        if im.shape[2]==4:
            ys,xs=np.where(im[...,3]>4);b=[max(0,xs.min()-4),max(0,ys.min()-4),min(W,xs.max()+5),min(H,ys.max()+5)];a[...,:3]*=a[...,3:]/255
        else:b=[0,0,W,H]
        x0,y0,x1,y1=map(int,b)
        for k,(dx,dy) in enumerate(Wo):
            r=cv2.remap(a,xx[y0:y1,x0:x1]+dx[y0:y1,x0:x1],yy[y0:y1,x0:x1]+dy[y0:y1,x0:x1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            if r.shape[2]==4:r[...,:3]/=np.maximum(r[...,3:],1)/255
            cv2.imwrite(d+f'{nm}_{k}.webp',r.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,101 if im.shape[2]==4 else 96])
        q=dict(n=nm,x=x0,y=y0,w=x1-x0,h=y1-y0)
        if p:
            for z in('piv','ot'):
                if z in p:q[z]=p[z]
        D['sloi'].append(q)
def sdelat(n):
    R,D,im,lab,full,allp,LAY=sobrat(n);names=[p['n'] for p in allp]
    if 'golova' in names:
        lico(R,D,im,lab,full,allp,LAY)
        c=[i for i in np.unique(lab[full==names.index('golova')]) if i and np.median(im[lab==i],0)[2]>150 and 90<np.median(im[lab==i],0)[1]<150 and (lab==i).sum()>400]
        if c:
            j=max(c,key=lambda i:(lab==i).sum());ys,xs=np.where(lab==j);D['uho']=[int(xs.min()-26),int(xs.max()+26),int(ys.min()+(ys.max()-ys.min())*.62),int(ys.min()-60)]
    if 'hvost' in names:hvost(R,D,im,lab,full,allp)
    for z in('poza','okna','sveta','kl_','ruka','niz','dysh'):
        if z in R:D[z]=R[z]
    for nm,pts in R.get('maski',{}).items():  # маска стекла: клетки + закрытое героем внутри контура
        m=np.zeros(lab.shape,bool)
        for x,y in pts['t']:m|=lab==lab[y,x]
        m=nd.binary_dilation(m,iterations=2)|(oblast(lab.shape,[pts['p']])&nd.binary_dilation(full>=0,iterations=4));m=nd.binary_closing(m,iterations=3);m&=~((im.max(2)<44)&(full<0))
        z=np.zeros(lab.shape+(4,),np.uint8);z[...,3]=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)*255;LAY.append((nm,z,None))
    sohranit(n,D,LAY,('hvost',));json.dump(D,open(OUT+n+'/data.json','w'),ensure_ascii=False)
    # сверка: слои обратно в одну картинку против оригинала
    o=LAY[0][1].astype(np.float32)
    for nm,a,p in LAY[1:]:
        if p is None and nm!='fon':continue
        t=a[...,3:].astype(np.float32)/255;o=o*(1-t)+a[...,:3]*t
    r=np.abs(o-im).max(2);print(n,'слоёв',len(LAY),'расхождение вне лица: >24 у',round(float((r>24).mean()*100),2),'%','глаза',len(D.get('glaza',[])),[ (round(e['x']),round(e['y']),round(e['rx']),round(e['ry']),e.get('v'),e.get('zx'),e.get('zr')) for e in D.get('glaza',[])]);return o,LAY,D
# РАЗМЕТКА: части от дальней к ближней; poly — грубый контур (клетка наша, если в нём её большая часть), plus/bez — точки внутри клеток,
# ink — область, откуда тонкие линии (усы) забирает часть, piv — сустав, dop/fon — дорисовать спрятанное, fl — линия пола
RAZM={
'm07_sc_lift':dict(fl=866,hvost=(800,493),ogon=(796,209),
 chasti=[dict(n='zhenshina',poly=[[(1230,20),(1520,20),(1530,500),(1530,915),(1260,915),(1225,500)]],bez=[(1373,800),(1368,740)],piv=(1395,880)),
  dict(n='telo',poly=[[(850,235),(960,235),(1000,320),(1130,320),(1130,560),(1150,915),(850,915),(840,560),(845,330)]],bez=[(980,750),(990,630)],piv=(990,890),
   dop=[('poly',[(1030,325),(1084,325),(1096,400),(1104,470),(1104,530),(1040,530)],(1030,500)),('line',[(1084,328),(1096,400),(1103,470),(1106,528)])]),
  dict(n='golova',poly=[[(890,20),(1190,20),(1200,215),(1150,330),(985,330),(925,270),(890,200)]],ink=[[(1128,250),(1215,250),(1215,328),(1126,328)],[(912,255),(948,255),(975,305),(945,312),(912,312)]],piv=(1040,325)),
  dict(n='lapa',plus=[(1130,362),(1116,441),(1118,501)],ink=[[(1050,330),(1150,330),(1130,450),(1048,450)]],piv=(1112,515))],
 brovi=[[(1004,206),(1035,199),(1062,187)],[(1092,187),(1108,200),(1136,206)]],nos=(1069,285,13),rot=(1068,302,24),
 poza=dict(ot='stoit',L=(955,520),R=(1118,440),nL=(918,900),nR=(1078,890),kL='kul',kR='kul')),
'm07_sc_ochered':dict(fl=767,pol_svoy=1,hvost=(800,500),ogon=(822,297),
 chasti=[dict(n='kassir',poly=[[(1540,250),(1672,250),(1672,475),(1580,475),(1540,400)]],bez=[(1500,250)],piv=(1630,470)),
  dict(n='lysyy',poly=[[(1275,215),(1440,215),(1440,380),(1405,600),(1410,640),(1415,805),(1265,805),(1270,400)]],bez=[(1392,730)],piv=(1340,790)),
  dict(n='zhenshina',poly=[[(1075,215),(1270,215),(1280,350),(1240,440),(1255,590),(1250,800),(1080,800),(1070,560),(1080,480)]],bez=[(1095,700),(1230,680)],piv=(1175,790)),
  dict(n='chelovek',poly=[[(560,190),(770,190),(780,380),(715,560),(725,820),(565,820),(560,500)]],piv=(640,800)),
  dict(n='telo',poly=[[(850,335),(900,340),(925,375),(1000,395),(1040,470),(1035,520),(990,560),(980,640),(1015,770),(1015,830),(845,830),(835,560),(845,400)]],piv=(920,800),
   dop=[('poly',[(925,440),(965,430),(966,520),(925,520)],(900,470))]),
  dict(n='golova',poly=[[(875,215),(1065,215),(1068,350),(1030,405),(945,405),(895,345),(875,310)]],ink=[[(1018,362),(1078,362),(1078,412),(1016,412)],[(888,352),(925,355),(935,395),(888,395)]],piv=(955,405)),
  dict(n='lapa',plus=[(960,485),(1012,476),(1005,488),(932,495)],ink=[[(975,422),(1042,420),(1036,482),(962,482)]],piv=(930,500)),
  dict(n='zabor',plus=[(752,574),(775,819),(800,600),(1063,575),(1085,815),(1395,595),(1448,572),(1465,812)],piv=(750,820))],
 glaza=None,brovi=[[(952,321),(975,318),(990,313)],[(997,317),(1006,324),(1026,327)]],nos=(985,382,8),rot=(985,392,15),
 poza=dict(ot='stoit',L=(965,480),R=(1005,480),nL=(900,805),nR=(975,795),kL='kul',kR='kul')),
'm07_sc_okno':dict(fl=883,hvost=(695,620),ogon=(720,312),
 chasti=[dict(n='telo',poly=[[(795,350),(880,335),(965,400),(1010,430),(1060,440),(1120,470),(1160,540),(1195,620),(1290,680),(1290,745),(1040,750),(850,735),(790,650),(770,560),(800,440)]],bez=[(1007,665),(1020,700),(801,465)],piv=(920,720)),
  dict(n='golova',poly=[[(865,130),(1110,130),(1160,250),(1150,340),(1135,400),(1060,435),(960,410),(890,340),(865,290)]],bez=[(886,285)],ink=[[(1118,352),(1162,352),(1162,402),(1112,402)]],piv=(960,410)),
  dict(n='lapa',plus=[(1098,495)],poly=[[(1040,445),(1170,445),(1170,560),(1100,555),(1050,520)]],bez=[(1190,480)],piv=(1035,485))],
 glaza=[(1083,327,41,49)],brovi=[[(1062,284),(1080,276),(1094,268)]],nos=None,rot=None,
 maski=dict(steklo=dict(t=[(1210,200),(1300,480)],p=[(883,0),(1300,0),(1300,612),(883,612)])),
 fon=[('poly',[(790,0),(852,0),(852,690),(790,690)],(822,180)),('poly',[(852,0),(884,0),(884,620),(852,655)],(866,180)),('poly',[(884,0),(1305,0),(1305,617),(884,617)],(1140,470)),
  ('poly',[(1010,533),(1205,533),(1205,617),(1010,617)],(1185,590)),('line',[(1010,533),(1205,533)],6),('line',[(1010,533),(1010,617)],6),
  ('poly',[(852,655),(884,617),(1305,617),(1305,655)],(1240,637)),('poly',[(740,690),(852,655),(1305,655),(1305,728),(672,728)],(720,712)),
  ('line',[(790,0),(789,690)]),('line',[(852,0),(852,655)]),('line',[(882,0),(882,617),]),('line',[(882,617),(1305,620)]),('line',[(852,655),(1305,656)]),('line',[(672,729),(1305,730)]),('line',[(745,688),(852,686)])],
 poza=dict(ot='sidit',L=(1085,480),R=(1100,500),nL=(1130,735),nR=(1215,725),kL='rest',kR='rest')),
'm07_sc_minuta':dict(fl=778,hvost=(787,480),ogon=(820,155),
 chasti=[dict(n='telo',poly=[[(925,160),(1040,160),(1090,330),(1170,400),(1200,440),(1245,520),(1270,640),(1320,870),(1160,880),(1130,890),(950,890),(955,640),(850,560),(835,480),(890,330),(930,280)]],
   bez=[(940,660),(945,750),(1068,690),(1080,752),(1055,612),(1095,713),(1137,700),(940,721),(860,610),(1133,600)],piv=(1000,600)),
  dict(n='golova',poly=[[(1030,55),(1335,55),(1355,250),(1310,350),(1230,390),(1130,375),(1080,290),(1030,230)]],ink=[[(1290,305),(1372,305),(1372,382),(1282,382)],[(1045,295),(1092,295),(1112,352),(1045,352)]],piv=(1150,360)),
  dict(n='lapaL',plus=[(1098,610),(1082,569)],piv=(1080,560)),dict(n='lapaR',plus=[(1160,575),(1175,532)],piv=(1178,520)),
  dict(n='zvonok',poly=[[(1330,730),(1480,730),(1480,865),(1325,865)]],piv=(1403,852))],
 brovi=[[(1150,238),(1190,235),(1216,229)],[(1243,228),(1258,238),(1285,244)]],nos=(1219,338,14),rot=(1213,357,26),
 fon=[('poly',[(714,295),(1015,292),(1012,386),(714,390)],(745,340)),('line',[(740,291),(860,291),(1000,290),(1016,302),(1012,376),(1000,387),(860,386),(730,390)]),
  ('poly',[(955,388),(998,388),(1002,590),(958,590)],(765,470)),('line',[(955,388),(958,590)]),('line',[(998,388),(1002,590)]),
  ('poly',[(755,592),(1130,592),(1136,640),(960,645),(760,630)],(850,615)),('line',[(758,590),(860,584),(1000,586),(1128,591)]),('line',[(900,640),(1000,645),(1136,640)]),('line',[(1129,590),(1137,640)]),
  ('poly',[(1128,642),(1162,642),(1172,838),(1142,838)],(912,760)),('line',[(1128,642),(1142,838),(1172,838),(1162,642)]),
  ('poly',[(935,708),(1132,706),(1134,730),(935,734)],(860,722)),('line',[(935,708),(1132,706)]),('line',[(935,734),(1134,731)])],
 poza=dict(ot='sidit',L=(1100,640),R=(1165,620),nL=(1045,875),nR=(1235,855),kL='rest',kR='rest')),
'm07_sc_mikro':dict(fl=842,hvost=(832,480),ogon=(850,160),
 chasti=[dict(n='telo',poly=[[(925,205),(1030,205),(1060,290),(1150,320),(1125,400),(1108,500),(1100,600),(1110,800),(1175,900),(1010,920),(855,915),(890,560),(895,380)]],bez=[(1000,650),(985,780)],piv=(980,880)),
  dict(n='golova',poly=[[(1005,20),(1310,20),(1315,220),(1265,300),(1200,320),(1110,300),(1055,230),(1005,160)]],ink=[[(1262,238),(1332,238),(1332,312),(1252,312)],[(1052,235),(1098,235),(1118,302),(1052,302)]],piv=(1120,305)),
  dict(n='lapa',plus=[(1165,445),(1212,430),(1243,410),(1282,408),(1270,427)],piv=(1122,440))],
 brovi=[[(1135,181),(1165,176),(1192,170)],[(1218,168),(1232,178),(1258,182)]],nos=(1205,270,12),rot=(1199,287,20),
 fon=[('poly',[(1283,345),(1313,345),(1313,515),(1283,515)],(1297,490)),('line',[(1284,340),(1282,430),(1281,515)]),('line',[(1313,362),(1315,487)])],
 okna=dict(steklo=[(1317,368),(1476,368),(1470,484),(1320,482)],ruchki=[(1506,393),(1506,443)]),
 poza=dict(ot='stoit',L=(990,490),R=(1255,420),nL=(945,905),nR=(1075,880),kL='kul',kR='kul')),
'm07_sc_film':dict(fl=779,hvost=(945,450),ogon=(990,172),kl=dict(),
 chasti=[dict(n='telo',poly=[[(1100,180),(1205,180),(1250,300),(1310,420),(1360,440),(1385,490),(1420,560),(1420,760),(1470,830),(1470,885),(1090,885),(1100,640),(1000,580),(1000,500),(1100,300)]],
   bez=[(1225,655),(1290,610),(1255,740)],piv=(1180,590)),
  dict(n='golova',poly=[[(1185,70),(1510,70),(1535,280),(1480,380),(1400,412),(1300,372),(1240,270),(1190,250)]],ink=[[(1466,328),(1562,328),(1562,418),(1452,418)],[(1205,308),(1262,308),(1290,398),(1205,398)]],piv=(1300,370)),
  dict(n='lapaV',plus=[(1248,575),(1250,620)],piv=(1240,565)),
  dict(n='lapa',poly=[[(1355,425),(1480,425),(1475,572),(1345,568)]],bez=[(1490,500)],ink=[[(1390,428),(1470,428),(1430,566),(1348,562)]],piv=(1350,470)),
  dict(n='popkorn',poly=[[(1490,745),(1645,745),(1645,880),(1490,880)]],piv=(1565,870))],
 brovi=[[(1325,262),(1360,257),(1390,249)],[(1421,249),(1437,259),(1463,265)]],nos=(1393,363,13),rot=(1388,382,26),
 fon=[('poly',[(1030,284),(1430,290),(1478,330),(1482,500),(1030,545)],(1040,420)),('line',[(1020,281),(1150,283),(1300,286),(1430,290),(1466,312),(1480,370),(1482,492)]),
  ('poly',[(880,546),(1510,546),(1510,590),(880,590)],(950,568)),('poly',[(880,588),(1510,588),(1510,665),(880,665)],(950,630)),('poly',[(880,665),(1492,665),(1492,794),(880,796)],(930,720)),
  ('line',[(880,545),(1200,544),(1510,546)]),('line',[(880,588),(1200,587),(1420,588)]),('line',[(880,666),(1200,665),(1500,664)]),('line',[(1080,798),(1300,795),(1500,788)])],
 poza=dict(ot='sidit',L=(1250,640),R=(1425,520),nL=(1180,875),nR=(1385,865),kL='rest',kR='kul')),
'm05_sc_pervaya_rabota':dict(fl=717,hvost=(706,500),ogon=(735,192),ubrat=[[(0,0),(1672,0),(1672,706),(0,706)]],
 chasti=[dict(n='telo',poly=[[(800,150),(930,150),(1020,330),(1120,360),(1155,360),(1178,500),(1160,690),(1130,700),(1130,830),(860,835),(865,720),(780,650),(775,350)]],bez=[(975,745)],piv=(1000,810)),
  dict(n='golova',poly=[[(905,50),(1210,50),(1225,260),(1180,350),(1080,375),(960,330),(930,240),(905,215)]],ink=[[(1160,288),(1242,288),(1242,368),(1145,368)],[(932,288),(975,288),(1002,352),(932,352)]],piv=(1060,365)),
  dict(n='lapaL',poly=[[(825,420),(1035,420),(1030,590),(890,590),(825,540)]],ink=[[(925,420),(1035,440),(1005,590),(890,570)]],piv=(860,450)),
  dict(n='lapa',poly=[[(1142,405),(1400,405),(1400,585),(1142,520)]],bez=[(1150,560)],piv=(1158,450))],
 brovi=[[(1030,222),(1065,217),(1092,210)],[(1120,210),(1133,220),(1158,227)]],nos=(1095,319,12),rot=(1089,340,24),
 poza=dict(ot='stoit',L=(930,520),R=(1250,490),nL=(925,820),nR=(1065,810),kL='kul',kR='kul')),
'm06_sc_spit':dict(fl=702,kl=dict(dst=13),hvost=(1530,623),ogon=(1558,510),hvost_vnutr=40,
 chasti=[dict(n='telo',poly=[[(1050,360),(1230,340),(1420,350),(1445,560),(1300,520),(1050,505)]],bez=[(1480,430)],piv=(1250,520)),
  dict(n='golova',poly=[[(1175,90),(1490,90),(1500,290),(1440,350),(1300,378),(1205,330),(1175,210)]],ink=[[(1150,262),(1240,262),(1262,348),(1150,348)],[(1398,308),(1502,308),(1502,392),(1385,392)]],piv=(1310,365)),
  dict(n='noga',poly=[[(780,640),(1000,640),(955,900),(780,910)]],bez=[(780,800),(1010,800)],piv=(960,700)),
  dict(n='odeyalo',plus=[(1200,660)],piv=(1200,900),r=9.5)],
 glaza=[(1274,262,33,40),(1379,276,34,40)],v=1,brovi=[],nos=(1311,313,13),rot=(1308,335,24),ugol=.13,
 fon=[('poly',[(1120,235),(1560,262),(1540,490),(1050,440)],(1150,330)),('poly',[(960,440),(1510,440),(1510,800),(900,800),(720,700)],(1600,480)),('line',[(1070,425),(1300,470),(1500,480)])],
 poza=dict(ot='sidit',L=(1190,470),R=(1160,470),nL=(870,880),nR=(960,860))),
'm06_sc_taxi':dict(hvost=(700,500),ogon=(750,252),
 chasti=[dict(n='telo',poly=[[(845,270),(930,265),(980,380),(1040,450),(1060,500),(1040,600),(1150,610),(1170,780),(1240,880),(1230,905),(890,915),(890,650),(780,640),(760,570),(800,430)]],bez=[(1040,690),(1045,770),(785,430)],piv=(880,620)),
  dict(n='golova',poly=[[(925,160),(1190,160),(1215,330),(1165,420),(1090,460),(1010,440),(965,350),(925,320)]],ink=[[(1140,390),(1218,390),(1218,462),(1128,462)],[(935,383),(1010,383),(1030,432),(935,432)]],piv=(1040,440)),
  dict(n='noutbuk',plus=[(1095,540)],piv=(1095,610)),dict(n='lapa',plus=[(965,560),(920,557)],poly=[[(900,535),(1032,535),(1030,612),(900,605)]],piv=(905,560)),
  dict(n='voditel',poly=[[(1460,80),(1672,80),(1672,560),(1480,560),(1420,500)]],bez=[(1462,170),(1440,380),(1400,480)],piv=(1590,540)),
  dict(n='kreslo',plus=[(1275,900),(1520,770)],piv=(1500,930))],
 brovi=[[(1036,330),(1065,326),(1086,319)],[(1115,320),(1126,330),(1150,335)]],nos=(1089,418,11),rot=(1087,436,20),
 maski=dict(steklo=dict(t=[(660,250),(850,220),(1310,300),(1460,140)],p=[(660,158),(1155,166),(1183,200),(1200,350),(580,350)])),
 fon=[('poly',[(560,354),(1210,354),(1235,602),(510,602)],(620,430)),('line',[(570,353),(850,357),(1050,358),(1205,356)]),('poly',[(590,602),(1240,602),(1280,640),(1290,670),(590,680)],(700,690)),
  ('line',[(700,602),(950,602),(1240,600)]),('poly',[(590,675),(1290,665),(1270,730),(590,752)],(800,720)),('line',[(850,752),(1100,745),(1270,730)]),('poly',[(590,752),(1270,732),(1250,845),(590,866)],(700,810)),('line',[(880,858),(1100,848),(1250,842)])],
 poza=dict(ot='pishet',L=(985,570),R=(1120,560),nL=(975,890),nR=(1130,880),kL='kul',kR='kul')),
'm05_sc_komnata':dict(fl=738,
 chasti=[dict(n='telo',poly=[[(790,280),(860,265),(1000,300),(1060,380),(1060,460),(970,500),(1010,780),(795,780),(780,400)]],bez=[(1010,560)],piv=(900,760)),
  dict(n='golova',poly=[[(780,75),(1045,75),(1045,300),(880,300),(780,280)]],bez=[(770,200)],ink=[[(778,85),(960,85),(960,130),(880,300),(778,215)]],piv=(912,300)),
  dict(n='klapan',plus=[(1400,690)],piv=(1335,665)),dict(n='rukav',plus=[(1200,730)],piv=(1210,630)),
  dict(n='kofta',poly=[[(1240,745),(1640,745),(1640,925),(1240,925)]],bez=[(1590,700)],piv=(1450,915)),
  dict(n='futbolka',poly=[[(595,790),(920,790),(920,920),(595,920)]],piv=(760,910)),dict(n='nosok',plus=[(1060,870)],piv=(1000,905))],
 koja=(930,262),brovi=[],nos=None,rot=None),
'm05_sc_lapy':dict(fl=757,
 chasti=[dict(n='telo',poly=[[(740,250),(930,270),(1000,500),(1240,550),(1330,470),(1450,640),(1400,700),(1240,690),(900,760),(700,765),(640,700),(640,600)]],bez=[(1200,665)],piv=(1000,800)),
  dict(n='golova',poly=[[(865,5),(1400,5),(1430,370),(1340,470),(1180,560),(980,470),(930,300),(865,290)]],ink=[[(1308,398),(1455,398),(1455,532),(1288,532)],[(880,400),(1010,400),(1030,500),(900,522),(872,480)]],piv=(1120,560)),
  dict(n='noutbuk',poly=[[(690,640),(1672,640),(1672,941),(690,941)]],bez=[(1660,900),(1200,665)],piv=(1200,930)),
  dict(n='lapaL',plus=[(920,740),(860,710)],piv=(840,700)),dict(n='lapaR',plus=[(1290,690),(1330,645)],piv=(1340,625))],
 brovi=[[(1062,297),(1115,284),(1165,297)],[(1226,282),(1240,298),(1275,303)]],nos=(1186,476,18),rot=(1180,511,42)),
'm04_sc_zapiska':dict(fl=777,hvost=(680,470),ogon=(712,168),
 chasti=[dict(n='telo',poly=[[(830,165),(930,165),(1000,320),(1050,370),(1105,420),(1110,460),(960,500),(750,520),(740,420)],[(760,560),(1140,560),(1250,800),(1250,890),(920,900),(920,650),(760,620)]],bez=[(870,645),(1035,635),(925,700),(1057,700),(1030,665),(1062,785),(820,650),(880,640)],piv=(880,620)),
  dict(n='golova',poly=[[(915,60),(1210,60),(1215,260),(1180,340),(1090,370),(985,340),(955,270),(915,250)]],ink=[[(1160,298),(1228,292),(1228,368),(1145,368)],[(925,283),(985,283),(1002,347),(925,347)]],piv=(1010,350)),
  dict(n='stol',poly=[[(750,480),(1672,480),(1672,900),(1450,900),(1450,580),(860,580),(860,910),(790,910),(790,580),(750,560)]],plus=[(1240,490),(790,543),(1160,503)],bez=[(925,700),(1240,650),(1550,640),(1590,850)],piv=(1200,560)),
  dict(n='lapaL',plus=[(1000,485),(960,470)],piv=(950,475)),dict(n='lapa',poly=[[(1100,380),(1185,380),(1185,500),(1100,490)]],bez=[(1200,450)],piv=(1105,435))],
 brovi=[[(1035,229),(1065,226),(1092,220)],[(1122,220),(1137,230),(1165,236)]],nos=(1099,328,12),rot=(1094,350,22),
 okna=dict(luch=[(1254,270),(1360,316),(1308,470),(1110,470),(1090,440)],lampa=(1300,292)),
 poza=dict(ot='pishet',L=(1000,480),R=(1150,460),nL=(1010,880),nR=(1165,860),kL='rest',kR='kul')),
'm07_sc_dush':dict(fl=848,ubrat=[[(1385,140),(1535,140),(1535,262),(1385,262)],[(1530,365),(1600,365),(1600,560),(1530,560)],[(1440,690),(1500,690),(1500,760),(1440,760)]],
 chasti=[dict(n='telo',poly=[[(1290,440),(1350,455),(1365,545),(1375,610),(1385,720),(1290,720)]],piv=(1310,720)),
  dict(n='golova',poly=[[(1280,205),(1560,205),(1575,360),(1525,460),(1440,505),(1310,460),(1285,380)]],ink=[[(1490,430),(1585,430),(1585,508),(1475,508)],[(1300,418),(1335,418),(1348,472),(1300,472)]],piv=(1345,480)),
  dict(n='lapa',poly=[[(1360,500),(1535,500),(1525,705),(1360,705)]],piv=(1368,665)),
  dict(n='shtora',poly=[[(640,58),(1325,58),(1330,915),(640,915)]],piv=(980,60))],
 glaza=[(1406,411,45,47),(1488,417,33,43)],brovi=[[(1385,372),(1410,366),(1436,372)],[(1482,362),(1492,372),(1512,380)]],nos=(1444,463,12),rot=(1442,481,20),
 okna=dict(dush=[(1452,145),(1545,165)]),
 fon=[]),
'm03_sc_noch':dict(fl=778,kl=dict(dst=13),bez_linii=1,
 chasti=[dict(n='telo',poly=[[(855,550),(1020,550),(1100,590),(1210,590),(1200,710),(1000,700),(860,740)]],bez=[(848,715)],piv=(1080,700)),
  dict(n='golova',poly=[[(960,225),(1310,225),(1345,430),(1290,540),(1180,595),(1060,545),(1010,440),(960,400)]],ink=[[(1290,498),(1368,498),(1368,582),(1278,582)],[(975,490),(1040,490),(1072,552),(975,582)]],piv=(1165,590)),
  dict(n='lapa',poly=[[(1190,575),(1310,575),(1310,725),(1185,725)]],ink=[[(1195,570),(1300,570),(1300,700),(1170,700)]],piv=(1290,725)),
  dict(n='pled',plus=[(1000,820)],piv=(1100,880))],
 brovi=[[(1120,428),(1155,425),(1182,417)],[(1217,417),(1232,426),(1262,431)]],nos=(1192,536,12),rot=(1190,561,24)),
'm07_bg_lift':dict(okna=dict(lampa=[(614,52),(1075,52),(1062,110),(628,110)],knopki=[(1576,331),(1576,400),(1576,471),(1576,541),(1576,612),(1576,682)])),
'm07_bg_pasport':dict(fl=676,chasti=[]),
}

if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='--kletki':
        o=None
        if '--out' in a:i=a.index('--out');o=a[i+1];del a[i:i+2]
        karta(a[1],[int(v) for v in a[2:6]] if len(a)>=6 else None,float(a[6]) if len(a)>6 else 1.6,o)
    else:
        L=list(RAZM) if a==['--vse'] else a
        for n in L:sdelat(n)
