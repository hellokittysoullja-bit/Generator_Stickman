# Столешница сверху, полотенце, шкаф изнутри, лампа в кадре «глазами телефона» — в цвета владельца. python3 v2/veschi.py
import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2');import kraski as K
def st(n,i,box):
    x0,y0,x1,y1=box;l=K.lab(i[y0:y1,x0:x1]);C=np.hypot(l[...,1],l[...,2]);H=np.degrees(np.arctan2(l[...,2],l[...,1]));m=l[...,0]>40;print(n,'L',round(float(np.median(l[...,0][m])),1),'C',round(float(np.median(C[m])),1),'h',round(float(np.median(H[m])),1))
S=cv2.imread(K.D+'v2/x2/shkaf.png');st('полотенце в новом шкафу',S,(2150,1450,2200,1600));st('дерево нового шкафа',S,(100,400,440,800));st('стол комнаты',cv2.imread(K.O+'komn.png'),(2500,1050,2900,1120))
if __name__=='__main__':
    out={}
    for n,cL in (('stol_sverhu',89.5),('stol_sv_ch',89.5)):
        i=K.chit(n);l=K.lab(i);C=np.hypot(l[...,1],l[...,2]);H=np.degrees(np.arctan2(l[...,2],l[...,1]));w=((C>12)&(H>62)&(H<84)&(l[...,0]>70)).astype(np.uint8);w=cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((5,5)));_,lb,s,_=cv2.connectedComponentsWithStats(w);w=(lb==1+s[1:,4].argmax()).astype(np.uint8);w=cv2.morphologyEx(w,cv2.MORPH_CLOSE,np.ones((25,25)))   # только сама столешница: печенье и карандаш остаются
        r=cv2.GaussianBlur(w.astype(np.float32),(0,0),2);o=K.derevo(i,cL,16.5,76,reg=r,hh=(40,100));K.pish(n,o);out[n]=o;st(n,o,(1900,900,3200,1800))
    for n in ('pol_l','pol_s','pol_r','shk_svertok'):o=K.tkan(K.chit(n),kc=.46,h=20,kl=.97,cmin=14);K.pish(n,o);out[n]=o
    o=K.derevo(K.chit('shk_ram'),84,13.5,73,hh=(18,97));K.pish('shk_ram',o);out['shk_ram']=o
    o=K.derevo(K.chit('dver_vn'),85,14,73);K.pish('dver_vn',o);out['dver_vn']=o
    R=[]
    for n,o in out.items():
        q=o[...,3:]/255.;v=(o[...,:3]*q+np.array([205,222,205])*(1-q)).astype(np.uint8);s=min(636/v.shape[1],358/v.shape[0]);v=cv2.resize(v,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);t=np.full((362,640,3),205,np.uint8);t[:v.shape[0],:v.shape[1]]=v;cv2.putText(t,n,(4,354),0,.5,(0,0,200),1);R.append(t)
    while len(R)%3:R.append(np.full_like(R[0],205))
    cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.vstack([np.hstack(R[k:k+3]) for k in range(0,len(R),3)]))
