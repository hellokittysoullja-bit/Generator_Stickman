import podbor as P;from podbor import *
def m_molniya(x):
    d=E(.4,.9,x[0]);q=t(d);f=I(q,0,E(50,300,x[1]),d*.6,E(100,500,x[2]),d,E(150,700,x[3]))*(1+.5*x[4]*nm(fil(sh(len(q)),None,60)));p=np.diff(np.floor(np.cumsum(f)/SR),prepend=0)*rng.uniform(.2,1,len(q));w=t(.01);z=sg.oaconvolve(p,sh(len(w))*np.exp(-w*E(300,2500,x[5])))[:len(q)]
    return komn((nm(fil(z,E(500,3000,x[6]),E(5000,15000,x[7])))+1.2*x[8]*pol(q,I(q,0,E(1000,5000,x[9]),d,E(1500,9000,x[10])),.4+.8*x[11]))*I(q,0,0,.02,.7,d*.85,1,d,0)*(1-.7*x[12]*(1-nm(np.abs(fil(sh(len(q)),None,25))))),.25,-24+16*x[13])
def m_shkvor(x):
    d=2.;q=t(d);return ((.1+x[0])*pol(q,E(2500,9000,x[1]),.4+.9*x[2])*(1-.9*x[3]*(1-nm(np.abs(fil(sh(len(q)),None,E(8,90,x[4]))))))+2*x[5]*treski(d,int(E(40,1500,x[6])*d),E(700,4000,x[7]),14000,E(40,220,x[8]))+x[9]*dl(puzyri(d,int(E(10,200,x[10])*d),E(200,900,x[11]),3000),q)+x[12]*fil(sh(len(q)),200,E(700,2500,x[13])))*I(q,0,0,.03,1,d-.3,.8,d,0)
def m_poezd(x):
    d=2.6;q=t(d);sk=E(.6,1.3,x[0]);o=(.2+x[1])*nm(fil(sh(len(q)),E(30,120,x[2]),E(250,900,x[3])))*(1-.6*x[4]*kv(np.sin(PI2*q/sk)))+x[5]*pol(q,E(600,3000,x[6]),.4+x[7])*(1-.5*x[8]*kv(np.sin(PI2*2*q/sk)))+.4*x[9]*sum(np.sin(PI2*f*q)*g for f,g in((E(60,140,x[10]),1),(E(140,300,x[10]),.7)))
    for a_ in np.arange(.05,d-1,sk):
        for dt,g in((0,1),(.08+.12*x[11],.8),(.4*sk,.5),(.4*sk+.08+.12*x[11],.45)):
            y=korp(.25,E(60,400,x[12]),E(800,4000,x[13]),14,E(15,60,x[14]),.6,.9*x[15])*g*(.2+x[16])*rng.uniform(.8,1);k=int((a_+dt)*SR);o[k:k+len(y)]+=y[:len(o)-k]
    return komn(o,.4,-24+18*x[17])*I(q,0,0,.1,1,d-.1,1,d,0) if 0 else (komn(o,.4,-24+18*x[17])[:len(q)])
def m_gomon(x):
    q=t(2.);o=np.zeros(len(q));n=int(4+9*x[0])
    for k in range(n):
        T=E(.12,.26,x[1]);m=int(q[-1]/T)+2;g=rng.uniform(.2,1,m)*(rng.random(m)>.15+.3*x[2]);u=np.arange(m)*T+rng.uniform(0,T);f=rng.uniform(E(90,150,x[3]),E(170,300,x[4]))*np.interp(q,np.arange(0,3.3,.3),rng.uniform(1-.3*x[5],1+.3*x[5],11));e=uniform_filter1d(np.interp(q,u,g)*kv(np.sin(PI2*(q-u[0])/T))**x[6],1200)
        o+=(rech(q,f,[(np.interp(q,u,rng.uniform(300,850,m)),90+80*x[7],1),(np.interp(q,u,rng.uniform(900,2200,m)),150,.3+.7*x[8]),(2700,300,x[9]*.7)],.02+.15*x[10],.4+.8*x[11],22)*e+.25*x[12]*pol(q,5000,.6)*np.roll(e,3000)**3)*rng.uniform(.3,1)
    return fil(komn(o,.4+.8*x[13],-20+18*x[14]),150,E(1500,6000,x[15]))
def m_murr(x):
    d=3.;q=t(d);g=np.arange(0,d+.1,.1);f=E(18,40,x[0])*(1+.2*x[1]*np.interp(q,g,rng.uniform(-1,1,len(g))));p=np.exp(-((faza(f)/PI2)%1)*E(1,9,x[2]));v=np.sin(PI2*E(.3,1.,x[3])*q);return komn((fil(sh(len(q)),E(40,200,x[4]),E(300,1500,x[5]))+x[6]*pol(q,E(500,3000,x[7])*(1+.4*x[8]*v),.8)+x[9]*nm(rech(q,f,[(E(150,500,x[10]),100,1),(1100,300,.5)],0,.4+.8*x[11],50)))*p*(1-.6*x[12]*(1-np.abs(v)))*(1-.6*x[13]*(v>0))*I(q,0,0,.2,1,d-.3,1,d,0),.25,-24+14*x[14])
