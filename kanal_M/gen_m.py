#!/usr/bin/env python3
"""Новые картинки для M: python gen_m.py M02 jobs.json [--go]
Задание: {name, kind, text (по-русски, для поиска), prompt, refs?, size?}. Без --go только план, цена и похожее из библиотеки.
Потолок — 40 новых картинок на ролик (М19 — 115, М17 — 70, М18 — 10: слово владельца 29.12), низкое качество. Готовое сразу ложится в библиотеку M."""
import sys,os,json,io,base64,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.environ['CAT_LIBRARY']='0'   # в library/cat (публичный репозиторий) картинки M не попадают
sys.path.insert(0,'/home/user/Generator_Stickman/scripts');sys.path.insert(0,str(Path(__file__).resolve().parent))
import lib_m as L
LIMIT={'M19':115,'M17':70,'M18':10};MODEL,QUALITY='cx/gpt-image-2.5','low';SPENT=L.R/'spent.json'
def plan(video,jobs):
    sp=json.loads(SPENT.read_text()) if SPENT.exists() else {};done=sp.get(video,[]);have=L.load()
    names=[j['name'] for j in jobs];assert len(names)==len(set(names)),'имена заданий повторяются'
    new=[j for j in jobs if j['name'] not in have]
    for j in new:assert j['kind'] in L.KINDS and j['text'] and j['prompt'],j['name']
    for j in jobs:
        if j['name'] in have:print('уже есть:',j['name'])
    for j in new:
        print('новая:',j['name'],'—',j['text'])
        for s,n,e in [x for x in L.find(*j['text'].replace(',',' ').split()) if x[2]['kind']!='sheet'][:3]:print('    похоже:',n,'—',e['text'])
    if len(done)+len(new)>LIMIT.get(video,40):raise SystemExit(f'СТОП: {video} уже {len(done)} + новых {len(new)} > {LIMIT.get(video,40)}')
    return sp,done,new
def main():
    a=[x for x in sys.argv[1:] if x!='--go'];video,jobs=a[0],json.loads(Path(a[1]).read_text());sp,done,new=plan(video,jobs)
    import env;env.load_env()
    from llm_gateway import Gateway
    from PIL import Image
    G=Gateway();cost=sum(G.image_cost(MODEL,j.get('size','1536x1024'),QUALITY) for j in new)
    print(f'{video}: было {len(done)}, новых {len(new)}, потолок {LIMIT.get(video,40)}, цена {cost:,}')
    if '--go' not in sys.argv:return print('Это только план. Заказ — с --go')
    def ref(p):
        im=Image.open(p).convert('RGB');im.thumbnail((1024,1024));b=io.BytesIO();im.save(b,'PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
    def one(j):
        try:
            im,c=G.image(MODEL,j['prompt'],j.get('size','1536x1024'),QUALITY,images=[ref(L.R/p) for p in j.get('refs',['originals/hero0_src.png'])] or None)
            with tempfile.NamedTemporaryFile(suffix='.png') as f:f.write(im[0]);f.flush();L.add(f.name,j['name'],j['kind'],j['text'],video,j['prompt'])
            return j['name'],c
        except Exception as e:return j['name'],'ОШИБКА '+str(e)[:200]
    for n,c in ThreadPoolExecutor(6).map(one,new):
        print(n,c,flush=True)
        if isinstance(c,int):done.append(n);sp[video]=done;SPENT.write_text(json.dumps(sp,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
