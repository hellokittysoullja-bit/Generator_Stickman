# времена глав для описания: python3 dvizhok/glavy.py M17 — [ГЛАВЫ] сценария ищутся по словам готового голоса (m/words.json)
import sys,json,re
M=sys.argv[1];B=f'/home/user/library_M/{M}/'
c=lambda x:re.sub(r'[^а-яa-z0-9-]','',x.lower().replace('ё','е'))
W=json.load(open(B+'m/words.json'));g=lambda q:(q[0],q[1]) if isinstance(q,list) else (q.get('w') or q.get('word'),q.get('a',q.get('start')))
K=[c(g(q)[0]) for q in W];s=[x.strip() for x in open(B+f'{M}_scenariy.txt').read().split('\n')];k=0
f=lambda t:f'{int(t)//60}:{int(t)%60:02d}'
print('0:00 Начало')
for i,l in enumerate(s):
    if not l.startswith('['):continue
    p=[c(q) for q in next(q for q in s[i+1:] if q).replace('Telegram','телеграм').replace('СДВГ','эс-дэ-вэ-гэ').split() if c(q)][:4]
    j=next(j for j in range(k,len(K)-3) if K[j:j+4]==p);k=j
    n=re.sub(r'^\d+\.\s*','',l.strip('[]'));n=n[0]+n[1:].lower();print(f(max(0,g(W[j])[1]-1.6)),n)
