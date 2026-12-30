"""Все слои третьей пробы заново: python3 v3/sobrat.py (≈1 минута; слои второй пробы собирает v2/sobrat.py, если их нет).
Сами слои v3/sloi в git не лежат. Дальше: node v3/proba3.js seg …, python3 v3/zvuk_v3.py ПАПКА, склейка ffmpeg."""

import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

V = os.path.dirname(os.path.abspath(__file__))
t0 = time.time()


def r(*a):
    p = subprocess.run(
        [sys.executable, os.path.join(V, a[0]), *a[1:]],
        cwd=V,
        capture_output=True,
        text=True,
    )
    if p.returncode:
        raise SystemExit(a[0] + '\n' + p.stderr[-1500:])
    print(f'{time.time() - t0:5.0f} с', *a, flush=True)


if __name__ == '__main__':
    os.makedirs(os.path.join(V, 'sloi'), exist_ok=True)
    if not os.path.exists(os.path.join(V, '..', 'v2', 'sloi', 'hvost_dl.png')):
        r(os.path.join('..', 'v2', 'sobrat.py'))
    r('upscale_x2.py', '94b46fdf')
    r('cvet3.py')
    # остальные друг от друга не зависят
    with ThreadPoolExecutor(3) as e:
        list(
            e.map(
                lambda a: r(*a),
                [
                    ('kukla3.py',),
                    ('ekran.py',),
                    ('fony3.py',),
                    ('veschi3.py',),
                    ('telefon3.py',),
                    ('pometki3.py',),
                    ('predmet_x2.py', 'noutbuk_levyi:nout_zad', 'lampa_kot:lampa'),
                ],
            )
        )
