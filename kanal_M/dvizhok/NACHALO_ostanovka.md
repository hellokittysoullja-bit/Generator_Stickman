# Как остановить сборку
xargs внутри run2.sh переживает `pkill run2.sh` и дальше пишет куски поверх новой сборки. Останавливать всю группу: `kill -- -PGID` (PGID = pid run2.sh, `ps -eo pid,pgid,args | grep run2`), потом `rm -rf m/sb2/seg`.
