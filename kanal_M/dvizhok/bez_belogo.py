# убрать белую вспышку первых 0,2 с в готовом ролике: первые 6 кадров = кадр 6, перекодируется только первый кусок до ключевого кадра. bez_belogo.py ролик.mp4 …
import subprocess as s,sys,os,tempfile
def kad(p):return int(s.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','))
for p in sys.argv[1:]:
    K=[float(l.split(',')[0]) for l in s.run(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time,flags','-read_intervals','%+22','-of','csv=p=0',p],capture_output=True,text=True).stdout.split() if ',K' in l]
    k=next(x for x in K if x>.5);n=round(k*30);d=tempfile.mkdtemp()
    s.run(['ffmpeg','-v','error','-y','-i',p,'-an','-frames:v',str(n),'-vf','trim=start_frame=6,setpts=PTS-STARTPTS,tpad=start=6:start_mode=clone,setpts=N/30/TB','-r','30','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-crf','14','-threads','2',d+'/a.mp4'],check=True)
    s.run(['ffmpeg','-v','error','-y','-ss',str(k),'-i',p,'-an','-c','copy',d+'/b.mp4'],check=True)
    open(d+'/l','w').write(f"file '{d}/a.mp4'\nfile '{d}/b.mp4'\n");o=p[:-4]+'.novyy.mp4'
    s.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',d+'/l','-i',p,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',o],check=True)
    a,b=kad(p),kad(o);print(p,k,a,b,'ОК' if a==b else 'НЕ СОШЛОСЬ',flush=True)
    if a==b:os.replace(o,p)
    s.run(['rm','-rf',d])
