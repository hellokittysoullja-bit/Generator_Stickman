import re,sys
p='/home/user/library_M/dvizhok/audio2.py';s=open(p).read();new=sys.stdin.read()
for b in re.split(r'\n(?=def )','\n'+new.strip()):
    b=b.strip('\n')
    if not b:continue
    n=re.match(r'def (\w+)\(',b)[1];m=re.search(r'^def '+n+r'\(.*?(?=^\S)',s,re.M|re.S)
    if m:s=s[:m.start()]+b+'\n'+s[m.end():]
    else:s=s.replace('# ---------- прежние звуки',b+'\n# ---------- прежние звуки',1);print('добавил',n)
open(p,'w').write(s)
