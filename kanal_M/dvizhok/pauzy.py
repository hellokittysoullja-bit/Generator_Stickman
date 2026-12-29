# паузы перед главами: python3 dvizhok/pauzy.py M17 1.75 — берёт [ГЛАВЫ] из сценария, меряет паузу голоса перед каждой и печатает
# JSON для golos_sbor.py, чтобы перед главой стало ровно столько секунд (заставка главы стоит в этой паузе)
import sys,json,re
M=sys.argv[1];N=float(sys.argv[2]) if len(sys.argv)>2 else 1.75;B=f'/home/user/library_M/{M}/'
c=lambda x:re.sub(r'[^а-яa-z0-9-]','',x.lower().replace('ё','е'))
A=json.load(open(B+'golos/alignment.json'));W=[];cur=None
for ch,a,b in A:
    if re.match(r'[\w-]',ch):
        if cur is None:cur=[ch,a,b]
        else:cur[0]+=ch;cur[2]=b
    elif cur:W.append(cur);cur=None
if cur:W.append(cur)
W=[[w,a/1.07,b/1.07] for w,a,b in W];K=[c(w[0]) for w in W]
s=[x.strip() for x in open(B+f'{M}_scenariy.txt').read().split('\n')];out=[];k=0;rep=[]
for i,l in enumerate(s):
    if not l.startswith('['):continue
    p=[c(q) for q in next(q for q in s[i+1:] if q).replace('Telegram','телеграм').replace('СДВГ','эс-дэ-вэ-гэ').split() if c(q)][:4]
    j=next(j for j in range(k,len(K)-3) if K[j:j+4]==p);k=j;g=W[j][1]-W[j-1][2];w=W[j-1][0].lower()
    n=sum(1 for q in W[:j-1] if q[0].lower()==w);d=round(max(0,N-g),2);rep.append((l,round(W[j][1],1),round(g,2),d));out.append([w,n,d]) if d>0 else None
for r in rep:print(*r,file=sys.stderr)
print(json.dumps(out,ensure_ascii=False))
