# лист кадров: list.sh M08 out.png [сдвиг] — по 2 кадра на план, 4 процесса
export MD=/home/user/library_M/$1/m;cd /home/user/library_M/dvizhok
node -e "const {X,END}=require(process.env.MD+'/story.js');X.forEach((x,i)=>{const e=(X[i+1]||{t:END}).t;console.log((x.t+(e-x.t)*(+process.env.Q||.9)).toFixed(2))})" > $MD/ts.txt
split -n l/${3:-6} -d $MD/ts.txt $MD/ts_
ls $MD/ts_0* | xargs -P${P:-4} -I{} bash -c 'node render.js frames '$2'_$(basename {}).png $(cat {})'
