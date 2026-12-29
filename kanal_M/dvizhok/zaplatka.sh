#!/bin/bash
# ЗАПЛАТКА: перерисовать кусок готового ролика и вклеить без пересборки. zaplatka.sh M14 M14_ne_len 100 120 — секунды кратны 10 (ключевые кадры). Звук остаётся прежним
cd /home/user/library_M;M=$1;N=$2;A=$3;B=$4;D=$(mktemp -d)
P=${P:-4} bash dvizhok/run2.sh $PWD/$M _zap $A $B | tail -1;F=$M/$N.mp4;K=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $F | tr -d ',')
: > $D/l;[ $A -gt 0 ] && { ffmpeg -v error -y -i $F -an -c copy -frames:v $((A*30)) $D/a.mp4;echo "file '$D/a.mp4'" >> $D/l; }
ffmpeg -v error -y -i $M/_zap.mp4 -an -c copy $D/b.mp4;echo "file '$D/b.mp4'" >> $D/l
[ $((B*30)) -lt $K ] && { ffmpeg -v error -y -ss $B -i $F -an -c copy $D/c.mp4;echo "file '$D/c.mp4'" >> $D/l; }
ffmpeg -v error -y -f concat -safe 0 -i $D/l -i $F -map 0:v -map 1:a -c copy -movflags +faststart $D/o.mp4
K2=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $D/o.mp4 | tr -d ',')
[ "$K" = "$K2" ] && mv $D/o.mp4 $F && echo "вклеено, кадров $K" || echo "СОРВАЛОСЬ: было $K, стало $K2";rm -rf $D $M/_zap.mp4