def m_dver(x):                                               # закрылась/хлопнула
    q=t(.6);b=korp(.6,E(50,180,x[0]),E(900,5000,x[1]),int(8+14*x[2]),E(12,60,x[3]),.3+x[4],1.2*x[5])+x[6]*fil(sh(len(q)),E(60,200,x[7]),E(500,3000,x[8]))*np.exp(-q*E(10,60,x[9]));c=korp(.08,E(500,2000,x[10]),8000,10,E(80,250,x[11]),.2,1.)
    return komn(sl((.05,b,1),(.05-.05*x[12]*.9,c,x[13]),(.05+.02+.12*x[14],c,x[15]),(.07+.1*x[16],b,.5*x[17])),E(.25,1.3,x[18]),-20+18*x[19])
def m_dvstuk(x):
    return komn(sl(*[(a_,korp(.2,E(80,400,x[0]),E(900,5000,x[1]),int(6+14*x[2]),E(20,100,x[3]),.2+x[4],1.2*x[5]),g) for a_,g in zip(np.arange(4)*E(.13,.28,x[6]),(.8,.9,1,.9))]),E(.2,1.2,x[7]),-22+18*x[8])
def m_lozhka(x):
    R_=[1]+[1+rng.uniform(.3,1.)*k for k in range(1,int(4+6*x[0]))];n=int(3+10*x[1]);f=E(700,3500,x[2]);return komn(sl(*[(rng.uniform(0,1.2),mod(.35,*[(rng.uniform(.2,1),min(f*r*rng.uniform(.95,1.05),15000),E(12,120,x[3])*(1+.2*r)) for r in R_])+x[4]*korp(.35,E(200,900,x[5]),6000,10,E(40,150,x[6]),.4,1.)+x[7]*fil(sh(int(.35*SR)),2500)*np.exp(-t(.35)*E(80,400,x[8])),rng.uniform(.2,1)) for k in range(n)]),E(.2,.8,x[9]),-24+16*x[10])
def m_voda(x):
    d=2.2;q=t(d);md=lambda b:1-.9*x[3]*(1-nm(np.abs(fil(sh(len(q)),None,E(5,60,b)))));return ((.1+x[0])*pol(q,I(q,0,E(300,1200,x[1]),d,E(700,3000,x[2])),.25+.8*x[4])*md(x[5])+1.6*x[6]*dl(puzyri(d,int(E(30,900,x[7])*d),E(200,800,x[8]),E(1500,6000,x[9])),q)+x[10]*dl(puzyri(d,int(E(10,120,x[11])*d),E(120,400,x[12]),1000),q)+x[13]*pol(q,E(2500,8000,x[14]),.9)*md(x[15])+x[16]*treski(d,int(600*d),2500,12000,90))*I(q,0,0,.08,1,d-.25,1,d,0)
def m_zub(x):
    d=2.;q=t(d);f=E(2.5,7,x[0]);ph=(f*q)%1;z=np.floor(f*q)%2;e=np.sin(np.pi*ph)**E(.3,2,x[1]);return komn(((.2+x[2])*pol(q,np.where(z>0,E(1500,6000,x[3]),E(1500,6000,x[4])),.3+.9*x[5])+x[6]*pol(q,np.where(z>0,E(500,1600,x[7]),E(500,1600,x[8])),.3+.4*x[9])+1.5*x[10]*treski(d,int(E(80,2500,x[11])*d),E(700,3000,x[12]),13000,E(50,220,x[13])))*e*(.4+.6*(1-x[14]*z)),.25,-24+14*x[15])
def m_hrust(x):
    d=.6;q=t(d);y=np.zeros(int(1.6*SR))
    for a_ in (.05,.5,.95):
        n=int(E(20,900,x[0]));w=t(.03);k=(rng.beta(1+x[1],1+4*x[2],n)*E(.08,.45,x[3])*SR).astype(int);p=np.zeros(len(q));np.add.at(p,k,rng.pareto(1+3*x[4],n)*rng.choice([-1,1],n));z=sg.oaconvolve(p,sh(len(w))*np.exp(-w*E(150,1500,x[5])))[:len(q)];z=nm(fil(z,E(300,2500,x[6]),E(5000,15000,x[7])))+x[8]*nm(fil(z,120,900));i=int((a_+rng.uniform(0,.05))*SR);y[i:i+len(z)]+=z*rng.uniform(.6,1)
    return komn(y,.2,-26+16*x[9])
P.M.update(molniya=(m_molniya,14,'Zipper (clothing)'),shkvor=(m_shkvor,14,'Sizzle|Frying (food)'),poezd=(m_poezd,18,'Train|Rail transport|Railroad car, train wagon'),gomon=(m_gomon,16,'Chatter|Crowd|Hubbub, speech noise, speech babble|Conversation'),murr=(m_murr,15,'Purr'),dver=(m_dver,20,'Door|Slam'),dvstuk=(m_dvstuk,9,'Knock'),lozhka=(m_lozhka,11,'Dishes, pots, and pans|Cutlery, silverware'),voda=(m_voda,17,'Pour|Fill (with liquid)|Water tap, faucet|Trickle, dribble'),zub=(m_zub,16,'Toothbrush'),hrust=(m_hrust,10,'Crunch|Chewing, mastication|Crushing'))
if __name__=='__main__':P.glav(sys.argv[1:])
