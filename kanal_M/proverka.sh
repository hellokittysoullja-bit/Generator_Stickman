# proverka.sh M08 имя — замеры готового ролика + лист
cd /home/user/library_M; F=$1/$2.mp4; tail -1 $1/m/run.log; cat $1/m/dur.txt; ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 $F
ffmpeg -hide_banner -nostats -i $F -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2 &
ffmpeg -hide_banner -nostats -i $F -an -vf "scale=480:-1,freezedetect=n=-55dB:d=1.2" -f null - 2>&1 | grep -E "freeze_(start|dur)" | head &
python3 dvizhok/dvig.py $1 $2.mp4 2>&1 | head -9 & ffmpeg -v error -y -i $F -vf "fps=1/5.3,scale=320:-1,tile=6x10" -frames:v 1 $3 & wait
