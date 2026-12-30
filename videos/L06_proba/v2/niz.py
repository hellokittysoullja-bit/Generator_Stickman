import cv2,numpy as np
O='/home/user/Generator_Stickman/videos/L06_proba/v2/sloi/';R=[]
for n,b in (('kot_tel1',(250,820,1010,1120)),('kot_tel2',(240,870,960,1170)),('kot_otdyh',(60,900,900,1230)),('dvoe_kot',(260,1000,1000,1290))):
    z=cv2.imread(O+n+'.png',-1);q=z[...,3:]/255.;v=(z[...,:3]*q+np.array([205,222,205])*(1-q)).astype(np.uint8)[b[1]:b[3],b[0]:b[2]];R.append(cv2.resize(v,(950,int(950*v.shape[0]/v.shape[1])))[:380])
h=min(r.shape[0] for r in R);cv2.imwrite('/tmp/claude-0/s/462109446119/scratchpad/q.png',np.vstack([np.hstack([R[0][:h],R[1][:h]]),np.hstack([R[2][:h],R[3][:h]])]))
