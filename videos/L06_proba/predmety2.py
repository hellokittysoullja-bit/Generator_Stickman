# Окно с прозрачными стёклами, лицо енота в шкафу, крупный секундомер без стрелки, лицо кота «глазами телефона», лапа отдельно
import sys;sys.path.insert(0,'.')
import narezka as n,maski as M,predmety as P,numpy as np,cv2
from PIL import Image
C=n.C;im=M.im;sv=M.sv;poly=M.poly
def okno():
    a=im('stol')[60:1030,2380:3300];o=n.alfa(np.ascontiguousarray(a),True,[(290,260),(630,260),(290,640),(560,560),(495,790),(770,560),(770,780),(745,800),(590,684),(679,690),(630,738)]);sv(o,'okno');b=np.zeros((970,920,4),np.uint8);b[...,:3]=(40,60,120);b[...,3]=255;q=Image.fromarray(b);q.alpha_composite(Image.fromarray(o));q.save('/tmp/claude-0/s/462109446119/scratchpad/q.png')
def lico():
    a=np.asarray(Image.open(C+'shk_bez.png'))[250:1090,1180:2300];Image.fromarray(a).save(C+'enot_lico.png');b=im('glazami_telefona')[0:1250,900:2560];Image.fromarray(b).save(C+'kot_lico.png');print('лица',a.shape,b.shape)
def lapa():   # большая лапа отдельно: край — по белому, внутри шерсти — по контуру
    a=im('glazami_telefona');h,w=a.shape[:2];o=n.alfa(a,False);p=M.krug([(885,1882),(880,1700),(890,1560),(935,1440),(985,1350),(1010,1210),(1050,1060),(1080,950),(1170,860),(1310,830),(1470,870),(1560,960),(1640,1100),(1740,1230),(1850,1330),(1930,1440),(1975,1580),(1990,1720),(1970,1882),(1440,1890)],8)
    m=cv2.GaussianBlur(poly((h,w),p).astype(np.float32),(0,0),7)/255;o[...,3]=(o[...,3]*np.clip(m*1.5-.25,0,1)).astype(np.uint8);sv(np.ascontiguousarray(o[800:1882,860:2010]),'lapa_bol')
def sek():
    a=im('enot');x0,y0=126+420,219+1050;q=a[y0:y0+250,x0:x0+230];L=np.asarray(Image.fromarray(q).resize((460,500),Image.LANCZOS),np.float32);y=np.clip(n.U._waifu2x(q,n.U.session(),L),0,255).round().astype(np.uint8)
    A=np.asarray(Image.open(C+'sekundomer.png').resize((460,500),Image.LANCZOS))[...,3].copy();cx,cy=232,280;yy,xx=np.mgrid[:500,:460];r=np.hypot(xx-cx,yy-cy);print('циферблат',[tuple(int(v) for v in y[int(cy+k*np.sin(t)),int(cx+k*np.cos(t))]) for k,t in ((60,2.6),(90,2.2),(110,.6),(130,1.2),(150,1.2),(170,1.2))])
    d=y[(r>50)&(r<96)].astype(np.float32);d=d[(d.min(1)>200)];c=d.mean(0);k=np.clip((112-r)/6,0,1)[...,None];y=(y*(1-k)+c*P.fakt(500,460,(.004,.005,.008))[...,None]*k).clip(0,255).astype(np.uint8)
    cx,cy=239,286;ln=np.zeros((500,460),np.uint8);cv2.line(ln,(int(cx+96*.695),int(cy-96*.719)),(int(cx+143*.695),int(cy-143*.719)),255,17,cv2.LINE_AA);l=cv2.GaussianBlur(ln.astype(np.float32)/255,(0,0),1.5)[...,None];y=(y*(1-l)+c*l).astype(np.uint8)
    r=np.hypot(xx-cx,yy-cy);A=(np.clip(200-r,0,1)*255).astype(np.uint8);kn=M.krug([(352,138),(372,114),(366,92),(402,50),(422,52),(456,92),(452,110),(424,140),(404,134),(386,160)],5);o=np.dstack([y,A]);kr=poly((500,460),[(206,46),(272,46),(272,96),(206,96)])
    z=(kr>0)&(A<255);o[z,:3]=np.array([168,168,176]);o[...,3]=np.maximum(o[...,3],kr);b=poly((500,460),kn);z=(b>128)&(A<255);o[...,3]=np.maximum(o[...,3],np.where(r>196,b,0).astype(np.uint8))
    t=np.linspace(0,2*np.pi,90);o=M.tush(o,[(206,46),(272,46),(270,92),(208,92)],9);[M.tush(o,[(x,50),(x,88)],4,False) for x in (222,238,254)];o=M.tush(o,np.c_[cx+197*np.cos(t),cy+197*np.sin(t)],10);sv(o,'sek4')
if __name__=='__main__':
    for f in sys.argv[1:]:globals()[f]()
