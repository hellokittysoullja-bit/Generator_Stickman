# Все коты пробы: угольная шерсть, старая красная табуретка снята. python3 v2/figury.py [имя…]
import cv2,numpy as np,sys
sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2');import kraski as K
TAB={'kot_tel1':(935,1000),'kot_tel2':(985,1055),'kot_otdyh':(1070,1140),'dvoe_kot':(1180,1240),'kot_lapa':(1165,1235)}   # откуда искать сиденье; где точно ткань
TELF={'kot_tel1':[(590,580,820,930)],'kot_tel2':[(430,640,680,960)]}
# обрывки линии сиденья, которые кодом не отличить от туши кота: (x0,y0,x1,y1)
SOR={'kot_tel1':[(925,962,946,984)],'kot_tel2':[(899,1016,930,1115)],'kot_otdyh':[(86,1086,109,1114)],'dvoe_kot':[(250,1162,313,1202),(923,1188,970,1228)]}
def tel_maska(i,R):
    l=K.lab(i);C=np.hypot(l[...,1],l[...,2]);m=np.zeros(i.shape[:2],np.uint8)
    for x0,y0,x1,y1 in R:
        # корпус телефона: ровный серый без штрихов меха — самое большое гладкое пятно
        z=l[y0:y1,x0:x1,0];s=(cv2.GaussianBlur(np.abs(z-cv2.GaussianBlur(z,(0,0),3)),(0,0),4)<2.2)&(z>45)&(C[y0:y1,x0:x1]<7);s=cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9)));_,lb,st,_=cv2.connectedComponentsWithStats(s)
        if len(st)>1:
            k=1+st[1:,4].argmax();h,_=cv2.findContours((lb==k).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.fillPoly(m[y0:y1,x0:x1],[cv2.convexHull(np.vstack(h))],1)
    return cv2.dilate(m,np.ones((9,9)))>0
def bez_tab(i,y0,yt):
    l=K.lab(i);L,A,B=l[...,0],l[...,1],l[...,2];C=np.hypot(A,B);H=np.degrees(np.arctan2(B,A));al=i[...,3]>60;h,w=L.shape;yy=np.mgrid[0:h,0:w][0]
    niz=yy>y0;tk=(al&niz&(C>20)&(H>8)&(H<43)&(L>28));tk=cv2.morphologyEx(tk.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)));_,lb,st,_=cv2.connectedComponentsWithStats(tk);S=np.zeros((h,w),bool)
    for k in range(1,len(st)):
        if st[k,4]>1500 and st[k,1]+st[k,3]>yt:S|=lb==k
    ys,xs=np.where(S);der=al&(yy>yt)&(C>7)&(H>48)&(H<95)&(L>35);der=cv2.morphologyEx(der.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)));_,lb,st,_=cv2.connectedComponentsWithStats(der)
    for k in range(1,len(st)):
        if st[k,4]>1500 and st[k,1]>yt-10:S|=lb==k
    S=cv2.morphologyEx(S.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))>0
    kot=al&~S&(L>17)&(L<80)&(C<16);kot=cv2.morphologyEx(kot.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));_,lb,st,_=cv2.connectedComponentsWithStats(kot);kot=np.zeros((h,w),bool)
    for k in range(1,len(st)):
        if st[k,4]>900 and st[k,1]<yt-15:kot|=lb==k
    pod=al&(yy<yt+60)&(H>42)&(H<62)&(C>22)&~S;kot|=pod
    # тушь между котом и сиденьем — коту; край сиденья — долой
    dk=cv2.distanceTransform((~kot).astype(np.uint8),cv2.DIST_L2,5);ds=cv2.distanceTransform((~S).astype(np.uint8),cv2.DIST_L2,5);keep=(yy<=y0)|(kot)|((dk<13)&~S&((L<40)|(ds>dk)))
    keep=cv2.morphologyEx(keep.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)));_,lb,st,_=cv2.connectedComponentsWithStats(keep);keep=lb==(1+st[1:,4].argmax())
    lish=al&niz&(C>12)&((H<41)|(H>66))&(H>-20)&(L>30)&~cv2.dilate(pod.astype(np.uint8),np.ones((7,7))).astype(bool);keep=keep.astype(bool)&~cv2.dilate(lish.astype(np.uint8),np.ones((3,3))).astype(bool)
    # тонкие дужки от края сиденья — долой: остаётся только то, что держится на толстом
    t=cv2.morphologyEx(keep.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)));t=cv2.dilate(t,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))>0;keep=keep&(t|(yy<y0-60));_,lb,st,_=cv2.connectedComponentsWithStats(keep.astype(np.uint8));keep=lb==(1+st[1:,4].argmax())
    a=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.1);a=np.clip((a-.35)/.4,0,1);o=i.copy();o[...,3]=np.where(yy<=y0-2,i[...,3],np.minimum(i[...,3],a*255)).round().astype(np.uint8)
    # нижний край обведён тушью: где кот сидел на ткани, своей линии не было
    d=cv2.distanceTransform(np.pad(keep.astype(np.uint8),1)[:,:],cv2.DIST_L2,5)[1:-1,1:-1];k=np.clip((8.2-d)/2.2,0,1)*np.clip((yy-(y0-14))/14.,0,1)*keep;k=k[...,None]*.96;o[...,:3]=(o[...,:3]*(1-k)+np.array([27,22,26])*k).round().astype(np.uint8)
    xs=np.where(o[...,3].max(0)>30)[0];ys=np.where((o[...,3]>30).sum(1)>8)[0];return o,int(ys.max())
if __name__=='__main__':
    L=sys.argv[1:] or ['kot_spina','kot_skuka','kot_kosit','kot_tel1','kot_tel2','kot_led','kot_dumaet','kot_plechi','kot_otdyh','dvoe_kot','golova_kota','lapa_kota','lapa_bol','kot_lico','glazami_telefona','shk_kot'];R=[]
    for n in L:
        i=K.chit(n);b=tel_maska(i,TELF[n]) if n in TELF else None;o,p=K.mekh(i,b);niz=None
        if n in TAB:o,niz=bez_tab(o,*TAB[n])
        for x0,y0,x1,y1 in SOR.get(n,[]):o[y0:y1,x0:x1,3]=0
        K.pish(n,o);print(n,'шерсть было',p,'низ',niz,flush=True)
        z=o.copy();q=z[...,3:]/255.;fon=np.array([205,222,205]);v=(z[...,:3]*q+fon*(1-q)).astype(np.uint8);s=min(472/v.shape[1],400/v.shape[0]);v=cv2.resize(v,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);t=np.full((404,478,3),205,np.uint8);t[:v.shape[0],:v.shape[1]]=v;cv2.putText(t,n,(4,396),0,.5,(0,0,200),1);R.append(t)
    while len(R)%4:R.append(np.full_like(R[0],205))
    cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.vstack([np.hstack(R[k:k+4]) for k in range(0,len(R),4)]))
