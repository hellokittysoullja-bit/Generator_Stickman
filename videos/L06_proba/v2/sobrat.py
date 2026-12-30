# Все слои второй пробы заново из библиотеки и слоёв первой: python3 v2/sobrat.py (≈2 минуты). Сами слои v2/sloi в git не лежат
import json,os,shutil,subprocess,sys
V=os.path.dirname(os.path.abspath(__file__))+'/';B=V+'../../../library/cat/originals/'
for p in ('gen','x2','sloi'):os.makedirs(V+p,exist_ok=True)
for n,f in json.load(open(V+'gen_spisok.json')).items():
    if not os.path.exists(V+'gen/'+n):shutil.copy(B+f,V+'gen/'+n)
def r(*a):print('—',*a,flush=True);subprocess.run([sys.executable,V+a[0],*a[1:]],check=True,cwd=V+'..',stdout=subprocess.DEVNULL)
net=[k for k in ('komnata','shkaf','tyl') if not os.path.exists(V+'x2/'+k+'.png')]
if net:r('x2.py',*net)
if not os.path.exists(V+'../x2/stol_sverhu.png'):print('— ../vosstanovit.py',flush=True);subprocess.run([sys.executable,V+'../vosstanovit.py'],check=True)
# порядок важен: каждый следующий берёт готовое у прежнего (mesto.py второй раз подряд темнит ноутбук — только после veschi.py)
for s in ('komnata.py','figury.py','shkaf.py','veschi.py','mesto.py','dop.py','dop2.py','veki.py'):r(s)
