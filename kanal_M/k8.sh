#!/bin/bash
cd /home/user/library_M; export MD=$PWD/M08/v4/m; node dvizhok/render2.js "$@" 2>&1 | cut -c1-330 | sort | uniq -c | head -14
