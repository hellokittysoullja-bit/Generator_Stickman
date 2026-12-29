# прогнать каждый звук ролика до сборки: python3 vse_zvuki.py sfx.json (isvestno не ловит неверные параметры)
import json,sys
sys.path.insert(0,'/home/user/library_M/dvizhok');import audio2 as A
d=json.load(open(sys.argv[1]))
K=sorted({x['k'] for x in d});bad=[]
for k in K:
    try: A.zvuk(k,0,None,None) if 0 else A.zvuk(k,0,.1,.2)
    except Exception as e: bad.append((k,type(e).__name__,str(e)[:90]))
print(len(K),bad)
