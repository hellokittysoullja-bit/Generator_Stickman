import json,sys
D=json.load(open('/home/user/library_M/biblioteka/index.json'))
for n,v in D.items():
    if all(w.lower() in v['opis'].lower() for w in sys.argv[1:]):print(n,'—',v['opis'])
