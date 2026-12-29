# перенос старого монтажа (М02–М07) на общий движок: port.py M07
import re,sys,os,subprocess
m=sys.argv[1];b=f'/home/user/library_M/{m}/m/';t=open(b+'eng/story.js').read()
k=re.search(r'END_=([\d.]+)',t);end=k.group(1) if k else (re.search(r'END:([\d.]+)',t) or re.match(r'\s*([\d.]+)',open(b+'end.txt').read())).group(1)
t=re.sub(r"const L=require\('./lib'\)",f"const Z=require('/home/user/library_M/dvizhok/shapka.js'),L=Z.L",t,count=1)
t=t.replace('const X=[]','const X=Z.X,M=Z.M;M.END=typeof END_=="undefined"?+require("fs").readFileSync(process.env.MD+"/dur.txt","utf8"):END_',1)
rep={'room':'Z.room','win':'Z.win','face':'Z.face','chap':"(c,n,s,T,t0,col)=>Z.chap(c,n,s,T,t0,col,M['ch'+n])",'Q':'Z.Q'}
if ',title,' in (re.search(r'^const win=.*',t,re.M) or [''])[0]: rep.pop('win') # M04win: там win — окно компьютера
out=[]
sk=0
L=t.split('\n');i=0
while i<len(L):
    l=L[i];k=re.match(r'const (\w+)=',l)
    if k and k.group(1) in rep:
        n=k.group(1);depth=l.count('{')-l.count('}')
        while depth>0: i+=1;depth+=L[i].count('{')-L[i].count('}')
        out.append(f'const {n}={rep[n]};')
    else: out.append(l)
    i+=1
open(b+'story_v1.js','w').write('\n'.join(out));open(b+'dur.txt','w').write(end);open(b+'svoi.txt','w').write('1')
g=[f for f in os.listdir(f'/home/user/library_M/{m}') if f==f'{m}_golos.mp3'][0]
subprocess.run(['ffmpeg','-v','error','-y','-i',f'/home/user/library_M/{m}/{g}','-ar','48000','-ac','1',b+'golos.wav'],check=True)
