# Звук ролика, версия 2. python3 audio2.py <папка ролика> [без_голоса]  — тот же вызов и тот же m/s.json, что у audio.py.
# Новое: музыка приседает под голос и молчит по m/tishina.json; фон места из m/fon.json (звуки в нём звучат как в этом месте); 45+ новых звуков; удар с тишиной перед ним;
# громкость держится одним множителем (без «дыхания» loudnorm), пики — свой ограничитель. Описание всех звуков: zvuki2.md
# Проба: python3 audio2.py --proba out.wav myau:krik | --fon out.wav bassein 12 | --spisok
import json,os,re,subprocess,sys,zlib
import numpy as np
from scipy import signal as sg
from scipy.ndimage import minimum_filter1d,maximum_filter1d,uniform_filter1d
SR=48000;A='/home/user/Generator_Stickman/assets/';R=A+'sfx/reels/';PI2=2*np.pi
CEL=-15.5;PIK=-1.5;PRISED=-7.;VHOD=.06;VYHOD=.45;MOST=.3   # громкость, пик; приседание музыки; паузу голоса короче MOST музыка не замечает
MUZ=-15.                                                    # музыка в паузах голоса; под голосом выходит -22 (было -19 всегда)
POTOLOK=-3.5                                                # ни звук, ни их сумма не громче голоса минус столько (взвешено по слуху)
dB=lambda x:10**(np.asarray(x)/20);D=lambda x:20*np.log10(np.maximum(x,1e-9))
def ld(f,ch=1,ss=0,d=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout,np.float32).copy()
    if not len(x):raise SystemExit('не читается звук: '+f)
    return x.reshape(-1,ch) if ch>1 else x
# ---------- кирпичи синтеза ----------
rng=np.random.default_rng(3)
t=lambda d:np.arange(int(d*SR))/SR
sh=lambda n:rng.normal(0,1,int(n))
I=lambda q,*p:np.interp(q,p[::2],p[1::2])                   # ломаная: I(q, время,значение, время,значение…)
faza=lambda f:PI2*np.cumsum(f)/SR
def fil(x,lo=None,hi=None,o=2):
    if lo and hi:s=sg.butter(o,[lo,hi],'band',fs=SR,output='sos')
    else:s=sg.butter(o,lo or hi,'high' if lo else 'low',fs=SR,output='sos')
    return sg.sosfilt(s,x,axis=0)
def nm(x):return x/(np.abs(x).max()+1e-9)
def sl(*xs):                                                 # сложить куски (начало сек, волна, громкость)
    o=np.zeros(max(int(a*SR)+len(x) for a,x,g in xs))
    for a,x,g in xs:k=int(a*SR);o[k:k+len(x)]+=x*g
    return o
def pol(q,f,shir=.6,a=1.):                                   # шум, у которого середина f(t) и ширина (октавы) едут во времени
    n=len(q);x=sh(n+2048);F,T,Z=sg.stft(x,SR,nperseg=1024,noverlap=768);ti=T-1024/SR
    f=np.interp(ti,q,np.broadcast_to(f,n));w=np.interp(ti,q,np.broadcast_to(shir,n));Z*=np.exp(-.5*(np.log2(np.maximum(F,20)[:,None]/f)/w)**2)
    y=sg.istft(Z,SR,nperseg=1024,noverlap=768)[1][1024:1024+n];return nm(np.pad(y,(0,n-len(y))))*a
dl=lambda x,q:np.pad(x,(0,max(0,len(q)-len(x))))[:len(q)]     # подогнать длину
def mod(d,*p):q=t(d);return sum(a*np.sin(PI2*f*q+i)*np.exp(-q*k) for i,(a,f,k) in enumerate(p))*np.minimum(1,q/.0008)   # удар по телу: (громкость, частота, затухание)
def treski(d,n,lo,hi,zat=130,gust=None):                     # много мелких щелчков: хруст, капли, искры
    x=np.zeros(int(d*SR));w=rng.uniform(0,1,n) if gust is None else gust(rng.uniform(0,1,n));k=(w*(d-.03)*SR).astype(int);np.add.at(x,k,rng.uniform(.2,1,n)*rng.choice([-1,1],n))
    q=t(.03);return nm(fil(sg.oaconvolve(x,sh(len(q))*np.exp(-q*zat*6))[:len(x)],lo,hi))
def puzyri(d,n,f0,f1,gust=None):                             # пузырьки воды: короткие ноты, ползущие вверх
    o=np.zeros(int((d+.2)*SR));w=rng.uniform(0,1,n)
    for u in (w if gust is None else gust(w)):
        f=np.exp(rng.uniform(np.log(f0),np.log(f1)));z=.13*f+30;q=t(min(.16,6/z));x=np.sin(faza(f*(1+rng.uniform(.5,2.5)*q*8)))*np.exp(-q*z)*np.minimum(1,q/.0015)*(400/f)**.4*rng.uniform(.2,1);k=int(u*d*SR);o[k:k+len(x)]+=x
    return nm(o)
def rech(q,f0,F,dyh=.04,nakl=1.1,ks=38):                     # голос из гармоник: F — [(частота(t), ширина, громкость)…]
    n=len(q);f0=np.broadcast_to(f0,n).astype(float);s=64;u=np.arange(0,n+s,s);fu=np.interp(u,np.arange(n),f0);Fu=[(np.interp(u,np.arange(n),np.broadcast_to(a,n)),b,g) for a,b,g in F];z=np.exp(1j*faza(f0)).astype(np.complex64);zk=np.ones(n,np.complex64);o=np.zeros(n);un=np.arange(n)
    for k in range(1,ks):
        zk*=z;f=k*fu
        if f.min()>9000:break
        o+=(zk*np.complex64(np.exp(.3j*k*k))).imag*np.interp(un,u,k**-nakl*sum(g/(1+((f-a)/b)**2) for a,b,g in Fu)*(f<11000))
    o=o/(np.abs(o).max()+1e-9);return o+dyh*pol(q,np.interp(un,u,Fu[1][0]),.9) if dyh else o
def eho(x,T,mokro,lo=250,hi=5000,s=5,sh_=.03):               # эхо места: стерео
    r=np.random.default_rng(s);q=np.arange(int(T*1.1*SR))/SR;ir=r.normal(0,1,(len(q),2))*(np.exp(-q*6.9/T)*np.minimum(1,q/sh_))[:,None];ir=fil(ir,lo,hi);ir/=np.sqrt((ir**2).sum(0))
    x=x if x.ndim>1 else np.c_[x,x];return sg.oaconvolve(x,ir,axes=0)*dB(mokro)
kv=lambda x:.5+.5*x
def komn(x,T=.28,m=-13,s=4):return (np.pad(x,(0,int(T*.7*SR)))+eho(np.pad(x,(0,int(T*.7*SR))),T,m,200,7000,s,.004)[:len(x)+int(T*.7*SR),0])   # маленькая комната: сухой синтез звучит как барабан
def korp(d,lo,hi,n=14,k0=45,nakl=.7,shch=.5):                # удар по вещи без нот: много случайных тонов, затухают быстро, плюс щелчок
    f=np.exp(np.sort(rng.uniform(np.log(lo),np.log(hi),n)));o=mod(d,*[(rng.uniform(.4,1)*(lo/a)**nakl,a,k0*(a/lo)**.5*rng.uniform(.8,1.5)) for a in f]);q=t(d)
    return nm(o)+shch*fil(sh(len(q)),lo*2,min(hi*2.5,15000))*np.exp(-q*k0*4)
# ---------- прежние звуки (дословно из audio.py — ролики знакомы на слух) ----------
def popw(f0,f1,d=.085):
    q=t(d);return np.sin(faza(f0+(f1-f0)*(q/d)**.6))*np.exp(-q*42)*np.minimum(1,q/.003)
def tick(**_):q=t(.03);return (np.sin(PI2*2100*q)*.6+rng.normal(0,.25,len(q)))*np.exp(-q*190)
def puff(**_):q=t(.35);n=np.cumsum(sh(len(q)));n-=np.convolve(n,np.ones(400)/400,'same');return nm(n)*np.exp(-q*9)*np.minimum(1,q/.02)
def bad(**_):q=t(.28);return np.tanh(2*np.sin(faza(250*2**(-q*2.6))))*np.exp(-q*8)*np.minimum(1,q/.006)
def good(**_):
    q=t(.35);return sl(*[(i*.075,(np.sin(PI2*f*q)+.3*np.sin(2*PI2*f*q))*np.exp(-q*11)*np.minimum(1,q/.004),1) for i,f in enumerate((784,1175))])
def thud(**_):q=t(.3);return (np.sin(faza(120*np.exp(-q*9)+48))+rng.normal(0,.15,len(q))*np.exp(-q*60))*np.exp(-q*13)
def chop(**_):q=t(.22);return (sh(len(q))*np.exp(-q*70)*.9+np.sin(faza(210*np.exp(-q*14)+90))*np.exp(-q*22))*np.minimum(1,q/.001)
def stamp(**_):
    q=t(.26);o=np.sin(faza(150*np.exp(-q*22)+62))*np.exp(-q*17)+rng.normal(0,.5,len(q))*np.exp(-q*120);k=int(.13*SR);o[k:]+=.25*sh(len(q)-k)*np.exp(-q[:len(q)-k]*90);return o
def dzyn(f=2350,**_):q=t(1.0);return sum(a*np.sin(PI2*f*r*q)*np.exp(-q*d) for a,r,d in((1,1,6),(.55,2.76,10),(.3,5.4,18),(.25,1.006,6)))*np.minimum(1,q/.0015)
def paper(**_):q=t(.2);return np.diff(sh(len(q)+1))*np.exp(-((q-.05)/.05)**2)*(.6+.4*np.sin(q*230))
def roar(**_):q=t(1.1);return np.tanh(3*np.sin(faza(78+22*np.sin(q*3)+9*np.sin(q*160)))+rng.normal(0,.5,len(q)))*np.minimum(1,q/.12)*np.exp(-np.maximum(0,q-.35)*4)
def off(**_):q=t(.4);return np.sin(faza(1500*np.exp(-q*14)+55))*np.exp(-q*8)
def crunch(**_):return treski(.32,10,900,9000,30)
# >>> PODBOR: модели, у которых числа X подобраны распознавателем звуков (YAMNet), а не на глаз. Править не руками, а urok/sborka/zvuk/podbor*.py + vstavit.py
E=lambda lo,hi,x:lo*(hi/lo)**x
def m_myau(x):                                               # мяуканье
    d=E(.5,1.3,x[0]);q=t(d);u=q/d;f0=E(380,950,x[1]);f=I(u,0,f0*E(.6,1,x[2]),.1+.4*x[3],f0*E(1,1.5,x[4]),1,f0*E(.45,1.1,x[5]))*(1+.02*x[6]*np.sin(PI2*6*q))*(1+.015*x[7]*nm(fil(sh(len(q)),None,50)))
    p=.2+.5*x[8];F=[(I(u,0,E(400,1100,x[9]),p,E(900,2300,x[10]),1,E(450,1300,x[11])),E(120,500,x[12]),1),(I(u,0,E(2000,3500,x[13]),p,E(1800,3800,x[14]),1,E(1300,2800,x[15])),E(200,800,x[16]),E(.2,1.4,x[17])),(E(4000,7000,x[18]),900,E(.05,.8,x[19]))]
    e=I(u,0,0,.08,.5*x[20]+.1,p,1,.5+.4*x[21],.8,1,0);return komn(rech(q,f,F,.12*x[22],.2+1.0*x[23],60)*e,.35,-8-12*x[24])
def m_shag(x,m=1):                                           # шаг
    L=[]
    for k in range(m):
        w=t(.25);b=(korp(.25,E(70,300,x[0]),E(1200,7000,x[1]),int(8+16*x[2]),E(20,120,x[3]),x[4],1.4*x[5])+x[6]*fil(sh(len(w)),E(60,150,x[7]),E(300,900,x[8]))*np.exp(-w*E(20,90,x[9])))
        c=x[10]*pol(w,E(900,6000,x[11]),1.)*np.exp(-((w-.06)/(.02+.05*x[12]))**2)+x[13]*korp(.25,E(200,900,x[14]),7000,12,E(40,160,x[15]),.4,1.)
        L.append((k*E(.42,.62,x[16])+rng.uniform(0,.03),sl((0,b,1),(.03+.1*x[17],c,1)),rng.uniform(.7,1)))
    return komn(sl(*L),E(.2,1.,x[18]),-14+12*x[19])
def m_shag2(x,m=1):                                          # снег, трава: хруст под ногой
    L=[]
    for k in range(m):
        d=.32;w=t(d);h=lambda b,g,z:g*treski(d,int(E(60,1500,x[0])),E(300,2500,x[1]),E(4000,14000,x[2]),E(30,200,x[3]))*np.exp(-((w-b)/(.02+.07*z))**2)
        L.append((k*E(.45,.65,x[4])+rng.uniform(0,.03),h(.06,1,x[5])+h(.1+.12*x[6],x[7],x[8])+x[9]*fil(sh(len(w)),70,E(250,900,x[10]))*np.exp(-w*E(18,70,x[11]))+x[12]*pol(w,E(1500,7000,x[13]),.9)*np.sin(np.pi*w/d)**2,rng.uniform(.7,1)))
    return komn(sl(*L),.25,-26+14*x[14])
def m_klyuchi(x):                                            # связка ключей
    d=.4+1.1*x[0];n=int(E(15,140,x[1]));c=np.sort(rng.uniform(0,1,int(3+8*x[2])));a_=np.clip(rng.choice(c,n)+rng.normal(0,.02+.1*x[3],n),0,1)*(d-.05);R_=[1+rng.uniform(.2,.5)*k for k in range(int(3+6*x[4]))]
    z=lambda f:mod(.2,*[(rng.uniform(.2,1),min(f*r*rng.uniform(.97,1.03),15500),E(20,250,x[5])*rng.uniform(.6,1.6)) for r in R_])+x[6]*fil(sh(int(.2*SR)),E(2000,7000,x[7]))*np.exp(-t(.2)*E(60,500,x[8]))
    return komn(sl(*[(b,z(E(1500,9000,x[9])*rng.uniform(1-.4*x[10],1+.6*x[10])),rng.uniform(.05,1)**(1+2*x[11])) for b in a_])+0,.3,-20+14*x[12])
