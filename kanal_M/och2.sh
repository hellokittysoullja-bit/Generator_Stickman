cd /home/user/library_M; while [ -d /proc/$1 ]; do sleep 2; done
bash run1.sh M01_final_v2 > M01/run2.log 2>&1; bash dvizhok/run.sh M06 M06_srok_v2 > M06/run2.log 2>&1
