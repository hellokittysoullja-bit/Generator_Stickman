# СЛЫШУ: прогнать голос ролика через распознавание речи и показать, где услышанное расходится со сценарием (оговорки, съеденные слова).
#   один раз: python3 -m venv ПАПКА && ПАПКА/bin/pip install faster-whisper   (модель small, ~480 МБ, скачается сама)
#   ПАПКА/bin/python dvizhok/slyshu.py M17          — нужны M17/golos/section_00.mp3 и M17/m/words.json; 12 минут голоса ≈ 2,5 минуты
# Читать глазами: цифры, падежи и редкие слова («дзынь», «сомелье») распознаватель путает сам. Беда — пропавшее слово или другое по смыслу.
import sys,json,re,difflib,subprocess,os
import numpy as np
from faster_whisper import WhisperModel
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));R=sys.argv[1];P=f'{D}/{R}/golos/section_00.mp3'
x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',P,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
seg,_=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3).transcribe(x,language='ru',beam_size=5,word_timestamps=True,condition_on_previous_text=False)
nz=lambda s:re.sub(r'[^а-яa-z0-9 ]',' ',s.lower().replace('ё','е').replace('-',' ')).split()
A=[(q,a) for w,a,b in json.load(open(f'{D}/{R}/m/words.json')) for q in nz(w)];H=[q for s in seg for w in s.words for q in nz(w.word)]
m=difflib.SequenceMatcher(None,[q[0] for q in A],H,autojunk=False);print('совпало %.1f %%'%(m.ratio()*100))
for t,i,j,k,l in m.get_opcodes():
    a=' '.join(q[0] for q in A[i:j]);b=' '.join(H[k:l])
    if t!='equal' and a.replace(' ','')!=b.replace(' ',''):print(f"{A[min(i,len(A)-1)][1]:.1f}  …{' '.join(q[0] for q in A[max(0,i-2):i])} [{a}] → [{b}]")
