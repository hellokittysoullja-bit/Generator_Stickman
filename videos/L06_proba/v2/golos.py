# озвучка пробы L06 голосом канала L (шаблон из docs/reels_brand.json), одним тейком
import sys,os,json
R='/home/user/Generator_Stickman';sys.path.insert(0,R+'/scripts')
import env;env.load_env()
import lumean_tts as L
D=R+'/videos/L06_proba/v2/golos'
t=open(R+'/videos/L06_proba/v2/tekst.txt').read().strip()
v=json.load(open(R+'/docs/reels_brand.json'))['voice_template']
r=L.process_section(os.environ['LUMEAN_API_KEY'],v,D,0,'L06p2',t,'L06p2')
print({k:x for k,x in r.items() if k!='alignment'})
json.dump(r.get('alignment'),open(D+'/alignment.json','w'),ensure_ascii=False)
print(L.audio_duration(r['audio_path']))
