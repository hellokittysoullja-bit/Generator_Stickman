#!/bin/bash
# НЕСКОЛЬКО ЗАПЛАТОК СРАЗУ + НОВЫЙ ЗВУК. zaplatki.sh M17 M17_disciplina 40-60 160-180 530-540   (секунды кратны 10)
# Рисует только названные куски, вклеивает их и ставит свежий звук (mix.m4a), если сюжет поменял звуки. Старый ролик заменяется, только когда сошлось число кадров
cd /home/user/library_M;M=$1;N=$2;shift 2;F=$M/$N.mp4;D=$(mktemp -d -p $M/m/sb2);sch(){ ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $1 | tr -d ','; }
K=$(sch $F);: > $D/l;p=0;i=0
for r in "$@";do A=${r%-*};B=${r#*-};P=${P:-4} bash dvizhok/run2.sh $PWD/$M _zap$i $A $B | tail -1;[ -f $M/_zap$i.mp4 ] || { echo "СОРВАЛОСЬ на $r";rm -rf $D;exit 1; }
 [ $A -gt $p ] && { ffmpeg -v error -y $([ $p -gt 0 ] && echo "-ss $p") -i $F -an -c copy -frames:v $(((A-p)*30)) $D/a$i.mp4;echo "file '$D/a$i.mp4'" >> $D/l; }
 ffmpeg -v error -y -i $M/_zap$i.mp4 -an -c copy $D/b$i.mp4;rm -f $M/_zap$i.mp4;echo "file '$D/b$i.mp4'" >> $D/l;p=$B;i=$((i+1));done
[ $((p*30)) -lt $K ] && { ffmpeg -v error -y -ss $p -i $F -an -c copy $D/z.mp4;echo "file '$D/z.mp4'" >> $D/l; }
sed -i "s#file '#file '$PWD/#" $D/l;ffmpeg -v error -y -f concat -safe 0 -i $D/l -i $M/m/sb2/m/mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart $D/o.mp4
K2=$(sch $D/o.mp4);[ "$K" = "$K2" ] && mv $D/o.mp4 $F && echo "вклеено кусков $i, кадров $K" || echo "СОРВАЛОСЬ: было $K, стало $K2";rm -rf $D
