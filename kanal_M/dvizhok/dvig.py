# движение по планам: dvig.py M10 файл — доля изменившихся пикселей в секунду, планы по возрастанию
import sys,subprocess,json,numpy as np
m,f=sys.argv[1:3];B='/home/user/library_M/'
ts=json.loads(subprocess.run(['node','-e',"const {X,END}=require(process.env.MD+'/story.js');console.log(JSON.stringify(X.map((x,i)=>[x.t,(X[i+1]||{t:END}).t])))"],capture_output=True,text=True,cwd=B+'dvizhok',env={**__import__('os').environ,'MD':B+m+'/m'}).stdout.strip().split('\n')[-1])
w,h=320,180;p=subprocess.Popen(['ffmpeg','-v','error','-i',B+m+'/'+f,'-vf',f'fps=10,scale={w}:{h},format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
pr=None;d=[]
while 1:
    b=p.stdout.read(w*h)
    if len(b)<w*h:break
    a=np.frombuffer(b,np.uint8).astype(np.int16);d.append(0 if pr is None else float((abs(a-pr)>14).mean()*100));pr=a
R=[]
for a,b in ts:
    q=d[int(a*10)+5:int(b*10)-1]
    if not q:continue
    run=best=0
    for v in q:
        run=run+1 if v<.25 else 0;best=max(best,run)
    R.append((best/10,round(float(np.mean(q)),2),a,round(b-a,1)))
R.sort(reverse=True)
print(m,'планов',len(ts),'средний',round(sum(b-a for a,b in ts)/len(ts),2),'| тихо сек, движение, начало, длина')
for r in R[:26]:print(*r)
