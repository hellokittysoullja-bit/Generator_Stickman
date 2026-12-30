#!/bin/bash
# лист кадров в четыре потока: ./list.sh КУДА.jpg СТОЛБЦОВ ШИРИНА t1 t2 …
O=$1; K=$2; W=$3; shift 3; D=$(mktemp -d /dev/shm/l5n/list.XXXX); N=$#; Q=$(( (N+3)/4 )); [ $Q -lt 1 ] && Q=1
A=("$@"); i=0
for ((p=0;p<N;p+=Q)); do KOL=1 SHIR=$((W/K)) node proba5.js kadry $D/$(printf %02d $i).png "${A[@]:p:Q}" > $D/$i.log 2>&1 & i=$((i+1)); done; wait
grep -h -E "Error|нет " $D/*.log | cut -c1-300 | sort -u
rm -f "$O"; python3 - "$O" $K $D <<'P'
import sys,glob
from PIL import Image
o,k,d=sys.argv[1],int(sys.argv[2]),sys.argv[3]
F=[]
for p in sorted(glob.glob(d+'/*.png')):
    im=Image.open(p).convert('RGB');w=im.width;h=round(w*9/16)
    F+=[im.crop((0,y,w,y+h)) for y in range(0,im.height-h+1,h)]
w,h=F[0].size
S=Image.new('RGB',(w*k,h*((len(F)+k-1)//k)),'white')
for i,f in enumerate(F): S.paste(f,(i%k*w,i//k*h))
S.save(o,quality=88)
P
rm -rf "$D"
