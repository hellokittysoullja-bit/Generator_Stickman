cd /home/user/library_M/M04/m; rm -f seg/done
printf '%s\n' 1 2 3 9 | xargs -P4 -I{} bash -c 'f0=$(({}*713));node eng/render.js seg seg/s$(printf %02d {}).mp4 $f0 $((f0+713)) > seg/log{} 2>&1'
ffmpeg -v error -y -f concat -i seg/l.txt -i mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart M04_final.mp4 && echo DONE > seg/done
