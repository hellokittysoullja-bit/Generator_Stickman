import json,numpy as np,subprocess,sys
S=sys.argv[1]+'/m/';DUR=float(open(S+'dur.txt').read());A='/home/user/Generator_Stickman/assets/';SR=48000;R=A+'sfx/reels/'
def ld(f,ch=1,ss=0,d=None):
    c=['ffmpeg','-v','quiet','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'];x=np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).copy();return x.reshape(-1,ch) if ch>1 else x
v=ld(S+'golos.wav',1);N=int(DUR*SR);voice=np.zeros(N);voice[:min(N,len(v))]=v[:N]
rms=lambda x:np.sqrt(np.mean(x**2)+1e-12)
act=voice[np.abs(voice)>.02];VR=rms(act)
t=lambda d:np.arange(int(d*SR))/SR
def popw(f0,f1,d=.085):
    q=t(d);f=f0+(f1-f0)*(q/d)**.6;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*42)*np.minimum(1,q/.003)
rng=np.random.default_rng(3)
def tick():q=t(.03);return (np.sin(2*np.pi*2100*q)*.6+rng.normal(0,.25,len(q)))*np.exp(-q*190)
def puff():
    q=t(.35);n=np.cumsum(rng.normal(0,1,len(q)));n-=np.convolve(n,np.ones(400)/400,'same');return n/np.abs(n).max()*np.exp(-q*9)*np.minimum(1,q/.02)
def bad():
    q=t(.28);f=250*2**(-q*2.6);return np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-q*8)*np.minimum(1,q/.006)
def good():
    o=np.zeros(int(.5*SR))
    for i,f in enumerate((784,1175)):
        q=t(.35);w=(np.sin(2*np.pi*f*q)+.3*np.sin(4*np.pi*f*q))*np.exp(-q*11)*np.minimum(1,q/.004);k=int(i*.075*SR);o[k:k+len(w)]+=w
    return o
def thud():q=t(.3);return (np.sin(2*np.pi*np.cumsum(120*np.exp(-q*9)+48)/SR)+rng.normal(0,.15,len(q))*np.exp(-q*60))*np.exp(-q*13)
def chop():q=t(.22);return (rng.normal(0,1,len(q))*np.exp(-q*70)*.9+np.sin(2*np.pi*np.cumsum(210*np.exp(-q*14)+90)/SR)*np.exp(-q*22))*np.minimum(1,q/.001)
def stamp():
    q=t(.26);o=np.sin(2*np.pi*np.cumsum(150*np.exp(-q*22)+62)/SR)*np.exp(-q*17)+rng.normal(0,.5,len(q))*np.exp(-q*120);k=int(.13*SR);o[k:]+=.25*rng.normal(0,1,len(q)-k)*np.exp(-q[:len(q)-k]*90);return o
def dzyn(f=2350):
    q=t(1.0);return sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*d) for a,r,d in((1,1,6),(.55,2.76,10),(.3,5.4,18),(.25,1.006,6)))*np.minimum(1,q/.0015)
def paper():
    q=t(.2);n=np.diff(rng.normal(0,1,len(q)+1));return n*np.exp(-((q-.05)/.05)**2)*(.6+.4*np.sin(q*230))
def roar():
    q=t(1.1);f=78+22*np.sin(q*3)+9*np.sin(q*160);return np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/SR)+rng.normal(0,.5,len(q)))*np.minimum(1,q/.12)*np.exp(-np.maximum(0,q-.35)*4)
def off():q=t(.4);return np.sin(2*np.pi*np.cumsum(1500*np.exp(-q*14)+55)/SR)*np.exp(-q*8)
def crunch():
    o=np.zeros(int(.32*SR))
    for i in range(9):
        k=int(rng.uniform(0,.24)*SR);q=t(.03);w=np.diff(rng.normal(0,1,len(q)+1))*np.exp(-q*130)*rng.uniform(.4,1);o[k:k+len(w)]+=w
    return o
def loop(m,N):
    k=3*SR;a=np.linspace(0,1,k)[:,None]**.5;m=m[:len(m)-SR];o=m.copy()
    while len(o)<N:
        o[-k:]=o[-k:]*a[::-1]+m[:k]*a;o=np.concatenate([o,m[k:]])
    return o[:N]
def nz(x):
    p=np.abs(x);w=int(.03*SR);e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')).max();return x/max(e,1e-6)*VR
