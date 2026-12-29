#!/bin/bash
# Развернуть второй канал из репозитория: рабочая папка /home/user/library_M, ссылки и модули движка
set -e
K=$(cd "$(dirname "$0")" && pwd);A=/home/user/library_M
if [ ! -e $A ];then cp -r "$K" $A;elif [ "$K" != "$A" ];then echo "$A уже есть — не трогаю";fi
mkdir -p $A/dvizhok/pic
[ -e $A/dvizhok/bib ] || ln -s $A/biblioteka/cut $A/dvizhok/bib
[ -e $A/dvizhok/pic/bib ] || ln -s $A/biblioteka/cut $A/dvizhok/pic/bib
[ -d $A/dvizhok/node_modules ] || (cd $A/dvizhok && npm install --no-audit --no-fund)
echo "готово: $A"
