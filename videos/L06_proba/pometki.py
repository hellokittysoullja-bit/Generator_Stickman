# Рукописные пометки канала L (scripts/writeon.py) -> картинка «когда какой пиксель написан»: R = номер кадра, A = нажим
import sys,json;sys.path.insert(0,'/home/user/Generator_Stickman/scripts')
import writeon as w,numpy as np
from PIL import Image
P={'chasy':('6 часов 37 минут',118),'sek15':('15 секунд',120)};inf={}
for k,(txt,sz) in P.items():
    W,H=1500,420;L=w.layout(txt,sz,W,H,W/2,H/2,seed=4,max_w=W*.95);ev,T=w.plan(L,30);I=w.Ink(L,ev,H,W);n=int(T*30)+4;tm=np.full((H,W),255,np.uint8);full=None
    for f in range(n):
        I.advance(f/30);a=I.alpha();z=(tm==255)&(a>.12);tm[z]=f
    for _ in range(3):I.advance(T+1)
    a=I.alpha();ys,xs=np.nonzero(a>.02);y0,y1,x0,x1=max(0,ys.min()-4),ys.max()+5,max(0,xs.min()-4),xs.max()+5;tm=np.minimum(tm,n);o=np.dstack([tm,tm*0,tm*0,(a*255).astype(np.uint8)])[y0:y1,x0:x1];o=np.dstack([o[...,0],o[...,3]]);Image.fromarray(o,'LA').save('sloi/pom_%s.png'%k);inf[k]=dict(w=int(x1-x0),h=int(y1-y0),n=n,sec=round(T,2));print(k,inf[k])
json.dump(inf,open('sloi/pometki.json','w'))
