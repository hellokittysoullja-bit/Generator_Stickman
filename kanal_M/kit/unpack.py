import json,hashlib,shutil,base64
from pathlib import Path
from PIL import Image
K=Path(__file__).resolve().parent;R=K.parent
for q in sorted(K.glob('part*.json')):
    for e in json.loads(q.read_text()):
        f=K/e['path'];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(base64.b64decode(e['b64']))
for p,t in json.loads((K/'kit.json').read_text()).items():
    f=R/p;f.parent.mkdir(parents=True,exist_ok=True)
    if not f.exists():f.write_text(t)
c=json.loads((R/'catalog.json').read_text());miss=[]
for n,e in c.items():
    s=K/'img'/(n+'.webp');d=R/e['file']
    if not s.exists():miss.append(n);continue
    d.parent.mkdir(parents=True,exist_ok=True)
    if not d.exists():Image.open(s).convert('RGB').save(d)
    e['sha256']=hashlib.sha256(d.read_bytes()).hexdigest()
(R/'catalog.json').write_text(json.dumps(c,ensure_ascii=False,indent=1))
E=R/'M02/m/eng'
for f in (K/'font').iterdir():shutil.copy2(f,E/f.name)
shutil.copy2('/home/user/Generator_Stickman/assets/fonts/ShantellSans-ExtraBold.ttf',E/'sh.ttf')
shutil.copy2(K/'img/telegram_qr_RU_ADHD.jpg',R/'telegram_qr_RU_ADHD.jpg');(R/'cutouts').mkdir(exist_ok=True)
print('готово, записей',len(c),'не хватает файлов',miss)
