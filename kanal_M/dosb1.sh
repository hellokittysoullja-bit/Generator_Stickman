# дособрать только изменённые куски М01: dosb1.sh "3 4 7"
MD=/home/user/library_M/M01/m;cd $MD;N=10032;P=628
node eng/render.js sfx s.json && python3 /home/user/library_M/dvizhok/audio.py /home/user/library_M/M01 || exit 1
echo $1 | tr ' ' '\n' | xargs -P3 -I{} bash -c 'f0=$(({}*'$P'));f1=$((f0+'$P'));[ $f1 -gt '$N' ]&&f1='$N';node eng/render.js seg seg/s$(printf %02d {}).mp4 $f0 $f1 > seg/log{} 2>&1'
ls seg/log* | xargs grep -L "^ok " | sed 's/^/ОШИБКА В КУСКЕ /'
ffmpeg -v error -y -f concat -i seg/l.txt -i mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart seg/itog.mp4
F=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 seg/itog.mp4);[ "$F" = "$N" ] && mv seg/itog.mp4 ../M01_final_v2.mp4 && echo DONE $N || echo "СОРВАЛОСЬ: кадров $F из $N"