def m_plesk(x):                                              # всплеск
    d=E(.6,1.8,x[0]);q=t(d);n=pol(q,I(q,0,E(300,3000,x[1]),E(.03,.3,x[2]),E(600,5000,x[3]),d,E(400,3000,x[4])),.5+x[5])*np.minimum(1,q/E(.003,.06,x[6]))*(np.exp(-q*E(4,25,x[7]))+x[8]*.6*np.exp(-q*E(1.5,6,x[9])))
    b=dl(puzyri(d,int(E(20,400,x[10])),E(150,800,x[11]),E(1200,5000,x[12]),lambda w:.02+.9*w**E(1,2.5,x[13])),q);f=treski(d,int(E(50,1500,x[14])),E(700,3000,x[15]),12000,90,lambda w:.02+.95*w**1.7)
    return komn((n*(1-.6*x[16]*(1-nm(np.abs(fil(sh(len(q)),None,45)))))+1.6*x[17]*b*np.exp(-q*E(1,6,x[18]))+1.6*x[19]*f*np.exp(-q*E(1,6,x[20]))+x[21]*fil(sh(len(q)),60,300)*np.exp(-q*E(6,30,x[22])))*I(q,0,1,d-.15,1,d,0),.5,-22+16*x[23])
def m_golubi(x,d=2.4):                                       # воркование
    o=np.zeros(int((d+1.5)*SR));a_=.05
    while a_<d-.5:
        L1,L2,L3=.1+.25*x[0],.2+.6*x[1],.1+.5*x[2];h=E(200,560,x[3]);c=0
        for l,f0,f1,f2,tr,g in((L1,E(.8,1.2,x[4]),1,E(.8,1.2,x[5]),x[6],.3+.7*x[7]),(L2,E(.8,1.2,x[8]),E(.85,1.25,x[9]),1,x[10],1),(L3,1,E(.8,1.2,x[11]),E(.7,1,x[12]),x[13],.3+.7*x[14])):
            w=t(l);f=h*np.interp(w,[0,l/2,l],[f0,f1,f2]);e=np.sin(np.pi*w/l)**.7;y=(np.sin(faza(f))+.5*x[15]*np.sin(2*faza(f))+.3*x[16]*np.sin(3*faza(f)))*e*(1-.9*tr*kv(np.sin(PI2*E(14,34,x[17])*w)))+.4*x[18]*pol(w,E(400,1200,x[19]),1.)*e;k=int((a_+c)*SR);o[k:k+len(y)]+=y[:len(o)-k]*g;c+=l+.08*x[20]
        a_+=c+.1+.6*x[21]
    return komn(o[:int(d*SR)],.5,-20+14*x[22])
def m_hrap(x,d=None):                                        # храп
    d=d or E(2.,3.4,x[0]);q=t(d);m=d*(.35+.3*x[1]);u=np.clip(q/m,0,1);w=np.clip((q-m-.12)/(d-m-.12),0,1);f=I(q,0,E(22,70,x[2]),m*.5,E(30,100,x[3]),m,E(22,80,x[4]))*(1+.4*x[5]*nm(fil(sh(len(q)),None,30)));r=np.exp(-((faza(f)/PI2)%1)*E(1,8,x[6]))
    s=fil(sh(len(q)),E(100,400,x[7]),E(500,1800,x[8]))+x[9]*pol(q,E(900,2600,x[10]),.7)+x[11]*nm(rech(q,f*1.,[(E(250,700,x[12]),150,1),(E(900,1900,x[13]),250,.6),(2600,350,x[14])],0,.3+.8*x[15],60))*2
    return komn(s*r*np.sin(np.pi*u)**E(.3,1.5,x[16])+x[17]*.8*pol(q,I(q,0,E(600,2500,x[18]),d,E(400,1800,x[19])),.9)*np.sin(np.pi*w)**1.2,.3,-20+14*x[20])
def m_dyh(x,d=None,vd=1.):                                   # вздох
    d=d or E(1.1,2.2,x[0]);k=.25+.25*x[1];q=t(d);a_=k*d;vy=np.clip((q-a_-.05)/(d-a_-.05),0,1);e=np.sin(np.pi*vy**E(.35,.9,x[2]))**1.2
    y=sum(x[3+j]*pol(q,I(q,0,E(*r,x[7+j]),d,E(*r,x[7+j])*(.6+.4*x[11])),.25+.6*x[12]) for j,r in enumerate(((400,1100),(1000,2200),(2200,4000),(4000,8000))))*e+.8*x[13]*rech(q,I(q,0,E(140,330,x[14]),d,E(90,200,x[15])),[(E(450,900,x[16]),130,1),(1250,180,.6),(2600,260,.3)],.05)*e**2
    return komn(y+vd*(.2+x[17])*(x[18]*pol(q,E(700,2200,x[19]),.5)+x[20]*pol(q,E(2200,5500,x[21]),.6))*np.sin(np.pi*np.clip(q/a_,0,1))**1.2,.3,-22+14*x[22])
def m_pechat(x,d=1.5,sh_=1.):                                # печать
    xs=[];b_=0
    while b_<d-.08:
        k=korp(.08,E(300,1600,x[0]),E(3500,12000,x[1]),int(8+14*x[2]),E(70,280,x[3]),x[4],1.6*x[5]);k2=korp(.08,E(500,2500,x[6]),11000,12,E(80,300,x[7]),.2,1.);xs+=[(b_,k,rng.uniform(.4,1)),(b_+.03+.07*x[8],k2,x[9]*rng.uniform(.4,1)),(b_,fil(sh(int(.08*SR)),120,600)*np.exp(-t(.08)*70),x[10])];b_+=rng.uniform(.06,.12+.12*x[11])
    return komn(sl(*xs),.25,-24+16*x[12])
def m_tik(x,d=2.4,dt=None):                                  # часы
    G=[korp(.09,E(600,3000,x[0])*z,E(4000,12000,x[1]),int(8+14*x[2]),E(70,320,x[3]),x[4]*.6,1.6*x[5]) for z in(1,.6+.4*x[6])];dt=dt or .3+.5*x[7]
    return komn(sl(*[(a_+.0,G[k%2]+0,1-.5*x[8]*(k%2)) for k,a_ in enumerate(np.arange(.05,d-.09,dt))]+[(a_+E(.008,.05,x[9]),G[0],.6*x[10]) for a_ in np.arange(.05,d-.09,dt)]),.2+.5*x[11],-24+18*x[12])
def m_rvet(x,d=None,ton=1.):                                 # рвётся
    d=d or E(.35,1.1,x[0]);q=t(d);u=q/d;e=I(u,0,0,.05,.3+.7*x[1],.5,.3+.7*x[2],.86,1,1,0)*(1-x[3]*.9*(1-nm(np.abs(fil(sh(len(q)),None,E(12,120,x[4]))))))
    return komn((1.4*x[5]*treski(d,int(E(80,4000,x[6])*d),ton*E(400,2500,x[7]),E(6000,15000,x[8]),E(50,250,x[9]))+x[10]*pol(q,I(q,0,E(1200,5000,x[11]),d,E(1500,8000,x[12])),.4+.9*x[13])+.6*x[14]*fil(sh(len(q)),300,1500))*e,.25,-24+16*x[15])
def m_skrip(x,d=None):                                       # скрип
    d=d or E(.4,1.3,x[0]);q=t(d);g=np.arange(0,d+.04,.04);j=np.interp(q,g,rng.uniform(1-.25*x[1],1+.25*x[1],len(g)));f=E(60,900,x[2])*I(q,0,1,d*.5,E(.6,1.9,x[3]),d,E(.6,2.2,x[4]))*j;p=np.diff(np.floor(np.cumsum(f)/SR),prepend=0)*rng.uniform(1-.8*x[5],1,len(q))
    y=sum((.2+x[7+k])*fil(p,E(*r,x[10+k])*.95,E(*r,x[10+k])*1.08,1) for k,r in enumerate(((400,1300),(1200,2800),(2600,6000))))
    return komn((nm(y)+.2*x[13]*pol(q,E(1000,5000,x[14]),.9))*np.sin(np.pi*q/d)**E(.3,1.4,x[15])*(1-.8*x[6]*(1-nm(np.abs(fil(sh(len(q)),None,E(6,50,x[16])))))),.2+.7*x[17],-22+18*x[18])
def m_molniya(x,d=None):                                     # молния
    d=d or E(.4,.9,x[0]);q=t(d);f=I(q,0,E(50,300,x[1]),d*.6,E(100,500,x[2]),d,E(150,700,x[3]))*(1+.5*x[4]*nm(fil(sh(len(q)),None,60)));p=np.diff(np.floor(np.cumsum(f)/SR),prepend=0)*rng.uniform(.2,1,len(q));w=t(.01);z=sg.oaconvolve(p,sh(len(w))*np.exp(-w*E(300,2500,x[5])))[:len(q)]
    return komn((nm(fil(z,E(500,3000,x[6]),E(5000,15000,x[7])))+1.2*x[8]*pol(q,I(q,0,E(1000,5000,x[9]),d,E(1500,9000,x[10])),.4+.8*x[11]))*I(q,0,0,.02,.7,d*.85,1,d,0)*(1-.7*x[12]*(1-nm(np.abs(fil(sh(len(q)),None,25))))),.25,-24+16*x[13])
def m_shkvor(x,d=2.):                                        # шипит на жару
    q=t(d);return ((.1+x[0])*pol(q,E(2500,9000,x[1]),.4+.9*x[2])*(1-.9*x[3]*(1-nm(np.abs(fil(sh(len(q)),None,E(8,90,x[4]))))))+2*x[5]*treski(d,int(E(40,1500,x[6])*d),E(700,4000,x[7]),14000,E(40,220,x[8]))+x[9]*dl(puzyri(d,int(E(10,200,x[10])*d),E(200,900,x[11]),3000),q)+x[12]*fil(sh(len(q)),200,E(700,2500,x[13])))*I(q,0,0,.03,1,d-.3,.8,d,0)
def m_poezd(x,d=2.6):                                        # колёса поезда
    q=t(d);sk=E(.6,1.3,x[0]);o=(.2+x[1])*nm(fil(sh(len(q)),E(30,120,x[2]),E(250,900,x[3])))*(1-.6*x[4]*kv(np.sin(PI2*q/sk)))+x[5]*pol(q,E(600,3000,x[6]),.4+x[7])*(1-.5*x[8]*kv(np.sin(PI2*2*q/sk)))+.4*x[9]*sum(np.sin(PI2*f*q)*g for f,g in((E(60,140,x[10]),1),(E(140,300,x[10]),.7)))
    for a_ in np.arange(.05,d-1,sk):
        for dt,g in((0,1),(.08+.12*x[11],.8),(.4*sk,.5),(.4*sk+.08+.12*x[11],.45)):
            y=korp(.25,E(60,400,x[12]),E(800,4000,x[13]),14,E(15,60,x[14]),.6,.9*x[15])*g*(.2+x[16])*rng.uniform(.8,1);k=int((a_+dt)*SR);o[k:k+len(y)]+=y[:len(o)-k]
    return komn(o,.4,-24+18*x[17])*I(q,0,0,.1,1,d-.1,1,d,0) if 0 else (komn(o,.4,-24+18*x[17])[:len(q)])
def m_murr(x,d=3.):                                          # мурлыканье
    q=t(d);g=np.arange(0,d+.1,.1);f=E(18,40,x[0])*(1+.2*x[1]*np.interp(q,g,rng.uniform(-1,1,len(g))));p=np.exp(-((faza(f)/PI2)%1)*E(1,9,x[2]));v=np.sin(PI2*E(.3,1.,x[3])*q);return komn((fil(sh(len(q)),E(40,200,x[4]),E(300,1500,x[5]))+x[6]*pol(q,E(500,3000,x[7])*(1+.4*x[8]*v),.8)+x[9]*nm(rech(q,f,[(E(150,500,x[10]),100,1),(1100,300,.5)],0,.4+.8*x[11],50)))*p*(1-.6*x[12]*(1-np.abs(v)))*(1-.6*x[13]*(v>0))*I(q,0,0,.2,1,d-.3,1,d,0),.25,-24+14*x[14])
def m_dver(x):                                               # хлопок двери
    q=t(.6);b=korp(.6,E(50,180,x[0]),E(900,5000,x[1]),int(8+14*x[2]),E(12,60,x[3]),.3+x[4],1.2*x[5])+x[6]*fil(sh(len(q)),E(60,200,x[7]),E(500,3000,x[8]))*np.exp(-q*E(10,60,x[9]));c=korp(.08,E(500,2000,x[10]),8000,10,E(80,250,x[11]),.2,1.)
    return komn(sl((.05,b,1),(.05-.05*x[12]*.9,c,x[13]),(.05+.02+.12*x[14],c,x[15]),(.07+.1*x[16],b,.5*x[17])),E(.25,1.3,x[18]),-20+18*x[19])
def m_dvstuk(x,n=3):                                         # стук в дверь
    return komn(sl(*[(a_,korp(.2,E(80,400,x[0]),E(900,5000,x[1]),int(6+14*x[2]),E(20,100,x[3]),.2+x[4],1.2*x[5]),g) for a_,g in zip(np.arange(n)*E(.13,.28,x[6]),(.8,.9,1,.9))]),E(.2,1.2,x[7]),-22+18*x[8])
def m_lozhka(x):                                             # посуда
    R_=[1]+[1+rng.uniform(.3,1.)*k for k in range(1,int(4+6*x[0]))];n=int(3+10*x[1]);f=E(700,3500,x[2]);return komn(sl(*[(rng.uniform(0,1.2),mod(.35,*[(rng.uniform(.2,1),min(f*r*rng.uniform(.95,1.05),15000),E(12,120,x[3])*(1+.2*r)) for r in R_])+x[4]*korp(.35,E(200,900,x[5]),6000,10,E(40,150,x[6]),.4,1.)+x[7]*fil(sh(int(.35*SR)),2500)*np.exp(-t(.35)*E(80,400,x[8])),rng.uniform(.2,1)) for k in range(n)]),E(.2,.8,x[9]),-24+16*x[10])
def m_voda(x,d=2.2):                                         # льётся вода
    q=t(d);md=lambda b:1-.9*x[3]*(1-nm(np.abs(fil(sh(len(q)),None,E(5,60,b)))));return ((.1+x[0])*pol(q,I(q,0,E(300,1200,x[1]),d,E(700,3000,x[2])),.25+.8*x[4])*md(x[5])+1.6*x[6]*dl(puzyri(d,int(E(30,900,x[7])*d),E(200,800,x[8]),E(1500,6000,x[9])),q)+x[10]*dl(puzyri(d,int(E(10,120,x[11])*d),E(120,400,x[12]),1000),q)+x[13]*pol(q,E(2500,8000,x[14]),.9)*md(x[15])+x[16]*treski(d,int(600*d),2500,12000,90))*I(q,0,0,.08,1,d-.25,1,d,0)
