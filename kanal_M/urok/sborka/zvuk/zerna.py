# из 24 случайных зёрен оставить 4, которые «ухо» узнаёт лучше; python zerna.py с по
import sys,json,os,cel as c,uho;from cel import a,np;W='/tmp/claude-0/s/462109446119/scratchpad/ya/zerna.json';Z=json.load(open(W)) if os.path.exists(W) else {};L=[k for k in c.C if k[:2]!='F:'];A,B_=int(sys.argv[1]),int(sys.argv[2]);KR=int(sys.argv[3]) if len(sys.argv)>3 else 24
import podbor as P
for k in L[A:B_]:
    j=[uho.K.index(q) for q in c.C[k].split('|') if q in uho.K];r=[]
    n,o,p=a.razbor(k)
    if n in a.F or k in('pechat:klava','kassa','budilnik','lampochka','voda:kapli'):continue
    for s in range(KR):
        a.rng=np.random.default_rng(s+100);x=np.asarray(a.SINT[n](**{**o,'i':s%4}));q=P.slyh(x/(np.abs(x).max()+1e-9));r.append((float(np.log(q[j].sum()+1e-5)-.35*np.log(np.delete(q,j).max()+.02)),s+100,s%4))
    b=[max(z for z in r if z[2]==i) for i in range(4)];Z[k]=[z[1] for z in b];print(k,'среднее %.2f -> '%np.mean([z[0] for z in r]),' '.join('%.2f'%z[0] for z in b),flush=True)
json.dump(Z,open(W,'w'))
