import podbor2 as B;from podbor2 import *
def fix(f,d):
    def g(x):
        x=np.array(x,float)
        for k,v in d.items():x[k]=v
        return f(x)
    return g
def m_shag2(x,m=4):                                          # снег, трава: хруст под ногой
    L=[]
    for k in range(m):
        d=.32;w=t(d);h=lambda b,g,z:g*treski(d,int(E(60,1500,x[0])),E(300,2500,x[1]),E(4000,14000,x[2]),E(30,200,x[3]))*np.exp(-((w-b)/(.02+.07*z))**2)
        L.append((k*E(.45,.65,x[4])+rng.uniform(0,.03),h(.06,1,x[5])+h(.1+.12*x[6],x[7],x[8])+x[9]*fil(sh(len(w)),70,E(250,900,x[10]))*np.exp(-w*E(18,70,x[11]))+x[12]*pol(w,E(1500,7000,x[13]),.9)*np.sin(np.pi*w/d)**2,rng.uniform(.7,1)))
    return komn(sl(*L),.25,-26+14*x[14])
MY='Meow|Cat'
P.M.update(vopros=(fix(m_myau,{0:.1,3:.35,4:.2,5:.99,2:.6}),25,MY),krik=(fix(m_myau,{0:.95,1:.78,4:.9,21:1.}),25,MY+'|Caterwaul|Screaming'),dovol=(fix(m_myau,{0:.03,1:.35,4:.15}),25,MY),
 plitka=(fix(m_shag,{0:.95,1:.95,14:.9}),20,'Walk, footsteps'),kover=(fix(m_shag,{1:.0,5:.05,6:1.,13:.05}),20,'Walk, footsteps'),asfalt=(fix(m_shag,{10:1.,11:.75,5:.6}),20,'Walk, footsteps'),bosikom=(fix(m_shag,{0:.5,1:.4,3:.9,6:.6}),20,'Walk, footsteps'),
 sneg=(fix(m_shag2,{1:.35}),15,'Walk, footsteps|Crunch|Crushing|Crumpling, crinkling'),trava=(fix(m_shag2,{1:.8,12:.9,9:.4}),15,'Walk, footsteps|Rustling leaves|Rustle'),lpol=(fix(m_skrip,{2:.12,0:.4}),19,'Creak'),ldver=(fix(m_skrip,{0:.8}),19,'Creak|Door'),
 hlop=(fix(m_dver,{18:.8,3:.2}),20,'Slam|Door'),kran=(fix(m_voda,{1:.6,2:.3}),17,'Water tap, faucet|Sink (filling or washing)'),mal=(fix(m_plesk,{0:.15,21:.1}),24,'Splash, splatter|Slosh'),bomb=(fix(m_plesk,{0:.98,21:.9,7:.2}),24,'Splash, splatter|Slosh'),klpol=(fix(m_klyuchi,{0:.35,2:.1,1:.5}),13,'Keys jangling|Coin (dropping)|Jingle, tinkle'),vyd=(fix(m_dyh,{17:0,18:0,20:0,1:0}),23,'Sigh|Breathing'))
if __name__=='__main__':P.glav(sys.argv[1:])
