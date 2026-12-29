# Гитара для пробы: в наборе audio2.py струн нет, поэтому щипок струны считаем здесь (Карплус — Стронг) и подмешиваем в готовый ролик.
# python3 gitara.py вход.mp4 выход.mp4 сдвиг_сек
import sys,subprocess,wave,numpy as np
SR=48000;rng=np.random.default_rng(7)
def shchip(f,d=1.4,zat=.996,yark=.5,izg=0):
    n=int(SR/f);b=rng.uniform(-1,1,n)
    for _ in range(int((1-yark)*8)+1):b=.5*(b+np.roll(b,1))
    N=int(d*SR);y=np.zeros(N+n+1);y[:n]=b-b.mean()
    for i in range(n,N,n-1):   # кусками по периоду
        e=min(i+n-1,N);a=y[i-n:e-n];c=y[i-n+1:e-n+1];y[i:e]=zat*.5*(a+c)
    y=y[:N]*np.exp(-np.arange(N)/SR*1.5)
    if izg:
        q=np.cumsum(1+izg*np.arange(N)/N);y=np.interp(np.minimum(q,N-1),np.arange(N),y)
    return y/(abs(y).max()+1e-9)
NT=lambda m:440*2**((m-69)/12)
AK=dict(C=[48,52,55,60,64],Am=[45,52,57,60,64],F=[41,48,53,57,60],G=[43,47,50,55,67],E=[40,47,52,56,59,64],add=[60,64,67,74],fals=[41,48,54,59,61,66],fals2=[52,53,58],gluh=[40,45,50])
def udar(a,niz=1,dt=.011,**o):
    L=[shchip(NT(m)*(1+rng.normal(0,.0015)),**o) for m in (AK[a] if niz else AK[a][::-1])]
    y=np.zeros(int(2.2*SR))
    for i,x in enumerate(L):k=int(i*dt*SR);y[k:k+len(x)]+=x[:len(y)-k]
    return y/(abs(y).max()+1e-9)
S=[(36.35,'C',-27,{}),(36.75,'G',-25,{}),(37.12,'Am',-22,{}),(37.5,'F',-19,{}),(37.88,'C',-19,{}),(38.2,'G',-20,{}),
(41.42,'C',-11,dict(d=1.8)),(42.09,'Am',-16,{}),(42.31,'F',-16,{}),(42.52,'C',-20,{}),(42.74,'G',-20,{}),(42.96,'Am',-20,{}),(43.18,'F',-19,{}),(43.72,'E',-20,{}),(44.3,'G',-19,{}),(44.8,'C',-15,dict(d=1.8)),
(45.95,'fals2',-23,{}),(47.98,'fals',-13,dict(yark=.9)),(51.02,'fals2',-20,{}),(53.0,'C',-21,{}),(53.45,'F',-21,{}),(53.98,'G',-20,{}),(54.3,'Am',-24,{}),(54.76,'F',-23,{}),(55.1,'G',-20,{}),(55.47,'C',-17,{}),
(56.86,'gluh',-20,dict(zat=.95)),(57.34,'fals2',-20,dict(yark=.9)),(57.62,'fals2',-20,dict(yark=.9)),(58.0,'fals',-16,dict(zat=.985)),(59.22,'fals',-18,dict(zat=.98)),
(59.6,'gluh',-22,dict(zat=.97)),(60.1,'gluh',-23,dict(zat=.97)),(60.58,'gluh',-24,dict(zat=.97)),(61.02,'gluh',-25,dict(zat=.97)),(61.42,'gluh',-26,dict(zat=.97)),(68.36,'fals',-23,dict(zat=.985)),(72.4,'add',-16,dict(d=1.8)),(73.14,'C',-18,dict(d=1.8))]
vh,vyh,sd=sys.argv[1],sys.argv[2],float(sys.argv[3])
r=subprocess.run(['ffmpeg','-v','error','-i',vh,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
x=np.frombuffer(r,np.float32).reshape(-1,2).copy();g=np.zeros(len(x)+3*SR)
if len(x)<SR:sys.exit("нет звука на входе")
for t,a,db,o in S:
    y=udar(a,niz=int(t*10)%2==0,**o)*10**(db/20);k=int((t-sd)*SR);g[k:k+len(y)]+=y
# лопнула струна
y=shchip(880,.5,yark=1,izg=-.5)*.16;k=int((46.94-sd)*SR);g[k:k+len(y)]+=y
g=g[:len(x)];x+=g[:,None]*np.array([.95,1.]);pk=abs(x).max();lim=10**(-1.5/20)
if pk>lim:x=np.where(abs(x)>lim*.8,np.sign(x)*(lim*.8+(lim*.2)*np.tanh((abs(x)-lim*.8)/(lim*.2))),x)
p=subprocess.run(['ffmpeg','-v','error','-y','-i',vh,'-f','f32le','-ac','2','-ar',str(SR),'-i','-','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',vyh],input=x.astype(np.float32).tobytes());print('гитара',len(S)+1,'ударов, пик до',round(20*np.log10(pk),1),'дБ');sys.exit(p.returncode)