def m_zub(x,d=2.):                                           # щётка
    q=t(d);f=E(2.5,7,x[0]);ph=(f*q)%1;z=np.floor(f*q)%2;e=np.sin(np.pi*ph)**E(.3,2,x[1]);return komn(((.2+x[2])*pol(q,np.where(z>0,E(1500,6000,x[3]),E(1500,6000,x[4])),.3+.9*x[5])+x[6]*pol(q,np.where(z>0,E(500,1600,x[7]),E(500,1600,x[8])),.3+.4*x[9])+1.5*x[10]*treski(d,int(E(80,2500,x[11])*d),E(700,3000,x[12]),13000,E(50,220,x[13])))*e*(.4+.6*(1-x[14]*z)),.25,-24+14*x[15])
def m_hrust(x,n=1):                                          # хрустит
    d=.6;q=t(d);y=np.zeros(int((.7+.45*n)*SR))
    for a_ in np.arange(int(n))*.45+.01:
        c_=int(E(20,900,x[0]));w=t(.03);k=(rng.beta(1+x[1],1+4*x[2],c_)*E(.08,.45,x[3])*SR).astype(int);p=np.zeros(len(q));np.add.at(p,k,rng.pareto(1+3*x[4],c_)*rng.choice([-1,1],c_));z=sg.oaconvolve(p,sh(len(w))*np.exp(-w*E(150,1500,x[5])))[:len(q)];z=nm(fil(z,E(300,2500,x[6]),E(5000,15000,x[7])))+x[8]*nm(fil(z,120,900));i=int((a_+rng.uniform(0,.05))*SR);y[i:i+len(z)]+=z*rng.uniform(.6,1)
    return komn(y,.2,-26+16*x[9])
def m_zvonok(x,n=2):                                         # дверной звонок
    q=t(1.4);R_=[1]+[E(1.3+k*.9,1.9+k*1.2,x[4+k]) for k in range(4)];b=lambda f:sum(g*np.sin(PI2*f*r*q)*np.exp(-q*E(1.5,14,x[2])*(1+(r-1)*x[3])) for r,g in zip(R_,[1]+[1.2*x[8+k] for k in range(4)]))*np.minimum(1,q/.0015)+x[12]*fil(sh(len(q)),2000)*np.exp(-q*200)
    f=E(400,1100,x[0]);return komn(sl((0,b(f),1),*([(E(.25,.7,x[13]),b(f*E(.72,.85,x[1])),.9)] if n>1 else [])),.7,-24+18*x[14])
def m_sver(x,d=2.5):                                         # сверчок
    q=t(d);T=E(.25,1.1,x[0]);n=int(2+5*x[1]);p=np.zeros(len(q));w=E(.008,.03,x[2]);st_=w*E(1.2,2.5,x[3])
    for a_ in np.arange(.05,d,T):
        for k in range(n):p+=np.exp(-((q-a_-k*st_)/(w*.45))**2)
    f=E(2500,6000,x[4]);y=np.sin(faza(f*(1+.02*x[5]*p)))+.3*x[6]*np.sin(2*faza(np.full(len(q),f)));return komn(y*p+.05*x[7]*pol(q,E(2500,6000,x[8]),.6)+.3*x[9]*fil(sh(len(q)),100,600),.4,-28+18*x[10])
def m_holod(x,d=3.):                                         # мотор холодильника
    q=t(d);f=E(45,120,x[0]);y=sum((.05+x[1+k])*np.sin(PI2*f*r*q+k)*(1+.2*x[7]*np.sin(PI2*(.5+.4*k)*q+k)) for k,r in enumerate((1,2,3,4,6,8)))*.4+(.05+x[8])*pol(q,E(150,900,x[9]),.5+x[10])+.6*x[11]*pol(q,E(900,4000,x[12]),.5+x[13]);return komn(y,.3,-24+14*x[14])[:len(q)]
def m_gudok(x,d=1.6):                                        # гудок поезда
    q=t(d);f=E(200,420,x[0]);y=sum(rech(q,f*r*(1-.05*x[9]*np.exp(-q*12)),[(E(400,1200,x[1]),E(200,800,x[2]),1),(E(1200,2600,x[3]),500,x[4]),(E(2600,5000,x[5]),900,x[6])],.0,.2+x[7])*g for r,g in((1,1),(E(1.15,1.22,x[8]),.9),(E(1.3,1.4,x[8]),.85),(1.6,.7*x[10])))
    return komn((np.tanh(E(.3,3,x[11])*y)+.3*x[12]*pol(q,2500,1.))*I(q,0,0,.1,1,d-.35,.9,d,0),E(.6,2.2,x[13]),-22+20*x[14])
def m_foto(x):                                               # затвор камеры
    c=lambda k:korp(.07,E(500,2500,x[k]),E(4000,14000,x[k+1]),12,E(90,350,x[k+2]),x[k+3]*.6,1.2);w=t(.18);return komn(sl((0,c(0),1),(.01+.05*x[8],c(4),x[9]),(.03+.25*x[10],c(4),.3+x[11]),(.02,pol(w,E(1500,7000,x[12]),.8)*np.sin(np.pi*w/.18)*(1-.7*x[13]*kv(np.sin(PI2*E(30,140,x[14])*w))),x[15]),(.05+.25*x[10],c(0),x[16])),.25,-26+16*x[17])
def m_chay(x,d=2.6):                                         # кипит
    q=t(d);md=lambda b:1-.95*x[3]*(1-nm(np.abs(fil(sh(len(q)),None,E(5,60,b)))));return ((.1+x[0])*nm(fil(sh(len(q)),E(60,200,x[1]),E(400,1500,x[2])))*md(x[4])+1.6*x[5]*dl(puzyri(d,int(E(30,600,x[6])*d),E(100,400,x[7]),E(600,2500,x[8])),q)+.5*x[9]*pol(q,E(2000,7000,x[10]),.9))
def m_avto(x,d=3.):                                          # автобус внутри
    q=t(d);g=np.arange(0,d+.5,.5);f=E(18,45,x[0])*np.interp(q,g,rng.uniform(1-.3*x[1],1+.3*x[1],len(g)));ph=faza(f);y=sum((.05+x[2+k])*np.sin(r*ph+r)*(1+.4*np.sin(PI2*f*q*.5)*x[8]) for k,r in enumerate((1,2,3,4,6,9)))*.5+(.1+x[9])*nm(fil(sh(len(q)),50,E(200,1200,x[10])))+x[11]*.8*pol(q,E(700,3000,x[12]),.9)*(.6+.4*np.sin(ph));return y+0*q
def m_ulica(x,d=3.,n=2):                                     # машины мимо
    q=t(d);y=(.1+x[0])*nm(fil(sh(len(q)),50,E(200,900,x[1])))
    for k in range(int(n)):
        c=rng.uniform(.2,.8)*d;u=1/(1+((q-c)/E(.2,1.2,x[2]))**2);y+=(pol(q,E(600,2200,x[3])*(1-.15*x[4]*np.tanh((q-c)*4)),.4+x[5])*(.2+x[6])+x[7]*np.sin(faza(E(60,160,x[8])*(1-.12*np.tanh((q-c)*3))))+.6*x[9]*nm(rech(q,E(50,110,x[10])*(1-.12*np.tanh((q-c)*3)),[(400,300,1),(1100,400,.5)],0,.7,20)))*u
    return y
def m_ot(x):                                                 # усилие голосом: ых
    d=E(.35,.9,x[0]);q=t(d);u=q/d;f=E(95,240,x[1])*I(u,0,E(.8,1.1,x[2]),.4,E(.9,1.3,x[3]),1,E(.6,1,x[4]))*(1+.06*x[5]*nm(fil(sh(len(q)),None,60)));y=rech(q,f,[(E(350,850,x[6]),130,1),(E(900,1700,x[7]),190,.3+.7*x[8]),(E(2200,3200,x[9]),300,.6*x[10])],0,.3+.9*x[11])+x[12]*pol(q,E(800,3000,x[13]),1.);return komn(y*np.sin(np.pi*u**E(.4,1.2,x[14])),.3,-26+16*x[15])
def m_buh(x):                                                # тяжёлое шлёпнулось
    q=t(.5);return komn(korp(.5,E(50,200,x[0]),E(600,4000,x[1]),int(8+14*x[2]),E(15,70,x[3]),.3+x[4],x[5])+x[6]*fil(sh(len(q)),E(60,300,x[7]),E(600,4000,x[8]))*np.exp(-q*E(15,80,x[9])),E(.2,.9,x[10]),-24+18*x[11])
def m_vib(x,d=1.4):                                          # телефон жужжит
    q=t(d);e=uniform_filter1d(((q%.7)<.45)*1.,900);f=E(90,220,x[0])*(1+.04*x[1]*np.sin(PI2*7*q));y=nm(rech(q,f,[(E(150,600,x[2]),200,1),(E(700,2500,x[3]),500,x[4])],0,.2+x[5],30))+x[6]*pol(q,E(300,3000,x[7]),.8)*(1-.8*x[8]*kv(np.sin(faza(f))))+x[9]*treski(d,int(E(30,600,x[10])*d),E(600,3000,x[11]),7000,80);return komn(y*e,.25,-26+16*x[12])
def m_od(x,d=None):                                          # взмах одеяла
    d=d or E(.6,1.3,x[0]);q=t(d);e=np.exp(-((q-d*.35)/E(.06,.2,x[1]))**2)+x[2]*np.exp(-((q-d*(.5+.3*x[3]))/E(.03,.12,x[4]))**2)
    return komn((pol(q,I(q,0,E(300,900,x[5]),d*.35,E(900,3500,x[6]),d,E(300,900,x[7])),.5+x[8])+x[9]*treski(d,int(E(40,900,x[10])*d),E(500,2500,x[11]),9000,90)+x[12]*fil(sh(len(q)),70,350)*(1-.8*x[13]*kv(np.sin(PI2*E(8,30,x[14])*q))))*e,.3,-26+14*x[15])
X=dict(asfalt=[0.65,0.1,0.71,0.94,0.35,0.0,0.29,0.77,0.24,0.38,0.5,0.7,0.0,0.21,0.96,0.17,0.63,0.42,0.0,0.0],
 avto=[0.45,0.0,0.42,0.63,0.24,0.44,0.95,0.34,0.33,0.59,0.46,0.25,0.05],
 bomb=[0.98,1.0,0.63,0.02,1.0,0.53,0.36,0.2,0.4,0.8,0.95,0.74,0.6,0.97,0.0,0.27,0.82,1.0,0.81,0.38,0.84,0.9,0.78,0.0],
 bosikom=[0.5,0.4,1.0,0.9,0.04,0.36,0.6,0.69,0.1,0.97,0.89,0.0,0.46,0.3,1.0,0.53,0.61,0.0,0.95,0.35],
 buh=[0.02,0.55,0.85,0.0,0.03,1.0,0.68,0.29,0.19,0.04,0.34,0.03],
 chay=[0.42,0.81,1.0,0.92,0.95,0.65,0.0,0.67,1.0,1.0,0.71],
 dovol=[0.03,0.35,0.63,0.03,0.15,0.84,0.04,0.54,0.02,1.0,1.0,0.59,0.02,0.04,0.88,0.26,0.13,0.78,0.84,0.05,0.56,0.19,0.59,0.03,0.34],
 dver=[0.66,0.0,1.0,0.86,0.33,0.72,0.6,0.64,0.85,0.81,0.42,0.24,0.51,0.18,1.0,0.0,0.35,0.27,0.21,0.01],
 dvstuk=[0.0,0.65,1.0,0.94,0.32,0.01,0.8,0.34,0.88],
 dyh=[0.0,0.01,0.36,0.61,0.72,0.84,0.96,0.53,0.2,0.76,0.0,0.58,0.18,0.0,0.0,0.13,0.0,0.31,0.65,0.0,0.47,0.39,1.0],
 foto=[0.94,0.44,0.78,0.97,0.09,0.67,0.28,1.0,0.81,0.23,0.89,0.25,0.59,0.47,0.28,1.0,0.26,0.04],
 golubi=[0.65,0.0,0.55,0.0,0.87,0.01,0.44,0.0,0.29,0.0,0.88,0.89,0.56,0.32,0.23,0.93,0.95,0.86,0.1,0.77,0.28,0.2,0.38],
 gudok=[0.88,0.12,0.93,1.0,0.79,0.35,0.76,0.73,0.24,0.44,0.8,0.54,0.68,0.51,1.0],
 hlop=[0.2,0.19,0.39,0.2,0.37,0.72,0.94,0.69,0.81,0.17,0.13,0.0,0.76,0.45,0.56,0.34,0.07,0.0,0.8,0.43],
 holod=[0.38,0.61,0.53,0.42,0.03,0.04,0.48,0.91,0.96,0.05,0.28,0.68,0.08,0.75,0.29],
 hrap=[0.56,0.87,0.76,0.35,0.84,0.52,0.46,0.89,0.0,0.62,0.19,0.84,0.53,0.34,0.83,0.57,0.96,0.0,0.67,0.54,0.48],
 hrust=[0.26,0.68,0.97,0.39,0.46,0.59,0.3,0.43,0.45,0.18],
 klpol=[0.35,0.5,0.1,0.24,0.0,0.31,0.21,0.01,0.21,1.0,1.0,0.16,0.98],
 klyuchi=[1.0,0.66,0.44,0.34,0.0,0.5,0.55,0.62,1.0,0.45,0.0,0.74,0.57],
 kover=[0.24,0.0,0.72,0.54,0.59,0.05,1.0,0.83,0.0,0.0,0.24,0.0,0.35,0.05,0.05,0.41,0.76,0.09,0.69,0.2],
 kran=[0.07,0.6,0.3,0.65,0.05,0.2,0.31,0.09,0.28,0.4,0.87,0.0,0.0,0.28,0.23,0.68,0.81],
 krik=[0.95,0.78,0.83,0.66,0.9,0.68,0.58,0.41,0.28,1.0,0.95,0.57,0.35,0.1,0.82,0.58,0.69,0.7,0.48,0.71,0.0,1.0,0.88,0.0,0.44],
 lozhka=[0.8,0.61,0.48,0.77,0.46,0.9,0.31,1.0,0.23,0.36,0.58],
 lpol=[0.4,0.4,0.12,0.14,0.0,0.7,0.0,0.74,1.0,0.8,0.04,1.0,0.47,0.64,0.37,0.28,0.42,0.59,0.42],
 mal=[0.15,0.0,0.75,0.0,0.0,1.0,0.03,0.43,0.88,0.42,0.53,0.14,0.83,0.32,0.4,0.14,0.28,0.58,0.17,0.16,0.32,0.1,0.77,0.13],
 molniya=[0.27,0.53,0.04,0.1,0.51,0.94,0.43,0.67,0.19,0.85,0.4,0.26,1.0,0.06],
 murr=[0.5,0.73,0.99,0.86,0.19,0.96,0.25,0.33,0.41,0.96,0.65,0.28,1.0,0.32,0.0],
 myau=[0.91,0.0,0.57,0.0,0.38,0.66,0.13,0.0,0.36,0.98,1.0,0.19,0.43,0.59,0.43,0.91,0.27,0.45,0.83,0.0,0.78,0.26,1.0,0.99,0.83],
 odeyalo=[0.72,1.0,0.86,1.0,0.73,0.64,0.34,0.16,0.03,0.28,1.0,1.0,0.13,0.24,0.91,0.25],
 ot=[0.99,0.0,0.03,1.0,0.76,0.33,0.0,0.65,0.82,0.83,0.7,0.0,0.53,0.09,0.12,0.28],
 pechat=[0.73,0.08,0.76,0.62,0.36,0.8,0.82,0.57,0.89,0.7,0.6,0.0,0.0],
 plesk=[0.47,0.92,0.03,0.69,0.13,0.67,0.66,1.0,0.26,0.0,0.9,0.99,0.96,0.16,0.07,0.11,0.27,0.84,0.78,0.79,0.85,0.7,0.64,0.5],
 plitka=[0.55,0.85,0.25,0.88,0.46,0.78,0.85,0.58,0.01,0.67,0.92,0.24,0.08,0.59,0.0,0.69,0.73,0.04,1.0,0.27],
 poezd=[0.09,0.63,0.61,0.58,0.46,0.27,0.7,0.36,1.0,0.08,1.0,0.53,0.79,0.69,0.57,0.0,0.64,0.78],
 rvet=[0.61,0.96,0.8,0.88,0.06,0.12,1.0,0.57,0.81,0.36,1.0,0.06,0.76,0.34,0.13,0.49],
 shag=[0.32,0.04,0.47,1.0,0.0,0.41,0.34,0.92,0.02,0.09,0.19,0.09,0.75,0.13,0.94,0.58,0.41,0.0,0.94,0.01],
 shkvor=[0.34,0.57,0.27,0.73,0.82,0.17,0.61,0.55,0.64,0.72,0.0,0.71,0.0,0.0],
 skrip=[0.45,0.24,1.0,0.59,0.63,0.16,0.71,0.87,0.76,0.8,0.83,0.27,0.58,0.16,0.66,0.84,1.0,0.87,0.36],
 sneg=[0.46,0.35,0.39,0.45,0.29,0.0,0.39,0.56,0.2,0.34,1.0,0.04,0.0,0.53,0.48],
 sver=[0.38,0.25,0.79,0.88,0.7,0.87,0.29,0.17,0.81,0.0,0.33],
 tik=[0.85,0.11,0.17,0.58,0.61,0.96,1.0,0.04,0.6,0.32,0.43,0.04,0.48],
 trava=[0.01,0.8,0.47,1.0,0.06,0.12,0.68,0.73,0.87,0.4,0.42,0.57,0.9,0.04,0.0],
 ulica=[0.49,1.0,0.02,0.72,0.17,0.5,0.08,0.32,1.0,0.0,0.68],
 vib=[0.82,0.53,0.45,0.09,0.41,0.46,0.34,0.98,1.0,0.24,0.85,0.54,0.73],
 voda=[0.67,1.0,0.6,0.66,0.41,0.12,1.0,0.0,0.14,0.85,0.39,0.83,0.93,0.25,0.88,0.0,0.32],
 vopros=[0.1,0.75,0.6,0.35,0.2,0.99,0.84,0.24,0.0,1.0,1.0,0.92,0.76,0.95,0.0,0.2,0.21,1.0,1.0,0.73,0.36,0.07,0.34,0.66,0.0],
 zub=[1.0,0.9,0.49,0.67,0.7,0.55,0.78,0.34,0.74,0.0,0.45,0.89,0.06,0.11,0.62,1.0],
 zvonok=[0.22,0.75,1.0,0.0,1.0,0.52,0.0,0.43,0.74,0.49,1.0,0.39,0.74,0.98,1.0])
