# «ухо» — распознаватель звуков YAMNet (521 класс, учён на записях): что он слышит в каждом wav
import sys,csv,glob,subprocess,numpy as np
from ai_edge_litert.interpreter import Interpreter
Y='/tmp/claude-0/s/462109446119/scratchpad/ya/';K=[r[2] for r in csv.reader(open(Y+'map.csv'))][1:];it=Interpreter(Y+'yamnet.tflite',num_threads=2);it.allocate_tensors();i0=it.get_input_details()[0]['index'];o0=it.get_output_details()[0]['index']
def uho(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32).copy();n=15600
    x*=.12/(np.sqrt(np.convolve(x**2,np.ones(1600)/1600,'same')).max()+1e-9)
    if len(x)<n:a=(n-len(x))//2;x=np.pad(x,(a,n-len(x)-a))
    x=x+np.random.default_rng(1).normal(0,3e-4,len(x)).astype(np.float32);P=[]
    for a in range(0,len(x)-n+1,n//2):it.set_tensor(i0,np.clip(x[a:a+n],-1,1).astype(np.float32));it.invoke();P.append(it.get_tensor(o0)[0].copy())
    return np.max(P,0)*.5+np.mean(P,0)*.5
if __name__=='__main__':
    for f in sys.argv[1:]:
        p=uho(f);j=np.argsort(-p)[:6];print(f.split('/')[-1][:-4].ljust(18),' | '.join(f'{K[a]} {p[a]:.2f}' for a in j))
