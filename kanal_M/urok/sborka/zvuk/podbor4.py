import podbor3 as B3;from podbor3 import *
def m_zvonok(x):                                             # дин-дон
    q=t(1.4);R_=[1]+[E(1.3+k*.9,1.9+k*1.2,x[4+k]) for k in range(4)];b=lambda f:sum(g*np.sin(PI2*f*r*q)*np.exp(-q*E(1.5,14,x[2])*(1+(r-1)*x[3])) for r,g in zip(R_,[1]+[1.2*x[8+k] for k in range(4)]))*np.minimum(1,q/.0015)+x[12]*fil(sh(len(q)),2000)*np.exp(-q*200)
    f=E(400,1100,x[0]);return komn(sl((0,b(f),1),(E(.25,.7,x[13]),b(f*E(.72,.85,x[1])),.9)),.7,-24+18*x[14])
def m_sver(x):                                               # сверчок
    d=2.5;q=t(d);T=E(.25,1.1,x[0]);n=int(2+5*x[1]);p=np.zeros(len(q));w=E(.008,.03,x[2]);st_=w*E(1.2,2.5,x[3])
    for a_ in np.arange(.05,d,T):
        for k in range(n):p+=np.exp(-((q-a_-k*st_)/(w*.45))**2)
    f=E(2500,6000,x[4]);y=np.sin(faza(f*(1+.02*x[5]*p)))+.3*x[6]*np.sin(2*faza(np.full(len(q),f)));return komn(y*p+.05*x[7]*pol(q,E(2500,6000,x[8]),.6)+.3*x[9]*fil(sh(len(q)),100,600),.4,-28+18*x[10])
def m_holod(x):                                              # гул мотора
    d=3.;q=t(d);f=E(45,120,x[0]);y=sum((.05+x[1+k])*np.sin(PI2*f*r*q+k)*(1+.2*x[7]*np.sin(PI2*(.5+.4*k)*q+k)) for k,r in enumerate((1,2,3,4,6,8)))*.4+(.05+x[8])*pol(q,E(150,900,x[9]),.5+x[10])+.6*x[11]*pol(q,E(900,4000,x[12]),.5+x[13]);return komn(y,.3,-24+14*x[14])[:len(q)]
def m_gudok(x):
    d=1.6;q=t(d);f=E(200,420,x[0]);y=sum(rech(q,f*r*(1-.05*x[9]*np.exp(-q*12)),[(E(400,1200,x[1]),E(200,800,x[2]),1),(E(1200,2600,x[3]),500,x[4]),(E(2600,5000,x[5]),900,x[6])],.0,.2+x[7])*g for r,g in((1,1),(E(1.15,1.22,x[8]),.9),(E(1.3,1.4,x[8]),.85),(1.6,.7*x[10])))
    return komn((np.tanh(E(.3,3,x[11])*y)+.3*x[12]*pol(q,2500,1.))*I(q,0,0,.1,1,d-.35,.9,d,0),E(.6,2.2,x[13]),-22+20*x[14])
def m_foto(x):
    c=lambda k:korp(.07,E(500,2500,x[k]),E(4000,14000,x[k+1]),12,E(90,350,x[k+2]),x[k+3]*.6,1.2);w=t(.18);return komn(sl((0,c(0),1),(.01+.05*x[8],c(4),x[9]),(.03+.25*x[10],c(4),.3+x[11]),(.02,pol(w,E(1500,7000,x[12]),.8)*np.sin(np.pi*w/.18)*(1-.7*x[13]*kv(np.sin(PI2*E(30,140,x[14])*w))),x[15]),(.05+.25*x[10],c(0),x[16])),.25,-26+16*x[17])
def m_chay(x):
    d=2.6;q=t(d);md=lambda b:1-.95*x[3]*(1-nm(np.abs(fil(sh(len(q)),None,E(5,60,b)))));return ((.1+x[0])*nm(fil(sh(len(q)),E(60,200,x[1]),E(400,1500,x[2])))*md(x[4])+1.6*x[5]*dl(puzyri(d,int(E(30,600,x[6])*d),E(100,400,x[7]),E(600,2500,x[8])),q)+.5*x[9]*pol(q,E(2000,7000,x[10]),.9))
