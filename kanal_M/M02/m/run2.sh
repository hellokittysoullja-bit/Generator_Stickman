cd /home/user/library_M/M02/m; rm -f seg/done
printf '%s\n' 0 1 2 5 6 10 | xargs -P4 -I{} bash -c 'f0=$(({}*818));node eng/render.js seg seg/s$(printf %02d {}).mp4 $f0 $((f0+818)) > seg/log{} 2>&1'
ffmpeg -v error -y -f concat -i seg/l.txt -i mix.m4a -map 0:v -map 1:a -c copy -movflags +faststart M02_final.mp4 && echo DONE > seg/done
