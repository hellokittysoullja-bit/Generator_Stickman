#!/bin/bash
# СБОРКА 2 (render2.js + audio2.py). Старые файлы ролика (mix.m4a, s.json, seg) не трогает: всё рабочее — в m/sb2/.
#   run2.sh M11 M11_imya            — весь ролик → M11/M11_imya.mp4
#   run2.sh M11 M11_imya T0 T1      — кусок по секундам со звуком → M11/M11_imya.mp4 (для проб)
#   первый аргумент может быть путём к папке, где лежит m/ (story.js, words.json, dur.txt, golos.wav)
#   P=3 — сколько кусков рисовать сразу (по умолчанию 3, для кусков 2); ZANOVO=1 — пересобрать звук, даже если он не менялся
#   MIN=50 — остановиться через 50 с и продолжить следующим таким же запуском (готовые куски не рисуются снова)
E=/home/user/library_M/dvizhok;R=$1;[ -d "$R/m" ] || R=/home/user/library_M/$1;[ -f "$R/m/story.js" ] || { echo "нет $R/m/story.js";exit 1; }
R=$(cd "$R" && pwd);export MD=$R/m;S=$MD/sb2;M=$S/m;mkdir -p $M $S/seg;cd $MD;T00=$(date +%s)
DUR=$(cat dur.txt);N=$(python3 -c "print(int(float('$DUR')*30))");T0=$3;T1=$4
# звук: в отдельной папке, голос ссылкой
for f in golos.wav words.json dur.txt;do ln -sfn $MD/$f $M/$f;done
for f in fon.json tishina.json;do rm -f $M/$f;[ -f $f ] && cp $f $M/$f;done
node $E/render2.js sfx $M/s.json || { echo "СОРВАЛОСЬ: сюжет не прошёл sfx";exit 1; }
K=$(cat $M/s.json $M/fon.json $M/tishina.json $E/audio2.py 2>/dev/null | cat - <(stat -Lc '%s %Y' golos.wav) | md5sum)
if [ -n "$ZANOVO" ] || [ ! -f $M/mix.m4a ] || [ "$K" != "$(cat $S/zvuk.md5 2>/dev/null)" ];then rm -f $S/zvuk.md5
 if ! python3 $E/audio2.py $S > $S/zvuk.log 2>&1 || [ ! -s $M/mix.m4a ];then echo "audio2.py не справился, звук старым audio.py (без тишины, фонов и новых звуков): $(tail -1 $S/zvuk.log)"
  python3 - $M $E <<'PY'
import json,sys,re
m,e=sys.argv[1:];s=json.load(open(m+'/s.json'));json.dump(s,open(m+'/s_polnyy.json','w'));src=open(e+'/audio.py').read()
b=set(re.findall(r"['\"]([a-z_0-9]+)['\"]\s*:",src))|set(re.findall(r"B\[['\"]([a-z_0-9]+)",src));z=set()
for q in s:
    if q['k'] not in b:z.add(q['k']);q['k']='tr_push' if q['k'].startswith('tr_') and 'tr_push' in b else 'pop'
json.dump(s,open(m+'/s.json','w'));print('заменены на простые:',*sorted(z))
PY
  python3 $E/audio.py $S || { echo "СОРВАЛОСЬ: звук";exit 1; };mv $M/s_polnyy.json $M/s.json
 else echo "$K" > $S/zvuk.md5;fi;cat $S/zvuk.log;fi
F0=0;F1=$N;G=$S/seg;[ -n "$T1" ] && { F0=$(python3 -c "print(max(0,int($T0*30)))");F1=$(python3 -c "print(min($N,int($T1*30)))");G=$S/kus_${F0}_$F1; }
[ "$F1" -gt "$F0" ] || { echo "пустой кусок";exit 1; }
# куски старой версии сюжета или движка выбрасываем
KV=$(cat story.js $E/*.js $(ls $MD/*.js 2>/dev/null) | md5sum);mkdir -p $G;[ "$KV" = "$(cat $G/versiya 2>/dev/null)" ] || { rm -f $G/*;echo "$KV" > $G/versiya; }
L=$((F1-F0));SH=$(( L>1800 ? 300 : (L+3)/4 ));[ $SH -lt 1 ] && SH=1;n=$(( (L+SH-1)/SH ));KON=$((T00+${MIN:-999999}))
export G F0 F1 SH E KON
seq 0 $((n-1)) | xargs -P${P:-$([ $n -gt 4 ] && echo 3 || echo 2)} -I{} bash -c 'i=$(printf %03d {});[ -f $G/s$i.mp4 ] && exit 0;[ $(date +%s) -ge $KON ] && exit 0;a=$((F0+{}*SH));b=$((a+SH));[ $b -gt $F1 ]&&b=$F1;node $E/render2.js seg $G/t$i.mp4 $a $b > $G/log$i 2>&1;grep -q "^ok " $G/log$i && mv $G/t$i.mp4 $G/s$i.mp4 || { echo "ОШИБКА В КУСКЕ $i (кадры $a–$b): $(tail -3 $G/log$i | cut -c1-300)"; }'
g=$(ls $G/s*.mp4 2>/dev/null | wc -l);[ "$g" = "$n" ] || { echo "готово кусков $g из $n — запусти ту же команду ещё раз";exit 2; }
ls $G/s*.mp4 | sed "s/.*/file '&'/" > $G/l.txt
if [ -n "$T1" ];then ffmpeg -v error -y -f concat -safe 0 -i $G/l.txt -ss $(python3 -c "print($F0/30)") -t $(python3 -c "print($L/30)") -i $M/mix.m4a -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart $G/itog.mp4
else ffmpeg -v error -y -f concat -safe 0 -i $G/l.txt -i $M/mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart $G/itog.mp4;fi
F=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $G/itog.mp4 | tr -d ',')
if [ "$F" = "$L" ];then mv $G/itog.mp4 $R/$2.mp4;echo "DONE $L кадров за $(( $(date +%s)-T00 )) с → $R/$2.mp4";[ -n "$T1" ] && rm -rf $G;rm -f $G/s*.mp4;exit 0;else echo "СОРВАЛОСЬ: кадров $F из $L";exit 1;fi
