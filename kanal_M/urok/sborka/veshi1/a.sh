OUT=$1;shift;node list.js $OUT "$@" 2>&1 | tail -8
