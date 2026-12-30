# закрытые глаза из меха самой мордочки: сшиваю кусочки меха вокруг глаза, края растушёваны. Слой zv_<имя> = рисунок с закрытыми глазами без линии века
import cv2,json,subprocess,numpy as np,sys
P=json.loads(subprocess.run(['node','-e','const P=require("./pozy.js");const o={};for(const k in P)if(P[k].glaza)o[k]=P[k].glaza;console.log(JSON.stringify(o))'],capture_output=True,text=True).stdout)
P['enot_krupno']=[[780,766,190,190,.04,-.16],[1410,766,190,190,-.04,-.16]]
P['enot_lico']=[[414,494,84,82,0,-1],[692,492,84,82,0,-1]]
P['kot_lico']=[[582,586,186,186,0,-1],[1180,653,186,186,0,-1]]
def shov(e):  # минимальный шов по ошибке перекрытия (по вертикали)
    h,w=e.shape;c=e.copy();
    for i in range(1,h):
        p=c[i-1];l=np.r_[1e9,p[:-1]];r=np.r_[p[1:],1e9];c[i]+=np.minimum(p,np.minimum(l,r))
    m=np.zeros((h,w),np.float32);j=int(c[-1].argmin())
    for i in range(h-1,-1,-1):
        m[i,j:]=1
        if i:a=max(0,j-1);j=a+int(c[i-1,a:j+2].argmin())
    return m
OS={'kot_tel2':(50,1.25),'kot_kosit':(48,1.2),'dvoe_kot':(42,1.15)}
def odin(im,al,e,rng,n=''):
    thr,lim=OS.get(n,(47,1.42))
    X,Y,rx,ry=e[:4];r=e[4] if len(e)>4 and e[4] else 0;top=e[5] if len(e)>5 and e[5] is not None else -1
    H,W=al.shape;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=xx-X,yy-Y;u=dx*np.cos(r)+dy*np.sin(r);v=-dx*np.sin(r)+dy*np.cos(r)
    d=np.sqrt((u/rx)**2+(v/ry)**2);pad=1+max(.10,13/rx);g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32);sat=im.max(2).astype(int)-im.min(2)
    M=((d<.95)&(v>(top*ry if top>-.9 else -9e9)))|((d<lim)&((cv2.GaussianBlur(g,(0,0),1.2)<thr)|((sat>80)&(d<1.2))))
    M=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));_,lb=cv2.connectedComponents(M);M=cv2.morphologyEx((lb==lb[int(Y+ry*.3),int(X)]).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)));M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(5+rx*.03)+1,)*2))>0
    x0,x1,y0,y1=[int(q) for q in (max(0,X-rx*2.6),min(W,X+rx*2.6),max(0,Y-ry*2.6),min(H,Y+ry*2.6))]
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32)
    kol=(d>pad+.04)&(d<pad+.55)&(al>250)&(g>44)&(g<128)&(np.abs(lab[...,1]-128)<13);med=np.median(lab[kol],0)
    ok=(al>250)&~M&(d>1.0)&(np.abs(lab-med).max(2)<30)&(g>36);sub=(slice(y0,y1),slice(x0,x1));okk=ok[sub].astype(np.float32);p=int(np.clip(rx*.42,26,60));o=p//3
    fr=cv2.boxFilter(okk,-1,(p,p),anchor=(0,0),borderType=cv2.BORDER_CONSTANT);fr[-p:]=0;fr[:,-p:]=0
    for t in (.995,.985,.96,.92,.85,.7):
        ys,xs=np.where(fr>=t)
        if len(ys)>60:break
    src=im[sub].astype(np.float32);k=rng.permutation(len(ys))[:260];C=np.stack([src[a:a+p,b:b+p] for a,b in zip(ys[k],xs[k])])
    C=C-C.mean((1,2),keepdims=True)*.85+C.mean((0,1,2))*.85
    my,mx=np.where(M);b0,b1,a0,a1=my.min()-4,my.max()+5,mx.min()-4,mx.max()+5;h,w=b1-b0,a1-a0;T=np.zeros((h+p,w+p,3),np.float32);F=np.zeros((h+p,w+p),bool);st=p-o
    for i in range(0,h,st):
        for j in range(0,w,st):
            Q=T[i:i+p,j:j+p];f=F[i:i+p,j:j+p]
            if f.any():E=(((C-Q)**2).sum(3)*f).sum((1,2));c=C[rng.choice(np.argsort(E)[:4])]
            else:c=C[rng.integers(len(C))]
            m=np.ones((p,p),np.float32);er=((c-Q)**2).sum(2)
            if j:m[:,:o]=np.minimum(m[:,:o],shov(er[:,:o]))
            if i:m[:o]=np.minimum(m[:o],shov(er[:o].T).T)
            m=np.where(f,cv2.GaussianBlur(m,(0,0),1.1),1)[...,None];T[i:i+p,j:j+p]=Q*(1-m)+c*m;F[i:i+p,j:j+p]=True
    T=T[:h,:w]
    # общий тон — от окружения: гладкая заливка внутрь глаза
    s=(slice(b0,b1),slice(a0,a1));pl=im[y0:y1,x0:x1].astype(np.float32);wt=ok[sub].astype(np.float32);sg=rx*.42;nz=cv2.GaussianBlur(wt,(0,0),sg)+1e-4;niz=cv2.GaussianBlur(pl*wt[...,None],(0,0),sg)/nz[...,None];niz=niz[b0-y0:b1-y0,a0-x0:a1-x0]
    T=T-cv2.GaussianBlur(T,(0,0),sg*.7)+niz
    m=cv2.GaussianBlur((cv2.erode(M.astype(np.uint8),np.ones((3,3)),iterations=2)).astype(np.float32),(0,0),2.6)[s][...,None];im[s]=np.clip(im[s]*(1-m)+T*m,0,255).astype(np.uint8);return len(ys),p
rows=[]
for n,G in P.items():
    if len(sys.argv)>1 and n not in sys.argv[1:]:continue
    I=cv2.imread(f'sloi/{n}.png',-1);al=I[...,3] if I.shape[2]==4 else np.full(I.shape[:2],255,np.uint8);im=I[...,:3].copy();rng=np.random.default_rng(5);inf=[]
    for e in G:inf.append(odin(im,al,e,rng,n))
    out=np.dstack([im,al]) if I.shape[2]==4 else im;cv2.imwrite(f'sloi/zv_{n}.png',out);print(n,inf)
    X=(G[0][0]+G[1][0])/2;Y=(G[0][1]+G[1][1])/2;R=max(abs(G[1][0]-G[0][0]),200)*1.15;c=[]
    for q in (I[...,:3],im):
        b=np.where(al[...,None]>127,q,255).astype(np.uint8);c.append(cv2.resize(cv2.warpAffine(b,np.float32([[1,0,R-X],[0,1,R*.72-Y]]),(int(2*R),int(1.44*R)),borderValue=(255,255,255)),(470,338),interpolation=cv2.INTER_AREA))
    rows.append(np.hstack(c))
while len(rows)%2:rows.append(np.full_like(rows[0],255))
cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]))
