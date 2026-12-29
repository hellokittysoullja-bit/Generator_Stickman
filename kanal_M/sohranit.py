"""Сохраняет рабочую папку второго канала (library_M) в репозиторий: kanal_M/. Готовые видео, wav, node_modules,
стоп-кадры и тексты чужих роликов, сценарии и озвучка (golos, words.json, *_scenariy.txt) не копируются.
python3 sohranit.py            — скопировать новое и изменённое; потом git add kanal_M && git commit && git push"""
import os, re, shutil, sys
A = '/home/user/library_M/'
B = '/home/user/Generator_Stickman/kanal_M/'
SKIP_D = {'node_modules', '__pycache__', 'seg', 'sb2', 'golos', 'v1', 'kadry', 'razbor', 'ist', 'lib_proba', '.git'}
SKIP_F = re.compile(r'(\.(mp4|wav|m4a|mp3|log|pyc)|_scenariy\.txt|_voice\.txt|words\.json|words\w*\.json)$')
PAPKI = ['dvizhok', 'originals', 'biblioteka', 'cutouts', 'kit', 'engine', 'sheets', 'VAU', 'VAU2', 'urok/sborka', 'urok/sborka2']
KOREN = re.compile(r'\.(py|js|sh)$|^(README\.md|NACHALO\.md|OPISANIE_muzyka\.txt|catalog\.json|spent\.json|telegram_qr_RU_ADHD\.jpg)$')
n = [0, 0]


def put(r):
    a, b = A + r, B + r
    os.makedirs(os.path.dirname(b), exist_ok=True)
    s = os.stat(a)
    n[1] += s.st_size
    if os.path.exists(b) and os.path.getsize(b) == s.st_size and os.path.getmtime(b) >= s.st_mtime:
        return
    if r == 'README.md':
        t = open(a).read()
        open(b, 'w').write(re.sub(r'\s*\(?session_\w+\)?', '', t))
    else:
        shutil.copy2(a, b)
    n[0] += 1


def walk(d, ok=lambda f: True):
    for p, ds, fs in os.walk(A + d):
        ds[:] = [x for x in ds if x not in SKIP_D and not x.startswith('kus_')]
        for f in fs:
            if not SKIP_F.search(f) and ok(f) and not os.path.islink(p + '/' + f):
                put(os.path.relpath(p + '/' + f, A))


for f in os.listdir(A):
    if os.path.isfile(A + f) and KOREN.search(f):
        put(f)
put('urok/plan.md')
for f in ('urok/fakty_M17_M20.md', 'urok/psihologiya/FORMAT.md', 'OPISANIYA_M17_M20.txt'):
    if os.path.exists(A + f):
        put(f)
for d in ('dorogie', 'prostye', 'nashi', 'remeslo'):
    for f in os.listdir(A + 'urok/' + d):
        if f.endswith('.md'):
            put(f'urok/{d}/{f}')
for d in PAPKI:
    walk(d)
for f in os.listdir(A + 'dvizhok/pic'):  # ссылки: кладём сами файлы
    if f == 'qr.png' or f.startswith('bg_'):
        put('dvizhok/pic/' + f)
for d in sorted(os.listdir(A)):
    if re.fullmatch(r'M\d\d', d) and os.path.isdir(A + d + '/m'):
        walk(d + '/m', lambda f: f.endswith(('.js', '.py', '.sh')) or f in ('svoi.txt', 'fon.json', 'tishina.json', 'dur.txt'))
    if os.path.isdir(A + d + '/v3/m'):
        walk(d + '/v3/m', lambda f: f.endswith('.js') or f == 'dur.txt')
    for v in ('/v4/m', '/v5/m'):
        if not os.path.isdir(A + d + v):
            continue
        walk(d + v, lambda f: f.endswith(('.js', '.sh')) or f in ('dur.txt', 'pages.json', 'scr.json'))
print(f'скопировано {n[0]}, всего {n[1] / 1e6:.0f} МБ')
