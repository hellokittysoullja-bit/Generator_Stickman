import sys;sys.path.insert(0,'/home/user/Generator_Stickman/videos/L06_proba/v2')
import kraski as K,cv2,numpy as np
B='/home/user/Generator_Stickman/library/cat/originals/'
def na(i):a=i[...,3:]/255.;return (i[...,:3]*a+255*(1-a)).astype(np.uint8)
def lob(p):
    l=cv2.cvtColor(p.astype(np.float32)/255,cv2.COLOR_BGR2LAB);m=(l[...,0]>13)&(l[...,0]<62)&(np.hypot(l[...,1],l[...,2])<14);return [round(float(x)) for x in np.percentile(l[...,0][m],[10,50,90])]
rows=[]
for n,box in (('kot_skuka',(280,60,1080,560)),('kot_kosit',(280,230,1080,730)),('kot_tel1',(330,20,1010,445)),('kot_led',(500,60,1300,560))):
    i=K.chit(n);o,p=K.mekh(i);x0,y0,x1,y1=box;f=lambda q:cv2.resize(na(q)[y0:y1,x0:x1],(640,400),interpolation=cv2.INTER_AREA);print(n,p,'стало',lob(na(o)[y0:y1,x0:x1]))
    rows.append(np.hstack([f(i),f(o)]))
v=cv2.imread(B+'2026-12-10_owner_kot_noutbuk_stol_okno_3c3b4781.png')[290:690,390:1030];t=cv2.imread(B+'2026-12-10_owner_kot_noutbuk_telefon_3b886d30.png');t=cv2.resize(t[80:480,300:940],(640,400));u=cv2.resize(cv2.imread(B+'2026-12-26_owner_kot_boks_telefon_v2_d9b3e009.png')[200:600,400:1040],(640,400));s=cv2.imread(K.D+'v2/gen/shkaf.png')[240:640,520:1160]
for q in (v,t,u,s):print('его',lob(q))
cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.vstack([np.hstack([r,w]) for r,w in zip(rows,(v,t,u,s))]))
