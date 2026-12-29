# где картинка почти стоит: по планам. stoit.py файл story_dir(node печатает времена)
import subprocess,numpy as np,sys,json
f=sys.argv[1];ts=json.loads(sys.argv[2])
r=subprocess.run(['ffmpeg','-v','error','-i',f,'-an','-vf','fps=5,scale=160:90,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,90,160).astype(np.int16);d=(np.abs(np.diff(a,axis=0))>12).mean((1,2))*100
o=[]
for i,t in enumerate(ts):
    e=ts[i+1] if i+1<len(ts) else len(a)/5;q=d[int(t*5)+1:int(e*5)-1];o.append(((q<1).sum()/5,t,round(e-t,1)))
for x in sorted(o)[::-1][:26]:print(*x)