# <<< PODBOR
def _x(n,i=0,**m):                                           # подобранные числа, у повтора i — чуть другие; m — заменить отдельные
    x=np.array(X[n]);x=np.clip(x+(rng.normal(0,.012,len(x)) if i else 0),0,1)
    for k,v in m.items():x[int(k[1:])]=v
    return x
# ---------- новые звуки: v — вид (слово), d — длина, i — номер повтора ----------
def voda(v=None,d=None,i=0):                                 # льётся в стакан, тон растёт; kran — из крана; kapli — капает
    if v=='kapli':d=d or 2.;return komn(sl(*[(a,puzyri(.01,1,700,1300)[:int(.2*SR)],1) for a in np.arange(0,d-.1,.62)]),.4,-12)
    return m_voda(_x('kran' if v=='kran' else 'voda',i),d or 2.)
def plesk(v=None,d=None,i=0):return m_plesk(_x({'mal':'mal','bomb':'bomb'}.get(v,'plesk'),i))      # тело или лапа в воду; mal — ладонью, bomb — прыжок
def odeyalo(v=None,d=None,i=0):return m_od(_x('odeyalo',i),d or (.55 if v=='sbros' else None))      # одеяло взлетело и легло; sbros — сдёрнули
def bumaga(v=None,d=None,i=0):                               # шуршит лист; myat — смяли в ком; list — перевернули страницу
    d=d or {'myat':.9,'list':.42}.get(v,.5);q=t(d);n=int({'myat':190,'list':22}.get(v,60)*d/.5)
    e=np.exp(-((q-d*.45)/(d*.24))**2) if v!='myat' else np.abs(np.sin(PI2*q*2.3+.4))**.6*np.sin(np.pi*q/d)**.4
    return (treski(d,n,1400,9500,90)*1.1+pol(q,I(q,0,2600,d*.5,5200,d,3000),.7)*(.8 if v=='list' else .4))*e
def rvet(v=None,d=None,i=0):return m_rvet(_x('rvet',i),d,.55 if v=='tkan' else 1.)                 # рвётся лист; tkan — ткань, ниже
def skrip(v=None,d=None,i=0):return m_skrip(_x('lpol' if v=='pol' else 'skrip',i),d)              # скрипит дверца, табуретка, кровать; pol — половица
def _hlop(m=1.):return m_dver(_x('hlop' if m>1.2 else 'dver',0,_12=0,_13=0,_15=.2*m,_18=.1))
def _shch(f=1700):return nm(korp(.06,f*.6,f*4,10,170,.3,.8))
def dver(v=None,d=None,i=0):                                 # открылась: ручка, скрип, воздух; zakr — закрылась; hlop — хлопнула; stuk — постучали
    if v in('zakr','hlop'):return m_dver(_x('hlop' if v=='hlop' else 'dver',i))
    if v=='stuk':return m_dvstuk(_x('dvstuk',i))
    q=t(.6);return komn(sl((0,_shch(1300),.8),(.07,_shch(1900),.6),(.12,nm(skrip(d=.42,i=i)),.45),(.1,pol(q,420,.9)*np.sin(np.pi*q/.6),.2)),.35,-12)
def dverca(v=None,d=None,i=0):                               # холодильник: отлип, звякнули банки; zakr — чмок; shkaf — дверца шкафа
    if v=='shkaf':return komn(sl((0,skrip(d=.3,i=i),.3),(.34,korp(.2,170,2600,14,42,.6,.6),1),(.41,korp(.15,190,2600,12,50,.6,.5),.35)),.35,-10)
    z=sl(*[(a,mod(.25,(1,f,38),(.7,f*1.51,48),(.6,f*2.37,60),(.4,f*3.3,80)),g) for a,f,g in((0,2150,.5),(.045,2890,.4),(.07,1870,.3),(.15,3300,.35),(.19,2480,.2),(.27,2950,.15))]);p=_hlop(.8)
    return komn(sl((0,p,1),(.03,z,.35)) if v=='zakr' else sl((0,p,.6),(.02,pol(t(.35),900,.8)*np.sin(np.pi*t(.35)/.35),.35),(.12,z,.45)),.3,-13)
def holod(v=None,d=None,i=0):                                # гул холодильника; start — завёлся с дрожью; stop — затих
    d=d or 3.;q=t(d);x=nm(_bez_tona(m_holod(_x('holod',i),d)))
    if v=='start':x=x*(1+.6*np.exp(-q*3)*np.sin(PI2*11*q))*I(q,0,.3,.5,1)+dl(nm(_hlop(.4))*.8,q)*np.exp(-q*3)
    if v=='stop':x=x*np.exp(-np.maximum(0,q-d*.4)*7)+.5*sum(np.exp(-((q-d*.4-.09*k)/.02)**2)*np.exp(-k*.6)*fil(sh(len(q)),70,400) for k in range(5))
    return x*I(q,0,0,.12,1,d-.25,1,d,0)
def _stuk_k(m=1.):q=t(.22);return nm(korp(.22,85,1500,14,30,.6,.5))*m+.35*fil(sh(len(q)),300,2600)*np.exp(-q*45)*m
def poezd(v=None,d=None,i=0):                                # стук колёс; gudok — гудок; tormoz — встаёт
    if v=='gudok':return m_gudok(_x('gudok',i),d or 1.6)
    d=d or 3.;q=t(d);y=m_poezd(_x('poezd',i),d)
    if v=='tormoz':y=nm(y)*I(q,0,1,d*.6,.6,d,.1)+.22*rech(q,I(q,0,1900,d,1300),[(2400,700,1),(4100,900,.7)],.3,.5,6)*np.sin(np.pi*q/d)**2
    return y*I(q,0,0,.2,1,d-.4,1,d,0)
def uda(v=None,d=None,i=0):                                  # удар: щелчок + низ + хвост. Перед ним сам делает тишину. mal — мельче; zhelezo — со звоном; glu — глухо
    m={'mal':.6}.get(v,1.);d=d or .5+.6*m;q=t(d);n=pol(q,I(q,0,900,d,220),1.1)*np.exp(-q*6/m)
    x=np.tanh(1.7*np.sin(faza(150*np.exp(-q*24)+47))*np.exp(-q*8/m))*1.+.35*np.sin(faza(260*np.exp(-q*30)+96))*np.exp(-q*13)+(.1 if v=='glu' else .55)*fil(sh(len(q)),1500,8000)*np.exp(-q*190)+.4*n
    if v=='zhelezo':x+=.5*mod(d,(1,613,7),(.8,1187,9),(.6,1931,12),(.4,3079,16))
    return x*I(q,0,1,d-.15,1,d,0)
def svist(v=None,d=None,i=0,sk=None):                        # пролёт. sk — скорости предмета по кадрам: пик громкости и яркости ровно в самом быстром кадре
    lo,hi={'niz':(170,1500),'tonko':(1500,11000)}.get(v,(700,7000))
    if sk is None:d=d or .45;q=t(d);u=np.sin(np.pi*np.clip(q/d,0,1))**1.1
    else:sk=np.asarray(sk,float);q=t(len(sk)/30);u=np.interp(q,(np.arange(len(sk))+.5)/30,sk/max(sk.max(),1e-6));u=uniform_filter1d(u,int(.03*SR))
    return (pol(q,lo*(hi/lo)**u,.9)+(.6 if v!='niz' else .15)*pol(q,4700,.8)+.95*fil(sh(len(q)),100,420))*u**1.3*I(q,0,0,.006,1,q[-1]-.02,1,q[-1],0)
def shag1(pol_='derevo',i=0):                                # один шаг: пятка, потом носок. derevo plitka kover asfalt sneg trava voda bosikom
    if pol_=='voda':return sl((0,m_plesk(_x('mal',i,_0=0)),1),(.02,m_shag(_x('bosikom',i)),.4))
    return m_shag2(_x(pol_,i)) if pol_ in('sneg','trava') else m_shag(_x(pol_ if pol_ in X else 'shag',i))
def shagi(v=None,d=None,i=0,n=1,dt=.5):return sl(*[(k*dt+(rng.uniform(0,.018) if k else 0),nm(shag1(v or 'derevo',i+k)),rng.uniform(.75,1)) for k in range(int(n))])
def vzdoh(v=None,d=None,i=0):                                # вдох и долгий выдох; vyd — только выдох; ah — испуганный вдох
    if v=='ah':x=m_dyh(_x('dyh',i),1.1);k=int(1.1*(.25+.25*X['dyh'][1])*SR);x=x[:k+int(.05*SR)];x[-2400:]*=np.linspace(1,0,2400);return x
    x=m_dyh(_x('dyh',i),d,0. if v=='vyd' else 1.);return x[np.argmax(np.abs(x)>.03*np.abs(x).max()):]
def otzhim(v=None,d=None,i=0):                               # одно отжимание: вниз вдох, вверх «ых» и половица; ustal — последний, с дрожью
    d=d or (1.5 if v!='ustal' else 2.2);q=t(d*.45);x=_x('ot',i)
    if v=='ustal':x[0]=.95;x[5]=1.
    return sl((0,(pol(q,I(q,0,1300,d*.45,2100),.6)+.5*pol(q,3500,.5))*np.sin(np.pi*q/(d*.45))**1.5,.22),(d*.42,nm(skrip('pol',.4,i)),.12),(d*.46,nm(m_ot(x)),1))
def zub_shchetka(v=None,d=None,i=0):return m_zub(_x('zub',i),d or 2.)                                # чистит зубы: туда-сюда
def dush(v=None,d=None,i=0):                                 # душ; vkl — с поворотом крана
    d=d or 3.;q=t(d);x=pol(q,3600,1.05)+.45*pol(q,700,.6)+.3*treski(d,int(420*d),1500,9000,60)+.18*puzyri(d,int(30*d),500,1800)[:len(q)]
    e=I(q,0,0,.18,1,d-.4,1,d,0) if v!='vkl' else I(q,0,0,.22,0,.5,.55,.75,1,d-.4,1,d,0)
    return x*e+(dl(skrip(d=.22)*.6,q) if v=='vkl' else 0)
def chaynik(v=None,d=None,i=0):                              # закипает и щёлкает; svist — со свистком; klik — только щелчок
    if v=='klik':return komn(sl((0,_shch(1100),1),(.012,_hlop(.2),.35)),.25,-14)
    d=d or 3.;q=t(d);u=q/d;x=nm(m_chay(_x('chay',i),d))*(.2+.8*u)
    if v=='svist':s=np.clip((u-.35)/.4,0,1);f=1500+900*s**.5+22*np.sin(PI2*6.5*q)+14*nm(fil(sh(len(q)),None,30));return komn((x*.5+.55*s*np.sin(faza(f))*(1+.25*nm(fil(sh(len(q)),None,200)))+.2*s*np.sin(2*faza(f))+.8*s*pol(q,2700,.5))*I(q,0,0,.1,1,d-.12,1,d,0),.5,-10)
    return sl((0,x*I(q,0,0,.1,1,d*.86,1,d*.88,.55,d,0),1),(d*.86,_shch(1100),1.),(d*.87,nm(_hlop(.2)),.3))
