# перенести подобранные модели и числа в audio2.py (между метками PODBOR)
import re,json,glob,os
p='/home/user/library_M/dvizhok/audio2.py';s=open(p).read();src=open('podbor.py').read()+open('podbor2.py').read()+open('podbor3.py').read()+open('podbor4.py').read()+open('podbor5.py').read()
D={'myau':None,'shag':'m=1','shag2':'m=1','klyuchi':None,'plesk':None,'golubi':'d=2.4','hrap':'d=None','dyh':'d=None,vd=1.','pechat':'d=1.5,sh_=1.','tik':'d=2.4,dt=None','rvet':'d=None,ton=1.','skrip':'d=None','molniya':'d=None','shkvor':'d=2.','poezd':'d=2.6','murr':'d=3.','dver':None,'dvstuk':'n=3','lozhka':None,'voda':'d=2.2','zub':'d=2.','hrust':'n=1','zvonok':'n=2','sver':'d=2.5','holod':'d=3.','gudok':'d=1.6','foto':None,'chay':'d=2.6','avto':'d=3.','ulica':'d=3.,n=2','ot':None,'buh':None,'vib':'d=1.4','od':'d=None'}
K={'myau':'мяуканье','shag':'шаг','shag2':'снег, трава: хруст под ногой','klyuchi':'связка ключей','plesk':'всплеск','golubi':'воркование','hrap':'храп','dyh':'вздох','pechat':'печать','tik':'часы','rvet':'рвётся','skrip':'скрип','molniya':'молния','shkvor':'шипит на жару','poezd':'колёса поезда','murr':'мурлыканье','dver':'хлопок двери','dvstuk':'стук в дверь','lozhka':'посуда','voda':'льётся вода','zub':'щётка','hrust':'хрустит','zvonok':'дверной звонок','sver':'сверчок','holod':'мотор холодильника','gudok':'гудок поезда','foto':'затвор камеры','chay':'кипит','avto':'автобус внутри','ulica':'машины мимо','ot':'усилие голосом: ых','buh':'тяжёлое шлёпнулось','vib':'телефон жужжит','od':'взмах одеяла'}
o=['# >>> PODBOR: модели, у которых числа X подобраны распознавателем звуков (YAMNet), а не на глаз. Править не руками, а urok/sborka/zvuk/podbor*.py + vstavit.py','E=lambda lo,hi,x:lo*(hi/lo)**x']
for n,a in D.items():
    b=re.search(r'^def m_'+n+r'\(x.*?(?=^\S)',src,re.M|re.S)[0].rstrip('\n')
    b=re.sub(r'^def m_\w+\(x.*?\):.*?\n',lambda m:f"def m_{n}(x{','+a if a else ''}):".ljust(61)+'# '+K[n]+'\n'+(m[0].split('):',1)[1].strip()+'\n' if 0 else ''),b,count=1)
    def r(x,y):
        global b
        assert x in b,(n,x);b=b.replace(x,y)
    if n=='golubi':r('    d=2.4;o=','    o=')
    if n in('od','hrap','dyh','rvet','skrip','molniya'):b=re.sub(r'\n    d=(E\([^;]*?\]\));',r'\n    d=d or \1;',b,count=1);assert 'd=d or' in b,n
    if n=='dyh':r('(.2+x[17])*','vd*(.2+x[17])*')
    if n=='pechat':r('while b_<1.4','while b_<d-.08')
    if n=='tik':r('dt=.3+.5*x[7]','dt=dt or .3+.5*x[7]');r('np.arange(.05,2.4,dt)','np.arange(.05,d-.09,dt)')
    if n=='rvet':r('E(400,2500,x[7])','ton*E(400,2500,x[7])')
    if n in('shkvor','zub'):b=re.sub(r'\n    d=2\.;',r'\n    ',b)
    if n=='voda':r('    d=2.2;','    ')
    if n=='poezd':r('    d=2.6;','    ')
    if n=='zvonok':r('(E(.25,.7,x[13]),b(f*E(.72,.85,x[1])),.9)','*([(E(.25,.7,x[13]),b(f*E(.72,.85,x[1])),.9)] if n>1 else [])')
    if n=='sver':r('d=2.5;','')
    if n in('holod','avto'):r('d=3.;','')
    if n=='gudok':r('d=1.6;','')
    if n=='chay':r('d=2.6;','')
    if n=='vib':r('d=1.4;','')
    if n=='ulica':r('d=3.;','');r('range(2)','range(int(n))');r('rng.uniform(.6,2.4)','rng.uniform(.2,.8)*d')
    if n=='murr':r('    d=3.;','    ')
    if n=='dvstuk':r('np.arange(4)','np.arange(n)')
    if n=='hrust':r('(.05,.5,.95)','np.arange(int(n))*.45+.01');r('np.zeros(int(1.6*SR))','np.zeros(int((.7+.45*n)*SR))');b=b.replace('n=int(E(20,900,x[0]))','c_=int(E(20,900,x[0]))').replace('x[2],n)','x[2],c_)').replace('x[4],n)','x[4],c_)').replace('[-1,1],n)','[-1,1],c_)')
    o.append(b)
X={}
for f in sorted(glob.glob('/tmp/claude-0/s/462109446119/scratchpad/ya/pod/*.json')):
    n=os.path.basename(f)[:-5];X[n]=json.load(open(f))[1]

FX=dict(re.findall(r"(\w+)=\(fix\(m_\w+,(\{.*?\})\)",open('podbor3.py').read()+open('podbor4.py').read()+open('podbor5.py').read()))
for n,d in FX.items():
    for k,v in eval(d).items():X[n][k]=v
X.pop('gomon',0);X.pop('ldver',0);X.pop('vyd',0);X['avto']=X.pop('avto2');X.pop('svist',0)
o.append('X=dict('+',\n '.join(f"{n}={json.dumps([round(q,2) for q in v],separators=(',',':'))}" for n,v in X.items())+')\n# <<< PODBOR')
b='\n'.join(o)+'\n'
if '# >>> PODBOR' in s:s=re.sub(r'# >>> PODBOR.*?# <<< PODBOR\n',lambda m:b,s,flags=re.S)
else:s=s.replace('# ---------- новые звуки',b+'# ---------- новые звуки',1)
open(p,'w').write(s)
