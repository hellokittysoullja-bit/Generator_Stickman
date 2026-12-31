#!/bin/bash
# Весь ролик: сверху новый, снизу старый, идут одновременно; между ними узкая полоса с подписями, без счётчика (владелец 31.12).
# ./novyy_sverhu.sh НОВЫЙ.mp4 КУДА.mp4 [CRF]. Четыре куска считаются сразу, потом склейка; звук из нового.
cd "$(dirname "$0")" || exit 1
N=$1; K=$2; CRF=${3:-23}; S=../final_yakorya_belaya.mp4; D=/dev/shm/l5n/ns; rm -rf $D; mkdir -p $D
python3 - $D/polosa.png <<'P'
import sys
from PIL import Image, ImageDraw, ImageFont
W, H = 2560, 120
im = Image.new('RGB', (W, H), '#26222b')
d = ImageDraw.Draw(im)
f = ImageFont.truetype('../../../assets/fonts/ShantellSans-ExtraBold.ttf', 74)
for x, s, vv, c in ((W * 0.25, 'новый', 1, '#8fe39b'), (W * 0.75, 'старый', -1, '#ff9d8f')):
    w, k, y = d.textlength(s, font=f), 22, H / 2
    d.text((x + 30, y - 4), s, font=f, fill=c, anchor='mm')
    a = x + 30 - w / 2 - 46
    d.polygon([(a - k, y + k * vv * 0.8), (a + k, y + k * vv * 0.8), (a, y - k * vv * 0.8)], fill=c)
im.resize((W // 2, H // 2), Image.LANCZOS).save(sys.argv[1])
P
T=(0 95 191 286 381.4)
for i in 0 1 2 3; do
 ( a=${T[$i]}; b=${T[$((i+1))]}
   ffmpeg -y -v error -threads 2 -ss $a -to $b -i "$N" -ss $a -to $b -i $S -loop 1 -i $D/polosa.png -filter_complex "[0:v]fps=30:start_time=0,scale=1280:720:flags=bicubic,setsar=1,setpts=PTS-STARTPTS[a];[1:v]fps=30:start_time=0,scale=1280:720:flags=bicubic,setsar=1,setpts=PTS-STARTPTS[b];[2:v]fps=30,format=yuv420p,setsar=1[p];[a][p][b]vstack=3:shortest=1[v]" -map "[v]" -an -c:v libx264 -preset veryfast -crf $CRF -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 $D/$i.mp4 && echo "кусок $i готов" || echo "СБОЙ $i" ) &
done; wait
for i in 0 1 2 3; do echo "file '$D/$i.mp4'"; done > $D/l.txt
ffmpeg -y -v error -f concat -safe 0 -i $D/l.txt -i "$N" -map 0:v -map 1:a -c copy -shortest -movflags +faststart "$K" && ffprobe -v error -show_entries format=duration,size:stream=width,height,nb_frames -of csv=p=0 "$K" && echo ГОТОВО
