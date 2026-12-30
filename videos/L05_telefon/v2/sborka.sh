#!/bin/bash
# Рендер куска: ./sborka.sh КАДР0 КАДР1 [частей] → /dev/shm/l5n/seg/p_КАДР0_КАДР1.mp4 (склеено без перекодирования)
cd "$(dirname "$0")" || exit 1
a=$1; b=$2; n=${3:-4}; D=/dev/shm/l5n/seg; mkdir -p $D; L=$D/s_$a.txt; : > $L; P=()
for ((i=0;i<n;i++)); do x=$((a+(b-a)*i/n)); y=$((a+(b-a)*(i+1)/n)); f=$D/k_${x}_$y.mp4; echo "file '$f'" >> $L; node proba5.js seg $f $x $y > $f.log 2>&1 & P+=($!); done
ok=1; for p in "${P[@]}"; do wait $p || ok=0; done
grep -l "Error\|нет слоя\|нет позы" $D/k_*.log 2>/dev/null && ok=0
[ $ok = 1 ] && ffmpeg -y -v error -f concat -safe 0 -i $L -c copy $D/p_${a}_$b.mp4 && echo "готово $a $b $(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 $D/p_${a}_$b.mp4) кадров" || echo "СБОЙ $a $b"
