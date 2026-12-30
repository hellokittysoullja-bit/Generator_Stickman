#!/bin/bash
# Сверху старая версия, снизу новая: ./bylo_stalo.sh НОВОЕ.mp4 (картинка со звуком) КУДА.mp4 С ПО
cd "$(dirname "$0")" || exit 1
n=$1; o=$2; a=${3:-0}; b=${4:-381.4}; P=/dev/shm/l5n/polosa.png
python3 - "$P" <<'P'
import sys
from PIL import Image, ImageDraw, ImageFont
W, H = 1280, 60
im = Image.new('RGB', (W, H), '#26222b')
d = ImageDraw.Draw(im)
f = ImageFont.truetype('../../../assets/fonts/ShantellSans-ExtraBold.ttf', 34)
d.text((W * 0.25, H / 2 - 1), '▲', font=ImageFont.load_default(22), fill='#ff8f7f', anchor='mm') if 0 else None
def tr(x, vv, c):
    y = H / 2
    k = 11
    d.polygon([(x - k, y + k * vv * 0.8), (x + k, y + k * vv * 0.8), (x, y - k * vv * 0.8)], fill=c)
tr(W * 0.25 - 74, 1, '#ff9d8f')
d.text((W * 0.25 + 4, H / 2 - 2), 'было', font=f, fill='#ff9d8f', anchor='mm')
tr(W * 0.75 - 86, -1, '#8fe39b')
d.text((W * 0.75 + 4, H / 2 - 2), 'стало', font=f, fill='#8fe39b', anchor='mm')
im.save(sys.argv[1])
P
ffmpeg -y -v error -ss $a -to $b -i ../final_yakorya_belaya.mp4 -ss $a -to $b -i "$n" -loop 1 -i $P -filter_complex "[0:v]fps=30,scale=1280:720:flags=lanczos,setsar=1,setpts=PTS-STARTPTS[a];[1:v]fps=30,scale=1280:720:flags=lanczos,setsar=1,setpts=PTS-STARTPTS[b];[2:v]fps=30,format=yuv420p,setsar=1[p];[a][p][b]vstack=3:shortest=1[v]" -map "[v]" -map 1:a -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$o" && ffprobe -v error -show_entries format=duration,size:stream=width,height -of csv=p=0 "$o"
