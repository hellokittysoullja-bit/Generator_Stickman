import sys,os,numpy as np,cv2
from scipy import ndimage as nd
S='/tmp/claude-0/s/462109446119/scratchpad/m01/'
def cut(n,parts,grid=None):
    im=cv2.imread(S+f'pic/{n}.png').astype(np.float32);h,w=im.shape[:2]
    bgc=np.median(np.concatenate([im[:12].reshape(-1,3),im[:,:12].reshape(-1,3),im[:,-12:].reshape(-1,3)]),0)
    d=np.abs(im-bgc).max(2);like=d<16
    lab,k=nd.label(like);sz=nd.sum(like,lab,range(1,k+1));edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))
    bgm=np.zeros((h,w),bool)
    sm=cv2.GaussianBlur(d,(0,0),2)
    for i in range(1,k+1):
        if i in edge or (sz[i-1]>250 and np.median(d[lab==i])<7):bgm|=lab==i
    fg=~bgm
    lab,k=nd.label(nd.binary_dilation(fg,iterations=4));sz=nd.sum(fg,lab,range(1,k+1));keep=[i+1 for i in range(k) if sz[i]>1200]
    # мягкий край: у границы — доля чернил
    near=nd.binary_dilation(bgm,iterations=2)&fg;a=fg.astype(np.float32)
    lum=im.mean(2);a[near]=np.clip((bgc.mean()-lum[near])/(bgc.mean()-30),0,1)
    rgb=im.copy();rgb[near]=np.minimum(rgb[near],40)
    fo=nd.find_objects(lab);box=[(fo[i-1],i) for i in keep]
    if grid:
        gx,gy=grid;cells={}
        for (sy,sx),i in box:
            c=(int(((sy.start+sy.stop)/2)/(h/gy)),int(((sx.start+sx.stop)/2)/(w/gx)));cells.setdefault(c,[]).append(i)
        items=[cells.get((y,x),[]) for y in range(gy) for x in range(gx)]
    else: items=[keep]
    for j,ids in enumerate(items):
        if not ids:print('ПУСТО',n,j);continue
        m=np.isin(lab,ids);A=a*m;ys,xs=np.where(A>.05);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        o=np.dstack([rgb,A*255]).clip(0,255).astype(np.uint8)[y0:y1,x0:x1]
        cv2.imwrite(S+(f'cut/{n}_{j}.png' if grid else f'cut/{n}.png'),o)
    print(n,len(keep))
for n in sys.argv[1:]:
    cut(n,None,(3,1) if n[0]=='p' and n[1].isdigit() else (4,2) if n[0]=='i' and n[1].isdigit() else None)
