#!/bin/bash
# Рендер по сценам: ./rend.sh ДО_СЕКУНДЫ [сцена…] — перечисленные сцены (или недостающие) заново, потом склейка в /dev/shm/l5n/seg/vse.mp4
cd "$(dirname "$0")" || exit 1
do_=$1; shift; D=/dev/shm/l5n/sc; mkdir -p $D
python3 - "$do_" "$@" > $D/plan.txt <<'P'
import subprocess, sys, os, math
do_ = float(sys.argv[1]); nado = set(sys.argv[2:])
L = [l.split() for l in subprocess.run(['node', 'proba5.js', 'list'], capture_output=True, text=True, check=True).stdout.strip().split('\n')]
L = [(float(t), n) for t, n in L]
K = lambda t: math.ceil((t - 1e-6) * 30 - 1e-9)
with open('/dev/shm/l5n/sc/skleit.txt', 'w') as f:
    for i, (t, n) in enumerate(L):
        a, b = K(t), K(min(do_, L[i + 1][0] if i + 1 < len(L) else do_))
        if b <= a: continue
        f.write(f"file '/dev/shm/l5n/sc/{n}.mp4'\n")
        p = f'/dev/shm/l5n/sc/{n}.mp4'; m = f'/dev/shm/l5n/sc/{n}.kadry'
        est = os.path.exists(p) and os.path.exists(m) and open(m).read() == f'{a} {b}'
        if n in nado or not est:
            print(n, a, b)
P
sort -k1,1 $D/plan.txt >/dev/null; export D
awk '{print $3-$2, $0}' $D/plan.txt | sort -rn | cut -d' ' -f2- | xargs -P 4 -L 1 bash -c 'node proba5.js seg $D/$0.mp4 $1 $2 > $D/$0.log 2>&1 && grep -q готово $D/$0.log && printf "%s %s" $1 $2 > $D/$0.kadry || echo "СБОЙ $0: $(tail -2 $D/$0.log)"'
ffmpeg -y -v error -f concat -safe 0 -i $D/skleit.txt -c copy $D/vse.mp4 && echo "склеено, кадров $(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 $D/vse.mp4)"
