import sys,os,json,re
sys.path.insert(0,'/home/user/Generator_Stickman/scripts')
import env;env.load_env()
import lumean_tts as L
D='/home/user/library_M/VAU/golos/'
b=[x.strip() for x in open(D+'../VAU_scenariy.txt').read().split('\n')[1:] if x.strip() and not x.startswith('[')]
t='\n\n'.join(b).replace('Telegram','телеграм').replace('СДВГ','эс-дэ-вэ-гэ')
open(D+'VAU_voice.txt','w').write(t);print(len(b),len(t),flush=True)
r=L.process_section(os.environ['LUMEAN_API_KEY'],'01a2b6ea-fdc9-7add-9a3b-679e840a632a',D[:-1],0,'VAU',t,'VAU')
print({k:v for k,v in r.items() if k!='alignment'})
json.dump(r.get('alignment'),open(D+'alignment.json','w'),ensure_ascii=False)
print(L.audio_duration(r['audio_path']))
