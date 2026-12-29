# старый звук против нового на одной папке: python3 proverka.py <папка>  (стемы в памяти, папка ролика не трогается)
import sys,re,subprocess;sys.path.insert(0,'/home/user/library_M/dvizhok');import audio2 as a;from audio2 import *
P=sys.argv[1];src=open('/home/user/library_M/dvizhok/audio.py').read();src=src[:src.index('st=m+(voice')];src=src.replace("open(S+'s.json')","open('/home/user/library_M/M11/m/s.json')");sys.argv=['x',P];O={};exec(compile(src,'audio.py','exec'),O)
N_={};a.sobrat(P,N_);go=N_['golos'][:,0];go_o=O['voice'];VK=N_['VK'];kv_=ogib(kw(go),.05);on=kv_>VK*.35
def otn(v,r,nm_):
    f=lambda x,b:x if b is None else fil(x,*b)
    for b,im in((None,'по слуху'),((1000,4000),'1–4 кГц ')):
        e=ogib(f(kw(v) if b is None else v,b),.05);q=ogib(f(kw(r) if b is None else r,b),.05);d=D(e/q)[on][::480];print(f'  {nm_} {im}: голос громче остального — середина {np.median(d):.1f} дБ, худшие 10 % {np.percentile(d,10):.1f}, худший 1 % {np.percentile(d,1):.1f}')
print('РАЗБОРЧИВОСТЬ');otn(go_o,O['m']+O['fx'][:,None],'было ');otn(go,N_['muzyka']+N_['fon']+N_['zvuki'],'стало')
m=D(ogib(kw(N_['muzyka']),.2)/VK)[::4800];pr=N_['pr'][::4800];print('МУЗЫКА к голосу: под словами %.1f, в паузах %.1f дБ; было %.1f всегда'%(np.median(m[pr>.95]),np.median(m[(pr<.3)&(m>-40)]),D(np.sqrt(np.mean(kw(O['m'])**2))/VK)))
if N_['fon'].any():f=D(ogib(kw(N_['fon']),.2)/VK)[::4800];print('ФОН к голосу: под словами %.1f, в паузах %.1f'%(np.median(f[(pr>.95)&(f>-80)]),np.median(f[(pr<.3)&(f>-80)])))
e=ogib(kw(N_['zvuki']),.05);print('ЗВУКИ: самый громкий миг %.1f дБ к голосу (в %.1f с); было %.1f'%(D(e.max()/VK),e.argmax()/SR,D(ogib(kw(O['fx']),.05).max()/VK)));T=N_
def shch(x,t0,w=.35):                                        # щелчок = скачок второй разности против соседей
    d=np.abs(np.diff(x,2,axis=0)).max(1);i=int(max(0,t0-w)*SR);z=d[i:int((t0+w)*SR)];b=np.r_[d[max(0,i-SR):i],d[int((t0+w)*SR):int((t0+w)*SR)+SR]];return z.max()/(np.percentile(b,99.9)+1e-9)
S=P+'/m/';L=[('фон',N_['fon'],q[0]) for q in jz(S+'fon.json',[])]+[('музыка',N_['muzyka'],z) for q in jz(S+'tishina.json',[]) for z in q[:2]]
print('СТЫКИ (скачок против обычного рядом, >3 подозрительно):',' '.join(f'{n}{z}:{shch(x,z):.1f}' for n,x,z in L if z>.5))
for ev in jz(S+'s.json',[]):
    if ev['k'].startswith('uda'):T0=ev['t'];ost=N_['muzyka']+N_['fon'];f=lambda p,q:D(np.sqrt((ost[int((T0+p)*SR):int((T0+q)*SR)]**2).mean()));print(f"УДАР {T0}: музыка+фон за 0,6 с до {f(-.7,-.3):.0f} дБ, перед самым ударом {f(-.12,-.01):.0f}, через 0,6 с {f(.6,.9):.0f}")