def golubi(v=None,d=None,i=0):                               # воркуют; vzlet — захлопали крыльями
    if v!='vzlet':return m_golubi(_x('golubi',i),d or 2.4)
    d=d or 1.1;q=t(d);p=((faza(I(q,0,11,d,8))/PI2)%1);p=np.exp(-((p-.3)/.13)**2);return (pol(q,1300,1.2)*p+.5*fil(sh(len(q)),150,600)*p+.25*pol(q,5000,.7)*p)*I(q,0,.4,.1,1,d*.5,.7,d,0)
def myau(v=None,d=None,i=0):                                 # мяу; vopros — вверх; krik — вопль под душем; dovol — короткое; murr — мурлычет; ship — шипит
    if v=='murr':return m_murr(_x('murr',i),d or 2.4)
    if v=='ship':d=d or .9;q=t(d);return (pol(q,3800,.8)+.6*pol(q,7000,.5))*I(q,0,0,.08,1,d*.6,.8,d,0)
    return m_myau(_x({'vopros':'vopros','krik':'krik','dovol':'dovol'}.get(v,'myau'),i))
def _zvyak(f):return mod(.16,*[(rng.uniform(.3,1),f*r*rng.uniform(.96,1.04),rng.uniform(45,130)) for r in(1,1.37,1.83,2.31,2.9,3.4) if f*r<15500])+.2*fil(sh(int(.16*SR)),5000)*np.exp(-t(.16)*350)
def klyuchi(v=None,d=None,i=0):                              # звякнули; pol — упали; zamok — провернули в замке; ishchet — роется в связке
    if v=='zamok':return komn(sl((0,_shch(2300),.5),(.05,treski(.14,30,1500,9000,90),.4),(.22,treski(.12,14,900,6000,60),.5),(.38,_shch(800),1.),(.385,korp(.15,200,2600,12,45,.6,.5),.8)),.35,-12)
    if v=='pol':return sl((0,nm(m_klyuchi(_x('klpol',i))),1),(0,korp(.2,170,2500,12,45,.6,.5),.6))
    return m_klyuchi(_x('klyuchi',i,**(dict(_0=1,_1=.85,_2=1) if v=='ishchet' else {})))
def lampochka(v=None,d=None,i=0):                            # зажглась: щёлк, дзинь, гул нити; perg — перегорела; pat — выключатель
    if v=='pat':return sl((0,_shch(1500),1),(.01,mod(.08,(1,320,60)),.4))
    if v=='perg':q=t(.7);return sl((0,mod(.6,(1,2700,14),(.6,4350,20),(.3,6900,30)),.8),(0,treski(.25,14,2500,9500,40),.7),(.03,np.sin(PI2*100*q)*np.exp(-q*8)*(np.sin(PI2*17*q)>0),.25))
    q=t(1.);return sl((0,_shch(1500),.6),(.05,mod(1.,(1,1568,5),(.6,3136,8),(.35,4699,11),(.2,7050,16)),.8),(.05,(np.sin(PI2*100*q)+.6*np.sin(PI2*200*q)+.4*np.sin(PI2*400*q))*np.minimum(1,q/.05)*np.exp(-q*3.5),.16))
def pechat(v=None,d=None,i=0):                               # печатает на экране телефона; klava — на клавиатуре (запись); shtamp — ставит печать
    if v=='shtamp':return stamp()
    if v=='klava':x=ld(R+'keyboard_soft.mp3');return petlya(x[:,None],int(d*SR),2400)[:,0] if d else x[:int(1.2*SR)]
    return m_pechat(_x('pechat',i),d or 1.)
def serdce(v=None,d=None,i=0,n=None):                        # тук-тук; bystro — испуг
    s=.46 if v=='bystro' else .86;n=int(n or max(1,round((d or 2*s)/s)));q=t(.2);f=lambda lo,hi,k,c:nm(fil(sh(len(q)),lo,hi,2)*np.minimum(1,q/.012)*np.exp(-q*k))+c*mod(.2,(1,62,24),(.7,105,30));a=f(45,230,26,.5);b=f(60,310,36,.35)
    return fil(sl(*[(k*s+x,w,g) for k in range(n) for x,w,g in((0,a,1),(.3*min(1,s/.7),b,.7))]),None,420)
def tikane(v=None,d=None,i=0,dt=None):return m_tik(_x('tik',i,**(dict(_0=.8) if v=='budil' else {})),d or 2.,dt or (.25 if v=='budil' else .5))     # часы: тик-так; budil — чаще и звонче
# --- сверх списка: вещи из сценариев M12–M16 ---
def molniya(v=None,d=None,i=0):x=m_molniya(_x('molniya',i),d);return x[::-1] if v=='vniz' else x       # молния на сумке; vniz — расстегнул
def vibro(v=None,d=None,i=0):return m_vib(_x('vib',i),d or 1.4)                                    # телефон жужжит по столу
def kassa(v=None,d=None,i=0):q=t(.16);b=(np.sin(PI2*1980*q)+.25*np.sin(3*PI2*1980*q))*I(q,0,0,.004,1,.12,1,.13,0,.16,0);return b if v!='dva' else sl((0,b,1),(.42,b,1))   # пикнул сканер
def foto(v=None,d=None,i=0):return m_foto(_x('foto',i))                                            # щёлкнул камерой
def hrap(v=None,d=None,i=0):return m_hrap(_x('hrap',i),d)                                          # храпит: вдох с дребезгом, выдох
def shina(v=None,d=None,i=0):d=d or 1.3;q=t(d);return pol(q,I(q,0,5200,d,2300),.6)*np.minimum(1,q/.01)*np.exp(-q*2.2/d)*(1-.35*kv(np.sin(faza(I(q,0,34,d,12)))))*I(q,0,1,d-.2,1,d,0)      # спустило колесо
def velo(v=None,d=None,i=0):                                 # велозвонок; tresh — трещотка колеса
    if v=='tresh':d=d or 1.;return komn(sl(*[(a,korp(.03,1800,9000,8,260,.1,1.),rng.uniform(.7,1)) for a in np.arange(0,d-.04,.052)]),.2,-16)
    q=t(.9);b=lambda:sum(a*np.sin(PI2*f*q+a)*np.exp(-q*k) for a,f,k in((1,2790,7),(.7,2831,7),(.8,4950,10),(.6,7120,13),(.4,9800,18)));u=b();o=sl(*[(k*.021,u,.9**k) for k in range(9)],*[(.33+k*.021,u,.9**k) for k in range(9)]);return komn(o,.25,-15)
def shkvor(v=None,d=None,i=0):return m_shkvor(_x('shkvor',i),d or 2.)                              # чебурек или шашлык на жару
def kniga(v=None,d=None,i=0):return sl((0,nm(m_buh(_x('buh',i))),1),(.05,nm(bumaga('list',.3)),.25)) if v!='zahl' else komn(sl((0,fil(sh(int(.18*SR)),250,4500)*np.exp(-t(.18)*70),1),(0,nm(_hlop(.8)),.7)),.4,-10)   # упала; zahl — захлопнул
def zvonok(v=None,d=None,i=0):return m_zvonok(_x('zvonok',i,**(dict(_0=.95) if v=='lift' else {})),1 if v=='lift' else 2)     # дин-дон в дверь; lift — приехал лифт
def galka(v=None,d=None,i=0):                                # галочка карандашом: два росчерка из записи карандаша
    x=ld(A+'sfx/pencil_b.mp3');e=ogib(x,.02);a=int((.2+.23*i)*SR);k=a+int(np.argmax(e[a:a+int(.6*SR)]));z=lambda o,l:nm(x[max(0,k+int(o*SR)):][:int(l*SR)]*np.sin(np.pi*np.arange(int(l*SR))/int(l*SR))**.6)
    return fil(sl((0,z(-.04,.09),.7),(.1,z(-.02,.19),1)),350)
def budilnik(v=None,d=None,i=0):d=d or 1.4;q=t(d);p=q%.7;e=((p%.12)<.075)*(p<.47);return fil(np.tanh(2*np.sin(PI2*2040*q))+.3*np.sin(PI2*4080*q),500,7000)*uniform_filter1d(e*1.,int(.004*SR))
def lozhka(v=None,d=None,i=0):return m_lozhka(_x('lozhka',i))                                      # ложка по тарелке
def grohot(v=None,d=None,i=0):                               # всё посыпалось (с антресоли)
    d=d or 1.4;n=int(16*d);a=np.sort(rng.uniform(0,1,n)**1.4)*(d-.3);return komn(sl(*[(x,[lambda:_hlop(1.2),lambda:korp(.25,rng.uniform(200,600),6000,14,40,.4,.8),lambda:.7*_zvyak(rng.uniform(1300,2600)),lambda:korp(.2,120,1800,14,34,.6,.7)][k%4](),np.exp(-x*.9)*rng.uniform(.5,1)) for k,x in enumerate(a)]),.5,-9)
def korzina(v=None,d=None,i=0):return komn(sl(*[(a,_zvyak(1500*r)+.5*korp(.16,300,2600,10,50,.5,.4),g) for a,r,g in((0,1,1),(.05,1.13,.6),(.09,1.5,.4),(.13,.92,.5),(.21,1.05,.3),(.27,1.3,.2))]),.3,-13)        # звякнула проволочная корзина
def hrust(v=None,d=None,i=0,n=1):return m_hrust(_x('hrust',i),n)                                   # откусил чипсы; n=3 — жуёт
def krik(v=None,d=None,i=0):return myau('krik',d,i)
# --- М20: бабушка, гречка, таймер ---
_NT=dict(zip('C C# D D# E F F# G G# A A# B'.split(),range(12)))
def _hz(n):return 440*2**((_NT[n[:-1]]+12*(int(n[-1])+1)-69)/12)
def _garm(f,d,trem=6.,yark=.72):                             # аккордеон: два чуть расстроенных голоса
    q=t(d);o=sum(yark**k*np.sin(PI2*f*r*(k+1)*q+k) for r in(1,1.006,2.003) for k in range(9) if f*r*(k+1)<9000);return o*(1-.18*kv(np.sin(PI2*trem*q)))*np.minimum(1,q/.012)*np.minimum(1,(d-q)/.03).clip(0)
def tanec(v=None,d=None,i=0):                                # весёлый аккордеон из телефона, свой мотив; tel — тонко, как из динамика
    d=d or 3.;b=60/126;M=[(0,'E5',.5),(.5,'G5',.25),(.75,'F#5',.25),(1,'E5',.5),(1.5,'B4',.5),(2,'C5',.5),(2.5,'E5',.25),(2.75,'D5',.25),(3,'C5',.5),(3.5,'A4',.5),(4,'B4',.5),(4.5,'D5',.25),(4.75,'C5',.25),(5,'B4',.5),(5.5,'G4',.5),(6,'A4',.75),(6.75,'B4',.25),(7,'E5',1)];B=['A2','E3','A2','E3','G2','D3','E2','B2']
    z=[]
    for r in range(int(d/(8*b))+1):
        z+=[((r*8+a)*b,_garm(_hz(n),l*b*.92),.5) for a,n,l in M];z+=[((r*8+k)*b,_garm(_hz(n),b*.45,0,.55),.55) for k,n in enumerate(B)]+[((r*8+k+.5)*b,_garm(_hz(n)*2.5,b*.25,0,.5),.22) for k,n in enumerate(B)]
        z+=[((r*8+k/2)*b,fil(sh(int(.06*SR)),5000)*np.exp(-t(.06)*60),.35 if k%2 else .2) for k in range(16)]
    x=sl(*z)[:int(d*SR)];x=nm(x);x=fil(x,420,4200) if v=='tel' else x;q=t(len(x)/SR);return x[:len(q)]*np.minimum(1,(len(x)/SR-q)/.12).clip(0)
def muha(v=None,d=None,i=0):                                 # муха летит: жужжит, голос гуляет
    d=d or 1.6;q=t(d);f=190+26*np.sin(PI2*1.3*q+i)+14*np.sin(PI2*3.7*q);x=np.tanh(2.2*np.sin(faza(f)))+.5*np.sin(2*faza(f))+.3*np.sin(3*faza(f));return fil(x,160,3800)*(.35+.65*np.sin(PI2*.9*q+i)**2)*np.minimum(1,q/.12)*np.minimum(1,(d-q)/.2).clip(0)
def zerna(v=None,d=None,i=0):                                # сыплется гречка; odno — щёлкнуло одно зерно
    if v=='odno':return korp(.05,1500,7000,7,190,.3,.9)
    d=d or 1.4;return treski(d,int(900*d),1800,9000,150,lambda u:u)*.8+.25*fil(sh(int(d*SR)),2500,8000)*np.sin(np.pi*np.minimum(1,t(d)/d))**.4
def sekund(v=None,d=None,i=0):q=lambda f:korp(.05,f,9000,9,210,.2,1.1);return sl((0,q(1900),1),(.055,q(2700),.7))      # щёлк кнопкой секундомера
def taymer(v=None,d=None,i=0):                               # механический звонок; zavod — крутят, трещит
    if v=='zavod':d=d or .7;return sl(*[(a,korp(.03,1500,7000,7,260,.2,1.),.6+.4*(a/d)) for a in np.arange(0,d,.034)])
    d=d or 1.3;return komn(sl(*[(a,sum(g*np.sin(PI2*f*t(.3)+f)*np.exp(-t(.3)*k) for g,f,k in((1,2310,13),(.7,2358,13),(.6,3920,18),(.4,6150,24)))+.3*np.r_[fil(sh(480),2000),np.zeros(int(.3*SR)-480)],1) for a in np.arange(0,d-.05,.047)]),.25,-15)
