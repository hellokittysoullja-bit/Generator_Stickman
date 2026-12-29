cd /home/user/library_M
while pgrep -f "gen_m.py M07 M07/jobs.json --go" >/dev/null; do sleep 5; done
sha256sum M05/jobs.json | grep -q ^523ba0541bac || { echo "M05 sha не сошлась"; exit 1; }
for v in M04 M05 M06; do python3 gen_m.py $v $v/jobs.json --go > $v/gen.log 2>&1; echo $v готово; done
