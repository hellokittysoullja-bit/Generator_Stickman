# разборчивость по местам и пик свиста; python3 pomestam.py
import sys;sys.path.insert(0,'/home/user/library_M/dvizhok');import audio2 as a;from audio2 import *
N_={};a.sobrat('M11n',N_);g=N_['golos'][:,0];VK=N_['VK'];on=ogib(kw(g),.05)>VK*.35;gb=ogib(fil(g,1000,4000),.05);gk=ogib(kw(g),.05)
R={k:(ogib(kw(N_[k]),.05),ogib(fil(N_[k],1000,4000),.05)) for k in('fon','zvuki')};al=N_['muzyka']+N_['fon']+N_['zvuki'];A=(ogib(kw(al),.05),ogib(fil(al,1000,4000),.05))
for z in jz('M11n/m/fon.json',[]):
    i=slice(int(z[0]*SR),int(z[1]*SR));o=on[i];f=lambda v,r,p:np.percentile(D(v[i]/r[i])[o][::240],p)
    print(f"{z[2]:9} всё по слуху {f(gk,A[0],50):.1f}/{f(gk,A[0],10):.1f}  1-4к {f(gb,A[1],50):.1f}/{f(gb,A[1],10):.1f} | один фон 1-4к {f(gb,R['fon'][1],50):.1f}/{f(gb,R['fon'][1],10):.1f} | одни звуки 1-4к {f(gb,R['zvuki'][1],10):.1f}")
print('ПИК СВИСТА (кадр самого быстрого / кадр пика огибающей)')
for v in([1,2,5,12,30,22,8,2],[2,9,25,14,6,3,1],[1,1,2,3,5,9,16,28,40,18,4],[3,20,3],[5,30,28,6,2,1]):
    r=[]
    for s in range(12):a.rng=np.random.default_rng(s);x=svist(sk=v);x=x if x.ndim==1 else x.mean(1);e=ogib(x,.02);r.append(e.argmax()/SR*30-.5)
    print(v,int(np.argmax(v)),'пик в среднем %.1f, разброс %.1f..%.1f'%(np.mean(r),min(r),max(r)))
print('КРАЯ (первый/последний отсчёт к пику, >0.05 — щёлкнет)');b=[]
for k in a.SINT:
    for i in range(4):
        x=np.asarray(a.SINT[k](i=i) if 'i' in a.SINT[k].__code__.co_varnames else a.SINT[k]());m=np.abs(x).max()
        if not np.isfinite(x).all():b.append((k,i,'NaN'))
        e0=np.abs(x[0]).max()/m;e1=np.abs(x[-1]).max()/m
        if e1>.03 or e0>.6:b.append((k,i,round(float(e0),2),round(float(e1),2)))
print(b)
