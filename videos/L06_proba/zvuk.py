# звук пробы: голос кота + звуки владельца из assets/sfx (без музыки и без фона места)
import subprocess,numpy as np,sys
from scipy.io import wavfile
R=48000;B='/home/user/Generator_Stickman/assets/sfx/';D=50.4
def chit(p,af='anull'):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout;return np.frombuffer(b,np.float32).reshape(-1,2).copy()
g=chit('golos/section_00.mp3','highpass=f=70,acompressor=threshold=-26dB:ratio=3.2:attack=6:release=110:knee=6:makeup=1')
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
a=np.abs(g).max(1);akt=a>10**(-38/20);gl=rms(g[akt]);print('голос, речь RMS',round(gl,1))
M=np.zeros((int(D*R),2),np.float32);n=min(len(g),len(M));M[:n]+=g[:n]
# имя, файл, где пик в файле, куда поставить пик, громкость пика речи относительно голоса, дБ, [обрезать до, с]
Z=[('fast_whoosh','reels/fast_whoosh*',.13,.17,-9,None),('typing','reels/typing_mech.mp3',.1,.62,-13,1.02),('keyboard_soft','reels/keyboard_soft.mp3',.09,1.72,-12,.62),('notify_2','reels/notify_2*',.09,8.64,-7,None),('swoosh','reels/swoosh.mp3',.35,11.12,-7,None),('shock','reels/shock*',.2,11.95,-11,None),
('pencil_a','pencil_a.mp3',0,16.04,-13,1.5),('fast_whoosh','reels/fast_whoosh*',.13,18.44,-8,None),('swoosh_deep','reels/swoosh_deep_low.wav',.7,19.62,-9,None),('swoosh','reels/swoosh.mp3',.35,23.86,-8,None),('ding','reels/ding_iphone.mp3',.09,26.9,-9,None),('swoosh_deep','reels/swoosh_deep_low.wav',.7,34.32,-8,None),
('fast_whoosh','reels/fast_whoosh*',.13,38.2,-8,None),('shock','reels/shock*',.2,41.35,-9,None),('pencil_b','pencil_b.mp3',0,41.66,-13,1.2),('level_up','reels/level_up*',.18,43.04,-9,None),('swoosh','reels/swoosh.mp3',.35,45.46,-7,None),('ding','reels/ding_iphone.mp3',.09,47.68,-6,None)]
import glob
for im,f,pk,t,db,cut in Z:
    p=sorted(glob.glob(B+f));assert p,f;x=chit(p[0])
    if cut:x=x[:int(cut*R)];k=int(.06*R);x[-k:]*=np.linspace(1,0,k)[:,None]
    w=int(.05*R);e=np.sqrt(np.convolve((x**2).mean(1),np.ones(w)/w,'same'));x*=10**((gl+3+db)/20)/(e.max()+1e-9);i=int((t-pk)*R);j=0
    if i<0:j=-i;i=0
    x=x[j:j+len(M)-i];M[i:i+len(x)]+=x;print(f'{im:14s} {t:6.2f} с, {len(x)/R:.2f} с, {db} дБ')
wavfile.write('/tmp/claude-0/s/462109446119/scratchpad/l6/smes.wav',R,M)
S='/tmp/claude-0/s/462109446119/scratchpad/l6/'
def izm(p,af='anull'):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af',af+',ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;o=o[o.rindex('Integrated'):];import re;return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1])
I,P=izm(S+'smes.wav');up=-13.9-I
for q in range(4):
    af=f'volume={up:.2f}dB,alimiter=limit=0.80:attack=3:release=60:level=disabled';I2,P2=izm(S+'smes.wav',af);print('подъём',round(up,2),'->',I2,'LUFS, пик',P2)
    if abs(I2+13.9)<.15:break
    up+=-13.9-I2
subprocess.run(['ffmpeg','-y','-v','error','-i',S+'smes.wav','-af',af,'-ar','48000',S+'zvuk.wav'],check=True)
