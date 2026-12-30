import sys,os
sys.path.insert(0,'.');import narezka as n,numpy as np,cv2
from PIL import Image
a=np.asarray(Image.open(n.R+'/library/cat/originals/2026-12-26_gen_cx_gpt-image-2_5_5ef29271.png').convert('RGB'))[205:410,170:330]
h,w=a.shape[:2];L=np.asarray(Image.fromarray(a).resize((w*2,h*2),Image.LANCZOS),np.float32);b=np.clip(n.U._waifu2x(a,n.U.session(),L),0,255).round().astype(np.uint8)
hsv=cv2.cvtColor(b,cv2.COLOR_RGB2HSV).astype(int);f=((hsv[...,0]<=32)&(hsv[...,1]>95)&(hsv[...,2]>140)).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
k,lab,st,_=cv2.connectedComponentsWithStats(f,8);i=1+int(np.argmax(st[1:,4]));f=(lab==i).astype(np.uint8);print(st[i]);Image.fromarray(b).save('/tmp/claude-0/s/462109446119/scratchpad/og.png')
b=b.copy();b[393:]=255;o=n.alfa(b,False);B,lab=n.kuski(o,3000);x,y,w,h,i=B[0];q=o[y:y+h,x:x+w].copy();q[...,3][lab[y:y+h,x:x+w]!=i]=0;Image.fromarray(q).save('sloi/ogon.png');print('огонёк',q.shape)