def zarub(v=None,d=None,i=0):return komn(sl((0,korp(.09,260,3800,16,60,.5,1.1),1),(.03,m_skrip(_x('skrip',i),.16)*.4,1)),.2,-14)     # нож по дереву: тук и коротко скрипнуло
def radio(v=None,d=None,i=0):                                # радио на всю кухню: духовые и шипение, свой мотив
    d=d or 1.8;b=.19;M=['G4','G4','C5','E5','D5','C5','E5','G5','F5','E5','D5','B4','C5'];br=lambda f,l:(lambda q:np.tanh(1.7*sum(.8**k*np.sin(PI2*f*(k+1)*q+k*.4) for k in range(10) if f*(k+1)<8000)*np.minimum(1,q/.02)*np.minimum(1,(l-q)/.03).clip(0)))(t(l))
    x=sl(*[(k*b,br(_hz(n),b*.93)+.6*br(_hz(n)*.75,b*.93),1) for k,n in enumerate((M*3)[:int(d/b)+1])])[:int(d*SR)];q=t(len(x)/SR);x=fil(nm(x),380,3600)+.10*fil(sh(len(x)),2500,7000);return x*np.minimum(1,(len(x)/SR-q[:len(x)])/.06).clip(0)
def krysh(v=None,d=None,i=0):                                # крышка: звон об пол и юла всё быстрее; zvon — только удар
    f=[620,1130,1710,2480,3350,4620];q=t(1.6);u=sum(.8**k*np.sin(PI2*a*q+k)*np.exp(-q*(3.2+k*1.3)) for k,a in enumerate(f))+.5*np.r_[fil(sh(960),1500),np.zeros(len(q)-960)]
    if v=='zvon':return komn(u,.4,-12)
    d=d or 1.7;g=[];a=.5;st_=.17
    while a<d:g.append(a);a+=st_;st_=max(.028,st_*.86)
    return komn(sl((0,u,1),*[(a,u[:int(.12*SR)]*np.exp(-t(.12)*16),.5*(1-.5*a/d)) for a in g]),.4,-12)
def lyag(v=None,d=None,i=0):q=t(.34);k=lambda f:np.tanh(3*np.sin(faza(f*(1+.25*q/.34))))*(kv(np.sin(PI2*62*q))**2)*np.sin(np.pi*q/.34)**.6;return fil(sl((0,k(330),1),(.42,k(360),.9)),250,3200)      # ква-ква
def aplod(v=None,d=None,i=0):d=d or 1.6;return komn(sl(*[(a,fil(sh(int(.03*SR)),700*r,3600*r)*np.exp(-t(.03)*170),g) for a,r,g in zip(rng.uniform(0,d-.05,int(70*d)),rng.uniform(.7,1.5,int(70*d)),rng.uniform(.3,1,int(70*d)))]),.6,-8)*1.     # хлопают
def svistok(v=None,d=None,i=0):d=d or .5;q=t(d);return np.sin(faza(2650+90*np.sin(PI2*38*q)))*np.minimum(1,q/.02)*np.minimum(1,(d-q)/.04).clip(0)+.15*fil(sh(len(q)),2000,6000)
def _struna(f,d,sila=1.,yark=.5,gash=None):                     # щипок струны (Карплус — Стронг): f — частота, yark 0…1 — ногтем/подушечкой, gash — приглушить через столько секунд
    n=int(d*SR);b=.5 if f<200 else .36;T=SR/f-b;P=int(T);s=T-P;ex=fil(sh(P+2),None,1400+5200*yark,1);k=max(2,int(P*.19));ex=ex-np.r_[np.zeros(k),ex[:-k]]*.9;x=np.zeros(n);x[:len(ex)]=ex[:n]
    g=np.exp(-1./(f*(1.25 if f<150 else 1. if f<260 else .85)));a=np.zeros(P+3);a[0]=1;a[P]=-g*(1-b)*(1-s);a[P+1]=-g*((1-b)*s+b*(1-s));a[P+2]=-g*b*s;y=sg.lfilter([1.],a,x);y=y/(np.abs(y[:int(.05*SR)]).max()+1e-9)
    y=.55*y+.55*fil(y,85,240,1)+.35*fil(y,350,900,1);y*=np.minimum(1,np.arange(n)/40)
    if gash:q=np.arange(n)/SR;y*=np.where(q<gash,1,np.exp(-(q-gash)*28))
    return y*sila
STR6=(329.63,246.94,196.,146.83,110.,82.41)
def gitara(v=None,d=None,i=0,**_):                             # s1…s6 — одна открытая струна; b1…b6 — бой по первым струнам; ploho — мимо нот; ud — задел ухом; chizh — «Чижик-пыжик» (народная); chizh2 — он же с басом и аккордом; akk — чистый аккорд
    v=v or 's1';kt=lambda x:komn(x,.55,-13)
    if v[0]=='s' and v[1:].isdigit():return kt(_struna(STR6[int(v[1:])-1]*(1+.0006*i),d or 2.2,1,.55))
    if v[0]=='b' and v[1:].isdigit():k=int(v[1:]);return kt(sl(*[(j*.034,_struna(STR6[k-1-j],d or 2.4,.8,.5),1) for j in range(k)]))
    if v=='akk':return kt(sl(*[(j*.03,_struna(f,d or 2.6,.8,.5),1) for j,f in enumerate((130.81,164.81,196.,261.63,329.63))]))
    if v=='ploho':return kt(sl(*[(j*.05,_struna(f,d or 1.5,.8,.8,.5+.1*j),1) for j,f in enumerate((92.,117.5,155.,203.,239.,347.))],(0,_shch(700),.4),(.21,pol(t(.3),2600,.5)*np.exp(-t(.3)*12),.12)))
    if v=='ud':return kt(sl((0,_hlop(.3),.55),*[(.01+j*.012,_struna(f,d or 1.3,.5,.25),1) for j,f in enumerate((82.41,110.,146.83,196.))]))
    E,C,F,D,G,A_,B_=329.63,261.63,349.23,293.66,196.,220.,246.94;o=.235;M=[(0,E),(1,C),(2,E),(3,C),(4,F),(5,E),(6,D),(8,G),(9,G),(10,G),(11,A_),(11.5,B_),(12,C),(13,C),(14,C)]
    r=np.random.default_rng(5);krug=lambda a,bas:[(a+k*o+r.uniform(-.012,.014),_struna(f*(1+r.uniform(-.0015,.0015)),1.3 if k not in(6,14) else 2.,.9+.2*r.uniform(-1,1),.6),1) for k,f in M]+([(a+k*o+r.uniform(-.01,.01),_struna(f,1.5,.62,.3),1) for k,f in((0,130.81),(2,98.),(4,146.83/1.),(6,98.),(8,98.),(10,123.47),(12,130.81),(14,98.))] if bas else [])
    if v=='chizh':return kt(sl(*krug(0,0)))
    return kt(sl(*krug(0,1),*krug(16*o,1),*[(32*o+j*.036,_struna(f,2.6,.8,.5),1) for j,f in enumerate((130.81,164.81,196.,261.63,329.63))]))
def pustota(**_):return np.zeros(480)
SINT=dict(tick=tick,puff=puff,bad=bad,good=good,hit=thud,board=thud,chop=chop,stamp=stamp,roar=roar,off=off,crunch=crunch,paper=paper,voda=voda,plesk=plesk,odeyalo=odeyalo,bumaga=bumaga,rvet=rvet,skrip=skrip,dver=dver,dverca=dverca,holod=holod,poezd=poezd,uda=uda,svist=svist,shagi=shagi,vzdoh=vzdoh,otzhim=otzhim,zub_shchetka=zub_shchetka,dush=dush,chaynik=chaynik,golubi=golubi,myau=myau,klyuchi=klyuchi,lampochka=lampochka,pechat=pechat,serdce=serdce,tikane=tikane,molniya=molniya,vibro=vibro,kassa=kassa,foto=foto,hrap=hrap,shina=shina,velo=velo,shkvor=shkvor,kniga=kniga,zvonok=zvonok,galka=galka,budilnik=budilnik,lozhka=lozhka,grohot=grohot,korzina=korzina,hrust=hrust,krik=krik)
SINT.update(gitara=gitara,tanec=tanec,muha=muha,zerna=zerna,sekund=sekund,taymer=taymer,zarub=zarub,radio=radio,krysh=krysh,lyag=lyag,aplod=aplod,svistok=svistok);SINT['pop']=lambda i=0,**_:popw(*((330,820),(300,700),(380,950))[i%3]);SINT['dzyn']=lambda i=0,**_:dzyn((2350,2500)[i%2])
# записи владельца: файл, где у него пик
F={'whoosh':[('fast_whoosh.mp3',.13)],'tr_push':[('fast_whoosh.mp3',.13),('swoosh.mp3',.35)],'tr_zoom':[('swoosh.mp3',.35),('fast_whoosh.mp3',.13)],'tr_white':[('shock.mp3',.2)],'tr_iris':[('swoosh_deep_low.wav',.7)],'type':[('typing_mech.mp3',.05)],'notify':[('notify_2.mp3',.05)],
   'riser':[('riser_metallic.mp3',1.65)],'oplata':[('pay_success.mp3',.05)],'oof':[('oof.mp3',.1)],'uroven':[('level_up.mp3',.1)],'glitch':[('fast_glitch.mp3',.05)],'radar':[('radar_alarm.mp3',.05)],'type_tel':[('typing_iphone.mp3',.05)],'marker':[(A+'sfx/pencil_a.mp3',0)]}
F['tr_skvoz']=F['tr_zoom']
# громкость самого громкого места относительно голоса, дБ. Старые — как были (по мощности), новые — по слуху (взвешено)
LV=dict(pop=-13,tick=-15,puff=-12,bad=-13,good=-13,hit=-10,board=-10,whoosh=-16,tr_push=-12,tr_zoom=-10,tr_white=-9,tr_iris=-10,type=-14,marker=-15,chop=-11,stamp=-7,dzyn=-8,paper=-14,roar=-9,off=-11,crunch=-11,notify=-8,tr_page=-9,tr_shvab=-11,tr_chas=-10,tr_skvoz=-9,tr_pult=-15)
LN=dict(gitara=-7,tanec=-9,muha=-14,zerna=-13,sekund=-10,taymer=-11,zarub=-9,radio=-9,krysh=-9,lyag=-12,aplod=-13,svistok=-13,voda=-12,plesk=-8,odeyalo=-11,bumaga=-13,rvet=-9,skrip=-14,dver=-10,dverca=-10,holod=-17,poezd=-11,uda=-4,svist=-11,shagi=-14,vzdoh=-11,otzhim=-11,zub_shchetka=-14,dush=-14,chaynik=-12,golubi=-12,myau=-8,krik=-6,klyuchi=-12,lampochka=-11,pechat=-15,serdce=-10,tikane=-15,molniya=-12,vibro=-12,kassa=-14,foto=-11,hrap=-11,shina=-12,velo=-12,shkvor=-14,kniga=-9,zvonok=-11,galka=-14,budilnik=-13,lozhka=-14,grohot=-8,korzina=-14,hrust=-12,riser=-14,oplata=-10,oof=-8,uroven=-11,glitch=-13,radar=-13,type_tel=-15)
# звуки переходов (render.js сам пишет tr_<имя>): пик — в середине перехода
def shu(d,f0):q=t(d);n=np.convolve(sh(len(q)),np.ones(int(f0))/f0,'same');return nm(np.diff(np.r_[0,n]))*np.sin(np.pi*q/d)**1.5
def _shvab(**_):q=t(.7);return np.convolve(sh(len(q)),np.ones(9)/9,'same')*np.sin(PI2*3.1*q)**2*np.sin(np.pi*q/.7)
TR=dict(tr_page=(lambda:shu(.42,3),.24),tr_shvab=(_shvab,.35),tr_chas=(lambda:sl(*[(.06+k*.09,tick(),1) for k in range(6)]),.33),tr_pult=(lambda:sh(int(.2*SR))*np.exp(-t(.2)*9)*np.minimum(1,t(.2)/.01),.04),
 tr_voda=(lambda:sl((0,svist('niz',.5),.8),(.12,plesk(d=.9),1)),.2),tr_odeyalo=(lambda:odeyalo(d=.9),.32),tr_rvet=(lambda:rvet(d=.5),.3),tr_dver=(lambda:sl((0,_shch(1500),.5),(.05,svist('niz',.45),.8),(.3,_hlop(.5),.6)),.3),tr_poezd=(lambda:sl((0,svist('niz',.8),1),(.15,_stuk_k(),.6),(.29,_stuk_k(),.5),(.55,_stuk_k(),.4)),.4),
 tr_klyaksa=(lambda:sl((0,plesk('mal',.4),1),(.05,puzyri(.3,8,250,600),.5)),.05),tr_lastik=(lambda:sl(*[(k*.11,pol(t(.11),1900+300*(k%2),.5)*np.sin(np.pi*t(.11)/.11),1) for k in range(5)]),.27),tr_temno=(lambda:lampochka('pat'),.0),tr_shtorka=(lambda:svist(None,.45),.225),tr_bumaga=(lambda:bumaga('list'),.2))
for k in TR:LV.setdefault(k,None);LN[k]=-10
LV={k:v for k,v in LV.items() if v is not None}
PSEVDO=dict(udar='uda',step='shagi',shag='shagi',meow='myau',holodilnik='holod',kran='voda:kran',shtamp='stamp',stuk='dver:stuk',kapli='voda:kapli',murr='myau:murr',serdze='serdce',chasy='tikane',telefon='vibro',swoosh='svist',svist_niz='svist:niz',list='bumaga:list',shkaf='dverca:shkaf',tr_shtora='tr_shtorka',tr_list='tr_bumaga')
# ---------- фон места ----------
def petlya(m,N,k=2*SR):                                      # бесшовная петля
    if len(m)>=N:return m[:N]
    a=np.sqrt(np.linspace(0,1,k))[:,None];o=[m[:-k]];u=m[-k:]*a[::-1]+m[:k]*a;L=len(m)-k
    while L<N:o+=[u,m[k:-k]];L+=len(m)-k
    return np.concatenate(o)[:N]
def st(x,p=0.):x=x if x.ndim>1 else np.c_[x,x];return x*np.array([min(1,1-p),min(1,1+p)])
def shir(n,lo,hi):return fil(np.c_[sh(n),sh(n)],lo,hi)/np.sqrt((hi-lo)/24000)*.5   # широкий стереошум
def vol(q,T,lo):a=np.interp(q,np.arange(0,q[-1]+T,T),rng.uniform(lo,1,len(np.arange(0,q[-1]+T,T))));return uniform_filter1d(a,int(T*.6*SR))
def gomon(q,n=9,hi=2600):                                    # гул чужих разговоров: голос ролика кусками задом наперёд, разной высоты; слов не разобрать. Без голоса — из гармоник
    L=len(q)
    if GOLOS is None:
        o=np.zeros((L,2))
        for k in range(n):
            T=.21;m=int(q[-1]/T)+2;g=rng.uniform(0,1,m)*(rng.random(m)>.3);u=np.arange(m)*T;f=rng.choice([105,125,190,215])*(1+.12*np.sin(q*rng.uniform(1,2.5)+k));e=uniform_filter1d(np.interp(q,u,g),2400)
            o+=st(rech(q,f,[(np.interp(q,u,rng.uniform(330,750,m)),110,1),(np.interp(q,u,rng.uniform(900,2000,m)),170,.5)],.05,1.1,14)*e,rng.uniform(-.7,.7))
        return fil(o,180,hi)
    o=np.zeros((L,2))
    for k in range(n):
        h=rng.choice([.72,.8,.88,1.,1.13,1.26,1.4]);m=int(L*h)+9;a=int(rng.integers(0,max(1,len(GOLOS)-m)));w=np.resize(GOLOS[a:a+m],m)[::-1];o+=st(np.interp(np.arange(L)*h,np.arange(m),w),rng.uniform(-.8,.8))*rng.uniform(.4,1)
    o=fil(o,170,hi);return .4*o+eho(o,.9,-2)[:L]
