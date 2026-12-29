#!/usr/bin/env python3
"""Слова голоса внизу кадра (формат «психология людей»): python3 dvizhok/subt.py M19 → M19/m/subt.json.
Берёт знаки препинания из сценария, время из words.json; числа словами → цифрами (ZAM), жёлтые слова — M19/zheltye.txt
(по порядку, одно слово или несколько через пробел в строке). Группы до 3 слов и 22 знаков, предлог в конце группы не висит."""
import sys,re,json
from pathlib import Path
B=Path('/home/user/library_M');M=sys.argv[1];D=B/M
ZAM=[l.split('=') for l in (D/'zam.txt').read_text().splitlines() if '=' in l]
ST=set('в на с и а но не за до по из от к у о об со ко во что как ты он она они мы я его ему им их то же ли бы ни если когда тебе тебя где чем или же для при про без над под это там тут вот так уже ещё у'.split())
txt=(D/f'{M}_scenariy.txt').read_text().split('\n');body='\n'.join(l for i,l in enumerate(txt) if i>0 and not l.startswith('['))
tok=[]
for m in re.finditer(r'([\w-]+)([^\w-]*)',body):
    w,p=m.group(1),m.group(2)
    if re.fullmatch(r'-+',w):continue
    tok.append([w,('.' if re.search(r'[.!?…\n]',p) else ',' if re.search(r'[,:;»—–()]',p) else ''),'?' if '?' in p else ''])
W=json.loads((D/'m/words.json').read_text());assert len(W)==len(tok),(len(W),len(tok),[ (a[0],b[0]) for a,b in zip(W,tok) if a[0].lower()!=b[0].lower()][:5])
E=[dict(s=t[0]+t[2],a=w[1],b=w[2],p=t[1],k=t[0].lower()) for t,w in zip(tok,W)]
for l,r in ZAM:
    q=l.strip().lower().split();i=0
    while i+len(q)<=len(E):
        if [e['k'] for e in E[i:i+len(q)]]==q and all(not e['p'] for e in E[i:i+len(q)-1]):
            E[i:i+len(q)]=[dict(s=r.strip()+('?' if E[i+len(q)-1]['s'].endswith('?') else ''),a=E[i]['a'],b=E[i+len(q)-1]['b'],p=E[i+len(q)-1]['p'],k=r.strip().lower())]
        i+=1
Z=[l.strip().lower() for l in (D/'zheltye.txt').read_text().splitlines() if l.strip()] if (D/'zheltye.txt').exists() else [];i=0
for n,z in enumerate(Z):
    j=i;ok=0
    while j<len(E) and not ok:
        q='';m=j
        while m<len(E) and len(q)<len(z):q=(q+' '+E[m]['k']).strip();m+=1
        if q==z:ok=m
        else:j+=1
    if not ok:print('НЕ НАШЁЛ жёлтое:',n+1,z);continue
    for e in E[j:ok]:e['y']=1
    i=ok
G=[];cur=[]
def cena(g,kon):
    n=sum(len(x['s']) for x in g)+len(g)-1;c=0
    if n>22:return 99
    if len(g)>3:c+=1.5 if n<=17 else 99
    if not kon and g[-1]['k'] in ST:c+=3
    d=g[-1]['b']-g[0]['a']
    if d<.55:c+=2.2 if d<.35 else 1
    if n>18:c+=.6
    return c+1.1
def rezat(E):
    N=len(E);F=[0]+[1e9]*N;P=[0]*(N+1)
    for j in range(1,N+1):
        for i in range(max(0,j-4),j):
            v=F[i]+cena(E[i:j],j==N)
            if v<F[j]:F[j]=v;P[j]=i
    r=[];j=N
    while j:r.insert(0,E[P[j]:j]);j=P[j]
    return r
for n,e in enumerate(E):
    cur.append(e)
    if e['p']:G+=rezat(cur);cur=[]
if cur:G+=rezat(cur)
# короткое слово перед запятой («Если,») приклеить к соседу, если влезает
i=0
while i+1<len(G):
    g,h=G[i],G[i+1];n=sum(len(x['s'])+1 for x in g+h)-1
    if g[-1]['p']!='.' and (i==0 or G[i-1][-1]['p']) and g[-1]['b']-g[0]['a']<.45 and n<=22 and len(g+h)<=4 and h[0]['a']-g[-1]['b']<.35:G[i:i+2]=[g+h]
    else:i+=1
O=[]
for n,g in enumerate(G):
    a=g[0]['a']-.03;nx=G[n+1][0]['a']-.03 if n+1<len(G) else g[-1]['b']+1;b=min(nx,g[-1]['b']+.5) if nx-g[-1]['b']>.5 else nx
    O.append([round(a,3),round(b,3),[[x['s'],round(x['a'],3),x.get('y',0)] for x in g]])
(D/'m/subt.json').write_text(json.dumps(O,ensure_ascii=False));print(len(O),'групп');
if '-v' in sys.argv:
    for o in O:print(o[0],' '.join(('*'+w+'*' if y else w) for w,_,y in o[2]))
