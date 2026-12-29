import podbor4 as B;from podbor4 import *
def m_sv(x):
    d=E(.25,.9,x[0]);q=t(d);u=np.sin(np.pi*np.clip(q/d,0,1))**E(.8,3,x[1]);lo=E(150,700,x[2]);hi=lo*E(1.5,10,x[3])
    return komn((pol(q,lo*(hi/lo)**u,.4+1.2*x[4])+x[5]*pol(q,E(2000,8000,x[6]),.8)+x[7]*fil(sh(len(q)),100,E(400,1200,x[8])))*u**E(.6,2.5,x[9]),.3,-28+20*x[10])
def m_od(x):
    d=E(.6,1.3,x[0]);q=t(d);e=np.exp(-((q-d*.35)/E(.06,.2,x[1]))**2)+x[2]*np.exp(-((q-d*(.5+.3*x[3]))/E(.03,.12,x[4]))**2)
    return komn((pol(q,I(q,0,E(300,900,x[5]),d*.35,E(900,3500,x[6]),d,E(300,900,x[7])),.5+x[8])+x[9]*treski(d,int(E(40,900,x[10])*d),E(500,2500,x[11]),9000,90)+x[12]*fil(sh(len(q)),70,350)*(1-.8*x[13]*kv(np.sin(PI2*E(8,30,x[14])*q))))*e,.3,-26+14*x[15])
P.M.update(svist=(m_sv,11,'Whoosh, swoosh, swish'),odeyalo=(m_od,16,'Whoosh, swoosh, swish|Rustle|Flap'))
if __name__=='__main__':P.glav(sys.argv[1:])
