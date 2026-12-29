# r.sh имя колонки ширина выражения… → ./имя.jpg
cd /home/user/library_M/urok/sborka/mesta2; n=$1; shift; rm -f $n.jpg; timeout 55 node list.js $n.jpg "$@"
