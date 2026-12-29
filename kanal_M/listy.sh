# крупные листы всех планов: listy.sh M04 -> $S/M04_L0.jpg… (по 24 кадра)
S=/tmp/claude-0/s/462109446119/scratchpad/k; cd /home/user/library_M; rm -f $S/$1_L* $1/m/ts_*
export MD=/home/user/library_M/$1/m
node -e "const {X,END}=require(process.env.MD+'/story.js');X.forEach((x,i)=>{const e=(X[i+1]||{t:END}).t;console.log((x.t+(e-x.t)*.86).toFixed(2))})" > $MD/ts.txt
split -l 24 -d $MD/ts.txt $MD/ts_
ls $MD/ts_* | xargs -P2 -I{} bash -c 'node dvizhok/render.js frames '$S/$1'_L$(basename {}).png $(cat {})'
for f in $S/$1_L*.png; do ffmpeg -v error -y -i $f -q:v 4 ${f%.png}.jpg; done; ls $S/$1_L*.jpg
