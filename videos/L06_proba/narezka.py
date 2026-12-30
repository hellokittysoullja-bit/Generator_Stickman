# Вырезка фигур с листов: белый лист → прозрачность, контур тушью остаётся, тень на полу убирается. python3 narezka.py [имя…]
import sys,os,json,subprocess
R='/home/user/Generator_Stickman';sys.path.insert(0,R+'/scripts');os.environ.setdefault('UPSCALE_THREADS','2')
import numpy as np,cv2
from PIL import Image
import upscale as U
D=R+'/videos/L06_proba/';G=D+'gen/';X=D+'x2/';C=D+'sloi/';[os.makedirs(p,exist_ok=True) for p in (X,C)]
def x2(k):
    o=X+k+'.png'
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(G+k+'.png'):
        a=np.asarray(Image.open(G+k+'.png').convert('RGB'));h,w=a.shape[:2];L=np.asarray(Image.fromarray(a).resize((w*2,h*2),Image.LANCZOS),np.float32)
        Image.fromarray(np.clip(U._waifu2x(a,U.session(),L),0,255).round().astype(np.uint8)).save(o)
    return np.asarray(Image.open(o).convert('RGB'))
def alfa(a,ten=True,dyrki=(),shchel=0):
    """a — RGB на белом. Фон — светлое, связанное с краем листа (и дырки по точкам); тень — светлое бесцветное пятно, тоже фон."""
    f=a.astype(np.float32);mn=f.min(2);sat=f.max(2)-mn
    svet=((mn>232)|((mn>150)&(sat<34)&ten&(cv2.GaussianBlur(f.mean(2),(0,0),2)>172))).astype(np.uint8)
    vse=svet.copy()
    if shchel:svet=svet&(1-cv2.dilate((mn<120).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*shchel+1,)*2)))   # узкие щели в контуре закрыты: белый мех не утекает в фон
    pad=np.pad(svet,2,constant_values=1);m=np.zeros((pad.shape[0]+2,pad.shape[1]+2),np.uint8);cv2.floodFill(pad,m,(0,0),2)
    for x,y in dyrki:
        if pad[y+2,x+2]==1:cv2.floodFill(pad,m,(x+2,y+2),2)
    fon=(pad==2)[2:-2,2:-2]
    if shchel:
        q=fon.astype(np.uint8)
        for _ in range(shchel+1):q=cv2.dilate(q,np.ones((3,3),np.uint8))&vse
        fon=q.astype(bool)
    obj=~fon
    n,lab,st,_=cv2.connectedComponentsWithStats(obj.astype(np.uint8),8)
    for i in range(1,n):
        if st[i,4]<160:obj[lab==i]=False
    # край: у границы прозрачность — по темноте (тушь на белом), цвет края — тушь, чтобы белой каймы не было
    d=cv2.distanceTransform(obj.astype(np.uint8),cv2.DIST_L2,5);do=cv2.distanceTransform((~obj).astype(np.uint8),cv2.DIST_L2,5)
    A=np.where(obj,1.0,0.0).astype(np.float32);kr=(d<=3.2)&(do<=2.2);lum=f.mean(2);t=np.clip((250-lum)/(250-70),0,1);A[kr]=t[kr];A[(~obj)&~kr]=0
    rgb=f.copy();q=kr&(A>0.02)&(A<.995);rgb[q]=np.clip((f[q]-255*(1-A[q])[:,None])/A[q][:,None],0,255)
    return np.dstack([rgb,A*255]).round().astype(np.uint8)
def kuski(o,minpl=9000):
    n,lab,st,_=cv2.connectedComponentsWithStats((cv2.dilate((o[...,3]>20).astype(np.uint8),np.ones((9,9),np.uint8))),8)
    B=[(st[i,0],st[i,1],st[i,2],st[i,3],i) for i in range(1,n) if st[i,4]>minpl];B.sort();return B,lab
if __name__=='__main__':
    J=json.load(open(D+'narezka.json'));inf=json.load(open(C+'inf.json')) if os.path.exists(C+'inf.json') else {}
    for k in sys.argv[1:] or J:
        z=J[k];a=x2(k)
        o=alfa(a,z.get('ten',True),z.get('dyrki',()),z.get('shchel',0));B,lab=kuski(o,z.get('min',9000));print(k,a.shape,[b[:4] for b in B])
        for (x,y,w,h,i),n in zip(B,z['imena']):
            q=o[y:y+h,x:x+w].copy();q[...,3][lab[y:y+h,x:x+w]!=i]=0;Image.fromarray(q).save(C+n+'.png');inf[n]=[int(x),int(y),int(w),int(h)]
    json.dump(inf,open(C+'inf.json','w'))
