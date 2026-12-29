cd /home/user/library_M/M03/m
N=10020;K=12;P=$((N/K+1))
seq 0 $((K-1)) | xargs -P4 -I{} bash -c 'f0=$(({}*'$P'));f1=$((f0+'$P'));[ $f1 -gt '$N' ]&&f1='$N';node eng/render.js seg seg/s$(printf %02d {}).mp4 $f0 $f1 > seg/log{} 2>&1'
ls seg/s*.mp4 | sed "s/seg\///;s/.*/file '&'/" > seg/l.txt
ffmpeg -v error -y -f concat -i seg/l.txt -i mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart M03_final.mp4 && echo DONE > seg/done
