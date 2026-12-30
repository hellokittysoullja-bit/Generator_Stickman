# после свежего клона: исходники из библиотеки → gen/, увеличение ×2 → x2/, закрытые глаза → sloi/zv_*. python3 vosstanovit.py [--bez-x2]
# слои sloi/ лежат в git, поэтому для рендера нужны только x2/stol_sverhu, x2/glazami_telefona и zv_*; остальные x2 — если резать новое
import json,os,shutil,subprocess,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));B='../../library/cat/originals/';os.makedirs('gen',exist_ok=True)
for n,f in json.load(open('gen_spisok.json')).items():
    if not os.path.exists('gen/'+n):shutil.copy(B+f,'gen/'+n)
if '--bez-x2' not in sys.argv:
    import narezka
    for k in ('stol_sverhu','glazami_telefona',*sys.argv[1:]):narezka.x2(k)
subprocess.run([sys.executable,'veki.py'],check=True)
