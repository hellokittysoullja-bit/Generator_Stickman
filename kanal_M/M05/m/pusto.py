import subprocess,numpy as np,sys
w,h=320,180
r=subprocess.run(['ffmpeg','-v','error','-i','M05_final.mp4','-vf',f'fps=15,scale={w}:{h},format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,h,w).astype(int);a=a.copy();a[:,:24,:50]=a[:,30:31,:50]
d=(np.abs(np.diff(a,axis=2))>22).sum((1,2));run=None
for i,x in enumerate(list(d)+[9999]):
  if x<60:
    if run is None:run=i
  elif run is not None:
    if i-run>=3:print('пусто %.2f–%.2f'%(run/15,i/15))
    run=None
