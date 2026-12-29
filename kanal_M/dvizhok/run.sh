# полная сборка: run.sh M08 M08_bardak
export MD=/home/user/library_M/$1/m;cd $MD;mkdir -p seg;rm -f seg/*;E=/home/user/library_M/dvizhok
N=$(python3 -c "print(int(float(open('$MD/dur.txt').read())*30))");K=16;P=$((N/K+1))
node $E/render.js sfx $MD/s.json && python3 $E/audio.py /home/user/library_M/$1 || exit 1
seq 0 $((K-1)) | xargs -P${3:-4} -I{} bash -c 'f0=$(({}*'$P'));f1=$((f0+'$P'));[ $f1 -gt '$N' ]&&f1='$N';node '$E'/render.js seg seg/s$(printf %02d {}).mp4 $f0 $f1 > seg/log{} 2>&1'
ls seg/s*.mp4 | sed "s/seg\///;s/.*/file '&'/" > seg/l.txt
ls seg/log* | xargs grep -L "^ok " | sed 's/^/ОШИБКА В КУСКЕ /'
ffmpeg -v error -y -f concat -i seg/l.txt -i mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart seg/itog.mp4
F=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 seg/itog.mp4);[ "$F" = "$N" ] && mv seg/itog.mp4 ../$2.mp4 && echo DONE $N || echo "СОРВАЛОСЬ: кадров $F из $N"
