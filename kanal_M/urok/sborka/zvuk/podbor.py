# подбор чисел синтеза по «уху»: python podbor.py имя секунды  — печатает лучшие числа
import sys,time,json,os,zlib;sys.path.insert(0,'/home/user/library_M/dvizhok');import audio2 as a,uho,numpy as np
from audio2 import *
W='/tmp/claude-0/s/462109446119/scratchpad/ya/pod/';os.makedirs(W,exist_ok=True)
import scipy.signal as ss
def slyh(x):
    y=ss.resample_poly(x,1,3).astype(np.float32);n=15600;y=y*.12/(np.sqrt(np.convolve(y**2,np.ones(1600)/1600,'same')).max()+1e-9)
    if len(y)<n:k=(n-len(y))//2;y=np.pad(y,(k,n-len(y)-k))
    y=y+np.random.default_rng(1).normal(0,3e-4,len(y)).astype(np.float32);P=[]
    for i in range(0,len(y)-n+1,n//2):uho.it.set_tensor(uho.i0,np.clip(y[i:i+n],-1,1).astype(np.float32));uho.it.invoke();P.append(uho.it.get_tensor(uho.o0)[0].copy())
    return np.mean(P,0)
def sced(s):a.rng=np.random.default_rng(s)
# каждая модель: (границы чисел, функция чисел -> волна, цель, против)
E=lambda lo,hi,x:lo*(hi/lo)**x
def m_myau(x):
    d=E(.5,1.3,x[0]);q=t(d);u=q/d;f0=E(380,950,x[1]);f=I(u,0,f0*E(.6,1,x[2]),.1+.4*x[3],f0*E(1,1.5,x[4]),1,f0*E(.45,1.1,x[5]))*(1+.02*x[6]*np.sin(PI2*6*q))*(1+.015*x[7]*nm(fil(sh(len(q)),None,50)))
    p=.2+.5*x[8];F=[(I(u,0,E(400,1100,x[9]),p,E(900,2300,x[10]),1,E(450,1300,x[11])),E(120,500,x[12]),1),(I(u,0,E(2000,3500,x[13]),p,E(1800,3800,x[14]),1,E(1300,2800,x[15])),E(200,800,x[16]),E(.2,1.4,x[17])),(E(4000,7000,x[18]),900,E(.05,.8,x[19]))]
    e=I(u,0,0,.08,.5*x[20]+.1,p,1,.5+.4*x[21],.8,1,0);return komn(rech(q,f,F,.12*x[22],.2+1.0*x[23],60)*e,.35,-8-12*x[24])
def m_shag(x,m=4):
    L=[]
    for k in range(m):
        w=t(.25);b=(korp(.25,E(70,300,x[0]),E(1200,7000,x[1]),int(8+16*x[2]),E(20,120,x[3]),x[4],1.4*x[5])+x[6]*fil(sh(len(w)),E(60,150,x[7]),E(300,900,x[8]))*np.exp(-w*E(20,90,x[9])))
        c=x[10]*pol(w,E(900,6000,x[11]),1.)*np.exp(-((w-.06)/(.02+.05*x[12]))**2)+x[13]*korp(.25,E(200,900,x[14]),7000,12,E(40,160,x[15]),.4,1.)
        L.append((k*E(.42,.62,x[16])+rng.uniform(0,.03),sl((0,b,1),(.03+.1*x[17],c,1)),rng.uniform(.7,1)))
    return komn(sl(*L),E(.2,1.,x[18]),-14+12*x[19])
def m_klyuchi(x):
    d=.4+1.1*x[0];n=int(E(15,140,x[1]));c=np.sort(rng.uniform(0,1,int(3+8*x[2])));a_=np.clip(rng.choice(c,n)+rng.normal(0,.02+.1*x[3],n),0,1)*(d-.05);R_=[1+rng.uniform(.2,.5)*k for k in range(int(3+6*x[4]))]
    z=lambda f:mod(.2,*[(rng.uniform(.2,1),min(f*r*rng.uniform(.97,1.03),15500),E(20,250,x[5])*rng.uniform(.6,1.6)) for r in R_])+x[6]*fil(sh(int(.2*SR)),E(2000,7000,x[7]))*np.exp(-t(.2)*E(60,500,x[8]))
    return komn(sl(*[(b,z(E(1500,9000,x[9])*rng.uniform(1-.4*x[10],1+.6*x[10])),rng.uniform(.05,1)**(1+2*x[11])) for b in a_])+0,.3,-20+14*x[12])
def m_plesk(x):
    d=E(.6,1.8,x[0]);q=t(d);n=pol(q,I(q,0,E(300,3000,x[1]),E(.03,.3,x[2]),E(600,5000,x[3]),d,E(400,3000,x[4])),.5+x[5])*np.minimum(1,q/E(.003,.06,x[6]))*(np.exp(-q*E(4,25,x[7]))+x[8]*.6*np.exp(-q*E(1.5,6,x[9])))
    b=dl(puzyri(d,int(E(20,400,x[10])),E(150,800,x[11]),E(1200,5000,x[12]),lambda w:.02+.9*w**E(1,2.5,x[13])),q);f=treski(d,int(E(50,1500,x[14])),E(700,3000,x[15]),12000,90,lambda w:.02+.95*w**1.7)
    return komn((n*(1-.6*x[16]*(1-nm(np.abs(fil(sh(len(q)),None,45)))))+1.6*x[17]*b*np.exp(-q*E(1,6,x[18]))+1.6*x[19]*f*np.exp(-q*E(1,6,x[20]))+x[21]*fil(sh(len(q)),60,300)*np.exp(-q*E(6,30,x[22])))*I(q,0,1,d-.15,1,d,0),.5,-22+16*x[23])
def m_golubi(x):
    d=2.4;o=np.zeros(int((d+1.5)*SR));a_=.05
    while a_<d-.5:
        L1,L2,L3=.1+.25*x[0],.2+.6*x[1],.1+.5*x[2];h=E(200,560,x[3]);c=0
        for l,f0,f1,f2,tr,g in((L1,E(.8,1.2,x[4]),1,E(.8,1.2,x[5]),x[6],.3+.7*x[7]),(L2,E(.8,1.2,x[8]),E(.85,1.25,x[9]),1,x[10],1),(L3,1,E(.8,1.2,x[11]),E(.7,1,x[12]),x[13],.3+.7*x[14])):
            w=t(l);f=h*np.interp(w,[0,l/2,l],[f0,f1,f2]);e=np.sin(np.pi*w/l)**.7;y=(np.sin(faza(f))+.5*x[15]*np.sin(2*faza(f))+.3*x[16]*np.sin(3*faza(f)))*e*(1-.9*tr*kv(np.sin(PI2*E(14,34,x[17])*w)))+.4*x[18]*pol(w,E(400,1200,x[19]),1.)*e;k=int((a_+c)*SR);o[k:k+len(y)]+=y[:len(o)-k]*g;c+=l+.08*x[20]
        a_+=c+.1+.6*x[21]
    return komn(o[:int(d*SR)],.5,-20+14*x[22])
def m_hrap(x):
    d=E(2.,3.4,x[0]);q=t(d);m=d*(.35+.3*x[1]);u=np.clip(q/m,0,1);w=np.clip((q-m-.12)/(d-m-.12),0,1);f=I(q,0,E(22,70,x[2]),m*.5,E(30,100,x[3]),m,E(22,80,x[4]))*(1+.4*x[5]*nm(fil(sh(len(q)),None,30)));r=np.exp(-((faza(f)/PI2)%1)*E(1,8,x[6]))
    s=fil(sh(len(q)),E(100,400,x[7]),E(500,1800,x[8]))+x[9]*pol(q,E(900,2600,x[10]),.7)+x[11]*nm(rech(q,f*1.,[(E(250,700,x[12]),150,1),(E(900,1900,x[13]),250,.6),(2600,350,x[14])],0,.3+.8*x[15],60))*2
    return komn(s*r*np.sin(np.pi*u)**E(.3,1.5,x[16])+x[17]*.8*pol(q,I(q,0,E(600,2500,x[18]),d,E(400,1800,x[19])),.9)*np.sin(np.pi*w)**1.2,.3,-20+14*x[20])
def m_dyh(x):                                                # вздох
    d=E(1.1,2.2,x[0]);k=.25+.25*x[1];q=t(d);a_=k*d;vy=np.clip((q-a_-.05)/(d-a_-.05),0,1);e=np.sin(np.pi*vy**E(.35,.9,x[2]))**1.2
    y=sum(x[3+j]*pol(q,I(q,0,E(*r,x[7+j]),d,E(*r,x[7+j])*(.6+.4*x[11])),.25+.6*x[12]) for j,r in enumerate(((400,1100),(1000,2200),(2200,4000),(4000,8000))))*e+.8*x[13]*rech(q,I(q,0,E(140,330,x[14]),d,E(90,200,x[15])),[(E(450,900,x[16]),130,1),(1250,180,.6),(2600,260,.3)],.05)*e**2
    return komn(y+(.2+x[17])*(x[18]*pol(q,E(700,2200,x[19]),.5)+x[20]*pol(q,E(2200,5500,x[21]),.6))*np.sin(np.pi*np.clip(q/a_,0,1))**1.2,.3,-22+14*x[22])
def m_pechat(x):
    xs=[];b_=0
    while b_<1.4:
        k=korp(.08,E(300,1600,x[0]),E(3500,12000,x[1]),int(8+14*x[2]),E(70,280,x[3]),x[4],1.6*x[5]);k2=korp(.08,E(500,2500,x[6]),11000,12,E(80,300,x[7]),.2,1.);xs+=[(b_,k,rng.uniform(.4,1)),(b_+.03+.07*x[8],k2,x[9]*rng.uniform(.4,1)),(b_,fil(sh(int(.08*SR)),120,600)*np.exp(-t(.08)*70),x[10])];b_+=rng.uniform(.06,.12+.12*x[11])
    return komn(sl(*xs),.25,-24+16*x[12])
def m_tik(x):
    G=[korp(.09,E(600,3000,x[0])*z,E(4000,12000,x[1]),int(8+14*x[2]),E(70,320,x[3]),x[4]*.6,1.6*x[5]) for z in(1,.6+.4*x[6])];dt=.3+.5*x[7]
    return komn(sl(*[(a_+.0,G[k%2]+0,1-.5*x[8]*(k%2)) for k,a_ in enumerate(np.arange(.05,2.4,dt))]+[(a_+E(.008,.05,x[9]),G[0],.6*x[10]) for a_ in np.arange(.05,2.4,dt)]),.2+.5*x[11],-24+18*x[12])
def m_rvet(x):
    d=E(.35,1.1,x[0]);q=t(d);u=q/d;e=I(u,0,0,.05,.3+.7*x[1],.5,.3+.7*x[2],.86,1,1,0)*(1-x[3]*.9*(1-nm(np.abs(fil(sh(len(q)),None,E(12,120,x[4]))))))
    return komn((1.4*x[5]*treski(d,int(E(80,4000,x[6])*d),E(400,2500,x[7]),E(6000,15000,x[8]),E(50,250,x[9]))+x[10]*pol(q,I(q,0,E(1200,5000,x[11]),d,E(1500,8000,x[12])),.4+.9*x[13])+.6*x[14]*fil(sh(len(q)),300,1500))*e,.25,-24+16*x[15])
def m_skrip(x):
    d=E(.4,1.3,x[0]);q=t(d);g=np.arange(0,d+.04,.04);j=np.interp(q,g,rng.uniform(1-.25*x[1],1+.25*x[1],len(g)));f=E(60,900,x[2])*I(q,0,1,d*.5,E(.6,1.9,x[3]),d,E(.6,2.2,x[4]))*j;p=np.diff(np.floor(np.cumsum(f)/SR),prepend=0)*rng.uniform(1-.8*x[5],1,len(q))
    y=sum((.2+x[7+k])*fil(p,E(*r,x[10+k])*.95,E(*r,x[10+k])*1.08,1) for k,r in enumerate(((400,1300),(1200,2800),(2600,6000))))
    return komn((nm(y)+.2*x[13]*pol(q,E(1000,5000,x[14]),.9))*np.sin(np.pi*q/d)**E(.3,1.4,x[15])*(1-.8*x[6]*(1-nm(np.abs(fil(sh(len(q)),None,E(6,50,x[16])))))),.2+.7*x[17],-22+18*x[18])
M=dict(myau=(m_myau,25,'Meow|Cat'),shag=(m_shag,20,'Walk, footsteps'),klyuchi=(m_klyuchi,13,'Keys jangling|Jingle, tinkle'),plesk=(m_plesk,24,'Splash, splatter|Slosh|Water'),golubi=(m_golubi,23,'Pigeon, dove|Coo'),hrap=(m_hrap,21,'Snoring'),dyh=(m_dyh,23,'Sigh|Breathing'),pechat=(m_pechat,13,'Typing|Computer keyboard'),tik=(m_tik,13,'Tick-tock|Tick|Clock'),rvet=(m_rvet,16,'Tearing'),skrip=(m_skrip,19,'Creak|Squeak'))
def ocenka(n,x,s=(1,2)):
    f,_,c=M[n];j=[uho.K.index(q) for q in c.split('|')];r=[]
    for z in s:
        sced(z);w=f(np.clip(x,0,1));p=slyh(w/(abs(w).max()+1e-9));r.append(np.log(sum(p[j])+1e-6)-.35*np.log(np.delete(p,j).max()+.02))
    return np.mean(r)
def glav(A_):
    for n,sec in zip(A_[::2],map(float,A_[1::2])):
        f,k,_=M[n];g=np.random.default_rng(zlib.crc32(n.encode())+int(time.time()));P=W+n+'.json';T0=time.time();best=(-99,None);pop=[]
        if os.path.exists(P):b=json.load(open(P));best=(b[0],np.array(b[1]))
        c=0
        while time.time()-T0<sec:
            fr=(time.time()-T0)/sec
            x=g.uniform(0,1,k) if best[1] is None or fr<.25 and best[0]<-4 else np.clip(best[1]+g.normal(0,.22*(1-fr)+.04,k)*(g.random(k)<.4),0,1)
            v=ocenka(n,x);c+=1
            if v>best[0]:best=(v,x)
        json.dump([float(best[0]),[round(float(q),3) for q in best[1]]],open(P,'w'));sced(1);w=f(best[1]);p=slyh(w/abs(w).max());j=np.argsort(-p)[:4];print(n,c,'проб, счёт %.2f'%best[0],', '.join(f'{uho.K[i]} {p[i]:.2f}' for i in j),flush=True)

if __name__=='__main__':glav(sys.argv[1:])