def razb(q,o,gen,kazhd,g,r=.35):                             # разбросать редкие звуки по длине
    a=rng.uniform(.3,1.)*kazhd*.6
    while a<q[-1]-.2:
        x=gen();x=x*dB(rng.uniform(-6,0))*g/(np.sqrt((x**2).mean())+1e-9);k=int(a*SR);x=x[:len(o)-k];o[k:k+len(x)]+=st(x,rng.uniform(-.7,.7));a+=kazhd*rng.uniform(1-r,1+r)
    return o
def ptica():
    n=rng.integers(2,6);f=rng.uniform(2900,4600);return sl(*[(k*rng.uniform(.09,.13),np.sin(faza(f*(1+.18*np.sin(PI2*t(.07)/.07*rng.uniform(.5,1.2)))))*np.sin(np.pi*t(.07)/.07),1) for k in range(n)])
def mashina():q=t(4.5);u=np.exp(-((q-2.2)/.8)**2);return (pol(q,I(q,0,480,2,900,2.6,650,4.5,380),.8)+.4*np.sin(faza(I(q,0,92,2,96,2.6,82,4.5,78))))*u
def F_komnata(q):n=len(q);return shir(n,60,500)+.10*shir(n,1500,6000)+st(.03*np.sin(PI2*100*q)+.02*np.sin(PI2*200*q))
def F_noch(q):n=len(q);o=.55*shir(n,60,350)*vol(q,3,.5)[:,None]+.02*shir(n,2000,6000);x=fil(m_tik(_x('tik'),q[-1],1.),None,3200);o+=st(dl(nm(x),q)*.35,.3);return razb(q,o,lambda:fil(nm(m_ulica(_x('ulica'),5.,1))*np.sin(np.pi*t(5.)/5.),None,400),11,.25)
def F_sverchki(q):o=.02*shir(len(q),80,500)+st(nm(dl(m_sver(_x('sver'),q[-1]+.1),q))*.6,-.3);y=dl(nm(m_sver(_x('sver',_0=.75),q[-1]+.1)),q);return o+st(y*.15,.6)
def F_ulica(q):
    o=np.c_[dl(m_ulica(_x('ulica'),q[-1]+.1,max(1,int(q[-1]/3))),q),dl(m_ulica(_x('ulica'),q[-1]+.1,max(1,int(q[-1]/3))),q)];o=o/np.abs(o).max()*2.+.25*shir(len(q),60,900);return razb(q,o,ptica,4.5,.05)
def F_park(q):n=len(q);o=(.22*shir(n,300,1500)+.07*shir(n,2000,8000))*vol(q,1.8,.25)[:,None];razb(q,o,ptica,.9,.3);return razb(q,o,lambda:golubi(d=2.4),9,.2)
def F_avtobus(q):
    o=nm(m_avto(_x('avto'),q[-1]+.1))[:len(q)];o=st(o*1.6)+.35*shir(len(q),70,900)*vol(q,1.1,.55)[:,None];razb(q,o,lambda:treski(.4,24,500,3000,60),3.6,.10);return razb(q,o,lambda:shina(d=.7),13,.12)
def F_poezd(q):o=dl(m_poezd(_x('poezd'),q[-1]+.1),q);return st(nm(o)*2.)+.25*shir(len(q),50,700)*vol(q,1.5,.7)[:,None]
def F_metro(q):
    n=len(q);v=vol(q,3,.55);o=st(nm(dl(m_poezd(_x('poezd',_0=.15,_5=.5),q[-1]+.1),q))*1.6)*(.5+.5*v)[:,None]+.7*shir(n,80,1100)*v[:,None];return razb(q,o,lambda:rech(t(1.6),I(t(1.6),0,1700,1.6,1450),[(2100,600,1),(3600,700,.6)],.2,.5,5)*np.sin(np.pi*t(1.6)/1.6),9,.10)
def F_bassein(q):
    n=len(q);d=np.zeros((n,2));razb(q,d,lambda:fil(plesk('mal'),350),1.1,.4);razb(q,d,lambda:fil(plesk(),300),5.,.45);x=nm(dl(m_voda(_x('voda',_0=.2),q[-1]+.2),q));g=gomon(q,3,3000);y=nm(dl(m_plesk(_x('mal')),t(1.)));o=.8*d+.7*eho(d,2.4,-6,600,4500)[:n]+st(x*.9)+.10*shir(n,300,1600);return o+.05*g/np.sqrt((g**2).mean()+1e-9)
def F_voda(q):return st(nm(dl(m_voda(_x('voda'),q[-1]+.2),q)))+.15*shir(len(q),100,900)
def F_more(q):n=len(q);v=lambda q:.12+.88*np.sin(PI2*q/7.3)**6+.3*np.sin(PI2*q/11.1+1)**8;return shir(n,150,1400)*v(q)[:,None]+.6*shir(n,1200,7000)*(v(q-.7)**1.5)[:,None]
def _bez_tona(x):                                            # гул мотора: самый звонкий тон выше 200 Гц втрое тише, чтобы не пищал под голосом
    Z=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);m=(f>200)&(f<2000);p=f[m][np.abs(Z[m]).argmax()];return np.fft.irfft(Z*(1-.7*np.exp(-((f-p)/9)**2)),len(x))
def F_holodilnik(q):x=nm(_bez_tona(m_holod(_x('holod'),q[-1]+.1)));return st(dl(x,q))+.08*shir(len(q),100,700)
def F_magazin(q):
    n=len(q);g=gomon(q,6);o=.35*F_holodilnik(q)+.12*shir(n,150,1500)+1.*g/np.sqrt((g**2).mean()+1e-9)*.2;razb(q,o,kassa,3.3,.10);razb(q,o,korzina,6,.10);return o
def F_ofis(q):n=len(q);g=gomon(q,3,1800);x=pechat('klava',q[-1]+.2);x=dl(x,q)/np.sqrt((x**2).mean());o=.10*shir(n,90,700)+.02*shir(n,1000,4500)+.05*g/np.sqrt((g**2).mean()+1e-9)+st(x*.16*(vol(q,1.7,-1.)>-.2),.3);return razb(q,o,lambda:fil(vibro(d=.7),None,1500),14,.12)
def F_kafe(q):n=len(q);g=gomon(q,12,3400);o=1.*g/np.sqrt((g**2).mean()+1e-9)*.3+.12*shir(n,150,1400);razb(q,o,lozhka,2.3,.16);return razb(q,o,lambda:shkvor(d=1.6),6,.14)
def F_podezd(q):n=len(q);o=.7*shir(n,60,420)+st(sum(a*np.sin(PI2*f*q) for f,a in((100,.12),(147,.08),(200,.06))));return razb(q,o,lambda:eho(_hlop(.4),1.6,0)[:,0],8,.25)
def F_dozhd(q):n=len(q);x=treski(q[-1]+.1,int(260*q[-1]),1500,8000,70)[:n];return .8*shir(n,1200,8000)+.4*shir(n,150,900)*vol(q,2,.6)[:,None]+st(x)*.7
def F_dush(q):x=dush(d=q[-1]+1.2)[int(.4*SR):];return st(np.pad(x,(0,max(0,len(q)-len(x))))[:len(q)])+.3*shir(len(q),900,6000)
def F_odeyalo(q):return F_noch(q)*.7
# имя: (функция, громкость без голоса, эхо (длина сек, громкость дБ), срез верхов у звуков)
def F_pod_vodoy(q):                                          # под водой: глухой гул и пузыри
    o=.9*shir(len(q),35,260)*vol(q,2.5,.7)[:,None];return razb(q,o,lambda:puzyri(.8,14,180,700),1.7,.35)
GOLOS=None
MESTA=dict(komnata=(F_komnata,-26,(.35,-17),0),noch=(F_noch,-26,(.35,-17),0),sverchki=(F_sverchki,-24,None,0),ulica=(F_ulica,-20,None,0),park=(F_park,-21,None,0),avtobus=(F_avtobus,-19,(.25,-16),0),poezd=(F_poezd,-18,(.25,-16),0),metro=(F_metro,-19,(.5,-13),0),bassein=(F_bassein,-21,(2.4,-7),0),voda=(F_voda,-21,None,0),more=(F_more,-19,None,0),holodilnik=(F_holodilnik,-23,(.35,-17),0),magazin=(F_magazin,-20,(.8,-12),0),ofis=(F_ofis,-22,(.5,-15),0),kafe=(F_kafe,-21,(.5,-14),0),podezd=(F_podezd,-23,(1.5,-8),0),dozhd=(F_dozhd,-20,None,0),dush=(F_dush,-21,(.8,-9),0),odeyalo=(F_odeyalo,-23,None,1100),pod_vodoy=(F_pod_vodoy,-20,(1.2,-12),750))
FPS_=dict(room='komnata',kuhnya='holodilnik',street='ulica',bus='avtobus',train='poezd',pool='bassein',night='noch',shop='magazin',edet='ulica',dvor='ulica',pristan='ulica',golub='ulica',velosip='ulica',velodor='ulica',avtobus_ost='ulica',svetofor='ulica',cheburechnaya='ulica',ulica_sneg='ulica',okno1='ulica',dacha='park',mangal='park',parkgol='park',dvoe='park',balkon='park',ofisn='ofis',stellazh='magazin',korzina='magazin',kassa='magazin',mag_t='magazin',zavtrak='kafe',svadba='kafe',basseyn='bassein',lesenka='bassein',dorozhka='bassein',plovec='bassein',razdevalka='bassein',podvodoy='pod_vodoy',nyrok='pod_vodoy',vannaya='dush',kupe='poezd',poezd_noch='poezd',parovoz='poezd',plyazh='more',kuhnya30='holodilnik',kuh_razrez='holodilnik',iznutri='holodilnik',kvart='komnata',domkam='komnata',detskaya='komnata',prihozhaya='komnata',prih_antresol='komnata',sestra='komnata',vrach='komnata',skladn='komnata',temnota='noch',glaza_tmy='noch',tma='noch',boris_spit='noch',potolok='noch',zalgolovy='noch',okna30='noch',okno30='noch',palatka_detstva='odeyalo',palatka_korabl='odeyalo',lift='podezd',vanna='dush')
def fon(imya,d):
    global rng;imya=FPS_.get(imya,imya);rng=np.random.default_rng(zlib.crc32(('F'+imya).encode()));L=min(d+2.2,46.) if d>.1 else 3.;return petlya(MESTA[imya][0](t(max(L,6.))),int(d*SR))
# ---------- меры ----------
KW=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585],[1.,-2.,1.,1.,-1.99004745483398,.99007225036621]])
kw=lambda x:sg.sosfilt(KW,x,axis=0)                          # взвесить по слуху (BS.1770)
def ogib(x,s):e=x**2 if x.ndim==1 else (x**2).mean(1);return np.sqrt(np.maximum(uniform_filter1d(e.astype(np.float64),max(1,int(s*SR)),mode="constant"),0)+1e-14)
def lufs(st_):
    z=kw(st_)**2;b=int(.4*SR);h=int(.1*SR);c=np.r_[0,np.cumsum(z.sum(1),dtype=np.float64)];i=np.arange(0,max(1,len(z)-b),h);p=(c[np.minimum(i+b,len(z))]-c[i])/b;l=-.691+10*np.log10(p+1e-14)
    p=p[l>-70];g=-.691+10*np.log10(p.mean())-10;return -.691+10*np.log10(p[-.691+10*np.log10(p+1e-14)>g].mean())
