# СТЫКИ: python3 dvizhok/styki.py M17/M17_disciplina.mp4 714.8 — скачки на границах кусков по 10 секунд: разница кадров на стыке против соседних пар
import subprocess,numpy as np,sys
V=sys.argv[1];D=float(sys.argv[2]);W,H=320,180
from concurrent.futures import ThreadPoolExecutor
def k(b):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{b-4/30:.4f}','-i',V,'-frames:v','8','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,H,W).astype(np.int16);d=[float(np.abs(a[i+1]-a[i]).mean()) for i in range(len(a)-1)]
    return b,d
with ThreadPoolExecutor(3) as p:R=list(p.map(k,range(10,int(D),10)))
n=0
for b,d in R:
    s=d[3];o=max(d[:3]+d[4:])
    if s>1.2 and s>2.2*max(o,.15):n+=1;print(b,'стык %.2f'%s,'соседи',[round(x,2) for x in d])
print('стыков',len(R),'подозрительных',n)
