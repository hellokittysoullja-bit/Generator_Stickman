# длинная лапа для вида сверху (рукав уходит за край кадра) и шкаф изнутри с комнатой в проёме
import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2');import kraski as K
O=K.O;i=cv2.imread(O+'lapa_kota.png',-1);h,w=i.shape[:2];a,b=820,1128;k=i[a:b];kus=[i[:b]]
for n in range(4):kus.append((k[::-1] if n%2==0 else k))
d=np.concatenate(kus,0);cv2.imwrite(O+'lapa_dl.png',d);print('лапа',i.shape,'->',d.shape)
r=cv2.imread(O+'shk_ram.png');r=r[...,:3];H,W=r.shape[:2];l=K.lab(r);bel=((l[...,0]>96.5)&(np.hypot(l[...,1],l[...,2])<4)).astype(np.uint8);bel[:100]=0;bel[1660:]=0;bel=cv2.morphologyEx(bel,cv2.MORPH_CLOSE,np.ones((9,9)));_,lb,s,_=cv2.connectedComponentsWithStats(bel);m=(lb==1+s[1:,4].argmax()).astype(np.uint8);hh,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);m=np.zeros_like(m);cv2.drawContours(m,hh,-1,1,-1);x,y,ww,hh_,_=cv2.connectedComponentsWithStats(m)[2][1];print('проём',x,y,ww,hh_)
f=cv2.imread(O+'komn_bk.png').astype(np.float32);f[525:1000,1311:2015]=np.where(f[525:1000,1311:2015]>235,np.float32([246,240,232]),f[525:1000,1311:2015]);S=.86;M=np.float32([[S,0,1680-1672*S],[0,S,1660-1790*S]]);g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
mm=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))).astype(np.float32),(0,0),1)[...,None];o=r*(1-mm)+(g*r/255.)*mm;cv2.imwrite(O+'shk_ram2.png',o.clip(0,255).round().astype(np.uint8))
q=cv2.resize(o.clip(0,255).astype(np.uint8),(1280,720),interpolation=cv2.INTER_AREA);v=d[...,3:]/255.;p=(d[...,:3]*v+np.array([200,220,235])*(1-v)).astype(np.uint8);p=cv2.resize(p,None,fx=720/p.shape[0],fy=720/p.shape[0],interpolation=cv2.INTER_AREA);cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.hstack([q,p]))