def m_avto(x):                                               # автобус внутри
    d=3.;q=t(d);g=np.arange(0,d+.5,.5);f=E(18,45,x[0])*np.interp(q,g,rng.uniform(1-.3*x[1],1+.3*x[1],len(g)));ph=faza(f);y=sum((.05+x[2+k])*np.sin(r*ph+r)*(1+.4*np.sin(PI2*f*q*.5)*x[8]) for k,r in enumerate((1,2,3,4,6,9)))*.5+(.1+x[9])*nm(fil(sh(len(q)),50,E(200,1200,x[10])))+x[11]*.8*pol(q,E(700,3000,x[12]),.9)*(.6+.4*np.sin(ph));return y+0*q
def m_ulica(x):                                              # машины мимо
    d=3.;q=t(d);y=(.1+x[0])*nm(fil(sh(len(q)),50,E(200,900,x[1])))
    for k in range(2):
        c=rng.uniform(.6,2.4);u=1/(1+((q-c)/E(.2,1.2,x[2]))**2);y+=(pol(q,E(600,2200,x[3])*(1-.15*x[4]*np.tanh((q-c)*4)),.4+x[5])*(.2+x[6])+x[7]*np.sin(faza(E(60,160,x[8])*(1-.12*np.tanh((q-c)*3))))+.6*x[9]*nm(rech(q,E(50,110,x[10])*(1-.12*np.tanh((q-c)*3)),[(400,300,1),(1100,400,.5)],0,.7,20)))*u
    return y
def m_ot(x):                                                 # усилие: «ых»
    d=E(.35,.9,x[0]);q=t(d);u=q/d;f=E(95,240,x[1])*I(u,0,E(.8,1.1,x[2]),.4,E(.9,1.3,x[3]),1,E(.6,1,x[4]))*(1+.06*x[5]*nm(fil(sh(len(q)),None,60)));y=rech(q,f,[(E(350,850,x[6]),130,1),(E(900,1700,x[7]),190,.3+.7*x[8]),(E(2200,3200,x[9]),300,.6*x[10])],0,.3+.9*x[11])+x[12]*pol(q,E(800,3000,x[13]),1.);return komn(y*np.sin(np.pi*u**E(.4,1.2,x[14])),.3,-26+16*x[15])
def m_buh(x):                                                # книга шлёпнулась
    q=t(.5);return komn(korp(.5,E(50,200,x[0]),E(600,4000,x[1]),int(8+14*x[2]),E(15,70,x[3]),.3+x[4],x[5])+x[6]*fil(sh(len(q)),E(60,300,x[7]),E(600,4000,x[8]))*np.exp(-q*E(15,80,x[9])),E(.2,.9,x[10]),-24+18*x[11])
def m_vib(x):
    d=1.4;q=t(d);e=uniform_filter1d(((q%.7)<.45)*1.,900);f=E(90,220,x[0])*(1+.04*x[1]*np.sin(PI2*7*q));y=nm(rech(q,f,[(E(150,600,x[2]),200,1),(E(700,2500,x[3]),500,x[4])],0,.2+x[5],30))+x[6]*pol(q,E(300,3000,x[7]),.8)*(1-.8*x[8]*kv(np.sin(faza(f))))+x[9]*treski(d,int(E(30,600,x[10])*d),E(600,3000,x[11]),7000,80);return komn(y*e,.25,-26+16*x[12])
P.M.update(zvonok=(m_zvonok,15,'Doorbell|Ding-dong'),sver=(m_sver,11,'Cricket'),holod=(m_holod,15,'Mechanical fan|Air conditioning|Hum|Mains hum'),gudok=(m_gudok,15,'Train horn|Train whistle|Air horn, truck horn'),foto=(m_foto,18,'Camera|Single-lens reflex camera'),chay=(m_chay,11,'Boiling'),avto=(m_avto,13,'Bus|Engine|Idling|Truck|Medium engine (mid frequency)'),ulica=(m_ulica,11,'Traffic noise, roadway noise|Car passing by|Car|Vehicle'),ot=(m_ot,16,'Grunt|Groan'),buh=(m_buh,12,'Thump, thud|Thunk'),vib=(m_vib,13,'Vibration|Buzz'))
P.M.update(avto2=(fix(m_avto,{0:.45,11:.25}),13,'Bus|Idling|Truck|Car|Vehicle'),plitka=(fix(m_shag,{0:.55,1:.85}),20,'Walk, footsteps|Clip-clop'),asfalt=(fix(m_shag,{10:.5,11:.7}),20,'Walk, footsteps'))
if __name__=='__main__':P.glav(sys.argv[1:])
