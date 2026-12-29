# сборка М01 на его собственном движке: run1.sh имя
MD=/home/user/library_M/M01/m;cd $MD;mkdir -p seg;rm -f seg/*;N=10032;K=16;P=$((N/K+1))
node eng/render.js sfx s.json && python3 /home/user/library_M/dvizhok/audio.py /home/user/library_M/M01 || exit 1
seq 0 $((K-1)) | xargs -P4 -I{} bash -c 'f0=$(({}*'$P'));f1=$((f0+'$P'));[ $f1 -gt '$N' ]&&f1='$N';node eng/render.js seg seg/s$(printf %02d {}).mp4 $f0 $f1 > seg/log{} 2>&1'
ls seg/s*.mp4 | sed "s/seg\///;s/.*/file '&'/" > seg/l.txt
ls seg/log* | xargs grep -L "^ok " | sed 's/^/ОШИБКА В КУСКЕ /'
ffmpeg -v error -y -f concat -i seg/l.txt -i mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart seg/itog.mp4
F=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 seg/itog.mp4);[ "$F" = "$N" ] && mv seg/itog.mp4 ../$1.mp4 && echo DONE $N || echo "СОРВАЛОСЬ: кадров $F из $N"
