# очередь сборок: ochered.sh "PID" "M04 имя" "M02 имя"
cd /home/user/library_M; while [ -d /proc/$1 ]; do sleep 2; done; shift
for q in "$@"; do set -- $q; bash dvizhok/run.sh $1 $2 > $1/run2.log 2>&1; done
