# звук второй пробы: голос кота + звуки владельца из assets/sfx (без музыки); не чаще двух на 10 с, переходы не в счёт
import subprocess,numpy as np,sys
from scipy.io import wavfile
R=48000;B='/home/user/Generator_Stickman/assets/sfx/';D=42.4
def chit(p,af='anull'):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(b,np.float32).reshape(-1,2).copy()
g=chit('v2/golos/section_00.mp3','highpass=f=70,acompressor=threshold=-26dB:ratio=3.2:attack=6:release=110:knee=6:makeup=1')
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
a=np.abs(g).max(1);akt=a>10**(-38/20);gl=rms(g[akt]);print('голос, речь RMS',round(gl,1))
M=np.zeros((int(D*R),2),np.float32);n=min(len(g),len(M));M[:n]+=g[:n]
# имя, файл, где пик в файле, куда поставить пик, громкость пика речи относительно голоса, дБ, [обрезать до, с]
Z=[('fast_whoosh','reels/fast_whoosh*',.13,.17,-9,None),('typing','reels/typing_mech.mp3',.1,.62,-13,1.02),('notify_2','reels/notify_2*',.09,8.54,-7,None),('swoosh','reels/swoosh.mp3',.35,10.96,-7,None),
('pencil_a','pencil_a.mp3',0,15.63,-13,1.5),('fast_whoosh','reels/fast_whoosh*',.13,17.86,-8,None),('oof','reels/oof*',.1,23.46,-7,None),('ding','reels/ding_iphone.mp3',.09,26.34,-9,None),
('fast_whoosh','reels/fast_whoosh*',.13,31.2,-8,None),('pencil_b','pencil_b.mp3',0,34.7,-13,1.2),('level_up','reels/level_up*',.18,36.08,-9,None),('swoosh','reels/swoosh.mp3',.35,38.55,-8,None),('shock','reels/shock*',.2,39.0,-10,None),('fast_whoosh','reels/fast_whoosh*',.13,41.1,-9,None)]
import glob
for im,f,pk,t,db,cut in Z:
    p=sorted(glob.glob(B+f));assert p,f;x=chit(p[0])
    if cut:x=x[:int(cut*R)];k=int(.06*R);x[-k:]*=np.linspace(1,0,k)[:,None]
    w=int(.05*R);e=np.sqrt(np.convolve((x**2).mean(1),np.ones(w)/w,'same'));x*=10**((gl+3+db)/20)/(e.max()+1e-9);i=int((t-pk)*R);j=0
    if i<0:j=-i;i=0
    x=x[j:j+len(M)-i];M[i:i+len(x)]+=x;print(f'{im:14s} {t:6.2f} с, {len(x)/R:.2f} с, {db} дБ')
wavfile.write('/tmp/claude-0/s/462109446119/scratchpad/l6/smes2.wav',R,M)
S='/tmp/claude-0/s/462109446119/scratchpad/l6/'
def izm(p,af='anull'):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af',af+',ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;o=o[o.rindex('Integrated'):];import re;return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1])
I,P=izm(S+'smes2.wav');up=-13.9-I
for q in range(4):
    af=f'volume={up:.2f}dB,alimiter=limit=0.80:attack=3:release=60:level=disabled';I2,P2=izm(S+'smes2.wav',af);print('подъём',round(up,2),'->',I2,'LUFS, пик',P2)
    if abs(I2+13.9)<.15:break
    up+=-13.9-I2
subprocess.run(['ffmpeg','-y','-v','error','-i',S+'smes2.wav','-af',af,'-ar','48000',S+'zvuk2.wav'],check=True)
