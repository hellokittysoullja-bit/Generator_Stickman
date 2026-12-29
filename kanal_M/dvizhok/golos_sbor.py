# голос -> golos.wav (1.07) + words.json; паузы: {"после слова k-го вхождения": секунды}
import sys,json,subprocess,re,numpy as np
M=sys.argv[1];B='/home/user/library_M/'+M;import os;os.makedirs(B+'/m',exist_ok=True)
P=json.loads(sys.argv[2]) if len(sys.argv)>2 else [] # [[слово,номер,сек]]
A=json.load(open(B+'/golos/alignment.json'));W=[];cur=None
for ch,a,b in A:
    if re.match(r'[\w-]',ch):
        if cur is None:cur=[ch,a,b]
        else:cur[0]+=ch;cur[2]=b
    elif cur:W.append(cur);cur=None
if cur:W.append(cur)
W=[[w,a/1.07,b/1.07] for w,a,b in W]
SR=48000;x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',B+'/golos/section_00.mp3','-af','atempo=1.07','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
off=0;out=[];last=0
ins=[]
for w,n,s in P:
    k=[i for i,q in enumerate(W) if q[0].lower()==w][n];e=W[k][2];nx=W[k+1][1];c=(e+nx)/2;ins.append((c,s,k))
ins.sort()
for c,s,k in ins:
    i=int(c*SR);out+= [x[last:i],np.zeros(int(s*SR),np.float32)];last=i
    for q in W[k+1:]:q[1]+=s;q[2]+=s
out.append(x[last:]);x=np.concatenate(out)
import wave
with wave.open(B+'/m/golos.wav','wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
json.dump([[w,round(a,3),round(b,3)] for w,a,b in W],open(B+'/m/words.json','w'),ensure_ascii=False)
d=round(max(len(x)/SR,W[-1][2])+1.6,2);open(B+'/m/dur.txt','w').write(str(d));print(M,d,len(W))
