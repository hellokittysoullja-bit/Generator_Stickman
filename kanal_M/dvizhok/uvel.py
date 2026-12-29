#!/usr/bin/env python3
"""Увеличение картинок M в 2 раза (waifu2x art, MIT) для крупных планов: python3 dvizhok/uvel.py M19 — все m19_* из originals
в M19/m/pic/<имя>.jpg (3344×1882). Готовые пропускает; WAIT=1 — ждать новые, пока есть файл M19/zhdat."""
import sys,os,time,re
from pathlib import Path
sys.path.insert(0,'/home/user/Generator_Stickman/scripts');os.environ.setdefault('UPSCALE_THREADS','1')
import numpy as np
from PIL import Image
import upscale as U
B=Path('/home/user/library_M');M=sys.argv[1];D=B/M/'m'/'pic';D.mkdir(parents=True,exist_ok=True);pre=M.lower()+'_'
def one(p):
    a=np.asarray(Image.open(p).convert('RGB'));h,w=a.shape[:2];L=np.asarray(Image.fromarray(a).resize((w*2,h*2),Image.LANCZOS),np.float32)
    s=U.session();y=U._waifu2x(a,s,L) if s else L;t=D/(p.stem+'.part');Image.fromarray(np.clip(y,0,255).round().astype(np.uint8)).save(t,'JPEG',quality=96,subsampling=0);t.rename(D/(p.stem+'.jpg'))
used=set(re.findall(pre+r'\w+',' '.join(f.read_text() for f in (B/M/'m').glob('*.js'))))   # только то, что стоит в сценах
def zanyat(o):   # замок: несколько процессов сразу (python3 dvizhok/uvel.py M19 & ... &)
    z=o.with_suffix('.zan')
    if z.exists() and time.time()-z.stat().st_mtime<600:return True
    try:z.unlink(missing_ok=True);os.close(os.open(z,os.O_CREAT|os.O_EXCL));return False
    except FileExistsError:return True
while 1:
    n=0
    for p in sorted((B/'originals').glob(pre+'*.png')):
        o=D/(p.stem+'.jpg')
        if used and p.stem not in used or o.exists() and o.stat().st_mtime>p.stat().st_mtime or zanyat(o):continue
        t=time.time();one(p);o.with_suffix('.zan').unlink(missing_ok=True);n+=1;print(p.stem,round(time.time()-t),'с',flush=True)
    if not n:
        if os.environ.get('WAIT') and (B/M/'zhdat').exists():time.sleep(10)
        else:break
