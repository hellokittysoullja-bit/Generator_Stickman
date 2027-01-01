"""Весь путь вырезки одной командой: исходный слой → цвет → глаза → огонёк → края → вещи → сплошная тушь → набор.

python3 library/nabor/zanovo.py ПАПКА [--v-nabor]     промежуточные слои — в ПАПКУ (нужно ~3 ГБ), --v-nabor — сразу сложить в набор
--kraya-gotovy — менялись только veshchi.py или tush.json: цвет, глаза, огонёк и края из ПАПКИ берутся как есть (полминуты вместо пяти)

Обработка начинается всегда с исходных вырезок, а не с того, что уже лежит в наборе: правка поверх правки портит слой (так у магнита
отъело краску вдоль контура). Исходные вырезки хранит git: коммит ISH — последний, где слои ещё не тронуты. Новый слой сначала
кладётся в набор как вырезан, коммит записывается в NOVYE, и только потом правится.
"""

import json
import os
import shutil
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
ISH = '4a17ebe6e73289a22aa53db6528e740ec3314595'
NOVYE = {}  # имя слоя: коммит, где лежит его исходная вырезка


def git(*a):
    return subprocess.run(['git', '-C', D, *a], capture_output=True, check=True).stdout


def dostat(T, L):
    """исходные слои и их описания из истории"""
    for k in {ISH, *NOVYE.values()}:
        if subprocess.run(['git', '-C', D, 'cat-file', '-e', k + '^{commit}'], capture_output=True).returncode:
            git('fetch', '-q', '--depth', '1', 'origin', k)
    kor = os.path.relpath(D, git('rev-parse', '--show-toplevel').decode().strip())
    iz = lambda f, k=ISH: git('show', f'{k}:{kor}/{f}')  # noqa: E731
    os.makedirs(T, exist_ok=True)
    N = json.loads(iz('nabor.json'))
    for f in ('zrachki.json', 'pozy.json'):
        with open(os.path.join(T, f), 'wb') as h:
            h.write(iz(f))
    for n, k in NOVYE.items():
        N[n] = json.loads(iz('nabor.json', k))[n]
    # слой-заплатка собирается вместе с основой
    L = {x for n in L if n in N for x in (n, N[n].get('ot', n))}
    for n in L:
        os.makedirs(os.path.join(T, N[n]['p']), exist_ok=True)
        with open(os.path.join(T, N[n]['p'], n + '.webp'), 'wb') as h:
            h.write(iz(f"{N[n]['p']}/{n}.webp", NOVYE.get(n, ISH)))
    with open(os.path.join(T, 'nabor.json'), 'w', encoding='utf8') as h:
        json.dump(N, h, ensure_ascii=False)


def polozhit(iz, v):
    for f in os.listdir(iz):
        if f.endswith('.png'):
            t = os.path.join(v, f)
            if os.path.exists(t):
                os.remove(t)
            os.link(os.path.join(iz, f), t)


def main():
    T = os.path.abspath(sys.argv[1])
    p = {k: os.path.join(T, k) for k in ('ish', 'glaza', 'hvost', 'do', 'kraya', 'vse', 'veshchi', 'tush')}
    kraya = '--kraya-gotovy' in sys.argv
    for k in ('vse', 'veshchi', 'tush') if kraya else p:
        shutil.rmtree(p[k], ignore_errors=True)
    sr = dict(os.environ, NABOR_ISH=p['ish'], SLOI=p['vse'])
    shag = lambda f, *a: subprocess.run([sys.executable, os.path.join(D, f), *a], env=sr, check=True)  # noqa: E731
    if not kraya:
        with open(os.path.join(D, 'nabor.json'), encoding='utf8') as h:
            dostat(p['ish'], json.load(h))
        shag('cveta.py', p['ish'])
        shag('glaza.py', p['glaza'])
        shag('ogonek.py', p['hvost'], '--iz', p['glaza'])
        os.makedirs(p['do'])
        for k in ('glaza', 'hvost'):
            polozhit(p[k], p['do'])
        shag('kraya.py', p['kraya'], '--iz', p['do'])
    os.makedirs(p['vse'])
    for k in ('do', 'kraya'):
        polozhit(p[k], p['vse'])
    for k in ('veshchi', 'tush'):
        shag(k + '.py', p[k])
        polozhit(p[k], p['vse'])
    L = [{'s': f[:-4], 'f': os.path.join(p['vse'], f)} for f in sorted(os.listdir(p['vse']))]
    with open(os.path.join(T, 'spisok.json'), 'w', encoding='utf8') as h:
        json.dump(L, h, ensure_ascii=False, indent=0)
    print('готово слоёв:', len(L))
    if '--v-nabor' in sys.argv:
        for k, f in (('glaza', 'zrachki.json'), ('hvost', 'pozy.json')):
            shutil.copy(os.path.join(p[k], f), os.path.join(D, f))
        subprocess.run([sys.executable, os.path.join(D, 'upakovat.py'), os.path.join(T, 'spisok.json'), '--zanovo'], check=True)
        print('дальше: python3 library/nabor/osmotr.py --list … — посмотреть и принять')


if __name__ == '__main__':
    main()
