# слои без потерь меньше: под полной прозрачностью цвет не виден — обнуляю, сжатие PNG наибольшее. python3 szhat.py
import cv2,glob,os,numpy as np
from concurrent.futures import ProcessPoolExecutor as P
def f(p):
    a=cv2.imread(p,-1);n=os.path.getsize(p)
    if a.ndim==3 and a.shape[2]==4:a[a[...,3]==0]=0
    ok,b=cv2.imencode('.png',a,[cv2.IMWRITE_PNG_COMPRESSION,9,cv2.IMWRITE_PNG_STRATEGY,cv2.IMWRITE_PNG_STRATEGY_FILTERED]);assert ok and np.array_equal(cv2.imdecode(b,-1),a),p
    if len(b)<n:open(p,'wb').write(b.tobytes())
    return n,min(n,len(b))
if __name__=='__main__':
    L=[p for p in glob.glob('sloi/*.png') if '/zv_' not in p]
    with P(4) as e:R=list(e.map(f,L))
    print(len(L),'слоёв',round(sum(r[0] for r in R)/1e6,1),'→',round(sum(r[1] for r in R)/1e6,1),'МБ')
