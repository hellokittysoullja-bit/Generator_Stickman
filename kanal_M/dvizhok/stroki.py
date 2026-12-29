# фразы ролика с временем: python3 stroki.py M20 — «начало конец | текст» по предложениям сценария и время каждого слова
import json,sys,re
M=sys.argv[1];B='/home/user/library_M/'+M
W=json.load(open(B+'/m/words.json'));T=open(B+f'/golos/{M}_voice.txt').read()
i=0
for ab in T.split('\n\n'):
    for s in re.split(r'(?<=[.?!»])\s+(?=[«А-ЯЁ])',ab):
        n=len(re.findall(r'[\w-]+',s));q=W[i:i+n];i+=n
        if q:print(f"{q[0][1]:.2f}–{q[-1][2]:.2f} | "+' '.join(f"{w}·{a:.1f}" if k%3==0 else w for k,(w,a,b) in enumerate(q)))
    print()
