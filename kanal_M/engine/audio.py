import json,numpy as np,subprocess,sys
S='/tmp/claude-0/s/462109446119/scratchpad/m01/';A='/home/user/Generator_Stickman/assets/';SR=48000;R=A+'sfx/reels/'
def ld(f,ch=1,ss=0,d=None):
    c=['ffmpeg','-v','quiet','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'];x=np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).copy();return x.reshape(-1,ch) if ch>1 else x
v=ld(S+'M01_golos_5min33.mp3');N=int(334.4*SR);voice=np.zeros(N);voice[:min(N,len(v))]=v[:N]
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
def nz(x):
    p=np.abs(x);w=int(.03*SR);e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')).max();return x/max(e,1e-6)*VR
B={'pop':[nz(popw(330,820)),nz(popw(300,700)),nz(popw(380,950))],'tick':[nz(tick())],'puff':[nz(puff())],'bad':[nz(bad())],'good':[nz(good())],'hit':[nz(thud())],'board':[nz(thud())]}
F={'whoosh':[('fast_whoosh.mp3',.13)],'tr_push':[('fast_whoosh.mp3',.13),('swoosh.mp3',.35)],'tr_zoom':[('swoosh.mp3',.35),('fast_whoosh.mp3',.13)],'tr_white':[('shock.mp3',.2)],'tr_iris':[('swoosh_deep_low.wav',.7)],'type':[('typing_mech.mp3',.05)]}
LV=dict(pop=-13,tick=-15,puff=-12,bad=-13,good=-13,hit=-10,board=-10,whoosh=-16,tr_push=-12,tr_zoom=-10,tr_white=-9,tr_iris=-10,type=-14,marker=-9)
for k,l in F.items():
    B[k]=[]
    for f,p in l:
        x=ld(R+f)
        if 'deep' in f:x=x[:int(1.3*SR)]*np.linspace(1,0,int(1.3*SR))**.5
        B[k].append((nz(x),p))
B['marker']=[nz(ld(A+'sfx/pencil_a.mp3',1,0,1.0))]
fx=np.zeros(N);last={};n=0;c={}
for e in json.load(open(S+'s.json')):
    k,T=e['k'],e['t']
    gap={'pop':.11,'tick':.07}.get(k,.05)
    if T-last.get(k,-9)<gap:continue
    if k in('pop','tick') and any(0<=T-last.get(q,-9)<.05 for q in('hit','bad','good')):continue
    last[k]=T;b=B[k];x=b[c.get(k,0)%len(b)];c[k]=c.get(k,0)+1;p=0
    if isinstance(x,tuple):x,p=x
    i=int((T-p)*SR);o=0
    if i<0:o=-i;i=0
    x=x[o:o+N-i]*10**((LV[k]+e['g'])/20);fx[i:i+len(x)]+=x;n+=1
m=ld(A+'music/wisps_of_whorls.mp3',2,20,334.4);m=np.pad(m,((0,N-len(m)),(0,0))) if len(m)<N else m[:N]
g=np.ones(N);g[:SR]=np.linspace(0,1,SR);g[-3*SR:]=np.linspace(1,0,3*SR);m*=(g*VR*10**(-19/20)/rms(m))[:,None]
st=m+(voice+fx)[:,None];pk=np.abs(st).max();print('звуков',n,'пик',round(float(pk),2),'музыка',round(20*np.log10(rms(m)/VR),1))
if len(sys.argv)>1:st=(m+fx[:,None])
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-15.5:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','256k',S+'mix.m4a'],input=st.astype(np.float32).tobytes(),check=True)
