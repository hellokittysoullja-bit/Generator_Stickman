# вставить живые паузы: python3 pauzy.py голос.mp3 words_raw.json  ->  ../M05_golos.mp3, words.json
# words_raw: [[слово,начало,конец]] уже во времени этого файла. Паузы ставятся после фразы (слово-якорь + его номер).
import sys,json,subprocess,re
SRC,W=sys.argv[1],json.load(open(sys.argv[2]))
n=lambda s:re.sub(r'[^а-яёa-z0-9-]','',s.lower())
w=[n(x[0]) for x in W]
def end(ph):
    q=[n(x) for x in ph.split()];r=[i+len(q)-1 for i in range(len(w)-len(q)+1) if w[i:i+len(q)]==q];assert len(r)==1,(ph,len(r));return r[0]
def gap(i):return (W[i][2]+W[i+1][1])/2
ins=[]                       # (момент исходника, сколько добавить)
for ph,s in (('Сёма подождёт',4),('потому что боюсь что',6),('Даю тебе десять секунд',10),('Можно прямо в заметки в телефоне',5)):
    i=end(ph);ins.append((gap(i),max(0,s-(W[i+1][1]-W[i][2]))))
# таймер 30 секунд: от конца «время пошло» до начала «Всё, время»
a=end('Давай время пошло');b1=end('пользоваться дискетой');b2=end('посиди ещё чуть-чуть');z=b2+1
free=30-(W[z][1]-W[a][2]);assert free>0,free
first=4;half=15-(W[b1+1][1]-W[a][2])-first   # «Уже половина» ровно на 15-й секунде
assert 0<half<free-first,(half,free)
ins+=[(gap(a),first),(gap(b1),half),(gap(b2),free-first-half)];ins.sort()
sh=lambda t:t+sum(d for q,d in ins if t>=q)
out=[[x[0],round(sh(x[1]),3),round(sh(x[2]),3)] for x in W]
f='';prev=0;k=len(ins);L=[]
for i,(q,d) in enumerate(ins+[(None,0)]):
    f+=f"[0:a]atrim={prev}"+(f":{q}" if q else '')+f",asetpts=N/SR/TB,aresample=48000"+(f",apad=pad_dur={d}" if d else '')+f"[a{i}];";L.append(f'[a{i}]');prev=q
subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-filter_complex',f+''.join(L)+f'concat=n={k+1}:v=0:a=1[o]','-map','[o]','-b:a','256k','../M05_golos.mp3'],check=True)
json.dump(out,open('words.json','w'),ensure_ascii=False)
print('таймер',out[a][2],out[z][1],'половина на',round(out[b1+1][1]-out[a][2],2),'конец',out[-1][2]);assert out[-1][2]<299,'длиннее пяти минут'
