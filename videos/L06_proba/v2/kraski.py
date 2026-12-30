# Цвета второй версии: шерсть угольная, дерево песочное, ткань пыльная — по замерам с картинок владельца. python3 v2/kraski.py [имя…]; из sloi/ и x2/ в v2/sloi/
import cv2,numpy as np,sys,os
D='/home/user/Generator_Stickman/videos/L06_proba/';O=D+'v2/sloi/';os.makedirs(O,exist_ok=True)
def chit(n):
    p=next(q for q in (D+'sloi/'+n+'.png',D+'x2/'+n+'.png',D+'gen/'+n+'.png') if os.path.exists(q));i=cv2.imread(p,-1);return i if i.shape[2]==4 else np.dstack([i,np.full(i.shape[:2],255,np.uint8)])
lab=lambda i:cv2.cvtColor(i[...,:3].astype(np.float32)/255,cv2.COLOR_BGR2LAB)
bgr=lambda l:(np.clip(cv2.cvtColor(l.astype(np.float32),cv2.COLOR_LAB2BGR),0,1)*255).round().astype(np.uint8)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pish(n,i):cv2.imwrite(O+n+'.png',i if i[...,3].min()<255 else i[...,:3],[cv2.IMWRITE_PNG_COMPRESSION,6])
# --- шерсть: медиана светлоты к 29,5 — лоб выходит 32–35, как у владельца (30–37), мазки контрастнее; тушь, зрачки, телефон и подушечки не трогаются
CEL=29.5
def mekh(i,bez=None,cel=CEL,g=1.3):
    l=lab(i);L,A,B=l[...,0],l[...,1],l[...,2];C=np.hypot(A,B);al=i[...,3]>200
    m=al&(C<12)&(L>22)&(L<63)
    if bez is not None:m&=~bez
    p10,p50,p90=np.percentile(L[m],[10,50,90]);k=min(g,9/max(p90-p50,1));x=[0,14,20,p10,p50,p90,p90+15,100];y=[0,12,15,max(17.5,cel-(p50-p10)*g),cel,cel+(p90-p50)*k,p90+15,100]
    y=np.maximum.accumulate(y);N=np.interp(L,x,y);w=(1-ss(C,13,24))*(i[...,3]>0)
    if bez is not None:w=w*(1-cv2.GaussianBlur(bez.astype(np.float32),(0,0),1.5))
    r=l.copy();r[...,0]=L+(N-L)*w;q=w*(1-ss(L,60,80));r[...,1]=A+(A*.45+.3-A)*q;r[...,2]=B+(B*.6+.2-B)*q
    # ушки внутри и подушечки — чуть спокойнее
    H=np.degrees(np.arctan2(B,A));e=ss(C,22,30)*ss(H,14,24)*(1-ss(H,58,66))*ss(L,45,55)*(1-w)
    if bez is not None:e=e*(1-bez)
    r[...,0]*=1-.06*e;r[...,1]*=1-.12*e;r[...,2]*=1-.10*e
    o=i.copy();o[...,:3]=bgr(r);return o,(round(float(p10)),round(float(p50)),round(float(p90)))
# --- ткань: коралл → пыльно-розовый (подушка владельца L59 C21 h28)
def tkan(i,reg=None,kc=.47,h=22,kl=.98,cmin=16):
    l=lab(i);L,A,B=l[...,0],l[...,1],l[...,2];C=np.hypot(A,B);H=np.degrees(np.arctan2(B,A));w=ss(C,cmin-6,cmin+4)*(1-ss(np.abs(H-34),20,34))
    if reg is not None:w=w*reg
    c=C*kc;a=np.radians(h+(H-34)*.5);r=l.copy();r[...,0]=L*(1-w+w*kl);r[...,1]=A*(1-w)+c*np.cos(a)*w;r[...,2]=B*(1-w)+c*np.sin(a)*w;o=i.copy();o[...,:3]=bgr(r);return o
# --- дерево: к песочному (L≈86, C≈15, h≈74); L поднимается кривой, тушь и волокна остаются
def derevo(i,cL,cC=15,h=74,reg=None,hh=(20,95),nizL=(0,18)):
    l=lab(i);L,A,B=l[...,0],l[...,1],l[...,2];C=np.hypot(A,B);H=np.degrees(np.arctan2(B,A));w=ss(C,4,10)*ss(H,hh[0],hh[0]+10)*(1-ss(H,hh[1]-8,hh[1]))
    if reg is not None:w=w*reg
    m=(w>.6)&(L>30)&(i[...,3]>200);p50=np.median(L[m]);c50=np.median(C[m]);N=np.interp(L,[0,nizL[1],p50*.62,p50,min(p50+12,97),100],[0,nizL[1],cL*.66,cL,min(cL+8,97.5),100]);r=l.copy();a=np.radians(h);c=C*cC/c50
    r[...,0]=L+(N-L)*w;r[...,1]=A*(1-w)+c*np.cos(a)*w;r[...,2]=B*(1-w)+c*np.sin(a)*w;o=i.copy();o[...,:3]=bgr(r);return o
def pryam(i,*R):
    m=np.zeros(i.shape[:2],bool)
    for x0,y0,x1,y1 in R:m[y0:y1,x0:x1]=1
    return m
if __name__=='__main__':
    i=chit('kot_skuka');o,p=mekh(i);print(p)
