#!/usr/bin/env python3
"""Библиотека картинок ТОЛЬКО для роликов M. С library/cat (ролики L и рилсы) не связана.
python lib_m.py find слово...   — поиск (сначала всегда он, потом заказ новой картинки)
python lib_m.py check           — целостность;  sheets — листы-превью
Картинки в originals/ не перезаписываются и не удаляются."""
import sys,json,hashlib,shutil,fcntl,contextlib
from pathlib import Path
R=Path(__file__).resolve().parent;C=R/'catalog.json'
KINDS={'scene':'Сцены','background':'Пустые фоны','webcam':'Сёма крупно в вебку','bust':'Сёма по грудь, вырезан','pose':'Сёма в рост, вырезан','object':'Предметы, вырезаны','sheet':'Исходные листы'}
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
load=lambda:json.loads(C.read_text()) if C.exists() else {}
@contextlib.contextmanager
def edit():
    with open(R/'.lock','w') as l:
        fcntl.flock(l,fcntl.LOCK_EX);d=load();yield d
        t=C.with_suffix('.tmp');t.write_text(json.dumps(d,ensure_ascii=False,indent=1));t.replace(C)
def add(src,name,kind,text,video,prompt='',parent=''):
    assert kind in KINDS,kind
    dst=R/('originals' if kind in('scene','background','webcam','sheet') else 'cutouts')/f'{name}.png';dst.parent.mkdir(exist_ok=True)
    with edit() as d:
        if dst.exists():
            if sha(dst)!=sha(src):raise SystemExit(f'{name}: имя занято другой картинкой — дай новое имя')
        else:shutil.copy2(src,dst)
        e=d.get(name,{});d[name]=dict(file=str(dst.relative_to(R)),kind=kind,text=text,used=sorted(set(e.get('used',[]))|({video} if video else set())),prompt=prompt or e.get('prompt',''),parent=parent,sha256=sha(dst))
def find(*q):
    out=[]
    for n,e in load().items():
        h=(n+' '+e['text']+' '+KINDS[e['kind']]).lower().replace('ё','е');s=sum(w.lower().replace('ё','е')[:max(3,len(w)-2)] in h for w in q)
        if s:out.append((s,n,e))
    return sorted(out,key=lambda x:(-x[0],x[1]))
def check():
    d=load();bad=[n for n,e in d.items() if not (R/e['file']).exists() or sha(R/e['file'])!=e['sha256']]
    known={e['file'] for e in d.values()};lost=[str(p.relative_to(R)) for k in('originals','cutouts') for p in (R/k).glob('*.png') if str(p.relative_to(R)) not in known]
    print('записей',len(d),{k:sum(e['kind']==k for e in d.values()) for k in KINDS},'битых',bad,'без записи',lost);return not bad and not lost
def sheets():
    from PIL import Image,ImageDraw,ImageFont
    F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17);(R/'sheets').mkdir(exist_ok=True)
    for k,t in KINDS.items():
        it=[(n,e) for n,e in load().items() if e['kind']==k]
        if not it or k=='sheet':continue
        cols=6;w,h=316,178 if k in('scene','background','webcam') else 300;W=Image.new('RGB',(cols*(w+4),-(-len(it)//cols)*(h+28)),(243,232,203));D=ImageDraw.Draw(W)
        for i,(n,e) in enumerate(it):
            im=Image.open(R/e['file']).convert('RGBA');im.thumbnail((w,h));x,y=i%cols*(w+4),i//cols*(h+28);W.paste(im,(x+(w-im.width)//2,y),im);D.text((x+4,y+h+3),n,fill='black',font=F)
        W.save(R/'sheets'/f'{k}.png')
if __name__=='__main__':
    a=sys.argv[1:] or ['check']
    if a[0]=='find':
        for s,n,e in find(*a[1:])[:20]:print(f"{s} {n:12} [{e['kind']}] {e['text']} | был в: {', '.join(e['used']) or 'нигде'}")
    elif a[0]=='sheets':sheets()
    else:sys.exit(0 if check() else 1)