B={'pop':[nz(popw(330,820)),nz(popw(300,700)),nz(popw(380,950))],'tick':[nz(tick())],'puff':[nz(puff())],'bad':[nz(bad())],'good':[nz(good())],'hit':[nz(thud())],'board':[nz(thud())],'chop':[nz(chop()),nz(chop())],'stamp':[nz(stamp())],'dzyn':[nz(dzyn()),nz(dzyn(2500))],'paper':[nz(paper()),nz(paper())],'roar':[nz(roar())],'off':[nz(off())],'crunch':[nz(crunch()),nz(crunch())]}
F={'whoosh':[('fast_whoosh.mp3',.13)],'tr_push':[('fast_whoosh.mp3',.13),('swoosh.mp3',.35)],'tr_zoom':[('swoosh.mp3',.35),('fast_whoosh.mp3',.13)],'tr_white':[('shock.mp3',.2)],'tr_iris':[('swoosh_deep_low.wav',.7)],'type':[('typing_mech.mp3',.05)],'notify':[('notify_2.mp3',.05)]}
LV=dict(pop=-13,tick=-15,puff=-12,bad=-13,good=-13,hit=-10,board=-10,whoosh=-16,tr_push=-12,tr_zoom=-10,tr_white=-9,tr_iris=-10,type=-14,marker=-15,chop=-11,stamp=-7,dzyn=-8,paper=-14,roar=-9,off=-11,crunch=-11,notify=-8,tr_page=-9,tr_shvab=-11,tr_chas=-10,tr_skvoz=-9,tr_pult=-15)
for k,l in F.items():
    B[k]=[]
    for f,p in l:
        x=ld(R+f)
        if 'deep' in f:x=x[:int(1.3*SR)]*np.linspace(1,0,int(1.3*SR))**.5
        B[k].append((nz(x),p))
def shu(d,f0,f1,k=1):
    q=t(d);n=np.convolve(rng.normal(0,1,len(q)),np.ones(int(f0))/f0,'same');n=np.diff(np.r_[0,n]);return n/np.abs(n).max()*np.sin(np.pi*np.minimum(1,q/d))**1.5*k
def pad(x,n):return np.r_[x,np.zeros(max(0,n-len(x)))]
B['tr_page']=[(nz(shu(.42,3,1)),.24)]
q_=t(.7);sc=np.sin(2*np.pi*3.1*q_)**2;B['tr_shvab']=[(nz(np.convolve(rng.normal(0,1,len(q_)),np.ones(9)/9,'same')*sc*np.sin(np.pi*q_/.7)),.35)]
o_=np.zeros(int(.7*SR))
for i_ in range(6):
    x_=tick();k_=int((.06+i_*.09)*SR);o_[k_:k_+len(x_)]+=x_
B['tr_chas']=[(nz(o_),.33)]
B['tr_skvoz']=B['tr_zoom']
p_=t(.2);B['tr_pult']=[(nz(rng.normal(0,1,len(p_))*np.exp(-p_*9)*np.minimum(1,p_/.01)),.04)]
B['marker']=[nz(ld(A+'sfx/pencil_a.mp3',1,0,1.0))]
fx=np.zeros(N);last={};n=0;c={}
for e in json.load(open(S+'s.json')):
    k,T=e['k'],e['t']
    gap={'pop':.4,'tick':.1,'paper':.3,'marker':.5,'whoosh':.3,'tr_push':.1}.get(k,.05)
    if T-last.get(k,-9)<gap:continue
    if k in('pop','tick') and any(0<=T-last.get(q,-9)<.05 for q in('hit','bad','good')):continue
    last[k]=T;b=B[k];x=b[c.get(k,0)%len(b)];c[k]=c.get(k,0)+1;p=0
    if isinstance(x,tuple):x,p=x
    i=int((T-p)*SR);o=0
    if i<0:o=-i;i=0
    x=x[o:o+N-i]*10**((LV[k]+e['g'])/20);fx[i:i+len(x)]+=x;n+=1
m=ld(A+'music/wisps_of_whorls.mp3',2);m=loop(m,N)
g=np.ones(N);g[:SR]=np.linspace(0,1,SR);g[-3*SR:]=np.linspace(1,0,3*SR);m*=(g*VR*10**(-19/20)/rms(m))[:,None]
st=m+(voice+fx)[:,None];pk=np.abs(st).max();print('звуков',n,'пик',round(float(pk),2),'музыка',round(20*np.log10(rms(m)/VR),1))
if len(sys.argv)>2:st=(m+fx[:,None])
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15.5:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','256k',S+'mix.m4a'],input=st.astype(np.float32).tobytes(),check=True)