def verhush(x):                                              # настоящий пик (между отсчётами), по отсчётам
    o=np.zeros(len(x));B_=SR*8
    for a in range(0,len(x),B_):
        s=max(0,a-64);z=np.abs(sg.resample_poly(x[s:a+B_+64],4,1,axis=0)).max(1);m=z[:len(z)//4*4].reshape(-1,4).max(1);o[a:a+B_]=m[a-s:a-s+min(B_,len(x)-a)]
    return o
def ogran(x,thr):                                            # ограничитель: видит пик за 4 мс, отпускает 90 мс
    pk=maximum_filter1d(verhush(x),3);b=48;n=len(pk)//b+1;m=np.pad(pk,(0,n*b-len(pk))).reshape(n,b).max(1);g=np.minimum(1,thr/np.maximum(m,1e-9));g=minimum_filter1d(g,9);o=np.empty(n);y=1.;k=1-np.exp(-.001/.09)
    for i,v in enumerate(g):y=v if v<y else y+(v-y)*k;o[i]=y
    o=uniform_filter1d(o,5);return x*np.interp(np.arange(len(x)),np.arange(n)*b+b/2,o)[:,None],o
# ---------- разбор имени: 'shagi:plitka:n=6:dt=.4', 'dush:4', 'svist:v=1,4,9,5,1', 'dver:hlop:p=-.5' ----------
def razbor(k):
    n,*m=k.split(':');
    if n in PSEVDO:n,*m0=PSEVDO[n].split(':');m=m0+m
    o={'v':None};p=0.
    for q in m:
        a=re.match(r'^(\w+)=(.+)$',q)
        if a and a[1]=='p':p=float(a[2])
        elif a and a[1]=='v':o['sk']=[float(z) for z in a[2].split(',')]
        elif a:o[a[1]]=float(a[2])
        elif re.match(r'^[\d.]+$',q):o['d']=float(q)
        elif q:o['v']=q
    return n,o,p
# зёрна случайности, на которых звук узнаётся лучше (urok/sborka/zvuk/zerna.py)
ZERNA={'myau':[120,101,118,119],
 'myau:vopros':[100,113,106,103],
 'myau:krik':[112,105,122,123],
 'myau:dovol':[100,121,118,123],
 'myau:murr':[116,117,122,107],
 'myau:ship':[120,105,118,123],
 'golubi':[100,113,110,123],
 'golubi:vzlet':[116,121,118,119],
 'klyuchi':[100,101,122,111],
 'klyuchi:pol':[100,121,118,119],
 'klyuchi:ishchet':[116,109,102,103],
 'klyuchi:zamok':[100,109,114,119],
 'plesk':[108,117,114,115],
 'plesk:mal':[104,105,106,107],
 'plesk:bomb':[100,113,106,107],
 'voda':[112,109,110,107],
 'voda:kran':[112,109,106,107],
 'bumaga':[100,113,106,103],
 'bumaga:myat':[100,113,110,107],
 'rvet':[104,109,106,103],
 'skrip':[112,105,114,115],
 'skrip:pol':[104,101,106,107],
 'dver':[108,101,110,103],
 'dver:hlop':[108,105,110,115],
 'dver:stuk':[100,109,106,115],
 'dverca:shkaf':[108,113,110,103],
 'dverca':[108,113,106,115],
 'holod':[108,101,110,107],
 'poezd':[108,109,110,103],
 'poezd:gudok':[104,105,102,107],
 'uda':[104,105,114,111],
 'shagi':[100,105,102,111],
 'shagi:plitka':[100,101,114,103],
 'shagi:kover':[100,101,106,115],
 'shagi:asfalt':[112,113,102,107],
 'shagi:sneg':[112,113,110,103],
 'shagi:trava':[104,101,102,103],
 'shagi:voda':[104,105,106,103],
 'vzdoh':[108,109,110,107],
 'vzdoh:vyd':[108,109,102,107],
 'vzdoh:ah':[108,101,102,111],
 'otzhim':[104,105,102,103],
 'zub_shchetka':[104,109,110,107],
 'dush':[100,109,102,111],
 'chaynik':[104,101,102,107],
 'chaynik:svist':[100,101,102,103],
 'pechat':[104,101,102,107],
 'serdce':[104,101,102,107],
 'tikane':[100,105,106,103],
 'molniya':[104,101,102,103],
 'vibro':[100,101,102,111],
 'foto':[104,109,110,103],
 'hrap':[100,101,106,107],
 'shina':[100,105,106,111],
 'velo':[108,109,110,111],
 'shkvor':[108,101,110,111],
 'kniga':[108,101,102,111],
 'kniga:zahl':[100,105,110,111],
 'zvonok':[100,105,106,103],
 'galka':[108,101,102,111],
 'lozhka':[108,109,102,111],
 'grohot':[104,105,106,111],
 'korzina':[104,105,110,103],
 'hrust':[108,105,106,103]}
KESH={}
def zvuk(k,i,VR,VK):
    """волна нужной громкости (без поправки g) и где у неё пик; громкость — от голоса ролика"""
    global rng;n,o,p=razbor(k);nov=n not in LV;var=i%{'pop':3,'marker':1}.get(n,4)
    if (k,var) in KESH:return KESH[k,var]
    zr=ZERNA.get(n+(':'+o['v'] if o.get('v') else ''));rng=np.random.default_rng(zr[var%4] if zr else zlib.crc32(f'{k}{var}'.encode()));pik=0.
    if n in F:
        f,pik=F[n][i%len(F[n])];x=ld(f if f[0]=='/' else R+f,1,0,1. if n=='marker' else o.get('d'));
        if 'deep' in f:x=x[:int(1.3*SR)]*np.linspace(1,0,int(1.3*SR))**.5
        var=i%len(F[n])
    elif n in TR:x=TR[n][0]();pik=TR[n][1]
    else:
        x=SINT[n](**{**o,'i':var})
        if n=='svist':pik=(np.argmax(o['sk'])+.5)/30 if o.get('sk') else len(x)/SR/2
    x=np.asarray(x,float).copy()
    if nov:
        x=fil(np.r_[np.zeros(96),x,np.zeros(960)],35)[96:];a=min(48,len(x)//4);x[:a]*=np.linspace(0,1,a)
    b=min(int(.012*SR),len(x)//4)
    if nov and np.abs(x[-int(.06*SR):-int(.01*SR)]).max(initial=0)>.012*np.abs(x).max():b=max(b,int(.4*len(x)) if n in('lampochka','zvonok','velo') else b*3)   # хвост ещё звенит — сводим мягко
    x[-b:]*=np.linspace(1,0,b)**(2 if b>.1*SR else 1)
    e=ogib(np.pad(x,2400),.03).max();l=LV[n] if not nov else LN[n];x=x/e*VR*dB(l)                     # по мощности — как в audio.py
    w=ogib(np.pad(kw(x),4800),.05).max()/VK
    if nov:x=x*dB(l)/w;x*=min(1,VR*1.2/ogib(np.pad(x,2400),.03).max());w=ogib(np.pad(kw(x),4800),.05).max()/VK   # новые — по слуху; низ не раздуваем
    KESH[k,var]=r=(x.astype(np.float32),0. if n=='svist' and o.get('sk') else pik,p,float(D(w)));return r
def isvestno(k):n=razbor(k)[0];return n in SINT or n in F or n in TR
# ---------- сборка ----------
def plavno(N,okna,vh,vyh,niz=0.,zar=0.):                     # множитель: в окнах [a,b] падает до niz, плавно
    g=np.ones(N,np.float32)
    for a,b in okna:
        i=max(0,int((a-vh-zar)*SR));j=min(N,int((b+vyh)*SR));q=np.arange(i,j)/SR
        if j>i:u=np.interp(q,[a-vh-zar,a-zar,b,b+vyh],[0,1,1,0]);u=u*u*(3-2*u);g[i:j]=np.minimum(g[i:j],1-(1-niz)*u)
    return g
def ustup(x,pr,db):                                           # под голосом: тише на db и ещё -5 дБ там, где разборчивость (1–4,5 кГц)
    if not x.any():return x
    return ((x-.44*pr[:,None]*fil(x,1000,4500,1))*dB(db*pr)[:,None]).astype(np.float32)
def prised(voice,VR):                                        # 1 — голос звучит, 0 — молчит; вход VHOD, выход VYHOD, на 0,1 с раньше слова
    s=480;e=ogib(voice,.02)[::s];on=(e>max(.006,VR*.11)).astype(float);m=int(MOST*SR/s);on=minimum_filter1d(maximum_filter1d(on,m),m);on=np.r_[on[10:],np.zeros(10)];z=0.;g=np.empty(len(on))
    for i,q in enumerate(on):z+=(q-z)*(1-np.exp(-.01/(VHOD if q>z else VYHOD)));g[i]=z
    return np.interp(np.arange(len(voice)),np.arange(len(g))*s,g).astype(np.float32)
def jz(p,d):
    if not os.path.exists(p):return d
    try:return json.load(open(p))
    except Exception as e:raise SystemExit(f'{p}: не читается ({e})')
def sobrat(papka,stems=None):
    S=papka.rstrip('/')+'/m/';DUR=float(open(S+'dur.txt').read());N=int(DUR*SR);v=ld(S+'golos.wav',1);voice=np.zeros(N,np.float32);voice[:min(N,len(v))]=v[:N];zam=[]
    global GOLOS;GOLOS=voice[np.abs(uniform_filter1d(np.abs(voice),SR//2))>.01]
    a=voice[np.abs(voice)>.02];VR=float(np.sqrt(np.mean(a**2)));kv_=kw(voice);e=ogib(voice,.05);VK=float(np.sqrt(np.mean(kv_[e>VR*.3]**2)));PV=np.abs(voice).max()
    pr=prised(voice,VR)
    # окна тишины: [t0,t1] — молчит музыка; [t0,t1,"vse"] — и музыка, и фон места
    tih=jz(S+'tishina.json',[]);gm=plavno(N,[(q[0],q[1]) for q in tih],.25,.6);gf=plavno(N,[(q[0],q[1]) for q in tih if len(q)>2 and q[2]=='vse'],.25,.5)
    # звуки
    fx=np.zeros((N,2),np.float32);dl_=np.zeros((N,2),np.float32);ud=np.zeros((N,2),np.float32);last={};cn={};n=0;pauz=[];prizh=[]
    for ev in sorted(json.load(open(S+'s.json')),key=lambda q:q['t']):
        k,T,gg=ev['k'],ev['t'],ev.get('g',0);b=razbor(k)[0]
        if not isvestno(k):zam.append(k);k='tr_push' if k.startswith('tr_') else 'pop';b=k
        gap={'pop':.4,'tick':.1,'paper':.3,'marker':.5,'whoosh':.3,'tr_push':.1,'shagi':.12}.get(b,.05)
        if T-last.get(b,-9)<gap:continue
        if b in('pop','tick') and any(0<=T-last.get(q,-9)<.05 for q in('hit','bad','good','uda')):continue
        last[b]=T;x,pik,pan,gr=zvuk(k,cn.get(b,0),VR,VK);cn[b]=cn.get(b,0)+1
        if gr+gg>POTOLOK+.05:prizh.append(k);gg=POTOLOK-gr
        i=int((T-pik)*SR);o=max(0,-i);i=max(0,i);x=x[o:o+max(0,N-i)]*float(dB(gg));n+=1
        if o and len(x)>96:x[:96]*=np.linspace(0,1,96)
        if i+len(x)>=N and len(x)>4800:x[-4800:]*=np.linspace(1,0,4800)
        q=ud if b=='uda' else dl_ if len(x)>1.2*SR else fx;q[i:i+len(x)]+=st(x,pan)
        if b=='uda':pauz.append((T-.15,T-.004))
    fx+=ustup(dl_,pr,-4)
    # фон места: стыки 0,4 с, соседние куски переливаются; звуки внутри места получают его эхо
    F_=np.zeros((N,2),np.float32);kuski=sorted(jz(S+'fon.json',[]));mo=np.zeros((N,2),np.float32)
    for q in kuski:
        a,b,im=max(0.,float(q[0])),min(DUR,float(q[1])),FPS_.get(q[2],q[2]);u=float(q[3]) if len(q)>3 else 0.
        if im not in MESTA:zam.append('фон '+str(im));continue
        if b-a<.1:continue
        ur=MESTA[im][1]+u if u>-18 else u;s=.2;i=max(0,int((a-s)*SR));j=min(N,int((b+s)*SR));w=fon(im,(j-i)/SR);m=min(len(w),j-i);w=w[:m];j=i+m;qq=np.arange(i,j)/SR
        ok=np.sqrt(np.clip(np.interp(qq,[a-s,a+s],[0,1]) if a>.05 else np.minimum(1,qq/.3+.0),0,1)*np.clip(np.interp(qq,[b-s,b+s],[1,0]) if b<DUR-.05 else 1,0,1))[:,None].astype(np.float32)
        F_[i:j]+=w*ok*float(VK*dB(min(ur,-12.))/np.sqrt(np.mean(kw(w)**2)));eh,srez=MESTA[im][2],MESTA[im][3]
        if srez:fx[i:j]=fx[i:j]*(1-ok)+fil(fx[i:j],None,srez)*ok
        if eh:z=eho(fx[i:j]*ok,*eh)[:N-i];mo[i:i+len(z)]+=z;z=eho(ud[i:j]*ok,eh[0],eh[1]-3)[:N-i];mo[i:i+len(z)]+=z
    fx+=mo;gu=plavno(N,pauz,.03,.4,.04)
    e=np.repeat(maximum_filter1d(ogib(kw(fx),.05)[::48],41),48)[:N];e=np.pad(e,(0,N-len(e)),'edge');g=np.minimum(1,VK*dB(POTOLOK)/np.maximum(e,1e-9));g=uniform_filter1d(minimum_filter1d(g[::48],15),15);fx*=np.interp(np.arange(N),np.arange(len(g))*48,g)[:,None].astype(np.float32);sum_pr=float((g<.98).mean())
    fx=fx*gu[:,None]+ud
    F_=ustup(F_,pr,-6)*(gf*gu)[:,None].astype(np.float32)
    m=petlya(ld(A+'music/wisps_of_whorls.mp3',2)[:-5*SR],N,3*SR);g=np.ones(N,np.float32);g[:SR]=np.linspace(0,1,SR);g[-3*SR:]=np.linspace(1,0,3*SR);m*=float(VR*dB(MUZ)/np.sqrt(np.mean(m**2)))
    m*=(g*gm*gu*dB(PRISED*pr))[:,None].astype(np.float32);go=np.c_[voice,voice]
    if stems is not None:stems.update(golos=go,muzyka=m,fon=F_,zvuki=fx,pr=pr,VR=VR,VK=VK)
    print(f'звуков {n} музыка под голосом {MUZ+PRISED:.0f} в паузах {MUZ:.0f} дБ, фон кусков {len(kuski)}, тишин {len(tih)}, ударов {len(pauz)}, прижато звуков {len(prizh)} (сумма прижата {100*sum_pr:.1f} % времени)')
    if zam:print('НЕ ЗНАЮ ТАКИХ (поставлен запасной):',*sorted(set(zam)))
    return S,go,m+F_+fx
def zapis(st_,out):                                          # один множитель на весь ролик + ограничитель пиков; сначала сходимся в памяти, потом пишем и проверяем готовый файл
    g=dB(CEL-lufs(st_));thr=PIK-.5
    for k in range(3):
        for _ in range(4):
            y,gr=ogran((st_*g).astype(np.float32),dB(thr));z=CEL-lufs(y)
            if abs(z)<.06:break
            g*=dB(z*1.25)
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','aac','-b:a','256k',out],input=y.astype(np.float32).tobytes(),check=True)
        r=subprocess.run(['ffmpeg','-nostats','-i',out,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;I_=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]);P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
        if abs(I_-CEL)<=.15 and P<=PIK:break
        thr-=max(0,P-PIK+.1)
    print(f'итог {I_:.1f} LUFS, пик {P:.1f} дБ; ограничитель: сильнее всего {D(gr.min()):.1f} дБ, трогал {100*(gr<.97).mean():.1f} % времени'+('' if abs(I_-CEL)<=.3 and P<=PIK else '  <<< НЕ СОШЛОСЬ'));return y
def wav(f,x):x=x if x.ndim>1 else x[:,None];subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(x.shape[1]),'-i','-',f],input=np.asarray(x,np.float32).tobytes(),check=True)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='--spisok':print('звуки:',*sorted([*SINT,*F,*TR]),'\nфоны:',*MESTA)
    elif a[0]=='--proba':wav(a[1],zvuk(a[2],int(a[3]) if len(a)>3 else 0,.12,.12)[0]*2)
    elif a[0]=='--fon':w=fon(a[2],float(a[3]) if len(a)>3 else 12.);wav(a[1],w*.1/np.sqrt(np.mean(kw(w)**2)))
    else:
        S,go,ost=sobrat(a[0]);zapis(ost if len(a)>1 else go+ost,S+'mix.m4a')
