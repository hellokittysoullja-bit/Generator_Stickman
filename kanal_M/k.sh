#!/bin/bash
# быстрые кадры: ./k.sh M16 имя t t t …
cd /home/user/library_M; export MD=$PWD/$1/m; o=/tmp/claude-0/s/462109446119/scratchpad/k/$2.png; shift 2
node dvizhok/render2.js frames $o "$@" 2>&1 | cut -c1-330 | sort | uniq -c | head -14
